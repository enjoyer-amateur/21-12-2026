--!strict
-- PROTOTYPE: smoke throw, hidden dummies and a test bullet you can steer. Runs in Studio, and in the real game while Shared/Test is on.
-- The HUD (Hud.client) shows what this script writes into the player's attributes: Flying, Fuel, Shout.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")

if not RunService:IsStudio() and not (require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("Test")) :: any).On then
	return
end

local player = Players.LocalPlayer
local remotes = ReplicatedStorage:WaitForChild("MapTest")
local MapBuilder = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("Maps"):WaitForChild("MapBuilder"))

local Lobby = require(ReplicatedStorage.Shared:WaitForChild("Lobby"):WaitForChild("LobbyConfig"))

local ModelLib = require(ReplicatedStorage.Shared:WaitForChild("ModelLib"))
local Effects = require(script.Parent:WaitForChild("Effects"))
local Shot = require(script.Parent:WaitForChild("Shot"))
local State = require(script.Parent:WaitForChild("UI"):WaitForChild("State"))

local DUMMIES = 6
local FUEL, SPEED, BOOST, BRAKE = 6, 90, 150, 45
local TURN = math.rad(170) -- fastest turn per second

-- Screen ------------------------------------------------------------------
local gui = Instance.new("ScreenGui")
gui.Name = "MapTest"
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

local function placeDummies()
	dummyFolder:ClearAllChildren()
	found = 0
	local index = player:GetAttribute("Map")
	local places: { CFrame } = {}
	if typeof(index) == "number" then
		local spots = table.clone(MapBuilder.Data[index].Hides)
		Random.new():Shuffle(spots)
		for i = 1, math.min(DUMMIES, #spots) do
			local s = spots[i]
			places[i] = CFrame.new(MapBuilder.origin(index) + Vector3.new(s[1], s[2], s[3])) * CFrame.Angles(0, math.rad(s[4]), 0)
		end
	else -- in the lobby they stand on the practice range
		places = table.clone(Lobby.Targets)
	end
	for _, base in places do
		local dummy: Model
		if typeof(index) == "number" then -- somebody hiding
			dummy = ModelLib.figure("recruit")
			dummy:PivotTo(base * CFrame.new(0, 2.8, 0))
		else
			dummy = ModelLib.prop("Target", base, { Post = Color3.fromHex("343a4e"), White = Color3.fromHex("fafaff"), Red = Color3.fromHex("f24552") })
		end
		dummy.Name = "Dummy"
		for _, piece in dummy:GetChildren() do
			(piece :: BasePart).CanQuery = true -- so the bullet can hit it
		end
		dummy.Parent = dummyFolder
	end
end
player:GetAttributeChangedSignal("Round"):Connect(placeDummies)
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

-- Bullet ------------------------------------------------------------------------
local flying = false
local before: CFrame? = nil -- where you looked when you fired

local function finish(message: string, bullet: Model, connection: RBXScriptConnection, watch: boolean?)
	if not flying then
		return
	end
	connection:Disconnect()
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
	params.FilterDescendantsInstances = { character, workspace:FindFirstChild("Smokes") :: any }

	local connection: RBXScriptConnection
	connection = RunService.RenderStepped:Connect(function(dt)
		if humanoid.Health <= 0 then
			finish("", bullet, connection)
			return
		end
		UserInputService.MouseBehavior = Enum.MouseBehavior.LockCenter
		local mouse = UserInputService:GetMouseDelta()
		local side = (if left:GetState() then 1 else 0) - (if right:GetState() then 1 else 0)
		local limit = TURN * dt
		yaw += math.clamp(-mouse.X * steering, -limit, limit) + side * limit * 0.55
		pitch = math.clamp(pitch + math.clamp(-mouse.Y * steering, -limit, limit), -1.45, 1.45)
		local boosting, braking = boost:GetState(), brake:GetState()
		local speed = if boosting then BOOST elseif braking then BRAKE else SPEED
		fuel -= dt * (if boosting then 1.6 else 1)
		local rotation = CFrame.fromEulerAnglesYXZ(pitch, yaw, 0)
		local step = rotation.LookVector * speed * dt
		local hit = workspace:Spherecast(position, 0.3, step, params)
		if hit then
			local dummy = hit.Instance:FindFirstAncestor("Dummy") :: Model?
			-- step back so the whole hit is on the screen
			local away = workspace:Raycast(hit.Position + hit.Normal * 0.3, -rotation.LookVector * 9, params)
			camera.CFrame = CFrame.lookAt(hit.Position + hit.Normal * 0.3 - rotation.LookVector * (if away then away.Distance * 0.9 else 9), hit.Position)
			if dummy then
				Effects.hit(hit.Position, id)
				dummy:Destroy()
				found += 1
				if found >= DUMMIES and not player:GetAttribute("Map") then
					task.delay(2, placeDummies) -- practice again
				end
				finish(if found >= DUMMIES then "All found!" else "Hit! " .. found .. " / " .. DUMMIES, bullet, connection, true)
			else
				Effects.wall(hit.Position, hit.Normal, id, if hit.Instance:IsA("BasePart") then hit.Instance.Color else Color3.new(0.6, 0.6, 0.6))
				finish("Hit a wall", bullet, connection, true)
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
		roll += dt * (if boosting then 16 else 9)
		bullet:PivotTo(CFrame.new(position) * rotation * CFrame.Angles(0, 0, roll))
		camera.CFrame = CFrame.new(position) * rotation * CFrame.new(0, 0.7, 3.2)
		camera.FieldOfView += ((if boosting then 84 else 72) - camera.FieldOfView) * math.min(1, dt * 6)
		player:SetAttribute("Fuel", math.max(fuel, 0))
		if fuel <= 0 then
			finish("Out of fuel", bullet, connection)
		elseif leave:GetState() and fuel < FUEL - 0.4 then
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
	else
		flyBullet()
	end
end)
player:GetAttributeChangedSignal("AskFly"):Connect(function()
	flyBullet(Lobby.RangeDirection)
end) -- the practice range asks for it
smoke.Pressed:Connect(function()
	if not flying and (player:GetAttribute("Smokes") or 0) > 0 then
		remotes.ThrowSmoke:FireServer(workspace.CurrentCamera.CFrame.LookVector)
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
