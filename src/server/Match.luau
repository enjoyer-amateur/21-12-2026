--!strict
-- One match from start to end: build the map, bring the players there, rounds, score, result, back to the lobby.
-- Several matches can run at the same time on the same server, each one on its own map.
-- Clients read everything from ReplicatedStorage.Matches.<map number> (attributes) and from the player's attributes.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Config = require(Shared.MatchConfig)
local MapBuilder = require(Shared.Maps.MapBuilder)
local ModelLib = require(Shared.ModelLib)
local Nature = require(Shared.Lobby.Nature)
local Smoke = require(Shared.Maps.SmokeConfig)
local MapModels = require(script.Parent.MapModels)

local Match = {}
Match.ToLobby = nil :: ((Player) -> ())?

export type Game = { index: number, players: { Player }, bots: { Model }, info: Configuration, ffa: boolean, solo: boolean, place: Model?, over: boolean, phase: string, swapped: boolean }
local games: { [number]: Game } = {}
local rng = Random.new()

local maps = Instance.new("Folder")
maps.Name = "Maps"
maps.Parent = workspace
local folder = Instance.new("Folder")
folder.Name = "Matches"
local feed = Instance.new("RemoteEvent") -- who eliminated whom
feed.Name = "Feed"
feed.Parent = folder
local loaded = Instance.new("RemoteEvent") -- a client says: I can see the map
loaded.Name = "Loaded"
loaded.Parent = folder
folder.Parent = ReplicatedStorage

function Match.busy(index: number): boolean
	return games[index] ~= nil
end
function Match.of(player: Player): Game?
	local index = player:GetAttribute("Map") or player:GetAttribute("Loading")
	return if index then games[index :: number] else nil
end
function Match.fighting(player: Player): Game?
	local g = Match.of(player)
	return if g and g.phase == "Fight" and not player:GetAttribute("Out") then g else nil
end
function Match.enemies(g: Game, a: Player, b: Player): boolean
	return a ~= b and (g.ffa or a:GetAttribute("Side") ~= b:GetAttribute("Side"))
end

local function now(): number
	return workspace:GetServerTimeNow()
end
local function body(player: Player): (Model?, BasePart?, Humanoid?)
	local character = player.Character
	local root = character and character:FindFirstChild("HumanoidRootPart") :: BasePart?
	return character, root, character and character:FindFirstChildOfClass("Humanoid")
end

-- Where a player starts. Teams stand in a line at their side, three single players start far from each other.
local function start(g: Game, player: Player): CFrame
	local map, middle = MapBuilder.Data[g.index], MapBuilder.origin(g.index)
	local place = (player:GetAttribute("Place") or 0) :: number
	local from: Vector3
	local blue = (player:GetAttribute("Side") == "Blue") ~= g.swapped
	from = if blue then map.Spawn else map.SpawnRed
	if g.ffa then
		local number = ((table.find(g.players, player) or 1) + (if g.swapped then 1 else 0)) % 3
		place = 0
		if number == 0 then
			from = map.Spawn
		elseif number == 1 then
			from = map.SpawnRed
		else -- the smoke spot that is far from both
			local best = 0
			for _, s in map.Smokes do
				local p = Vector3.new(s[1], s[2], s[3])
				local far = math.min((p - map.Spawn).Magnitude, (p - map.SpawnRed).Magnitude)
				if far > best then
					best, from = far, p
				end
			end
		end
	end
	local spot = middle + from
	local look = CFrame.lookAt(spot, Vector3.new(middle.X, spot.Y, middle.Z))
	return look * CFrame.new(place * 4, 0, 0)
end
local watched: { [Humanoid]: boolean } = setmetatable({}, { __mode = "k" }) :: any
local function watch(player: Player, humanoid: Humanoid) -- "Reset Character" and other deaths count as out
	if not watched[humanoid] then
		watched[humanoid] = true
		humanoid.Died:Once(function()
			Match.eliminate(player, nil)
		end)
	end
end
local function put(g: Game, player: Player)
	local character, root, humanoid = body(player)
	local place = g.place
	if not character or not root or not humanoid or not place then
		return
	end
	local at = start(g, player)
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Include
	params.FilterDescendantsInstances = { place, workspace.Terrain }
	local floor = workspace:Raycast(at.Position + Vector3.new(0, 5, 0), Vector3.new(0, -14, 0), params)
	local y = (if floor then floor.Position.Y else at.Y) + humanoid.HipHeight + root.Size.Y / 2 + 0.05
	watch(player, humanoid)
	humanoid.Health = humanoid.MaxHealth
	root.Anchored = true
	character:PivotTo(CFrame.new(at.X, y, at.Z) * at.Rotation)
	root.Anchored = g.phase ~= "Fight"
end
local function bench(g: Game, player: Player) -- out: the body waits high above the map, the camera watches the others
	local character, root = body(player)
	if character and root then
		root.Anchored = true
		character:PivotTo(CFrame.new(MapBuilder.origin(g.index) + Vector3.new((table.find(g.players, player) or 1) * 12, 420, 0)))
	end
end

local function count(g: Game)
	local left, all = { Blue = 0, Red = 0 }, { Blue = 0, Red = 0 }
	for _, player in g.players do
		local side = player:GetAttribute("Side") :: string
		all[side] += 1
		if not player:GetAttribute("Out") then
			left[side] += 1
		end
	end
	for _, bot in g.bots do
		all.Red += 1
		if bot.Parent then
			left.Red += 1
		end
	end
	for side, n in left do
		g.info:SetAttribute(side .. "Left", n)
		g.info:SetAttribute(side .. "Size", all[side])
	end
	return left
end

function Match.eliminate(victim: Player | Model, killer: Player?)
	local g: Game?
	local name, side
	if victim:IsA("Player") then
		g = Match.fighting(victim)
		if not g then
			return
		end
		name, side = victim.DisplayName, victim:GetAttribute("Side")
		victim:SetAttribute("Out", true)
		victim:SetAttribute("Falls", (victim:GetAttribute("Falls") or 0) + 1)
		task.delay(0.15, bench, g, victim)
	else
		g = if killer then Match.fighting(killer) else nil
		if not g or not victim.Parent then
			return
		end
		name, side = victim:GetAttribute("Called"), "Red"
		victim:Destroy()
	end
	if killer then
		killer:SetAttribute("Kills", (killer:GetAttribute("Kills") or 0) + 1)
	end
	for _, player in g.players do
		feed:FireClient(player, if killer then killer.DisplayName else nil, if killer then killer:GetAttribute("Side") else nil, name, side, killer == player, victim == player)
	end
	count(g)
end

-- Someone respawned while his match is running
function Match.arrive(player: Player): boolean
	local g = Match.of(player)
	if not g then
		return false
	end
	local _, _, humanoid = body(player)
	if humanoid then
		watch(player, humanoid)
	end
	if player:GetAttribute("Out") then
		bench(g, player)
	elseif g.place then
		put(g, player)
	end
	return true
end

local NAMES = { "Rex", "Milo", "Zed", "Kira", "Bolt", "Nova", "Finn", "Ivy" }
local LOOKS = { "ranger", "polar", "ronin", "astro", "shadow", "recruit" }
local function bots(g: Game)
	for _, bot in g.bots do
		bot:Destroy()
	end
	g.bots = {}
	local place = g.place
	if not g.solo or not place then
		return
	end
	local spots = table.clone(MapBuilder.Data[g.index].Hides)
	rng:Shuffle(spots)
	rng:Shuffle(NAMES)
	for i = 1, math.min(Config.Bots, #spots) do
		local s = spots[i]
		local bot = ModelLib.figure(LOOKS[rng:NextInteger(1, #LOOKS)])
		bot:PivotTo(CFrame.new(MapBuilder.origin(g.index) + Vector3.new(s[1], s[2] + 2.8, s[3])) * CFrame.Angles(0, math.rad(s[4]) + math.pi, 0))
		bot.Name = "Bot"
		bot:SetAttribute("Called", NAMES[i])
		bot.Parent = place
		g.bots[i] = bot
	end
end

local function phase(g: Game, name: string, seconds: number)
	g.phase = name
	g.info:SetAttribute("Ends", now() + seconds)
	g.info:SetAttribute("Phase", name)
end
-- Waits, but ends early if nobody is left
local function rest(g: Game, seconds: number)
	local stop = now() + seconds
	while now() < stop and not g.over do
		task.wait(0.1)
	end
end

local function round(g: Game, number: number)
	g.swapped = number > Config.SwapAfter and not g.ffa
	g.info:SetAttribute("Round", number)
	g.info:SetAttribute("Winner", nil)
	bots(g)
	phase(g, "Plan", Config.PlanTime)
	for _, player in g.players do
		player:SetAttribute("Out", nil)
		player:SetAttribute("Jammed", nil)
		player:SetAttribute("SkillReady", nil) -- every round starts with a fresh skill
		player:SetAttribute("Smokes", Smoke.PerRound + (player:GetAttribute("ExtraSmoke") or 0))
		player:SetAttribute("Round", (player:GetAttribute("Round") or 0) + 1)
		local _, _, humanoid = body(player)
		if humanoid and humanoid.Health > 0 then
			put(g, player)
		else
			task.spawn(function()
				player:LoadCharacterAsync()
			end)
		end
	end
	count(g)
	rest(g, Config.PlanTime)
	phase(g, "Fight", Config.RoundTime)
	for _, player in g.players do
		local _, root = body(player)
		if root and not player:GetAttribute("Out") then
			root.Anchored = false
		end
	end
	local stop = now() + Config.RoundTime
	local winner: string? = nil
	while not g.over do
		task.wait(0.1)
		local left = count(g)
		if g.ffa then
			local last: Player? = nil
			local alive = 0
			for _, player in g.players do
				if not player:GetAttribute("Out") then
					alive += 1
					last = player
				end
			end
			if alive <= 1 then
				if last then
					last:SetAttribute("Rounds", (last:GetAttribute("Rounds") or 0) + 1)
					winner = last.DisplayName
				end
				break
			end
		elseif left.Blue == 0 or left.Red == 0 then
			winner = if left.Blue > 0 then "Blue" elseif left.Red > 0 then "Red" else nil
			break
		end
		if now() >= stop then -- time is up: the team with more players wins, alone you have to find all of them
			if g.solo then
				winner = "Red"
			elseif not g.ffa and left.Blue ~= left.Red then
				winner = if left.Blue > left.Red then "Blue" else "Red"
			end
			break
		end
	end
	if g.over then
		return
	end
	if winner and not g.ffa then
		g.info:SetAttribute(winner, (g.info:GetAttribute(winner) or 0) + 1)
	end
	g.info:SetAttribute("Winner", winner or "Draw")
	phase(g, "RoundEnd", Config.RoundEndTime)
	rest(g, Config.RoundEndTime)
end

local function done(g: Game): boolean
	local need = if g.solo then Config.SoloRounds else Config.RoundsToWin
	if g.ffa then
		for _, player in g.players do
			if (player:GetAttribute("Rounds") or 0) >= need then
				return true
			end
		end
		return false
	end
	return (g.info:GetAttribute("Blue") or 0) >= need or (g.info:GetAttribute("Red") or 0) >= need
end

local function clean(player: Player)
	for _, name in { "Map", "Loading", "Side", "Out", "Place", "FreeForAll", "ExtraSmoke", "Kills", "Falls", "Rounds", "Jammed", "SkillReady" } do
		player:SetAttribute(name, nil)
	end
	local _, root = body(player)
	if root then
		root.Anchored = false
	end
end

function Match.leave(player: Player)
	local g = Match.of(player)
	if not g then
		return
	end
	local at = table.find(g.players, player)
	if at then
		table.remove(g.players, at)
	end
	if g.place then
		g.place:RemovePersistentPlayer(player)
	end
	clean(player)
	local sides = { Blue = 0, Red = 0 }
	for _, p in g.players do
		sides[p:GetAttribute("Side") :: string] += 1
	end
	if #g.players == 0 then
		g.over = true
	elseif not g.solo and (#g.players == 1 or not g.ffa and (sides.Blue == 0 or sides.Red == 0)) then
		g.info:SetAttribute("Gone", true) -- the other team left, the match ends after this round
	end
end

local function finish(g: Game)
	if not g.over then
		local best, most = nil, 0
		local blue, red = g.info:GetAttribute("Blue") or 0, g.info:GetAttribute("Red") or 0
		local winner = if blue > red then "Blue" elseif red > blue then "Red" else "Draw"
		for _, player in g.players do
			local kills = player:GetAttribute("Kills") or 0
			if kills > most then
				best, most = player, kills
			end
			if g.ffa and (player:GetAttribute("Rounds") or 0) >= Config.RoundsToWin then
				winner = player.DisplayName
			end
		end
		if g.info:GetAttribute("Gone") and g.players[1] then
			winner = if g.ffa then g.players[1].DisplayName else g.players[1]:GetAttribute("Side") :: string
		end
		g.info:SetAttribute("Mvp", if best then best.UserId else 0)
		g.info:SetAttribute("Winner", winner)
		phase(g, "End", Config.ResultTime)
		rest(g, Config.ResultTime)
	end
	for _, player in table.clone(g.players) do
		clean(player)
		if Match.ToLobby then
			Match.ToLobby(player)
		end
	end
	task.wait(0.5)
	if g.place then
		g.place:Destroy()
	end
	MapBuilder.water(g.index, false)
	g.info:Destroy()
	games[g.index] = nil
end

-- group: up to 10 players. One player plays against hiding bots, three play everyone for himself.
function Match.start(index: number, group: { Player })
	local info = Instance.new("Configuration")
	info.Name = tostring(index)
	local g: Game = { index = index, players = group, bots = {}, info = info, ffa = #group == 3, solo = #group == 1, place = nil, over = false, phase = "Load", swapped = false }
	games[index] = g
	for name, value in { Phase = "Load", Round = 1, Blue = 0, Red = 0, Ffa = g.ffa, Solo = g.solo } :: { [string]: any } do
		info:SetAttribute(name, value)
	end
	info.Parent = folder
	rng:Shuffle(group)
	local places = { Blue = 0, Red = 0 }
	for i, player in group do
		local side = if i % 2 == 1 then "Blue" else "Red"
		player:SetAttribute("Side", side)
		player:SetAttribute("FreeForAll", g.ffa)
		local n = places[side] -- places in the line: 0, 1, -1, 2, -2
		player:SetAttribute("Place", if n % 2 == 1 then (n + 1) // 2 else -(n // 2))
		places[side] += 1
		player:SetAttribute("Kills", 0)
		player:SetAttribute("Loading", index) -- the client shows the picture of the map
	end
	for _, player in group do -- the smaller team gets one smoke more
		if not g.ffa and not g.solo and places.Red < places.Blue and player:GetAttribute("Side") == "Red" then
			player:SetAttribute("ExtraSmoke", 1)
		end
	end
	task.spawn(function()
		local shown = os.clock()
		MapModels.wait()
		local place = MapBuilder.build(index, MapModels.Pieces, Nature.plant)
		place:SetAttribute("Count", #place:GetChildren())
		place.Parent = maps
		g.place = place
		local waiting: { [Player]: boolean } = {}
		local connection = loaded.OnServerEvent:Connect(function(player)
			waiting[player] = nil
		end)
		for _, player in g.players do
			waiting[player] = true
			place:AddPersistentPlayer(player)
			player:SetAttribute("Map", index)
			player:SetAttribute("Loading", nil)
			put(g, player)
			task.spawn(function()
				pcall(function()
					player:RequestStreamAroundAsync(MapBuilder.origin(index), 8)
				end)
			end)
		end
		while os.clock() - shown < 25 and not g.over do -- wait for slow computers, but not forever
			task.wait(0.1)
			local open = 0
			for player in waiting do
				if player.Parent and Match.of(player) == g then
					open += 1
				end
			end
			if open == 0 and os.clock() - shown > 4.5 then
				break
			end
		end
		connection:Disconnect()
		local number = 0
		while not g.over and not done(g) and not info:GetAttribute("Gone") do
			number += 1
			round(g, number)
		end
		finish(g)
	end)
end

Players.PlayerRemoving:Connect(Match.leave)
-- Falling into the sea or off a roof ends your round, leaving the map is not possible
local safe: { [Player]: CFrame } = {}
Players.PlayerRemoving:Connect(function(player)
	safe[player] = nil
end)
task.spawn(function()
	while true do
		task.wait(0.25)
		for index, g in games do
			for _, player in g.players do
				local _, root = body(player)
				if root and g.phase == "Fight" and not player:GetAttribute("Out") then
					local map = MapBuilder.Data[index]
					local at = root.Position - MapBuilder.origin(index)
					if at.Y < map.Fall then
						Match.eliminate(player, nil)
					elseif not map.Sea and (math.abs(at.X) > map.Wide / 2 + 6 or math.abs(at.Z) > map.Deep / 2 + 6) then -- outside of the map, however he did it: back to the last good place
						root.AssemblyLinearVelocity = Vector3.zero
						;(player.Character :: Model):PivotTo(safe[player] or start(g, player))
					elseif math.abs(at.X) < map.Wide / 2 - 4 and math.abs(at.Z) < map.Deep / 2 - 4 then
						local humanoid = (player.Character :: Model):FindFirstChildOfClass("Humanoid")
						if humanoid and humanoid.FloorMaterial ~= Enum.Material.Air then
							safe[player] = root.CFrame
						end
					end
				end
			end
		end
	end
end)

return Match
