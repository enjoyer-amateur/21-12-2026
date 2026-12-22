--!strict
-- Local test state, so the windows feel alive. The server will own all of this later.
local Catalog = require(script.Parent.Catalog)
local State = { Coins = 12450, Gems = 240, Owned = {} :: { [string]: boolean }, Equipped = { Rifles = "classic", Bullets = "round", Players = "recruit" } :: { [string]: string } }
local changed = Instance.new("BindableEvent")
State.Changed = changed.Event

for _, kind in { "Rifles", "Bullets", "Players" } do
	for _, item in (Catalog :: any)[kind] do
		if item.price == 0 then
			State.Owned[item.id] = true
		end
	end
end
State.Owned.viper = true
State.Owned.pencil = true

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
	State.Owned[item.id] = true
	changed:Fire()
	return true
end

function State.add(coins: number?, gems: number?)
	State.Coins += coins or 0
	State.Gems += gems or 0
	changed:Fire()
end

return State
