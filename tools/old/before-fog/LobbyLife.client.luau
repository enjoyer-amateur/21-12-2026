--!strict
-- THE ARCHIVE breathes. Everything in the lobby that moves, burns, smokes or is far away: the night sky, islands with waterfalls,
-- stone rings, crystals with their rings, coloured fires, mist in the depth, bubbles, pages, falling petals.
-- Only on your own screen, only while you are in the lobby, only what is near you. Textures: vault, VFX Studio Texture Catalogue.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Effects = require(script.Parent:WaitForChild("Effects"))
local Quality = require(script.Parent:WaitForChild("Quality"))
local FX = require(script.Parent:WaitForChild("UI"):WaitForChild("FX"))
local Shared = ReplicatedStorage:WaitForChild("Shared")
local Config = require(Shared:WaitForChild("Lobby"):WaitForChild("LobbyConfig"))
local Data = require(Shared:WaitForChild("Lobby"):WaitForChild("LobbyData")) :: any
local ModelLib = require(Shared:WaitForChild("ModelLib"))
local player = Players.LocalPlayer
local lobby = workspace:WaitForChild("Lobby", 120) :: Instance
local hex, cfn, v3 = Color3.fromHex, CFrame.new, Vector3.new
local HALF = CFrame.Angles(0, math.pi, 0)
local WHITE, BLACK = Color3.new(1, 1, 1), Color3.new()
local VIOLET, PALE = hex("a45cff"), hex("eadcff")
local on = Config.on
local n, k, range = NumberSequence.new, NumberSequenceKeypoint.new, NumberRange.new
local emitter, fade = Effects.emitter, Effects.fade

local folder = Instance.new("Folder")
folder.Name = "LobbyLife"
folder.Parent = workspace

local function anchor(at: CFrame, size: Vector3?): Part
	local p = Instance.new("Part")
	p.Anchored = true
	p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = false, false, false, false
	p.Transparency = 1
	p.Size = size or Vector3.one
	p.CFrame = at
	p.Parent = folder
	return p
end
local function spot(x: number, y: number, z: number): CFrame
	return cfn(Config.Origin + v3(x, y, z))
end

-- Effects far away are switched off
local watched: { { at: Vector3, far: number, on: boolean, list: { any } } } = {}
local function watch(where: Instance, at: Vector3, far: number)
	Quality.thin(where)
	local list = {}
	for _, d in where:GetDescendants() do
		if d:IsA("ParticleEmitter") or d:IsA("Beam") then
			table.insert(list, d);
			(d :: any).Enabled = false
		end
	end
	table.insert(watched, { at = at, far = far * Quality.Far, on = false, list = list })
end
-- Real lights are expensive. There are a few, they always go to the places nearest to you
type Spot = { at: Vector3, color: Color3, bright: number, range: number, flicker: number }
local lights: { Spot } = {}
local function shine(at: Vector3, color: Color3, bright: number, reach: number, flicker: number?)
	table.insert(lights, { at = at, color = color, bright = bright, range = reach, flicker = flicker or 0 })
end
local lamps: { { part: Part, light: PointLight, spot: Spot? } } = {}
for i = 1, Quality.Lights do
	local part = anchor(cfn())
	local light = Instance.new("PointLight")
	light.Enabled, light.Shadows = false, false
	light.Parent = part
	lamps[i] = { part = part, light = light }
end

-- Fire in any colour: a shine, big licks, small hot ones, embers and smoke over it ----------------------------------------
local function fire(at: CFrame, main: Color3, s: number, far: number, smoke: boolean?)
	local p = anchor(at, v3(2.6 * s, 0.3 * s, 2.6 * s))
	local hot, deep = main:Lerp(WHITE, 0.72), main:Lerp(BLACK, 0.32)
	local ramp = ColorSequence.new({ ColorSequenceKeypoint.new(0, hot), ColorSequenceKeypoint.new(0.3, main:Lerp(WHITE, 0.2)), ColorSequenceKeypoint.new(0.65, main), ColorSequenceKeypoint.new(1, deep) })
	emitter(p, "glow", { Enabled = true, Rate = 5, LockedToPart = true, Color = ColorSequence.new(main), LightEmission = 1, Brightness = 1.5, Lifetime = range(0.5, 0.8), Speed = range(0), Size = n(6.4 * s), Transparency = fade(0.66, 1), ZOffset = -0.6 })
	emitter(p, "lick", { Enabled = true, Rate = 46, Color = ramp, LightEmission = 0.95, Brightness = 2.7, Lifetime = range(0.5, 0.95), Speed = range(2.8 * s, 5.4 * s), SpreadAngle = Vector2.new(8, 8), Acceleration = v3(0.5, 3 * s, 0.2), Rotation = range(-20, 20), RotSpeed = range(-35, 35),
		Size = n({ k(0, 1.7 * s), k(0.25, 3 * s), k(0.7, 1.9 * s), k(1, 0.5 * s) }), Transparency = n({ k(0, 0.5), k(0.12, 0.03), k(0.65, 0.2), k(1, 1) }) })
	emitter(p, "lick", { Enabled = true, Rate = 24, Color = ColorSequence.new(hot, main), LightEmission = 1, Brightness = 3, Lifetime = range(0.35, 0.6), Speed = range(1.8 * s, 3.4 * s), SpreadAngle = Vector2.new(6, 6), Rotation = range(-16, 16), Size = n({ k(0, 1.2 * s), k(0.35, 1.7 * s), k(1, 0.3 * s) }), Transparency = n({ k(0, 0.4), k(0.2, 0.05), k(1, 1) }), ZOffset = 0.35 })
	emitter(p, "glow", { Enabled = true, Rate = 10, Color = ColorSequence.new(hot, main), LightEmission = 1, Brightness = 3, Lifetime = range(1.1, 2.4), Speed = range(3 * s, 7 * s), SpreadAngle = Vector2.new(20, 20), Acceleration = v3(0.8, 1.6, 0.4), Drag = 0.7, Size = n({ k(0, 0.18), k(0.7, 0.14), k(1, 0) }), Transparency = n(0, 0.2) })
	if smoke ~= false then
		local dark = main:Lerp(hex("1c1530"), 0.78)
		emitter(p, "haze", { Enabled = true, Rate = 5, Color = ColorSequence.new(main:Lerp(dark, 0.4), dark), LightEmission = 0.15, LightInfluence = 0.4, Lifetime = range(2.4, 4), Speed = range(4 * s, 6 * s), SpreadAngle = Vector2.new(7, 7), Acceleration = v3(1, 0.6, 0.4), RotSpeed = range(-20, 20), Size = n({ k(0, 0.7 * s), k(0.3, 2.4 * s), k(1, 6.4 * s) }), Transparency = fade(0.72), ZOffset = -1 })
	end
	watch(p, at.Position, far)
	shine(at.Position + v3(0, 2 * s, 0), main:Lerp(WHITE, 0.15), 1.5, 22, 1)
end
-- Coloured mist that creeps over the floor
local function mist(at: CFrame, size: Vector3, color: Color3, rate: number, big: number, low: number, far: number)
	local p = anchor(at, size)
	emitter(p, "haze", { Enabled = true, Rate = rate, Color = ColorSequence.new(color, color:Lerp(hex("2a1f4d"), 0.35)), LightEmission = 0.35, LightInfluence = 0.15, Lifetime = range(4, 7), Speed = range(0.4, 1.4), SpreadAngle = Vector2.new(80, 80), RotSpeed = range(-10, 10), Acceleration = v3(0.25, 0.05, 0.1), Size = n(big * 0.6, big), Transparency = fade(low) })
	watch(p, at.Position, far)
	return p
end
-- A shaft of light between two points
local function shaft(a: CFrame, b: Vector3, w0: number, w1: number, color: Color3, low: number, far: number)
	local p = anchor(a)
	local x, y = Instance.new("Attachment"), Instance.new("Attachment")
	y.Position = a:PointToObjectSpace(b)
	x.Parent, y.Parent = p, p
	local beam = Instance.new("Beam")
	beam.Attachment0, beam.Attachment1 = x, y
	beam.Width0, beam.Width1 = w0, w1
	beam.FaceCamera, beam.Segments = true, 1
	beam.LightEmission, beam.LightInfluence = 0.9, 0
	beam.Color = ColorSequence.new(color:Lerp(WHITE, 0.35), color)
	beam.Transparency = NumberSequence.new({ k(0, low), k(0.5, low + (1 - low) * 0.45), k(1, 1) })
	beam.Parent = p
	watch(p, (a.Position + b) / 2, far)
	return beam
end
local function sparkles(at: CFrame, size: Vector3, color: Color3, rate: number, far: number)
	local p = anchor(at, size)
	Effects.idle(p, color, rate)
	watch(p, at.Position, far)
end

-- The sky and everything that floats --------------------------------------------------------------------------------------
type Mover = { model: Model, at: CFrame, seed: number, kind: string, size: number }
local movers: { Mover } = {}
local STILL = { Dome = true, Stars = true, Clouds = true, TowerA = true, TowerB = true, Slab = true, RingA = true, RingB = true, Words = true } :: { [string]: boolean }
local function place(t: { any }): CFrame
	return cfn(Config.Origin + v3(t[2], t[3], t[4])) * CFrame.Angles(0, math.rad(t[5]), 0) * HALF
end
local function build(t: { any }, i: number)
	local at = place(t)
	local model = ModelLib.prop("Arc" .. t[1], at, {}, folder, v3(t[6], t[7], t[8]))
	for _, p in model:GetChildren() do
		(p :: BasePart).CastShadow = false
	end
	if t[1] == "Isle" then -- two waterfalls and spray at every island
		for side = -1, 1, 2 do
			local top = at * cfn(side * 9 * t[6], -0.6 * t[6], -10.6 * t[6])
			local p = anchor(top)
			local a, b = Instance.new("Attachment"), Instance.new("Attachment")
			a.CFrame, b.CFrame = CFrame.Angles(0, 0, -math.pi / 2), CFrame.Angles(0, 0, -math.pi / 2) + v3(0, -46 * t[6], 0)
			a.Parent, b.Parent = p, p
			local fall = Instance.new("Beam")
			fall.Attachment0, fall.Attachment1 = a, b
			fall.Texture = "rbxassetid://15142050539" -- waterfall-lines
			fall.TextureMode, fall.TextureLength, fall.TextureSpeed = Enum.TextureMode.Static, 30 * t[6], -0.9
			fall.Width0, fall.Width1 = 3.4 * t[6], 6 * t[6]
			fall.FaceCamera, fall.Segments = true, 4
			fall.LightEmission, fall.LightInfluence, fall.Brightness = 0.7, 0, 1.6
			fall.Color = ColorSequence.new(hex("ece6ff"), hex("a88bff"))
			fall.Transparency = n({ k(0, 0.1), k(0.6, 0.35), k(1, 1) })
			fall.Parent = p
			p.Name = "Fall"
			p.Parent = model
		end
	end
	if not STILL[t[1]] then
		model.WorldPivot = at
		table.insert(movers, { model = model, at = at, seed = i * 1.7, kind = t[1], size = t[6] })
	end
end
task.spawn(function()
	for _, first in { true, false } do -- the sky at once, the rest one after another
		for i, t in Data.Moving do
			local sky = t[1] == "Dome" or t[1] == "Stars" or t[1] == "Clouds"
			if sky == first and not (Quality.Low and string.sub(t[1], 1, 4) == "Rock" and i % 2 == 0) then
				build(t, i)
				if not first and i % 6 == 0 then
					task.wait()
				end
			end
		end
	end
	player:SetAttribute("BootSky", 1)
end)

-- The start platform: light from the floor up to the crystal, smoke and sparks round it
do
	local heart = spot(0, 57, 0)
	local column = shaft(spot(0, 2, 0), heart.Position - v3(0, 12, 0), 9, 3.2, VIOLET, 0.62, 420)
	column.Transparency = n({ k(0, 0.72), k(0.5, 0.84), k(1, 0.7) })
	local core = shaft(spot(0, 2, 0), heart.Position - v3(0, 14, 0), 2.6, 0.9, PALE, 0.5, 420)
	core.Transparency = n({ k(0, 0.55), k(0.5, 0.74), k(1, 0.5) })
	local p = anchor(heart, v3(7, 16, 7))
	emitter(p, "smoke", { Enabled = true, Rate = 7, Color = ColorSequence.new(hex("b98aff"), hex("3a1f7a")), LightEmission = 0.4, LightInfluence = 0, Lifetime = range(2, 3.4), Speed = range(0.6, 1.8), SpreadAngle = Vector2.new(180, 180), RotSpeed = range(-25, 25), Size = n(4, 9), Transparency = fade(0.74), ZOffset = -4 })
	emitter(p, "lick", { Enabled = true, Rate = 26, Color = ColorSequence.new({ ColorSequenceKeypoint.new(0, PALE), ColorSequenceKeypoint.new(0.4, VIOLET), ColorSequenceKeypoint.new(1, hex("5a1fd0")) }), LightEmission = 0.95, Brightness = 2, Shape = Enum.ParticleEmitterShape.Cylinder, ShapeStyle = Enum.ParticleEmitterShapeStyle.Surface, Lifetime = range(0.7, 1.2), Speed = range(0.4, 1.4), Acceleration = v3(0, 6, 0), Rotation = range(-25, 25), Size = n({ k(0, 2), k(0.35, 4.4), k(1, 1.4) }), Transparency = fade(0.3) })
	emitter(p, "star", { Enabled = true, Rate = 9, Color = ColorSequence.new(PALE, VIOLET), LightEmission = 1, Lifetime = range(1.6, 2.6), Speed = range(1, 3), SpreadAngle = Vector2.new(180, 180), Size = n({ k(0, 0), k(0.3, 1.1), k(1, 0) }), Transparency = fade(0.1) })
	watch(p, heart.Position, 330)
	mist(spot(0, 2.4, 0), v3(56, 0.6, 56), hex("8a5cff"), 9, 9, 0.86, 130)
	shine(Config.Origin + v3(0, 9, 0), VIOLET, 1.3, 46)
	for i = 1, 4 do -- the four towers smoke at their feet
		local at = Config.ring(i * 90 - 45, 46.5)
		mist(at * cfn(0, 1.6, 0), v3(11, 1, 11), hex("9a6bff"), 5, 6, 0.78, 120)
		shine(at.Position + v3(0, 9, 0), VIOLET, 1.1, 24)
	end
end
-- The crystal of the auras
do
	local at = Config.Auras
	local p = anchor(at * cfn(0, 15.5, 0), v3(5, 11, 5))
	emitter(p, "lick", { Enabled = true, Rate = 22, Color = ColorSequence.new({ ColorSequenceKeypoint.new(0, PALE), ColorSequenceKeypoint.new(0.4, VIOLET), ColorSequenceKeypoint.new(1, hex("5a1fd0")) }), LightEmission = 0.95, Brightness = 2, Shape = Enum.ParticleEmitterShape.Cylinder, ShapeStyle = Enum.ParticleEmitterShapeStyle.Surface, Lifetime = range(0.6, 1.1), Speed = range(0.4, 1.2), Acceleration = v3(0, 5, 0), Rotation = range(-25, 25), Size = n({ k(0, 1.4), k(0.35, 3), k(1, 1) }), Transparency = fade(0.3) })
	emitter(p, "star", { Enabled = true, Rate = 7, Color = ColorSequence.new(PALE, VIOLET), LightEmission = 1, Lifetime = range(1.4, 2.4), Speed = range(1, 2.4), SpreadAngle = Vector2.new(180, 180), Size = n({ k(0, 0), k(0.3, 0.8), k(1, 0) }), Transparency = fade(0.1) })
	watch(p, p.Position, 190)
	mist(at * cfn(0, 2, 0), v3(17, 0.8, 17), hex("9a5cff"), 9, 6, 0.74, 130)
	shine(at.Position + v3(0, 11, 0), VIOLET, 1.7, 34)
	shaft(at * cfn(0, 1.8, 0), at.Position + v3(0, 34, 0), 9, 4, VIOLET, 0.66, 230)
end
-- Special offers: soft light on the stand
shine((Config.Offers[3] * cfn(0, 9, -6)).Position, hex("f2eaff"), 1.5, 30)
shine((Config.Offers[1] * cfn(0, 8, -5)).Position, hex("f2eaff"), 1.1, 22)
shine((Config.Offers[5] * cfn(0, 8, -5)).Position, hex("f2eaff"), 1.1, 22)

-- Fires: two at every house in its own colour, violet ones at the bridge and the platform. Lanterns only give light
for _, t in Data.Things do
	if t[1] == "Brazier" then
		local at = Config.Origin + v3(t[2], t[3], t[4])
		local color, best = VIOLET, 34
		for name, info in Config.Sections do
			local d = (Config.section(name).Position - at).Magnitude
			if d < best then
				color, best = info.color, d
			end
		end
		fire(cfn(at + v3(0, 5.5, 0)), color, 0.95, 170)
	elseif t[1] == "Lamp" then
		shine(Config.Origin + v3(t[2], 7.2, t[4]), hex("d9c2ff"), 0.9, 20)
	end
end
for _, thing in lobby:GetChildren() do
	if thing.Name == "Brazier" then
		local at = thing:IsA("Model") and thing:GetPivot().Position or Vector3.zero
		local coals = thing:FindFirstChild("ArcBrazier_Glow") :: BasePart?
		for name, info in Config.Sections do
			if coals and (Config.section(name).Position - at).Magnitude < 34 then
				coals.Color = info.color
			end
		end
		if coals and coals.Color == WHITE then
			coals.Color = VIOLET
		end
	end
end

-- Mist in the depth under the bridges. Few, big, slow
for i, q in { { 0, 82, 60 }, { -52, 60, 70 }, { 52, 60, 70 }, { -80, 0, 70 }, { 80, 0, 70 }, { -45, -72, 60 }, { 45, -72, 60 }, { 0, 150, 90 }, { -120, 110, 90 }, { 120, 110, 90 } } do
	if not Quality.Low or i <= 5 then
		mist(spot(q[1], -17, q[2]), v3(q[3], 8, q[3]), hex("a98cf0"), 4, 30, 0.8, 210)
	end
end

-- Armory: blue shafts of light from the ceiling
for i = -2, 2 do
	shaft(on("Armory", i * 11, 22, -20), on("Armory", i * 11, 5, -21.5).Position, 1.2, 6.5, hex("5f9dff"), 0.62, 120)
end
sparkles(on("Armory", 0, 9, -8), v3(48, 14, 26), hex("8fbcff"), 9, 90)
shine(on("Armory", -12, 13, -6).Position, hex("4f8cff"), 1.6, 28)
shine(on("Armory", 12, 13, -6).Position, hex("4f8cff"), 1.6, 28)
-- Bullet Lab: bubbles in the tanks, steam from the pipes
for _, t in { { 0, -17.5, 4.2, 14 }, { -22, -19, 3, 12 }, { 22, -19, 3, 12 } } do
	local tank = anchor(on("Lab", t[1], 6, t[2]), v3(t[3], 0.4, t[3]))
	emitter(tank, "glow", { Enabled = true, Rate = 16, EmissionDirection = Enum.NormalId.Top, Color = ColorSequence.new(hex("fff1cf"), hex("ffb04a")), LightEmission = 0.8, Brightness = 2, Lifetime = range(t[4] / 5, t[4] / 4), Speed = range(3, 4.4), Size = n({ k(0, 0), k(0.2, 0.5), k(1, 0.75) }), Transparency = fade(0.1), ZOffset = 3.4 })
	watch(tank, tank.Position, 120)
end
shine(on("Lab", 0, 12, -7).Position, hex("ff9a2a"), 1.9, 34)
shine(on("Lab", -20, 9, 0).Position, hex("ff9a2a"), 1.2, 22)
shine(on("Lab", 20, 9, 0).Position, hex("ff9a2a"), 1.2, 22)
for side = -1, 1, 2 do
	local steam = anchor(on("Lab", side * 21, 27.4, -15), v3(2, 0.2, 2))
	emitter(steam, "haze", { Enabled = true, Rate = 6, EmissionDirection = Enum.NormalId.Top, Color = ColorSequence.new(hex("ffc88a"), hex("6a5a86")), LightEmission = 0.2, LightInfluence = 0.5, Lifetime = range(2.6, 4), Speed = range(4, 7), SpreadAngle = Vector2.new(8, 8), Acceleration = v3(1.4, 0.4, 0.6), RotSpeed = range(-20, 20), Size = n(1.8, 8), Transparency = fade(0.7) })
	watch(steam, steam.Position, 230)
end
-- Skin Studio: violet mist in the street, light in the gate behind the figure of light
mist(on("Studio", 0, 1, -4), v3(24, 0.6, 34), hex("9a5cff"), 7, 7, 0.82, 110)
shaft(on("Studio", 0, 1.9, -19), on("Studio", 0, 25, -20).Position, 11, 8, hex("a066ff"), 0.6, 130)
sparkles(on("Studio", 0, 12, -8), v3(34, 20, 30), hex("c79bff"), 10, 100)
shine(on("Studio", 0, 13, -14).Position, hex("a45cff"), 1.8, 32)
shine(on("Studio", -9, 10, 6).Position, hex("d0b0ff"), 1.3, 24)
shine(on("Studio", 9, 10, 6).Position, hex("d0b0ff"), 1.3, 24)
-- Practice range: red smoke in the gates, embers
for i = -2, 2 do
	mist(on("Range", i * 10.26, 1.6, 2.6), v3(7, 1, 1), hex("ff3a55"), 4, 5, 0.72, 110)
end
sparkles(on("Range", 0, 12, 4), v3(54, 20, 6), hex("ff6a7c"), 9, 120)
shine(on("Range", -12, 9, 9).Position, hex("ff3a55"), 1.5, 28)
shine(on("Range", 12, 9, 9).Position, hex("ff3a55"), 1.5, 28)
-- Hall of Fame: golden light falls from above on the angel and the cup
for _, x in { -11, 0, 11 } do
	shaft(on("Ranks", x * 0.6, 33, -9), on("Ranks", x, 2, -4).Position, 2.4, 11, hex("ffd27a"), 0.68, 150)
end
sparkles(on("Ranks", 0, 17, -6), v3(26, 24, 18), hex("ffd24a"), 14, 130)
mist(on("Ranks", 0, 2.4, -4), v3(30, 0.6, 20), hex("ffc870"), 6, 6, 0.86, 100)
shine(on("Ranks", 0, 15, -4).Position, hex("ffcf7a"), 1.9, 36)
-- Library: violet whirl over the stage, warm light on the books
do
	local p = anchor(on("Daily", 0, 2, -10), v3(9, 0.4, 9))
	emitter(p, "lick", { Enabled = true, Rate = 16, Color = ColorSequence.new({ ColorSequenceKeypoint.new(0, hex("ffe0ff")), ColorSequenceKeypoint.new(0.4, hex("d95cff")), ColorSequenceKeypoint.new(1, hex("6a1fb0")) }), LightEmission = 0.95, Brightness = 1.9, Shape = Enum.ParticleEmitterShape.Cylinder, ShapeStyle = Enum.ParticleEmitterShapeStyle.Surface, Lifetime = range(0.7, 1.2), Speed = range(0.5, 1.5), Acceleration = v3(0, 5, 0), Rotation = range(-25, 25), Size = n({ k(0, 0.9), k(0.4, 2), k(1, 0.6) }), Transparency = fade(0.3) })
	emitter(p, "star", { Enabled = true, Rate = 9, EmissionDirection = Enum.NormalId.Top, Color = ColorSequence.new(hex("ffe6ff"), hex("d95cff")), LightEmission = 1, Lifetime = range(2.4, 4), Speed = range(3, 6), SpreadAngle = Vector2.new(10, 10), Size = n({ k(0, 0), k(0.3, 0.6), k(1, 0) }), Transparency = fade(0.1) })
	watch(p, p.Position, 120)
	shaft(on("Daily", 0, 1.9, -10), on("Daily", 0, 34, -10).Position, 12, 6, hex("c45cff"), 0.66, 170)
end
shine(on("Daily", 0, 12, -8).Position, hex("d07aff"), 1.6, 30)
shine(on("Daily", -12, 12, -10).Position, hex("ffb878"), 1.3, 24)
shine(on("Daily", 12, 12, -10).Position, hex("ffb878"), 1.3, 24)
-- Coin Bank: green mist out of the vault, gold glitters
mist(on("Bank", 0, 1.6, -2), v3(26, 0.8, 5), hex("3fe09a"), 7, 6, 0.76, 110)
sparkles(on("Bank", -20.6, 4.6, 2.6), v3(8, 4, 5), hex("ffd24a"), 6, 80)
sparkles(on("Bank", 20.6, 4.6, 2.6), v3(8, 4, 5), hex("ffd24a"), 6, 80)
sparkles(on("Bank", 0, 15.6, -4), v3(18, 18, 2), hex("9affd0"), 6, 100)
shine(on("Bank", 0, 16, 6).Position, hex("4affb0"), 1.7, 34)
shine(on("Bank", 0, 5, 8).Position, hex("ffd27a"), 0.8, 24)

-- Slow lights in the air round you
local air = anchor(cfn(), v3(110, 30, 110))
emitter(air, "glow", { Enabled = true, Rate = 14, Color = ColorSequence.new(PALE, VIOLET), LightEmission = 1, Brightness = 2, Lifetime = range(5, 9), Speed = range(0.4, 1.3), SpreadAngle = Vector2.new(180, 180), Size = n({ k(0, 0), k(0.4, 0.34), k(1, 0) }), Transparency = fade(0.25) })
Quality.thin(air)

-- Trees: petals fall, crowns move in the wind
type Plant = { model: Model, at: CFrame, seed: number, bend: number }
local plants: { Plant } = {}
for _, model in (lobby:WaitForChild("Garden") :: Instance):GetChildren() do
	if model:IsA("Model") then
		local at = model:GetPivot()
		local cherry = model.Name == "Cherry"
		table.insert(plants, { model = model, at = at, seed = at.X * 0.07 + at.Z * 0.05, bend = if cherry then 0.013 else 0.009 })
		if cherry then
			local box, size = model:GetBoundingBox()
			local p = anchor(box + v3(0, size.Y * 0.1, 0), size * v3(0.75, 0.3, 0.75))
			Effects.petals(p, hex("dcb4ff"))
			watch(p, p.Position, 110)
		end
	end
end

-- Movement ------------------------------------------------------------------------------------------------------------------
local last, slow = 0, 0
local shownLast = true
RunService.Heartbeat:Connect(function()
	local t = os.clock()
	if t - last < (if Quality.Low then 1 / 30 else 1 / 45) then
		return
	end
	last = t
	local inLobby = player:GetAttribute("Map") == nil
	if inLobby ~= shownLast then
		shownLast = inLobby
		folder.Parent = if inLobby then workspace else nil
	end
	if not inLobby then
		return
	end
	local eye = workspace.CurrentCamera.CFrame.Position
	if t - slow > 0.4 then
		slow = t
		air.Position = eye
		for _, w in watched do
			local near = (w.at - eye).Magnitude < w.far
			if near ~= w.on then
				w.on = near
				for _, e in w.list do
					e.Enabled = near
				end
			end
		end
		table.sort(lights, function(a, b)
			return (a.at - eye).Magnitude - a.range < (b.at - eye).Magnitude - b.range
		end)
		for i, lamp in lamps do
			local s = lights[i]
			if lamp.spot ~= s then
				lamp.spot = s
				lamp.part.Position = s.at
				lamp.light.Color, lamp.light.Range, lamp.light.Brightness = s.color, s.range, s.bright
			end
			lamp.light.Enabled = (s.at - eye).Magnitude < 170
		end
	end
	if FX.ReduceMotion then
		return
	end
	for _, lamp in lamps do -- fires flicker
		local s = lamp.spot
		if s and s.flicker > 0 then
			lamp.light.Brightness = s.bright * (0.84 + 0.2 * math.noise(t * 5, s.at.X * 0.37 + s.at.Z) + 0.1 * math.sin(t * 13 + s.at.X))
		end
	end
	for _, m in movers do
		local kind, s = m.kind, m.seed
		local d = (m.at.Position - eye).Magnitude
		if kind == "Heart" then
			m.model:PivotTo(m.at * cfn(0, math.sin(t * 0.8 + s) * 0.9 * m.size, 0) * CFrame.Angles(0, t * 0.22, 0))
		elseif kind == "Orbit" then
			m.model:PivotTo(m.at * cfn(0, math.sin(t * 0.8 + s) * 0.6 * m.size, 0) * CFrame.Angles(0.16 + 0.1 * math.sin(t * 0.3), t * 0.5, 0.14 * math.cos(t * 0.26)))
		elseif kind == "Isle" then
			m.model:PivotTo(m.at * cfn(0, math.sin(t * 0.3 + s) * 2.4, 0))
		elseif d < 260 then
			if kind == "Book" then
				m.model:PivotTo(m.at * cfn(0, math.sin(t * 1.1) * 0.6, 0) * CFrame.Angles(0.22 + 0.05 * math.sin(t * 0.7), math.sin(t * 0.45) * 0.55, 0.12 * math.sin(t * 0.6)))
			elseif kind == "Page" then
				if d < 150 then
					local middle = on("Daily", 0, m.at.Y - Config.Origin.Y, -10).Position
					local far = m.at.Position - middle
					local a = math.atan2(far.Z, far.X) + t * 0.22
					local r = v3(far.X, 0, far.Z).Magnitude
					m.model:PivotTo(cfn(middle + v3(math.cos(a) * r, math.sin(t * 0.7 + s) * 1.3, math.sin(a) * r)) * CFrame.Angles(math.sin(t * 0.9 + s) * 0.7, -a + s, math.cos(t * 0.8 + s * 2) * 0.6))
				end
			elseif kind == "Cup" then
				m.model:PivotTo(m.at * cfn(0, math.sin(t * 1.1) * 0.35, 0) * CFrame.Angles(0, math.sin(t * 0.4) * 0.5, 0))
			elseif kind == "CupRing" then
				m.model:PivotTo(m.at * cfn(0, math.sin(t * 1.1) * 0.35, 0) * CFrame.Angles(0.12, t * 0.55, 0.08))
			elseif kind == "Halo" then
				m.model:PivotTo(m.at * cfn(0, math.sin(t * 1.4 + s) * 0.14, 0))
			else -- broken stones
				m.model:PivotTo(m.at * cfn(0, math.sin(t * 0.35 + s) * 1.6, 0) * CFrame.Angles(t * 0.05 + s, t * 0.04, 0))
			end
		end
	end
	for _, p in plants do
		if (p.at.Position - eye).Magnitude < 95 * Quality.Far then
			local gust = 0.6 + 0.4 * math.sin(t * 0.5 + p.seed * 0.6)
			p.model:PivotTo(cfn(p.at.Position) * CFrame.Angles(math.sin(t * 1.5 + p.seed) * p.bend * gust, 0, math.cos(t * 1.1 + p.seed * 1.3) * p.bend * gust * 0.7) * p.at.Rotation)
		end
	end
end)
