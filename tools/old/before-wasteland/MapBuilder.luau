--!strict
-- Turns the map data into a real place: collision parts, models over them, lamps, signs, trees, water.
-- A map is only built while somebody plays on it. Every map has its own spot far away from the lobby.
local MapData = require(script.Parent.MapData)
local Water = require(script.Parent.WaterConfig)
local Extras = require(script.Parent.Extras)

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

type Dress = (part: BasePart, kind: string) -> ()
local function solid(origin: Vector3, p: { number }, map: any, dress: Dress?): BasePart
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
	if dress and part.Transparency < 0.05 then
		dress(part, name)
	end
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

-- Fences: posts and rails are a model, the net between them is a picture you can see through (free store texture "Hi-Res Seamless Fence")
local NETS: { [string]: { number } } = { Fence20 = { 0.45, 7.9, 0 }, SoftFence20 = { 0.5, 8.1, 0 } } -- from, to, depth
local function net(base: CFrame, scale: Vector3, n: { number }, parent: Instance)
	local p = Instance.new("Part")
	p.Name = "Net"
	p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = true, false, false, false, false
	p.Transparency = 1
	p.Size = Vector3.new(20 * scale.X, (n[2] - n[1]) * scale.Y, 0.05)
	p.CFrame = base * CFrame.new(0, (n[1] + n[2]) / 2 * scale.Y, n[3])
	for _, face in { Enum.NormalId.Front, Enum.NormalId.Back } do
		local t = Instance.new("Texture")
		t.Face, t.Texture = face, "rbxassetid://163389900"
		t.StudsPerTileU, t.StudsPerTileV = 1.7, 1.7
		t.Color3 = Color3.fromHex("c4ccd2")
		t.Parent = p
	end
	p.Parent = parent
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
			local c, gain = Color3.fromHex(p[6]), (template:GetAttribute("Gain") or Vector3.one) :: Vector3
			part.Color = Color3.new(math.min(c.R * gain.X, 1), math.min(c.G * gain.Y, 1), math.min(c.B * gain.Z, 1))
		end
		part.Parent = parent
	end
	if NETS[name] then
		net(base, scale, NETS[name], parent)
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

-- What the storm left there (Extras): own models, or free store models that wait in ServerStorage.MapProps
local OWN: { [string]: string } = { MeteorA = "MeshMeteorA", MeteorB = "MeshMeteorB", TankTrap = "MeshTankTrap", RuinWall = "MeshRuinWall" }
-- which models a map needs because of that (server/MapModels)
function MapBuilder.extraNames(index: number): { string }
	local list, seen = {}, {}
	for _, e in Extras[MapData[index].Name] or {} do
		local name = OWN[e[1]]
		if name and not seen[name] then
			seen[name] = true
			table.insert(list, name)
		end
	end
	return list
end
local function extra(origin: Vector3, e: { any }, pieces: { [string]: { MeshPart } }, props: Instance?, parent: Instance)
	local kind, scale = e[1] :: string, e[6] :: number
	local base = CFrame.new(origin + Vector3.new(e[2], e[3], e[4])) * CFrame.Angles(0, math.rad(e[5]), 0)
	local own = OWN[kind]
	if own then
		for _, template in pieces[own] or {} do
			local part = template:Clone()
			part.Name = own
			local hard = template:GetAttribute("Solid") == true
			part.CanCollide, part.CanQuery = hard, hard
			part.Size = template.Size * scale
			part.CFrame = base * CFrame.new((template:GetAttribute("Middle") :: Vector3) * scale)
			part.Parent = parent
		end
		return
	end
	local prop = props and props:FindFirstChild(kind) :: Model?
	if prop then
		local m = prop:Clone()
		if scale ~= 1 then
			m:ScaleTo(scale)
		end
		m:PivotTo(base) -- the pivot is on the ground in the middle
		for _, part in m:GetChildren() do -- straight into the map, so the counting of the loading screen stays right
			part.Parent = parent
		end
		m:Destroy()
	end
end

-- Out of the water (WaterConfig). Two lamps show where it is, client/Water.client lifts you onto it.
local function seaLadder(origin: Vector3, p: any, level: number, parent: Instance)
	local low = level - 4
	local tall = math.ceil((p.top - low) / 2) * 2
	local truss = Instance.new("TrussPart")
	truss.Name = "SeaLadder"
	truss.Style = Enum.Style.AlternatingSupports
	truss.Anchored, truss.CanTouch, truss.CanQuery = true, false, false
	truss.Material = M.Metal
	truss.Color = Color3.fromHex("f2b632")
	truss.Size = Vector3.new(2, tall, 2)
	truss.Position = origin + Vector3.new(p.x, p.top - tall / 2, p.z)
	truss:SetAttribute("Level", origin.Y + level)
	truss:SetAttribute("Way", p.way)
	truss.Parent = parent
	for _, y in { level + 5, p.top + 1.1 } do
		local buoy = Instance.new("Part")
		buoy.Name = "SeaLamp"
		buoy.Shape = Enum.PartType.Ball
		buoy.Anchored, buoy.CanCollide, buoy.CanQuery, buoy.CanTouch, buoy.CastShadow = true, false, false, false, false
		buoy.Size = Vector3.one * 0.9
		buoy.Material, buoy.Color = M.Neon, Color3.fromHex("ff7a2e")
		local side = Vector3.new(p.way.Z, 0, p.way.X)
		buoy.Position = origin + Vector3.new(p.x, y, p.z) + side * 1.5
		local light = Instance.new("PointLight")
		light.Color, light.Range, light.Brightness, light.Shadows = Color3.fromHex("ff8a3c"), 18, 1.4, false
		light.Parent = buoy
		buoy.Parent = parent
	end
end

-- Server only. pieces: the finished meshes by model name (server/MapModels), plant: puts a tree (Lobby/Nature), dress: puts a texture on a plain block (server/MapLooks)
function MapBuilder.build(index: number, pieces: { [string]: { MeshPart } }, plant: (Instance, string, CFrame, number, boolean?) -> (), dress: Dress?, props: Instance?): Model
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
		solid(origin, p, map, dress).Parent = place
		breathe()
	end
	for _, p in map.Models do
		model(origin, p, map, pieces, place)
		breathe()
	end
	if not map.Sea then -- nobody walks or flies out: glass walls round the whole map, from deep under the ground to the sky
		for _, side in { -1, 1 } do
			for _, wall in { { map.Wide / 2 + 2, 0, 4, map.Deep + 8 }, { 0, map.Deep / 2 + 2, map.Wide + 8, 4 } } do
				local border = Instance.new("Part")
				border.Name = "Border"
				border.Anchored, border.CanTouch, border.CastShadow, border.Transparency = true, false, false, 1
				border.Size = Vector3.new(wall[3], 360, wall[4])
				border.Position = origin + Vector3.new(side * wall[1], 110, side * wall[2])
				border.Parent = place
			end
		end
	end
	for _, p in map.Ladders do
		ladder(origin, p, place)
	end
	for _, e in Extras[map.Name] or {} do
		extra(origin, e, pieces, props, place)
		breathe()
	end
	for _, p in Water.Ladders[map.Name] or {} do
		seaLadder(origin, p, map.Water[1][5], place)
	end
	if map.Sea then -- nobody sinks through the sea
		local w, wide = map.Water[1], Water.radius(index) * 2 + 60
		local bed = Instance.new("Part")
		bed.Name = "Seabed"
		bed.Anchored, bed.CanTouch, bed.CastShadow = true, false, false
		bed.Material, bed.Color = M.Slate, Color3.fromHex("0c1418")
		bed.Size = Vector3.new(wide, 2, wide)
		bed.Position = origin + Vector3.new(0, w[5] - w[6] - Water.Deep - 0.4, 0)
		bed.Parent = place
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

-- Real ground (Roblox Terrain) from a height map: tools/maps/terra.py. Two letters = height, one = material, one = how often in a row.
local LETTERS = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789!#$%&()*+,-./:;<=>?@[]^_`{|}~"
local GROUND = { M.Air, M.Snow, M.Ice, M.Glacier, M.Sand, M.Sandstone, M.Grass, M.LeafyGrass, M.Ground, M.Mud, M.Rock, M.Slate, M.Asphalt, M.Concrete, M.Pavement, M.Cobblestone, M.Basalt, M.Limestone, M.Salt, M.Brick, M.WoodPlanks }
local value: { [number]: number } = {}
for i = 1, #LETTERS do
	value[string.byte(LETTERS, i)] = i - 1
end
local STRIP = 16 -- columns written at once
function MapBuilder.ground(index: number, on: boolean)
	local map, origin = MapData[index], MapBuilder.origin(index)
	local g = map.Ground
	if not g then
		return
	end
	local terrain = workspace.Terrain
	local wide, deep = g.Wide, g.Deep
	if not on then
		local from = origin + Vector3.new(g.X, -72, g.Z)
		terrain:FillRegion(Region3.new(from, from + Vector3.new(wide * 4, 160, deep * 4)), 4, M.Air)
		return
	end
	local heights, kinds = table.create(wide * deep, 0), table.create(wide * deep, 1)
	local at, letters, n = 1, buffer.fromstring(g.Data), #LETTERS
	for i = 0, #g.Data - 4, 4 do
		local a, b = value[buffer.readu8(letters, i)], value[buffer.readu8(letters, i + 1)]
		local kind, count = value[buffer.readu8(letters, i + 2)] + 1, value[buffer.readu8(letters, i + 3)] + 1
		local h = if a == n - 1 then -1000 else (a * n + b) / 50 - 60
		for _ = 1, count do
			heights[at], kinds[at] = h, kind
			at += 1
		end
	end
	-- water inside this ground stands between the ground and its own level
	local pools = {}
	for _, w in map.Water do
		table.insert(pools, { w[1] - w[3] / 2, w[1] + w[3] / 2, w[2] - w[4] / 2, w[2] + w[4] / 2, w[5], w[5] - w[6] })
	end
	for from = 1, wide, STRIP do
		local count = math.min(STRIP, wide - from + 1)
		local low, high = math.huge, -math.huge
		for i = from, from + count - 1 do
			for k = 1, deep do
				local h = heights[(i - 1) * deep + k]
				if h > -900 then
					low, high = math.min(low, h), math.max(high, h)
				end
				local x, z = g.X + (i - 0.5) * 4, g.Z + (k - 0.5) * 4
				for _, w in pools do
					if x > w[1] and x < w[2] and z > w[3] and z < w[4] then
						low, high = math.min(low, w[6]), math.max(high, w[5])
					end
				end
			end
		end
		if low > high then
			continue
		end
		local bottom = math.floor((low - 14) / 4) * 4
		local layers = math.ceil((high + 4 - bottom) / 4)
		local materials, amounts = table.create(count), table.create(count)
		for i = 1, count do
			materials[i], amounts[i] = table.create(layers), table.create(layers)
			for y = 1, layers do
				materials[i][y], amounts[i][y] = table.create(deep, M.Air), table.create(deep, 0)
			end
			local row = (from + i - 2) * deep
			for k = 1, deep do
				local h, kind = heights[row + k], GROUND[kinds[row + k]]
				-- as deep as the lowest neighbour, so there is no hole in a steep slope
				local lowest = h
				for _, other in { heights[row + k - 1], heights[row + k + 1], heights[row + k - deep], heights[row + k + deep] } do
					if other and other > -900 then
						lowest = math.min(lowest, other)
					end
				end
				local x, z = g.X + (from + i - 1.5) * 4, g.Z + (k - 0.5) * 4
				local level, floor = -1000, 0
				for _, w in pools do
					if x > w[1] and x < w[2] and z > w[3] and z < w[4] then
						level, floor = w[5], w[6]
					end
				end
				if h > -900 or level > -900 then
					for y = 1, layers do
						local y0 = bottom + (y - 1) * 4
						local fill = if h > -900 and y0 > lowest - 13 then math.clamp((h - 2 - y0) / 4, 0, 1) else 0
						if fill > 0 then
							materials[i][y][k], amounts[i][y][k] = kind, fill
						elseif level > y0 and y0 >= floor - 4 then
							materials[i][y][k], amounts[i][y][k] = M.Water, math.clamp((level - y0) / 4, 0, 1)
						end
					end
				end
			end
		end
		local corner = origin + Vector3.new(g.X + (from - 1) * 4, bottom, g.Z)
		terrain:WriteVoxels(Region3.new(corner, corner + Vector3.new(count * 4, layers * 4, deep * 4)), 4, materials, amounts)
		task.wait()
	end
	-- a height map has no roofs: the ground over a tunnel is put on top of it. middle, size, turn, material
	for _, f in map.Fills or {} do
		terrain:FillBlock(CFrame.new(origin + Vector3.new(f[1], f[2], f[3])) * CFrame.Angles(0, math.rad(f[7]), 0), Vector3.new(f[4], f[5], f[6]), GROUND[f[8]])
	end
end

function MapBuilder.water(index: number, on: boolean)
	local origin = MapBuilder.origin(index)
	for _, w in MapData[index].Water do -- middle x, z, width, depth, top, how deep
		workspace.Terrain:FillBlock(CFrame.new(origin + Vector3.new(w[1], w[5] - w[6] / 2, w[2])), Vector3.new(w[3], w[6], w[4]), if on then M.Water else M.Air)
	end
	if MapData[index].Sea then -- deep enough to dive where people can be
		local w, wide = MapData[index].Water[1], math.ceil(Water.radius(index) / 4) * 8 + 48
		workspace.Terrain:FillBlock(CFrame.new(origin + Vector3.new(0, w[5] - w[6] - Water.Deep / 2, 0)), Vector3.new(wide, Water.Deep, wide), if on then M.Water else M.Air)
	end
	MapBuilder.ground(index, on)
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
