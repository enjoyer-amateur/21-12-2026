--!strict
-- Light and fog of the lobby THE ARCHIVE: dark, cold, thick fog, abandoned.
-- The fog is the plain fog of Lighting (from FogStart to FogEnd, exactly in FogColor). It only works while no Atmosphere is there,
-- so the Atmosphere of the maps waits in ReplicatedStorage.MapAir and client/Mood brings it out for a match.
-- Too dark or too bright? Change LIGHT. Thicker or thinner? Change SIGHT.
local Lighting = game:GetService("Lighting")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Atmosphere = {}

local LIGHT = 1 -- 1 = as made, 1.3 = brighter, 0.8 = darker
local SIGHT = 400 -- how many studs you can see, behind that is only fog

-- the sky box is hidden by the fog, it only gives the reflections: "FREE Purple Sky - Vibe Sky", Creator Store 96304497296074
local Sides = { Bk = 133193706995488, Dn = 83966097550164, Ft = 106378194840511, Lf = 76154780231925, Rt = 83296351807542, Up = 123937688790613 }

local function effect(class: string, props: { [string]: any })
	for _, old in Lighting:GetChildren() do
		if old:IsA(class) then
			old:Destroy()
		end
	end
	local new = Instance.new(class) :: any
	for name, value in props do
		new[name] = value
	end
	new.Parent = Lighting
end
local function lit(r: number, g: number, b: number): Color3
	return Color3.fromRGB(math.min(r * LIGHT, 255), math.min(g * LIGHT, 255), math.min(b * LIGHT, 255))
end

function Atmosphere.apply()
	Lighting.ClockTime = 14.2 -- the "moon" stands high, so the towers get a bright and a dark side
	Lighting.GeographicLatitude = 28
	Lighting.Brightness = 0.95 * LIGHT
	Lighting.Ambient = lit(70, 67, 84)
	Lighting.OutdoorAmbient = lit(80, 77, 98)
	Lighting.ColorShift_Top = Color3.fromRGB(4, 6, 20)
	Lighting.EnvironmentDiffuseScale = 0.15
	Lighting.EnvironmentSpecularScale = 0.3
	Lighting.ExposureCompensation = 0
	Lighting.ShadowSoftness = 0.6
	Lighting.GlobalShadows = true
	Lighting.FogColor = lit(62, 59, 74)
	Lighting.FogStart = 6
	Lighting.FogEnd = SIGHT
	local sky: { [string]: any } = { Name = "Sky", SunAngularSize = 0, MoonAngularSize = 0, StarCount = 0, CelestialBodiesShown = false }
	for side, id in Sides do
		sky["Skybox" .. side] = "rbxassetid://" .. string.format("%d", id)
	end
	effect("Sky", sky)
	for _, old in Lighting:GetChildren() do
		if old:IsA("Atmosphere") then
			old:Destroy()
		end
	end
	local air = Instance.new("Atmosphere")
	air.Name = "MapAir"
	air.Parent = ReplicatedStorage
	effect("BloomEffect", { Intensity = 0.3, Size = 28, Threshold = 1.35 })
	effect("ColorCorrectionEffect", { Name = "Colours", Saturation = -0.1, Contrast = 0.08, TintColor = Color3.fromRGB(246, 245, 255) })
	effect("SunRaysEffect", { Intensity = 0, Spread = 0.6 })
end

return Atmosphere
