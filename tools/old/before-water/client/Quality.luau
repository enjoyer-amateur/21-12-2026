--!strict
-- How much the lobby may cost. Phones and weak computers get fewer particles, lights and figures.
local UserInputService = game:GetService("UserInputService")
local Quality = {}

local touch = UserInputService.PreferredInput == Enum.PreferredInput.Touch
local level = 10 -- what the player chose in the Roblox menu: 1 to 10, automatic counts as 10
pcall(function()
	local chosen = (UserSettings():GetService("UserGameSettings") :: any).SavedQualityLevel.Value
	if chosen > 0 then
		level = chosen
	end
end)
Quality.Low = touch or level <= 4 or workspace:GetAttribute("LowQuality") == true -- the attribute is only for testing
Quality.Particles = if Quality.Low then 0.45 else 1 -- part of the normal number
Quality.Lights = if Quality.Low then 3 else 9 -- real lights at the same time, always the nearest
Quality.Far = if Quality.Low then 0.62 else 1 -- how far away effects and figures are still shown

-- Thins out what an effect sends
function Quality.thin(where: Instance)
	if Quality.Particles < 1 then
		for _, e in where:GetDescendants() do
			if e:IsA("ParticleEmitter") and not e.LockedToPart then
				e.Rate = math.max(e.Rate * Quality.Particles, math.min(e.Rate, 1))
			end
		end
	end
end
return Quality
