--!strict
-- Everything about water: where it is, and the ladders that lead out of it.
-- Rule: from every place in the water there is a way out, on both sides, also inside of the last circle.
local MapData = require(script.Parent.MapData)
local Water = {}

Water.Slow = 0.6 -- a bullet in the water flies this much slower
Water.Deep = 14 -- studs of sea under the first 8, near the map. Below that is the sea bed

-- x, z = middle of the ladder, way = to the side where you get off, top = height of the railing you climb over
type Ladder = { x: number, z: number, way: Vector3, top: number }
local function l(x: number, z: number, wx: number, wz: number, top: number): Ladder
	return { x = x, z = z, way = Vector3.new(wx, 0, wz), top = top }
end
Water.Ladders = {
	["Cargo Ship"] = { l(-152, -52.5, 0, 1, 3.6), l(-61, -52.5, 0, 1, 3.6), l(10, -52.5, 0, 1, 3.6), l(95, -52.5, 0, 1, 3.6), l(-139, 52.5, 0, -1, 3.6), l(-80, 52.5, 0, -1, 3.6), l(10, 52.5, 0, -1, 3.6), l(134, 52.5, 0, -1, 3.6) },
	["Oil Rig"] = {
		l(-173, 85.15, 0, -1, 3.4), l(-217.15, 21, 1, 0, 3.4), l(-68, 105.15, 0, -1, 3.4), l(-16, -117.15, 0, 1, 9.4), l(-61.15, -72, 1, 0, 9.4),
		l(97.15, 74, -1, 0, 3.4), l(77, 109.15, 0, -1, 3.4), l(155.15, -101, -1, 0, 9.4), l(121, -125.15, 0, 1, 9.4),
	},
	["Hydro Dam"] = { l(-130, -13.1, 0, 1, 39.1), l(-65, -13.1, 0, 1, 39.1), l(65, -13.1, 0, 1, 39.1), l(130, -13.1, 0, 1, 39.1) },
} :: { [string]: { Ladder } }

-- Radius of the first zone circle: it holds the whole map
function Water.radius(index: number): number
	local map = MapData[index]
	local size = 0
	for _, spot in map.Hides do
		size = math.max(size, math.sqrt(spot[1] ^ 2 + spot[3] ^ 2))
	end
	for _, spot in { map.Spawn, map.SpawnRed } do
		size = math.max(size, math.sqrt(spot.X ^ 2 + spot.Z ^ 2) + 12)
	end
	return size + 14
end

-- How high the water stands over this place, seen from the middle of the map. nil = there is no water, or you are over it.
function Water.level(index: number, at: Vector3): number?
	local map = MapData[index]
	for _, w in map.Water do -- middle x, z, width, depth, top, how deep
		local deep = if map.Sea then w[6] + Water.Deep else w[6]
		if at.Y < w[5] and at.Y > w[5] - deep - 3 and math.abs(at.X - w[1]) < w[3] / 2 and math.abs(at.Z - w[2]) < w[4] / 2 then
			return w[5]
		end
	end
	return nil
end
-- The same, but it really looks into the ground: a cellar under the river is dry
function Water.inside(index: number, at: Vector3, origin: Vector3): number?
	local level = Water.level(index, at)
	if not level then
		return nil
	end
	local p = origin + at
	local low = Vector3.new(math.floor(p.X / 4), math.floor(p.Y / 4), math.floor(p.Z / 4)) * 4
	local kinds = workspace.Terrain:ReadVoxels(Region3.new(low, low + Vector3.one * 4), 4)
	return if kinds[1][1][1] == Enum.Material.Water then level else nil
end
return Water
