--!strict
-- Sky and light of the lobby THE ARCHIVE: violet night. The night sky itself is a painted dome (client/LobbyLife), the sky box
-- behind it gives the reflections on the floor: "FREE Purple Sky - Vibe Sky", Creator Store 96304497296074.
-- The maps have their own light and the day sky (client/Mood): "Anime Skybox Cloud Sun Moon Stars Landscape", 110030232333507.
local Lighting = game:GetService("Lighting")
local Atmosphere = {}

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

function Atmosphere.apply()
	Lighting.ClockTime = 14.2 -- the "moon" stands high, so the towers get a bright and a dark side
	Lighting.GeographicLatitude = 28
	Lighting.Brightness = 1
	Lighting.Ambient = Color3.fromRGB(84, 76, 116)
	Lighting.OutdoorAmbient = Color3.fromRGB(104, 94, 146)
	Lighting.ColorShift_Top = Color3.fromRGB(26, 14, 70)
	Lighting.EnvironmentDiffuseScale = 0.35
	Lighting.EnvironmentSpecularScale = 0.85
	Lighting.ExposureCompensation = 0
	Lighting.ShadowSoftness = 0.35
	Lighting.GlobalShadows = true
	local sky: { [string]: any } = { Name = "Sky", SunAngularSize = 0, MoonAngularSize = 0, StarCount = 0, CelestialBodiesShown = false }
	for side, id in Sides do
		sky["Skybox" .. side] = "rbxassetid://" .. string.format("%d", id)
	end
	effect("Sky", sky)
	effect("Atmosphere", { Density = 0.09, Offset = 0, Color = Color3.fromRGB(128, 98, 190), Decay = Color3.fromRGB(70, 48, 130), Glare = 0, Haze = 0 })
	effect("BloomEffect", { Intensity = 0.5, Size = 22, Threshold = 1.25 })
	effect("ColorCorrectionEffect", { Name = "Colours", Saturation = 0.1, Contrast = 0.1, TintColor = Color3.fromRGB(246, 240, 255) })
	effect("SunRaysEffect", { Intensity = 0, Spread = 0.6 })
end

return Atmosphere
