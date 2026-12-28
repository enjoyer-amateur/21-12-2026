--!strict
-- Lobby: people gather on the platform, pick one of three maps on the screen, then the group goes to a map.
-- The platform is free again at once, so the next group doesn't have to wait.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Config = require(Shared.Lobby.LobbyConfig)
local LobbyBuilder = require(Shared.Lobby.LobbyBuilder)
local MapBuilder = require(Shared.Maps.MapBuilder)
local ModelBuilder = require(script.Parent.ModelBuilder)
local Atmosphere = require(script.Parent.Atmosphere)
local MapModels = require(script.Parent.MapModels)
local Match = require(script.Parent.Match)
require(script.Parent.Combat)

-- In Studio you can start alone, and faster
local TEST = RunService:IsStudio() or require(Shared.Test).On
local MIN = if TEST then 1 else Config.MinPlayers
local COUNTDOWN = if TEST then 10 else Config.Countdown

local bootAt = os.clock()
workspace:SetAttribute("BootStep", 0) -- the loading screen shows it (src/first)
Players.CharacterAutoLoads = false -- nobody appears before there is a floor to stand on
ModelBuilder.build() -- first the shapes, the lobby is made of them
LobbyBuilder.build()
Players.CharacterAutoLoads = true
for _, player in Players:GetPlayers() do
	if not player.Character then
		task.spawn(player.LoadCharacterAsync, player)
	end
end
Atmosphere.apply()
workspace:SetAttribute("BootStep", 1)
workspace:SetAttribute("BootServer", math.floor((os.clock() - bootAt) * 10) / 10) -- seconds

local state = Instance.new("Folder")
state.Name = "LobbyState"
local join = Instance.new("RemoteEvent")
join.Name = "Join"
join.Parent = state
local leave = Instance.new("RemoteEvent")
leave.Name = "Leave"
leave.Parent = state
local pick = Instance.new("RemoteEvent") -- the map number you choose
pick.Name = "Pick"
pick.Parent = state

local maps: { [string]: number } = {}
for i, map in MapBuilder.Data do
	maps[map.Name] = i
end
local rng = Random.new()

local function alive(player: Player): (Model?, BasePart?)
	local character = player.Character
	local root = character and character:FindFirstChild("HumanoidRootPart") :: BasePart?
	local humanoid = character and character:FindFirstChildOfClass("Humanoid")
	if character and root and humanoid and humanoid.Health > 0 then
		return character, root
	end
	return nil, nil
end

-- Teleports -----------------------------------------------------------------------
local function toLobby(player: Player)
	local character = alive(player)
	if character then
		character:PivotTo(Config.Spawn * CFrame.new(rng:NextNumber(-14, 14), 4, rng:NextNumber(-4, 4)))
	end
end

Match.ToLobby = toLobby

-- Platform --------------------------------------------------------------------------
local function waiting(): { Player }
	local list = {}
	for _, player in Players:GetPlayers() do
		local _, root = alive(player)
		if root and not player:GetAttribute("Map") and not player:GetAttribute("Loading") then
			if Config.onPad(root.Position) then
				table.insert(list, player)
			end
		end
	end
	return list
end

local options: { number } = {}
local function newVote()
	local busy = {}
	for _, player in Players:GetPlayers() do
		local index = player:GetAttribute("Map") or player:GetAttribute("Loading")
		if index then
			busy[index] = true
		end
	end
	local free = {}
	for _, name in Config.VoteMaps do
		if maps[name] and not busy[maps[name]] then
			table.insert(free, maps[name])
		end
	end
	if #free < 3 then -- never leave a place empty
		for _, name in Config.VoteMaps do
			if maps[name] and not table.find(free, maps[name]) then
				table.insert(free, maps[name])
			end
		end
	end
	rng:Shuffle(free)
	for i = 1, 3 do
		options[i] = free[i]
		state:SetAttribute("Option" .. i, free[i])
		state:SetAttribute("Votes" .. i, 0)
	end
	for _, player in Players:GetPlayers() do -- other maps now, so choose again
		player:SetAttribute("Vote", nil)
	end
end

local function countVotes(list: { Player }): { number }
	local votes = { 0, 0, 0 }
	for _, player in list do
		local i = table.find(options, player:GetAttribute("Vote") :: number)
		if i then
			votes[i] += 1
		end
	end
	return votes
end

local function start(list: { Player }, votes: { number })
	local best, picks = 0, {}
	for i = 1, 3 do
		if votes[i] > best then
			best, picks = votes[i], { i }
		elseif votes[i] == best then
			table.insert(picks, i)
		end
	end
	local index = options[picks[rng:NextInteger(1, #picks)]]
	if Match.busy(index) then -- somebody plays there: take another one
		local free = {}
		for _, name in Config.VoteMaps do
			if maps[name] and not Match.busy(maps[name]) then
				table.insert(free, maps[name])
			end
		end
		if #free == 0 then
			return
		end
		index = free[rng:NextInteger(1, #free)]
	end
	rng:Shuffle(list)
	local group = {}
	for i = 1, math.min(#list, Config.MaxPlayers) do
		group[i] = list[i]
	end
	Match.start(index, group)
	newVote()
end

join.OnServerEvent:Connect(function(player)
	local character = alive(player)
	if character and not Match.of(player) then
		local angle = rng:NextNumber(0, math.pi * 2)
		local spot = Config.Origin + Vector3.new(math.cos(angle) * 5, 5, math.sin(angle) * 5)
		character:PivotTo(CFrame.lookAt(spot, spot + Vector3.new(0, 0, -1)))
	end
end)
pick.OnServerEvent:Connect(function(player, map: unknown)
	if typeof(map) == "number" and table.find(options, map) and table.find(waiting(), player) then
		player:SetAttribute("Vote", map)
	end
end)
local explore = Instance.new("RemoteEvent") -- the map board: straight to a map, alone against bots
explore.Name = "Explore"
explore.Parent = state
explore.OnServerEvent:Connect(function(player, index: unknown)
	if typeof(index) == "number" and MapBuilder.Data[index] and not Match.of(player) and not Match.busy(index) and alive(player) then
		Match.start(index, { player })
	end
end)
leave.OnServerEvent:Connect(function(player)
	if Match.of(player) then
		Match.leave(player)
		toLobby(player)
	end
end)

local function setup(player: Player)
	local function arrived(character: Model)
		character:WaitForChild("HumanoidRootPart", 10)
		task.wait(0.2)
		if not Match.arrive(player) then
			toLobby(player)
		end
	end
	player.CharacterAdded:Connect(arrived)
	if player.Character then
		arrived(player.Character)
	end
end
newVote()
task.spawn(function() -- the three maps of the vote get ready while people walk around
	task.wait(3)
	while true do
		for _, index in table.clone(options) do
			MapModels.need(index, true)
		end
		task.wait(1)
	end
end)
state:SetAttribute("Count", 0)
state:SetAttribute("Need", MIN)
state:SetAttribute("Seconds", -1)
state.Parent = ReplicatedStorage
Players.PlayerAdded:Connect(setup)
for _, player in Players:GetPlayers() do
	task.spawn(setup, player)
end

local left = -1
while true do
	local dt = task.wait(0.2)
	local list = waiting()
	for _, player in Players:GetPlayers() do -- your vote is gone when you walk away
		if player:GetAttribute("Vote") and not table.find(list, player) then
			player:SetAttribute("Vote", nil)
		end
	end
	local votes = countVotes(list)
	state:SetAttribute("Count", #list)
	for i = 1, 3 do
		state:SetAttribute("Votes" .. i, votes[i])
	end
	if #list < MIN then
		left = -1
	else
		left = if left < 0 then COUNTDOWN else left - dt
		if #list >= Config.MaxPlayers then
			left = math.min(left, Config.FullCountdown)
		end
		if left <= 0 then
			start(list, votes)
			left = -1
		end
	end
	state:SetAttribute("Seconds", if left < 0 then -1 else math.ceil(left))
	-- Nobody should fall out of the lobby, but just in case
	for _, player in Players:GetPlayers() do
		local _, root = alive(player)
		if root and not player:GetAttribute("Map") and not player:GetAttribute("Loading") and root.Position.Y < Config.Origin.Y - 25 then
			toLobby(player)
		end
	end
end
