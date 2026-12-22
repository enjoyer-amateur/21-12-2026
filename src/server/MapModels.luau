--!strict
-- The 3D models of the maps. Built one after another in the background when the server starts, kept in ServerStorage,
-- so players only download the map they play on. Shapes: tools/maps (Python) and tools/models (Sculta).
local ServerStorage = game:GetService("ServerStorage")
local ModelBuilder = require(script.Parent.ModelBuilder)
local MapModels = {}

local pieces: { [string]: { MeshPart } } = {}
local ready = false
MapModels.Pieces = pieces

function MapModels.start()
	task.spawn(function()
		local folder = Instance.new("Folder")
		folder.Name = "MapModels"
		folder.Parent = ServerStorage
		local raw, index = ModelBuilder.read(script.Parent.MapModelData)
		local open, rest = #index.Meshes, os.clock()
		for _, row in index.Meshes do
			if os.clock() - rest > 0.012 then
				task.wait()
				rest = os.clock()
			end
			task.spawn(function()
				local ok, part = pcall(ModelBuilder.piece, raw, row)
				if ok then
					local name, zone = string.match(part.Name, "^(.+)|(%a)$")
					part:SetAttribute("Zone", zone)
					if zone == "G" then
						part.Material = Enum.Material.Neon
						part.CastShadow = false
					elseif string.sub(name :: string, 1, 4) == "Back" then
						part.CastShadow = false
					end
					local list = pieces[name :: string] or {}
					pieces[name :: string] = list
					table.insert(list, part)
					part.Parent = folder
				else
					warn("Map model " .. row[1] .. " could not be built: " .. tostring(part))
				end
				open -= 1
			end)
		end
		while open > 0 do
			task.wait()
		end
		ready = true
		workspace:SetAttribute("MapModels", #folder:GetChildren())
	end)
end

function MapModels.wait()
	while not ready do
		task.wait(0.1)
	end
end

return MapModels
