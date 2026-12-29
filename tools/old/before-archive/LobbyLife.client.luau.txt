--!strict
-- The lobby breathes: steam and bubbles in the Bullet Lab, chasing lights and searchlights at the Skin Studio, the cup in the
-- Hall of Fame, the big coin of the bank, butterflies, birds, balloons, floating islands, plants in the wind.
-- Only while you are in the lobby, and only what is near you.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")

local Effects = require(script.Parent:WaitForChild("Effects"))
local FX = require(script.Parent:WaitForChild("UI"):WaitForChild("FX"))
local Shared = ReplicatedStorage:WaitForChild("Shared")
local Config = require(Shared:WaitForChild("Lobby"):WaitForChild("LobbyConfig"))
local ModelLib = require(Shared:WaitForChild("ModelLib"))
local player = Players.LocalPlayer
local lobby = workspace:WaitForChild("Lobby", 120) :: Instance
local hex, cfn, v3 = Color3.fromHex, CFrame.new, Vector3.new
local WHITE = Color3.new(1, 1, 1)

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
-- A point of a building as it was drawn (front +Z), see Config.on
local on = Config.on

-- Effects far away are switched off
local watched: { { at: Vector3, far: number, on: boolean, list: { any } } } = {}
local function watch(where: Instance, at: Vector3, far: number)
	local list = {}
	for _, d in where:GetDescendants() do
		if d:IsA("ParticleEmitter") or d:IsA("Beam") or d:IsA("PointLight") then
			table.insert(list, d);
			(d :: any).Enabled = false
		end
	end
	table.insert(watched, { at = at, far = far, on = false, list = list })
end
local function grow(a: number, b: number): NumberSequence
	return NumberSequence.new({ NumberSequenceKeypoint.new(0, 0), NumberSequenceKeypoint.new(0.3, a), NumberSequenceKeypoint.new(1, b) })
end

-- Bullet Lab: bubbles rise in the two tanks, steam comes out of the roof
for _, side in { -1, 1 } do
	local tank = anchor(on("Lab", side * 37.6, 5.2, 8.2), v3(6, 0.4, 6))
	Effects.emitter(tank, "glow", { Enabled = true, Rate = 12, EmissionDirection = Enum.NormalId.Top, Color = ColorSequence.new(hex("fff1cf"), hex("ffd27a")), LightEmission = 0.4, Lifetime = NumberRange.new(1.6, 2.2), Speed = NumberRange.new(3, 4), Size = grow(0.5, 0.75), Transparency = Effects.fade(0.2), ZOffset = 5 })
	watch(tank, tank.Position, 130)
	local steam = anchor(on("Lab", side * 27, 18.8, -14), v3(2, 0.2, 2))
	Effects.emitter(steam, "haze", { Enabled = true, Rate = 5, EmissionDirection = Enum.NormalId.Top, Color = ColorSequence.new(hex("ffffff"), hex("dfe8f5")), LightEmission = 0, LightInfluence = 0.8, Lifetime = NumberRange.new(2.5, 3.6), Speed = NumberRange.new(3, 5), SpreadAngle = Vector2.new(8, 8), Acceleration = v3(1.2, 0.5, 0.6), RotSpeed = NumberRange.new(-20, 20), Size = NumberSequence.new(1.8, 6), Transparency = Effects.fade(0.72) })
	watch(steam, steam.Position, 200)
end

-- Hall of Fame: warm light on the podium, a little gold dust round the big cup
do
	local at = anchor(on("Ranks", 0, 17, 0), v3(1, 1, 1))
	local l = Instance.new("PointLight")
	l.Color, l.Brightness, l.Range = hex("ffe2a6"), 1.3, 26
	l.Parent = at
	watch(at, at.Position, 170)
	local dust = anchor(on("Ranks", 0, 18, -15.5), v3(9, 10, 3))
	Effects.idle(dust, hex("ffd24a"), 7)
	watch(dust, dust.Position, 120)
end

-- Gold dust in the bank, over the vault
do
	local dust = anchor(on("Bank", 7, 7, -5), v3(14, 9, 9))
	Effects.idle(dust, hex("ffd24a"), 9)
	watch(dust, dust.Position, 110)
end

-- Things that turn slowly
local coin = ModelLib.prop("LandCoin", on("Bank", 7, 37.1, -13), {}, folder)
local cup = ModelLib.prop("LandCup", on("Ranks", 0, 13, -16), {}, folder) -- floats in front of the back wall
local cupAt = cup:GetPivot()
local star = ModelLib.prop("LandStar", on("Studio", 0, 30.4, 5.6), {}, folder)
local coinAt, starAt = coin:GetPivot(), star:GetPivot()

-- Skin Studio: the bulbs chase each other, two searchlights wander over the sky
local bulbs = {}
do
	local model = (lobby:WaitForChild("Studio") :: Instance):FindFirstChild("HouseStudio")
	if model then
		bulbs = { model:FindFirstChild("HouseStudio_Glow"), model:FindFirstChild("HouseStudio_Glow2") }
	end
end
local beams: { { part: Part, base: CFrame, phase: number } } = {}
for i, side in { -1, 1 } do
	local base = on("Studio", side * 37.6, 25.2, 5.4)
	local p = anchor(base)
	local a, b = Instance.new("Attachment"), Instance.new("Attachment")
	b.Position = v3(0, 95, 0)
	a.Parent, b.Parent = p, p
	local beam = Instance.new("Beam")
	beam.Attachment0, beam.Attachment1 = a, b
	beam.Width0, beam.Width1 = 2.2, 17
	beam.FaceCamera = true
	beam.LightEmission = 0.8
	beam.LightInfluence = 0
	beam.Segments = 1
	beam.Color = ColorSequence.new(if i == 1 then hex("ffd9f3") else hex("e2d0ff"))
	beam.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.68), NumberSequenceKeypoint.new(0.35, 0.84), NumberSequenceKeypoint.new(1, 1) })
	beam.Parent = p
	beams[i] = { part = p, base = base, phase = i * 1.9 }
end

-- Butterflies over the gardens, a flock of birds high above, three balloons round the lobby
type Flyer = { wings: { BasePart }, home: Vector3, seed: number }
local butterflies: { Flyer } = {}
local COLORS = { hex("ffb347"), hex("7fd4ff"), hex("ff8fc7"), hex("fff07a"), hex("b79bff") }
local rng = Random.new(3)
local function wings(name: string, color: Color3, size: number): { BasePart }
	local list = {}
	for i = 1, 2 do
		local model = ModelLib.prop(name, cfn(), {}, nil, size)
		local w = model:FindFirstChildWhichIsA("BasePart") :: BasePart
		w.Color = color
		w.CastShadow = false
		w.PivotOffset = w.CFrame:Inverse() * CFrame.Angles(0, math.pi, 0) -- turns round the shoulder
		w.Parent = folder
		list[i] = w
	end
	return list
end
for i = 1, 14 do
	local ring = Config.ring(({ 32, 45, 58, 302, 315, 328, 112, 247, 70, 290, 100, 260, 22, 338 })[i], rng:NextNumber(74, 86))
	butterflies[i] = { wings = wings("LandButterfly", COLORS[i % 5 + 1], 0.95), home = ring.Position + v3(0, 4, 0), seed = i * 7.3 }
end
type Bird = { wings: { BasePart }, body: Model, seed: number }
local birds: { Bird } = {}
for i = 1, 9 do
	birds[i] = { wings = wings("LandBird", hex("ffffff"), 1.5), body = ModelLib.prop("LandBirdBody", cfn(), {}, folder, 1.5), seed = i }
end
local balloons = {}
for i = 1, 3 do
	balloons[i] = ModelLib.prop("LandBalloon", cfn(), {}, folder, 1.5 + i * 0.25)
end
for _, p in folder:GetDescendants() do
	if p:IsA("BasePart") then
		p.CastShadow = false
	end
end

-- Plants and islands
type Plant = { model: Model, at: CFrame, seed: number, bend: number, far: number }
local plants: { Plant } = {}
local BEND = { Cherry = 0.012, Broad = 0.009, Fir = 0.011, Bush = 0.035, RedBush = 0.035, Flower1 = 0.11, Flower2 = 0.11, Flower3 = 0.11, Flower4 = 0.11 } :: { [string]: number }
for _, model in (lobby:WaitForChild("Garden") :: Instance):GetChildren() do
	local bend = BEND[model.Name]
	if bend and model:IsA("Model") then
		local at = model:GetPivot()
		table.insert(plants, { model = model, at = at, seed = at.X * 0.07 + at.Z * 0.05, bend = bend, far = if bend < 0.03 then 95 else 60 })
	end
end
local islands: { { model: Model, at: CFrame } } = {}
for i, model in (lobby:WaitForChild("Islands") :: Instance):GetChildren() do
	islands[i] = { model = model :: Model, at = (model :: Model):GetPivot() }
end

-- One pair of wings at a place. open: how far they are up
local function flap(w: { BasePart }, at: CFrame, open: number)
	w[1]:PivotTo(at * CFrame.Angles(0, 0, open))
	w[2]:PivotTo(at * CFrame.Angles(0, 0, math.pi - open))
end

local last, slow, blink = 0, 0, 0
local shownLast = true
RunService.Heartbeat:Connect(function()
	local t = os.clock()
	if t - last < 1 / 40 then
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
	if FX.ReduceMotion then
		return
	end
	cup:PivotTo(cupAt * cfn(0, math.sin(t * 1.2) * 0.3, 0))
	coin:PivotTo(coinAt * CFrame.Angles(0, t * 0.7, 0))
	star:PivotTo(starAt * cfn(0, math.sin(t * 1.3) * 0.35, 0) * CFrame.Angles(0, math.sin(t * 0.8) * 0.5, 0))
	if t - blink > 0.45 then
		blink = t
		local first = math.floor(t / 0.45) % 2 == 0
		for i, b in bulbs do
			(b :: BasePart).Color = if (i == 1) == first then WHITE else hex("a8864a")
		end
	end
	for _, b in beams do
		b.part.CFrame = b.base * CFrame.Angles(0.35 + 0.22 * math.sin(t * 0.31 + b.phase), 0, 0.42 * math.sin(t * 0.43 + b.phase * 2))
	end
	for _, f in butterflies do
		if (f.home - eye).Magnitude < 110 then
			local q = t * 0.35 + f.seed
			local function spot(k: number): Vector3
				return f.home + v3(math.sin(k) * 9 + math.sin(k * 2.7) * 2.5, math.sin(k * 1.9) * 1.8 + math.sin(k * 6) * 0.35, math.cos(k * 0.83) * 8 + math.cos(k * 2.1) * 3)
			end
			local here, ahead = spot(q), spot(q + 0.05)
			flap(f.wings, CFrame.lookAt(here, ahead + v3(0, 0.001, 0)), 0.25 + 0.95 * math.abs(math.sin(t * 9 + f.seed)))
		end
	end
	for _, b in birds do
		local a = t * 0.085 + (b.seed - 5) * 0.03
		local row = math.abs(b.seed - 5) * 5
		local r = 150 + 30 * math.sin(t * 0.05) + (b.seed - 5) * 6
		local at = Config.Origin + v3(math.sin(a) * r, 74 + math.sin(t * 0.4 + b.seed) * 2 + row * 0.2, -math.cos(a) * r)
		local cf = CFrame.lookAlong(at, v3(math.cos(a), 0, math.sin(a))) * CFrame.Angles(0, 0, 0.18)
		b.body:PivotTo(cf)
		-- a few beats, then gliding
		local beat = math.clamp(math.sin(t * 0.7 + b.seed * 0.6) * 3, 0, 1)
		flap(b.wings, cf, 0.12 + 0.6 * math.sin(t * 8 + b.seed) * beat)
	end
	for i, b in balloons do
		local a = i * 2.1 + t * 0.006 * (if i == 2 then -1 else 1)
		local r = 330 + i * 25
		b:PivotTo(cfn(Config.Origin + v3(math.sin(a) * r, 78 + i * 16 + math.sin(t * 0.25 + i) * 5, -math.cos(a) * r)) * CFrame.Angles(math.sin(t * 0.4 + i) * 0.03, i + t * 0.03, 0))
	end
	for i, land in islands do
		land.model:PivotTo(land.at * cfn(0, math.sin(t * 0.35 + i * 1.7) * 2.2, 0) * CFrame.Angles(0, math.sin(t * 0.1 + i) * 0.05, 0))
	end
	for _, p in plants do
		local d = (p.at.Position - eye).Magnitude
		if d < p.far then
			local gust = 0.6 + 0.4 * math.sin(t * 0.5 + p.seed * 0.6)
			local x, z = math.sin(t * 1.5 + p.seed) * p.bend * gust, math.cos(t * 1.1 + p.seed * 1.3) * p.bend * gust * 0.7
			p.model:PivotTo(CFrame.new(p.at.Position) * CFrame.Angles(x, 0, z) * p.at.Rotation)
		end
	end
end)
