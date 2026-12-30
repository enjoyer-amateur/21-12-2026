--!strict
-- The bullet you steer, the bullets of the others, smoke grenades and the targets on the practice range.
-- You fly your bullet yourself, the server checks it (server/Combat.luau).
-- The HUD (Hud.client) shows what this script writes into the player's attributes: Flying, Fuel, Shout.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")

local player = Players.LocalPlayer
local remotes = ReplicatedStorage:WaitForChild("Combat")
local Match = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("MatchConfig"))

local Lobby = require(ReplicatedStorage.Shared:WaitForChild("Lobby"):WaitForChild("LobbyConfig"))

local ModelLib = require(ReplicatedStorage.Shared:WaitForChild("ModelLib"))
local Boom = require(script.Parent:WaitForChild("Boom"))
local Effects = require(script.Parent:WaitForChild("Effects"))
local SkillFX = require(script.Parent:WaitForChild("SkillFX"))
local Skills = require(ReplicatedStorage.Shared:WaitForChild("Skills"))
local MapBuilder = require(ReplicatedStorage.Shared:WaitForChild("Maps"):WaitForChild("MapBuilder"))
local Water = require(ReplicatedStorage.Shared.Maps:WaitForChild("WaterConfig"))
local Smoke = require(ReplicatedStorage.Shared.Maps:WaitForChild("SmokeConfig"))
local Sounds = require(script.Parent:WaitForChild("Sounds"))
local Shot = require(script.Parent:WaitForChild("Shot"))
local State = require(script.Parent:WaitForChild("UI"):WaitForChild("State"))

local DUMMIES = 6
local FUEL, SPEED, BOOST, BRAKE = Match.Fuel, Match.Speed, Match.Boost, Match.Brake
local TURN = math.rad(170) -- fastest turn per second

-- Screen ------------------------------------------------------------------
local gui = Instance.new("ScreenGui")
gui.Name = "Smoke"
gui.ResetOnSpawn = false
gui.Parent = player:WaitForChild("PlayerGui")

local fog = Instance.new("Frame") -- inside smoke you see nothing either, so it's fair
fog.Size = UDim2.fromScale(1, 1)
fog.BackgroundColor3 = Color3.fromRGB(122, 127, 135)
fog.BorderSizePixel = 0
fog.ZIndex = 0
fog.BackgroundTransparency = 1
fog.Visible = false
fog.Parent = gui

-- Hidden dummies ------------------------------------------------------------
local dummyFolder = Instance.new("Folder")
dummyFolder.Name = "LocalDummies"
dummyFolder.Parent = workspace
local found = 0

local function placeDummies() -- targets on the practice range
	dummyFolder:ClearAllChildren()
	found = 0
	if player:GetAttribute("Map") then
		return
	end
	for _, base in Lobby.Targets do
		local dummy = ModelLib.prop("Target", base, { Post = Color3.fromHex("343a4e"), White = Color3.fromHex("fafaff"), Red = Color3.fromHex("f24552") })
		dummy.Name = "Dummy"
		for _, piece in dummy:GetChildren() do
			(piece :: BasePart).CanQuery = true -- so the bullet can hit it
		end
		dummy.Parent = dummyFolder
	end
end
player:GetAttributeChangedSignal("Map"):Connect(placeDummies)
local function fell(dummy: Instance, id: string): string
	Effects.hit((dummy :: Model):GetPivot().Position, id)
	Sounds.play("ding")
	dummy:Destroy()
	found += 1
	if found >= DUMMIES then
		task.delay(2, placeDummies) -- practice again
	end
	return if found >= DUMMIES then "All found!" else "Hit! " .. found .. " / " .. DUMMIES
end

-- How high the surface is if this place is in the water, otherwise nil
local function surface(at: Vector3): number?
	local map = player:GetAttribute("Map") :: number?
	if not map or #MapBuilder.Data[map].Water == 0 then
		return nil
	end
	local origin = MapBuilder.origin(map)
	local level = Water.inside(map, at - origin, origin)
	return if level then origin.Y + level else nil
end
-- A bullet goes into the water or comes out of it
local function dip(from: Vector3, to: Vector3, level: number)
	local q = if math.abs(to.Y - from.Y) > 0.01 then math.clamp((level - from.Y) / (to.Y - from.Y), 0, 1) else 1
	local at = from:Lerp(to, q)
	Boom.splash(Vector3.new(at.X, level, at.Z), 0.42)
	Sounds.play("plop", at)
end

-- The two side bullets of SPLIT. Here you only see them, the server decides what they hit (on the range we do).
type Pellet = { model: Model, core: BasePart, at: Vector3, gone: boolean }
local pellets: { Pellet } = {}
local function sideBullets(from: Vector3, look: Vector3, id: string, training: boolean)
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.IgnoreWater = true -- bullets fly into the water and out of it
	local skip: { Instance } = { workspace:FindFirstChild("Smokes") :: any }
	for _, p in Players:GetPlayers() do
		if p.Character then
			table.insert(skip, p.Character)
		end
	end
	params.FilterDescendantsInstances = skip
	for _, direction in Skills.sides(look) do
		task.spawn(function()
			local m = ModelLib.bullet(id)
			m.Name = "Side"
			m:ScaleTo(0.3)
			m:PivotTo(CFrame.Angles(0, math.pi / 2, 0))
			local core = Instance.new("Part")
			core.Name = "Core"
			core.Anchored, core.CanCollide, core.CanQuery, core.CanTouch = true, false, false, false
			core.Transparency, core.Size, core.CFrame = 1, Vector3.one * 0.2, CFrame.identity
			core.Parent = m
			m.PrimaryPart = core
			m:PivotTo(CFrame.lookAlong(from, direction))
			Effects.flight(core, id)
			m.Parent = workspace
			local pellet: Pellet = { model = m, core = core, at = from, gone = false }
			table.insert(pellets, pellet)
			local flown = 0
			while flown < Skills.SplitTime and not pellet.gone do
				local dt = RunService.RenderStepped:Wait()
				flown += dt
				local way = direction * Skills.SplitSpeed * dt
				local wall = workspace:Spherecast(pellet.at, 0.3, way, params)
				if wall then
					local dummy = wall.Instance:FindFirstAncestor("Dummy")
					if training and dummy then
						player:SetAttribute("Shout", "")
						player:SetAttribute("Shout", fell(dummy, id))
					else
						Effects.wall(wall.Position, wall.Normal, id, if wall.Instance:IsA("BasePart") then wall.Instance.Color else Color3.new(0.6, 0.6, 0.6))
						Sounds.play("wall", wall.Position)
					end
					break
				end
				pellet.at += way
				m:PivotTo(CFrame.lookAlong(pellet.at, direction) * CFrame.Angles(0, 0, flown * 12))
			end
			table.remove(pellets, table.find(pellets, pellet) or #pellets + 1)
			Effects.release(core)
			m:Destroy()
		end)
	end
end
-- A bullet that vanishes. all: for others nothing is left of it, for you a shadow stays.
local function vanish(model: Model, on: boolean, all: boolean)
	for _, thing in model:GetDescendants() do
		if thing:IsA("BasePart") then
			thing.LocalTransparencyModifier = if on then (if all then 1 else 0.7) else 0
		elseif thing:IsA("Trail") or thing:IsA("ParticleEmitter") or thing:IsA("Beam") or thing:IsA("Light") then
			if on and (thing :: any).Enabled then
				thing:SetAttribute("Was", true);
				(thing :: any).Enabled = false
			elseif not on and thing:GetAttribute("Was") then
				(thing :: any).Enabled = true
			end
		end
	end
end

-- Input -----------------------------------------------------------------------
local function context(name: string, priority: number, sink: boolean): InputContext
	local c = Instance.new("InputContext")
	c.Name = name
	c.Priority = priority
	c.Sink = sink
	c.Parent = script
	return c
end
local function action(parent: InputContext, name: string, key: Enum.KeyCode): InputAction
	local a = Instance.new("InputAction")
	a.Name = name
	a.Type = Enum.InputActionType.Bool
	local b = Instance.new("InputBinding")
	b.KeyCode = key
	b.Parent = a
	a.Parent = parent
	return a
end
local ground = context("MapTestGround", 1500, false)
local fire = action(ground, "Fire", Enum.KeyCode.F)
local smoke = action(ground, "Smoke", Enum.KeyCode.G)
local flight = context("MapTestFlight", 3000, true) -- sinks W A S D, so your body stays still
flight.Enabled = false
local boost = action(flight, "Boost", Enum.KeyCode.W)
local brake = action(flight, "Brake", Enum.KeyCode.S)
local left = action(flight, "Left", Enum.KeyCode.A)
local right = action(flight, "Right", Enum.KeyCode.D)
local leave = action(flight, "Leave", Enum.KeyCode.F)

-- Who can be hit: enemies in the same match, and the training bots
type Target = { who: Instance, at: Vector3, name: string }
local function targets(): { Target }
	local list: { Target } = {}
	local map = player:GetAttribute("Map")
	if not map then
		return list
	end
	for _, other in Players:GetPlayers() do
		if other ~= player and other:GetAttribute("Map") == map and not other:GetAttribute("Out") and (player:GetAttribute("FreeForAll") or other:GetAttribute("Side") ~= player:GetAttribute("Side")) then
			local root = other.Character and other.Character:FindFirstChild("HumanoidRootPart") :: BasePart?
			if root then
				table.insert(list, { who = other, at = root.Position, name = other.DisplayName })
			end
		end
	end
	local maps = workspace:FindFirstChild("Maps")
	local place = maps and maps:FindFirstChild(tostring(map))
	for _, thing in if place then place:GetChildren() else {} do
		if thing.Name == "Bot" and thing:IsA("Model") then
			table.insert(list, { who = thing, at = thing:GetPivot().Position, name = thing:GetAttribute("Called") :: string })
		end
	end
	return list
end
-- Does the step of the bullet touch a body? Bodies are a little wider than they look, that feels fair.
local function touches(from: Vector3, step: Vector3): (Target?, Vector3)
	local best: Target?, at, near = nil, from, math.huge
	for _, target in targets() do
		local q = math.clamp((target.at - from):Dot(step) / math.max(step:Dot(step), 1e-6), 0, 1)
		local p = from + step * q
		local d = p - target.at
		if Vector2.new(d.X, d.Z).Magnitude < 1.7 and math.abs(d.Y) < 3 and q < near then
			best, at, near = target, p, q
		end
	end
	return best, at
end

-- Bullet ------------------------------------------------------------------------
local sent = 0 -- when the server heard of the bullet the last time
local flying = false
local hum: Sound? = nil -- the sound of your own flight
local before: CFrame? = nil -- where you looked when you fired

local function finish(message: string, bullet: Model, connection: RBXScriptConnection, watch: boolean?)
	if not flying then
		return
	end
	connection:Disconnect()
	Shot.skill = nil
	if player:GetAttribute("Map") then
		remotes.Stop:FireServer((bullet.PrimaryPart :: BasePart).Position)
	end
	if hum then
		hum:Destroy()
		hum = nil
	end
	Effects.release(bullet.PrimaryPart :: BasePart)
	bullet:Destroy()
	if watch then -- stay a moment to see the hit
		player:SetAttribute("Shout", "")
		player:SetAttribute("Shout", message)
		task.wait(0.65)
	end
	flight.Enabled = false
	ground.Enabled = true
	local character = player.Character
	local humanoid = character and character:FindFirstChildOfClass("Humanoid")
	if humanoid then
		humanoid.WalkSpeed = 16
	end
	UserInputService.MouseBehavior = Enum.MouseBehavior.Default
	local camera = workspace.CurrentCamera
	if before then
		camera.CFrame = before
		before = nil
	end
	camera.CameraType = Enum.CameraType.Custom
	if humanoid then
		camera.CameraSubject = humanoid
	end
	camera.FieldOfView = 70
	flying = false
	player:SetAttribute("Flying", false)
	if not watch then
		player:SetAttribute("Shout", "")
		player:SetAttribute("Shout", message)
	end
end

-- down: start in this direction instead of where you look. from: exactly from here (the rifle in your hands)
local function flyBullet(down: Vector3?, from: CFrame?): boolean
	local character = player.Character
	local head = character and character:FindFirstChild("Head") :: BasePart?
	local humanoid = character and character:FindFirstChildOfClass("Humanoid")
	if flying or not character or not head or not humanoid or humanoid.Health <= 0 then
		return false
	end
	flying = true
	Shot.drag = Vector2.zero
	player:SetAttribute("Flying", true)
	ground.Enabled = false
	flight.Enabled = true
	humanoid.WalkSpeed = 0
	local camera = workspace.CurrentCamera
	local look = down or camera.CFrame.LookVector
	-- The camera usually looks down at you, so start level or the bullet hits the ground at once
	local yaw, pitch = math.atan2(-look.X, -look.Z), math.max(0, math.asin(math.clamp(look.Y, -1, 1)))
	if from then
		pitch = math.asin(math.clamp(from.LookVector.Y, -1, 1))
		yaw = math.atan2(-from.LookVector.X, -from.LookVector.Z)
		before = from.Rotation + camera.CFrame.Position -- without the kick of the shot
	end
	local position = if from then from.Position else head.Position + CFrame.fromEulerAnglesYXZ(pitch, yaw, 0).LookVector * 2
	local skill = Skills.of(player:GetAttribute("Skill"))
	local fuel, uses, usedAt = FUEL * skill.fuel, skill.uses, os.clock() - Skills.ScanWait + 0.12
	local full = fuel
	local ghostUntil, wantSkill, thumb = 0, false, false
	local lost = player:GetAttribute("BulletLost")
	player:SetAttribute("SkillLeft", uses)
	player:SetAttribute("Tank", full)
	local level: number? = surface(position) -- in the water: slower, with bubbles
	local rings: { [number]: boolean }, passed = {}, 0 -- training rings in the lobby
	local training = player:GetAttribute("Map") == nil
	local steering = 0.0009 * (player:GetAttribute("Steering") or 5)
	camera.CameraType = Enum.CameraType.Scriptable

	local id = State.Equipped.Bullets
	local bullet = ModelLib.bullet(id)
	bullet.Name = "TestBullet"
	bullet:ScaleTo(0.45)
	bullet:PivotTo(CFrame.Angles(0, math.pi / 2, 0)) -- the tip looks forward
	local core = Instance.new("Part")
	core.Name = "Core"
	core.Anchored, core.CanCollide, core.CanQuery, core.CanTouch = true, false, false, false
	core.Transparency = 1
	core.Size = Vector3.one * 0.2
	core.CFrame = CFrame.identity
	core.Parent = bullet
	bullet.PrimaryPart = core
	bullet:PivotTo(CFrame.new(position) * CFrame.fromEulerAnglesYXZ(pitch, yaw, 0))
	Effects.flight(core, id)
	local bubbles = Effects.emitter(core, "ring", { Enabled = level ~= nil, Rate = 60, Color = ColorSequence.new(Color3.fromHex("e3f6fa")), LightEmission = 0.3, LightInfluence = 0.4, Lifetime = NumberRange.new(0.5, 1), Speed = NumberRange.new(0.5, 2.5), SpreadAngle = Vector2.new(180, 180), Acceleration = Vector3.new(0, 4, 0), Size = NumberSequence.new(0.16, 0.4), Transparency = Effects.fade(0.4) })
	hum = Sounds.loop("flight")
	if not from then
		Effects.muzzle(bullet:GetPivot() * CFrame.new(0, -0.2, -2), id)
	end
	local roll = 0
	bullet.Parent = workspace

	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.IgnoreWater = true -- bullets fly into the water and out of it
	local skip: { Instance } = { character, workspace:FindFirstChild("Smokes") :: any }
	for _, other in Players:GetPlayers() do -- bodies are checked by hand (touches)
		if other.Character then
			table.insert(skip, other.Character)
		end
	end
	for _, target in targets() do
		table.insert(skip, target.who)
	end
	params.FilterDescendantsInstances = skip
	if not training then
		remotes.Fire:FireServer(position, CFrame.fromEulerAnglesYXZ(pitch, yaw, 0).LookVector)
		sent = os.clock()
	end

	-- The skill -----------------------------------------------------------------
	local connection: RBXScriptConnection
	local function ready(): boolean -- 15 seconds between two skills; a second SCAN of the same bullet is free
		return uses < skill.uses or workspace:GetServerTimeNow() >= ((player:GetAttribute("SkillReady") or 0) :: number)
	end
	local function spend(at: Vector3, look: Vector3)
		if uses == skill.uses then
			player:SetAttribute("SkillReady", workspace:GetServerTimeNow() + Skills.Cooldown)
		end
		uses -= 1
		usedAt = os.clock()
		player:SetAttribute("SkillLeft", uses)
		if not training then
			remotes.Use:FireServer(at, look)
			sent = os.clock()
		end
	end
	local function around(at: Vector3, radius: number): { Model } -- the targets of the range
		local list = {}
		for _, dummy in dummyFolder:GetChildren() do
			if ((dummy :: Model):GetPivot().Position - at).Magnitude <= radius then
				table.insert(list, dummy :: Model)
			end
		end
		return list
	end
	local function useSkill(at: Vector3, look: Vector3): boolean -- true: the bullet is gone
		if uses < 1 or os.clock() - usedAt < Skills.ScanWait or not ready() then
			return false
		end
		spend(at, look)
		local name = skill.id
		if name == "blast" then
			SkillFX.blast(at, surface(at))
			Sounds.play("blast", at)
			Sounds.play("boom", at)
			local text = ""
			if training then
				text = "Boom!"
				for _, dummy in around(at, Skills.BlastRadius) do
					text = fell(dummy, id)
				end
			end
			-- step back so you see it
			local away = workspace:Raycast(at, -look * 20, params)
			local camera = workspace.CurrentCamera
			camera.CFrame = CFrame.lookAt(at - look * (if away then away.Distance * 0.9 else 20) + Vector3.new(0, if away then 0.5 else 5, 0), at)
			finish(text, bullet, connection, true)
			return true
		elseif name == "split" then
			SkillFX.split(at, look)
			Sounds.play("split")
			sideBullets(at, look, id, training)
			fuel = math.min(fuel, Skills.SplitFuel)
		elseif name == "ghost" then
			SkillFX.ghost(at)
			Sounds.play("ghost")
			ghostUntil = os.clock() + Skills.GhostTime
			vanish(bullet, true, false)
		elseif name == "scan" then
			SkillFX.scan(at)
			Sounds.play("scan")
			if training then
				local list = around(at, Skills.ScanRadius)
				for _, dummy in list do
					SkillFX.mark(dummy, Skills.ScanTime)
				end
				player:SetAttribute("Shout", #list .. " found")
			end
		elseif name == "shock" then -- the bullet flies on, a stunned enemy is an easy target
			SkillFX.shock(at, true)
			Sounds.play("shock", at)
			Sounds.play("thunder")
			if training then
				local list = around(at, Skills.ShockRadius)
				for _, dummy in list do
					SkillFX.stun(dummy, Skills.ShockTime)
				end
				player:SetAttribute("Shout", #list .. " stunned")
			end
		end
		return false
	end
	Shot.skill = function()
		wantSkill = true
	end
	connection = RunService.RenderStepped:Connect(function(dt)
		if humanoid.Health <= 0 or player:GetAttribute("Out") then
			finish("", bullet, connection)
			return
		end
		if player:GetAttribute("BulletLost") ~= lost then
			finish("Bullet lost", bullet, connection)
			return
		end
		UserInputService.MouseBehavior = Enum.MouseBehavior.LockCenter
		local mouse = UserInputService:GetMouseDelta()
		if Shot.drag ~= Vector2.zero then
			mouse += Shot.drag * 2.2
			Shot.drag = Vector2.zero
		end
		local side = (if left:GetState() then 1 else 0) - (if right:GetState() then 1 else 0)
		local limit = TURN * dt
		yaw += math.clamp(-mouse.X * steering, -limit, limit) + side * limit * 0.55
		pitch = math.clamp(pitch + math.clamp(-mouse.Y * steering, -limit, limit), -1.45, 1.45)
		local boosting, braking = skill.boost and (boost:GetState() or Shot.held.Boost == true), brake:GetState() or Shot.held.Brake == true
		local speed = if boosting then BOOST elseif braking then BRAKE else SPEED
		speed *= skill.speed * (if level then Water.Slow else 1)
		if hum then
			hum.PlaybackSpeed += ((if boosting then 1.55 elseif braking then 0.75 else 1.05) - hum.PlaybackSpeed) * math.min(1, dt * 5)
		end
		fuel -= dt * (if boosting then 1.6 else 1)
		local rotation = CFrame.fromEulerAnglesYXZ(pitch, yaw, 0)
		if ghostUntil > 0 and os.clock() > ghostUntil then
			ghostUntil = 0
			vanish(bullet, false, false)
			Sounds.play("unghost")
		end
		if Shot.held.Skill and not thumb then
			wantSkill = true
		end
		thumb = Shot.held.Skill == true
		if wantSkill then
			wantSkill = false
			if skill.auto or uses < 1 or not ready() then
				Sounds.play("no")
			elseif useSkill(position, rotation.LookVector) then
				return
			end
		end
		local step = rotation.LookVector * speed * dt
		local hit = workspace:Spherecast(position, 0.3, step, params)
		local target, touched = touches(position, if hit then hit.Position - position else step)
		if target and skill.id == "blast" and useSkill(touched, rotation.LookVector) then
			return
		end
		if target then
			Sounds.play("hit")
			Sounds.play("ding")
			remotes.Hit:FireServer(target.who, touched)
			camera.CFrame = CFrame.lookAt(touched - rotation.LookVector * 8 + Vector3.new(0, 2, 0), touched)
			Effects.hit(touched, id)
			finish("", bullet, connection, true)
			return
		end
		if hit then
			local dummy = hit.Instance:FindFirstAncestor("Dummy") :: Model?
			local clear = hit.Position + hit.Normal * 0.6
			if skill.id == "bounce" and uses > 0 and ready() and not dummy then
				local look = rotation.LookVector
				local new = look - 2 * look:Dot(hit.Normal) * hit.Normal
				position = clear
				yaw, pitch = math.atan2(-new.X, -new.Z), math.clamp(math.asin(math.clamp(new.Y, -1, 1)), -1.45, 1.45)
				spend(clear, new)
				SkillFX.bounce(hit.Position, hit.Normal)
				Sounds.play("bounce")
				return
			elseif skill.id == "blast" and useSkill(clear, rotation.LookVector) then
				return
			end
			-- step back so the whole hit is on the screen
			local away = workspace:Raycast(hit.Position + hit.Normal * 0.3, -rotation.LookVector * 9, params)
			camera.CFrame = CFrame.lookAt(hit.Position + hit.Normal * 0.3 - rotation.LookVector * (if away then away.Distance * 0.9 else 9), hit.Position)
			if dummy then
				finish(fell(dummy, id), bullet, connection, true)
			else
				Effects.wall(hit.Position, hit.Normal, id, if hit.Instance:IsA("BasePart") then hit.Instance.Color else Color3.new(0.6, 0.6, 0.6))
				Sounds.play("wall")
				finish(if training then "Hit a wall" else "", bullet, connection, true)
			end
			return
		end
		if training then
			for i, ring in Lobby.Rings do
				local before, after = ring:PointToObjectSpace(position), ring:PointToObjectSpace(position + step)
				if not rings[i] and before.Z * after.Z <= 0 and Vector2.new(after.X, after.Y).Magnitude < Lobby.RingRadius then
					rings[i] = true
					passed += 1
					Effects.ring(ring, id)
					player:SetAttribute("Shout", "Ring " .. passed .. " / " .. #Lobby.Rings)
				end
			end
		end
		local now = surface(position + step)
		if (now ~= nil) ~= (level ~= nil) then
			dip(position, position + step, (now or level) :: number)
			bubbles.Enabled = now ~= nil
		end
		level = now
		position += step
		if not training and os.clock() - sent > 1 / 18 then
			sent = os.clock()
			remotes.Move:FireServer(position, rotation.LookVector)
		end
		roll += dt * (if boosting then 16 else 9)
		bullet:PivotTo(CFrame.new(position) * rotation * CFrame.Angles(0, 0, roll))
		camera.CFrame = CFrame.new(position) * rotation * CFrame.new(0, 0.7, 3.2)
		camera.FieldOfView += ((if boosting then 84 else 72) - camera.FieldOfView) * math.min(1, dt * 6)
		player:SetAttribute("Fuel", math.max(fuel, 0))
		if fuel <= 0 then
			finish(if training then "Out of fuel" else "", bullet, connection)
		elseif (leave:GetState() or Shot.held.Leave) and fuel < full - 0.4 then
			finish("", bullet, connection)
		end
	end)
	return true
end
Shot.fly = function(from: CFrame): boolean
	return flyBullet(nil, from)
end

fire.Pressed:Connect(function()
	if player:GetAttribute("Holding") and Shot.trigger then
		Shot.trigger()
	elseif not player:GetAttribute("Map") then
		flyBullet()
	end
end)
player:GetAttributeChangedSignal("AskFly"):Connect(function()
	flyBullet(Lobby.RangeDirection)
end) -- the practice range asks for it
local function throwSmoke()
	if not flying and (player:GetAttribute("Smokes") or 0) > 0 then
		remotes.Smoke:FireServer(workspace.CurrentCamera.CFrame.LookVector)
	end
end
Shot.smoke = throwSmoke
smoke.Pressed:Connect(throwSmoke)
-- Left click (or E) while flying uses the skill
UserInputService.InputBegan:Connect(function(input)
	if flying and Shot.skill and (input.UserInputType == Enum.UserInputType.MouseButton1 or input.KeyCode == Enum.KeyCode.E or input.KeyCode == Enum.KeyCode.ButtonR2) then
		Shot.skill()
	end
end)

RunService.RenderStepped:Connect(function()
	local folder = workspace:FindFirstChild("Smokes")
	local inside = 0
	if folder then
		local eye = workspace.CurrentCamera.CFrame.Position
		for _, cloud in folder:GetChildren() do
			local center = cloud:GetAttribute("Center")
			if typeof(center) == "Vector3" then
				local ball = cloud:FindFirstChildWhichIsA("BasePart")
				local strength = if ball then 1 - ball.Transparency else 0
				inside = math.max(inside, math.clamp((13 - (eye - center).Magnitude) / 3, 0, 1) * strength)
			end
		end
	end
	fog.Visible = inside > 0.01
	fog.BackgroundTransparency = 1 - inside * 0.93
end)

placeDummies()

-- The bullets of the other players -----------------------------------------------------
type Ghost = { level: number?, model: Model, core: BasePart, at: Vector3, look: Vector3, goal: Vector3, id: string, heard: number, hidden: boolean, hum: Sound, near: boolean }
local ghosts: { [Player]: Ghost } = {}
local function gone(who: Player, at: Vector3?)
	local g = ghosts[who]
	if g then
		ghosts[who], Shot.ghosts[who] = nil, nil
		g.hum:Destroy()
		if at then
			Sounds.play("wall", at)
			Effects.wall(at, -g.look, g.id, Color3.new(0.6, 0.6, 0.6))
		end
		Effects.release(g.core)
		g.model:Destroy()
	end
end
remotes.Fire.OnClientEvent:Connect(function(who: Player, at: Vector3, look: Vector3, id: string)
	gone(who)
	local m = ModelLib.bullet(id)
	m.Name = "Ghost"
	m:ScaleTo(0.45)
	m:PivotTo(CFrame.Angles(0, math.pi / 2, 0))
	local core = Instance.new("Part")
	core.Name = "Core"
	core.Anchored, core.CanCollide, core.CanQuery, core.CanTouch = true, false, false, false
	core.Transparency, core.Size, core.CFrame = 1, Vector3.one * 0.2, CFrame.identity
	core.Parent = m
	m.PrimaryPart = core
	m:PivotTo(CFrame.lookAlong(at, look))
	Effects.muzzle(CFrame.lookAlong(at, look), id)
	Effects.flight(core, id)
	m.Parent = workspace
	ghosts[who] = { model = m, core = core, at = at, look = look, goal = at, id = id, heard = os.clock(), hidden = false, hum = Sounds.loop("flight", core), near = false }
end)
remotes.Move.OnClientEvent:Connect(function(who: Player, at: Vector3, look: Vector3)
	local g = ghosts[who]
	if g then
		if g.hidden then -- it is back
			g.hidden = false
			g.at = at
			vanish(g.model, false, true)
			g.hum.Volume = 0.8
		end
		g.goal, g.look, g.heard = at, look, os.clock()
	end
end)
remotes.Stop.OnClientEvent:Connect(function(who: Player, at: Vector3?)
	gone(who, at)
end)
RunService.PreRender:Connect(function(dt)
	for who, g in ghosts do
		if not who.Parent or os.clock() - g.heard > (if g.hidden then 4 else 3) then
			gone(who)
			continue
		end
		if g.hidden then
			continue
		end
		-- fly on between two messages, then slide to where it really is
		g.goal += g.look * SPEED * dt
		local last = g.at
		g.at = g.at:Lerp(g.goal, 1 - math.exp(-dt * 14))
		local level = surface(g.at)
		if (level ~= nil) ~= (g.level ~= nil) then
			dip(last, g.at, (level or g.level) :: number)
		end
		g.level = level
		local cf = CFrame.lookAlong(g.at, g.look)
		g.model:PivotTo(cf * CFrame.Angles(0, 0, os.clock() * 9 % 6.283))
		Shot.ghosts[who] = cf
		local far = (workspace.CurrentCamera.CFrame.Position - g.at).Magnitude
		if far < 14 and not g.near and not flying then -- it just missed you
			Sounds.play("whiz", g.at)
		end
		g.near = far < 14
	end
end)

-- Skills of the others, and what the server found out about yours --------------------------------------------------
remotes.Skill.OnClientEvent:Connect(function(who: Player, kind: string, at: Vector3, look: Vector3?, list: { Instance }?)
	local own = who == player
	if kind == "pop" then -- a side bullet hit somebody
		Effects.hit(at, "round")
		Sounds.play("hit", at)
		if own then
			Sounds.play("ding")
		end
		for _, pellet in pellets do
			if (pellet.at - at).Magnitude < 18 then
				pellet.gone = true
			end
		end
	elseif kind == "ghost" and not own then
		local g = ghosts[who]
		local friend = not player:GetAttribute("FreeForAll") and who:GetAttribute("Side") == player:GetAttribute("Side")
		SkillFX.ghost(at)
		Sounds.play("ghost", at)
		if g and not friend and not player:GetAttribute("Out") then
			g.hidden = true
			g.hum.Volume = 0
			vanish(g.model, true, true)
		end
	elseif kind == "split" and not own and look then
		SkillFX.split(at, look)
		Sounds.play("split", at)
		sideBullets(at, look, if ghosts[who] then ghosts[who].id else "round", false)
	elseif kind == "bounce" and not own and look then
		SkillFX.bounce(at, look)
		Sounds.play("bounce", at)
	elseif kind == "scan" then
		if not own then
			SkillFX.scan(at)
			Sounds.play("scan", at)
		end
		if list and #list > 0 then
			for _, thing in list do
				SkillFX.mark(thing, Skills.ScanTime)
			end
			Sounds.play("found")
		end
		if own then
			player:SetAttribute("Shout", "")
			player:SetAttribute("Shout", if list and #list > 0 then #list .. " found" else "Nobody here")
		end
	elseif kind == "blast" and not own then
		SkillFX.blast(at, surface(at))
		Sounds.play("blast", at)
		Sounds.play("boom", at)
	elseif kind == "shock" then
		if not own then
			SkillFX.shock(at, false)
			Sounds.play("shock", at)
			Sounds.play("thunder", at)
		end
		for _, thing in list or {} do
			if thing ~= player.Character then -- your own stun is the torn picture below
				SkillFX.stun(thing :: Model, Skills.ShockTime)
			end
		end
		if own then
			player:SetAttribute("Shout", "")
			player:SetAttribute("Shout", if list and #list > 0 then #list .. " stunned" else "Nobody here")
		end
	end
end)

-- A smoke grenade opens
task.spawn(function()
	workspace:WaitForChild("Smokes").ChildAdded:Connect(function(cloud)
		task.wait()
		local center = cloud:GetAttribute("Center")
		if typeof(center) == "Vector3" then
			Sounds.play("smoke", center)
			Boom.cloud(center, Smoke.Radius, Smoke.Duration)
		end
	end)
end)

-- SHOCK: you are stunned for a moment (no walking, no shooting), the picture is torn
local static = Instance.new("Frame")
static.Name = "Static"
static.Size = UDim2.fromScale(1, 1)
static.BackgroundColor3 = Color3.fromRGB(120, 60, 200)
static.BackgroundTransparency = 1
static.BorderSizePixel = 0
static.Visible = false
static.Parent = gui
local stripes: { Frame } = {}
for i = 1, 7 do
	local stripe = Instance.new("Frame")
	stripe.BorderSizePixel = 0
	stripe.BackgroundColor3 = if i % 2 == 0 then Color3.fromRGB(230, 205, 255) else Color3.fromRGB(150, 90, 255)
	stripe.Parent = static
	stripes[i] = stripe
end
player:GetAttributeChangedSignal("Jammed"):Connect(function()
	local stop = player:GetAttribute("Jammed")
	if typeof(stop) ~= "number" or stop <= workspace:GetServerTimeNow() or static.Visible then
		return
	end
	static.Visible = true
	Sounds.play("jammed")
	Sounds.play("static")
	player:SetAttribute("Shout", "")
	player:SetAttribute("Shout", "Stunned")
	while workspace:GetServerTimeNow() < ((player:GetAttribute("Jammed") or 0) :: number) do
		local q = math.clamp((((player:GetAttribute("Jammed") or 0) :: number) - workspace:GetServerTimeNow()) / Skills.ShockTime, 0, 1)
		static.BackgroundTransparency = 0.94 - 0.12 * q
		for _, stripe in stripes do
			stripe.Position = UDim2.fromScale((math.random() - 0.5) * 0.3, math.random())
			stripe.Size = UDim2.new(1.3, 0, 0, math.random(1, 7))
			stripe.BackgroundTransparency = 1 - math.random() * 0.4 * q
		end
		task.wait(0.05)
	end
	static.Visible = false
end)
