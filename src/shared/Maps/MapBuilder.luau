--!strict
-- Turns the map data into real parts. All maps stand side by side above the baseplate.
local MapData = require(script.Parent.MapData)

local MapBuilder = {}
MapBuilder.FolderName = "MapPrototypes"
MapBuilder.Data = MapData

local M = Enum.Material
local MATERIALS: { [string]: Enum.Material } = {
	wood = M.WoodPlanks, tie = M.WoodPlanks, trunk = M.Wood, leaf = M.Grass, grass = M.Grass, grass2 = M.Grass,
	rock = M.Slate, stone = M.Slate, gravel = M.Pebble, dirt = M.Ground, sand = M.Sand, burnt = M.Slate,
	concrete = M.Concrete, concrete2 = M.Concrete, apron = M.Concrete, road = M.Asphalt, brick = M.Brick,
	deck = M.DiamondPlate, grate = M.DiamondPlate, metal = M.Metal, rust = M.CorrodedMetal, tarp = M.Fabric, seat = M.Fabric,
	glass = M.Glass, glassw = M.Glass, water = M.Glass, riverw = M.Glass, ice = M.Ice, snow = M.Snow,
}
local SEE_THROUGH: { [string]: number } = { glass = 0.35, water = 0.15, riverw = 0.25, clear = 1 }
local SOLID, LEAVES, DECORATION, INVISIBLE, WATER = 0, 1, 2, 3, 4

function MapBuilder.origin(index: number): Vector3
	return Vector3.new((index - 1) * 700, 200, 0)
end

local function build(index: number, map: any): Model
	local model = Instance.new("Model")
	model.Name = map.Name
	model.ModelStreamingMode = Enum.ModelStreamingMode.Persistent
	local origin = MapBuilder.origin(index)
	for _, p in map.Parts do
		local shape, x, y, z, w, h, d, turn, color, kind = table.unpack(p)
		local cf = CFrame.new(origin + Vector3.new(x, y, z)) * CFrame.Angles(0, math.rad(turn), 0)
		local part: BasePart
		if shape == 3 then
			part = Instance.new("WedgePart")
			part.Size = Vector3.new(w, h, d)
			cf *= CFrame.Angles(0, math.pi, 0) -- a wedge is tall at its back, our ramps climb to the front
		else
			local block = Instance.new("Part")
			if shape == 2 then
				block.Shape = Enum.PartType.Cylinder
				block.Size = Vector3.new(h, w, d)
				cf *= CFrame.Angles(0, 0, math.pi / 2)
			elseif shape == 4 then
				block.Shape = Enum.PartType.Cylinder
				block.Size = Vector3.new(w, h, d)
			else
				if shape == 5 then
					block.Shape = Enum.PartType.Ball
				end
				block.Size = Vector3.new(w, h, d)
			end
			part = block
		end
		local name = map.Kinds[color]
		part.Name = name
		part.Anchored = true
		part.CFrame = cf
		part.Color = Color3.fromHex(map.Colors[color])
		part.Material = MATERIALS[name] or M.SmoothPlastic
		part.Transparency = SEE_THROUGH[name] or 0
		part.TopSurface = Enum.SurfaceType.Smooth
		part.BottomSurface = Enum.SurfaceType.Smooth
		if kind ~= SOLID then
			part.CanTouch = false
			part.CanCollide = kind == INVISIBLE
			part.CanQuery = kind == INVISIBLE or kind == WATER -- bullets fly through leaves and paint
			part.CastShadow = kind == LEAVES
		end
		part.Parent = model
	end
	return model
end

-- Builds all maps. Waits between maps so Studio doesn't freeze.
function MapBuilder.buildAll(parent: Instance): Folder
	local old = parent:FindFirstChild(MapBuilder.FolderName)
	if old then
		old:Destroy()
	end
	local folder = Instance.new("Folder")
	folder.Name = MapBuilder.FolderName
	folder.Parent = parent
	for index, map in MapData do
		build(index, map).Parent = folder
		task.wait()
	end
	return folder
end

return MapBuilder
