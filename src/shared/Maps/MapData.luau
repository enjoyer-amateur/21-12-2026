--!strict
-- Order of the map buttons
local Data = script.Parent.Data
-- Ground and shapes are only for the server, it builds the maps. So nobody has to download them.
local Big = if game:GetService("RunService"):IsServer() then game:GetService("ServerScriptService"):WaitForChild("Server"):WaitForChild("MapGround") else nil
local maps: { any } = {}
for _, name in { "OilRig", "HydroDam", "Airport", "RocketBase", "RailYard", "CargoShip", "FrostValley" } do
	local map = (require :: any)(Data:FindFirstChild(name))
	for _, part in { "Ground", "Shapes" } do -- own files, because one module may not be longer than 200,000 letters
		local more = Big and Big:FindFirstChild(name .. part)
		if more then
			map[part] = (require :: any)(more)
		end
	end
	table.insert(maps, map)
end
return maps
