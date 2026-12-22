--!strict
-- PROTOTYPE: smoke throw, hidden dummies and a test bullet you can steer. Runs in Studio only.
-- The HUD (Hud.client) shows what this script writes into the player's attributes: Flying, Fuel, Shout.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")

if not RunService:IsStudio() then
	return
end

local player = Players.LocalPlayer
local remotes = ReplicatedStorage:WaitForChild("MapTest")
local MapBuilder = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("Maps"):WaitForChild("MapBuilder"))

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
	if typeof(index) ~= "number" then
		return
	end
	local spots = table.clone(MapBuilder.Data[index].Hides)
	Random.new():Shuffle(spots)
	for i = 1, math.min(DUMMIES, #spots) do
		local s = spots[i]
		local dummy = Instance.new("Model")
		dummy.Name = "Dummy"
		local base = CFrame.new(MapBuilder.origin(index) + Vector3.new(s[1], s[2], s[3])) * CFrame.Angles(0, math.rad(s[4]), 0)
		for _, piece in { { Vector3.new(2, 3.4, 1.2), 1.7, Color3.fromRGB(255, 69, 69) }, { Vector3.new(1.3, 1.3, 1.3), 4.05, Color3.fromRGB(255, 214, 170) } } do
			local part = Instance.new("Part")
			part.Size = piece[1] :: Vector3
			part.CFrame = base * CFrame.new(0, piece[2] :: number, 0)
			part.Color = piece[3] :: Color3
			part.Anchored = true
			part.CanCollide = false
			part.Material = Enum.Material.SmoothPlastic
			part.Parent = dummy
		end
		dummy.Parent = dummyFolder
	end
end
player:GetAttributeChangedSignal("Round"):Connect(placeDummies)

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

local function finish(message: string, bullet: BasePart, connection: RBXScriptConnection)
	connection:Disconnect()
	bullet:Destroy()
	flight.Enabled = false
	ground.Enabled = true
	local character = player.Character
	local humanoid = character and character:FindFirstChildOfClass("Humanoid")
	if humanoid then
		humanoid.WalkSpeed = 16
	end
	UserInputService.MouseBehavior = Enum.MouseBehavior.Default
	local camera = workspace.CurrentCamera
	camera.CameraType = Enum.CameraType.Custom
	if humanoid then
		camera.CameraSubject = humanoid
	end
	camera.FieldOfView = 70
	flying = false
	player:SetAttribute("Flying", false)
	player:SetAttribute("Shout", "")
	player:SetAttribute("Shout", message)
end

local function flyBullet()
	local character = player.Character
	local head = character and character:FindFirstChild("Head") :: BasePart?
	local humanoid = character and character:FindFirstChildOfClass("Humanoid")
	if flying or not character or not head or not humanoid or humanoid.Health <= 0 then
		return
	end
	flying = true
	player:SetAttribute("Flying", true)
	ground.Enabled = false
	flight.Enabled = true
	humanoid.WalkSpeed = 0
	local camera = workspace.CurrentCamera
	local look = camera.CFrame.LookVector
	-- The camera usually looks down at you, so start level or the bullet hits the ground at once
	local yaw, pitch = math.atan2(-look.X, -look.Z), math.max(0, math.asin(math.clamp(look.Y, -1, 1)))
	local position = head.Position + CFrame.fromEulerAnglesYXZ(pitch, yaw, 0).LookVector * 2
	local fuel = FUEL
	local steering = 0.0009 * (player:GetAttribute("Steering") or 5)
	camera.CameraType = Enum.CameraType.Scriptable

	local bullet = Instance.new("Part")
	bullet.Name = "TestBullet"
	bullet.Size = Vector3.new(0.35, 0.35, 1.4)
	bullet.Color = Color3.fromRGB(255, 190, 70)
	bullet.Material = Enum.Material.SmoothPlastic
	bullet.Anchored = true
	bullet.CanCollide = false
	bullet.CanQuery = false
	bullet.Position = position
	local a0, a1 = Instance.new("Attachment"), Instance.new("Attachment")
	a0.Position, a1.Position = Vector3.new(0, 0.15, 0.7), Vector3.new(0, -0.15, 0.7)
	a0.Parent, a1.Parent = bullet, bullet
	local trail = Instance.new("Trail")
	trail.Attachment0, trail.Attachment1 = a0, a1
	trail.Lifetime = 1.2
	trail.Color = ColorSequence.new(Color3.fromRGB(255, 205, 120), Color3.fromRGB(255, 140, 60))
	trail.Transparency = NumberSequence.new(0.45, 1)
	trail.Parent = bullet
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
			local dummy = hit.Instance:FindFirstAncestor("Dummy")
			if dummy then
				dummy:Destroy()
				found += 1
				finish(if found >= DUMMIES then "All found!" else "Hit! " .. found .. " / " .. DUMMIES, bullet, connection)
			else
				finish("Hit a wall", bullet, connection)
			end
			return
		end
		position += step
		bullet.CFrame = CFrame.new(position) * rotation
		camera.CFrame = CFrame.new(position) * rotation * CFrame.new(0, 0.7, 3.2)
		camera.FieldOfView += ((if boosting then 84 else 72) - camera.FieldOfView) * math.min(1, dt * 6)
		player:SetAttribute("Fuel", math.max(fuel, 0))
		if fuel <= 0 then
			finish("Out of fuel", bullet, connection)
		elseif leave:GetState() and fuel < FUEL - 0.4 then
			finish("", bullet, connection)
		end
	end)
end

fire.Pressed:Connect(flyBullet)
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

if player:GetAttribute("Round") then
	placeDummies()
end
