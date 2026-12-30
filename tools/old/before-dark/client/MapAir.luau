--!strict
-- The air of a map: the same dark, foggy mood as in the lobby (LobbyLife), in the colour of the map. client/Mood starts it.
-- Fog that lies on the ground, banks at the edges, thin veils, ash and leaves round you, a pale moon, a halo round every lamp,
-- trees that move in the wind. Everything only on your own screen and only near you.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Effects = require(script.Parent:WaitForChild("Effects"))
local Quality = require(script.Parent:WaitForChild("Quality"))
local Wind = require(script.Parent:WaitForChild("Wind"))
local FX = require(script.Parent:WaitForChild("UI"):WaitForChild("FX"))
local ModelLib = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("ModelLib"))
local emitter, fade = Effects.emitter, Effects.fade
local hex, v3, cfn = Color3.fromHex, Vector3.new, CFrame.new
local n, k, range = NumberSequence.new, NumberSequenceKeypoint.new, NumberRange.new
local WHITE, BLACK = Color3.new(1, 1, 1), Color3.new()
local MapAir = {}

type Watched = { at: Vector3, far: number, on: boolean, list: { ParticleEmitter } }
type Lamp = { light: Light, bright: number, seed: number, now: number }
type Tree = { model: Model, at: CFrame, seed: number }
local folder: Folder? = nil
local place: Instance? = nil
local watched: { Watched } = {}
local lamps: { Lamp } = {}
local trees: { Tree } = {}
local known: { [Instance]: boolean } = {}
local round: Part?, dust: Part? = nil, nil
local gusty: { { e: ParticleEmitter, calm: number, strong: number } } = {}
local slow, search, begin = 0, 0, 0

local function anchor(at: Vector3, size: Vector3): Part
	local p = Instance.new("Part")
	p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = true, false, false, false, false
	p.Transparency, p.Size, p.Position = 1, size, at
	p.Parent = folder
	return p
end
local function watch(p: Part, far: number)
	Quality.thin(p)
	local list = {}
	for _, e in p:GetChildren() do
		if e:IsA("ParticleEmitter") then
			e.Enabled = false
			table.insert(list, e)
		end
	end
	table.insert(watched, { at = p.Position, far = far * Quality.Far, on = false, list = list })
end

-- where: the model of the map, water: how high the sea stands
function MapAir.start(index: number, map: any, origin: Vector3, fog: Color3, bits: string)
	MapAir.stop()
	local f = Instance.new("Folder")
	f.Name = "MapAir"
	folder = f
	local light, deep = fog:Lerp(WHITE, 0.24), fog:Lerp(BLACK, 0.12)
	-- the sky: a dome all round, the fog paints it in its own colour
	task.spawn(function()
		local dome = ModelLib.prop("ArcDome", cfn(origin), {}, nil)
		for _, p in dome:GetChildren() do
			(p :: BasePart).CastShadow = false
		end
		dome.Parent = if folder == f then f else nil
	end)
	local far = anchor(origin + v3(-110, 215, -400), Vector3.one)
	local gui = Instance.new("BillboardGui")
	gui.Name, gui.Adornee, gui.Size, gui.LightInfluence, gui.MaxDistance, gui.ResetOnSpawn = "Moon", far, UDim2.fromScale(250, 250), 0, 3000, false
	for i, look in { { 1, 0.86 }, { 0.42, 0.8 } } do
		local image = Instance.new("ImageLabel")
		image.BackgroundTransparency, image.Image, image.ZIndex = 1, "rbxassetid://6673021984", i
		image.ImageColor3, image.ImageTransparency = fog:Lerp(WHITE, 0.55), look[2]
		image.AnchorPoint, image.Position, image.Size = Vector2.one / 2, UDim2.fromScale(0.5, 0.5), UDim2.fromScale(look[1], look[1])
		image.Parent = gui
	end
	gui.Parent = far
	-- 1 fog that lies on the ground, at places where you walk
	for i, z in map.Zones do
		if not Quality.Low or i % 2 == 1 then
			local p = anchor(origin + v3(z[1], z[2] + 1, z[3]), v3(56, 0.8, 56))
			emitter(p, "haze", { Enabled = true, Rate = 5, Color = ColorSequence.new(light, deep), LightEmission = 0.08, LightInfluence = 0.35, EmissionDirection = Enum.NormalId.Top, Orientation = Enum.ParticleOrientation.VelocityPerpendicular, Lifetime = range(9, 13), Speed = range(0.05, 0.14), RotSpeed = range(-4, 4), Size = n(12, 20), Transparency = fade(0.8) })
			watch(p, 150)
		end
	end
	-- 2 big banks round the map
	local count = if Quality.Low then 5 else 12
	for i = 1, count do
		local a = i / count * math.pi * 2
		local p = anchor(origin + v3(math.sin(a) * (map.Wide / 2 + 20), 10 + i % 3 * 9, math.cos(a) * (map.Deep / 2 + 24)), v3(90, 14, 60))
		for _, texture in { "fog", "haze" } do
			emitter(p, texture, { Enabled = true, Rate = 1, Color = ColorSequence.new(light:Lerp(deep, 0.4), deep), LightEmission = 0.05, LightInfluence = 0.2, Lifetime = range(13, 19), Speed = range(0.1, 0.5), SpreadAngle = Vector2.new(180, 180), Rotation = range(-25, 25), RotSpeed = range(-2.5, 2.5), Drag = 0.12, WindAffectsDrag = true, Size = n(34, 54), Transparency = fade(0.78) })
		end
		watch(p, 330)
	end
	-- 3 mist on the sea
	if map.Sea then
		for i = 1, if Quality.Low then 4 else 9 do
			local a = i * 2.399
			local p = anchor(origin + v3(math.sin(a) * (110 + i * 18), map.Water[1][5] + 4, math.cos(a) * (110 + i * 18)), v3(90, 5, 90))
			emitter(p, "haze", { Enabled = true, Rate = 4, Color = ColorSequence.new(light:Lerp(deep, 0.3), deep), LightEmission = 0.05, LightInfluence = 0.25, Lifetime = range(9, 13), Speed = range(0.2, 0.6), SpreadAngle = Vector2.new(80, 80), RotSpeed = range(-4, 4), Drag = 0.2, WindAffectsDrag = true, Size = n(22, 36), Transparency = fade(0.78) })
			watch(p, 280)
		end
	end
	-- 4 round you: thin veils and a wisp now and then. Thin, so nobody can hide in it and the scope stays clear
	local r = anchor(origin, v3(150, 16, 150))
	emitter(r, "haze", { Enabled = true, Rate = 6, Color = ColorSequence.new(light:Lerp(deep, 0.3), deep), LightEmission = 0.05, LightInfluence = 0.3, Lifetime = range(10, 14), Speed = range(0.1, 0.4), SpreadAngle = Vector2.new(180, 180), RotSpeed = range(-4, 4), Drag = 0.2, WindAffectsDrag = true, Size = n(20, 30), Transparency = fade(0.91) })
	local wisp = emitter(r, "fog", { Enabled = true, Rate = 1.5, Color = ColorSequence.new(light, deep), LightEmission = 0.08, LightInfluence = 0.3, Lifetime = range(7, 10), Speed = range(0.1, 0.4), SpreadAngle = Vector2.new(180, 180), Rotation = range(-18, 18), RotSpeed = range(-3, 3), Drag = 0.45, WindAffectsDrag = true, Squash = n(-0.5), Size = n(12, 22), Transparency = fade(0.88) })
	Quality.thin(r)
	round = r
	-- 5 ash in the air, some of it still glows, and leaves or sand
	local d = anchor(origin, v3(90, 26, 90))
	emitter(d, "glow", { Enabled = true, Rate = 22, Color = ColorSequence.new(hex("aaa6b0"), hex("6f6b74")), LightEmission = 0.2, LightInfluence = 0.6, Lifetime = range(7, 11), Speed = range(0.2, 0.8), SpreadAngle = Vector2.new(180, 180), Acceleration = v3(0, -0.25, 0), Drag = 0.35, WindAffectsDrag = true, Size = n({ k(0, 0), k(0.3, 0.17), k(1, 0) }), Transparency = fade(0.35) })
	emitter(d, "glow", { Enabled = true, Rate = 4, Color = ColorSequence.new(hex("ffb45e"), hex("c2401a")), LightEmission = 1, Brightness = 2.4, Lifetime = range(5, 8), Speed = range(0.3, 1), SpreadAngle = Vector2.new(180, 180), Drag = 0.4, WindAffectsDrag = true, Size = n({ k(0, 0), k(0.2, 0.16), k(1, 0) }), Transparency = fade(0.1) })
	local leaf = emitter(d, "leaf", { Enabled = true, Rate = 3, Color = if bits == "sand" then ColorSequence.new(hex("8a6f52"), hex("5a4636")) else ColorSequence.new(hex("6b5240"), hex("3d322c")), LightEmission = 0, LightInfluence = 1, Lifetime = range(8, 11), Speed = range(0.3, 1), SpreadAngle = Vector2.new(180, 180), Acceleration = v3(0, -0.75, 0), RotSpeed = range(-90, 90), Drag = 0.5, WindAffectsDrag = true, Squash = n({ k(0, -0.6), k(0.3, 0.5), k(0.6, -0.7), k(1, 0.4) }), Size = n(if bits == "leaves" then 0.36 else 0.16), Transparency = n({ k(0, 1), k(0.1, 0.05), k(0.88, 0.1), k(1, 1) }) })
	Quality.thin(d)
	dust = d
	gusty = { { e = wisp, calm = 0.3, strong = 1.3 }, { e = leaf, calm = 0.6, strong = 3.6 } }
	place = workspace:FindFirstChild("Maps") and (workspace :: any).Maps:FindFirstChild(tostring(index))
	begin, search = os.clock(), 0
	f.Parent = workspace
end

function MapAir.stop()
	if folder then
		folder:Destroy()
	end
	folder, place, round, dust = nil, nil, nil, nil
	table.clear(watched)
	table.clear(lamps)
	table.clear(trees)
	table.clear(known)
	table.clear(gusty)
end

-- Lamps and trees come over the net little by little
local function collect(index: string)
	place = place or (workspace:FindFirstChild("Maps") and (workspace :: any).Maps:FindFirstChild(index))
	if not place then
		return
	end
	for _, thing in (place :: Instance):GetChildren() do
		if known[thing] then
			continue
		end
		if thing.Name == "Light" and thing:IsA("BasePart") then
			local light = thing:FindFirstChildWhichIsA("Light")
			if light then
				known[thing] = true
				local at = thing.Position
				local seed = at.X * 0.31 + at.Z * 0.17
				if math.floor(math.abs(at.X * 7 + at.Z * 13)) % 4 == 0 then -- an old lamp: it stutters
					table.insert(lamps, { light = light, bright = light.Brightness, seed = seed, now = 1 })
				end
				local halo = anchor(at, Vector3.one * 0.4)
				emitter(halo, "glow", { Enabled = true, Rate = 1.6, LockedToPart = true, Color = ColorSequence.new(light.Color), LightEmission = 1, Brightness = 1, Lifetime = range(2.4, 3), Speed = range(0), Size = n(math.clamp((light :: any).Range * 0.32, 4, 10)), Transparency = fade(0.78, 1) })
				watch(halo, 190)
			end
		elseif thing:IsA("Model") and (thing.Name == "Fir" or thing.Name == "Broad" or thing.Name == "Cherry") then
			known[thing] = true
			local at = thing:GetPivot()
			table.insert(trees, { model = thing, at = at, seed = at.X * 0.07 + at.Z * 0.05 })
		end
	end
end

-- Every picture. t: time, eye: where the camera is
function MapAir.step(t: number, dt: number, eye: Vector3, index: number)
	if not folder then
		return
	end
	local gust = Wind.gust(t)
	if t > search and t - begin < 40 then
		search = t + 2
		collect(tostring(index))
	end
	if t - slow > 0.3 then
		slow = t
		workspace.GlobalWind = Wind.Way * (Wind.Calm + (Wind.Strong - Wind.Calm) * gust)
		if round and dust then
			round.Position = eye + v3(0, 4, 0)
			dust.Position = eye
		end
		for _, g in gusty do
			g.e.Rate = (g.calm + (g.strong - g.calm) * gust) * Quality.Particles
		end
		for _, w in watched do
			local near = (w.at - eye).Magnitude < w.far
			if near ~= w.on then
				w.on = near
				for _, e in w.list do
					e.Enabled = near
				end
			end
		end
	end
	for _, l in lamps do
		local v = math.noise(t * 1.7, l.seed) + 0.5 * math.noise(t * 7.3, l.seed + 40)
		l.now += ((if v > -0.24 then 0.9 + 0.1 * math.noise(t * 3, l.seed) else 0.15) - l.now) * (1 - math.exp(-dt * 16))
		l.light.Brightness = l.bright * l.now
	end
	if FX.ReduceMotion then
		return
	end
	for _, tree in trees do
		if (tree.at.Position - eye).Magnitude < 85 * Quality.Far then
			local g = 0.35 + 0.95 * Wind.at(tree.at.Position, t)
			local bend = 0.01 * g
			tree.model:PivotTo(cfn(tree.at.Position) * CFrame.Angles(math.sin(t * 1.15 + tree.seed) * bend + bend * Wind.Way.Z, 0, math.cos(t * 0.87 + tree.seed * 1.3) * bend * 0.7 - bend * Wind.Way.X) * tree.at.Rotation)
		end
	end
end

return MapAir
