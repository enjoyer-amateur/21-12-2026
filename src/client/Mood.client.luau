--!strict
-- Every map has the dark, foggy mood of the lobby in its own colour: light, fog, water, fires, snow. Only on your own screen.
-- Too dark or too bright: LIGHT. How far you can see: SIGHT. The fog layers, ash, moon and moving trees: client/MapAir.
local Lighting = game:GetService("Lighting")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Effects = require(script.Parent:WaitForChild("Effects"))
local Quality = require(script.Parent:WaitForChild("Quality"))
local Sounds = require(script.Parent:WaitForChild("Sounds"))
local Extras = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("Maps"):WaitForChild("Extras"))
local MapAir = require(script.Parent:WaitForChild("MapAir"))
local MapBuilder = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("Maps"):WaitForChild("MapBuilder"))
local player = Players.LocalPlayer
local hex, rgb = Color3.fromHex, Color3.fromRGB
local emitter, fade = Effects.emitter, Effects.fade

local LIGHT = 1 -- 1 = as made, 1.3 = brighter, 0.8 = darker
local SIGHT = 540 -- studs until there is only fog. A map is about 480 long, so you see people everywhere, far ones paler

-- fog: colour of the fog and the sky. inside, outside: light in rooms and in the open. moon: how strong the light from above is
type Mood = { fog: string, inside: Color3, outside: Color3, moon: number, tint: Color3, bits: string, weather: string?, ground: { [string]: string }?, water: { string | number }? }
local Moods: { [string]: Mood } = {
	["Oil Rig"] = { fog = "343c47", inside = rgb(74, 78, 88), outside = rgb(84, 90, 102), moon = 1, tint = rgb(243, 248, 255), bits = "ash", water = { "152a35", 0.2, 0.32, 13 } },
	["Hydro Dam"] = { fog = "3a4444", inside = rgb(73, 78, 78), outside = rgb(86, 93, 93), moon = 1.05, tint = rgb(243, 253, 248), bits = "leaves",
		ground = { Grass = "5d7044", LeafyGrass = "4e5f38", Rock = "70736f", Ground = "6d5f4c", Mud = "574c3d" }, water = { "1f4a4e", 0.35, 0.14, 8 } },
	["Airport"] = { fog = "453d47", inside = rgb(80, 74, 80), outside = rgb(95, 88, 95), moon = 1.05, tint = rgb(255, 247, 246), bits = "leaves",
		ground = { Grass = "66703f", LeafyGrass = "566035", Asphalt = "54565c", Concrete = "918f8c", Pavement = "88867f", Ground = "756750" } },
	["Rocket Base"] = { fog = "4c4039", inside = rgb(84, 76, 70), outside = rgb(98, 89, 81), moon = 1.05, tint = rgb(255, 247, 238), bits = "sand",
		ground = { Sand = "a88c66", Sandstone = "8e6343", Rock = "7f5e47", Ground = "86694a", Asphalt = "5c5651", Concrete = "958e84" } },
	["Rail Yard"] = { fog = "3d3e48", inside = rgb(75, 76, 84), outside = rgb(88, 89, 99), moon = 1, tint = rgb(247, 248, 255), bits = "leaves",
		ground = { Ground = "6f6558", Mud = "5b5249", Grass = "5c6b40", Slate = "605f5e", Pavement = "7c7a76", Cobblestone = "6d6c6a", Asphalt = "4f5154" } },
	["Cargo Ship"] = { fog = "323b4c", inside = rgb(72, 78, 94), outside = rgb(82, 90, 110), moon = 1, tint = rgb(243, 247, 255), bits = "ash", water = { "13293f", 0.22, 0.26, 11 } },
	["Frost Valley"] = { fog = "525a6e", inside = rgb(68, 74, 90), outside = rgb(74, 82, 102), moon = 0.8, tint = rgb(240, 246, 255), bits = "ash", weather = "snow", -- everything is white, so less light
		ground = { Snow = "c3cbdc", Ice = "86a8c0", Glacier = "a3bbcd", Rock = "646872", Slate = "565a63", Ground = "77705f" }, water = { "2a5a70", 0.3, 0.05, 4 } },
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
local function lobbyLook() -- taken when the first match starts, then the server is surely ready
	local colour = Lighting:WaitForChild("Colours") :: ColorCorrectionEffect
	keep(Lighting, { "Brightness", "Ambient", "OutdoorAmbient", "ColorShift_Top", "FogColor", "FogStart", "FogEnd" })
	keep(colour, { "TintColor", "Saturation", "Contrast" })
end
local function lit(c: Color3): Color3
	return Color3.new(math.min(c.R * LIGHT, 1), math.min(c.G * LIGHT, 1), math.min(c.B * LIGHT, 1))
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

-- A meteor that came down: heat, embers, small flames between the stones and a high column of smoke you see from far away
local function meteor(at: Vector3, s: number)
	local p = spot(at + Vector3.new(0, 3.4 * s, 0), Vector3.new(5, 2.5, 5) * s)
	emitter(p, "puff", { Enabled = true, Rate = 5, Color = ColorSequence.new(hex("4d4643"), hex("2a282b")), LightEmission = 0, LightInfluence = 0.5, Lifetime = NumberRange.new(6, 9), Speed = NumberRange.new(6 * s, 9 * s), SpreadAngle = Vector2.new(7, 7), Acceleration = Vector3.new(1.1, 0.5, 0.5), Rotation = NumberRange.new(0, 360), RotSpeed = NumberRange.new(-10, 10),
		Size = n({ k(0, 3.5 * s), k(0.3, 9 * s), k(1, 21 * s) }), Transparency = n({ k(0, 1), k(0.1, 0.5), k(0.6, 0.6), k(1, 1) }), ZOffset = -1 })
	emitter(p, "glow", { Enabled = true, Rate = 14, Color = EMBER, LightEmission = 1, Brightness = 3.5, Lifetime = NumberRange.new(1.4, 3), Speed = NumberRange.new(3, 8), SpreadAngle = Vector2.new(40, 40), Acceleration = Vector3.new(0.8, 1.2, 0.4), Drag = 0.6, Size = n({ k(0, 0.2), k(0.7, 0.15), k(1, 0) }), Transparency = n(0, 0.2) })
	emitter(p, "glow", { Enabled = true, Rate = 3, LockedToPart = true, Color = ColorSequence.new(hex("ff8a35")), LightEmission = 1, Brightness = 1.4, Lifetime = NumberRange.new(0.9, 1.4), Speed = NumberRange.new(0), Size = n(13 * s), Transparency = fade(0.82, 1) })
	for i = 1, 3 do
		local a = i * 2.2 + at.X
		fire(at + Vector3.new(math.cos(a) * 4.9, 0.7, math.sin(a) * 4.9) * s, 0.55 * s, 1.5, 0.9, 0)
	end
end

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
local last = 0
RunService.PreRender:Connect(function()
	local t = os.clock()
	if shown and not (Quality.Low and t - last < 1 / 32) then
		MapAir.step(t, math.min(t - last, 0.1), workspace.CurrentCamera.CFrame.Position, shown)
		last = t
	end
end)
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
	MapAir.stop()
	if not map or not mood or not index then
		return
	end
	local fog = hex(mood.fog)
	apply(Lighting, { Brightness = mood.moon * LIGHT, Ambient = lit(mood.inside), OutdoorAmbient = lit(mood.outside), ColorShift_Top = rgb(4, 6, 16), FogColor = lit(fog), FogStart = 24, FogEnd = SIGHT })
	apply(Lighting:FindFirstChild("Colours"), { TintColor = mood.tint, Saturation = -0.12, Contrast = 0.08 })
	local origin = MapBuilder.origin(index)
	for _, e in map.Effects do
		local make = Fixed[e[1]]
		if make then
			make(origin + Vector3.new(e[2], e[3], e[4]), e[5])
		end
	end
	for _, e in Extras[map.Name] or {} do -- crashed meteors still burn
		if string.sub(e[1], 1, 6) == "Meteor" then
			meteor(origin + Vector3.new(e[2], e[3], e[4]), e[6])
		end
	end
	if map.Sea then -- the real water ends 1000 studs away, from there plates in its colour go on to the horizon
		local top = map.Water[1][5]
		local colour = hex(if mood.water then mood.water[1] :: string else "13293f"):Lerp(fog, 0.25)
		for x = -3, 3 do
			for z = -3, 3 do
				if x ~= 0 or z ~= 0 then
					local p = spot(origin + Vector3.new(x * 2000, top - 0.6, z * 2000), Vector3.new(2000, 1, 2000))
					p.Transparency, p.Color, p.Material, p.Reflectance = 0, colour, Enum.Material.SmoothPlastic, 0.05
				end
			end
		end
	end
	weather(mood.weather)
	MapAir.start(index, map, origin, lit(fog), mood.bits)
end
player:GetAttributeChangedSignal("Map"):Connect(change)
change()
