--!strict
-- Order of the map buttons
local Data = script.Parent.Data
local maps: { any } = {}
for _, name in { "OilRig", "HydroDam", "Airport", "RocketBase", "RailYard", "CargoShip", "FrostValley" } do
	local map = (require :: any)(Data:FindFirstChild(name))
	for _, part in { "Ground", "Shapes" } do -- own files, because one module may not be longer than 200,000 letters
		local more = Data:FindFirstChild(name .. part)
		if more then
			map[part] = (require :: any)(more)
		end
	end
	table.insert(maps, map)
end
return maps
