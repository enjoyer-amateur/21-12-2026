--!strict
-- Local test state, so the windows feel alive. The server will own all of this later.
local Catalog = require(script.Parent.Catalog)
local State = { Coins = 12450, Gems = 240, Owned = {} :: { [string]: boolean }, Equipped = { Rifles = "classic", Bullets = "round", Players = "none", Auras = "none" } :: { [string]: string } }
local changed = Instance.new("BindableEvent")
State.Changed = changed.Event

for _, kind in { "Rifles", "Bullets", "Players", "Auras" } do
	for _, item in (Catalog :: any)[kind] do
		item.kind = kind -- some ids are used twice (dragon is a rifle and an outfit)
		if item.price == 0 then
			State.Owned[kind .. item.id] = true
		end
	end
end
State.Owned.Riflesviper = true
State.Owned.Bulletshollow = true

local Test = require(game:GetService("ReplicatedStorage"):WaitForChild("Shared"):WaitForChild("Test"))
if Test.On then -- testing: everybody has everything
	for _, kind in { "Rifles", "Bullets", "Players", "Auras" } do
		for _, item in (Catalog :: any)[kind] do
			State.Owned[kind .. item.id] = true
		end
	end
end

function State.has(item: any): boolean
	return State.Owned[item.kind .. item.id] == true
end

function State.fire()
	changed:Fire()
end

function State.buy(item: any): boolean
	local gems = item.gems ~= nil
	local cost = item.gems or item.price
	if (if gems then State.Gems else State.Coins) < cost then
		return false
	end
	if gems then
		State.Gems -= cost
	else
		State.Coins -= cost
	end
	State.Owned[item.kind .. item.id] = true
	changed:Fire()
	return true
end

-- Crates you bought and have not opened yet
State.Crates = {} :: { [string]: number }
function State.crates(id: string): number
	return State.Crates[id] or 0
end
function State.addCrate(id: string, count: number)
	State.Crates[id] = math.max(0, State.crates(id) + count)
	changed:Fire()
end

function State.add(coins: number?, gems: number?)
	State.Coins += coins or 0
	State.Gems += gems or 0
	changed:Fire()
end

-- Special sets bought for Robux: the server knows them from the game passes
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local MarketplaceService = game:GetService("MarketplaceService")
local RunService = game:GetService("RunService")
local Offers = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("Offers"))
State.Offers = Offers
function State.unlock(set: string)
	for _, kind in { "Rifles", "Bullets", "Players", "Auras" } do
		State.Owned[kind .. set] = true
	end
	changed:Fire()
end
local me = Players.LocalPlayer
for _, offer in Offers do
	local name = "Set_" .. offer.id
	local function look()
		if me:GetAttribute(name) then
			State.unlock(offer.id)
		end
	end
	me:GetAttributeChangedSignal(name):Connect(look)
	look()
end
-- "bought": it's yours already, "asked": Roblox shows its window, "test": unlocked in Studio, "soon": no pass number yet
function State.buySet(set: string): string
	for _, offer in Offers do
		if offer.id == set then
			if State.Owned["Rifles" .. set] then
				return "bought"
			elseif offer.pass > 0 then
				MarketplaceService:PromptGamePassPurchase(me, offer.pass)
				return "asked"
			elseif RunService:IsStudio() then
				State.unlock(set)
				return "test"
			end
		end
	end
	return "soon"
end
function State.wearSet(set: string)
	for _, kind in { "Rifles", "Bullets", "Players", "Auras" } do
		State.Equipped[kind] = set
	end
	changed:Fire()
end

return State
