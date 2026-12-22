--!strict
-- Every map has its own light, air and weather. Only on your own screen, so matches on different maps don't disturb each other.
local Lighting = game:GetService("Lighting")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Effects = require(script.Parent:WaitForChild("Effects"))
local MapBuilder = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("Maps"):WaitForChild("MapBuilder"))
local player = Players.LocalPlayer
local hex, rgb = Color3.fromHex, Color3.fromRGB
local emitter, fade = Effects.emitter, Effects.fade

type Mood = { light: { [string]: any }, air: { [string]: any }, colour: { [string]: any }, sun: number?, bloom: number?, weather: string? }
local Moods: { [string]: Mood } = {
	["Oil Rig"] = { -- evening at sea
		light = { ClockTime = 17.1, GeographicLatitude = 18, Brightness = 2.3, Ambient = rgb(98, 88, 104), OutdoorAmbient = rgb(132, 122, 142), ColorShift_Top = rgb(70, 38, 6) },
		air = { Density = 0.3, Offset = 0.15, Color = rgb(244, 196, 150), Decay = rgb(120, 104, 150), Glare = 0.35, Haze = 1.5 },
		colour = { TintColor = rgb(255, 242, 226), Saturation = 0.1, Contrast = 0.06 }, sun = 0.07 },
	["Hydro Dam"] = { -- clear morning, mist over the river
		light = { ClockTime = 9.3, GeographicLatitude = 30, Brightness = 2.4, Ambient = rgb(92, 102, 118), OutdoorAmbient = rgb(128, 142, 158), ColorShift_Top = rgb(30, 24, 8) },
		air = { Density = 0.31, Offset = 0.1, Color = rgb(202, 224, 236), Decay = rgb(110, 146, 170), Glare = 0.1, Haze = 1.2 },
		colour = { TintColor = rgb(250, 255, 252), Saturation = 0.1, Contrast = 0.05 }, weather = "mist" },
	["Airport"] = { -- golden hour, the lamps are on
		light = { ClockTime = 17.35, GeographicLatitude = 34, Brightness = 2.1, Ambient = rgb(96, 92, 112), OutdoorAmbient = rgb(128, 122, 142), ColorShift_Top = rgb(62, 36, 8) },
		air = { Density = 0.29, Offset = 0.2, Color = rgb(250, 210, 168), Decay = rgb(130, 116, 160), Glare = 0.3, Haze = 1.7 },
		colour = { TintColor = rgb(255, 245, 232), Saturation = 0.06, Contrast = 0.06 }, sun = 0.06 },
	["Rocket Base"] = { -- hot desert afternoon
		light = { ClockTime = 15.2, GeographicLatitude = 22, Brightness = 2.6, Ambient = rgb(112, 98, 92), OutdoorAmbient = rgb(146, 132, 124), ColorShift_Top = rgb(44, 28, 4) },
		air = { Density = 0.3, Offset = 0.1, Color = rgb(242, 214, 176), Decay = rgb(190, 142, 104), Glare = 0.2, Haze = 1.6 },
		colour = { TintColor = rgb(255, 248, 236), Saturation = 0.05, Contrast = 0.06 }, sun = 0.04, weather = "dust" },
	["Rail Yard"] = { -- grey day in the city
		light = { ClockTime = 11.2, GeographicLatitude = 48, Brightness = 1.55, Ambient = rgb(102, 106, 114), OutdoorAmbient = rgb(140, 146, 154), ColorShift_Top = rgb(6, 8, 12) },
		air = { Density = 0.36, Offset = 0.25, Color = rgb(196, 204, 210), Decay = rgb(132, 144, 156), Glare = 0, Haze = 2.3 },
		colour = { TintColor = rgb(246, 250, 255), Saturation = -0.04, Contrast = 0.07 }, weather = "mist" },
	["Cargo Ship"] = { -- bright day on the ocean
		light = { ClockTime = 13.4, GeographicLatitude = 26, Brightness = 2.6, Ambient = rgb(90, 100, 122), OutdoorAmbient = rgb(126, 140, 166), ColorShift_Top = rgb(24, 20, 6) },
		air = { Density = 0.26, Offset = 0.1, Color = rgb(196, 224, 246), Decay = rgb(96, 148, 200), Glare = 0.15, Haze = 1 },
		colour = { TintColor = rgb(252, 254, 255), Saturation = 0.12, Contrast = 0.06 }, sun = 0.04 },
	["Frost Valley"] = { -- cold blue afternoon, snow falls, warm windows. Darker than you think, because everything is white
		light = { ClockTime = 16.4, GeographicLatitude = 42, Brightness = 1.7, Ambient = rgb(84, 96, 122), OutdoorAmbient = rgb(108, 124, 154), ColorShift_Top = rgb(26, 14, 2) },
		air = { Density = 0.33, Offset = 0.15, Color = rgb(196, 212, 236), Decay = rgb(116, 136, 178), Glare = 0.1, Haze = 1.8 },
		colour = { TintColor = rgb(240, 246, 255), Saturation = 0.04, Contrast = 0.08 }, weather = "snow" },
}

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
local function lobbyLook() -- taken when the first match starts, then the server is surely ready
	air = Lighting:WaitForChild("Atmosphere") :: Atmosphere
	colour = Lighting:WaitForChild("Colours") :: ColorCorrectionEffect
	rays = Lighting:FindFirstChildOfClass("SunRaysEffect")
	keep(Lighting, { "ClockTime", "GeographicLatitude", "Brightness", "Ambient", "OutdoorAmbient", "ColorShift_Top" })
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
local FIRE = ColorSequence.new({ ColorSequenceKeypoint.new(0, hex("fff1b8")), ColorSequenceKeypoint.new(0.35, hex("ffa53a")), ColorSequenceKeypoint.new(1, hex("d8431c")) })
local function spot(position: Vector3, size: Vector3): Part
	local p = Instance.new("Part")
	p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = true, false, false, false, false
	p.Transparency, p.Size, p.Position = 1, size, position
	p.Parent = folder
	return p
end
local Fixed: { [string]: (Vector3, number) -> () } = {
	flare = function(at, s)
		local p = spot(at, Vector3.new(1.5, 1, 1.5) * s)
		emitter(p, "lick", { Enabled = true, Rate = 34, Color = FIRE, LightEmission = 0.85, Brightness = 2, Lifetime = NumberRange.new(0.7, 1.2), Speed = NumberRange.new(8, 14), SpreadAngle = Vector2.new(12, 12), Acceleration = Vector3.new(5, 6, 0), Rotation = NumberRange.new(-30, 30), Size = n({ k(0, 2.4 * s), k(0.4, 4 * s), k(1, 1 * s) }), Transparency = fade(0.1, 0.4) })
		emitter(p, "smoke", { Enabled = true, Rate = 7, Color = ColorSequence.new(hex("5a5350"), hex("8a8482")), LightEmission = 0, LightInfluence = 0.8, Lifetime = NumberRange.new(4, 6), Speed = NumberRange.new(8, 12), Acceleration = Vector3.new(5, 3, 0), Size = n(3, 10), Transparency = fade(0.72) })
	end,
	steam = function(at, s)
		local p = spot(at, Vector3.new(10, 1, 10))
		emitter(p, "smoke", { Enabled = true, Rate = 9, Color = ColorSequence.new(hex("f4f6f8"), hex("d8dde2")), LightEmission = 0.1, LightInfluence = 0.8, Lifetime = NumberRange.new(3, 5), Speed = NumberRange.new(2, 5), SpreadAngle = Vector2.new(70, 70), Drag = 0.6, Size = n(2 * s, 4.4 * s), Transparency = fade(0.66) })
	end,
	chimney = function(at, s)
		local p = spot(at, Vector3.new(1.4, 0.4, 1.4))
		emitter(p, "smoke", { Enabled = true, Rate = 5, Color = ColorSequence.new(hex("cfd6de"), hex("eef2f6")), LightEmission = 0, LightInfluence = 0.9, Lifetime = NumberRange.new(4, 6), Speed = NumberRange.new(3, 5), SpreadAngle = Vector2.new(8, 8), Acceleration = Vector3.new(1.4, 0.4, 0.6), Size = n(1.4 * s, 6 * s), Transparency = fade(0.62) })
	end,
	campfire = function(at, s)
		local p = spot(at + Vector3.new(0, 0.6, 0), Vector3.new(1.6, 0.4, 1.6))
		emitter(p, "lick", { Enabled = true, Rate = 26, Color = FIRE, LightEmission = 0.85, Brightness = 1.8, Lifetime = NumberRange.new(0.4, 0.8), Speed = NumberRange.new(2, 4.5), SpreadAngle = Vector2.new(14, 14), Rotation = NumberRange.new(-30, 30), Size = n({ k(0, 1.3), k(0.4, 2.2), k(1, 0.5) }), Transparency = fade(0.1, 0.4) })
		emitter(p, "glow", { Enabled = true, Rate = 8, Color = ColorSequence.new(hex("ffb24a")), LightEmission = 1, Lifetime = NumberRange.new(1, 2), Speed = NumberRange.new(3, 6), SpreadAngle = Vector2.new(25, 25), Size = n(0.16, 0), Transparency = fade(0.1) })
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
		emitter(p, "smoke", { Enabled = true, Rate = if dusty then 9 else 6, Color = ColorSequence.new(if dusty then hex("dcb888") else hex("dfe6ea")), LightEmission = 0, LightInfluence = 0.9, Lifetime = NumberRange.new(6, 9), Speed = NumberRange.new(2, 5), SpreadAngle = Vector2.new(180, 180), Acceleration = if dusty then Vector3.new(1.5, 0.1, 0.4) else Vector3.zero, Size = n(6, 10), Transparency = fade(if dusty then 0.86 else 0.88) })
		cloud = p
	end
end
RunService.Heartbeat:Connect(function()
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
	cloud = nil
	for thing, values in home do
		apply(thing, values)
	end
	local map = index and MapBuilder.Data[index]
	local mood = map and Moods[map.Name]
	if not map or not mood or not index then
		return
	end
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
	weather(mood.weather)
end
player:GetAttributeChangedSignal("Map"):Connect(change)
change()
