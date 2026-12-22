--!strict
-- Order of the map buttons
local Data = script.Parent.Data
local maps: { any } = {}
for _, name in { "OilRig", "HydroDam", "Airport", "RocketBase", "RailYard", "CargoShip", "FrostValley" } do
	table.insert(maps, (require :: any)(Data:FindFirstChild(name)))
end
return maps
