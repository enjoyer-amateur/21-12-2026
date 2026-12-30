-- For the command bar of Studio (not while playing): puts the store textures of the maps into MaterialService. Then save the place.
local Looks = require(game.ServerScriptService.Server.MapLooks:Clone())
local shelf = game:GetService("MaterialService")
local function picture(id) return if id == 0 then "" else "rbxassetid://" .. string.format("%d", id) end
for name, m in Looks.Materials do
	local new = shelf:FindFirstChild(name) or Instance.new("MaterialVariant")
	new.Name = name
	new.BaseMaterial = Enum.Material[m[1]]
	new.StudsPerTile = m[2]
	new.ColorMap, new.NormalMap, new.RoughnessMap = picture(m[3]), picture(m[4]), picture(m[5])
	new.Parent = shelf
end
