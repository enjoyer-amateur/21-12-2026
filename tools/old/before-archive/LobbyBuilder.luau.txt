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
	task.spawn(function() -- the clothes come a little later than the buildings, nobody has to wait for a statue
		local model = ModelLib.figure(id)
		model:ScaleTo(size)
		model:PivotTo(base * cfn(0, 2.8 * size, 0))
		model.Parent = parent
	end)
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
fill.Ranks = function(m, base) -- on the three pedestals
	figure(m, "ember", base * cfn(0, 8.38, 7.5), 1.42)
	figure(m, "tempest", base * cfn(11.6, 6.38, 4.6), 1.3)
	figure(m, "clockwork", base * cfn(-11.6, 5.18, 4.6), 1.3)
end
fill.Bank = function(m, base) -- warm light in the open vault
	light(m, base * cfn(-7, 13, 11), hex("ffd27a"), 1.6, 20)
end
fill.Daily = function(m, _, info) -- the present itself is made by Lobby.client, because it turns
	prop("Table", Config.Gift, { Base = STAND, Panel = info.color }, m, v3(2.3, 0.42, 2.3), true, { Base = true, Panel = true })
	hidden(part(m, v3(12, 16, 12), Config.Gift * cfn(0, 9, 0), WHITE, BLOCK, "GiftBlock"))
end
fill.Range = function(m, base, info)
	for i, kind in { "LandHay", "LandWall", "LandTyres", "LandWall", "LandHay" } do -- things to fly around and through
		local kinds = { LandHay = "LandLaneHay", LandWall = "LandLaneWall", LandTyres = "LandLaneTyres" }
		house(m, (kinds :: any)[kind], base * cfn(({ 9.5, 0, 12, -14, 6 })[i], 0, ({ 51, 78, 104, 118, 139 })[i]), 1.15) -- away from the targets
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
	local model = house(parent, "LandLamp", base)
	local glow = Instance.new("PointLight")
	glow.Color = hex("ffdf9e")
	glow.Brightness = 0.6
	glow.Range = 24
	glow.Parent = model:FindFirstChild("LandLamp_Glow")
end

-- Fence with an invisible wall over it, from one point to another (seen from the middle). It follows the ground.
local ground0: (number, number) -> number
local function fence(m: Instance, x0: number, z0: number, x1: number, z1: number)
	local a, b = v3(x0, 0, z0), v3(x1, 0, z1)
	local long = (b - a).Magnitude
	local pieces = math.max(1, math.round(long / 12))
	local wide = long / pieces
	for i = 1, pieces do
		local at = a:Lerp(b, (i - 0.5) / pieces)
		local base = CFrame.lookAt(Config.Origin + at, Config.Origin + at + (b - a):Cross(Vector3.yAxis)) + v3(0, math.max(ground0(at.X, at.Z) - 1.2, 0), 0)
		prop("LandFence", base, {}, m, v3(wide / 12, 1, 1))
	end
	local stop = hidden(part(m, v3(long, 70, 1.2), CFrame.lookAt(Config.Origin + (a + b) / 2, Config.Origin + (a + b) / 2 + (b - a):Cross(Vector3.yAxis)) * cfn(0, 35, 0), WHITE, BLOCK, "InvisibleWall"))
	stop.CanQuery = false
end

local function ground(m: Model)
	local o = cfn(Config.Origin)
	local R = Config.WallRadius
	disc(m, o, 0, -4.2, 0, R + 3, 4.12, hex("5f9440"), "Earth").Material = Enum.Material.Grass
	hidden(disc(m, o, 0, -3.6, 0, R + 3, 4, WHITE, "Walk")).CanQuery = true -- you walk on this one, everything flat lies on it
	house(m, "LandGround", o * HALF)
	-- benches on the plaza, lamps behind the kerb
	for _, angle in { 22.5, 67.5, 112.5, 247.5, 292.5, 337.5 } do
		house(m, "LandBench", Config.ring(angle, 60.5) * cfn(0, 0.42, 0))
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
	for _, side in { -1, 1 } do -- nobody walks round the range into the lane
		fence(m, side * 31.2, -141, side * 46.5, -160)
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

ground0 = function(x: number, z: number): number
	return if z < -142 then bank(x, z) else 0
end

-- Things a crown must not grow into: the buildings (their real size) and everything that stands free. x, z from the middle.
local boxes: { { any } } = {}
local rounds: { Vector3 } = {}
local function measure()
	for name in Config.Sections do
		local x0, x1, z0, z1 = 1e9, -1e9, 1e9, -1e9
		for _, b in Data.Solids["House" .. name] or {} do
			local turned = math.abs(b[7]) > 0.02
			local w, d = if turned then math.max(b[4], b[6]) / 2 else b[4] / 2, if turned then math.max(b[4], b[6]) / 2 else b[6] / 2
			x0, x1, z0, z1 = math.min(x0, b[1] - w), math.max(x1, b[1] + w), math.min(z0, b[3] - d), math.max(z1, b[3] + d)
		end
		table.insert(boxes, { Config.section(name) * HALF * cfn((x0 + x1) / 2, 0, (z0 + z1) / 2), (x1 - x0) / 2 + 2.2, (z1 - z0) / 2 + 2.2 })
	end
	local function free(at: Vector3, radius: number)
		local d = at - Config.Origin
		table.insert(rounds, v3(d.X, radius, d.Z))
	end
	free(Config.Auras.Position, 15)
	free((Config.CrateMiddle * cfn(-3.5, 0, 7)).Position, 26)
	for _, offer in Config.Offers do
		free(offer.Position, 7)
	end
	for _, spot in Config.Lamps do
		free(Config.ring(spot[1], spot[2]).Position, 1.6)
	end
	for i = 1, 3 do
		free(Config.screen(i).Position, 11)
	end
end
-- Is there room for something this wide?
local function clear(x: number, z: number, wide: number): boolean
	local at = Config.Origin + v3(x, 0, z)
	for _, b in boxes do
		local p = b[1]:PointToObjectSpace(at)
		local dx, dz = math.max(math.abs(p.X) - b[2], 0), math.max(math.abs(p.Z) - b[3], 0)
		if dx * dx + dz * dz < wide * wide then
			return false
		end
	end
	for _, r in rounds do
		if (r.X - x) ^ 2 + (r.Z - z) ^ 2 < (r.Y + wide) ^ 2 then
			return false
		end
	end
	return true
end
Builder.clear = clear

local function gardens(m: Model)
	measure()
	-- fountains stand in the grass: it grows up to their rim, but not through the water
	local pools = {}
	for i, angle in { 45, 315 } do
		pools[i] = Config.ring(angle, 79).Position - Config.Origin
	end
	Nature.grass(Config.WallRadius, function(x, z)
		for _, pool in pools do
			if (x - pool.X) ^ 2 + (z - pool.Z) ^ 2 < 7.7 ^ 2 then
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
	-- need: distance to other plants, wide: radius of the crown
	local function room(x: number, z: number, need: number, edge: boolean?, wide: number?): boolean
		local away = math.sqrt(x * x + z * z)
		if away > Config.WallRadius - 6 or (math.abs(x) < 46 and z < -128) then
			return false
		end
		local here = lawn(x, z)
		if here == 0 or (here == 2 and not edge) or not clear(x, z, wide or 1) then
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
		local crown = Nature.wide(kind)
		put(kind, x, z, big, 7)
		local around = rng:NextNumber(0, 6.28)
		for k = 1, trees do
			local small = big * rng:NextNumber(0.62, 0.82)
			local a, far = around + k * 2.2, (big + small) * crown * 0.9 + rng:NextNumber(0, 2.5)
			local tx, tz = x + math.cos(a) * far, z + math.sin(a) * far
			if room(tx, tz, 6, false, small * crown) then
				put(kind, tx, tz, small, 6)
			end
		end
		if rng:NextNumber() < 0.55 then
			local a = rng:NextNumber(0, 6.28)
			local tx, tz = x + math.cos(a) * 7, z + math.sin(a) * 7
			if room(tx, tz, 4, false, 4) then
				table.insert(used, v3(tx, 4, tz))
				core(prop("LandBoulder" .. rng:NextInteger(1, 3), cfn(Config.Origin + v3(tx, -0.4, tz)) * CFrame.Angles(0, a * 5, 0), {}, folder, rng:NextNumber(0.6, 1.05), true), 0.74, 0.85)
			end
		end
		local flower = FLOWERS[rng:NextInteger(1, 4)]
		for k = 1, 11 do
			local a, far = rng:NextNumber(0, 6.28), rng:NextNumber(3, 13)
			local tx, tz = x + math.cos(a) * far, z + math.sin(a) * far
			if room(tx, tz, 2, false, 3) then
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
		house(folder, "LandFountain", base, 0.89).Name = "Fountain"
		local at = base.Position - Config.Origin
		table.insert(used, v3(at.X, 13, at.Z))
		for _, side in { -1, 1 } do
			local tree = Config.ring(angle + side * 19, 80).Position - Config.Origin
			group(tree.X, tree.Z, "Cherry", 17, 0)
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
		local tree = Config.ring(angle + (if angle == 112 then 15 else -15), 79).Position - Config.Origin
		group(tree.X, tree.Z, "Cherry", 18, 0)
	end
	-- behind and between the buildings
	for i = 1, 30 do
		for try = 1, 240 do -- first a big one, smaller when there is no room for its crown
			local a, far = rng:NextNumber(0, 6.28), math.sqrt(rng:NextNumber(112 ^ 2, 167 ^ 2))
			local x, z = math.sin(a) * far, -math.cos(a) * far
			local kind = if i % 5 < 2 then "Fir" elseif i % 5 < 4 then "Broad" else "Cherry"
			local big = if kind == "Fir" then rng:NextNumber(30, 40) elseif kind == "Broad" then rng:NextNumber(22, 29) else rng:NextNumber(18, 23)
			big *= 1 - 0.45 * try / 240
			if room(x, z, 14, false, big * Nature.wide(kind)) then
				group(x, z, kind, big, 2)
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
	for i = 1, 4 do -- light towers, they lean to the platform
		house(m, "LandTower", Config.ring(i * 90 - 45, Config.TowerAt) * cfn(0, 0.3, 0) * CFrame.Angles(0, -math.pi / 2, 0)).Name = "Tower" .. i
	end
	for i = 1, 3 do
		local screen = prop("Screen", Config.screen(i), { Frame = hex("2a3150"), Glow = Config.MapColors[i] }, m, 1)
		screen.Name = "Screen" .. i
	end
end

local function pad(m: Model)
	house(m, "LandPad", cfn(Config.Origin) * HALF).Name = "Pad"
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
		if name == "Range" then -- glass and steel close the front, nobody walks in
			house(section, "LandFront", base)
		end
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
