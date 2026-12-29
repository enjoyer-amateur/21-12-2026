--!strict
-- Every map has its own light, air and weather. Only on your own screen, so matches on different maps don't disturb each other.
local Lighting = game:GetService("Lighting")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Effects = require(script.Parent:WaitForChild("Effects"))
local Sounds = require(script.Parent:WaitForChild("Sounds"))
local MapBuilder = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("Maps"):WaitForChild("MapBuilder"))
local player = Players.LocalPlayer
local hex, rgb = Color3.fromHex, Color3.fromRGB
local emitter, fade = Effects.emitter, Effects.fade

type Mood = { light: { [string]: any }, air: { [string]: any }, colour: { [string]: any }, sun: number?, bloom: number?, weather: string?, ground: { [string]: string }?, water: { string | number }? }
local Moods: { [string]: Mood } = {
	["Oil Rig"] = { -- evening at sea
		light = { ClockTime = 17.1, GeographicLatitude = 18, Brightness = 2.3, Ambient = rgb(98, 88, 104), OutdoorAmbient = rgb(132, 122, 142), ColorShift_Top = rgb(70, 38, 6) },
		air = { Density = 0.3, Offset = 0.15, Color = rgb(244, 196, 150), Decay = rgb(120, 104, 150), Glare = 0.35, Haze = 1.5 },
		colour = { TintColor = rgb(255, 242, 226), Saturation = 0.1, Contrast = 0.06 }, sun = 0.07, water = { "1f4a5c", 0.25, 0.28, 12 } },
	["Hydro Dam"] = { -- clear morning, mist over the river
		light = { ClockTime = 9.3, GeographicLatitude = 30, Brightness = 2.4, Ambient = rgb(92, 102, 118), OutdoorAmbient = rgb(128, 142, 158), ColorShift_Top = rgb(30, 24, 8) },
		air = { Density = 0.31, Offset = 0.1, Color = rgb(202, 224, 236), Decay = rgb(110, 146, 170), Glare = 0.1, Haze = 1.2 },
		colour = { TintColor = rgb(250, 255, 252), Saturation = 0.1, Contrast = 0.05 }, weather = "mist",
		ground = { Grass = "79a84a", LeafyGrass = "64853a", Rock = "7d7f7c", Ground = "8a7656", Mud = "6d5c45" }, water = { "2f7f86", 0.45, 0.12, 8 } },
	["Airport"] = { -- golden hour, the lamps are on
		light = { ClockTime = 17.35, GeographicLatitude = 34, Brightness = 2.1, Ambient = rgb(96, 92, 112), OutdoorAmbient = rgb(128, 122, 142), ColorShift_Top = rgb(62, 36, 8) },
		air = { Density = 0.29, Offset = 0.2, Color = rgb(250, 210, 168), Decay = rgb(130, 116, 160), Glare = 0.3, Haze = 1.7 },
		colour = { TintColor = rgb(255, 245, 232), Saturation = 0.06, Contrast = 0.06 }, sun = 0.06,
		ground = { Grass = "8aa84e", LeafyGrass = "768f42", Asphalt = "5a5d62", Concrete = "a9a7a2", Pavement = "9c9a93", Ground = "8f7d5e" } },
	["Rocket Base"] = { -- hot desert afternoon
		light = { ClockTime = 15.2, GeographicLatitude = 22, Brightness = 2.6, Ambient = rgb(112, 98, 92), OutdoorAmbient = rgb(146, 132, 124), ColorShift_Top = rgb(44, 28, 4) },
		air = { Density = 0.3, Offset = 0.1, Color = rgb(242, 214, 176), Decay = rgb(190, 142, 104), Glare = 0.2, Haze = 1.6 },
		colour = { TintColor = rgb(255, 248, 236), Saturation = 0.05, Contrast = 0.06 }, sun = 0.04, weather = "dust",
		ground = { Sand = "dcb57c", Sandstone = "bd7f4d", Rock = "a8764f", Ground = "b08a5c", Asphalt = "6a635c", Concrete = "b3aa9c" } },
	["Rail Yard"] = { -- grey day in the city
		light = { ClockTime = 11.2, GeographicLatitude = 48, Brightness = 1.55, Ambient = rgb(102, 106, 114), OutdoorAmbient = rgb(140, 146, 154), ColorShift_Top = rgb(6, 8, 12) },
		air = { Density = 0.36, Offset = 0.25, Color = rgb(196, 204, 210), Decay = rgb(132, 144, 156), Glare = 0, Haze = 2.3 },
		colour = { TintColor = rgb(246, 250, 255), Saturation = -0.04, Contrast = 0.07 }, weather = "mist",
		ground = { Ground = "857868", Mud = "6b6156", Grass = "76914c", Slate = "6d6b69", Pavement = "8d8b86", Cobblestone = "7b7a77", Asphalt = "55575a" } },
	["Cargo Ship"] = { -- bright day on the ocean
		light = { ClockTime = 13.4, GeographicLatitude = 26, Brightness = 2.6, Ambient = rgb(90, 100, 122), OutdoorAmbient = rgb(126, 140, 166), ColorShift_Top = rgb(24, 20, 6) },
		air = { Density = 0.26, Offset = 0.1, Color = rgb(196, 224, 246), Decay = rgb(96, 148, 200), Glare = 0.15, Haze = 1 },
		colour = { TintColor = rgb(252, 254, 255), Saturation = 0.12, Contrast = 0.06 }, sun = 0.04, water = { "1d5f8a", 0.3, 0.2, 10 } },
	["Frost Valley"] = { -- cold blue afternoon, snow falls, warm windows. Darker than you think, because everything is white
		light = { ClockTime = 16.4, GeographicLatitude = 42, Brightness = 1.7, Ambient = rgb(84, 96, 122), OutdoorAmbient = rgb(108, 124, 154), ColorShift_Top = rgb(26, 14, 2) },
		air = { Density = 0.33, Offset = 0.15, Color = rgb(196, 212, 236), Decay = rgb(116, 136, 178), Glare = 0.1, Haze = 1.8 },
		colour = { TintColor = rgb(240, 246, 255), Saturation = 0.04, Contrast = 0.08 }, weather = "snow",
		ground = { Snow = "e6eefb", Ice = "9fc4de", Glacier = "bfd8ea", Rock = "70747d", Slate = "5f636c", Ground = "8d8577" }, water = { "3b7f9c", 0.35, 0.05, 4 } },
}

-- Colours of the ground and the water, per map. Everything not named keeps its normal colour.
local terrain = workspace.Terrain
local plain: { [Enum.Material]: Color3 } = {}
local sea: { any }? = nil
local function land(mood: Mood?)
	for material, color in plain do
		terrain:SetMaterialColor(material, color)
	end
	table.clear(plain)
	for name, color in if mood and mood.ground then mood.ground else {} do
		local material = (Enum.Material :: any)[name]
		plain[material] = terrain:GetMaterialColor(material)
		terrain:SetMaterialColor(material, hex(color))
	end
	sea = sea or { terrain.WaterColor, terrain.WaterTransparency, terrain.WaterWaveSize, terrain.WaterWaveSpeed }
	local w = if mood and mood.water then { hex(mood.water[1] :: string), mood.water[2], mood.water[3], mood.water[4] } else sea :: { any }
	terrain.WaterColor, terrain.WaterTransparency, terrain.WaterWaveSize, terrain.WaterWaveSpeed = w[1], w[2], w[3], w[4]
end

-- What the lobby looks like (set by the server), so we can go back to it
local home: { [Instance]: { [string]: any } } = {}
local function keep(thing: Instance, names: { string })
	local values = {}
	for _, name in names do
		values[name] = (thing :: any)[name]
	end
	home[thing] = values
end
local function apply(thing: Instance?, values: { [string]: any })
	for name, value in if thing then values else {} do
		(thing :: any)[name] = value
	end
end
local air: Atmosphere, colour: ColorCorrectionEffect, rays: SunRaysEffect?
-- What all maps share: the day sky and softer shine. The lobby has fog (server/Atmosphere)
local DAY = { SkyboxBk = 6778646360, SkyboxDn = 6778658683, SkyboxFt = 6778648039, SkyboxLf = 6778649136, SkyboxRt = 6778650519, SkyboxUp = 6778658364 }
local MAPS = {
	light = { FogStart = 0, FogEnd = 100000, EnvironmentDiffuseScale = 0.5, EnvironmentSpecularScale = 0.4, ShadowSoftness = 0.25 },
	sky = { SunAngularSize = 12, MoonAngularSize = 9, StarCount = 1500, CelestialBodiesShown = true } :: { [string]: any },
	bloom = { Intensity = 0.35, Size = 18, Threshold = 1.7 },
}
for side, id in DAY do
	MAPS.sky[side] = "rbxassetid://" .. string.format("%d", id)
end
local sky: Sky?, bloom: BloomEffect?
local function lobbyLook() -- taken when the first match starts, then the server is surely ready
	air = ReplicatedStorage:WaitForChild("MapAir") :: Atmosphere
	colour = Lighting:WaitForChild("Colours") :: ColorCorrectionEffect
	rays = Lighting:FindFirstChildOfClass("SunRaysEffect")
	keep(Lighting, { "ClockTime", "GeographicLatitude", "Brightness", "Ambient", "OutdoorAmbient", "ColorShift_Top", "EnvironmentDiffuseScale", "EnvironmentSpecularScale", "ShadowSoftness", "FogColor", "FogStart", "FogEnd" })
	sky = Lighting:FindFirstChildOfClass("Sky")
	bloom = Lighting:FindFirstChildOfClass("BloomEffect")
	if sky then
		keep(sky, { "SkyboxBk", "SkyboxDn", "SkyboxFt", "SkyboxLf", "SkyboxRt", "SkyboxUp", "SunAngularSize", "MoonAngularSize", "StarCount", "CelestialBodiesShown" })
	end
	if bloom then
		keep(bloom, { "Intensity", "Size", "Threshold" })
	end
	keep(air, { "Density", "Offset", "Color", "Decay", "Glare", "Haze" })
	keep(colour, { "TintColor", "Saturation", "Contrast" })
	if rays then
		keep(rays, { "Intensity" })
	end
end

-- Fire, smoke and steam at fixed places ------------------------------------------------
local folder = Instance.new("Folder")
folder.Name = "MapEffects"
folder.Parent = workspace
local n, k = NumberSequence.new, NumberSequenceKeypoint.new
local WHITE = Color3.new(1, 1, 1)
local pulses: { { part: Part, on: number, off: number, seed: number } } = {}
local FIRE = ColorSequence.new({ ColorSequenceKeypoint.new(0, hex("fff1b8")), ColorSequenceKeypoint.new(0.35, hex("ffa53a")), ColorSequenceKeypoint.new(1, hex("d8431c")) })
local function spot(position: Vector3, size: Vector3): Part
	local p = Instance.new("Part")
	p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = true, false, false, false, false
	p.Transparency, p.Size, p.Position = 1, size, position
	p.Parent = folder
	return p
end
-- Real fire. s = how big. smoke: how dark the smoke over it is (0 = none)
type Flicker = { light: PointLight, base: number, seed: number }
local flickers: { Flicker } = {}
local HOT = ColorSequence.new({ ColorSequenceKeypoint.new(0, hex("fffbe0")), ColorSequenceKeypoint.new(0.4, hex("ffd35a")), ColorSequenceKeypoint.new(1, hex("ff8a1f")) })
local EMBER = ColorSequence.new(hex("ffd27a"), hex("ff6a1f"))
local function fire(at: Vector3, s: number, wide: number, tall: number, smoke: number, wind: Vector3?)
	local p = spot(at, Vector3.new(wide * s, 0.3 * s, wide * s))
	local up = wind or Vector3.new(0.4, 0, 0.2)
	emitter(p, "glow", { Enabled = true, Rate = 6, LockedToPart = true, Color = ColorSequence.new(hex("ffb347"), hex("ff7a1f")), LightEmission = 1, Brightness = 1.3, Lifetime = NumberRange.new(0.5, 0.8), Speed = NumberRange.new(0), Size = n((wide + 2.6) * s), Transparency = fade(0.72, 1), ZOffset = -0.6 })
	emitter(p, "lick", { Enabled = true, Rate = 40, Color = FIRE, LightEmission = 0.95, Brightness = 2.2, Lifetime = NumberRange.new(0.55, 0.95), Speed = NumberRange.new(2.4 * tall * s, 4.6 * tall * s), SpreadAngle = Vector2.new(9, 9), Acceleration = up * 2 + Vector3.new(0, 2.5 * tall * s, 0), Rotation = NumberRange.new(-20, 20), RotSpeed = NumberRange.new(-35, 35),
		Size = n({ k(0, 1.5 * s), k(0.25, 2.5 * s), k(0.7, 1.7 * s), k(1, 0.5 * s) }), Transparency = n({ k(0, 0.55), k(0.12, 0.05), k(0.65, 0.25), k(1, 1) }) })
	emitter(p, "lick", { Enabled = true, Rate = 24, Color = HOT, LightEmission = 1, Brightness = 2.6, Lifetime = NumberRange.new(0.35, 0.6), Speed = NumberRange.new(1.6 * tall * s, 3 * tall * s), SpreadAngle = Vector2.new(7, 7), Rotation = NumberRange.new(-16, 16),
		Size = n({ k(0, 1.1 * s), k(0.35, 1.5 * s), k(1, 0.3 * s) }), Transparency = n({ k(0, 0.4), k(0.2, 0.05), k(1, 1) }), ZOffset = 0.35 })
	emitter(p, "glow", { Enabled = true, Rate = 9, Color = EMBER, LightEmission = 1, Brightness = 3, Lifetime = NumberRange.new(1, 2.2), Speed = NumberRange.new(3 * tall * s, 7 * tall * s), SpreadAngle = Vector2.new(22, 22), Acceleration = up * 3 + Vector3.new(0, 1.5, 0), Drag = 0.7, Size = n({ k(0, 0.17), k(0.7, 0.13), k(1, 0) }), Transparency = n(0, 0.2) })
	if smoke > 0 then
		local grey = Color3.fromHex("8b8784"):Lerp(Color3.fromHex("2f2c2b"), smoke)
		emitter(p, "haze", { Enabled = true, Rate = 5, Color = ColorSequence.new(grey, grey:Lerp(WHITE, 0.35)), LightEmission = 0, LightInfluence = 0.85, Lifetime = NumberRange.new(2.6, 4.4), Speed = NumberRange.new(4 * tall * s, 6 * tall * s), SpreadAngle = Vector2.new(7, 7), Acceleration = up * 3 + Vector3.new(0, 0.8, 0),
			Size = n({ k(0, 0.6 * s), k(0.25, 2.2 * s), k(1, 7 * s) }), Transparency = n({ k(0, 1), k(0.2, 0.8 - smoke * 0.15), k(1, 1) }), ZOffset = -1 })
	end
	local light = Instance.new("PointLight")
	light.Color, light.Range, light.Brightness, light.Shadows = hex("ff9a45"), math.min(16 + 9 * s, 60), 1.8, false
	local lamp = spot(at + Vector3.new(0, 1.6 * s, 0), Vector3.one * 0.2)
	light.Parent = lamp
	table.insert(flickers, { light = light, base = 1.8, seed = at.X * 0.37 + at.Z * 0.71 })
	local sound = Sounds.loop("fire", p)
	sound.PlaybackSpeed = 1.15 - 0.12 * math.min(s, 3)
end
local Fixed: { [string]: (Vector3, number) -> () } = {
	fire = function(at, s) -- logs, wreck, open fire
		fire(at, s, 1.5, 1, 0.35)
	end,
	campfire = function(at, s)
		fire(at + Vector3.new(0, 0.7, 0), 1.1 * s, 1.5, 1, 0.25)
	end,
	barrel = function(at, s) -- burning oil drum: at = rim
		fire(at, 0.75 * s, 1.5, 1, 0.6)
	end,
	torch = function(at, s)
		fire(at, 0.5 * s, 0.7, 1.1, 0)
	end,
	fireplace = function(at, s) -- in a room: small, no smoke
		fire(at, 0.7 * s, 1.6, 0.6, 0, Vector3.zero)
	end,
	flare = function(at, s) -- the gas flame on top of a tower
		fire(at, 1.7 * s, 1, 1.7, 0.7, Vector3.new(2.2, 0, 0.6))
	end,
	sparks = function(at, s) -- welding, broken cables: short showers
		local p = spot(at, Vector3.one * 0.3)
		emitter(p, "glow", { Enabled = true, Rate = 34, Color = ColorSequence.new(hex("ffffff"), hex("ffb648")), LightEmission = 1, Brightness = 4, Lifetime = NumberRange.new(0.25, 0.7), Speed = NumberRange.new(6 * s, 15 * s), SpreadAngle = Vector2.new(60, 60), Acceleration = Vector3.new(0, -34, 0), Orientation = Enum.ParticleOrientation.VelocityParallel, Rotation = NumberRange.new(0), Squash = n(1.6), Size = n(0.16, 0.03), Transparency = n(0, 0.4) })
		table.insert(pulses, { part = p, on = 0.5, off = 1.7, seed = at.X * 0.13 + at.Z * 0.29 })
	end,
	spray = function(at, s) -- fine water where a lot of it falls down
		local p = spot(at, Vector3.new(14, 1, 8) * s)
		emitter(p, "haze", { Enabled = true, Rate = 16, Color = ColorSequence.new(hex("f7fcff"), hex("dcebf2")), LightEmission = 0.15, LightInfluence = 0.8, Lifetime = NumberRange.new(1.4, 2.6), Speed = NumberRange.new(3, 8), SpreadAngle = Vector2.new(50, 50), Acceleration = Vector3.new(0, -2, 0), Drag = 0.8, Size = n(2.4 * s, 7 * s), Transparency = fade(0.72) })
	end,
	steam = function(at, s)
		local p = spot(at, Vector3.new(10, 1, 10))
		emitter(p, "haze", { Enabled = true, Rate = 9, Color = ColorSequence.new(hex("f4f6f8"), hex("d8dde2")), LightEmission = 0.1, LightInfluence = 0.8, Lifetime = NumberRange.new(3, 5), Speed = NumberRange.new(2, 5), SpreadAngle = Vector2.new(70, 70), Drag = 0.6, Size = n(2 * s, 4.4 * s), Transparency = fade(0.66) })
	end,
	vapour = function(at, s) -- cold air that creeps over the floor (cryo tanks, ice)
		local p = spot(at, Vector3.new(12, 0.4, 12) * s)
		emitter(p, "haze", { Enabled = true, Rate = 11, Color = ColorSequence.new(hex("f2f8ff"), hex("dce8f2")), LightEmission = 0.1, LightInfluence = 0.8, Lifetime = NumberRange.new(2.4, 4), Speed = NumberRange.new(0.4, 1.4), SpreadAngle = Vector2.new(85, 85), Acceleration = Vector3.new(0.5, -0.25, 0.2), Drag = 0.4, Size = n(2.2 * s, 5.5 * s), Transparency = fade(0.74) })
	end,
	falls = function(at, s) -- a sheet of falling water, at = top middle
		local p = spot(at, Vector3.new(14 * s, 0.4, 1.6 * s))
		local time = math.sqrt(2 * 12 * s / 60)
		emitter(p, "glow", { Enabled = true, Rate = 90, Color = ColorSequence.new(hex("f4fbff"), hex("bfe2f0")), LightEmission = 0.2, LightInfluence = 0.6, EmissionDirection = Enum.NormalId.Bottom, Lifetime = NumberRange.new(time, time * 1.1), Speed = NumberRange.new(3, 6), SpreadAngle = Vector2.new(3, 3), Acceleration = Vector3.new(0, -52, 0), Orientation = Enum.ParticleOrientation.VelocityParallel, Rotation = NumberRange.new(0), Squash = n(2.4), Size = n(0.9 * s, 1.5 * s), Transparency = n(0.25, 0.7) })
		emitter(p, "haze", { Enabled = true, Rate = 14, Color = ColorSequence.new(hex("ffffff"), hex("e6f3fa")), LightEmission = 0.1, LightInfluence = 0.8, EmissionDirection = Enum.NormalId.Bottom, Lifetime = NumberRange.new(time, time * 1.3), Speed = NumberRange.new(6, 9), Acceleration = Vector3.new(0, -40, 0), Size = n(1.6 * s, 4 * s), Transparency = fade(0.7) })
	end,
	vent = function(at, s) -- a thin jet of steam out of a pipe or a grate
		local p = spot(at, Vector3.new(0.6, 0.2, 0.6) * s)
		emitter(p, "haze", { Enabled = true, Rate = 12, Color = ColorSequence.new(hex("ffffff"), hex("e4e9ee")), LightEmission = 0.1, LightInfluence = 0.8, Lifetime = NumberRange.new(0.8, 1.6), Speed = NumberRange.new(5 * s, 8 * s), SpreadAngle = Vector2.new(8, 8), Drag = 1.2, Size = n(0.5 * s, 2.6 * s), Transparency = fade(0.62) })
	end,
	chimney = function(at, s)
		local p = spot(at, Vector3.new(1.4, 0.4, 1.4))
		emitter(p, "haze", { Enabled = true, Rate = 5, Color = ColorSequence.new(hex("cfd6de"), hex("eef2f6")), LightEmission = 0, LightInfluence = 0.9, Lifetime = NumberRange.new(4, 6), Speed = NumberRange.new(3, 5), SpreadAngle = Vector2.new(8, 8), Acceleration = Vector3.new(1.4, 0.4, 0.6), Size = n(1.4 * s, 6 * s), Transparency = fade(0.62) })
	end,
}

-- Weather follows the camera
local cloud: Part? = nil
local lift = Vector3.zero
local function weather(kind: string?)
	cloud = nil
	if kind == "snow" then
		local p = spot(Vector3.zero, Vector3.new(110, 1, 110))
		lift = Vector3.new(0, 34, 0)
		emitter(p, "glow", { Enabled = true, Rate = 420, Color = ColorSequence.new(Color3.new(1, 1, 1)), LightEmission = 0.25, LightInfluence = 0.6, EmissionDirection = Enum.NormalId.Bottom, Lifetime = NumberRange.new(5, 7), Speed = NumberRange.new(7, 11), SpreadAngle = Vector2.new(18, 18), Acceleration = Vector3.new(1.2, 0, 0.6), Size = n(0.24), Transparency = fade(0.12) })
		cloud = p
	elseif kind == "dust" or kind == "mist" then
		local p = spot(Vector3.zero, Vector3.new(170, 6, 170))
		lift = Vector3.new(0, -2, 0)
		local dusty = kind == "dust"
		emitter(p, "haze", { Enabled = true, Rate = if dusty then 9 else 6, Color = ColorSequence.new(if dusty then hex("dcb888") else hex("dfe6ea")), LightEmission = 0, LightInfluence = 0.9, Lifetime = NumberRange.new(6, 9), Speed = NumberRange.new(2, 5), SpreadAngle = Vector2.new(180, 180), Acceleration = if dusty then Vector3.new(1.5, 0.1, 0.4) else Vector3.zero, Size = n(6, 10), Transparency = fade(if dusty then 0.86 else 0.88) })
		cloud = p
	end
end
RunService.Heartbeat:Connect(function()
	local t = os.clock()
	for _, f in flickers do
		f.light.Brightness = f.base * (0.86 + 0.16 * math.noise(t * 5, f.seed) + 0.1 * math.sin(t * 13 + f.seed))
	end
	for _, p in pulses do
		local on = (t + p.seed) % (p.on + p.off) < p.on
		for _, e in p.part:GetChildren() do
			if e:IsA("ParticleEmitter") and e.Enabled ~= on then
				e.Enabled = on
			end
		end
	end
	if cloud then
		cloud.Position = workspace.CurrentCamera.CFrame.Position + workspace.CurrentCamera.CFrame.LookVector * Vector3.new(26, 0, 26) + lift
	end
end)

local shown: number? = nil
local function change()
	local index = player:GetAttribute("Map") :: number?
	if index == shown then
		return
	end
	shown = index
	if index and next(home) == nil then
		lobbyLook()
	end
	folder:ClearAllChildren()
	table.clear(flickers)
	table.clear(pulses)
	cloud = nil
	for thing, values in home do
		apply(thing, values)
	end
	local map = index and MapBuilder.Data[index]
	local mood = map and Moods[map.Name]
	land(mood)
	if air then
		air.Parent = if mood then Lighting else ReplicatedStorage
	end
	workspace.GlobalWind = if mood then Vector3.new(4, 0, 2) else Vector3.new(1.8, 0, 0.9)
	if not map or not mood or not index then
		return
	end
	apply(Lighting, MAPS.light)
	apply(sky, MAPS.sky)
	apply(bloom, MAPS.bloom)
	apply(Lighting, mood.light)
	apply(air, mood.air)
	apply(colour, mood.colour)
	apply(rays, { Intensity = mood.sun or 0.02 })
	local origin = MapBuilder.origin(index)
	for _, e in map.Effects do
		local make = Fixed[e[1]]
		if make then
			make(origin + Vector3.new(e[2], e[3], e[4]), e[5])
		end
	end
	if map.Sea then -- the real water ends 1000 studs away, from there plates in its colour go on to the horizon
		local top = map.Water[1][5]
		local colour = hex(if mood.water then mood.water[1] :: string else "1d5f8a"):Lerp(mood.air.Color, 0.12)
		for x = -3, 3 do
			for z = -3, 3 do
				if x ~= 0 or z ~= 0 then
					local p = spot(origin + Vector3.new(x * 2000, top - 0.6, z * 2000), Vector3.new(2000, 1, 2000))
					p.Transparency, p.Color, p.Material, p.Reflectance = 0, colour, Enum.Material.SmoothPlastic, 0.12
				end
			end
		end
	end
	weather(mood.weather)
end
player:GetAttributeChangedSignal("Map"):Connect(change)
change()
