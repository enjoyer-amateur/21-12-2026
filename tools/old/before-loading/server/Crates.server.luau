--!strict
-- Opens crates: the server decides what is inside, the client only plays the show.
-- NOT YET: coins, gems and what you own are still kept on the client (UI/State), so the price can't be checked here.
-- When the wallet moves to the server, take the price and save the prize in open().
local Players = game:GetService("Players")
local PolicyService = game:GetService("PolicyService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local Crates = require(Shared:WaitForChild("Crates"))
local Test = require(Shared:WaitForChild("Test"))

local random = Random.new()
local last: { [Player]: number } = {}

local remote = Instance.new("RemoteFunction")
remote.Name = "OpenCrate"
remote.OnServerInvoke = function(player: Player, id: any)
	local crate = if typeof(id) == "string" then Crates.byId[id] else nil
	local now = workspace:GetServerTimeNow()
	if not crate or player:GetAttribute("Map") or now - (last[player] or 0) < 3 then
		return nil, "busy"
	end
	if crate.wait then
		if now < ((player:GetAttribute("FreeCrate") or 0) :: number) then
			return nil, "wait"
		end
	elseif player:GetAttribute("NoCrates") and not Test.On then
		return nil, "region"
	end
	last[player] = now
	if crate.wait then
		player:SetAttribute("FreeCrate", now + (if Test.On then 3 else crate.wait))
	end
	local item = Crates.roll(crate, random)
	return { kind = item.kind, id = item.id, name = item.name, rarity = item.rarity, coins = item.coins }
end
remote.Parent = ReplicatedStorage

-- In some countries crates that cost something (coins can be bought with Robux) are not allowed
local function policy(player: Player)
	local ok, info = pcall(PolicyService.GetPolicyInfoForPlayerAsync, PolicyService, player)
	player:SetAttribute("NoCrates", if ok and not info.ArePaidRandomItemsRestricted then nil else true)
end
Players.PlayerAdded:Connect(policy)
for _, player in Players:GetPlayers() do
	task.spawn(policy, player)
end
Players.PlayerRemoving:Connect(function(player)
	last[player] = nil
end)
