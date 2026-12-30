--!strict
-- In the water: splashes, how it looks and sounds under the surface, the way to the next ladder, and climbing out.
-- Roblox itself never climbs a ladder while you swim, so this script lifts you out of the water onto it.
-- Where the ladders are: Shared/Maps/WaterConfig.
local Lighting = game:GetService("Lighting")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local SoundService = game:GetService("SoundService")
local UserInputService = game:GetService("UserInputService")
local Boom = require(script.Parent:WaitForChild("Boom"))
local Effects = require(script.Parent:WaitForChild("Effects"))
local Sounds = require(script.Parent:WaitForChild("Sounds"))
local UI = script.Parent:WaitForChild("UI")
local Kit = require(UI:WaitForChild("Kit"))
local Shared = ReplicatedStorage:WaitForChild("Shared")
local MapBuilder = require(Shared:WaitForChild("Maps"):WaitForChild("MapBuilder"))
local Water = require(Shared:WaitForChild("Maps"):WaitForChild("WaterConfig"))
local Zone = require(Shared:WaitForChild("Zone"))
local matches = ReplicatedStorage:WaitForChild("Matches")
local player = Players.LocalPlayer
local S = Enum.HumanoidStateType

local CLIMB = 11 -- studs a second out of the water
local REACH = 4.4 -- how close you have to be to a ladder
local FAR = 170 -- from how far a swimmer sees the ladders

-- The ladders of this map -----------------------------------------------------------------------------------------
type Ladder = { part: BasePart, at: Vector3, top: number, level: number, way: Vector3, sign: BillboardGui?, words: TextLabel? }
local ladders: { Ladder } = {}
local shown: number? = nil
local signs = Instance.new("ScreenGui")
signs.Name = "WaterSigns"
signs.ResetOnSpawn = false
signs.Parent = player:WaitForChild("PlayerGui")
local function sign(l: Ladder)
	local gui = Instance.new("BillboardGui")
	gui.Name = "Ladder"
	gui.Size = UDim2.fromOffset(74, 92)
	gui.StudsOffsetWorldSpace = Vector3.new(0, l.level + 9 - l.part.Position.Y, 0)
	gui.AlwaysOnTop = true
	gui.LightInfluence = 0
	gui.Adornee = l.part
	gui.Enabled = false
	Kit.icon(gui, "exit", 62, UDim2.new(0.5, 0, 0, 31))
	l.words = Kit.text(gui, "", 17, { Size = UDim2.new(1, 0, 0, 26), Position = UDim2.fromOffset(0, 62) })
	gui.Parent = signs
	l.sign = gui
end
local function collect(index: number?)
	for _, l in ladders do
		if l.sign then
			l.sign:Destroy()
		end
	end
	table.clear(ladders)
	shown = index
	if not index or #MapBuilder.Data[index].Water == 0 then
		return
	end
	task.spawn(function()
		local place = workspace:WaitForChild("Maps"):WaitForChild(tostring(index), 60)
		if not place then
			return
		end
		local function add(p: Instance)
			if p.Name == "SeaLadder" and p:IsA("BasePart") and shown == index then
				local l: Ladder = { part = p, at = p.Position, top = p.Position.Y + p.Size.Y / 2, level = p:GetAttribute("Level") :: number, way = p:GetAttribute("Way") :: Vector3 }
				table.insert(ladders, l)
				sign(l)
			end
		end
		place.ChildAdded:Connect(add)
		for _, p in place:GetChildren() do
			add(p)
		end
	end)
end
player:GetAttributeChangedSignal("Map"):Connect(function()
	collect(player:GetAttribute("Map") :: number?)
end)
collect(player:GetAttribute("Map") :: number?)

-- Climbing out ----------------------------------------------------------------------------------------------------
local lifting: Ladder? = nil
local since = 0
local function stop(humanoid: Humanoid?)
	if lifting then
		lifting = nil
		if humanoid then
			humanoid:SetStateEnabled(S.Swimming, true)
			humanoid:SetStateEnabled(S.GettingUp, true)
		end
	end
end
local function flat(v: Vector3): Vector3
	return Vector3.new(v.X, 0, v.Z)
end
-- A bank or a low wall: swim against it and you pull yourself up
local feel = RaycastParams.new()
feel.FilterType = Enum.RaycastFilterType.Exclude
feel.IgnoreWater = true
local EDGE = 6.5 -- how high over the water an edge may be
local stuck = 0
local edge: { y: number, way: Vector3, stop: number }? = nil
local function ledge(character: Model, root: BasePart, humanoid: Humanoid, level: number, dt: number)
	local e = edge
	if e then
		local at = root.Position
		if at.Y > e.y + 2.9 or os.clock() > e.stop then
			edge = nil
			humanoid:SetStateEnabled(S.Swimming, true)
			humanoid:SetStateEnabled(S.GettingUp, true)
			humanoid:ChangeState(S.Freefall)
			root.AssemblyLinearVelocity = e.way * 15 + Vector3.new(0, 6, 0)
		else
			root.AssemblyAngularVelocity = Vector3.zero
			root.AssemblyLinearVelocity = Vector3.new(0, 15, 0)
		end
		return
	end
	local move = flat(humanoid.MoveDirection)
	local slow = flat(root.AssemblyLinearVelocity).Magnitude < 5
	stuck = if move.Magnitude > 0.3 and slow and root.Position.Y < level + 2.5 then stuck + dt else 0
	if stuck < 0.22 then
		return
	end
	stuck = 0.1
	feel.FilterDescendantsInstances = { character }
	local way = move.Unit
	local head = workspace:Raycast(root.Position, Vector3.new(0, EDGE + 6, 0), feel) -- a roof over you, a bridge
	local high = math.min(level + EDGE + 1, if head then head.Position.Y - 0.3 else math.huge)
	for _, far in { 1.8, 3, 4.5 } do
		local from = Vector3.new(root.Position.X, high, root.Position.Z)
		local hit = workspace:Raycast(from + way * far, Vector3.new(0, level - 0.6 - high, 0), feel)
		if hit and hit.Normal.Y > 0.5 and (not head or head.Position.Y > hit.Position.Y + 5.2) and not workspace:Raycast(hit.Position + Vector3.new(0, 0.3, 0), Vector3.new(0, 4.6, 0), feel) then
			edge = { y = hit.Position.Y, way = way, stop = os.clock() + 1.1 }
			humanoid:SetStateEnabled(S.Swimming, false)
			humanoid:SetStateEnabled(S.GettingUp, false)
			humanoid:ChangeState(S.Freefall)
			Sounds.play("swim", root.Position)
			stuck = 0
			return
		end
	end
end
RunService:BindToRenderStep("WaterClimb", Enum.RenderPriority.Character.Value + 4, function(dt)
	if (not shown or #MapBuilder.Data[shown].Water == 0) and not lifting and not edge then
		return
	end
	local character = player.Character
	local humanoid = character and character:FindFirstChildOfClass("Humanoid")
	local root = character and character:FindFirstChild("HumanoidRootPart") :: BasePart?
	if not character or not humanoid or not root or humanoid.Health <= 0 or root.Anchored or player:GetAttribute("Flying") or player:GetAttribute("Out") then
		stop(humanoid)
		if edge and humanoid then
			humanoid:SetStateEnabled(S.Swimming, true)
			humanoid:SetStateEnabled(S.GettingUp, true)
		end
		edge = nil
		return
	end
	local at = root.Position
	local l = lifting
	if not l and shown then
		local origin = MapBuilder.origin(shown)
		local level = Water.level(shown, at - origin - Vector3.new(0, 2.4, 0))
		if edge or level then
			ledge(character, root, humanoid, origin.Y + (level or 0), dt)
			if edge then
				return
			end
		end
	end
	if not l then
		if humanoid:GetState() ~= S.Swimming then
			return
		end
		for _, one in ladders do
			if flat(one.at - at).Magnitude < REACH and at.Y < one.level + 2 then
				l = one
			end
		end
		if not l then
			return
		end
	end
	-- you want up: you swim against it, or you jump
	local to = flat(l.at - at)
	local move = humanoid.MoveDirection
	local wants = humanoid.Jump or UserInputService:IsKeyDown(Enum.KeyCode.Space) or move:Dot(to) > 0.2 or move:Dot(l.way) > 0.3
	if not wants or to.Magnitude > REACH + 1.5 then
		stop(humanoid)
		return
	end
	if not lifting then
		lifting, since = l, 0
		humanoid:SetStateEnabled(S.Swimming, false)
		humanoid:SetStateEnabled(S.GettingUp, false)
		humanoid:ChangeState(S.Climbing)
		Sounds.play("swim", at)
	end
	since += dt
	if at.Y > l.top + 2.4 then -- over the railing
		stop(humanoid)
		humanoid:ChangeState(S.Freefall)
		root.AssemblyLinearVelocity = l.way * 15 + Vector3.new(0, 14, 0)
		return
	elseif since > 9 then
		stop(humanoid)
		return
	end
	local ahead = if to.Magnitude > 0.3 then to.Unit else l.way
	if player.CameraMode ~= Enum.CameraMode.LockFirstPerson then
		root.CFrame = CFrame.lookAlong(at, ahead)
	else -- upright, but you still look where you want
		local look = flat(root.CFrame.LookVector)
		root.CFrame = CFrame.lookAlong(at, if look.Magnitude > 0.2 then look.Unit else ahead)
	end
	root.AssemblyAngularVelocity = Vector3.zero
	root.AssemblyLinearVelocity = Vector3.new(0, CLIMB, 0) + ahead * (if to.Magnitude > 2 then 3 else 0)
end)

-- Splashes of everybody, and what a swimmer sees ----------------------------------------------------------------------
local wet: { [Player]: boolean } = {}
local rest = 0
RunService.Heartbeat:Connect(function(dt)
	rest += dt
	if rest < 0.08 then
		return
	end
	rest = 0
	local index = player:GetAttribute("Map") :: number?
	if not index or #MapBuilder.Data[index].Water == 0 then
		if next(wet) then
			table.clear(wet)
		end
		return
	end
	local origin = MapBuilder.origin(index)
	for _, who in Players:GetPlayers() do
		local root = who.Character and who.Character:FindFirstChild("HumanoidRootPart") :: BasePart?
		local level = if root and who:GetAttribute("Map") == index and not who:GetAttribute("Out") then Water.inside(index, root.Position - origin - Vector3.new(0, 1.4, 0), origin) else nil
		if (level ~= nil) ~= (wet[who] == true) then
			wet[who] = if level then true else nil
			if level and root then
				local fall = math.clamp(-root.AssemblyLinearVelocity.Y / 45, 0.45, 1.7)
				local at = Vector3.new(root.Position.X, origin.Y + level, root.Position.Z)
				Boom.splash(at, fall)
				Sounds.play(if fall > 0.7 then "splash" else "swim", at)
			end
		end
	end
	-- the ladders, only while you swim, only the ones inside of the zone
	local mine = wet[player] and not player:GetAttribute("Flying")
	local eye = workspace.CurrentCamera.CFrame.Position
	local g = matches:FindFirstChild(tostring(index))
	local x, z, r = nil :: number?, 0, 0
	if g and mine then
		x, z, r = Zone.at(g, workspace:GetServerTimeNow())
	end
	local near: Ladder?, best = nil, FAR
	for _, l in ladders do
		local p = l.at - origin
		local far = flat(l.at - eye).Magnitude
		if mine and far < best and (not x or math.sqrt((p.X - x) ^ 2 + (p.Z - z) ^ 2) < r - 3) then
			near, best = l, far
		end
	end
	for _, l in ladders do
		local far = flat(l.at - eye).Magnitude
		local on = mine == true and (l == near or far < 60)
		if l.sign and l.sign.Enabled ~= on then
			l.sign.Enabled = on
		end
		if on and l.words then
			l.words.Text = math.floor(far) .. ""
			l.words.TextColor3 = if l == near then Color3.fromHex("ffe14d") else Color3.new(1, 1, 1)
		end
	end
end)
Players.PlayerRemoving:Connect(function(who)
	wet[who] = nil
end)

-- Under the surface: dark blue green, soft, dull sounds, bubbles ----------------------------------------------------------
local tint = Instance.new("ColorCorrectionEffect")
tint.Name, tint.Enabled = "UnderWater", false
tint.TintColor, tint.Brightness, tint.Contrast, tint.Saturation = Color3.fromHex("7fc0c9"), -0.03, 0.05, -0.15
tint.Parent = Lighting
local blur = Instance.new("BlurEffect")
blur.Name, blur.Enabled, blur.Size = "UnderWaterBlur", false, 5
blur.Parent = Lighting
local bubbles: Part? = nil
local hum: Sound? = nil
local before = SoundService.AmbientReverb
local under = false
local function dive(on: boolean)
	under = on
	tint.Enabled, blur.Enabled = on, on
	SoundService.AmbientReverb = if on then Enum.ReverbType.UnderWater else before
	if on then
		local p = Instance.new("Part")
		p.Name = "Bubbles"
		p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = true, false, false, false, false
		p.Transparency, p.Size = 1, Vector3.new(16, 8, 16)
		p.Parent = workspace
		Effects.emitter(p, "ring", { Enabled = true, Rate = 16, Color = ColorSequence.new(Color3.fromHex("d8f3f7")), LightEmission = 0.3, LightInfluence = 0.4, Lifetime = NumberRange.new(1.2, 2.4), Speed = NumberRange.new(1.5, 4), SpreadAngle = Vector2.new(12, 12), Acceleration = Vector3.new(0, 1.5, 0), Size = NumberSequence.new(0.14, 0.34), Transparency = Effects.fade(0.45) })
		bubbles = p
		hum = Sounds.loop("under")
	else
		if bubbles then
			bubbles:Destroy()
			bubbles = nil
		end
		if hum then
			hum:Destroy()
			hum = nil
		end
	end
end
RunService.PreRender:Connect(function()
	local index = player:GetAttribute("Map") :: number?
	local eye = workspace.CurrentCamera.CFrame.Position
	local on = false
	if index and #MapBuilder.Data[index].Water > 0 then
		local origin = MapBuilder.origin(index)
		on = Water.inside(index, eye - origin, origin) ~= nil
	end
	if on ~= under then
		dive(on)
	end
	if bubbles then
		bubbles.Position = eye + workspace.CurrentCamera.CFrame.LookVector * 9 - Vector3.new(0, 4, 0)
	end
end)
