--!strict
-- The storm behind everything, in the lobby and on every map: thunder that rolls far away, lightning in the fog,
-- meteors that fall and blow up. All of it is background: far away, quieter than shots, it never hits anybody.
-- Only on your own screen. How often: PAUSE. How loud: Loud. The sounds are in Sounds.luau (storm_...).
local Lighting = game:GetService("Lighting")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local SoundService = game:GetService("SoundService")
local TweenService = game:GetService("TweenService")
local Debris = game:GetService("Debris")
local Effects = require(script.Parent:WaitForChild("Effects"))
local Quality = require(script.Parent:WaitForChild("Quality"))
local Sounds = require(script.Parent:WaitForChild("Sounds"))
local FX = require(script.Parent:WaitForChild("UI"):WaitForChild("FX"))
local Shared = ReplicatedStorage:WaitForChild("Shared")
local Config = require(Shared:WaitForChild("Lobby"):WaitForChild("LobbyConfig"))
local MapBuilder = require(Shared:WaitForChild("Maps"):WaitForChild("MapBuilder"))
local player = Players.LocalPlayer
local emitter, fade = Effects.emitter, Effects.fade
local hex, v3, cfn = Color3.fromHex, Vector3.new, CFrame.new
local n, k, range = NumberSequence.new, NumberSequenceKeypoint.new, NumberRange.new

local PAUSE = { lobby = { 5, 10 }, map = { 6, 11 } } -- seconds between two events you see
local FAR = { 7, 15 } -- seconds between two that you only hear
local Loud = { lobby = 1, map = 0.7 } -- on the maps you have to hear shots

local folder = Instance.new("Folder")
folder.Name = "Storm"
folder.Parent = workspace
-- far away: no sharp high tones, a long echo
local group = Instance.new("SoundGroup")
group.Name = "Storm"
local dull = Instance.new("EqualizerSoundEffect")
dull.LowGain, dull.MidGain, dull.HighGain = 2, -3, -11
dull.Parent = group
local echo = Instance.new("ReverbSoundEffect")
echo.DecayTime, echo.Density, echo.Diffusion, echo.DryLevel, echo.WetLevel = 5, 1, 1, 0, -9
echo.Parent = group
group.Parent = SoundService
-- a flash in the sky lights up the whole picture a little
local flash = Instance.new("ColorCorrectionEffect")
flash.Name, flash.TintColor = "Flash", Color3.new(1, 1, 1)
flash.Parent = Lighting

local function between(a: number, b: number): number
	return a + math.random() * (b - a)
end
local function part(at: CFrame, size: Vector3): Part
	local p = Instance.new("Part")
	p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = true, false, false, false, false
	p.Transparency, p.Size, p.CFrame = 1, size, at
	p.Parent = folder
	return p
end
local function glow(power: number, color: Color3, times: { { number } })
	if FX.ReduceMotion then
		return
	end
	flash.TintColor = Color3.new(1, 1, 1):Lerp(color, power * 2)
	task.spawn(function()
		for _, step in times do
			flash.Brightness = power * step[1]
			task.wait(step[2])
		end
		TweenService:Create(flash, TweenInfo.new(0.5, Enum.EasingStyle.Quad), { Brightness = 0, TintColor = Color3.new(1, 1, 1) }):Play()
	end)
end
-- Where it happens: more often where you look. Down to the ground only outside of the place where people are, else high in the air
type Spot = { at: Vector3, ground: boolean, away: number }
local function spot(near: number, far: number): Spot
	local camera = workspace.CurrentCamera
	local eye, look = camera.CFrame.Position, camera.CFrame.LookVector
	local a = math.atan2(look.X, look.Z) + (if math.random() < 0.7 then between(-0.75, 0.75) else between(-math.pi, math.pi))
	local d = between(near, far)
	local x, z = eye.X + math.sin(a) * d, eye.Z + math.cos(a) * d
	local index = player:GetAttribute("Map") :: number?
	local ground, level
	if index then
		local map, o = MapBuilder.Data[index], MapBuilder.origin(index)
		ground = math.abs(x - o.X) > map.Wide / 2 + 25 or math.abs(z - o.Z) > map.Deep / 2 + 25
		level = o.Y + (if map.Sea then map.Water[1][5] else 4)
	else
		ground = (v3(x, 0, z) - v3(Config.Origin.X, 0, Config.Origin.Z)).Magnitude > 225
		level = Config.Origin.Y - 4
	end
	local y = if ground then level + between(0, 8) else level + between(95, 150)
	local at = v3(x, y, z)
	return { at = at, ground = ground, away = (at - eye).Magnitude }
end
local function hear(name: string, at: Vector3, late: number)
	task.delay(late, function()
		Sounds.far(name, at, group)
	end)
end

-- Lightning: a broken line of light from the sky, one or two branches, and the thunder a moment later -----------------------
local function bolt(from: Vector3, to: Vector3, steps: number, width: number, into: { Beam }, branch: boolean)
	local p = part(cfn(from), Vector3.one)
	local last = Instance.new("Attachment")
	last.Parent = p
	local side = (to - from):Cross(Vector3.yAxis)
	side = if side.Magnitude > 1 then side.Unit else workspace.CurrentCamera.CFrame.RightVector
	for i = 1, steps do
		local q = from:Lerp(to, i / steps)
		if i < steps then
			q += (side * between(-1, 1) + v3(between(-0.4, 0.4), 0, between(-0.4, 0.4))) * (to - from).Magnitude / steps * 0.62
		end
		local a = Instance.new("Attachment")
		a.Position = q - from
		a.Parent = p
		local b = Instance.new("Beam")
		b.Attachment0, b.Attachment1 = last, a
		local w = width * (1 - 0.6 * i / steps)
		b.Width0, b.Width1 = w, w * 0.94
		b.FaceCamera, b.Segments, b.LightEmission, b.LightInfluence, b.Brightness = true, 1, 1, 0, 3
		b.Color = ColorSequence.new(hex("f1edff"), hex("bfb0ff"))
		b.Transparency = n(0.05)
		b.Parent = p
		table.insert(into, b)
		if branch and i > 1 and i < steps - 1 and math.random() < 0.34 then
			bolt(q, q + (side * between(-1, 1)).Unit * between(30, 60) - v3(0, between(30, 70), 0), 4, width * 0.45, into, false)
		end
		last = a
	end
	Debris:AddItem(p, 1.4)
end
local function lightning()
	local s = spot(210, 330)
	local foot = v3(s.at.X, s.at.Y - (if s.ground then 0 else 60), s.at.Z)
	local beams: { Beam } = {}
	bolt(foot + v3(between(-50, 50), 260, between(-50, 50)), foot, 11, 3.4, beams, true)
	glow(0.09, hex("cfc4ff"), { { 1, 0.07 }, { 0.15, 0.06 }, { 0.7, 0.08 } })
	local cloud = part(cfn(foot + v3(0, 250, 0)), Vector3.one)
	emitter(cloud, "glow", { Color = ColorSequence.new(hex("cfc4ff"), hex("7a6bd0")), LightEmission = 1, Brightness = 2, Lifetime = range(0.45, 0.7), Speed = range(0), Size = n(150), Transparency = fade(0.72, 0.6) }):Emit(2)
	Debris:AddItem(cloud, 1.5)
	task.spawn(function()
		for _, clear in { 0.05, 0.7, 0.1, 0.45, 0.8, 1 } do
			for _, b in beams do
				b.Transparency = n(clear)
			end
			task.wait(0.055)
		end
	end)
	hear("storm_crack", s.at, math.clamp(s.away / 620, 0.2, 0.6))
	if math.random() < 0.5 then
		hear("storm_roll", s.at, 1.2)
	end
end

-- Meteor --------------------------------------------------------------------------------------------------------------------
local HOT = ColorSequence.new({ ColorSequenceKeypoint.new(0, hex("fff4cf")), ColorSequenceKeypoint.new(0.25, hex("ffc05a")), ColorSequenceKeypoint.new(0.6, hex("ff6f22")), ColorSequenceKeypoint.new(1, hex("8c1f0c")) })
local SMOKE = ColorSequence.new(hex("6a5548"), hex("2b272b"))
local amount = if Quality.Low then 0.5 else 1
local function explode(at: Vector3, s: number, ground: boolean)
	local p = part(cfn(at), Vector3.one * 5 * s)
	emitter(p, "glow", { Color = ColorSequence.new(hex("ffd9a0"), hex("ff7a2a")), LightEmission = 1, Brightness = 2, Lifetime = range(0.5, 0.8), Speed = range(0), Size = n({ k(0, 26 * s), k(0.25, 74 * s), k(1, 50 * s) }), Transparency = fade(0.45, 0.3) }):Emit(2)
	emitter(p, "lick", { Color = HOT, LightEmission = 0.95, Brightness = 2.6, Lifetime = range(0.7, 1.5), Speed = range(14 * s, 58 * s), Drag = 3, Acceleration = v3(0, 9, 0), SpreadAngle = if ground then Vector2.new(85, 85) else Vector2.new(180, 180), Rotation = range(-40, 40), RotSpeed = range(-60, 60), Size = n({ k(0, 7 * s), k(0.3, 19 * s), k(1, 6 * s) }), Transparency = fade(0.05, 0.1), ZOffset = 2 }):Emit(math.ceil(38 * amount))
	emitter(p, "smoke", { Color = SMOKE, LightEmission = 0.05, LightInfluence = 0.5, Lifetime = range(2.6, 4.6), Speed = range(8 * s, 34 * s), Drag = 2.2, Acceleration = v3(1, 4, 0.5), SpreadAngle = if ground then Vector2.new(80, 80) else Vector2.new(180, 180), RotSpeed = range(-25, 25), Size = n({ k(0, 9 * s), k(0.35, 24 * s), k(1, 38 * s) }), Transparency = fade(0.42, 0.9), ZOffset = -2 }):Emit(math.ceil(20 * amount))
	emitter(p, "glow", { Color = ColorSequence.new(hex("ffe2a6"), hex("ff5a1c")), LightEmission = 1, Brightness = 3, Lifetime = range(1.1, 2.4), Speed = range(45 * s, 115 * s), Drag = 1, Acceleration = v3(0, -38, 0), SpreadAngle = if ground then Vector2.new(75, 75) else Vector2.new(180, 180), Orientation = Enum.ParticleOrientation.VelocityParallel, Rotation = range(0), Squash = n(2), Size = n({ k(0, 1.5 * s), k(1, 0) }), Transparency = n(0, 0.3) }):Emit(math.ceil(46 * amount))
	local light = Instance.new("PointLight")
	light.Color, light.Range, light.Brightness, light.Shadows = hex("ff9a4a"), 60, 5, false
	light.Parent = p
	TweenService:Create(light, TweenInfo.new(1.1, Enum.EasingStyle.Quad), { Brightness = 0 }):Play()
	Debris:AddItem(p, 6)
	glow(0.05, hex("ffcf9a"), { { 1, 0.1 }, { 0.6, 0.1 } })
end
type Meteor = { part: Part, from: Vector3, to: Vector3, begin: number, time: number, size: number, ground: boolean, away: number }
local meteors: { Meteor } = {}
local function meteor(small: boolean?)
	local s = spot(150, 300)
	local size = if small then between(0.35, 0.5) else between(0.75, 1.15)
	local turn = math.random() * math.pi * 2
	local from = s.at + v3(math.sin(turn) * between(130, 230), between(210, 290), math.cos(turn) * between(130, 230))
	local p = part(cfn(from), Vector3.one * 3 * size)
	p.Shape, p.Transparency, p.Material, p.Color = Enum.PartType.Ball, 0, Enum.Material.Neon, hex("ffb066")
	emitter(p, "glow", { Enabled = true, Rate = 12, LockedToPart = true, Color = ColorSequence.new(hex("ff9a45")), LightEmission = 1, Brightness = 2, Lifetime = range(0.3, 0.4), Speed = range(0), Size = n(24 * size), Transparency = fade(0.5, 0.6) })
	emitter(p, "lick", { Enabled = true, Rate = 150 * amount, Color = HOT, LightEmission = 0.95, Brightness = 2.6, Lifetime = range(0.35, 0.8), Speed = range(0, 5), SpreadAngle = Vector2.new(180, 180), Rotation = range(0, 360), Size = n({ k(0, 7.5 * size), k(1, 1.5 * size) }), Transparency = fade(0.05, 0.1), ZOffset = 1 })
	emitter(p, "haze", { Enabled = true, Rate = 70 * amount, Color = SMOKE, LightEmission = 0.05, LightInfluence = 0.5, Lifetime = range(1.8, 3), Speed = range(0, 3), SpreadAngle = Vector2.new(180, 180), RotSpeed = range(-15, 15), Drag = 0.4, WindAffectsDrag = true, Size = n({ k(0, 5 * size), k(1, 15 * size) }), Transparency = fade(0.62, 0.8), ZOffset = -1 })
	local time = between(1.9, 2.6)
	table.insert(meteors, { part = p, from = from, to = s.at, begin = os.clock(), time = time, size = size, ground = s.ground, away = s.away })
	hear("storm_fly", s.at, math.max(0, time - 1.5)) -- it is loudest when the meteor comes down
end
local function shower() -- some small ones, one after another
	for _ = 1, if Quality.Low then 2 else math.random(3, 4) do
		meteor(true)
		task.wait(between(0.35, 0.9))
	end
end

RunService.PreRender:Connect(function()
	local t = os.clock()
	for i = #meteors, 1, -1 do
		local m = meteors[i]
		local a = (t - m.begin) / m.time
		if a < 1 then
			m.part.CFrame = cfn(m.from:Lerp(m.to, a ^ 1.15))
		else
			table.remove(meteors, i)
			m.part.CFrame = cfn(m.to)
			m.part.Transparency = 1
			for _, e in m.part:GetChildren() do
				if e:IsA("ParticleEmitter") then
					e.Enabled = false
				end
			end
			Debris:AddItem(m.part, 3.2) -- the trail goes away slowly
			explode(m.to, m.size, m.ground)
			local late = math.clamp(m.away / 700, 0.12, 0.45)
			hear(if m.size < 0.6 then "storm_boom" else "storm_hit", m.to, late)
			if m.ground and m.size > 0.6 then
				hear("storm_rocks", m.to, late + 0.5)
			end
		end
	end
end)

local function mode(): string?
	if player:GetAttribute("Loading") then
		return nil
	end
	return if player:GetAttribute("Map") then "map" else "lobby"
end
local function loud()
	group.Volume = if player:GetAttribute("Map") then Loud.map else Loud.lobby
end
player:GetAttributeChangedSignal("Map"):Connect(loud)
loud()

local kind = 0
task.spawn(function()
	task.wait(6)
	while true do
		local now = mode()
		if now then
			kind += 1
			-- in turn, so it never gets boring: meteor, lightning, meteor, small ones
			local which = kind % 4
			if which == 1 or which == 3 then
				meteor()
			elseif which == 2 then
				lightning()
			else
				task.spawn(shower)
			end
		end
		local pause = PAUSE[now or "lobby"] :: { number }
		task.wait(between(pause[1], pause[2]))
	end
end)
task.spawn(function() -- somewhere behind the horizon
	while true do
		task.wait(between(FAR[1], FAR[2]))
		if mode() then
			local a = math.random() * math.pi * 2
			local at = workspace.CurrentCamera.CFrame.Position + v3(math.sin(a) * 380, 60, math.cos(a) * 380)
			Sounds.far(if math.random() < 0.55 then "storm_roll" else "storm_boom", at, group)
		end
	end
end)
