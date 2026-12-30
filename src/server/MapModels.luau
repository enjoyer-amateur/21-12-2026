--!strict
-- The 3D models of the maps. Built when a map is needed, then kept in ServerStorage,
-- so players only download the map they play on. Shapes: tools/maps (Python) and tools/models (Sculta).
local ServerStorage = game:GetService("ServerStorage")
local MapBuilder = require(game:GetService("ReplicatedStorage"):WaitForChild("Shared").Maps.MapBuilder)
local MapLooks = require(script.Parent.MapLooks)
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
-- "Mesh..." things are closed bodies (rocks) and need no second side, except these
local THIN: { [string]: boolean } = { MeshFvPortalW = true, MeshFvPortalE = true, MeshCsHull = true, MeshDerailed = true, MeshTurnPit = true }
local function surface(part: MeshPart, name: string, zone: string, look: string?)
	if zone == "G" then
		part.Material = M.Neon
	elseif zone == "P" then
		local wall = string.match(name, "^Hall[%dx]+%u+(%l+)")
		part.Material = if wall and WALLS[wall] then WALLS[wall] elseif string.sub(name, 1, 5) == "House" then M.Plaster else M.SmoothPlastic
	elseif SURFACE[zone] then
		part.Material = SURFACE[zone]
	end
	MapLooks.wear(part, look) -- a real texture from the store over all of that
	if zone ~= "V" and (THIN[name] or string.sub(name, 1, 4) ~= "Back" and string.sub(name, 1, 4) ~= "Mesh") then
		part.DoubleSided = true -- thin plates, frames and roofs: nobody looks through them from behind
	end
	if zone == "P" and (string.find(name, "^SoftCar[AB]") or name == "SoftVan" or name == "SoftPickup") then
		part.Reflectance = 0.07 -- car paint shines
	end
	if zone == "V" then
		part.Reflectance = 0.15
	elseif zone == "N" and (name == "SnowFir" or name == "DryBush" or name == "Cactus" or string.find(name, "^Soft") ~= nil) then
		if not look then
			part.Material = M.LeafyGrass
		end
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
MapModels.Pieces = pieces

-- Only the models of the maps that somebody needs are built. A map is asked for in two ways:
-- quiet = in the background while people are in the lobby (the three maps of the vote), otherwise as fast as possible.
local folder: Folder? = nil
local raw: buffer
local rows: { [string]: { any } } = {} -- by model name
local started: { [any]: boolean } = {}
local done: { [any]: boolean } = {}
local open, hurry, built = 0, 0, 0
local function read()
	if folder then
		return
	end
	local new = Instance.new("Folder")
	new.Name = "MapModels"
	new.Parent = ServerStorage
	folder = new
	local index
	raw, index = ModelBuilder.read(script.Parent.MapModelData)
	MapLooks.check()
	for _, row in index.Meshes do
		local name = string.match(row[1], "^(.+)|") :: string
		local list = rows[name] or {}
		rows[name] = list
		table.insert(list, row)
	end
end
-- Every shadow is drawn again for the sun. Only the big piece of a model throws one, small parts, glass, railings and fences don't.
local function volume(row: any): number
	local size = row[7] :: Vector3
	return size.X * size.Y * size.Z
end
local function shadow(row: any, name: string, zone: string): boolean
	local size = row[7] :: Vector3
	if zone == "G" or zone == "V" or string.sub(name, 1, 4) == "Back" or math.max(size.X, size.Y, size.Z) < 2.2 or string.find(name, "Rail%d") or string.find(name, "Fence%d") or name == "SoftCsRail" or name == "SoftCsRailRing" then
		return false
	end
	local most = 0
	for _, other in rows[name] do
		most = math.max(most, volume(other))
	end
	return volume(row) > most * 0.2
end
local function make(row: any)
	local name, zone, tile = string.match(row[1], "^(.+)|(%a)(%d*)$")
	local hard = solid(name :: string, zone :: string, tonumber(tile) or 0)
	local look = MapLooks.piece(name :: string, zone :: string)
	local gain = MapLooks.gain(look)
	local painted = zone == "P" -- its colour comes later (MapBuilder), so it gets brighter there
	local ok, part = pcall(ModelBuilder.piece, raw, row, hard, { gain = if painted then Vector3.one else gain, dirty = MapLooks.dirty(name :: string, zone :: string) })
	if ok then
		part:SetAttribute("Solid", if hard then true else nil)
		part:SetAttribute("Zone", zone)
		part:SetAttribute("Gain", if painted then gain else nil)
		surface(part, name :: string, zone :: string, look)
		part.CastShadow = shadow(row, name :: string, zone :: string)
		local list = pieces[name :: string] or {}
		pieces[name :: string] = list
		table.insert(list, part)
		part.Parent = folder
		built += 1
		workspace:SetAttribute("MapModels", built)
	else
		warn("Map model " .. row[1] .. " could not be built: " .. tostring(part))
	end
	done[row] = true
	open -= 1
end

-- Comes back when all models of this map are there. step hears how far it is (0 to 1).
function MapModels.need(index: number, quiet: boolean?, step: ((number) -> ())?)
	read()
	local list, seen = {}, {}
	local names = table.clone(MapBuilder.Data[index].Names)
	table.move(MapBuilder.extraNames(index), 1, 20, #names + 1, names)
	for _, name in names do
		if not seen[name] then
			seen[name] = true
			for _, row in rows[name] or {} do
				table.insert(list, row)
			end
		end
	end
	if not quiet then
		hurry += 1
	end
	local rest = os.clock()
	for _, row in list do
		while quiet and (hurry > 0 or open >= 4) do
			task.wait()
			rest = os.clock()
		end
		if not started[row] then
			started[row] = true
			open += 1
			task.spawn(make, row)
			if os.clock() - rest > (if quiet then 0.003 else 0.022) then
				task.wait()
				rest = os.clock()
			end
		end
	end
	while true do
		local ready = 0
		for _, row in list do
			if done[row] then
				ready += 1
			end
		end
		if step then
			step(ready / math.max(#list, 1))
		end
		if ready >= #list then
			break
		end
		task.wait(0.05)
	end
	if not quiet then
		hurry -= 1
	end
end

return MapModels
