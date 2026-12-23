--!strict
-- Turns the map data into a real place: collision parts, models over them, lamps, signs, trees, water.
-- A map is only built while somebody plays on it. Every map has its own spot far away from the lobby.
local MapData = require(script.Parent.MapData)

local MapBuilder = {}
MapBuilder.Data = MapData

local M = Enum.Material
local MATERIALS: { [string]: Enum.Material } = {
	wood = M.WoodPlanks, wood2 = M.WoodPlanks, tie = M.WoodPlanks, trunk = M.Wood, grass = M.Grass, grass2 = M.Grass,
	rock = M.Slate, stone = M.Slate, gravel = M.Pebble, dirt = M.Ground, sand = M.Sand, burnt = M.Slate, path = M.Concrete,
	concrete = M.Concrete, concrete2 = M.Concrete, apron = M.Concrete, road = M.Asphalt, brick = M.Brick, stairs = M.Concrete,
	deck = M.DiamondPlate, deck2 = M.DiamondPlate, hold = M.Metal, grate = M.DiamondPlate, metal = M.Metal, rust = M.CorrodedMetal,
	water = M.Glass, riverw = M.Glass, ice = M.Ice, snow = M.Snow, snowp = M.Snow, leg = M.Metal,
}
local SEE_THROUGH: { [string]: number } = { glass = 0.35, water = 0.15, riverw = 0.25, clear = 1 }
local LEAVES, DECORATION, INVISIBLE, WATER, UNDER = 1, 2, 3, 4, 5

function MapBuilder.origin(index: number): Vector3
	return Vector3.new(4200 + (index - 1) % 3 * 3200, 200, -4200 + (index - 1) // 3 * 3200)
end

local function solid(origin: Vector3, p: { number }, map: any): BasePart
	local shape, x, y, z, w, h, d, turn, color, kind = table.unpack(p)
	local cf = CFrame.new(origin + Vector3.new(x, y, z)) * CFrame.Angles(0, math.rad(turn), 0)
	local part: BasePart
	if shape == 6 then -- the board under open stairs: its top is the line you walk on, below it stays free
		local block = Instance.new("Part")
		block.Size = Vector3.new(w, 1, math.sqrt(h * h + d * d))
		cf *= CFrame.Angles(math.atan2(h, d), 0, 0) * CFrame.new(0, -0.5, 0)
		part = block
	elseif shape == 3 then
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
	part.Transparency = if kind == UNDER then 1 else SEE_THROUGH[name] or 0
	part.TopSurface, part.BottomSurface = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
	if kind == UNDER then
		part.CanTouch, part.CastShadow = false, false
	elseif kind ~= 0 then
		part.CanTouch = false
		part.CanCollide = kind == INVISIBLE
		part.CanQuery = kind == INVISIBLE or kind == WATER -- bullets fly through leaves and paint
		part.CastShadow = kind == LEAVES
	end
	return part
end

-- One model: the paint gets its colour, the rest brings its own colours, "G" glows
local function model(origin: Vector3, p: { any }, map: any, pieces: { [string]: { MeshPart } }, parent: Instance)
	local name = map.Names[p[1]]
	local base = CFrame.new(origin + Vector3.new(p[2], p[3], p[4])) * CFrame.Angles(0, math.rad(p[5]), 0)
	local scale = Vector3.new(p[7] or 1, p[8] or 1, p[9] or 1)
	for _, template in pieces[name] or {} do
		local part = template:Clone()
		part.Name = name
		local hard = template:GetAttribute("Solid") == true -- nature and houses are solid themselves, everything else has its own list of shapes
		part.CanCollide, part.CanQuery = hard, hard
		part.Size = template.Size * scale
		part.CFrame = base * CFrame.new((template:GetAttribute("Middle") :: Vector3) * scale)
		if template:GetAttribute("Zone") == "P" and p[6] ~= 0 then
			part.Color = Color3.fromHex(p[6])
		end
		part.Parent = parent
	end
	for _, s in map.Shapes[p[1]] or {} do -- what you bump into (tools/maps/solids.py)
		local kind, x, y, z, w, h, d = table.unpack(s)
		local at = base * CFrame.new(x * scale.X, y * scale.Y, z * scale.Z, s[8], s[9], s[10], s[11])
		local block = Instance.new("Part")
		block.Name = "Solid"
		block.Anchored, block.CanTouch, block.CastShadow, block.Transparency = true, false, false, 1
		local size = Vector3.new(w, h, d)
		if scale ~= Vector3.one then
			size *= (scale.X + scale.Y + scale.Z) / 3
		end
		if kind == 2 then
			block.Shape = Enum.PartType.Cylinder
			block.Size = Vector3.new(size.Y, size.X, size.Z)
			at *= CFrame.Angles(0, 0, math.pi / 2)
		else
			block.Size = size
		end
		block.CFrame = at
		block.Parent = parent
	end
end

local function lamp(origin: Vector3, p: { any }, parent: Instance)
	local at = Instance.new("Part")
	at.Name = "Light"
	at.Size = Vector3.one * 0.2
	at.Position = origin + Vector3.new(p[1], p[2], p[3])
	at.Transparency = 1
	at.Anchored, at.CanCollide, at.CanQuery, at.CanTouch, at.CastShadow = true, false, false, false, false
	local light: any
	if p[8] == 1 then
		light = Instance.new("SpotLight")
		light.Face = Enum.NormalId.Bottom
		light.Angle = 115
	else
		light = Instance.new("PointLight")
	end
	light.Color, light.Range, light.Brightness, light.Shadows = Color3.fromHex(p[5]), p[6], p[7], false
	light.Parent = at
	at.Parent = parent
end

local function sign(origin: Vector3, p: { any }, parent: Instance)
	local text, x, y, z, turn, w, h, color, back, flat = table.unpack(p)
	local board = Instance.new("Part")
	board.Name = "Sign"
	board.Anchored, board.CanCollide, board.CanQuery, board.CanTouch, board.CastShadow = true, false, false, false, false
	board.Transparency = if back == "" then 1 else 0
	board.Material = M.SmoothPlastic
	board.Color = if back == "" then Color3.new(1, 1, 1) else Color3.fromHex(back)
	board.Size = Vector3.new(w, h, if back == "" then 0.05 else 0.25)
	board.CFrame = CFrame.new(origin + Vector3.new(x, y, z)) * CFrame.Angles(0, math.rad(turn), 0) * (if flat then CFrame.Angles(-math.pi / 2, 0, 0) else CFrame.identity)
	local gui = Instance.new("SurfaceGui")
	gui.Face = Enum.NormalId.Back
	gui.SizingMode = Enum.SurfaceGuiSizingMode.PixelsPerStud
	gui.PixelsPerStud = 40
	gui.LightInfluence = 0.7
	gui.MaxDistance = 400
	local label = Instance.new("TextLabel")
	label.Size, label.Position = UDim2.fromScale(0.94, 0.86), UDim2.fromScale(0.03, 0.1)
	label.BackgroundTransparency = 1
	label.FontFace = Font.new("rbxasset://fonts/families/LuckiestGuy.json")
	label.TextScaled = true
	label.TextColor3 = Color3.fromHex(color)
	label.Text = text
	label.Parent = gui
	gui.Parent = board
	board.Parent = parent
end

-- A ladder: a Roblox truss, everybody climbs it by walking against it. Its top is level with the roof it leads to.
local function ladder(origin: Vector3, p: { number }, parent: Instance)
	local x, y, z, h, turn = table.unpack(p)
	local tall = math.ceil(h / 2 - 0.01) * 2 -- a truss only comes in steps of 2 studs, the rest goes into the ground
	local truss = Instance.new("TrussPart")
	truss.Name = "Ladder"
	truss.Style = Enum.Style.AlternatingSupports
	truss.Anchored, truss.CanTouch = true, false
	truss.CanQuery = false -- bullets fly between the rungs
	truss.Material = M.Metal
	truss.Color = Color3.fromHex("f2b632")
	truss.Size = Vector3.new(2, tall, 2)
	truss.CFrame = CFrame.new(origin + Vector3.new(x, y + h - tall / 2, z)) * CFrame.Angles(0, math.rad(turn), 0)
	truss.Parent = parent
end

-- Server only. pieces: the finished meshes by model name (server/MapModels), plant: puts a tree (Lobby/Nature)
function MapBuilder.build(index: number, pieces: { [string]: { MeshPart } }, plant: (Instance, string, CFrame, number, boolean?) -> ()): Model
	local map, origin = MapData[index], MapBuilder.origin(index)
	local place = Instance.new("Model")
	place.Name = tostring(index)
	place.ModelStreamingMode = Enum.ModelStreamingMode.PersistentPerPlayer
	local count = 0
	local function breathe() -- don't stop the server for everybody else
		count += 1
		if count % 120 == 0 then
			task.wait()
		end
	end
	for _, p in map.Parts do
		solid(origin, p, map).Parent = place
		breathe()
	end
	for _, p in map.Models do
		model(origin, p, map, pieces, place)
		breathe()
	end
	for _, p in map.Ladders do
		ladder(origin, p, place)
	end
	for _, p in map.Lights do
		lamp(origin, p, place)
	end
	for _, p in map.Signs do
		sign(origin, p, place)
	end
	for _, t in map.Trees do
		local hide = t[1] == "HideBush" -- you can get into the bushes that are hiding places
		plant(place, if hide then "Bush" else t[1], CFrame.new(origin + Vector3.new(t[2], t[3], t[4])) * CFrame.Angles(0, math.rad(t[6]), 0), t[5], hide)
		breathe()
	end
	MapBuilder.water(index, true)
	return place
end

function MapBuilder.water(index: number, on: boolean)
	local origin = MapBuilder.origin(index)
	for _, w in MapData[index].Water do -- middle x, z, width, depth, top, how deep
		workspace.Terrain:FillBlock(CFrame.new(origin + Vector3.new(w[1], w[5] - w[6] / 2, w[2])), Vector3.new(w[3], w[6], w[4]), if on then M.Water else M.Air)
	end
end

-- The name of the place where you stand
function MapBuilder.area(index: number, position: Vector3): string
	local at = position - MapBuilder.origin(index)
	local best, far = "", math.huge
	for _, a in MapData[index].Areas do
		local d = (a[2] - at.X) ^ 2 + (a[3] - at.Z) ^ 2
		if d < far then
			best, far = a[1], d
		end
	end
	return best
end

return MapBuilder
