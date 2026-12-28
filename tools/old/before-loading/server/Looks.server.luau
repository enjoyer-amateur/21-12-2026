--!strict
-- What a player wears, so everyone sees it. The clients draw it (client/Looks.client.luau).
-- TEST: only the Robux sets are checked, because buying still happens on the client.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Skins = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("Skins")) :: any

local Test = require(ReplicatedStorage.Shared:WaitForChild("Test"))
-- the special sets are checked already, they cost Robux
local function allowed(player: Player, id: string): boolean
	return not table.find(Skins.Sets, id) or player:GetAttribute("Set_" .. id) == true or Test.On
end

local remote = Instance.new("RemoteEvent")
remote.Name = "SetLook"
remote.Parent = ReplicatedStorage

local last: { [Player]: number } = {}
remote.OnServerEvent:Connect(function(player, outfit: unknown, aura: unknown, rifle: unknown, bullet: unknown)
	local now = os.clock()
	if now - (last[player] or 0) < 0.15 then
		return
	end
	last[player] = now
	if typeof(outfit) == "string" and (outfit == "none" or Skins.Players[outfit] and allowed(player, outfit)) then
		player:SetAttribute("Outfit", outfit)
	end
	if typeof(aura) == "string" and (aura == "none" or Skins.Auras[aura] and allowed(player, aura)) then
		player:SetAttribute("Aura", aura)
	end
	if typeof(rifle) == "string" and Skins.Rifles[rifle] and allowed(player, rifle) then
		player:SetAttribute("Rifle", rifle)
	end
	if typeof(bullet) == "string" and Skins.Bullets[bullet] and allowed(player, bullet) then
		player:SetAttribute("Bullet", bullet)
	end
end)
Players.PlayerRemoving:Connect(function(player)
	last[player] = nil
end)
