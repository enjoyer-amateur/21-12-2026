--!strict
-- Bullets: the shooter flies his own bullet, the server checks every step and decides what was hit.
-- Everybody else in the match sees the bullet fly. Skills (Shared/Skills) are decided here too.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Players = game:GetService("Players")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local Config = require(Shared.MatchConfig)
local Skills = require(Shared.Skills)
local Match = require(script.Parent.Match)
local Combat = {}

local folder = Instance.new("Folder")
folder.Name = "Combat"
local function remote(class: string, name: string): any
	local r = Instance.new(class)
	r.Name = name
	r.Parent = folder
	return r
end
local fire, move, stop, hit = remote("RemoteEvent", "Fire"), remote("UnreliableRemoteEvent", "Move"), remote("RemoteEvent", "Stop"), remote("RemoteEvent", "Hit")
local pick, use, skilled = remote("RemoteEvent", "Pick"), remote("RemoteEvent", "Use"), remote("RemoteEvent", "Skill")
remote("RemoteEvent", "Smoke")
folder.Parent = ReplicatedStorage

type Shot = { start: number, last: number, at: Vector3, skill: Skills.Skill, uses: number, usedAt: number, hidden: number, limit: number }
local shots: { [Player]: Shot } = {}
local lastShot: { [Player]: number } = {}

local function vector(v: unknown): Vector3?
	return if typeof(v) == "Vector3" and v == v and v.Magnitude < 1e6 then v else nil
end
local function others(player: Player, event: any, ...: any)
	local g = Match.of(player)
	for _, p in if g then g.players else {} do
		if p ~= player then
			event:FireClient(p, player, ...)
		end
	end
end
local function everyone(g: Match.Game, player: Player, ...: any)
	for _, p in g.players do
		skilled:FireClient(p, player, ...)
	end
end
local function finish(player: Player, at: Vector3?)
	if shots[player] then
		shots[player] = nil
		player:SetAttribute("InFlight", nil)
		others(player, stop, at)
	end
end

-- Q: another skill, any time while your bullet is not in the air
pick.OnServerEvent:Connect(function(player: Player, id: unknown)
	if Skills.has(id) and not shots[player] then
		player:SetAttribute("Skill", id)
	end
end)
local function welcome(player: Player)
	player:SetAttribute("Skill", Skills.Default)
end
Players.PlayerAdded:Connect(welcome)
for _, player in Players:GetPlayers() do
	welcome(player)
end

fire.OnServerEvent:Connect(function(player: Player, at: unknown, look: unknown)
	local position, direction = vector(at), vector(look)
	local root = player.Character and player.Character:FindFirstChild("HumanoidRootPart") :: BasePart?
	if not position or not direction or not root or not Match.fighting(player) or os.clock() - (lastShot[player] or 0) < Config.Reload then
		return
	end
	if (root.Position - position).Magnitude > 12 or (player:GetAttribute("Jammed") or 0) > workspace:GetServerTimeNow() then
		return
	end
	local skill = Skills.of(player:GetAttribute("Skill"))
	local t = os.clock()
	lastShot[player] = t
	shots[player] = { start = t, last = t, at = position, skill = skill, uses = skill.uses, usedAt = 0, hidden = 0, limit = t + Config.Fuel * skill.fuel + 3 }
	player:SetAttribute("InFlight", true)
	others(player, fire, position, direction, player:GetAttribute("Bullet") or "round")
end)

-- One step of the bullet. Too fast or too long in the air: the bullet is gone.
local function step(player: Player, position: Vector3): Shot?
	local shot = shots[player]
	if not shot then
		return nil
	end
	local t = os.clock()
	local top = (if shot.skill.boost then Config.Boost else Config.Speed) * shot.skill.speed
	if (position - shot.at).Magnitude > top * 1.3 * (t - shot.last) + 16 or t > shot.limit or not Match.fighting(player) then
		finish(player, shot.at)
		return nil
	end
	shot.at, shot.last = position, t
	return shot
end
move.OnServerEvent:Connect(function(player: Player, at: unknown, look: unknown)
	local position, direction = vector(at), vector(look)
	local shot = if position and direction then step(player, position) else nil
	local g = Match.of(player)
	if not shot or not g then
		return
	end
	local hidden = os.clock() < shot.hidden
	for _, p in g.players do -- enemies don't even get the numbers of a ghost
		if p ~= player and not (hidden and Match.enemies(g, player, p) and not p:GetAttribute("Out")) then
			move:FireClient(p, player, position, direction)
		end
	end
end)
stop.OnServerEvent:Connect(function(player: Player, at: unknown)
	finish(player, vector(at))
end)

local function walls(g: Match.Game): RaycastParams
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Include
	params.IgnoreWater = true -- water stops nobody: you can shoot into it, out of it and in it
	params.FilterDescendantsInstances = { g.place :: Model, workspace.Terrain }
	return params
end
-- Every enemy who is still in the round, players and bots
type Enemy = { who: Player | Model, at: Vector3, model: Model }
local function enemies(g: Match.Game, player: Player): { Enemy }
	local list: { Enemy } = {}
	for _, p in g.players do
		local character = p.Character
		local root = character and character:FindFirstChild("HumanoidRootPart") :: BasePart?
		if character and root and Match.enemies(g, player, p) and not p:GetAttribute("Out") then
			table.insert(list, { who = p, at = root.Position, model = character })
		end
	end
	for _, bot in g.bots do
		if bot.Parent then
			table.insert(list, { who = bot, at = bot:GetPivot().Position, model = bot })
		end
	end
	return list
end

hit.OnServerEvent:Connect(function(player: Player, victim: unknown, at: unknown)
	local position = vector(at)
	local g = Match.fighting(player)
	local shot = shots[player]
	if not position or not g or not shot or not g.place or typeof(victim) ~= "Instance" then
		return
	end
	local before = shot.at
	if not step(player, position) then
		return
	end
	local target: Vector3
	if victim:IsA("Player") then
		local root = victim.Character and victim.Character:FindFirstChild("HumanoidRootPart") :: BasePart?
		if not root or Match.fighting(victim) ~= g or not Match.enemies(g, player, victim) then
			return
		end
		target = root.Position
	elseif victim:IsA("Model") and table.find(g.bots, victim) then
		target = victim:GetPivot().Position
	else
		return
	end
	if (target - position).Magnitude > 9 then -- a little more than a body, because of the delay of the internet
		return
	end
	local wall = workspace:Raycast(before, position - before, walls(g))
	if wall and (wall.Position - position).Magnitude > 7 then -- there is a wall between
		finish(player, wall.Position)
		return
	end
	finish(player, position)
	Match.eliminate(victim :: any, player)
end)

-- Skills ------------------------------------------------------------------------------------------------
local act: { [string]: (Match.Game, Player, Shot, Vector3, Vector3) -> () } = {}

function act.blast(g, player, _, position)
	finish(player, position)
	everyone(g, player, "blast", position)
	local params = walls(g)
	for _, enemy in enemies(g, player) do
		if (enemy.at - position).Magnitude <= Skills.BlastRadius then
			for _, up in { 0, 1.6, -1.6 } do -- body, head or feet can be seen from there
				local way = enemy.at + Vector3.new(0, up, 0) - position
				local wall = workspace:Raycast(position, way, params)
				if not wall or wall.Distance > way.Magnitude - 0.8 then
					Match.eliminate(enemy.who, player)
					break
				end
			end
		end
	end
end

function act.split(g, player, shot, position, look)
	shot.limit = math.min(shot.limit, os.clock() + Skills.SplitFuel + 1.5)
	everyone(g, player, "split", position, look)
	local params = walls(g)
	for _, direction in Skills.sides(look) do
		task.spawn(function()
			local at, flown = position, 0
			while flown < Skills.SplitTime and Match.fighting(player) == g do
				local dt = RunService.Heartbeat:Wait()
				flown += dt
				local way = direction * Skills.SplitSpeed * dt
				local wall = workspace:Raycast(at, way, params)
				if wall then
					way = wall.Position - at
				end
				for _, enemy in enemies(g, player) do
					local q = math.clamp((enemy.at - at):Dot(way) / math.max(way:Dot(way), 1e-6), 0, 1)
					local d = at + way * q - enemy.at
					if Vector2.new(d.X, d.Z).Magnitude < 1.9 and math.abs(d.Y) < 3.2 then
						everyone(g, player, "pop", enemy.at)
						Match.eliminate(enemy.who, player)
						return
					end
				end
				if wall then
					return
				end
				at += way
			end
		end)
	end
end

function act.ghost(g, player, shot, position)
	shot.hidden = os.clock() + Skills.GhostTime
	everyone(g, player, "ghost", position)
end

function act.bounce(g, player, _, position, look)
	everyone(g, player, "bounce", position, look)
end

function act.scan(g, player, _, position)
	local found = {}
	for _, enemy in enemies(g, player) do
		if (enemy.at - position).Magnitude <= Skills.ScanRadius then
			table.insert(found, enemy.model)
		end
	end
	for _, p in g.players do -- only your team sees who was found
		skilled:FireClient(p, player, "scan", position, nil, if p == player or not Match.enemies(g, player, p) then found else {})
	end
end

-- Thunder: enemies near it can't walk, shoot or fly for 3 seconds. The bullet flies on and can finish one of them.
local function stun(g: Match.Game, p: Player)
	local root = p.Character and p.Character:FindFirstChild("HumanoidRootPart") :: BasePart?
	if not root then
		return
	end
	local stop = workspace:GetServerTimeNow() + Skills.ShockTime
	p:SetAttribute("Jammed", stop)
	root.Anchored = true
	task.delay(Skills.ShockTime, function()
		-- not if a second thunder came, the round is over or the player is out (then Match holds the body)
		if root.Parent and p:GetAttribute("Jammed") == stop and Match.fighting(p) == g then
			root.Anchored = false
		end
	end)
end
function act.shock(g, player, _, position)
	local found = {}
	for _, enemy in enemies(g, player) do
		if (enemy.at - position).Magnitude <= Skills.ShockRadius then
			table.insert(found, enemy.model)
			local who = enemy.who
			if who:IsA("Player") then
				stun(g, who)
			end
		end
	end
	for _, p in g.players do -- bullets that are close, and the bullets of everybody who is stunned
		local shot = shots[p]
		if shot and Match.enemies(g, player, p) and ((shot.at - position).Magnitude <= Skills.ShockRadius or (p.Character and table.find(found, p.Character))) then
			finish(p, shot.at)
			p:SetAttribute("BulletLost", (p:GetAttribute("BulletLost") or 0) + 1)
		end
	end
	everyone(g, player, "shock", position, nil, found)
	local smokes = workspace:FindFirstChild("Smokes")
	for _, cloud in if smokes then smokes:GetChildren() else {} do
		local center = cloud:GetAttribute("Center")
		if typeof(center) == "Vector3" and (center - position).Magnitude <= Skills.ShockRadius then
			cloud:Destroy()
		end
	end
end

use.OnServerEvent:Connect(function(player: Player, at: unknown, look: unknown)
	local position, direction = vector(at), vector(look)
	local g = Match.fighting(player)
	local shot = shots[player]
	if not position or not direction or direction.Magnitude < 0.5 or not g or not g.place or not shot then
		return
	end
	if shot.uses < 1 or os.clock() - shot.usedAt < Skills.ScanWait * 0.7 or not step(player, position) then
		return
	end
	local ready = player:GetAttribute("SkillReady") or 0
	if shot.uses == shot.skill.uses then -- the first time with this bullet: SCAN may use its second one right after
		if workspace:GetServerTimeNow() < ready - 0.35 then
			return
		end
		player:SetAttribute("SkillReady", workspace:GetServerTimeNow() + Skills.Cooldown)
	end
	shot.uses -= 1
	shot.usedAt = os.clock()
	act[shot.skill.id](g, player, shot, position, direction.Unit)
end)

Players.PlayerRemoving:Connect(function(player)
	finish(player, nil)
	lastShot[player] = nil
end)
return Combat
