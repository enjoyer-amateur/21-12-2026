--!strict
-- Who owns which special set. Roblox keeps the game passes, so nothing can get lost.
local MarketplaceService = game:GetService("MarketplaceService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Offers = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("Offers"))

local function check(player: Player)
	for _, offer in Offers do
		if offer.pass > 0 then
			for _ = 1, 3 do -- Roblox sometimes doesn't answer the first time
				local ok, owns = pcall(MarketplaceService.UserOwnsGamePassAsync, MarketplaceService, player.UserId, offer.pass)
				if ok then
					if owns then
						player:SetAttribute("Set_" .. offer.id, true)
					end
					break
				end
				task.wait(2)
			end
		end
	end
end
Players.PlayerAdded:Connect(check)
for _, player in Players:GetPlayers() do
	task.spawn(check, player)
end
MarketplaceService.PromptGamePassPurchaseFinished:Connect(function(player, pass, bought)
	for _, offer in Offers do
		if bought and offer.pass == pass then
			player:SetAttribute("Set_" .. offer.id, true)
		end
	end
end)
