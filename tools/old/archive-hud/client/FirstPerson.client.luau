--!strict
-- The rifle in your hands. In a match and on the practice range you look through your own eyes:
-- left click or F = fire, right click = scope, then you fly the bullet and come back to the rifle.
-- Everything here is only on your screen; the others see the rifle through Looks.client.
local Players = game:GetService("Players")
local ProximityPromptService = game:GetService("ProximityPromptService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local SoundService = game:GetService("SoundService")
local Debris = game:GetService("Debris")
local UserInputService = game:GetService("UserInputService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local ModelLib = require(Shared:WaitForChild("ModelLib"))
local Skins = require(Shared:WaitForChild("Skins")) :: any
local Lobby = require(Shared:WaitForChild("Lobby"):WaitForChild("LobbyConfig"))
local Effects = require(script.Parent:WaitForChild("Effects"))
local Shot = require(script.Parent:WaitForChild("Shot"))
local UI = script.Parent:WaitForChild("UI")
local State = require(UI:WaitForChild("State"))
local Windows = require(UI:WaitForChild("Windows"))

local player = Players.LocalPlayer

-- Numbers to play with --------------------------------------------------------------------
local SIZE = 0.36 -- of the rifle model
local FOV, SCOPE_FOV = 70, 20
local AIM_TIME = 0.24 -- seconds until you look through the scope
local BOLT_TIME = 1.15 -- working the bolt after a shot
local HIP = Vector3.new(0.6, -0.64, -1.38) -- where the grip is, seen from the eye
-- places on the rifle, in its own size (barrel to +X)
local GRIP, EYE, MUZZLE, PORT = Vector3.new(-1.85, -0.75, 0), Vector3.new(-1.74, 0.61, 0), Vector3.new(8.5, 0.16, 0), Vector3.new(0.1, 0.2, -0.3)
local FORWARD = CFrame.Angles(0, math.pi / 2, 0) -- the rifle's +X becomes "ahead"
local HIP_AT = CFrame.new(HIP) * CFrame.Angles(math.rad(1.5), math.rad(3), 0) * FORWARD * CFrame.new(-GRIP * SIZE)
local AIM_AT = CFrame.new(0, 0, -0.62) * FORWARD * CFrame.new(-EYE * SIZE)

local SOUNDS = { shot = { 98063753863205, 0.55 }, bolt = { 70392613645756, 0.5 } } -- free store sounds, placeholders
local sounds: { [string]: Sound } = {}
for name, s in SOUNDS do
	local sound = Instance.new("Sound")
	sound.Name = "Rifle " .. name
	sound.SoundId = "rbxassetid://" .. string.format("%d", s[1])
	sound.Volume = s[2]
	sound.Parent = SoundService
	sounds[name] = sound
end

-- Scope picture and the small point in the middle --------------------------------------------
local gui = Instance.new("ScreenGui")
gui.Name = "Rifle"
gui.ResetOnSpawn = false
gui.IgnoreGuiInset = true
gui.DisplayOrder = 3
gui.Parent = player:WaitForChild("PlayerGui")
local function frame(parent: Instance, props: { [string]: any }): Frame
	local f = Instance.new("Frame")
	f.BorderSizePixel = 0
	f.BackgroundColor3 = Color3.new()
	for name, value in props do
		(f :: any)[name] = value
	end
	f.Parent = parent
	return f
end
local dot = frame(gui, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromOffset(6, 6), BackgroundColor3 = Color3.new(1, 1, 1), Visible = false })
Instance.new("UICorner", dot).CornerRadius = UDim.new(1, 0)
local dotEdge = Instance.new("UIStroke")
dotEdge.Thickness = 1.5
dotEdge.Transparency = 0.35
dotEdge.Parent = dot
local scope = frame(gui, { Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1, Visible = false })
local glass = frame(scope, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(0.9, 0.9), BackgroundTransparency = 0.95 })
local square = Instance.new("UIAspectRatioConstraint")
square.Parent = glass
Instance.new("UICorner", glass).CornerRadius = UDim.new(1, 0)
local tube = Instance.new("UIStroke") -- black all round
tube.Thickness = 1400
tube.Parent = glass
local edge = frame(scope, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(0.9, 0.9), BackgroundTransparency = 1 })
Instance.new("UIAspectRatioConstraint", edge)
Instance.new("UICorner", edge).CornerRadius = UDim.new(1, 0)
local rim = Instance.new("UIStroke")
rim.Thickness = 5
rim.Transparency = 0.25
rim.Parent = edge
for i = 1, 4 do -- thick bars that end in a fine cross
	local flat = i <= 2
	local s = if i % 2 == 0 then 1 else -1
	frame(edge, { AnchorPoint = Vector2.new(0.5, 0.5), Position = if flat then UDim2.fromScale(0.5 + s * 0.375, 0.5) else UDim2.fromScale(0.5, 0.5 + s * 0.375), Size = if flat then UDim2.new(0.25, 0, 0, 5) else UDim2.new(0, 5, 0.25, 0) })
	frame(edge, { AnchorPoint = Vector2.new(0.5, 0.5), Position = if flat then UDim2.fromScale(0.5 + s * 0.13, 0.5) else UDim2.fromScale(0.5, 0.5 + s * 0.13), Size = if flat then UDim2.new(0.23, 0, 0, 1) else UDim2.new(0, 1, 0.23, 0) })
	for n = 1, 3 do
		frame(edge, { AnchorPoint = Vector2.new(0.5, 0.5), Position = if flat then UDim2.fromScale(0.5 + s * n * 0.06, 0.5) else UDim2.fromScale(0.5, 0.5 + s * n * 0.06), Size = if flat then UDim2.fromOffset(2, 9) else UDim2.fromOffset(9, 2) })
	end
end
local point = frame(edge, { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromOffset(5, 5) })
Instance.new("UICorner", point).CornerRadius = UDim.new(1, 0)

-- Rifle and arms ---------------------------------------------------------------------------
type Piece = { part: BasePart, from: string, rel: CFrame }
type Hands = { rifle: Model, arms: Model?, pieces: { Piece }, id: string, outfit: string }
local hands: Hands? = nil

local function drop()
	if hands then
		hands.rifle:Destroy()
		if hands.arms then
			hands.arms:Destroy()
		end
		hands = nil
	end
end

local function quiet(model: Model)
	for _, d in model:GetDescendants() do
		if d:IsA("BasePart") then
			d.Anchored, d.CanCollide, d.CanQuery, d.CanTouch, d.CastShadow = true, false, false, false, false
		end
	end
end

-- Sleeve, glove and strap for every outfit
local DRESS: { [string]: { string } } = {
	none = { "59654a", "3d424e", "c9802f" }, blazer = { "26262f", "17171d", "b9bcc8" }, vest = { "e2e2ea", "1c1c23", "b9bac6" }, pilgrim = { "26262f", "cfc9c6", "8b8e9c" },
	arcane = { "26262f", "17171d", "a566ff" }, ringwarden = { "26262f", "2b2c35", "c9ccd8" }, bloodletter = { "26262f", "17171d", "a02a31" }, clockwork = { "26262f", "d6d6de", "e2b25a" },
	cascade = { "26262f", "241a36", "9a5cf5" }, ember = { "211a20", "17121a", "ff2b3c" }, violet = { "24202e", "17171d", "9a5cf5" }, tempest = { "26262f", "e9e6e6", "dcb271" },
}
local TURN = CFrame.Angles(0, math.pi, 0):Inverse() -- props look to -Z, the rifle doesn't
local function build()
	drop()
	local id, outfit = State.Equipped.Rifles, State.Equipped.Players
	local rifle = ModelLib.rifle(id)
	rifle.Name = "Rifle"
	rifle.WorldPivot = CFrame.identity
	rifle:ScaleTo(SIZE)
	quiet(rifle)
	-- gloves that really hold the rifle, sleeves in the colours of your outfit (models HandL and HandR, drawn on the rifle)
	local colors = DRESS[outfit] or DRESS.none
	local arms = Instance.new("Model")
	arms.Name = "Arms"
	local pieces: { Piece } = {}
	for _, side in { "HandL", "HandR" } do
		local hand = ModelLib.prop(side, TURN, { Sleeve = Color3.fromHex(colors[1]), Glove = Color3.fromHex(colors[2]), Trim = Color3.fromHex(colors[3]) }, nil, SIZE)
		for _, part in hand:GetChildren() do
			if part:IsA("BasePart") then
				part.Material = if string.find(part.Name, "Sleeve") then Enum.Material.Fabric elseif string.find(part.Name, "Glove") then Enum.Material.Leather else Enum.Material.SmoothPlastic
				table.insert(pieces, { part = part, from = side, rel = part.CFrame })
				part.Parent = arms
			end
		end
		hand:Destroy()
	end
	quiet(arms)
	-- the best rifles glow a little at the muzzle, never in front of your eyes
	local skin = Skins.Rifles[id]
	if skin and skin.glow and skin.muzzle == false then
		local tip = Instance.new("Part")
		tip.Name = "Tip"
		tip.Anchored, tip.CanCollide, tip.CanQuery, tip.CanTouch, tip.Transparency = true, false, false, false, 1
		tip.Size = Vector3.new(0.5, 0.12, 0.12)
		tip.CFrame = CFrame.new((MUZZLE - Vector3.new(0.9, 0, 0)) * SIZE)
		tip.Parent = rifle
		local c = skin.glow[2] :: Color3
		Effects.flames(tip, { c:Lerp(Color3.new(1, 1, 1), 0.7), c, c:Lerp(Color3.new(), 0.3) }, { power = 0.7, size = 0.2, up = 1.2, shine = 0 })
	end
	hands = { rifle = rifle, arms = arms, pieces = pieces, id = id, outfit = outfit }
end

-- What is going on ---------------------------------------------------------------------------
local active = false
local aiming, aim = false, 0 -- wanted, and how far (0 hip, 1 scope)
local kick, kickSide, bolt, shotAt = 0, 0, 0, 0
local sway, bob, swing = Vector2.zero, 0, Vector2.zero
local wasFlying = false
local running = 0 -- 0 walking, 1 running: the rifle comes down and swings
local recoil = CFrame.identity -- what the last shot adds to the camera right now
local function body(fade: number) -- your own body: seen from the bullet, not through your own eyes
	for _, d in if player.Character then player.Character:GetDescendants() else {} do
		if d:IsA("BasePart") then
			d.LocalTransparencyModifier = fade
		end
	end
end

local function alive(): Humanoid?
	local character = player.Character
	local humanoid = character and character:FindFirstChildOfClass("Humanoid")
	return if humanoid and humanoid.Health > 0 then humanoid else nil
end

local function leave()
	if not active then
		return
	end
	active = false
	drop()
	aiming, aim = false, 0
	dot.Visible, scope.Visible = false, false
	UserInputService.MouseDeltaSensitivity = 1
	UserInputService.MouseIconEnabled = true
	player.CameraMode = Enum.CameraMode.Classic
	player.CameraMinZoomDistance = 12 -- step back out of the head
	task.delay(0.1, function()
		if not active then
			player.CameraMinZoomDistance = 0.5
		end
	end)
	workspace.CurrentCamera.FieldOfView = FOV
	player:SetAttribute("Holding", false)
	player:SetAttribute("Aiming", nil)
	ProximityPromptService.Enabled = true
end
local function enter()
	if active then
		return
	end
	active = true
	build()
	bolt, kick = 0.6, 0 -- comes up into view
	player.CameraMode = Enum.CameraMode.LockFirstPerson
	player:SetAttribute("Holding", true)
	ProximityPromptService.Enabled = false -- a prompt in the middle of the screen would swallow the click
end

local function trigger()
	local h = hands
	if player:GetAttribute("Map") and player:GetAttribute("Armed") ~= "fire" then
		return
	end
	if (player:GetAttribute("Jammed") or 0) > workspace:GetServerTimeNow() then
		return
	end
	if not active or not h or player:GetAttribute("Flying") or Windows.isOpen() or bolt > 0 or os.clock() - shotAt < 0.4 or not Shot.fly then
		return
	end
	shotAt = os.clock()
	local camera = workspace.CurrentCamera
	local look = camera.CFrame * recoil:Inverse() -- exactly where the cross was when you clicked
	kick, kickSide = 1, math.random() - 0.5
	sounds.shot.PlaybackSpeed = 0.96 + math.random() * 0.08
	sounds.shot:Play()
	Effects.muzzle(h.rifle:GetPivot() * CFrame.new(MUZZLE * SIZE) * CFrame.Angles(0, -math.pi / 2, 0), State.Equipped.Bullets)
	task.wait(0.12) -- feel the kick first
	local params = RaycastParams.new()
	params.FilterDescendantsInstances = { player.Character :: any }
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.IgnoreWater = true -- you can shoot while you swim
	local wall = workspace:Raycast(look.Position, look.LookVector * 3, params)
	local start = look + look.LookVector * (if wall then math.max(wall.Distance - 0.6, 0) else 2.4)
	Shot.fly(start)
end
Shot.trigger = trigger
Shot.scope = function() -- button on phones: once on, once off
	if active and not player:GetAttribute("Flying") then
		aiming = not aiming
	end
end

UserInputService.InputBegan:Connect(function(input, used)
	if not active or used or player:GetAttribute("Flying") then
		return
	end
	if input.UserInputType == Enum.UserInputType.MouseButton1 or input.KeyCode == Enum.KeyCode.ButtonR2 then
		trigger()
	elseif input.UserInputType == Enum.UserInputType.MouseButton2 or input.KeyCode == Enum.KeyCode.ButtonL2 then
		aiming = true
	end
end)
UserInputService.InputEnded:Connect(function(input)
	if input.UserInputType == Enum.UserInputType.MouseButton2 or input.KeyCode == Enum.KeyCode.ButtonL2 then
		aiming = false
	end
end)

player:GetAttributeChangedSignal("Practice"):Connect(function()
	local character = player.Character
	local root = character and character:FindFirstChild("HumanoidRootPart") :: BasePart?
	if character and root and not player:GetAttribute("Practice") and not player:GetAttribute("Map") then
		local inside = root.Anchored
		root.Anchored = false
		if inside then -- out again, in front of the closed range, looking at the plaza
			local door = Lobby.Doors[player:GetAttribute("Booth") or 3] or Lobby.Doors[3]
			character:PivotTo(door + Vector3.new(0, 4, 0))
			local camera = workspace.CurrentCamera
			camera.CFrame = CFrame.lookAlong(camera.CFrame.Position, door.LookVector)
		end
	end
	local humanoid = character and character:FindFirstChildOfClass("Humanoid")
	if player:GetAttribute("Practice") and character and root and humanoid then -- step into the booth and look down the lane. You stay there until you leave
		root.Anchored = true
		local base = Lobby.Booths[player:GetAttribute("Booth") or 3] or Lobby.Booths[3]
		local spot = Vector3.new(base.X, base.Y + 0.68 + humanoid.HipHeight + root.Size.Y / 2, base.Z)
		character:PivotTo(CFrame.lookAt(spot, spot + Lobby.RangeDirection))
		local camera = workspace.CurrentCamera
		camera.CFrame = CFrame.lookAt(camera.CFrame.Position, camera.CFrame.Position + Lobby.RangeDirection)
	end
end)
State.Changed:Connect(function() -- changed the skin while holding it
	local h = hands
	if active and h and (h.id ~= State.Equipped.Rifles or h.outfit ~= State.Equipped.Players) then
		build()
	end
end)

local function shell(h: Hands) -- the empty case jumps out
	local case = Instance.new("Part")
	case.Name = "Case"
	case.Shape = Enum.PartType.Cylinder
	case.Size = Vector3.new(0.22, 0.07, 0.07)
	case.Color = Color3.fromHex("d9a441")
	case.Material = Enum.Material.Metal
	case.CanCollide, case.CanQuery, case.CanTouch = false, false, false
	local at = h.rifle:GetPivot() * CFrame.new(PORT * SIZE)
	case.CFrame = at
	case.Parent = workspace
	local camera = workspace.CurrentCamera.CFrame
	case.AssemblyLinearVelocity = camera.RightVector * (5 + math.random() * 2) + camera.UpVector * 6 - camera.LookVector * 1
	case.AssemblyAngularVelocity = Vector3.new(math.random() * 30, math.random() * 30, math.random() * 30)
	Debris:AddItem(case, 1.2)
end

-- Roblox reads where you look from the camera itself. So the kick must be taken off again before it does,
-- or the view drifts away a little more with every frame.
RunService:BindToRenderStep("RifleKickOff", Enum.RenderPriority.Camera.Value - 1, function()
	if recoil ~= CFrame.identity then
		if player:GetAttribute("Flying") ~= true then
			workspace.CurrentCamera.CFrame *= recoil:Inverse()
		end
		recoil = CFrame.identity
	end
end)
RunService:BindToRenderStep("RifleInHands", Enum.RenderPriority.Camera.Value + 1, function(dt)
	local humanoid = alive()
	local map = player:GetAttribute("Map")
	local camera = workspace.CurrentCamera
	if active and player:GetAttribute("Practice") then -- a booth is for everybody: you don't see who else stands in yours
		local here = camera.CFrame.Position
		for _, other in Players:GetPlayers() do
			local root = other ~= player and other.Character and other.Character:FindFirstChild("HumanoidRootPart") :: BasePart?
			if root and (root.Position - here).Magnitude < 6 then
				for _, d in (other.Character :: Model):GetDescendants() do
					if d:IsA("BasePart") then
						d.LocalTransparencyModifier = 1
					end
				end
			end
		end
	end
	if player:GetAttribute("Practice") then -- walked away, dead or in a match: practice is over
		local root = humanoid and humanoid.RootPart
		if map or not root or (root.Position - Lobby.section("Range").Position).Magnitude > 48 then
			player:SetAttribute("Practice", nil)
		end
	end
	if humanoid and (map and player:GetAttribute("Armed") or player:GetAttribute("Practice")) then
		enter()
	else
		leave()
	end
	local h = hands
	if not active or not h or not humanoid then
		return
	end
	local flying = player:GetAttribute("Flying") == true
	if flying then
		if not wasFlying then
			body(0)
		end
		wasFlying = true
		aim = 0
		dot.Visible, scope.Visible = false, false
		h.rifle.Parent = nil
		if h.arms then
			h.arms.Parent = nil
		end
		UserInputService.MouseDeltaSensitivity = 1
		return
	end
	if wasFlying then -- back from the bullet: work the bolt
		wasFlying = false
		body(1)
		aiming = UserInputService:IsMouseButtonPressed(Enum.UserInputType.MouseButton2)
		bolt = 1
		kick = 0
		sounds.bolt:Play()
		task.delay(BOLT_TIME * 0.35, function()
			if hands and active then
				shell(hands)
			end
		end)
	end
	bolt = math.max(0, bolt - dt / BOLT_TIME)
	kick = math.max(0, kick - dt * 4.2)
	local wanted = if aiming and bolt <= 0 and not Windows.isOpen() then 1 else 0
	-- goes to the goal and stays exactly there (before, it jumped between 93 % and 100 % every frame: the zoom flickered)
	aim = if wanted == 1 then math.min(1, aim + dt / AIM_TIME) else math.max(0, aim - dt / AIM_TIME)
	if (player:GetAttribute("Aiming") == true) ~= (wanted == 1) then
		player:SetAttribute("Aiming", if wanted == 1 then true else nil)
	end
	local q = aim * aim * (3 - 2 * aim)
	local t = os.clock()

	-- the kick throws the view up a little. In the scope nothing moves by itself: it stands still until you move the mouse
	local rise = math.sin(math.min(1, 1 - kick) * math.pi) * kick * (1 - q)
	if rise > 0.001 then
		recoil = CFrame.Angles(math.rad(rise * 5), math.rad(rise * kickSide * 2), 0)
		camera.CFrame *= recoil
	end
	running += ((if player:GetAttribute("Running") then 1 else 0) - running) * math.min(1, dt * 9)
	local fov = if aim >= 1 then SCOPE_FOV else FOV + (SCOPE_FOV - FOV) * q + running * 5 * (1 - q)
	if math.abs(camera.FieldOfView - fov) > 0.001 then
		camera.FieldOfView = fov
	end
	UserInputService.MouseDeltaSensitivity = 1 - 0.72 * q
	local through = aim >= 0.92
	scope.Visible = through
	dot.Visible = not through and not Windows.isOpen()
	dot.BackgroundTransparency = q
	UserInputService.MouseIconEnabled = Windows.isOpen()

	local place = if through then nil else camera
	h.rifle.Parent = place
	if h.arms then
		h.arms.Parent = place
	end
	if through then
		return
	end

	-- the rifle follows your eyes a little late, swings with your steps
	local mouse = UserInputService:GetMouseDelta()
	sway = sway:Lerp(Vector2.new(math.clamp(-mouse.X * 0.0022, -0.07, 0.07), math.clamp(-mouse.Y * 0.0022, -0.06, 0.06)), math.min(1, dt * 9))
	local velocity = if humanoid.RootPart then humanoid.RootPart.AssemblyLinearVelocity else Vector3.zero
	local speed = Vector2.new(velocity.X, velocity.Z).Magnitude
	bob += dt * (3 + speed * 0.55)
	local step = math.clamp(speed / 16, 0, 1.7)
	swing = swing:Lerp(Vector2.new(math.cos(bob) * 0.05 * step, -math.abs(math.sin(bob)) * 0.05 * step + math.clamp(-velocity.Y * 0.004, -0.12, 0.12)), math.min(1, dt * 12))
	local calm = 1 - 0.85 * q
	-- bolt: the rifle leans over, the right hand pulls back and pushes forward
	local b = 1 - bolt
	local lean = if bolt > 0 then math.sin(math.clamp(b, 0, 1) * math.pi) else 0
	local pull = if bolt > 0 then math.max(0, math.sin(math.clamp((b - 0.2) / 0.55, 0, 1) * math.pi)) else 0
	local up = if bolt > 0.55 and shotAt == 0 then (bolt - 0.55) else 0
	local offset = CFrame.new(swing.X * calm, swing.Y * calm + math.sin(t * 1.4) * 0.008 * calm - lean * 0.1 - up, kick * 0.32 + lean * 0.12)
		* CFrame.Angles((sway.Y * calm) + kick * 0.13 + lean * 0.16, sway.X * calm + lean * 0.1, sway.X * 0.8 * calm - lean * 0.34)
		* CFrame.new(-0.12 * running, -0.2 * running, 0.1 * running) * CFrame.Angles(-0.2 * running, 0.5 * running, 0.16 * running)
	local rifleAt = camera.CFrame * offset * HIP_AT:Lerp(AIM_AT, q)
	h.rifle:PivotTo(rifleAt)

	-- hands: the left one stays under the rifle, the right one lets go for the bolt
	local list: { [string]: CFrame } = { HandL = rifleAt }
	local go = if bolt > 0 then math.clamp(lean * 1.6, 0, 1) else 0
	local out = math.sin(go * math.pi) * 0.35 -- first to the side, so it doesn't go through the grip
	list.HandR = rifleAt * CFrame.new((Vector3.new(0.75 - pull * 0.9, 0.72, 0.5) * go + Vector3.new(0, 0, out)) * SIZE) * CFrame.new(GRIP * SIZE) * CFrame.Angles(math.rad(-22) * go, 0, math.rad(8) * go) * CFrame.new(-GRIP * SIZE)
	local parts, frames = {}, {}
	for _, piece in h.pieces do
		local at = list[piece.from]
		if at then
			table.insert(parts, piece.part)
			table.insert(frames, at * piece.rel)
		end
	end
	if #parts > 0 then
		workspace:BulkMoveTo(parts, frames, Enum.BulkMoveMode.FireCFrameChanged)
	end
end)
