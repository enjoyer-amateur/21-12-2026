--!strict
-- What the bullet skills look like. Built from the same textures as everything else (Effects).
local Debris = game:GetService("Debris")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")
local Effects = require(script.Parent.Effects)
local Skills = require(game:GetService("ReplicatedStorage"):WaitForChild("Shared"):WaitForChild("Skills"))
local emitter, fade = Effects.emitter, Effects.fade
local hex = Color3.fromHex
local SkillFX = {}

local function point(at: CFrame, seconds: number, size: number?): (BasePart, Attachment)
	local part = Instance.new("Part")
	part.Name = "Effect"
	part.Anchored, part.CanCollide, part.CanQuery, part.CanTouch = true, false, false, false
	part.Transparency = 1
	part.Size = Vector3.one * (size or 0.2)
	part.CFrame = at
	local a = Instance.new("Attachment")
	a.Parent = part
	part.Parent = workspace
	Debris:AddItem(part, seconds)
	return part, a
end
local function light(a: Attachment, color: Color3, power: number, range: number, seconds: number)
	local l = Instance.new("PointLight")
	l.Color, l.Brightness, l.Range = color, power, range
	l.Parent = a
	TweenService:Create(l, TweenInfo.new(seconds, Enum.EasingStyle.Quad), { Brightness = 0 }):Play()
end
-- A ball that opens: "ForceField" shines at its edge, "Neon" is solid
local function ball(at: Vector3, color: Color3, from: number, to: number, seconds: number, material: Enum.Material, clear: number)
	local b = Instance.new("Part")
	b.Name = "Effect"
	b.Shape = Enum.PartType.Ball
	b.Anchored, b.CanCollide, b.CanQuery, b.CanTouch, b.CastShadow = true, false, false, false, false
	b.Material, b.Color, b.Transparency = material, color, clear
	b.Size = Vector3.one * from
	b.Position = at
	b.Parent = workspace
	TweenService:Create(b, TweenInfo.new(seconds, Enum.EasingStyle.Quint, Enum.EasingDirection.Out), { Size = Vector3.one * to }):Play()
	TweenService:Create(b, TweenInfo.new(seconds, Enum.EasingStyle.Quad, Enum.EasingDirection.In), { Transparency = 1 }):Play()
	Debris:AddItem(b, seconds + 0.1)
end
local function three(a: Color3, b: Color3, c: Color3): ColorSequence
	return ColorSequence.new({ ColorSequenceKeypoint.new(0, a), ColorSequenceKeypoint.new(0.35, b), ColorSequenceKeypoint.new(1, c) })
end
local function sparks(a: Attachment, color: ColorSequence, count: number, speed: number, size: number)
	emitter(a, "glow", { Color = color, LightEmission = 1, Brightness = 1.8, Lifetime = NumberRange.new(0.35, 0.8), Speed = NumberRange.new(speed * 0.4, speed), Drag = 2.5, Acceleration = Vector3.new(0, -45, 0), SpreadAngle = Vector2.new(180, 180), Orientation = Enum.ParticleOrientation.VelocityParallel, Squash = NumberSequence.new(1.6), Rotation = NumberRange.new(0), Size = NumberSequence.new(size, 0), Transparency = NumberSequence.new(0.1, 0.8) }):Emit(count)
end
local function ring(a: Attachment, color: ColorSequence, from: number, to: number, seconds: number)
	emitter(a, "ring", { Color = color, LightEmission = 0.8, Lifetime = NumberRange.new(seconds), Speed = NumberRange.new(0.05), Size = NumberSequence.new(from, math.min(to, 10)), Transparency = fade(0.3, 0.3), Orientation = Enum.ParticleOrientation.VelocityPerpendicular }):Emit(1)
end
local function stars(a: Attachment, color: ColorSequence, count: number, speed: number)
	emitter(a, "star", { Color = color, LightEmission = 1, Lifetime = NumberRange.new(0.5, 0.95), Speed = NumberRange.new(speed * 0.5, speed), Drag = 4, SpreadAngle = Vector2.new(180, 180), RotSpeed = NumberRange.new(-200, 200), Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.2), NumberSequenceKeypoint.new(0.3, 0.8), NumberSequenceKeypoint.new(1, 0) }), Transparency = NumberSequence.new(0.1, 0.5) }):Emit(count)
end

-- The camera shakes, less if it was far away
function SkillFX.shake(at: Vector3, reach: number, power: number)
	local eye = workspace.CurrentCamera.CFrame.Position
	local k = power * math.clamp(1 - (eye - at).Magnitude / reach, 0, 1)
	if k < 0.03 then
		return
	end
	local start = os.clock()
	local name = "Shake" .. start
	RunService:BindToRenderStep(name, Enum.RenderPriority.Camera.Value + 20, function()
		local q = 1 - (os.clock() - start) / 0.5
		if q <= 0 then
			RunService:UnbindFromRenderStep(name)
			return
		end
		local r = function() return math.rad((math.random() - 0.5) * 5 * k * q * q) end
		workspace.CurrentCamera.CFrame *= CFrame.Angles(r(), r(), r())
	end)
end

local FIRE = three(hex("fff3c0"), hex("ff9a2e"), hex("c22a12"))
function SkillFX.blast(at: Vector3)
	local wide = Skills.BlastRadius
	local _, a = point(CFrame.new(at), 3.2)
	ball(at, hex("fff0c0"), 1, wide * 0.8, 0.22, Enum.Material.Neon, 0.25)
	ball(at, hex("ff9a3c"), 3, wide * 2, 0.55, Enum.Material.ForceField, 0)
	emitter(a, "lick", { Color = FIRE, LightEmission = 0.9, Brightness = 1.8, Lifetime = NumberRange.new(0.4, 0.85), Speed = NumberRange.new(6, 30), Drag = 4, Acceleration = Vector3.new(0, 10, 0), SpreadAngle = Vector2.new(180, 180), Rotation = NumberRange.new(-40, 40), RotSpeed = NumberRange.new(-90, 90), Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 2), NumberSequenceKeypoint.new(0.3, 6.5), NumberSequenceKeypoint.new(1, 2.5) }), Transparency = fade(0.1, 0.2), ZOffset = 0.5 }):Emit(34)
	emitter(a, "hit", { Color = FIRE, LightEmission = 1, Lifetime = NumberRange.new(0.22), Speed = NumberRange.new(0), Size = NumberSequence.new(4, 10), Transparency = fade(0.2, 0.2), ZOffset = 2 }):Emit(2)
	emitter(a, "smoke", { Color = ColorSequence.new(hex("6b6058"), hex("2e2b2b")), LightEmission = 0, LightInfluence = 0.8, Lifetime = NumberRange.new(1.1, 2), Speed = NumberRange.new(4, 18), Drag = 4, Acceleration = Vector3.new(0, 5, 0), SpreadAngle = Vector2.new(180, 180), Size = NumberSequence.new(4, 9), Transparency = fade(0.45, 0.8), ZOffset = -1 }):Emit(16)
	ring(a, FIRE, 2, 10, 0.4)
	sparks(a, FIRE, 40, 60, 0.6)
	light(a, hex("ffa64d"), 4, 40, 0.5)
	SkillFX.shake(at, 130, 1)
end

local GOLD = three(hex("fffbe0"), hex("ffd24a"), hex("ff8a00"))
function SkillFX.split(at: Vector3, look: Vector3)
	local _, a = point(CFrame.lookAlong(at, look) * CFrame.Angles(math.rad(-90), 0, 0), 1.6)
	emitter(a, "hit", { Color = GOLD, LightEmission = 1, Lifetime = NumberRange.new(0.2), Speed = NumberRange.new(0), Size = NumberSequence.new(1.5, 5), Transparency = fade(0.25, 0.25), ZOffset = 0.5 }):Emit(1)
	ring(a, GOLD, 0.8, 7, 0.4)
	stars(a, GOLD, 16, 18)
	sparks(a, GOLD, 14, 34, 0.35)
	light(a, hex("ffc94a"), 2.4, 18, 0.3)
end

local PALE = three(hex("ffffff"), hex("c9d4ff"), hex("6f7bb0"))
function SkillFX.ghost(at: Vector3)
	local _, a = point(CFrame.new(at), 2.4)
	ball(at, hex("dfe6ff"), 5, 0.6, 0.45, Enum.Material.ForceField, 0.1)
	emitter(a, "smoke", { Color = ColorSequence.new(hex("f2f5ff"), hex("a9b4dc")), LightEmission = 0.3, Lifetime = NumberRange.new(0.7, 1.2), Speed = NumberRange.new(2, 6), Drag = 4, SpreadAngle = Vector2.new(180, 180), Size = NumberSequence.new(1.2, 3), Transparency = fade(0.5, 0.7) }):Emit(9)
	stars(a, PALE, 12, 9)
	ring(a, PALE, 4, 0.5, 0.45)
end

local GREEN = three(hex("f2ffe6"), hex("7dff5c"), hex("14912a"))
function SkillFX.bounce(at: Vector3, normal: Vector3)
	local up = CFrame.lookAt(Vector3.zero, normal, if math.abs(normal.Y) > 0.9 then Vector3.xAxis else Vector3.yAxis) * CFrame.Angles(math.rad(-90), 0, 0)
	local _, a = point(CFrame.new(at) * up, 1.8)
	ring(a, GREEN, 0.6, 7, 0.4)
	ring(a, GREEN, 0.3, 4, 0.55)
	emitter(a, "hit", { Color = GREEN, LightEmission = 1, Lifetime = NumberRange.new(0.18), Speed = NumberRange.new(0), Size = NumberSequence.new(1, 4), Transparency = fade(0.25, 0.25), ZOffset = 0.5 }):Emit(1)
	sparks(a, GREEN, 18, 40, 0.35)
	light(a, hex("7dff5c"), 2, 15, 0.3)
	SkillFX.shake(at, 60, 0.35)
end

local BLUE = three(hex("f0fdff"), hex("5ce1ff"), hex("1d5fe0"))
function SkillFX.scan(at: Vector3)
	local _, a = point(CFrame.new(at), 2)
	ball(at, hex("5ce1ff"), 2, Skills.ScanRadius * 2, 1.1, Enum.Material.ForceField, 0.15)
	task.delay(0.16, ball, at, hex("9ff0ff"), 2, Skills.ScanRadius * 1.5, 1.1, Enum.Material.ForceField, 0.5)
	ring(a, BLUE, 0.5, 9, 0.6)
	stars(a, BLUE, 10, 14)
	light(a, hex("5ce1ff"), 2.4, 24, 0.5)
end
-- Found enemies shine through walls for a while
function SkillFX.mark(who: Instance, seconds: number)
	local old = who:FindFirstChild("Found")
	if old then
		old:Destroy()
	end
	local h = Instance.new("Highlight")
	h.Name = "Found"
	h.FillColor, h.OutlineColor = hex("ff3b4e"), hex("ffffff")
	h.FillTransparency, h.OutlineTransparency = 0.35, 0
	h.DepthMode = Enum.HighlightDepthMode.AlwaysOnTop
	h.Adornee = who :: any
	h.Parent = who
	task.delay(seconds - 0.6, function()
		TweenService:Create(h, TweenInfo.new(0.6), { FillTransparency = 1, OutlineTransparency = 1 }):Play()
	end)
	Debris:AddItem(h, seconds)
end

local VIOLET = three(hex("ffffff"), hex("c98bff"), hex("5a1fd0"))
local BOLT = { hex("ffffff"), hex("b56bff"), hex("5a1fd0") }
-- One lightning from the sky (or from the ceiling) down to this place
function SkillFX.strike(at: Vector3, skip: Instance?)
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.FilterDescendantsInstances = { skip } :: { Instance }
	local roof = workspace:Raycast(at + Vector3.new(0, 1, 0), Vector3.new(0, 58, 0), params)
	local high = if roof then roof.Distance + 1 else 58
	local part, a = point(CFrame.new(at), 1.3)
	Effects.lightning(part, BOLT, 2, function()
		local lean = if roof then Vector3.zero else Vector3.new(math.random() - 0.5, 0, math.random() - 0.5) * 22
		return function(q)
			return Vector3.new(0, high * q, 0) + lean * q
		end
	end, math.min(high * 0.06, 2.6), 0.34, 0)
	emitter(a, "hit", { Color = VIOLET, LightEmission = 1, Lifetime = NumberRange.new(0.2), Speed = NumberRange.new(0), Size = NumberSequence.new(2, 5), Transparency = fade(0.35, 0.3), ZOffset = 0.5 }):Emit(1)
	sparks(a, VIOLET, 14, 34, 0.35)
	light(a, hex("b56bff"), 2.4, 24, 0.4)
	task.delay(0.42, function()
		part.Parent = nil -- the lightning stops
	end)
end
-- Somebody is stunned: lightning hits the body, small ones run over it until the stun is over
function SkillFX.stun(who: Model, seconds: number)
	local at = who:GetPivot().Position
	SkillFX.strike(at, who)
	local old = who:FindFirstChild("Stunned")
	if old then
		old:Destroy()
	end
	local h = Instance.new("Highlight")
	h.Name = "Stunned"
	h.FillColor, h.OutlineColor = hex("a45cff"), hex("e6ccff")
	h.FillTransparency, h.OutlineTransparency = 0.7, 0.2
	h.DepthMode = Enum.HighlightDepthMode.Occluded
	h.Adornee = who
	h.Parent = who
	local part = point(CFrame.new(at), seconds + 0.2, 1)
	Effects.lightning(part, BOLT, 5, function()
		local turn, low = math.random() * 6.28, math.random() * 3.4 - 2.6
		local around, up = 1.5 + math.random() * 2, math.random() * 2.4
		return function(q)
			local r = turn + around * q
			return Vector3.new(math.cos(r) * 1.7, low + up * q, math.sin(r) * 1.7)
		end
	end, 0.28, 0.07, 0.2)
	task.spawn(function()
		local stop = os.clock() + seconds
		while os.clock() < stop and h.Parent and who.Parent and (who:GetPivot().Position - at).Magnitude < 5 do
			h.FillTransparency = 0.72 + math.random() * 0.16
			task.wait(0.07)
		end
		h:Destroy()
		part.Parent = nil
	end)
end
-- Thunder. mine: you fly through it, so nothing solid right before your eyes
function SkillFX.shock(at: Vector3, mine: boolean?)
	local wide = Skills.ShockRadius
	local part, a = point(CFrame.new(at), 1.6, 1)
	ball(at, hex("c98bff"), 2, wide * 2, 0.7, Enum.Material.ForceField, 0)
	if not mine then
		ball(at, hex("f3e6ff"), 1, 6, 0.2, Enum.Material.Neon, 0.3)
	end
	Effects.lightning(part, BOLT, 9, function()
		local way = Vector3.new(math.random() - 0.5, math.random() - 0.35, math.random() - 0.5).Unit * (10 + math.random() * 16)
		return function(q)
			return way * q
		end
	end, 1.6, 0.16, 0.1)
	ring(a, VIOLET, 1, 10, 0.4)
	sparks(a, VIOLET, 26, 50, 0.45)
	light(a, hex("b56bff"), if mine then 2 else 3.2, 36, 0.5)
	task.delay(0.55, function()
		part.Parent = nil
	end)
	-- lightning all around, one after the other
	for i = 1, 5 do
		task.delay(0.05 + i * 0.09, function()
			local angle = (i + math.random() * 0.6) / 5 * 6.28
			local way = Vector3.new(math.cos(angle), 0, math.sin(angle)) * wide * (0.35 + math.random() * 0.55)
			local ground = workspace:Raycast(at + way + Vector3.new(0, 6, 0), Vector3.new(0, -70, 0))
			if ground then
				SkillFX.strike(ground.Position + Vector3.new(0, 0.3, 0))
			end
		end)
	end
	SkillFX.shake(at, 90, if mine then 0.35 else 0.7)
end
return SkillFX
