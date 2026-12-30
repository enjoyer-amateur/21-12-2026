--!strict
-- THE ARCHIVE breathes. Everything in the lobby that moves, burns, smokes or is far away: fog in layers, ruins in the abyss,
-- islands with waterfalls, torn flags, chains, ivy and dead trees in a light wind (client/Wind), weak lamps, fires, dust, leaves.
-- Only on your own screen, only while you are in the lobby, only what is near you. Textures: vault, VFX Studio Texture Catalogue.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Effects = require(script.Parent:WaitForChild("Effects"))
local Quality = require(script.Parent:WaitForChild("Quality"))
local Sounds = require(script.Parent:WaitForChild("Sounds"))
local Wind = require(script.Parent:WaitForChild("Wind"))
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
-- Real lights are expensive. There are a few, they always go to the places nearest to you. A light never jumps: it fades out,
-- moves and fades in again. power: old lamps change it (flicker)
type Spot = { at: Vector3, color: Color3, bright: number, range: number, flicker: number, power: number }
local lights: { Spot } = {}
local function shine(at: Vector3, color: Color3, bright: number, reach: number, flicker: number?): Spot
	local s = { at = at, color = color:Lerp(PALE, 0.12), bright = bright * 0.85, range = reach, flicker = flicker or 0, power = 1 }
	table.insert(lights, s)
	return s
end
local lamps: { { part: Part, light: PointLight, spot: Spot?, now: number, leave: boolean } } = {}
for i = 1, Quality.Lights do
	local part = anchor(cfn())
	local light = Instance.new("PointLight")
	light.Enabled, light.Shadows, light.Brightness = false, false, 0
	light.Parent = part
	lamps[i] = { part = part, light = light, now = 0, leave = true }
end

-- Fire in any colour: a shine, big licks, small hot ones, embers and smoke over it ----------------------------------------
local function fire(at: CFrame, main: Color3, s: number, far: number, smoke: boolean?)
	local p = anchor(at, v3(2.6 * s, 0.3 * s, 2.6 * s))
	local hot, deep = main:Lerp(WHITE, 0.72), main:Lerp(BLACK, 0.32)
	local ramp = ColorSequence.new({ ColorSequenceKeypoint.new(0, hot), ColorSequenceKeypoint.new(0.3, main:Lerp(WHITE, 0.2)), ColorSequenceKeypoint.new(0.65, main), ColorSequenceKeypoint.new(1, deep) })
	emitter(p, "glow", { Enabled = true, Rate = 5, LockedToPart = true, Color = ColorSequence.new(main), LightEmission = 1, Brightness = 1.1, Lifetime = range(0.5, 0.8), Speed = range(0), Size = n(5.6 * s), Transparency = fade(0.76, 1), ZOffset = -0.6 })
	emitter(p, "lick", { Enabled = true, Rate = 46, Color = ramp, LightEmission = 0.95, Brightness = 2.7, Lifetime = range(0.5, 0.95), Speed = range(2.8 * s, 5.4 * s), SpreadAngle = Vector2.new(8, 8), Acceleration = v3(0.5, 3 * s, 0.2), Rotation = range(-20, 20), RotSpeed = range(-35, 35),
		Size = n({ k(0, 1.7 * s), k(0.25, 3 * s), k(0.7, 1.9 * s), k(1, 0.5 * s) }), Transparency = n({ k(0, 0.5), k(0.12, 0.03), k(0.65, 0.2), k(1, 1) }) })
	emitter(p, "lick", { Enabled = true, Rate = 24, Color = ColorSequence.new(hot, main), LightEmission = 1, Brightness = 3, Lifetime = range(0.35, 0.6), Speed = range(1.8 * s, 3.4 * s), SpreadAngle = Vector2.new(6, 6), Rotation = range(-16, 16), Size = n({ k(0, 1.2 * s), k(0.35, 1.7 * s), k(1, 0.3 * s) }), Transparency = n({ k(0, 0.4), k(0.2, 0.05), k(1, 1) }), ZOffset = 0.35 })
	emitter(p, "glow", { Enabled = true, Rate = 10, Color = ColorSequence.new(hot, main), LightEmission = 1, Brightness = 3, Lifetime = range(1.1, 2.4), Speed = range(3 * s, 7 * s), SpreadAngle = Vector2.new(20, 20), Acceleration = v3(0.8, 1.6, 0.4), Drag = 0.7, Size = n({ k(0, 0.18), k(0.7, 0.14), k(1, 0) }), Transparency = n(0, 0.2) })
	if smoke ~= false then
		local dark = main:Lerp(hex("1c1530"), 0.78)
		emitter(p, "haze", { Enabled = true, Rate = 5, Color = ColorSequence.new(main:Lerp(dark, 0.4), dark), LightEmission = 0.15, LightInfluence = 0.4, Lifetime = range(2.4, 4), Speed = range(4 * s, 6 * s), SpreadAngle = Vector2.new(7, 7), Acceleration = v3(1, 0.6, 0.4), RotSpeed = range(-20, 20), Size = n({ k(0, 0.7 * s), k(0.3, 2.4 * s), k(1, 6.4 * s) }), Transparency = fade(0.72), ZOffset = -1 })
	end
	watch(p, at.Position, far)
	shine(at.Position + v3(0, 2 * s, 0), main:Lerp(WHITE, 0.15), 1.7, 25, 1)
end
-- A fire that has gone out: only smoke
local function cold(at: CFrame, far: number)
	local p = anchor(at, v3(1.6, 0.3, 1.6))
	emitter(p, "haze", { Enabled = true, Rate = 5, Color = ColorSequence.new(hex("6b6674"), hex("4a4754")), LightEmission = 0.05, LightInfluence = 0.5, Lifetime = range(4, 6.5), Speed = range(1.6, 2.6), SpreadAngle = Vector2.new(9, 9), Drag = 0.25, WindAffectsDrag = true, RotSpeed = range(-16, 16), Size = n({ k(0, 0.5), k(0.4, 2.4), k(1, 6) }), Transparency = fade(0.76) })
	watch(p, at.Position, far)
end
-- Fog. All of it is grey first, the colour of the place only shows a little. It goes where the wind goes (Drag, WindAffectsDrag).
-- mist: puffs that stand over the floor. sheet: flat layers that lie on it, so it never cuts through the ground
local FOG, DEEP = hex("8b8699"), hex("4d495a")
local function mist(at: CFrame, size: Vector3, color: Color3, rate: number, big: number, low: number, far: number)
	local p = anchor(at, size)
	local c = color:Lerp(FOG, 0.55)
	emitter(p, "haze", { Enabled = true, Rate = rate, Color = ColorSequence.new(c, c:Lerp(DEEP, 0.45)), LightEmission = 0.12, LightInfluence = 0.3, Lifetime = range(6, 9), Speed = range(0.2, 0.7), SpreadAngle = Vector2.new(80, 80), RotSpeed = range(-6, 6), Drag = 0.2, WindAffectsDrag = true, Size = n(big * 0.7, big), Transparency = fade(low) })
	watch(p, at.Position, far)
	return p
end
local function sheet(p: Part, color: Color3, rate: number, big: number, low: number, life: number)
	emitter(p, "haze", { Enabled = true, Rate = rate, Color = ColorSequence.new(color, color:Lerp(DEEP, 0.3)), LightEmission = 0.08, LightInfluence = 0.35, EmissionDirection = Enum.NormalId.Top, Orientation = Enum.ParticleOrientation.VelocityPerpendicular, Lifetime = range(life * 0.75, life), Speed = range(0.05, 0.12), RotSpeed = range(-4, 4), Size = n({ k(0, big * 0.7), k(1, big * 1.15) }), Transparency = fade(low) })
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
local STILL = { Dome = true, Clouds = true, TowerA = true, TowerB = true, RuinA = true, RuinB = true, RuinC = true, Words = true } :: { [string]: boolean }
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
			fall.LightEmission, fall.LightInfluence, fall.Brightness = 0.3, 0, 1
			fall.Color = ColorSequence.new(hex("a9a5b8"), hex("6f6a80"))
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
			local sky = t[1] == "Dome" or t[1] == "Clouds"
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
	column.Transparency = n({ k(0, 0.84), k(0.5, 0.92), k(1, 0.82) })
	local core = shaft(spot(0, 2, 0), heart.Position - v3(0, 14, 0), 2.6, 0.9, PALE, 0.5, 420)
	core.Transparency = n({ k(0, 0.76), k(0.5, 0.88), k(1, 0.72) })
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

-- Fires: at every house in its own colour, violet ones at the bridge and the platform. A few have gone out.
-- Lanterns: a third is dead, some flicker, the others are weak
local function luck(at: Vector3, seed: number): number
	return (math.sin(math.round(at.X * 4) * 12.9898 + math.round(at.Z * 4) * 78.233 + seed) * 43758.5453) % 1
end
local function out(at: Vector3): boolean
	return luck(at, 1) < 0.24 and (at - Config.Spawn.Position).Magnitude > 40 -- not the first two you see
end
local DEAD = hex("17151d")
local flickers: { { part: BasePart, color: Color3, spot: Spot, seed: number, now: number } } = {}
for _, thing in lobby:GetChildren() do
	local glow = thing.Name == "Lamp" and thing:FindFirstChild("ArcLamp_Glow") :: BasePart?
	if glow then
		local at = (thing :: Model):GetPivot().Position
		local l = luck(at, 5)
		if l < 0.32 then
			glow.Color = DEAD
		else
			glow.Color = hex("a58a72"):Lerp(hex("94829f"), luck(at, 9)) -- old warm glass or cold violet
			local s = shine(at + v3(0, 7.2, 0), glow.Color:Lerp(WHITE, 0.25), 1.2, 22)
			if l < 0.62 then
				table.insert(flickers, { part = glow, color = glow.Color, spot = s, seed = at.X * 0.31 + at.Z * 0.17, now = 1 })
			end
		end
	end
end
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
		if out(at) then
			cold(cfn(at + v3(0, 5.2, 0)), 150)
		else
			fire(cfn(at + v3(0, 5.5, 0)), color, 0.95, 170)
		end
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
		if coals and out(at) then
			coals.Color = DEAD
		elseif coals then
			coals.Color = (if coals.Color.R == coals.Color.B then VIOLET else coals.Color):Lerp(BLACK, 0.2)
		end
	end
end

-- FOG EVERYWHERE ------------------------------------------------------------------------------------------------------------
-- 1 the depth under the bridges: few, big, slow
for i, q in { { 0, 82, 60 }, { -52, 60, 70 }, { 52, 60, 70 }, { -80, 0, 70 }, { 80, 0, 70 }, { -45, -72, 60 }, { 45, -72, 60 }, { 0, 150, 90 }, { -120, 110, 90 }, { 120, 110, 90 }, { -60, 175, 80 }, { 60, 175, 80 }, { -150, 20, 80 }, { 150, 20, 80 } } do
	if not Quality.Low or i <= 7 then
		mist(spot(q[1], -14, q[2]), v3(q[3], 9, q[3]), hex("8f88a6"), 4, 32, 0.74, 230)
	end
end
-- 2 banks that drift between the ruins and round the houses
for i = 1, if Quality.Low then 6 else 14 do
	local a = i * 2.399
	local p = anchor(cfn(Config.Origin + v3(math.sin(a) * (128 + i % 3 * 26), 6 + i % 4 * 6, 45 - math.cos(a) * (128 + i % 3 * 26))), v3(70, 10, 70))
	emitter(p, "fog", { Enabled = true, Rate = 0.9, Color = ColorSequence.new(FOG:Lerp(DEEP, 0.35), DEEP), LightEmission = 0.05, LightInfluence = 0.2, Lifetime = range(14, 20), Speed = range(0.1, 0.4), SpreadAngle = Vector2.new(180, 180), Rotation = range(-25, 25), RotSpeed = range(-2.5, 2.5), Drag = 0.12, WindAffectsDrag = true, Size = n(34, 52), Transparency = fade(0.8) })
	emitter(p, "haze", { Enabled = true, Rate = 0.9, Color = ColorSequence.new(FOG:Lerp(DEEP, 0.4), DEEP), LightEmission = 0.05, LightInfluence = 0.2, Lifetime = range(14, 20), Speed = range(0.1, 0.4), SpreadAngle = Vector2.new(180, 180), RotSpeed = range(-3, 3), Drag = 0.12, WindAffectsDrag = true, Size = n(38, 56), Transparency = fade(0.8) })
	watch(p, p.Position, 330)
end
-- 3 low fog in every house and on the two places in front
for name, info in Config.Sections do
	local p = anchor(on(name, 0, 1.5, -4), v3(48, 1, 26))
	sheet(p, FOG:Lerp(info.color, 0.16), 5, 15, 0.8, 12)
	watch(p, p.Position, 130)
end
for _, at in { Config.Auras.Position, Config.Offers[3].Position } do
	local p = anchor(cfn(at.X, Config.Origin.Y + 1.2, at.Z), v3(56, 0.8, 56))
	sheet(p, FOG, 6, 16, 0.8, 12)
	watch(p, p.Position, 140)
end
-- 4 round you wherever you walk: flat sheets on the ground, thin veils in the air, now and then a wisp that the wind takes along
local low = anchor(cfn(), v3(130, 0.8, 130))
sheet(low, FOG:Lerp(DEEP, 0.15), 15, 22, 0.8, 13)
local veil = anchor(cfn(), v3(150, 15, 150))
emitter(veil, "haze", { Enabled = true, Rate = 6, Color = ColorSequence.new(FOG:Lerp(DEEP, 0.2), DEEP), LightEmission = 0.05, LightInfluence = 0.3, Lifetime = range(10, 14), Speed = range(0.1, 0.3), SpreadAngle = Vector2.new(180, 180), RotSpeed = range(-4, 4), Drag = 0.2, WindAffectsDrag = true, Size = n(20, 30), Transparency = fade(0.9) })
local wisp = emitter(veil, "fog", { Enabled = true, Rate = 1.6, Color = ColorSequence.new(FOG, DEEP), LightEmission = 0.08, LightInfluence = 0.3, Lifetime = range(7, 10), Speed = range(0.1, 0.4), SpreadAngle = Vector2.new(180, 180), Rotation = range(-18, 18), RotSpeed = range(-3, 3), Drag = 0.45, WindAffectsDrag = true, Squash = n(-0.5), Size = n(12, 22), Transparency = fade(0.86) })
Quality.thin(low)
Quality.thin(veil)
-- 5 a pale moon behind all of it
do
	local far = anchor(spot(-70, 178, -330))
	local gui = Instance.new("BillboardGui")
	gui.Name, gui.Adornee, gui.Size, gui.LightInfluence, gui.MaxDistance = "Moon", far, UDim2.fromScale(230, 230), 0, 3000
	gui.ResetOnSpawn = false
	for i, look in { { 1, 0.86 }, { 0.42, 0.8 } } do
		local image = Instance.new("ImageLabel")
		image.BackgroundTransparency, image.Image = 1, "rbxassetid://6673021984" -- the soft glow of all effects
		image.ImageColor3, image.ImageTransparency = hex("b7b3cc"), look[2]
		image.AnchorPoint, image.Position, image.Size = Vector2.one / 2, UDim2.fromScale(0.5, 0.5), UDim2.fromScale(look[1], look[1])
		image.ZIndex = i
		image.Parent = gui
	end
	gui.Parent = far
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

-- Dust and ash in the air round you, a dry leaf here and there
local air = anchor(cfn(), v3(90, 26, 90))
emitter(air, "glow", { Enabled = true, Rate = 22, Color = ColorSequence.new(hex("a8a3b4"), hex("6f6a78")), LightEmission = 0.25, LightInfluence = 0.55, Lifetime = range(7, 11), Speed = range(0.2, 0.8), SpreadAngle = Vector2.new(180, 180), Drag = 0.35, WindAffectsDrag = true, Size = n({ k(0, 0), k(0.3, 0.17), k(1, 0) }), Transparency = fade(0.35) })
local leaves = emitter(air, "leaf", { Enabled = true, Rate = 3, Color = ColorSequence.new(hex("6b5240"), hex("3d322c")), LightEmission = 0, LightInfluence = 1, Lifetime = range(8, 11), Speed = range(0.3, 1), SpreadAngle = Vector2.new(180, 180), Acceleration = v3(0, -0.75, 0), RotSpeed = range(-90, 90), Drag = 0.5, WindAffectsDrag = true, Squash = n({ k(0, -0.6), k(0.3, 0.5), k(0.6, -0.7), k(1, 0.4) }), Size = n(0.36), Transparency = n({ k(0, 1), k(0.1, 0.05), k(0.88, 0.1), k(1, 1) }) })
Quality.thin(air)

-- What the wind moves: trees and ivy lean from their foot or their top, chains swing, flags wave in four pieces ------------
type Plant = { model: Model, at: CFrame, seed: number, bend: number, slow: number, still: boolean? }
local plants: { Plant } = {}
for _, model in (lobby:WaitForChild("Garden") :: Instance):GetChildren() do
	if model:IsA("Model") then
		local at = model:GetPivot()
		local cherry, ivy, dead = model.Name == "Cherry", model.Name == "Ivy", string.find(model.Name, "Dead") ~= nil
		table.insert(plants, { model = model, at = at, seed = at.X * 0.07 + at.Z * 0.05, bend = if ivy then 0.03 elseif cherry then 0.013 elseif dead then 0.007 else 0.01, slow = if ivy then 1.25 else 1 })
		if cherry then
			local box, size = model:GetBoundingBox()
			local p = anchor(box + v3(0, size.Y * 0.1, 0), size * v3(0.75, 0.3, 0.75))
			Effects.petals(p, hex("7d7090"))
			watch(p, p.Position, 90)
		end
	end
end
local CLOTH = { "A", "B", "C", "D" }
type Flag = { at: CFrame, long: number, seed: number, parts: { { part: BasePart, piece: number, middle: Vector3 } } }
local flags: { Flag } = {}
task.spawn(function()
	for i, f in Data.Flags do
		local size = v3(f[5], f[6], 2.1)
		local flag: Flag = { at = cfn(Config.Origin + v3(f[1], f[2], f[3])) * CFrame.Angles(0, math.rad(f[4]), 0), long = f[6] / #CLOTH, seed = i * 1.9, parts = {} }
		local color = hex(f[7])
		for number, letter in CLOTH do
			for _, template in ModelLib.family("ArcFlag" .. letter) do
				local part = template:Clone()
				part.Size = template.Size * size
				part.Color = if string.find(part.Name, "_Main") then color:Lerp(WHITE, 0.45) else color:Lerp(hex("8d8896"), 0.3) -- faded
				part.CastShadow = false
				part.Parent = folder
				local middle = (template:GetAttribute("Middle") :: Vector3) + v3(0, (number - 1) / #CLOTH, 0) -- seen from the upper edge of the piece
				table.insert(flag.parts, { part = part, piece = number, middle = middle * size })
			end
		end
		table.insert(flags, flag)
	end
end)

-- The sound of the wind: three recordings, each one plays twice, half its length apart, and one is always loud where the other
-- is silent. So you never hear a loop begin. It swells with the gusts and gets dull inside a house. Also on the maps, there it is quieter
local group = Instance.new("SoundGroup")
group.Name, group.Volume = "Wind", 0
local dull = Instance.new("EqualizerSoundEffect")
dull.LowGain, dull.MidGain, dull.HighGain = 0, -2, -7
dull.Parent = group
group.Parent = game:GetService("SoundService")
local streams: { { sound: Sound, calm: number, strong: number } } = {}
for _, s in { { "wind", 2.8, 7.5 }, { "howl", 1.2, 4 }, { "deep", 0.1, 0.24 } } :: { { any } } do
	for half = 0, 1 do
		local sound = Sounds.loop(s[1], group)
		sound.SoundGroup, sound.PlaybackSpeed, sound.Volume = group, if s[1] == "howl" then 0.88 else 0.95, 0
		task.spawn(function()
			while sound.TimeLength == 0 do
				task.wait(0.3)
			end
			sound.TimePosition = sound.TimeLength * half / 2
		end)
		table.insert(streams, { sound = sound, calm = s[2], strong = s[3] })
	end
end
local loud, inside, nextCreak = 0, 0, os.clock() + 25
local function hear(t: number, dt: number, gust: number, inLobby: boolean, eye: Vector3)
	local goal = if player:GetAttribute("Sounds") == false or player:GetAttribute("Loading") then 0 elseif inLobby then 1.3 else 0.75 -- on the maps you have to hear steps and shots
	loud += (goal - loud) * (1 - math.exp(-dt * 1.1)) -- comes and goes slowly
	group.Volume = if loud < 0.003 then 0 else loud * (1 - 0.35 * inside)
	dull.HighGain, dull.MidGain = -7 - 14 * inside, -2 - 5 * inside
	for _, s in streams do
		local long = s.sound.TimeLength
		if long > 0 then
			s.sound.Volume = (s.calm + (s.strong - s.calm) * gust) * math.sin(math.pi * s.sound.TimePosition / long) ^ 2
		end
	end
	if t > nextCreak then -- old iron, far away and quiet
		nextCreak = t + 40 + math.random() * 50
		local a = math.random() * 6.28
		Sounds.play("creak", eye + v3(math.sin(a) * 70, 14, math.cos(a) * 70))
	end
end

-- Movement ------------------------------------------------------------------------------------------------------------------
local last, slow = 0, 0
local frame = 0
local shownLast = true
local moved, places = {}, {} -- cloth: everything in one go
RunService.PreRender:Connect(function()
	local t = os.clock()
	local dt = t - last
	if Quality.Low and dt < 1 / 32 then
		return
	end
	last = t
	dt = math.min(dt, 0.1)
	frame += 1
	local inLobby = player:GetAttribute("Map") == nil
	local eye = workspace.CurrentCamera.CFrame.Position
	local gust = Wind.gust(t)
	hear(t, dt, gust, inLobby, eye)
	if inLobby ~= shownLast then
		shownLast = inLobby
		folder.Parent = if inLobby then workspace else nil
	end
	if not inLobby then
		if t - slow > 0.3 then -- under a roof the wind gets dull
			slow = t
			local up = workspace:Raycast(eye, v3(0, 45, 0))
			inside += ((if up and up.Instance.Name ~= "Crown" and up.Instance.Name ~= "Border" then 1 else 0) - inside) * 0.25
		end
		return -- the rest of the air on a map: client/MapAir
	end
	if t - slow > 0.3 then
		slow = t
		workspace.GlobalWind = Wind.Way * (Wind.Calm + (Wind.Strong - Wind.Calm) * gust)
		leaves.Rate = (0.8 + 4 * gust) * Quality.Particles
		wisp.Rate = (0.4 + 1.6 * gust) * Quality.Particles
		air.Position = eye
		low.Position = v3(eye.X, Config.Origin.Y + 1, eye.Z)
		veil.Position = v3(eye.X, Config.Origin.Y + 12, eye.Z)
		local roof = 0
		for name in Config.Sections do
			local p = Config.section(name):PointToObjectSpace(eye)
			if math.abs(p.X) < 28 and math.abs(p.Z) < 24 and p.Y < 30 and name ~= "Range" then
				roof = 1
			end
		end
		inside += (roof - inside) * 0.25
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
		local wanted: { [Spot]: boolean } = {}
		for i = 1, #lamps do
			wanted[lights[i]] = true
		end
		for _, lamp in lamps do
			lamp.leave = not (lamp.spot and wanted[lamp.spot :: Spot])
			if not lamp.leave then
				wanted[lamp.spot :: Spot] = nil -- already has its lamp
			end
		end
		for _, lamp in lamps do
			if lamp.leave and lamp.now < 0.03 then
				local s = next(wanted)
				if s then
					wanted[s] = nil
					lamp.spot, lamp.leave = s, false
					lamp.part.Position = s.at
					lamp.light.Color, lamp.light.Range = s.color, s.range
				end
			end
		end
	end
	for _, f in flickers do -- old lamps: long on, sometimes they stutter
		local v = math.noise(t * 1.7, f.seed) + 0.5 * math.noise(t * 7.3, f.seed + 40)
		local goal = if v > -0.22 then 0.85 + 0.15 * math.noise(t * 3, f.seed + 9) else 0.12
		f.now += (goal - f.now) * (1 - math.exp(-dt * 16))
		f.spot.power = f.now
		if frame % 2 == 0 and (f.spot.at - eye).Magnitude < 160 then
			f.part.Color = DEAD:Lerp(f.color, f.now)
		end
	end
	for _, lamp in lamps do
		local s = lamp.spot
		if s then
			local goal = if lamp.leave or (s.at - eye).Magnitude > 170 then 0 else 1
			lamp.now += (goal - lamp.now) * (1 - math.exp(-dt * 5))
			local fire = if s.flicker > 0 then 0.84 + 0.2 * math.noise(t * 5, s.at.X * 0.37 + s.at.Z) + 0.1 * math.sin(t * 13 + s.at.X) else 1
			lamp.light.Brightness = s.bright * s.power * lamp.now * fire
			lamp.light.Enabled = lamp.now > 0.02
		end
	end
	if FX.ReduceMotion then
		return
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
			elseif kind == "Chain" then
				local g = 0.25 + 0.75 * Wind.at(m.at.Position, t)
				m.model:PivotTo(m.at * CFrame.Angles(math.sin(t * 1.35 + s) * 0.035 * g, math.sin(t * 0.4 + s) * 0.12, math.cos(t * 1.22 + s) * 0.028 * g))
			elseif kind == "Halo" then
				m.model:PivotTo(m.at * cfn(0, math.sin(t * 1.4 + s) * 0.14, 0))
			else -- broken stones
				m.model:PivotTo(m.at * cfn(0, math.sin(t * 0.35 + s) * 1.6, 0) * CFrame.Angles(t * 0.05 + s, t * 0.04, 0))
			end
		end
	end
	for i, p in plants do -- near ones every picture, the others every third one
		local far = (p.at.Position - eye).Magnitude
		if far < 70 or (far < 150 * Quality.Far and (i + frame) % 3 == 0) then
			local g = 0.35 + 0.95 * Wind.at(p.at.Position, t)
			local s = t * p.slow
			local lean = p.bend * g * 0.9 -- a little with the wind, and round that it sways
			p.model:PivotTo(cfn(p.at.Position) * CFrame.Angles(lean * Wind.Way.Z + math.sin(s * 1.15 + p.seed) * p.bend * g, 0, -lean * Wind.Way.X + math.cos(s * 0.87 + p.seed * 1.3) * p.bend * g * 0.7) * p.at.Rotation)
		end
	end
	table.clear(moved)
	table.clear(places)
	for i, f in flags do
		local far = (f.at.Position - eye).Magnitude
		if far < 90 or (far < 220 and (i + frame) % 3 == 0) then
			local g = Wind.at(f.at.Position, t)
			local s = t * 1.55 + f.seed
			local at = f.at
			for _, piece in f.parts do -- sorted: upper pieces first
				local number = piece.piece
				if piece.middle and number ~= (f :: any).step then
					(f :: any).step = number
					if number > 1 then
						at *= cfn(0, -f.long, 0)
					end
					local wave = math.sin(s - number * 0.95) * (0.014 + 0.05 * g) * (0.5 + number * 0.25)
					at *= CFrame.Angles(-(0.03 + 0.045 * g) - wave, 0, math.sin(s * 0.6 - number * 0.7) * 0.012 * (0.4 + g))
				end
				table.insert(moved, piece.part)
				table.insert(places, at * cfn(piece.middle))
			end
			(f :: any).step = 0
		end
	end
	if #moved > 0 then
		workspace:BulkMoveTo(moved, places, Enum.BulkMoveMode.FireCFrameChanged)
	end
end)
