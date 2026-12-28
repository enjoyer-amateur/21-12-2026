--!strict
-- The 3D models of the maps. Built one after another in the background when the server starts, kept in ServerStorage,
-- so players only download the map they play on. Shapes: tools/maps (Python) and tools/models (Sculta).
local ServerStorage = game:GetService("ServerStorage")
local ModelBuilder = require(script.Parent.ModelBuilder)
local MapModels = {}

-- Real surfaces. The letter behind the name of a piece says what it is made of, its colours are inside the model.
local M = Enum.Material
local SURFACE: { [string]: Enum.Material } = {
	K = M.Rock, S = M.Snow, D = M.Sand, N = M.Grass, O = M.LeafyGrass, B = M.Brick, T = M.ClayRoofTiles, H = M.RoofShingles,
	W = M.Wood, C = M.Concrete, A = M.Asphalt, X = M.CorrodedMetal, V = M.Glass,
	M = M.Metal, F = M.Fabric, L = M.Plaster, Q = M.DiamondPlate, Y = M.Metal, I = M.Ice, E = M.Ground, U = M.Cobblestone,
}
-- Painted walls of the halls: by the colour at the end of their name
local WALLS = { brick = M.Brick, wood = M.WoodPlanks, white = M.Plaster, light = M.Plaster, concrete = M.Concrete, metal = M.Metal } :: { [string]: Enum.Material }
local function surface(part: MeshPart, name: string, zone: string)
	if zone == "G" then
		part.Material = M.Neon
	elseif zone == "P" then
		local wall = string.match(name, "^Hall[%dx]+%u+(%l+)")
		part.Material = if wall and WALLS[wall] then WALLS[wall] elseif string.sub(name, 1, 5) == "House" then M.Plaster else M.SmoothPlastic
	elseif SURFACE[zone] then
		part.Material = SURFACE[zone]
	end
	if zone ~= "V" and string.sub(name, 1, 4) ~= "Back" and string.sub(name, 1, 4) ~= "Mesh" then
		part.DoubleSided = true -- thin plates, frames and roofs: nobody looks through them from behind
	end
	if zone == "V" then
		part.Reflectance = 0.15
	elseif zone == "N" and (name == "SnowFir" or name == "DryBush" or name == "Cactus" or string.find(name, "^Soft") ~= nil) then
		part.Material = M.LeafyGrass
		part.DoubleSided = true -- branches are thin, you see them from below too
	end
end

-- Nature and houses are solid with their exact shape, everything else has its own list of blocks (map data "Shapes").
-- The landscape is cut into tiles, the ones with a number under 900 are close enough to fly into.
local function solid(name: string, zone: string, tile: number): boolean
	if string.sub(name, 1, 4) == "Back" then
		return tile > 0 and tile < 900
	elseif string.sub(name, 1, 4) == "Mesh" then -- version 6: this start of the name means "its own exact shape"
		return zone ~= "G" and zone ~= "V"
	elseif string.sub(name, 1, 4) == "Soft" then
		return false
	elseif string.find(name, "^House%u") then
		return zone ~= "V" and zone ~= "R" and zone ~= "G"
	elseif name == "HillW" or name == "HillR" then
		return zone == "K"
	end
	return string.find(name, "^Rock") ~= nil or string.find(name, "^Cliff") ~= nil or string.find(name, "^Bank%d") ~= nil or string.find(name, "^Pebbles") ~= nil or name == "Cactus"
end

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
				local name, zone, tile = string.match(row[1], "^(.+)|(%a)(%d*)$")
				local hard = solid(name :: string, zone :: string, tonumber(tile) or 0)
				local ok, part = pcall(ModelBuilder.piece, raw, row, hard)
				if ok then
					part:SetAttribute("Solid", if hard then true else nil)
					part:SetAttribute("Zone", zone)
					surface(part, name :: string, zone :: string)
					if zone == "G" then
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
