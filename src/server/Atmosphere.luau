--!strict
-- Sky and light for the whole game: anime clouds, soft sun, no white-out.
-- Sky: "Anime Skybox Cloud Sun Moon Stars Landscape", Creator Store 110030232333507.
local Lighting = game:GetService("Lighting")
local Atmosphere = {}

local Sides = { Bk = 6778646360, Dn = 6778658683, Ft = 6778648039, Lf = 6778649136, Rt = 6778650519, Up = 6778658364 }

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
	Lighting.ClockTime = 14.2
	Lighting.GeographicLatitude = 28
	Lighting.Brightness = 2.5
	Lighting.Ambient = Color3.fromRGB(92, 98, 122)
	Lighting.OutdoorAmbient = Color3.fromRGB(126, 136, 164)
	Lighting.ColorShift_Top = Color3.fromRGB(28, 20, 6)
	Lighting.EnvironmentDiffuseScale = 0.5
	Lighting.EnvironmentSpecularScale = 0.4
	Lighting.ExposureCompensation = 0
	Lighting.ShadowSoftness = 0.25
	Lighting.GlobalShadows = true
	local sky: { [string]: any } = { Name = "AnimeSky", SunAngularSize = 12, MoonAngularSize = 9, StarCount = 1500, CelestialBodiesShown = true }
	for side, id in Sides do
		sky["Skybox" .. side] = "rbxassetid://" .. string.format("%d", id)
	end
	effect("Sky", sky)
	effect("Atmosphere", { Density = 0.22, Offset = 0.1, Color = Color3.fromRGB(196, 222, 250), Decay = Color3.fromRGB(110, 150, 210), Glare = 0.1, Haze = 0.6 })
	effect("BloomEffect", { Intensity = 0.35, Size = 18, Threshold = 1.7 })
	effect("ColorCorrectionEffect", { Name = "Colours", Saturation = 0.08, Contrast = 0.05, TintColor = Color3.fromRGB(255, 251, 244) })
	effect("SunRaysEffect", { Intensity = 0.03, Spread = 0.6 })
end

return Atmosphere
