--!strict
-- Auras: the whole body burns. Every arm, leg, the chest and the head have their own flames that follow them,
-- the rarer ones get a flame behind the back, fire at the feet, flying swirls and lightning.
-- Everything stays close to the skin (Kyrylo): nothing reaches further than about one stud from the body.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Effects = require(script.Parent:WaitForChild("Effects"))
local Skins = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("Skins")) :: any

local Auras = {}
local FLAT = Enum.ParticleOrientation.VelocityPerpendicular
local emitter, fade = Effects.emitter, Effects.fade
local n, k = NumberSequence.new, NumberSequenceKeypoint.new
local LICK = 0.55 -- size of the flames on the skin. Bigger = they reach further out
local LIMBS = { "Head", "UpperTorso", "LowerTorso", "LeftUpperArm", "RightUpperArm", "LeftLowerArm", "RightLowerArm", "LeftUpperLeg", "RightUpperLeg", "LeftLowerLeg", "RightLowerLeg", "Torso", "Left Arm", "Right Arm", "Left Leg", "Right Leg" }

-- flame: strength on the body, size: of the licks, flare: big flame behind, sides: streaks left and right, horns: tall licks from the shoulders,
-- floor: ring of fire, swirl: flying ribbons, bolts: lightning, halo, sun: rays behind, mist, stars: sparks, shards: crystals
type Recipe = { flame: number, size: number, front: number?, flare: number?, sides: number?, horns: number?, floor: number?, swirl: number?, bolts: number?, halo: boolean?, sun: boolean?, mist: number?, stars: number?, snow: boolean? }
local Recipes: { [string]: Recipe } = {
	spark = { flame = 0.55, size = 0.8, stars = 12 },
	toxic = { flame = 1.1, size = 1.15, front = 0.6, sides = 0.45, mist = 5, stars = 8 },
	frost = { flame = 0.9, size = 1, sides = 0.4, mist = 7, stars = 14, snow = true },
	inferno = { flame = 1.3, size = 1.25, front = 1, sides = 0.2, flare = 0.72, floor = 1, stars = 12 },
	storm = { flame = 1, size = 1.1, front = 0.4, sides = 0.2, flare = 0.78, bolts = 3, stars = 8 },
	angel = { flame = 0.8, size = 1.05, flare = 0.7, halo = true, sun = true, stars = 16 },
	galaxy = { flame = 1.1, size = 1.15, front = 0.6, sides = 0.3, flare = 0.74, swirl = 2, stars = 18 },
	king = { flame = 1.3, size = 1.3, front = 0.8, sides = 0.1, flare = 0.62, horns = 1, floor = 1, halo = true, sun = true, stars = 16 },
	ember = { flame = 1.6, size = 1.4, front = 1.4, sides = 0.05, flare = 0.58, horns = 1.5, floor = 1.6, stars = 20 },
	violet = { flame = 1.5, size = 1.35, front = 1.3, sides = 0.05, flare = 0.6, horns = 0.8, swirl = 3, stars = 20 },
	tempest = { flame = 1.4, size = 1.35, front = 1.2, sides = 0.05, flare = 0.6, horns = 1, swirl = 1, bolts = 5, stars = 16 },
}

type Flier = { weld: Weld, speed: number, start: number, radius: number, low: number, high: number, wave: number }
local fliers: { Flier } = {}

function Auras.clear(character: Model)
	local old = character:FindFirstChild("Aura")
	if old then
		old:Destroy()
	end
end

function Auras.wear(character: Model, id: string)
	Auras.clear(character)
	local root = character:FindFirstChild("HumanoidRootPart") :: BasePart?
	local humanoid = character:FindFirstChildOfClass("Humanoid")
	local c, o = Skins.Auras[id] :: { Color3 }, Recipes[id]
	if not root or not c or not o then
		return
	end
	local s = math.clamp(root.Size.Y / 2, 0.6, 2.2)
	local feet = if humanoid and humanoid.HipHeight > 0 then humanoid.HipHeight + root.Size.Y / 2 else 3 * s
	local folder = Instance.new("Folder")
	folder.Name = "Aura"
	local function part(name: string, to: BasePart, size: Vector3, at: CFrame): (BasePart, Weld)
		local p = Instance.new("Part")
		p.Name, p.Size, p.Transparency = name, size, 1
		p.CanCollide, p.CanQuery, p.CanTouch, p.Massless, p.CastShadow = false, false, false, true, false
		p.CFrame = to.CFrame * at
		local weld = Instance.new("Weld")
		weld.Part0, weld.Part1, weld.C0 = to, p, at
		weld.Parent = p
		p.Parent = folder
		return p, weld
	end
	local ramp = ColorSequence.new({ ColorSequenceKeypoint.new(0, c[1]), ColorSequenceKeypoint.new(0.3, c[2]), ColorSequenceKeypoint.new(1, c[3]) })

	-- 1. every limb burns
	for _, name in LIMBS do
		local limb = character:FindFirstChild(name)
		if limb and limb:IsA("BasePart") then
			local big = name == "UpperTorso" or name == "Torso" or name == "Head"
			local p = part(name, limb, limb.Size * (if name == "Head" then 0.85 else 0.95), CFrame.identity)
			Effects.flames(p, c, { power = o.flame * (if big then 1.9 else 1.25), size = LICK * o.size * s * (if big then 1.2 else 0.9), front = if name == "Head" then 0 else o.front, up = 3.5 * s, shine = 0.06 + o.flame * 0.12 })
		end
	end

	-- 2. a flame behind the body, hardly bigger than the body
	local body = part("Body", root, Vector3.new(2.2, 3.6, 1) * s, CFrame.new(0, -0.2 * s, 0))
	local middle = Instance.new("Attachment")
	middle.Position = Vector3.new(0, 0.35 * s, 0)
	middle.Parent = body
	if o.flare then
		emitter(middle, "flare", { Enabled = true, Rate = 3, LockedToPart = true, Color = ramp, LightEmission = 0.9, Brightness = 1.4, Rotation = NumberRange.new(-3, 3), Lifetime = NumberRange.new(0.7, 0.9), Speed = NumberRange.new(0), Squash = n(0.35), Size = n({ k(0, 4.8 * s), k(0.5, 5.2 * s), k(1, 4.9 * s) }), Transparency = fade(o.flare, 0.95), ZOffset = -2.2 })
	end
	if o.sides then
		emitter(middle, "sides", { Enabled = true, Rate = 3.4, LockedToPart = true, Color = ramp, LightEmission = 1, Brightness = 2, Rotation = NumberRange.new(0), Lifetime = NumberRange.new(0.5, 0.7), Speed = NumberRange.new(0), Squash = n(0.35), Size = n(4 * s, 4.3 * s), Transparency = fade(o.sides, 0.8), ZOffset = -0.9 })
	end
	if o.horns then -- flames up from the shoulders
		for side = -1, 1, 2 do
			local a = Instance.new("Attachment")
			a.Position = Vector3.new(side * 1.1 * s, 0.9 * s, -0.1)
			a.Orientation = Vector3.new(0, 0, -side * 24)
			a.Parent = body
			emitter(a, "lick", { Enabled = true, Rate = 13 * o.horns, Color = ramp, LightEmission = 0.95, Brightness = 2, LockedToPart = true, Lifetime = NumberRange.new(0.45, 0.8), Speed = NumberRange.new(1 * s, 2.4 * s), SpreadAngle = Vector2.new(12, 12), Drag = 1, Acceleration = Vector3.new(0, 1.5, 0), Rotation = NumberRange.new(-25, 25),
				Size = n({ k(0, 0.7 * s), k(0.35, 1.15 * s), k(1, 0.4 * s) }), Transparency = fade(0.08, 0.35), ZOffset = -1.1 })
		end
	end
	if o.sun then
		emitter(middle, "hit", { Enabled = true, Rate = 2, LockedToPart = true, Color = ramp, LightEmission = 0.9, Lifetime = NumberRange.new(1.5), Speed = NumberRange.new(0), RotSpeed = NumberRange.new(26), Size = n(4.6 * s), Transparency = fade(0.62, 0.95), ZOffset = -2.6 })
	end

	-- 3. sparks
	if o.stars then
		emitter(body, "star", { Enabled = true, Rate = o.stars, Color = ramp, LightEmission = 1, Brightness = 1.6, Lifetime = NumberRange.new(0.5, 1), Speed = NumberRange.new(0.4 * s, 1.3 * s), SpreadAngle = if o.snow then Vector2.new(180, 180) else Vector2.new(55, 55), Acceleration = Vector3.new(0, if o.snow then -1 else 1, 0), Drag = 1, RotSpeed = NumberRange.new(-120, 120),
			Size = n({ k(0, 0), k(0.25, 0.3 * s), k(1, 0) }), Transparency = fade(0.05), Squash = n(0.4) })
	end

	-- 4. the floor
	local ground = part("Feet", root, Vector3.new(2.5, 0.2, 2.5) * s, CFrame.new(0, 0.2 - feet, 0))
	local spot = Instance.new("Attachment")
	spot.Parent = ground
	emitter(spot, "ring", { Enabled = true, Rate = 1.7, LockedToPart = true, Color = ramp, LightEmission = 0.9, Lifetime = NumberRange.new(1.4), Speed = NumberRange.new(0.02), RotSpeed = NumberRange.new(50), Size = n(3.3 * s, 3.7 * s), Transparency = fade(if o.floor then 0.2 else 0.5, 0.9), Orientation = FLAT })
	emitter(spot, "glow", { Enabled = true, Rate = 2, LockedToPart = true, Color = ColorSequence.new(c[2]), LightEmission = 0.9, Lifetime = NumberRange.new(1), Speed = NumberRange.new(0.02), Size = n(3.9 * s), Transparency = fade(0.72, 0.95), Orientation = FLAT })
	if o.floor then -- a ring of fire that stands on the ground
		emitter(ground, "lick", { Enabled = true, Rate = 34 * o.floor, Shape = Enum.ParticleEmitterShape.Cylinder, ShapeStyle = Enum.ParticleEmitterShapeStyle.Surface, LockedToPart = true, Color = ramp, LightEmission = 0.95, Brightness = 1.8, Lifetime = NumberRange.new(0.3, 0.55), Speed = NumberRange.new(0.1, 0.5), Acceleration = Vector3.new(0, 4, 0), Rotation = NumberRange.new(-30, 30),
			Size = n({ k(0, 0.35 * s), k(0.4, 0.7 * s), k(1, 0.3 * s) }), Transparency = fade(0.15, 0.4) })
	end
	if o.mist then
		emitter(ground, "smoke", { Enabled = true, Rate = o.mist, LightEmission = 0.35, LightInfluence = 0.3, Color = ColorSequence.new(c[1]:Lerp(c[2], 0.5), c[2]), Lifetime = NumberRange.new(1, 1.7), Speed = NumberRange.new(0.2, 0.7), SpreadAngle = Vector2.new(80, 80), Drag = 1.5, Size = n(0.8 * s, 1.5 * s), Transparency = fade(0.7), ZOffset = -0.6 })
	end

	-- 5. ribbons of flame that fly round the body
	for i = 1, o.swirl or 0 do
		local p, weld = part("Swirl", root, Vector3.one * 0.2, CFrame.identity)
		local a, b = Instance.new("Attachment"), Instance.new("Attachment")
		a.Position, b.Position = Vector3.new(0, 0.32 * s, 0), Vector3.new(0, -0.32 * s, 0)
		a.Parent, b.Parent = p, p
		for layer = 1, 2 do
			local trail = Instance.new("Trail")
			trail.Attachment0, trail.Attachment1 = a, b
			trail.Texture = "rbxassetid://10472974536"
			trail.TextureMode = Enum.TextureMode.Stretch
			trail.Color = if layer == 1 then ColorSequence.new(c[1], c[2]) else ColorSequence.new(c[2], c[3])
			trail.Lifetime = if layer == 1 then 0.42 else 0.6
			trail.LightEmission, trail.LightInfluence, trail.Brightness = 1, 0, 1.6
			trail.WidthScale = if layer == 1 then n({ k(0, 0.15), k(0.3, 0.6), k(1, 0) }) else n({ k(0, 0.3), k(0.35, 1.3), k(1, 0) })
			trail.Transparency = if layer == 1 then n(0, 0.6) else n(0.25, 1)
			trail.FaceCamera = true
			trail.MinLength = 0.05
			trail.Parent = p
		end
		emitter(p, "lick", { Enabled = true, Rate = 26, Color = ramp, LightEmission = 0.95, Brightness = 1.8, Lifetime = NumberRange.new(0.25, 0.45), Speed = NumberRange.new(0.2, 1), SpreadAngle = Vector2.new(180, 180), Size = n(0.5 * s, 0.2 * s), Transparency = fade(0.15, 0.3) })
		table.insert(fliers, { weld = weld, speed = (if i % 2 == 0 then -1 else 1) * (4.2 + i * 0.5), start = i * 2.1, radius = (1.7 + i * 0.1) * s, low = 0.4 - feet, high = 1.7 * s, wave = 1.1 + i * 0.35 })
	end

	-- 6. lightning
	if o.bolts then
		Effects.lightning(body, c, o.bolts, function()
			local a, turn = math.random() * 6.28, (0.7 + math.random() * 1.3) * (if math.random() > 0.5 then 1 else -1)
			local y0, y1 = (-2.6 + math.random() * 2.5) * s, (0.2 + math.random() * 1.9) * s
			local far = (1.5 + math.random() * 0.35) * s
			return function(q)
				local w = a + turn * q
				return Vector3.new(math.cos(w) * far, y0 + (y1 - y0) * q, math.sin(w) * far * 0.6)
			end
		end, 0.25 * s, 0.045 * s, 0.3)
	end

	if o.halo then
		local head = character:FindFirstChild("Head") :: BasePart?
		local top = part("Top", head or root, Vector3.one * 0.2, CFrame.new(0, if head then head.Size.Y / 2 + 0.75 * s else 2.8 * s, 0))
		local a, b = Instance.new("Attachment"), Instance.new("Attachment")
		local radius = 0.95 * s
		a.CFrame = CFrame.new(-radius, 0, 0) * CFrame.Angles(0, math.rad(90), 0)
		b.CFrame = CFrame.new(radius, 0, 0) * CFrame.Angles(0, math.rad(90), 0)
		a.Parent, b.Parent = top, top
		for side = -1, 1, 2 do -- two half circles, a bright one and a soft one each
			for layer = 1, 2 do
				local beam = Instance.new("Beam")
				beam.Attachment0, beam.Attachment1 = a, b
				beam.CurveSize0, beam.CurveSize1 = side * radius * 1.33, -side * radius * 1.33
				beam.FaceCamera, beam.Segments = true, 16
				beam.Width0 = (if layer == 1 then 0.14 else 0.5) * s
				beam.Width1 = beam.Width0
				beam.Color = ColorSequence.new(if layer == 1 then c[1] else c[2])
				beam.LightEmission, beam.LightInfluence, beam.Brightness = 1, 0, 1.6
				beam.Transparency = n(if layer == 1 then 0 else 0.7)
				beam.Parent = top
			end
		end
	end

	local light = Instance.new("PointLight")
	light.Color, light.Brightness, light.Range = c[2], 0.6 + o.flame * 0.4, 7 * s
	light.Parent = body
	folder.Parent = character
end

RunService.Heartbeat:Connect(function()
	local t = os.clock()
	for i = #fliers, 1, -1 do
		local f = fliers[i]
		if not f.weld.Parent then
			table.remove(fliers, i)
		elseif f.weld:IsDescendantOf(workspace) then
			local w = t * f.speed + f.start
			local q = 0.5 + 0.5 * math.sin(t * f.wave + f.start)
			local far = f.radius * (0.92 + 0.08 * math.sin(t * 2.3 + f.start * 3))
			f.weld.C0 = CFrame.new(math.cos(w) * far, f.low + (f.high - f.low) * q, math.sin(w) * far * 0.7)
		end
	end
end)

return Auras
