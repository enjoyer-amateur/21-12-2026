--!strict
-- Real explosions, real smoke and water. Animated pictures (flipbooks) from the VFX Studio catalogue in the vault,
-- so every fireball really burns out and turns into black smoke. Everything that blows up in the game uses this.
local Debris = game:GetService("Debris")
local TweenService = game:GetService("TweenService")
local Effects = require(script.Parent:WaitForChild("Effects"))
local Quality = require(script.Parent:WaitForChild("Quality"))
local emitter, fade = Effects.emitter, Effects.fade
local hex, v3, cfn = Color3.fromHex, Vector3.new, CFrame.new
local n, k, range = NumberSequence.new, NumberSequenceKeypoint.new, NumberRange.new
local Boom = {}

-- Numbers to play with
Boom.Size = 1 -- all explosions bigger or smaller
Boom.Smoke = 1 -- how long the smoke stays

local amount = if Quality.Low then 0.5 else 1
local function count(x: number): number
	return math.max(1, math.floor(x * amount + 0.5))
end
local folder = Instance.new("Folder")
folder.Name = "Booms"
folder.Parent = workspace
local function part(at: CFrame, size: Vector3, seconds: number): Part
	local p = Instance.new("Part")
	p.Name = "Boom"
	p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = true, false, false, false, false
	p.Transparency, p.Size, p.CFrame = 1, size, at
	p.Parent = folder
	Debris:AddItem(p, seconds)
	return p
end
local function upright(normal: Vector3): CFrame -- a CFrame whose top looks along the normal
	return CFrame.lookAt(Vector3.zero, normal, if math.abs(normal.Y) > 0.9 then Vector3.xAxis else Vector3.yAxis) * CFrame.Angles(math.rad(-90), 0, 0)
end
local all = Vector2.new(180, 180)
local HOT = ColorSequence.new({ ColorSequenceKeypoint.new(0, hex("fff6d8")), ColorSequenceKeypoint.new(0.3, hex("ffc25a")), ColorSequenceKeypoint.new(1, hex("ff4f16")) })
local BLACK = ColorSequence.new(hex("6b625c"), hex("2c292a"))

-- A burnt place that glows for a moment and fades away. Only on flat surfaces.
function Boom.scorch(at: Vector3, normal: Vector3, size: number, seconds: number, glow: boolean)
	local p = part(cfn(at + normal * 0.06) * upright(normal) * CFrame.Angles(0, math.random() * 6.28, 0), v3(size, 0.05, size), seconds)
	local function picture(id: string, color: Color3, clear: number): Decal
		local d = Instance.new("Decal")
		d.Face, d.Texture, d.Color3, d.Transparency = Enum.NormalId.Top, id, color, clear
		d.Parent = p
		return d
	end
	local burnt = picture("rbxassetid://7216852934", hex("0d0b0b"), 0.05)
	if glow then
		local crack = picture("rbxassetid://92861858089952", Color3.new(4, 1.5, 0.35), 0.1)
		TweenService:Create(crack, TweenInfo.new(math.min(seconds * 0.5, 4), Enum.EasingStyle.Quad, Enum.EasingDirection.In), { Transparency = 1, Color3 = hex("641505") }):Play()
	end
	task.delay(seconds * 0.6, function()
		TweenService:Create(burnt, TweenInfo.new(seconds * 0.4), { Transparency = 1 }):Play()
	end)
end

type Options = { ground: Vector3?, far: boolean?, light: number? } -- ground: which way the surface looks that it stands on
-- s: 1 = the BLAST skill, about 13 studs wide. A big meteor is 3.
function Boom.explosion(at: Vector3, s: number, options: Options?)
	s *= Boom.Size
	local o: Options = options or {}
	local up = o.ground
	local p = part(cfn(at), Vector3.one * 2.5 * s, 9)
	local half = if up then Vector2.new(78, 78) else all
	-- one white blink
	emitter(p, "glow", { Color = ColorSequence.new(hex("fff3d6"), hex("ffb25a")), LightEmission = 1, Brightness = 5, Lifetime = range(0.16, 0.22), Speed = range(0), Size = n(16 * s, 30 * s), Transparency = n(0.1, 1), ZOffset = 3 }):Emit(1)
	-- fireballs: they burn, turn black and drift away
	emitter(p, "fireball", { Color = ColorSequence.new(hex("ffffff")), LightEmission = 0.32, LightInfluence = 0, Brightness = 2.4, Lifetime = range(1.7, 2.6), Speed = range(3 * s, 13 * s), Drag = 3, Acceleration = v3(0, 3.5, 0), SpreadAngle = half, Rotation = range(0, 360), RotSpeed = range(-14, 14), Size = n({ k(0, 9 * s), k(0.12, 19 * s), k(1, 30 * s) }), Transparency = n({ k(0, 0), k(0.75, 0.05), k(1, 1) }), ZOffset = 1 }):Emit(count(9))
	emitter(p, "fireball", { Color = ColorSequence.new(hex("ffd9b0")), LightEmission = 0.5, LightInfluence = 0, Brightness = 3, Lifetime = range(0.9, 1.4), Speed = range(12 * s, 30 * s), Drag = 4, SpreadAngle = half, Rotation = range(0, 360), Size = n({ k(0, 4 * s), k(0.2, 11 * s), k(1, 15 * s) }), Transparency = n({ k(0, 0), k(0.7, 0.1), k(1, 1) }), ZOffset = 2 }):Emit(count(8))
	-- the smoke that stays
	emitter(p, "puff", { Color = BLACK, LightEmission = 0, LightInfluence = 0.55, Lifetime = range(3.4 * Boom.Smoke, 6 * Boom.Smoke), Speed = range(3 * s, 15 * s), Drag = 2.2, Acceleration = v3(1.2, 4.5, 0.6), SpreadAngle = half, Rotation = range(0, 360), RotSpeed = range(-12, 12), Size = n({ k(0, 7 * s), k(0.25, 19 * s), k(1, 34 * s) }), Transparency = n({ k(0, 1), k(0.1, 0.35), k(0.5, 0.3), k(1, 1) }), ZOffset = -1.5 }):Emit(count(11))
	-- sparks
	emitter(p, "glow", { Color = HOT, LightEmission = 1, Brightness = 5, Lifetime = range(0.6, 1.7), Speed = range(26 * s, 78 * s), Drag = 1.3, Acceleration = v3(0, -46, 0), SpreadAngle = half, Orientation = Enum.ParticleOrientation.VelocityParallel, Rotation = range(0), Squash = n(2.3), Size = n({ k(0, 0.85 * math.sqrt(s)), k(1, 0) }), Transparency = n(0, 0.3) }):Emit(count(46))
	-- pieces that fly
	emitter(p, "chunk", { Color = ColorSequence.new(hex("7d736b"), hex("4a4441")), LightEmission = 0, LightInfluence = 0.8, Lifetime = range(1.1, 2.1), Speed = range(24 * s, 62 * s), Drag = 0.5, Acceleration = v3(0, -88, 0), SpreadAngle = half, Rotation = range(0, 360), RotSpeed = range(-420, 420), Size = n({ k(0, 0.9 * math.sqrt(s)), k(0.85, 0.8 * math.sqrt(s)), k(1, 0) }), Transparency = n(0) }):Emit(count(if up then 22 else 14))
	-- the wave
	local flat = Instance.new("Attachment")
	flat.CFrame = if up then upright(up) else CFrame.identity
	flat.Parent = p
	emitter(flat, "shock", { Color = ColorSequence.new(hex("ffeccc"), hex("c9b09a")), LightEmission = 0.55, LightInfluence = 0.2, Brightness = 1.6, Lifetime = range(0.5, 0.6), Speed = range(0.02), Size = n({ k(0, 5 * s), k(0.4, 34 * s), k(1, 46 * s) }), Transparency = n({ k(0, 0.35), k(0.5, 0.55), k(1, 1) }), Orientation = Enum.ParticleOrientation.VelocityPerpendicular }):Emit(1)
	if up then -- dust rolls away over the ground
		local spokes = if Quality.Low then 6 else 10
		for i = 1, spokes do
			local a = Instance.new("Attachment")
			local out = upright(up):VectorToWorldSpace(v3(math.cos(i / spokes * 6.283), 0.14, math.sin(i / spokes * 6.283)))
			a.CFrame = upright(out) + up * 0.6 * s
			a.Parent = p
			emitter(a, "puff", { Color = ColorSequence.new(hex("8f8378"), hex("6f665f")), LightEmission = 0, LightInfluence = 0.8, Lifetime = range(1.6, 2.6), Speed = range(26 * s, 40 * s), Drag = 3.4, SpreadAngle = Vector2.new(10, 6), Rotation = range(0, 360), Size = n({ k(0, 2.5 * s), k(0.4, 9 * s), k(1, 14 * s) }), Transparency = n({ k(0, 1), k(0.12, 0.45), k(1, 1) }), ZOffset = -0.5 }):Emit(1)
		end
		Boom.scorch(at, up, 15 * s, 12, true)
	end
	local light = Instance.new("PointLight")
	light.Color, light.Range, light.Brightness, light.Shadows = hex("ff9a4a"), 60, o.light or 7, false
	light.Parent = p
	TweenService:Create(light, TweenInfo.new(1.2, Enum.EasingStyle.Quad), { Brightness = 0 }):Play()
end

-- A bullet or a small thing hits something: dust, chips, a burnt spot
function Boom.chip(at: Vector3, normal: Vector3, dust: Color3)
	local p = part(cfn(at + normal * 0.2) * upright(normal), Vector3.one * 0.2, 3)
	local a = Instance.new("Attachment")
	a.Parent = p
	local pale = dust:Lerp(hex("b9b2aa"), 0.5)
	emitter(a, "puff", { Color = ColorSequence.new(pale, dust:Lerp(hex("6d6863"), 0.5)), LightEmission = 0, LightInfluence = 0.8, Lifetime = range(0.9, 1.6), Speed = range(3, 10), Drag = 4, SpreadAngle = Vector2.new(38, 38), Rotation = range(0, 360), Size = n({ k(0, 0.8), k(0.4, 3), k(1, 4.6) }), Transparency = n({ k(0, 0.6), k(0.15, 0.3), k(1, 1) }) }):Emit(count(6))
	emitter(a, "chunk", { Color = ColorSequence.new(dust:Lerp(Color3.new(), 0.15)), LightEmission = 0, LightInfluence = 0.9, Lifetime = range(0.5, 1), Speed = range(12, 26), Acceleration = v3(0, -80, 0), SpreadAngle = Vector2.new(48, 48), Rotation = range(0, 360), RotSpeed = range(-500, 500), Size = n(0.32, 0.2), Transparency = n(0) }):Emit(count(9))
	Boom.scorch(at, normal, 2.2, 9, true)
end

-- Water. at: on the surface. s: 1 = a person falls in, 0.35 = a bullet, 3 = an explosion
function Boom.splash(at: Vector3, s: number)
	local p = part(cfn(at), v3(1.6 * s, 0.1, 1.6 * s), 4)
	local pale, blue = hex("eef7fa"), hex("9db9c6")
	local white = ColorSequence.new(pale, blue)
	emitter(p, "splash", { Color = white, LightEmission = 0.15, LightInfluence = 0.65, Lifetime = range(0.55, 0.85), Speed = range(5 * s, 9 * s), SpreadAngle = Vector2.new(12, 12), Acceleration = v3(0, -14, 0), Rotation = range(-14, 14), Size = n({ k(0, 2 * s), k(0.4, 5.4 * s), k(1, 6 * s) }), Transparency = n({ k(0, 0.1), k(0.7, 0.25), k(1, 1) }), ZOffset = 0.5 }):Emit(count(4))
	emitter(p, "glow", { Color = white, LightEmission = 0.2, LightInfluence = 0.6, Lifetime = range(0.5, 1.1), Speed = range(9 * math.sqrt(s), 24 * math.sqrt(s)), SpreadAngle = Vector2.new(34, 34), Acceleration = v3(0, -52, 0), Orientation = Enum.ParticleOrientation.VelocityParallel, Rotation = range(0), Squash = n(1.3), Size = n(0.34 * math.sqrt(s) + 0.1, 0.08), Transparency = n(0.1, 0.6) }):Emit(count(26 * math.sqrt(s)))
	emitter(p, "puff", { Color = ColorSequence.new(pale, blue), LightEmission = 0.1, LightInfluence = 0.8, Lifetime = range(0.7, 1.4), Speed = range(2 * s, 7 * s), Drag = 2, SpreadAngle = Vector2.new(50, 50), Size = n(1.6 * s, 6 * s), Transparency = n({ k(0, 0.7), k(0.2, 0.55), k(1, 1) }) }):Emit(count(4))
	local a = Instance.new("Attachment") -- rings that run over the water
	a.Position = v3(0, 0.15, 0)
	a.Parent = p
	emitter(a, "ring", { Color = white, LightEmission = 0.2, LightInfluence = 0.6, Lifetime = range(1.1, 1.8), Speed = range(0.02), Size = n(1 * s, 13 * s), Transparency = n({ k(0, 0.5), k(1, 1) }), Orientation = Enum.ParticleOrientation.VelocityPerpendicular }):Emit(2)
end

-- Smoke grenade: thick real smoke that rolls for as long as the grenade burns
function Boom.cloud(center: Vector3, wide: number, seconds: number)
	local p = part(cfn(center), v3(wide * 1.45, wide * 0.8, wide * 1.45), seconds + 5)
	p.Shape = Enum.PartType.Ball
	local grey = ColorSequence.new(hex("c3c9d1"), hex("8a9099"))
	local look = { Color = grey, LightEmission = 0, LightInfluence = 0.9, Drag = 1.5, SpreadAngle = all, Rotation = range(0, 360), RotSpeed = range(-14, 14), Shape = Enum.ParticleEmitterShape.Sphere, ShapeStyle = Enum.ParticleEmitterShapeStyle.Volume, WindAffectsDrag = false } :: { [string]: any }
	local burst = table.clone(look)
	burst.Lifetime, burst.Speed, burst.Size, burst.Transparency = range(2.6, 4), range(8, 26), n({ k(0, 5), k(0.2, 11), k(1, 15) }), n({ k(0, 0.4), k(0.15, 0.08), k(0.6, 0.2), k(1, 1) })
	emitter(p, "puff", burst):Emit(count(30))
	local roll = table.clone(look)
	roll.Enabled, roll.Rate = true, 42 * (if Quality.Low then 0.6 else 1)
	roll.Lifetime, roll.Speed, roll.Size, roll.Transparency = range(2.6, 3.8), range(1, 3.4), n({ k(0, 7), k(0.4, 11), k(1, 14) }), n({ k(0, 1), k(0.14, 0.1), k(0.6, 0.2), k(1, 1) })
	local e = emitter(p, "puff", roll)
	task.delay(seconds - 0.6, function()
		e.Enabled = false
	end)
end
Effects.chip = Boom.chip
-- The pictures are there before the first bang
task.spawn(function()
	local list = { "rbxassetid://7216852934", "rbxassetid://92861858089952" }
	for _, name in { "fireball", "puff", "shock", "splash", "chunk", "ring" } do
		table.insert(list, "rbxassetid://" .. string.format("%d", Effects.Textures[name][1]))
	end
	game:GetService("ContentProvider"):PreloadAsync(list)
end)
return Boom
