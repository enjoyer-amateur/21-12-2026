--!strict
-- The free Creator Store textures of the seven maps, and which piece of a map wears which one.
-- Packs: Levka PBR 12253028911, Doors Materials V3 17385693441, Realistic Materials 9533411349, "Folder" 16140168118, Modern City Material 17064649583
-- They are MaterialVariants in MaterialService. A running game may not make them: after a change here run
-- tools/maps/materials.luau in the command bar of Studio (not while playing) and save the place.
local MaterialService = game:GetService("MaterialService")
local MapLooks = {}

-- base, studs per tile, colour, normal, roughness | how much brighter the painted colour has to be, because the picture itself is grey
MapLooks.Materials = {
	MpBrick = { "Brick", 6, 13309470194, 13309465318, 13309426620 }, -- white bricks, take every colour
	MpPlaster = { "Plaster", 12, 13868184455, 10960879839, 10960879369 }, -- stained plaster
	MpConcrete = { "Concrete", 11, 12958049719, 12958049746, 12958049568 }, -- old concrete with holes
	MpRoad = { "Asphalt", 15, 13577135317, 13577139649, 13577138769 }, -- broken road
	MpTiles = { "Marble", 13, 9783501106, 9783451456, 9783453173 }, -- floor tiles
	MpPlanks = { "WoodPlanks", 6, 12190324902, 12190348953, 12190404660 },
	MpPaint = { "Metal", 9, 13868184455, 10389583232, 10389587562 }, -- painted steel, stained
	MpSteel = { "Metal", 5, 13868184455, 9533087638, 9533087368 }, -- beams, pipes, railings
	MpWorn = { "Plastic", 5, 13868184455, 9533053834, 9533053350 }, -- plastic, rubber, small things
	MpTin = { "Metal", 6, 15098965067, 15098965319, 15098965621 }, -- sheets with ribs
	MpPlate = { "DiamondPlate", 4, 10288302898, 10288305119, 10288317021 }, -- decks, stairs, walkways
	MpHull = { "Metal", 26, 9773599485, 9773602159, 9782870857 }, -- welded plates: ships and big tanks
	MpStone = { "Cobblestone", 8, 12182531454, 12181021896, 12181021272 },
	MpGrass = { "Grass", 9, 12050137920, 12050130067, 12050089392 },
	MpSand = { "Sand", 12, 9533317359, 9533316353, 9533316047 },
	MpDirt = { "Ground", 9, 15990195662, 15990183442, 15990210170 },
} :: { [string]: { any } }
local GAIN: { [string]: Vector3 } = {
	MpBrick = Vector3.one * 1.05, MpPlaster = Vector3.one * 1.12, MpConcrete = Vector3.new(1.72, 1.72, 1.75), MpRoad = Vector3.one * 1.38, MpTiles = Vector3.one * 1.28,
	MpPlanks = Vector3.one * 1.06, MpPaint = Vector3.one * 1.13, MpSteel = Vector3.one * 1.13, MpWorn = Vector3.one * 1.13, MpTin = Vector3.one * 1.12, MpPlate = Vector3.one * 1.14, MpHull = Vector3.one * 1.2,
	MpStone = Vector3.new(1.12, 1.15, 1.27), MpGrass = Vector3.one * 1.35, MpSand = Vector3.new(1.5, 1.52, 1.75), MpDirt = Vector3.new(1.7, 1.75, 2),
	ArcRust = Vector3.new(1.9, 2.1, 2.3), ArcRock = Vector3.one * 1.2, ArcLeaf = Vector3.one * 1.5, ArcWood = Vector3.one * 1.15, ArcCloth = Vector3.one * 1.1,
}
-- The letter behind the name of a piece says what it is made of (MapModels). Snow, ice, glass, tiles and shingles keep the material of Roblox.
local ZONE: { [string]: string } = {
	B = "MpBrick", L = "MpPlaster", C = "MpConcrete", A = "MpRoad", W = "ArcWood", M = "MpSteel", P = "MpPaint", R = "MpWorn", X = "ArcRust", Q = "MpPlate", Y = "MpTin",
	F = "ArcCloth", U = "MpStone", N = "MpGrass", O = "ArcLeaf", K = "ArcRock", D = "MpSand", E = "MpDirt",
}
local WALLS: { [string]: string } = { brick = "MpBrick", wood = "MpPlanks", white = "MpPlaster", light = "MpPlaster", yellow = "MpPlaster", concrete = "MpConcrete", metal = "MpTin" }
-- The plain blocks of the maps, by their kind
local KIND: { [string]: string } = {
	wood = "MpPlanks", wood2 = "MpPlanks", tie = "MpPlanks", concrete = "MpConcrete", concrete2 = "MpConcrete", path = "MpConcrete", apron = "MpConcrete", stairs = "MpConcrete", stone = "ArcRock", rock = "ArcRock",
	road = "MpRoad", brick = "MpBrick", deck = "MpPlate", deck2 = "MpPlate", grate = "MpPlate", hold = "MpHull", metal = "MpSteel", leg = "MpSteel", rail = "MpSteel", dark = "MpSteel", rust = "ArcRust", sand = "MpSand", grass = "MpGrass", grass2 = "MpGrass",
	floor = "MpTiles", wall = "MpPlaster", white = "MpPlaster", light = "MpPlaster", light2 = "MpPlaster", roof = "MpTin", cargo = "MpPaint", cargo2 = "MpPaint", yellow = "MpPaint", tarp = "ArcCloth",
}
local DIRTY = { P = true, M = true, L = true, B = true, C = true, W = true, Y = true, R = true } :: { [string]: boolean }

local function there(name: string?): string?
	return if name and MaterialService:FindFirstChild(name) then name else nil
end
local told = false
function MapLooks.check() -- called once by MapModels
	for name in MapLooks.Materials do
		if not told and not there(name) then
			told = true
			warn("The textures of the maps are missing in MaterialService (" .. name .. "). Run tools/maps/materials.luau in the command bar and save the place")
		end
	end
end
-- For a model piece: name of the texture
function MapLooks.piece(name: string, zone: string): string?
	if zone == "P" then
		local wall = string.match(name, "^Hall[%dx%.]+%u+(%l+)")
		if wall and WALLS[wall] then
			return there(WALLS[wall])
		elseif string.sub(name, 1, 5) == "House" then
			return there("MpPlaster")
		end
	end
	if (zone == "P" or zone == "M" or zone == "R") and (name == "MeshCsHull" or string.find(name, "^Tank") or string.find(name, "^SoftTank%d") or string.find(name, "^Silo") or name == "SoftRiStorageTank" or string.find(name, "Rocket")) then
		return there("MpHull")
	end
	return there(ZONE[zone])
end
function MapLooks.kind(name: string): string?
	return there(KIND[name])
end
function MapLooks.gain(texture: string?): Vector3
	return if texture then GAIN[texture] or Vector3.one else Vector3.one
end
-- Things that stand on the ground are dirty at the bottom
function MapLooks.dirty(name: string, zone: string): boolean
	return DIRTY[zone] == true and string.sub(name, 1, 4) ~= "Back"
end
-- Puts it on
function MapLooks.wear(part: BasePart, texture: string?)
	local look = if texture then MaterialService:FindFirstChild(texture) :: MaterialVariant? else nil
	if look then
		part.Material = look.BaseMaterial
		part.MaterialVariant = look.Name
	end
end
function MapLooks.bright(c: Color3, gain: Vector3): Color3
	return Color3.new(math.min(c.R * gain.X, 1), math.min(c.G * gain.Y, 1), math.min(c.B * gain.Z, 1))
end
return MapLooks
