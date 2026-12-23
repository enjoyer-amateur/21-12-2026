--!strict
-- Builds the lobby when the server starts. Every building is one 3D model (tools/models/lobby, Blender), the floor of the
-- whole lobby is one model too: plaza, four avenues, a promenade past all buildings, forecourts, one kerb round everything.
-- Real grass grows right up to that kerb (LobbyData.Grass is the map of the lawn).
-- Change it here, not in Studio. ModelBuilder must have run before. No LEGO studs here, those are only for the HUD.
local Config = require(script.Parent.LobbyConfig)
local Data = require(script.Parent.LobbyData)
local ModelLib = require(script.Parent.Parent.ModelLib)
local Nature = require(script.Parent.Nature)
local hex = Color3.fromHex
local v3, cfn = Vector3.new, CFrame.new
local BLOCK, CYL = Enum.PartType.Block, Enum.PartType.Cylinder
local WHITE, INK = hex("f4f6fb"), hex("2b2e3b")
local STAND = hex("333c60")
local UP = CFrame.Angles(0, 0, math.pi / 2) -- turns a cylinder so it stands
local HALF = CFrame.Angles(0, math.pi, 0) -- models look to +Z, places look to -Z
local prop = ModelLib.prop

local Builder = {}

local function part(parent: Instance, size: Vector3, cf: CFrame, color: Color3, shape: Enum.PartType?, name: string?): Part
	local p = Instance.new("Part")
	p.Name = name or "Brick"
	p.Anchored = true
	p.Shape = shape or BLOCK
	p.Size = size
	p.CFrame = cf
	p.Color = color
	p.Material = Enum.Material.SmoothPlastic
	p.TopSurface = Enum.SurfaceType.Smooth
	p.BottomSurface = Enum.SurfaceType.Smooth
	p.Parent = parent
	return p
end
-- Standing cylinder. y is the bottom.
local function disc(parent: Instance, base: CFrame, x: number, y: number, z: number, radius: number, height: number, color: Color3, name: string?): Part
	return part(parent, v3(height, radius * 2, radius * 2), base * cfn(x, y + height / 2, z) * UP, color, CYL, name)
end
local function hidden(p: BasePart): BasePart
	p.Transparency = 1
	p.CastShadow = false
	p.CanTouch = false
	return p
end

-- A model from tools/models/lobby with the shapes you bump into
local function house(parent: Instance, name: string, base: CFrame, scale: number?, colors: { [string]: Color3 }?): Model
	local model = prop(name, base, colors or {}, parent, scale, name == "LandHedge")
	local s = scale or 1
	for _, b in Data.Solids[name] or {} do
		hidden(part(model, v3(b[4], b[5], b[6]) * s, base * HALF * cfn(b[1] * s, b[2] * s, b[3] * s) * CFrame.Angles(0, b[7], 0), WHITE, BLOCK, "Solid"))
	end
	return model
end

local function light(parent: Instance, at: CFrame, color: Color3, bright: number, range: number)
	local holder = hidden(part(parent, Vector3.one * 0.4, at, WHITE, BLOCK, "Light"))
	holder.CanCollide, holder.CanQuery = false, false
	local l = Instance.new("PointLight")
	l.Color, l.Brightness, l.Range = color, bright, range
	l.Parent = holder
end

-- The seven buildings ---------------------------------------------------------------
local fill: { [string]: (Model, CFrame, any) -> () } = {}

-- A block with straight sides inside a round thing (boulder, coins). Without it characters just walk over it. part: how much of its size
local function core(model: Model, wide: number, tall: number)
	local mesh = model:FindFirstChildWhichIsA("BasePart") :: BasePart
	local size = v3(mesh.Size.X * wide, math.max(mesh.Size.Y * tall, 4.4), mesh.Size.Z * wide)
	hidden(part(model, size, mesh.CFrame * cfn(0, size.Y / 2 - mesh.Size.Y / 2, 0), WHITE, BLOCK, "Core"))
end
-- Somebody or something on a stand: you can't walk through it
local function person(parent: Instance, base: CFrame, radius: number, height: number)
	hidden(disc(parent, base, 0, 0, 0, radius, height, WHITE, "Figure"))
end
-- The foot of a spinning table. The turning top and its lights are made by Lobby.client, in the colour of the rarity.
local function tables(m: Model, kind: string, foot: number, info: any)
	for _, stand in Config.stands(kind) do
		prop("Table", stand * cfn(0, -foot, 0), { Base = STAND, Panel = info.color:Lerp(STAND, 0.35) }, m, v3(1, foot / 3.28, 1), true, { Base = true, Panel = true })
		if kind == "Players" then
			person(m, stand, 2, 8.6)
		else -- the turning rifle or bullet
			person(m, stand, if kind == "Rifles" then 2.6 else 1.8, 4)
		end
	end
end
local function figure(parent: Instance, id: string, base: CFrame, size: number)
	local model = ModelLib.figure(id)
	model:ScaleTo(size)
	model:PivotTo(base * cfn(0, 2.8 * size, 0))
	model.Parent = parent
	person(parent, base, 1.5 * size, 5.4 * size)
end

fill.Armory = function(m, _, info)
	tables(m, "Rifles", 3.51, info)
end
fill.Lab = function(m, _, info)
	tables(m, "Bullets", 3.51, info)
end
fill.Studio = function(m, _, info)
	tables(m, "Players", 1.62, info)
end
fill.Ranks = function(m, base)
	figure(m, "agent", base * cfn(0, 5.05, 8.1), 1.42)
	figure(m, "astro", base * cfn(10.9, 3.46, 8.1), 1.42)
	figure(m, "polar", base * cfn(-10.9, 2.45, 8.1), 1.42)
end
fill.Bank = function(m, base)
	core(prop("Coins", base * cfn(15.5, 0.5, 6.5), { Main = hex("ffc933") }, m, 1.1, true), 0.8, 0.62)
	prop("Gems", base * cfn(-15.5, 0.5, 6.5), { Main = hex("66ccff") }, m, 1.3, true)
end
fill.Daily = function(m, _, info) -- the present itself is made by Lobby.client, because it turns
	prop("Table", Config.Gift, { Base = STAND, Panel = info.color }, m, v3(2.3, 0.42, 2.3), true, { Base = true, Panel = true })
	hidden(part(m, v3(12, 16, 12), Config.Gift * cfn(0, 9, 0), WHITE, BLOCK, "GiftBlock"))
end
fill.Range = function(m, base, info)
	for i, kind in { "LandHay", "LandWall", "LandTyres", "LandWall", "LandHay" } do -- things to fly around and through
		local kinds = { LandHay = "LandLaneHay", LandWall = "LandLaneWall", LandTyres = "LandLaneTyres" }
		house(m, (kinds :: any)[kind], base * cfn(if i % 2 == 0 then -9.5 else 9.5, 0, 32 + i * 19), 1.15)
	end
	for i, t in Config.TargetPlaces do
		if t[3] > 0 then
			local at = Config.Targets[i]
			prop("Table", at * cfn(0, -t[3] * Config.Size, 0), { Base = STAND, Panel = info.color, Disc = WHITE, Glow = info.color }, m, v3(1, t[3] * Config.Size / 3.28, 1), true)
		end
	end
end

-- Plinth for crates, offers and auras: dark foot, coloured ring, white top
local function plinth(m: Instance, base: CFrame, radius: number, color: Color3)
	house(m, "LandPlinth", base, radius / 5, { Ring = color })
	hidden(disc(m, base, 0, -0.5, 0, radius * 0.96, 0.5 + 0.7 * radius / 5, STAND, "PlinthBlock"))
end

local function lamp(parent: Instance, base: CFrame)
	local model = prop("Lamp", base, { Post = hex("343a4e"), Glow = hex("ffe9b0") }, parent, 1, true)
	local glow = Instance.new("PointLight")
	glow.Color = hex("ffdf9e")
	glow.Brightness = 0.6
	glow.Range = 24
	glow.Parent = model:FindFirstChild("Lamp_Glow")
end

local function ground(m: Model)
	local o = cfn(Config.Origin)
	local R = Config.WallRadius
	disc(m, o, 0, -4.2, 0, R + 3, 4.12, hex("5f9440"), "Earth").Material = Enum.Material.Grass
	hidden(disc(m, o, 0, -3.6, 0, R + 3, 4, WHITE, "Walk")).CanQuery = true -- you walk on this one, everything flat lies on it
	house(m, "LandGround", o * HALF)
	-- benches on the plaza, lamps behind the kerb
	for _, angle in { 22.5, 67.5, 112.5, 247.5, 292.5, 337.5 } do
		prop("Bench", Config.ring(angle, 60.5) * cfn(0, 0.42, 0), { Wood = hex("d99a5c"), Leg = hex("343a4e") }, m, 1, true)
	end
	for _, spot in Config.Lamps do
		lamp(m, Config.ring(spot[1], spot[2]))
	end
	-- the hedge round the lobby. Open at the practice range.
	local pieces = 56
	local step = 360 / pieces
	local width = 2 * R * math.tan(math.rad(step / 2)) + 0.4
	for i = 0, pieces - 1 do
		local angle = i * step
		if math.min(angle, 360 - angle) > 14 then
			local base = Config.ring(angle, R)
			house(m, "LandHedge", base)
			local stop = hidden(part(m, v3(width, 70, 1), base * cfn(0, 35, 0), WHITE, BLOCK, "InvisibleWall"))
			stop.CanQuery = false
		end
	end
	for _, side in { -1, 1 } do -- along the practice lane, on top of the banks
		hidden(part(m, v3(1, 70, 150), o * cfn(side * 45, 35, -230), WHITE, BLOCK, "InvisibleWall")).CanQuery = false
	end
	hidden(part(m, v3(100, 70, 1), o * cfn(0, 35, -303), WHITE, BLOCK, "InvisibleWall")).CanQuery = false
end

-- Lawn. 0 = paved or built, 1 = grass, 2 = grass right next to a path
local function lawn(x: number, z: number): number
	local n = Data.Half
	local i, j = math.floor(x / 4) + n, math.floor(z / 4) + n
	if i < 0 or j < 0 or i >= 2 * n or j >= 2 * n then
		return 0
	end
	return string.byte(Data.Grass, i * 2 * n + j + 1) - 48
end
Builder.lawn = lawn

-- Banks of earth left and right of the practice lane and behind its last target
local function bank(x: number, z: number): number
	local side, far = math.abs(x), -z
	local function soft(a: number, b: number, v: number): number
		local t = math.clamp((v - a) / (b - a), 0, 1)
		return t * t * (3 - 2 * t)
	end
	local start = soft(146, 176, far)
	local ripple = math.noise(x * 0.05, z * 0.05, 3) * 3 + math.noise(x * 0.13, z * 0.13, 8) * 1.2
	return 0.12 + math.max((13 + ripple) * soft(29, 41, side) * start, (22 + ripple) * soft(286, 299, far)) - 26 * soft(48, 60, side) * start - 30 * soft(306, 318, far)
end

local function gardens(m: Model)
	-- fountains stand in the grass: it grows up to their rim, but not through the water
	local pools = {}
	for i, angle in { 45, 315 } do
		pools[i] = Config.ring(angle, 79).Position - Config.Origin
	end
	Nature.grass(Config.WallRadius, function(x, z)
		for _, pool in pools do
			if (x - pool.X) ^ 2 + (z - pool.Z) ^ 2 < 7.6 ^ 2 then
				return false
			end
		end
		return lawn(x, z) > 0 and x * x + z * z < (Config.WallRadius + 2) ^ 2 and not (math.abs(x) < 60 and z < -142)
	end)
	Nature.hills(-60, 60, -320, -140, function(x, z)
		if -z < 148 and lawn(x, z) == 0 then
			return nil
		end
		return bank(x, z)
	end)

	local folder = Instance.new("Model")
	folder.Name = "Garden"
	local rng = Random.new(11) -- the same garden every time
	local used: { Vector3 } = {}
	local function room(x: number, z: number, need: number, edge: boolean?): boolean
		local away = math.sqrt(x * x + z * z)
		if away > Config.WallRadius - 6 or (math.abs(x) < 46 and z < -128) then
			return false
		end
		local here = lawn(x, z)
		if here == 0 or (here == 2 and not edge) then
			return false
		end
		for _, other in used do
			if (other.X - x) ^ 2 + (other.Z - z) ^ 2 < math.max(need, other.Y) ^ 2 then
				return false
			end
		end
		return true
	end
	local function put(kind: string, x: number, z: number, height: number, need: number)
		table.insert(used, v3(x, need, z))
		Nature.plant(folder, kind, cfn(Config.Origin + v3(x, 0, z)) * CFrame.Angles(0, rng:NextNumber(0, 6.28), 0), height)
	end
	local FLOWERS = { "Flower1", "Flower2", "Flower3", "Flower4" }
	-- a group: a big tree, smaller ones next to it, bushes at its foot, one kind of flower, sometimes a boulder
	local function group(x: number, z: number, kind: string, big: number, trees: number)
		put(kind, x, z, big, 7)
		local around = rng:NextNumber(0, 6.28)
		for k = 1, trees do
			local a, far = around + k * 2.2, rng:NextNumber(7.5, 11)
			local tx, tz = x + math.cos(a) * far, z + math.sin(a) * far
			if room(tx, tz, 6) then
				put(kind, tx, tz, big * rng:NextNumber(0.62, 0.82), 6)
			end
		end
		if rng:NextNumber() < 0.55 then
			local a = rng:NextNumber(0, 6.28)
			local tx, tz = x + math.cos(a) * 7, z + math.sin(a) * 7
			if room(tx, tz, 4) then
				table.insert(used, v3(tx, 4, tz))
				core(prop("LandBoulder" .. rng:NextInteger(1, 3), cfn(Config.Origin + v3(tx, -0.4, tz)) * CFrame.Angles(0, a * 5, 0), {}, folder, rng:NextNumber(0.6, 1.05), true), 0.74, 0.85)
			end
		end
		local flower = FLOWERS[rng:NextInteger(1, 4)]
		for k = 1, 11 do
			local a, far = rng:NextNumber(0, 6.28), rng:NextNumber(3, 13)
			local tx, tz = x + math.cos(a) * far, z + math.sin(a) * far
			if room(tx, tz, 2) then
				if k <= 4 then
					put(if k == 4 then "RedBush" else "Bush", tx, tz, rng:NextNumber(2.6, 4.2), 3)
				else
					put(flower, tx, tz, rng:NextNumber(1.7, 2.6), 1.6)
				end
			end
		end
	end
	-- the four gardens between plaza and promenade: a fountain in two of them, crystals in the others, cherry trees round them
	for _, angle in { 45, 315 } do
		local base = Config.ring(angle, 79)
		prop("Fountain", base, { Stone = hex("e6e9f2"), Water = hex("6fd0ff") }, folder, 0.95, true).Name = "Fountain"
		person(folder, base, 7.9, 2.9) -- the basin, exactly as wide as its rim
		local at = base.Position - Config.Origin
		table.insert(used, v3(at.X, 13, at.Z))
		for _, side in { -1, 1 } do
			local tree = Config.ring(angle + side * 19, 80).Position - Config.Origin
			group(tree.X, tree.Z, "Cherry", 23, 1)
		end
	end
	for _, angle in { 112, 247 } do
		local base = Config.ring(angle, 79)
		for k, c in { { 0, 0, 1.9 }, { 5, -2.5, 1.2 }, { -4.5, 3, 1.35 } } do
			prop("Crystal", base * cfn(c[1], 0, c[2]) * CFrame.Angles(0, k * 2, 0), { Rock = hex("6b7183"), Glow = if angle == 112 then hex("4fd8ff") else hex("8f7bff") }, folder, c[3], true).Name = "Crystal"
			person(folder, base * cfn(c[1], 0, c[2]), 1.5 * c[3], 3.4 * c[3])
		end
		local at = base.Position - Config.Origin
		table.insert(used, v3(at.X, 9, at.Z))
		local tree = Config.ring(angle + (if angle == 112 then -13 else 13), 79).Position - Config.Origin
		group(tree.X, tree.Z, "Cherry", 21, 0)
	end
	-- behind and between the buildings
	for i = 1, 30 do
		for _ = 1, 60 do
			local a, far = rng:NextNumber(0, 6.28), math.sqrt(rng:NextNumber(116 ^ 2, 163 ^ 2))
			local x, z = math.sin(a) * far, -math.cos(a) * far
			if room(x, z, 15) then
				local kind = if i % 5 < 2 then "Fir" elseif i % 5 < 4 then "Broad" else "Cherry"
				group(x, z, kind, if kind == "Fir" then rng:NextNumber(30, 40) elseif kind == "Broad" then rng:NextNumber(22, 29) else rng:NextNumber(18, 23), 2)
				break
			end
		end
	end
	-- flowers along the kerbs, in patches of one kind
	for _ = 1, 46 do
		local a, far = rng:NextNumber(0, 6.28), rng:NextNumber(62, 150)
		local x, z = math.sin(a) * far, -math.cos(a) * far
		if lawn(x, z) == 2 then
			local kind = FLOWERS[rng:NextInteger(1, 4)]
			for _ = 1, 6 do
				local tx, tz = x + rng:NextNumber(-5, 5), z + rng:NextNumber(-5, 5)
				if room(tx, tz, 1.7, true) then
					put(kind, tx, tz, rng:NextNumber(1.5, 2.3), 1.6)
				end
			end
		end
	end
	folder.Parent = m
	-- islands in the sky round the lobby (they float up and down, client/LobbyLife)
	local sky = Instance.new("Model")
	sky.Name = "Islands"
	for i, land in { { 28, 265, 22, 1.7 }, { 75, 300, 46, 2.3 }, { 118, 262, 14, 1.4 }, { 160, 310, 40, 2 }, { 206, 280, 52, 1.6 }, { 250, 305, 26, 2.4 }, { 296, 262, 40, 1.5 }, { 335, 300, 34, 2 } } do
		local base = Config.ring(land[1], land[2]) * cfn(0, land[3], 0) * CFrame.Angles(0, i, 0)
		local size = land[4]
		local isle = Instance.new("Model")
		isle.Name = "Island"
		prop("LandIsle", base, {}, isle, size)
		for t = 1, 3 do
			local a = t * 2.1 + i
			Nature.plant(isle, ({ "Cherry", "Broad", "Fir" })[(i + t) % 3 + 1], base * cfn(math.cos(a) * 5 * size, 1 * size, math.sin(a) * 5 * size), 9 * size + t * 2)
		end
		Nature.plant(isle, "Bush", base * cfn(0, 1 * size, 0), 3 * size)
		isle.WorldPivot = base
		isle.Parent = sky
	end
	sky.Parent = m
end

-- Round place with the auras, the crates, the walls and screens of the platform
local function extras(m: Model)
	local a = Config.Auras
	plinth(m, a, 6, hex("7a5cff"))
	prop("Crystal", a * cfn(0, 0.8, 0), { Rock = STAND, Glow = hex("a06bff") }, m, 2.1, true).Name = "Crystal"
	for _, stand in Config.stands("Auras") do
		prop("Table", stand * cfn(0, -1.75, 0), { Base = STAND, Panel = hex("7a5cff") }, m, v3(0.72, 0.53, 0.72), true, { Base = true, Panel = true })
		person(m, stand, 1.6, 7)
	end
	house(m, "LandStage", Config.CrateMiddle * cfn(-3.5, 0, 13))
	for i, base in Config.Crates do -- the crates float over these, Crates.luau on the client makes them
		local color = ({ hex("b9bfd0"), hex("4fd68a"), hex("3fb8ff"), hex("a855ff"), hex("ffae2e"), hex("ff4a5e") })[i]
		plinth(m, base * cfn(0, if i > 3 then 0 else 0.2, 0), 4.3, color)
		hidden(part(m, v3(5.8, 5.6, 4.4), base * cfn(0, 3.7, 0), WHITE, BLOCK, "CrateBlock"))
	end
	for i, base in Config.Offers do
		local colors = { hex("ff9a1e"), hex("c84dff"), hex("4fc8ff") }
		plinth(m, base, 5.4, colors[i])
		prop("Table", base * cfn(0, 0.7, 0), { Base = STAND, Panel = colors[i] }, m, v3(1.1, 0.7, 1.1), true, { Base = true, Panel = true })
		person(m, base * cfn(0, 3, 0), 2, 9)
	end
	for i = 0, 7 do
		local pylon = prop("Pylon", Config.ring(22.5 + i * 45, Config.WallAt) * cfn(0, 0.4, 0), { Post = hex("2e3347"), Glow = hex("4fe6ff") }, m, 0.95, true)
		pylon.Name = "Pylon" .. i
	end
	for i = 1, 3 do
		local screen = prop("Screen", Config.screen(i), { Frame = hex("2a3150"), Glow = Config.MapColors[i] }, m, 1)
		screen.Name = "Screen" .. i
	end
end

local function pad(m: Model)
	local o = cfn(Config.Origin)
	local folder = Instance.new("Model")
	folder.Name = "Pad"
	-- you walk on invisible discs, the model has only a box round it
	disc(folder, o, 0, -0.5, 0, Config.PadRadius + 2.8, 1.4, INK, "PadEdge").Transparency = 1
	disc(folder, o, 0, -0.4, 0, Config.PadRadius - 0.6, 1.72, WHITE, "PadTop").Transparency = 1
	prop("Pad", o, { Base = hex("2e3347"), Top = WHITE, Rays = hex("ccd9f2") }, folder)
	disc(folder, o, 0, 1.2, 0, 4, 0.7, INK, "Middle")
	folder.Parent = m
end

function Builder.build(): Model
	local model = Instance.new("Model")
	model.Name = "Lobby"
	model.ModelStreamingMode = Enum.ModelStreamingMode.Persistent
	ground(model)
	pad(model)
	extras(model)
	for name, info in Config.Sections do
		local section = Instance.new("Model")
		section.Name = name
		local base = Config.section(name)
		house(section, "House" .. name, base)
		fill[name](section, base, info)
		for _, side in { -1, 1 } do
			light(section, base * cfn(side * 16, 12, 6), hex("ffe9c4"), 0.8, 34)
		end
		section.WorldPivot = base
		section.Parent = model
	end
	gardens(model)
	for i = 1, 5 do
		local spawnPoint = Instance.new("SpawnLocation")
		spawnPoint.Anchored = true
		spawnPoint.CanCollide = false
		spawnPoint.CanQuery = false
		spawnPoint.Transparency = 1
		spawnPoint.Neutral = true
		spawnPoint.Duration = 0
		spawnPoint.Size = v3(6, 1, 6)
		spawnPoint.CFrame = Config.Spawn * cfn((i - 3) * 7, 0.9, 0)
		spawnPoint.Parent = model
	end
	model.Parent = workspace
	workspace.GlobalWind = v3(5, 0, 3) -- grass and leaves move
	return model
end

return Builder
