--!strict
-- All effects of the shot: muzzle flash, trail, flight, hits, and the quiet sparkles in the lobby.
-- Textures come from the VFX Studio library (see the vault, "Bullet VFX"). Rule: soft and balanced, never washed out.
-- They only load while playing, not in Edit.
local Debris = game:GetService("Debris")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")

local Quality = require(script.Parent:WaitForChild("Quality"))
local Effects = {}
-- One number for all effects: 1 = everything as strong as it was made, 0.5 = half the particles and less shine
Effects.Strength = 0.62
Effects.chip = nil :: ((Vector3, Vector3, Color3) -> ())?
local hex = Color3.fromHex
local GRID, GRID8 = Enum.ParticleFlipbookLayout.Grid4x4, Enum.ParticleFlipbookLayout.Grid8x8

local Textures = {
	glow = { 6673021984 },
	star = { 5946093983 },
	hit = { 6967022163 },
	ring = { 18391380989 },
	flame = { 13857087542, GRID },
	bolt = { 90248930916040, GRID },
	smoke = { 13973332586, GRID },
	haze = { "rbxasset://textures/particles/smoke_main.dds" }, -- soft, for chimneys, steam, dust and mist
	fog = { 8958834182 }, -- torn wisps, for drifting banks of fog
	leaf = { 6602413638 },
	spiral = { 15249897265 },
	lick = { 13145063652, GRID }, -- one anime flame that curls up and breaks apart
	-- real ones, drawn from photos and simulations (client/Boom)
	fireball = { 15194500627, GRID8 }, -- "Explosion 3": a fireball that turns into black smoke
	puff = { 11799788138, GRID8 }, -- "S23": thick smoke that slowly falls apart
	shock = { 13580367777, GRID }, -- "hdshockwave"
	splash = { 14431663347, GRID }, -- "water splash vfx"
	chunk = { 15553173363, GRID, 14 }, -- "Debris1": a stone that turns
	flare = { 17612127081, Enum.ParticleFlipbookLayout.Grid2x2, 10 }, -- a big flame round a whole body
	sides = { 88906848236437, GRID, 18 }, -- flame streaks left and right of a body
} :: { [string]: { any } }

-- Three tones per bullet: hot core, main colour, deep colour. bit = what flies off it.
-- tier: 1 plain, 2 Epic (glow, second trail), 3 Legendary (rings, light), 4 Mythic (everything, orbiting sparks)
type Look = { hot: Color3, main: Color3, deep: Color3, bit: string, life: number, width: number, twist: boolean?, tier: number? }
local Looks: { [string]: Look } = {
	round = { hot = hex("fff0c8"), main = hex("ffbe5c"), deep = hex("c96a1e"), bit = "glow", life = 0.8, width = 0.15 },
	hollow = { hot = hex("ffe0d6"), main = hex("ff7a5c"), deep = hex("9c2f2a"), bit = "glow", life = 0.8, width = 0.17 },
	tracer = { hot = hex("ffe3c2"), main = hex("ff6a30"), deep = hex("a8261a"), bit = "flame", life = 1.6, width = 0.13 },
	piercer = { hot = hex("eaffd9"), main = hex("74e88a"), deep = hex("1f8a4c"), bit = "glow", life = 1.0, width = 0.08 },
	twister = { hot = hex("e6fdff"), main = hex("56dcf2"), deep = hex("1c6f96"), bit = "spiral", life = 0.9, width = 0.09, twist = true, tier = 2 },
	thunder = { hot = hex("fffbd6"), main = hex("ffdc52"), deep = hex("6b5ad6"), bit = "bolt", life = 0.7, width = 0.14, tier = 2 },
	royal = { hot = hex("fff6d6"), main = hex("ffc53a"), deep = hex("c22a4e"), bit = "star", life = 1.2, width = 0.2, tier = 3 },
	nova = { hot = hex("ffe6fb"), main = hex("e07ae8"), deep = hex("5b3cc0"), bit = "star", life = 1.3, width = 0.12, twist = true, tier = 4 },
}
Looks.glacier = { hot = hex("f4fdff"), main = hex("86d8ff"), deep = hex("2f6fc4"), bit = "star", life = 1.1, width = 0.13, twist = true, tier = 2 }
Looks.phoenix = { hot = hex("fff3c0"), main = hex("ffa02e"), deep = hex("d1331c"), bit = "flame", life = 1.4, width = 0.16, twist = true, tier = 3 }
Looks.abyss = { hot = hex("f1dcff"), main = hex("a35cf2"), deep = hex("2a1466"), bit = "spiral", life = 1.5, width = 0.15, twist = true, tier = 4 }
Looks.drake = { hot = hex("fff0b8"), main = hex("ff7a26"), deep = hex("9c1420"), bit = "flame", life = 1.6, width = 0.18, twist = true, tier = 4 }
Looks.ember = { hot = hex("ffd9d2"), main = hex("ff2b3c"), deep = hex("8a0a1c"), bit = "lick", life = 1.7, width = 0.2, twist = true, tier = 5 }
Looks.violet = { hot = hex("fff0ff"), main = hex("c84dff"), deep = hex("7a1fff"), bit = "lick", life = 1.7, width = 0.2, twist = true, tier = 5 }
Looks.tempest = { hot = hex("ffffff"), main = hex("ffdc9a"), deep = hex("d9962e"), bit = "lick", life = 1.7, width = 0.2, twist = true, tier = 5 }
local STORMY = { thunder = true, abyss = true, nova = true }
local function look(id: string): Look
	return Looks[id] or Looks.round
end

local function tones(l: Look): ColorSequence
	return ColorSequence.new({ ColorSequenceKeypoint.new(0, l.hot), ColorSequenceKeypoint.new(0.35, l.main), ColorSequenceKeypoint.new(1, l.deep) })
end
-- See-through at the start and the end, "low" in the middle
local function fade(low: number, start: number?): NumberSequence
	return NumberSequence.new({ NumberSequenceKeypoint.new(0, start or 1), NumberSequenceKeypoint.new(0.18, low), NumberSequenceKeypoint.new(0.6, low + (1 - low) * 0.35), NumberSequenceKeypoint.new(1, 1) })
end

Effects.Textures = Textures
local function emitter(parent: Instance, texture: string, props: { [string]: any }): ParticleEmitter
	local t = Textures[texture]
	local e = Instance.new("ParticleEmitter")
	e.Name = texture
	e.Texture = if type(t[1]) == "string" then t[1] else "rbxassetid://" .. string.format("%d", t[1])
	if t[2] then
		e.FlipbookLayout = t[2]
		if t[3] then
			e.FlipbookMode = Enum.ParticleFlipbookMode.Loop
			e.FlipbookFramerate = NumberRange.new(t[3])
			e.FlipbookStartRandom = true
		else
			e.FlipbookMode = Enum.ParticleFlipbookMode.OneShot
		end
	end
	e.Enabled = false
	e.LightInfluence = 0
	e.LightEmission = 0.5
	e.Rotation = NumberRange.new(0, 360)
	for name, value in props do
		(e :: any)[name] = value
	end
	local k = Effects.Strength
	e.Brightness = 1 + (e.Brightness - 1) * k
	e.LightEmission *= 0.6 + 0.4 * k
	if e.LockedToPart then -- standing pictures: a little more see-through, fewer of them would flicker
		local points = {}
		for i, p in e.Transparency.Keypoints do
			points[i] = NumberSequenceKeypoint.new(p.Time, 1 - (1 - p.Value) * (0.45 + 0.55 * k))
		end
		e.Transparency = NumberSequence.new(points)
	elseif e.Enabled then
		e.Rate *= k
	end
	e.Parent = parent
	return e
end

Effects.emitter = emitter
Effects.fade = fade
Effects.look = look
Effects.tones = tones

-- Flames that hug a part: a hot shine right behind it, licks that curl up round its edge, small ones in front.
-- hot, main, deep: three colours. power: 1 = normal. size: how big the licks are in studs.
type Flames = { power: number, size: number, front: number?, up: number?, shine: number? }
function Effects.flames(part: BasePart, c: { Color3 }, o: Flames)
	local ramp = ColorSequence.new({ ColorSequenceKeypoint.new(0, c[1]), ColorSequenceKeypoint.new(0.22, c[1]:Lerp(c[2], 0.7)), ColorSequenceKeypoint.new(0.6, c[2]), ColorSequenceKeypoint.new(1, c[3]) })
	local up, size = o.up or 7, o.size
	local wide = math.max(part.Size.X, part.Size.Z)
	emitter(part, "glow", { Enabled = true, Rate = 7 * (0.6 + o.power * 0.4), LockedToPart = true, Color = ColorSequence.new(c[1]:Lerp(c[2], 0.45), c[2]), LightEmission = 1, Brightness = 1.4, Lifetime = NumberRange.new(0.35, 0.5), Speed = NumberRange.new(0),
		Size = NumberSequence.new(wide * 1.25 + size * 0.7), Transparency = fade(math.clamp(0.72 - (o.shine or 0.1), 0, 1), 0.95), ZOffset = -1 })
	emitter(part, "lick", { Enabled = true, Rate = 15 * o.power, Color = ramp, LightEmission = 0.9, Brightness = 1.8, Lifetime = NumberRange.new(0.38, 0.7), Speed = NumberRange.new(0.2, 1), SpreadAngle = Vector2.new(180, 180), Acceleration = Vector3.new(0, up, 0),
		Rotation = NumberRange.new(-35, 35), RotSpeed = NumberRange.new(-50, 50), Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, size * 0.7), NumberSequenceKeypoint.new(0.35, size * 1.25), NumberSequenceKeypoint.new(1, size * 0.7) }),
		Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.35), NumberSequenceKeypoint.new(0.2, 0.05), NumberSequenceKeypoint.new(0.75, 0.2), NumberSequenceKeypoint.new(1, 1) }), ZOffset = -0.55 })
	if (o.front or 0) > 0 then
		emitter(part, "lick", { Enabled = true, Rate = 4 * (o.front :: number), Color = ramp, LightEmission = 1, Brightness = 1.5, Lifetime = NumberRange.new(0.35, 0.55), Speed = NumberRange.new(0.2, 0.6), SpreadAngle = Vector2.new(180, 180), Acceleration = Vector3.new(0, up * 0.7, 0),
			Rotation = NumberRange.new(-30, 30), Size = NumberSequence.new(size * 0.45, size * 0.75), Transparency = fade(0.35), ZOffset = 0.5 })
	end
end

-- Lightning: broken lines that jump to a new shape many times a second.
-- way: gives a new path every time, a function from 0..1 to a place seen from the part.
type Bolt = { beams: { Beam }, points: { Attachment }, way: () -> (number) -> Vector3, now: (number) -> Vector3, wild: number, width: number, change: number, on: boolean, rest: number, lit: boolean? }
local bolts: { [BasePart]: { Bolt } } = {}
function Effects.lightning(part: BasePart, c: { Color3 }, count: number, way: () -> (number) -> Vector3, wild: number, width: number, rest: number?)
	local list = bolts[part] or {}
	bolts[part] = list
	for _ = 1, count do
		local b: Bolt = { beams = {}, points = {}, way = way, now = way(), wild = wild, width = width, change = 0, on = false, rest = 1 - (1 - (rest or 0.5)) * Effects.Strength }
		for i = 0, 7 do
			local a = Instance.new("Attachment")
			a.Name = "Bolt"
			a.Parent = part
			b.points[i + 1] = a
			if i > 0 then
				for layer = 1, 2 do -- a thin white core and a coloured shine
					local beam = Instance.new("Beam")
					beam.Name = "Bolt"
					beam.Attachment0, beam.Attachment1 = b.points[i], a
					beam.FaceCamera = true
					beam.Segments = 1
					beam.LightEmission, beam.LightInfluence = 1, 0
					beam.Brightness = 2
					beam.Color = ColorSequence.new(if layer == 1 then c[1] else c[2])
					beam.Transparency = NumberSequence.new(if layer == 1 then 0 else 0.72)
					beam.Width0, beam.Width1 = 0, 0
					beam.Enabled = false
					beam:SetAttribute("Wide", if layer == 1 then 1 else 4.5)
					beam.Parent = part
					table.insert(b.beams, beam)
				end
			end
		end
		table.insert(list, b)
	end
end
local lastBolt = 0
RunService.Heartbeat:Connect(function()
	local t = os.clock()
	if t - lastBolt < 0.045 then
		return
	end
	lastBolt = t
	local eye = workspace.CurrentCamera.CFrame.Position
	for part, list in bolts do
		if not part.Parent then
			bolts[part] = nil
			continue
		end
		local away = not part:IsDescendantOf(workspace) or (part.Position - eye).Magnitude > 110 * Quality.Far
		for _, b in list do
			if away then -- a dark bolt costs nothing
				if b.lit then
					b.lit = false
					for _, beam in b.beams do
						beam.Enabled = false
					end
				end
				continue
			end
			if t > b.change then
				b.on = math.random() > b.rest
				b.change = t + 0.12 + math.random() * 0.22
				b.now = b.way()
			end
			if b.lit ~= b.on then
				b.lit = b.on
				for _, beam in b.beams do
					beam.Enabled = b.on
				end
			end
			if not b.on then
				continue
			end
			for i, a in b.points do
				local q = (i - 1) / (#b.points - 1)
				local loose = b.wild * math.sin(q * math.pi) ^ 0.5
				a.Position = b.now(q) + Vector3.new(math.random() - 0.5, math.random() - 0.5, math.random() - 0.5) * 2 * loose
			end
			for i, beam in b.beams do
				local q = (i // 2) / 7
				local w = if b.on then b.width * (beam:GetAttribute("Wide") :: number) * (1 - q * 0.6) else 0
				beam.Width0, beam.Width1 = w, w * 0.92
			end
		end
	end
end)

-- A point in the world that removes itself
local function spot(at: CFrame, seconds: number): Attachment
	local part = Instance.new("Part")
	part.Name = "Effect"
	part.Anchored, part.CanCollide, part.CanQuery, part.CanTouch = true, false, false, false
	part.Transparency = 1
	part.Size = Vector3.one * 0.2
	part.CFrame = at
	local a = Instance.new("Attachment")
	a.Parent = part
	part.Parent = workspace
	Debris:AddItem(part, seconds)
	return a
end
local function flash(parent: Instance, color: Color3, brightness: number, range: number, seconds: number)
	local light = Instance.new("PointLight")
	light.Color, light.Brightness, light.Range = color, brightness, range
	light.Parent = parent
	TweenService:Create(light, TweenInfo.new(seconds, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { Brightness = 0 }):Play()
end

-- The shot: core glow, burst, a ring that opens forward, a little smoke
function Effects.muzzle(at: CFrame, id: string)
	local l = look(id)
	local a = spot(at * CFrame.Angles(math.rad(-90), 0, 0), 1.6) -- up of the point = direction of the shot
	emitter(a, "glow", { Color = tones(l), Lifetime = NumberRange.new(0.14), Speed = NumberRange.new(0), Size = NumberSequence.new(0.8, 2.6), Transparency = fade(0.45, 0.4) }):Emit(1)
	emitter(a, "hit", { Color = tones(l), Lifetime = NumberRange.new(0.16, 0.2), Speed = NumberRange.new(0), Size = NumberSequence.new(1, 3), Transparency = fade(0.35, 0.3), ZOffset = 0.2 }):Emit(1)
	emitter(a, "ring", { Color = tones(l), Lifetime = NumberRange.new(0.35), Speed = NumberRange.new(6), Size = NumberSequence.new(0.5, 4.5), Transparency = fade(0.5, 0.5), Orientation = Enum.ParticleOrientation.VelocityPerpendicular }):Emit(1)
	emitter(a, "smoke", { Color = ColorSequence.new(hex("dfe4ec"), hex("aab2c2")), LightEmission = 0, LightInfluence = 0.6, Lifetime = NumberRange.new(0.7, 1.1), Speed = NumberRange.new(2, 6), Drag = 4, SpreadAngle = Vector2.new(28, 28), Size = NumberSequence.new(0.8, 2.4), Transparency = fade(0.6), ZOffset = -0.5 }):Emit(5)
	flash(a, l.main, 2, 14, 0.2)
end

-- Follows the bullet. core: the invisible part in the middle, looking the way it flies.
function Effects.flight(core: BasePart, id: string)
	local l = look(id)
	local function trail(x: number, y: number, width: number, low: number)
		local a0, a1 = Instance.new("Attachment"), Instance.new("Attachment")
		a0.Position, a1.Position = Vector3.new(x, y + width, 0.6), Vector3.new(x, y - width, 0.6)
		a0.Parent, a1.Parent = core, core
		local t = Instance.new("Trail")
		t.Attachment0, t.Attachment1 = a0, a1
		t.Lifetime = l.life
		t.Color = tones(l)
		t.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, low), NumberSequenceKeypoint.new(0.5, low + (1 - low) * 0.5), NumberSequenceKeypoint.new(1, 1) })
		t.WidthScale = NumberSequence.new(1, 0.2)
		t.LightEmission = 0.4
		t.FaceCamera = true
		t.MinLength = 0.3
		t.Parent = core
	end
	if l.twist then -- the core turns, so these two wind round each other
		trail(0.34, 0, l.width, 0.4)
		trail(-0.34, 0, l.width, 0.4)
	else
		trail(0, 0, l.width, 0.4)
	end
	local tail = Instance.new("Attachment")
	tail.Name = "Tail"
	tail.CFrame = CFrame.new(0, 0, 0.75) * CFrame.Angles(math.rad(90), 0, 0) -- up = backwards
	tail.Parent = core
	emitter(tail, "glow", { Enabled = true, Rate = 14, LockedToPart = true, Color = tones(l), Lifetime = NumberRange.new(0.18, 0.26), Speed = NumberRange.new(1), Size = NumberSequence.new(0.55, 0.15), Transparency = fade(0.6) })
	local still = l.bit == "bolt" or l.bit == "spiral"
	emitter(tail, l.bit, {
		Enabled = true,
		Rate = if still then 12 else 22,
		LockedToPart = still,
		Color = tones(l),
		Lifetime = if still then NumberRange.new(0.16, 0.3) else NumberRange.new(0.5, 0.9),
		Speed = if still then NumberRange.new(0) else NumberRange.new(1, 4),
		SpreadAngle = Vector2.new(40, 40),
		RotSpeed = NumberRange.new(-160, 160),
		Size = if still then NumberSequence.new(0.9, 1.3) else NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.1), NumberSequenceKeypoint.new(0.3, 0.32), NumberSequenceKeypoint.new(1, 0) }),
		Transparency = fade(if still then 0.5 else 0.3),
	})
	local tier = l.tier or 1
	-- fire that stays behind the bullet like a comet
	local colors = { l.hot, l.main, l.deep }
	emitter(tail, "lick", { Enabled = true, Rate = 26 + tier * 14, Color = tones(l), LightEmission = 0.9, Brightness = 1.8, Lifetime = NumberRange.new(0.3, 0.45 + tier * 0.09), Speed = NumberRange.new(1, 5), SpreadAngle = Vector2.new(14 + tier * 3, 14 + tier * 3), Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.35), NumberSequenceKeypoint.new(0.3, 0.55 + tier * 0.14), NumberSequenceKeypoint.new(1, 0.1) }), Transparency = fade(0.12, 0.3) })
	emitter(core, "lick", { Enabled = true, Rate = 10 + tier * 5, LockedToPart = true, Color = tones(l), LightEmission = 0.9, Brightness = 1.6, Lifetime = NumberRange.new(0.16, 0.26), Speed = NumberRange.new(3, 6), EmissionDirection = Enum.NormalId.Back, SpreadAngle = Vector2.new(20, 20), Size = NumberSequence.new(0.5 + tier * 0.07, 0.25), Transparency = fade(0.25), ZOffset = -0.4 })
	if STORMY[id] then
		Effects.lightning(core, colors, 1 + tier // 3, function()
			local a, b = math.random() * 6.28, math.random() * 6.28
			return function(q)
				local w = a + (b - a) * q
				return Vector3.new(math.cos(w) * 0.5, math.sin(w) * 0.5, -0.4 + q * 2.6)
			end
		end, 0.22, 0.035, 0.25)
	end
	if tier >= 2 then -- a wide soft trail under the thin ones, and a shine round the bullet
		trail(0, 0, l.width * 3.2, 0.78)
		emitter(core, "glow", { Enabled = true, Rate = 9, LockedToPart = true, Color = tones(l), Lifetime = NumberRange.new(0.3, 0.4), Speed = NumberRange.new(0), Size = NumberSequence.new(1.3, 2), Transparency = fade(0.72), ZOffset = -0.6 })
	end
	if tier >= 3 then -- rings stay behind like a tunnel
		emitter(tail, "ring", { Enabled = true, Rate = 9, Color = tones(l), Lifetime = NumberRange.new(0.7), Speed = NumberRange.new(0.05), Size = NumberSequence.new(0.4, 3.6), Transparency = fade(0.55, 0.5), Orientation = Enum.ParticleOrientation.VelocityPerpendicular })
		local light = Instance.new("PointLight")
		light.Color, light.Brightness, light.Range = l.main, 1.2, 12
		light.Parent = core
	end
	if tier >= 4 then -- sparks circle it (the core turns), a spiral opens behind it
		for i = 1, 3 do
			local a = Instance.new("Attachment")
			local angle = i * math.pi * 2 / 3
			a.Position = Vector3.new(math.cos(angle) * 0.75, math.sin(angle) * 0.75, 0.1)
			a.Parent = core
			emitter(a, "star", { Enabled = true, Rate = 30, Color = tones(l), Lifetime = NumberRange.new(0.35, 0.5), Speed = NumberRange.new(0), Size = NumberSequence.new(0.34, 0), Transparency = NumberSequence.new(0.2, 0.8) })
		end
		emitter(tail, "spiral", { Enabled = true, Rate = 5, LockedToPart = true, Color = tones(l), Lifetime = NumberRange.new(0.5), Speed = NumberRange.new(0.05), RotSpeed = NumberRange.new(300), Size = NumberSequence.new(1, 2.6), Transparency = fade(0.55), Orientation = Enum.ParticleOrientation.VelocityPerpendicular })
	end
end

-- A bullet on its table burns in its own colours. part: invisible, as big as the bullet.
function Effects.bulletAura(part: BasePart, id: string)
	local l = look(id)
	local tier = l.tier or 1
	local colors = { l.hot, l.main, l.deep }
	Effects.flames(part, colors, { power = 0.55 + tier * 0.3, size = 0.75 + tier * 0.14, front = if tier >= 3 then 1 else 0.4, up = 6, shine = 0.05 + tier * 0.05 })
	emitter(part, "star", { Enabled = true, Rate = 2 + tier * 2, LightEmission = 1, Brightness = 1.5, Color = tones(l), Lifetime = NumberRange.new(0.9, 1.6), Speed = NumberRange.new(0.8, 2), SpreadAngle = Vector2.new(50, 50), RotSpeed = NumberRange.new(-90, 90), Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0), NumberSequenceKeypoint.new(0.35, 0.5), NumberSequenceKeypoint.new(1, 0) }), Transparency = fade(0.1) })
	if l.bit == "spiral" then
		emitter(part, "spiral", { Enabled = true, Rate = 3, LockedToPart = true, Color = tones(l), LightEmission = 0.9, Lifetime = NumberRange.new(0.5), Speed = NumberRange.new(0), RotSpeed = NumberRange.new(260), Size = NumberSequence.new(2.4, 3.6), Transparency = fade(0.4), ZOffset = -0.8 })
	end
	if tier >= 4 then
		emitter(part, "flare", { Enabled = true, Rate = 2.4, LockedToPart = true, Color = tones(l), LightEmission = 0.9, Rotation = NumberRange.new(0), Lifetime = NumberRange.new(0.8), Speed = NumberRange.new(0), Size = NumberSequence.new(4.6), Transparency = fade(0.62, 0.9), ZOffset = -1.6 })
	end
	if STORMY[id] then
		Effects.lightning(part, colors, 2 + tier // 3, function()
			local a, turn = math.random() * 6.28, 1.2 + math.random() * 1.4
			local y0, y1 = -1.3 + math.random() * 0.8, 0.6 + math.random() * 1.1
			return function(q)
				local w = a + turn * q
				return Vector3.new(math.cos(w) * 1.7, y0 + (y1 - y0) * q, math.sin(w) * 1.2)
			end
		end, 0.3, 0.05, 0.35)
	end
end

-- Under a floating table top: a beam that carries it, energy at its edge, lightning for the best things.
-- top: flat invisible part as wide as the table top. gap: how far down the foot is.
function Effects.table(top: BasePart, color: Color3, tier: number, gap: number)
	local colors = { color:Lerp(Color3.new(1, 1, 1), 0.7), color, color:Lerp(Color3.new(), 0.25) }
	local low, middle, high = Instance.new("Attachment"), Instance.new("Attachment"), Instance.new("Attachment")
	low.Position, high.Position = Vector3.new(0, -gap, 0), Vector3.new(0, 4.5 + tier, 0)
	low.Parent, middle.Parent, high.Parent = top, top, top
	local function beam(a: Attachment, b: Attachment, w0: number, w1: number, t0: number, t1: number, z: number)
		local x = Instance.new("Beam")
		x.Attachment0, x.Attachment1 = a, b
		x.FaceCamera, x.Segments = true, 1
		x.Width0, x.Width1 = w0, w1
		x.Color = ColorSequence.new(colors[1]:Lerp(colors[2], 0.4), colors[2])
		x.Transparency = NumberSequence.new(t0, t1)
		x.LightEmission, x.LightInfluence, x.ZOffset = 0.8, 0, z
		x.Parent = top
	end
	beam(low, middle, top.Size.X * 0.35, top.Size.X * 0.95, 0.25, 0.7, 0)
	beam(middle, high, top.Size.X * 1.1, top.Size.X * 1.6, 0.86 - tier * 0.05, 1, -2)
	-- energy flows round the edge
	emitter(top, "lick", { Enabled = true, Rate = 10 + tier * 9, Shape = Enum.ParticleEmitterShape.Cylinder, ShapeStyle = Enum.ParticleEmitterShapeStyle.Surface, LockedToPart = true, Color = ColorSequence.new({ ColorSequenceKeypoint.new(0, colors[1]), ColorSequenceKeypoint.new(0.4, colors[2]), ColorSequenceKeypoint.new(1, colors[3]) }), LightEmission = 0.9, Brightness = 1.5,
		Lifetime = NumberRange.new(0.35, 0.6), Speed = NumberRange.new(0.2, 0.8), Acceleration = Vector3.new(0, 3, 0), Rotation = NumberRange.new(-30, 30), Size = NumberSequence.new(0.35 + tier * 0.07, 0.6 + tier * 0.1), Transparency = fade(0.25) })
	emitter(middle, "ring", { Enabled = true, Rate = 0.8 + tier * 0.2, LockedToPart = true, Color = ColorSequence.new(colors[1], colors[2]), LightEmission = 0.8, Lifetime = NumberRange.new(1.4), Speed = NumberRange.new(0.02), RotSpeed = NumberRange.new(40), Size = NumberSequence.new(top.Size.X, top.Size.X * 1.9), Transparency = fade(0.55, 0.9), Orientation = Enum.ParticleOrientation.VelocityPerpendicular })
	emitter(top, "star", { Enabled = true, Rate = 1.5 + tier * 2, LightEmission = 1, Color = ColorSequence.new(colors[1], colors[2]), Lifetime = NumberRange.new(1.4, 2.4), Speed = NumberRange.new(1.2, 2.6), SpreadAngle = Vector2.new(8, 8), RotSpeed = NumberRange.new(-60, 60), Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0), NumberSequenceKeypoint.new(0.3, 0.45), NumberSequenceKeypoint.new(1, 0) }), Transparency = fade(0.15) })
	if tier >= 3 then
		local radius = top.Size.X / 2
		Effects.lightning(top, colors, tier - 1, function()
			local a, turn = math.random() * 6.28, (math.random() - 0.5) * 2
			return function(q) -- from the foot up to the edge
				local w, far = a + turn * q, radius * (0.45 + 0.6 * q)
				return Vector3.new(math.cos(w) * far, -gap * (1 - q), math.sin(w) * far)
			end
		end, 0.22, 0.05, 0.45)
	end
end

-- Falling petals, fountain drops, glowing crystals
function Effects.petals(part: BasePart, color: Color3)
	emitter(part, "glow", { Enabled = true, Rate = 5, EmissionDirection = Enum.NormalId.Bottom, LightEmission = 0.1, LightInfluence = 0.6, Color = ColorSequence.new(color), Lifetime = NumberRange.new(5, 7), Speed = NumberRange.new(1.5, 2.6), SpreadAngle = Vector2.new(30, 30), Acceleration = Vector3.new(0.4, -0.1, 0.2), RotSpeed = NumberRange.new(-120, 120), Squash = NumberSequence.new(-0.8), Size = NumberSequence.new(0.42), Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(0.1, 0.1), NumberSequenceKeypoint.new(0.85, 0.2), NumberSequenceKeypoint.new(1, 1) }) })
end
function Effects.fountain(a: Attachment)
	emitter(a, "glow", { Enabled = true, Rate = 45, LightEmission = 0.25, LightInfluence = 0.5, Color = ColorSequence.new(hex("eefaff"), hex("8fd4ff")), Lifetime = NumberRange.new(1, 1.3), Speed = NumberRange.new(9, 12), SpreadAngle = Vector2.new(14, 14), Acceleration = Vector3.new(0, -24, 0), Orientation = Enum.ParticleOrientation.VelocityParallel, Rotation = NumberRange.new(0), Squash = NumberSequence.new(1), Size = NumberSequence.new(0.45, 0.25), Transparency = NumberSequence.new(0.35, 0.8) })
	emitter(a, "smoke", { Enabled = true, Rate = 4, LightEmission = 0, LightInfluence = 0.8, Color = ColorSequence.new(hex("f2fbff")), Lifetime = NumberRange.new(1.2, 1.8), Speed = NumberRange.new(2, 4), SpreadAngle = Vector2.new(60, 60), Acceleration = Vector3.new(0, -5, 0), Size = NumberSequence.new(1.5, 4), Transparency = fade(0.85) })
end
function Effects.crystal(part: BasePart, color: Color3)
	emitter(part, "star", { Enabled = true, Rate = 2, Color = ColorSequence.new(color:Lerp(Color3.new(1, 1, 1), 0.6), color), Lifetime = NumberRange.new(1.5, 2.5), Speed = NumberRange.new(0.3, 1), SpreadAngle = Vector2.new(50, 50), Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0), NumberSequenceKeypoint.new(0.4, 0.5), NumberSequenceKeypoint.new(1, 0) }), Transparency = fade(0.3) })
end
-- Sparks that rise inside the starting circle. part: a flat cylinder or block over it.
function Effects.circle(part: BasePart, color: Color3): { ParticleEmitter }
	local c = ColorSequence.new(color:Lerp(Color3.new(1, 1, 1), 0.5), color)
	return {
		emitter(part, "star", { Enabled = true, Rate = 14, Color = c, Lifetime = NumberRange.new(2, 3.4), Speed = NumberRange.new(2, 4), SpreadAngle = Vector2.new(6, 6), RotSpeed = NumberRange.new(-60, 60), Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0), NumberSequenceKeypoint.new(0.3, 0.6), NumberSequenceKeypoint.new(1, 0) }), Transparency = fade(0.35) }),
		emitter(part, "glow", { Enabled = true, Rate = 6, Color = c, Lifetime = NumberRange.new(1.2, 1.8), Speed = NumberRange.new(6, 10), SpreadAngle = Vector2.new(2, 2), Orientation = Enum.ParticleOrientation.VelocityParallel, Rotation = NumberRange.new(0), Squash = NumberSequence.new(2.4), Size = NumberSequence.new(0.7, 0.2), Transparency = fade(0.65) }),
	}
end

-- The bullet is gone but its trail should fade out quietly
function Effects.release(core: BasePart)
	for _, thing in core:GetDescendants() do
		if thing:IsA("ParticleEmitter") then
			thing.Enabled = false
		end
	end
	core.Anchored = true
	core.Parent = workspace
	Debris:AddItem(core, 1.8)
end

-- Against a wall: sparks away from it, a ring on it, dust
function Effects.wall(position: Vector3, normal: Vector3, id: string, dust: Color3)
	local l = look(id)
	local up = CFrame.lookAt(Vector3.zero, normal, if math.abs(normal.Y) > 0.9 then Vector3.xAxis else Vector3.yAxis) * CFrame.Angles(math.rad(-90), 0, 0)
	local a = spot(CFrame.new(position + normal * 0.15) * up, 2.2)
	emitter(a, "hit", { Color = tones(l), Lifetime = NumberRange.new(0.18), Speed = NumberRange.new(0), Size = NumberSequence.new(0.8, 3), Transparency = fade(0.35, 0.3), ZOffset = 0.5 }):Emit(1)
	emitter(a, "ring", { Color = tones(l), Lifetime = NumberRange.new(0.4), Speed = NumberRange.new(0.05), Size = NumberSequence.new(0.5, 5), Transparency = fade(0.5, 0.5), Orientation = Enum.ParticleOrientation.VelocityPerpendicular }):Emit(1)
	emitter(a, "glow", { Color = tones(l), Lifetime = NumberRange.new(0.3, 0.6), Speed = NumberRange.new(10, 24), Drag = 3, Acceleration = Vector3.new(0, -40, 0), SpreadAngle = Vector2.new(60, 60), Orientation = Enum.ParticleOrientation.VelocityParallel, Squash = NumberSequence.new(1.4), Rotation = NumberRange.new(0), Size = NumberSequence.new(0.28, 0), Transparency = NumberSequence.new(0.15, 0.7) }):Emit(14)
	flash(a, l.main, 1.6, 12, 0.25)
	if Effects.chip then -- dust, chips and a burnt spot (Boom)
		Effects.chip(position, normal, dust)
	end
end

-- Somebody was hit: bigger, brighter in colour, stars
function Effects.hit(position: Vector3, id: string)
	local l = look(id)
	local a = spot(CFrame.new(position), 2.2)
	emitter(a, "glow", { Color = tones(l), Lifetime = NumberRange.new(0.28), Speed = NumberRange.new(0), Size = NumberSequence.new(2, 6.5), Transparency = fade(0.5, 0.45), ZOffset = 1 }):Emit(1)
	emitter(a, "hit", { Color = tones(l), Lifetime = NumberRange.new(0.24), Speed = NumberRange.new(0), Size = NumberSequence.new(2, 7), Transparency = fade(0.3, 0.25), ZOffset = 1.5 }):Emit(1)
	emitter(a, "ring", { Color = tones(l), Lifetime = NumberRange.new(0.5), Speed = NumberRange.new(0.05), Size = NumberSequence.new(1, 11), Transparency = fade(0.45, 0.45), Orientation = Enum.ParticleOrientation.VelocityPerpendicular }):Emit(1)
	emitter(a, "star", { Color = tones(l), Lifetime = NumberRange.new(0.6, 1), Speed = NumberRange.new(9, 20), Drag = 4, Acceleration = Vector3.new(0, -14, 0), SpreadAngle = Vector2.new(180, 180), RotSpeed = NumberRange.new(-200, 200), Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.3), NumberSequenceKeypoint.new(0.3, 0.8), NumberSequenceKeypoint.new(1, 0) }), Transparency = NumberSequence.new(0.1, 0.5), ZOffset = 1 }):Emit(16)
	if l.bit ~= "star" and l.bit ~= "glow" then
		emitter(a, l.bit, { Color = tones(l), Lifetime = NumberRange.new(0.3, 0.5), Speed = NumberRange.new(2, 5), SpreadAngle = Vector2.new(180, 180), Size = NumberSequence.new(2, 3.6), Transparency = fade(0.4), ZOffset = 1.2 }):Emit(5)
	end
	flash(a, l.main, 2.4, 18, 0.35)
end

-- Through a training ring
function Effects.ring(at: CFrame, id: string)
	local l = look(id)
	local a = spot(at * CFrame.Angles(math.rad(-90), 0, 0), 1.4)
	emitter(a, "ring", { Color = tones(l), Lifetime = NumberRange.new(0.5), Speed = NumberRange.new(0.05), Size = NumberSequence.new(9, 15), Transparency = fade(0.5, 0.5), Orientation = Enum.ParticleOrientation.VelocityPerpendicular }):Emit(1)
	emitter(a, "star", { Color = tones(l), Lifetime = NumberRange.new(0.5, 0.8), Speed = NumberRange.new(8, 14), Drag = 3, SpreadAngle = Vector2.new(180, 180), Size = NumberSequence.new(0.7, 0), Transparency = NumberSequence.new(0.2, 0.6) }):Emit(10)
end

-- Bought or put on: sparkles rise round the stand
function Effects.cheer(position: Vector3, color: Color3)
	local a = spot(CFrame.new(position), 2.4)
	local c = ColorSequence.new(color:Lerp(Color3.new(1, 1, 1), 0.6), color)
	emitter(a, "ring", { Color = c, Lifetime = NumberRange.new(0.6), Speed = NumberRange.new(0.05), Size = NumberSequence.new(2, 12), Transparency = fade(0.5, 0.5), Orientation = Enum.ParticleOrientation.VelocityPerpendicular }):Emit(1)
	emitter(a, "star", { Color = c, Lifetime = NumberRange.new(0.9, 1.5), Speed = NumberRange.new(8, 15), Drag = 3, SpreadAngle = Vector2.new(35, 35), RotSpeed = NumberRange.new(-120, 120), Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0), NumberSequenceKeypoint.new(0.25, 0.8), NumberSequenceKeypoint.new(1, 0) }), Transparency = NumberSequence.new(0.15, 0.6) }):Emit(22)
end

-- Quiet sparkles round the best things on the stands
function Effects.idle(parent: BasePart, color: Color3, rate: number)
	emitter(parent, "star", { Enabled = true, Rate = rate, Color = ColorSequence.new(color:Lerp(Color3.new(1, 1, 1), 0.5), color), Lifetime = NumberRange.new(1.4, 2.4), Speed = NumberRange.new(0.3, 0.9), SpreadAngle = Vector2.new(30, 30), RotSpeed = NumberRange.new(-40, 40), Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0), NumberSequenceKeypoint.new(0.4, 0.42), NumberSequenceKeypoint.new(1, 0) }), Transparency = fade(0.25) })
end

-- Slow dust in the sunlight over the whole lobby
function Effects.motes(parent: BasePart)
	emitter(parent, "glow", { Enabled = true, Rate = 16, Color = ColorSequence.new(hex("fff6dc"), hex("cfe9ff")), Lifetime = NumberRange.new(6, 10), Speed = NumberRange.new(0.4, 1.2), SpreadAngle = Vector2.new(180, 180), Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0), NumberSequenceKeypoint.new(0.4, 0.45), NumberSequenceKeypoint.new(1, 0) }), Transparency = fade(0.55) })
end

-- Wave over the starting platform, once a second in the countdown
function Effects.wave(position: Vector3, size: number, color: Color3)
	local a = spot(CFrame.new(position), 1.5)
	emitter(a, "ring", { Color = ColorSequence.new(color:Lerp(Color3.new(1, 1, 1), 0.5), color), Lifetime = NumberRange.new(0.9), Speed = NumberRange.new(0.05), Size = NumberSequence.new(math.min(size * 0.3, 10), math.min(size, 10)), Transparency = fade(0.6, 0.7), Orientation = Enum.ParticleOrientation.VelocityPerpendicular }):Emit(1)
end

return Effects
