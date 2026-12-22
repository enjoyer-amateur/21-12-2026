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
local Effects = require(script.Parent:WaitForChild("Effects"))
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
fog.BackgroundColor3 = Color3.fromRGB(214, 220, 227)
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
local before: CFrame? = nil -- where you looked when you fired

local function finish(message: string, bullet: Model, connection: RBXScriptConnection, watch: boolean?)
	if not flying then
		return
	end
	connection:Disconnect()
	if player:GetAttribute("Map") then
		remotes.Stop:FireServer((bullet.PrimaryPart :: BasePart).Position)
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
		before = camera.CFrame
	end
	local position = if from then from.Position else head.Position + CFrame.fromEulerAnglesYXZ(pitch, yaw, 0).LookVector * 2
	local fuel = FUEL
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
	if not from then
		Effects.muzzle(bullet:GetPivot() * CFrame.new(0, -0.2, -2), id)
	end
	local roll = 0
	bullet.Parent = workspace

	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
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

	local connection: RBXScriptConnection
	connection = RunService.RenderStepped:Connect(function(dt)
		if humanoid.Health <= 0 or player:GetAttribute("Out") then
			finish("", bullet, connection)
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
		local boosting, braking = boost:GetState() or Shot.held.Boost == true, brake:GetState() or Shot.held.Brake == true
		local speed = if boosting then BOOST elseif braking then BRAKE else SPEED
		fuel -= dt * (if boosting then 1.6 else 1)
		local rotation = CFrame.fromEulerAnglesYXZ(pitch, yaw, 0)
		local step = rotation.LookVector * speed * dt
		local hit = workspace:Spherecast(position, 0.3, step, params)
		local target, touched = touches(position, if hit then hit.Position - position else step)
		if target then
			remotes.Hit:FireServer(target.who, touched)
			camera.CFrame = CFrame.lookAt(touched - rotation.LookVector * 8 + Vector3.new(0, 2, 0), touched)
			Effects.hit(touched, id)
			finish("", bullet, connection, true)
			return
		end
		if hit then
			local dummy = hit.Instance:FindFirstAncestor("Dummy") :: Model?
			-- step back so the whole hit is on the screen
			local away = workspace:Raycast(hit.Position + hit.Normal * 0.3, -rotation.LookVector * 9, params)
			camera.CFrame = CFrame.lookAt(hit.Position + hit.Normal * 0.3 - rotation.LookVector * (if away then away.Distance * 0.9 else 9), hit.Position)
			if dummy then
				Effects.hit(hit.Position, id)
				dummy:Destroy()
				found += 1
				if found >= DUMMIES then
					task.delay(2, placeDummies) -- practice again
				end
				finish(if found >= DUMMIES then "All found!" else "Hit! " .. found .. " / " .. DUMMIES, bullet, connection, true)
			else
				Effects.wall(hit.Position, hit.Normal, id, if hit.Instance:IsA("BasePart") then hit.Instance.Color else Color3.new(0.6, 0.6, 0.6))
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
		elseif (leave:GetState() or Shot.held.Leave) and fuel < FUEL - 0.4 then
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
type Ghost = { model: Model, core: BasePart, at: Vector3, look: Vector3, goal: Vector3, id: string, heard: number }
local ghosts: { [Player]: Ghost } = {}
local function gone(who: Player, at: Vector3?)
	local g = ghosts[who]
	if g then
		ghosts[who], Shot.ghosts[who] = nil, nil
		if at then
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
	ghosts[who] = { model = m, core = core, at = at, look = look, goal = at, id = id, heard = os.clock() }
end)
remotes.Move.OnClientEvent:Connect(function(who: Player, at: Vector3, look: Vector3)
	local g = ghosts[who]
	if g then
		g.goal, g.look, g.heard = at, look, os.clock()
	end
end)
remotes.Stop.OnClientEvent:Connect(function(who: Player, at: Vector3?)
	gone(who, at)
end)
RunService.PreRender:Connect(function(dt)
	for who, g in ghosts do
		if not who.Parent or os.clock() - g.heard > 3 then
			gone(who)
			continue
		end
		-- fly on between two messages, then slide to where it really is
		g.goal += g.look * SPEED * dt
		g.at = g.at:Lerp(g.goal, 1 - math.exp(-dt * 14))
		local cf = CFrame.lookAlong(g.at, g.look)
		g.model:PivotTo(cf * CFrame.Angles(0, 0, os.clock() * 9 % 6.283))
		Shot.ghosts[who] = cf
	end
end)
