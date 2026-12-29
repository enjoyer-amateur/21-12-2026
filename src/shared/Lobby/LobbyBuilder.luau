--!strict
-- Builds THE ARCHIVE when the server starts. The models come from tools/models/lobby5 (Blender), LobbyData says where they stand.
-- Everything that moves or is far away (sky, islands, crystals, rings, books) is made on the client: client/LobbyLife.
-- Change it here, not in Studio. ModelBuilder must have run before.
local Config = require(script.Parent.LobbyConfig)
local Data = require(script.Parent.LobbyData)
local ModelLib = require(script.Parent.Parent.ModelLib)
local Nature = require(script.Parent.Nature)
local hex = Color3.fromHex
local v3, cfn = Vector3.new, CFrame.new
local BLOCK, CYL = Enum.PartType.Block, Enum.PartType.Cylinder
local WHITE = hex("f4f6fb")
local UP = CFrame.Angles(0, 0, math.pi / 2) -- turns a cylinder so it stands
local HALF = CFrame.Angles(0, math.pi, 0) -- models look to +Z, places look to -Z
local STAND, PANEL = hex("2b2740"), hex("4a4366")
local prop = ModelLib.prop
local OLD = { Base = "ArcGrime", Panel = "ArcRust", Disc = "ArcGrime" } -- store textures for the tables
local HOUSES = { "Armory", "Lab", "Studio", "Range", "Ranks", "Daily", "Bank" }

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
local function hidden(p: BasePart): BasePart
	p.Transparency = 1
	p.CastShadow = false
	p.CanTouch = false
	return p
end
-- Standing cylinder. y is the bottom.
local function disc(parent: Instance, base: CFrame, x: number, y: number, z: number, radius: number, height: number, name: string): BasePart
	return hidden(part(parent, v3(height, radius * 2, radius * 2), base * cfn(x, y + height / 2, z) * UP, WHITE, CYL, name))
end
-- Seen from the middle of the platform, turn in degrees: the front of the model (+Z) looks there
local function at(x: number, y: number, z: number, turn: number): CFrame
	return cfn(Config.Origin + v3(x, y, z)) * CFrame.Angles(0, math.rad(turn), 0) * HALF
end
Builder.at = at

-- A model with the shapes you bump into
local function put(parent: Instance, name: string, base: CFrame, scale: Vector3?, solid: string?): Model
	local model = prop(name, base, {}, parent, scale)
	local s = scale or Vector3.one
	for _, b in Data.Solids[solid or name] or {} do
		hidden(part(model, v3(b[4], b[5], b[6]) * s, base * HALF * cfn(v3(b[1], b[2], b[3]) * s) * CFrame.Angles(0, b[7], 0), WHITE, BLOCK, "Solid"))
	end
	return model
end

-- Somebody or something on a stand: you can't walk through it
local function person(parent: Instance, base: CFrame, radius: number, height: number)
	disc(parent, base, 0, 0, 0, radius, height, "Figure")
end
-- The foot of a floating table. The turning top and its lights are made by Lobby.client, in the colour of the rarity.
local function tables(m: Model, kind: string, info: any)
	for _, stand in Config.stands(kind) do
		ModelLib.wear(prop("Table", stand * cfn(0, -Config.FootHeight, 0), { Base = STAND:Lerp(WHITE, 0.22), Panel = info.color:Lerp(PANEL, 0.6):Lerp(WHITE, 0.25) }, m, v3(1, Config.FootHeight / 3.28, 1), true, { Base = true, Panel = true }), OLD)
		person(m, stand, if kind == "Rifles" then 2.6 else 1.8, 4)
	end
end
local function figure(parent: Instance, id: string, base: CFrame, size: number, light: Color3?)
	task.spawn(function() -- the clothes come a little later than the houses, nobody has to wait for a statue
		local model = ModelLib.figure(id)
		if light then -- a figure made of light
			for _, p in model:GetDescendants() do
				if p:IsA("BasePart") then
					p.Material, p.Color, p.Transparency, p.CastShadow = Enum.Material.Neon, light, 0.45, false
				end
			end
		end
		model:ScaleTo(size)
		model:PivotTo(base * cfn(0, 2.8 * size, 0))
		model.Parent = parent
	end)
	person(parent, base, 1.5 * size, 5.4 * size)
end

local fill: { [string]: (Model, any) -> () } = {}
fill.Armory = function(m, info)
	tables(m, "Rifles", info)
end
fill.Lab = function(m, info)
	tables(m, "Bullets", info)
end
fill.Studio = function(m)
	for _, stand in Config.stands("Players") do
		person(m, stand, 1.7, 8)
	end
	figure(m, "tempest", Config.on("Studio", 0, 1.7, -19), 2.35, hex("9a6bff")) -- floats in the gate of light
end
fill.Ranks = function(m) -- on the three pedestals, behind them the angel (Creator Store 15603344661, kept in ServerStorage.Nature)
	figure(m, "ember", Config.on("Ranks", 0, 8.2, 2.2), 1.42)
	figure(m, "tempest", Config.on("Ranks", 10.6, 6.6, 1), 1.25)
	figure(m, "clockwork", Config.on("Ranks", -10.6, 5.4, 1), 1.25)
	Nature.plant(m, "Angel", Config.on("Ranks", 0, 9.4, -14.5), 15.5, true, hex("ffd48a"))
end
fill.Daily = function(m)
	hidden(part(m, v3(9, 16, 9), Config.Gift * cfn(0, 8, 0), WHITE, BLOCK, "GiftBlock"))
end
fill.Range = function(m, info)
	for side = -1, 1, 2 do -- nobody walks round the gates into the lane
		hidden(part(m, v3(18, 44, 1), Config.on("Range", side * 34.4, 20, 3), WHITE, BLOCK, "InvisibleWall"))
	end
	for i, t in Config.TargetPlaces do
		if t[3] > 0 then
			local place = Config.Targets[i]
			ModelLib.wear(prop("Table", place * cfn(0, -t[3] * Config.Size, 0), { Base = STAND:Lerp(WHITE, 0.22), Panel = info.color:Lerp(PANEL, 0.35):Lerp(WHITE, 0.2), Disc = PANEL:Lerp(WHITE, 0.2), Glow = info.color:Lerp(Color3.new(), 0.3) }, m, v3(1, t[3] * Config.Size / 3.28, 1), true), OLD)
		end
	end
end

-- Floor, balustrades, the walls of arches under the edges
local function ground(m: Model)
	prop("ArcGround", at(0, 0, 0, 0), {}, m)
	local floor = Instance.new("Model")
	floor.Name = "Walk"
	local o = Config.Origin
	for _, b in Data.Walk do -- you walk on these. All of them end at the same height
		hidden(part(floor, v3(b[3], 4, b[4]), cfn(o + v3(b[1], -2, b[2])) * CFrame.Angles(0, math.rad(b[5]), 0), WHITE, BLOCK, "Walk"))
	end
	for _, d in Data.Discs do
		disc(floor, cfn(o), d[1], -4, d[2], d[3], 4, "Walk")
	end
	hidden(part(floor, v3(66, 4, 146), cfn(o + v3(0, -2, -221)), WHITE, BLOCK, "Walk")) -- practice lane
	floor.Parent = m
	local edges = Instance.new("Model")
	edges.Name = "Edges"
	for _, e in Data.Edges do
		local base = at(e[1], 0, e[2], e[3])
		if e[5] > 0 then
			prop(if e[5] == 2 then "ArcRailB" else "ArcRail", base, {}, edges, v3(e[4], 1, 1))
		end
		prop("ArcArcade", base, {}, edges, v3(e[4], 1, 1))
		if not (e[2] < -146 and math.abs(e[1]) < 44) then -- not in front of the practice lane, bullets fly there
			hidden(part(edges, v3(e[4] * 10 + 0.4, 44, 1), base * cfn(0, 20, 0.9), WHITE, BLOCK, "InvisibleWall"))
		end
	end
	edges.Parent = m
end

local TREES = { Cherry = true, Cypress = true, DeadA = true, DeadB = true, DeadC = true } :: { [string]: boolean }
local IVY = hex("8f8a7c") -- dusty, half dead
local function things(m: Model)
	local garden = Instance.new("Model")
	garden.Name = "Garden"
	for _, t in Data.Things do
		local name = t[1]
		local base = at(t[2], t[3], t[4], t[5])
		if name == "Cherry" then
			Nature.plant(garden, "Cherry", base, t[6], true, Config.Lilac)
		elseif name == "Rubble" then -- a heap of bricks from the store
			Nature.plant(m, name, base, 2.6 * t[6], true, WHITE)
			hidden(part(m, v3(4.6, 1.6, 4.6) * t[6], base * cfn(0, 0.8 * t[6], 0), WHITE, BLOCK, "Rubble"))
		elseif TREES[name] then
			prop("Arc" .. name, base, {}, garden, Vector3.one * t[6])
		else
			put(m, "Arc" .. name, base, v3(t[6], t[7], t[8])).Name = name
		end
	end
	for _, t in Data.Ivy do -- hangs from walls and edges, y is its top
		Nature.plant(garden, "Ivy", at(t[1], t[2], t[3], t[4]) * cfn(0, 0, -0.5 * t[5]), 13.8 * t[5], true, IVY)
	end
	garden.Parent = m
end

local function extras(m: Model)
	for i, base in Config.Crates do -- the crates float over these, Crates.luau on the client makes them
		local color = ({ hex("b9bfd0"), hex("4fd68a"), hex("3fb8ff"), hex("a855ff"), hex("ffae2e"), hex("ff4a5e") })[i]
		prop("ArcPlinthR", base, { Glow = color }, m)
		hidden(part(m, v3(5.8, 5.6, 4.4), base * cfn(0, 3.7, 0), WHITE, BLOCK, "CrateBlock"))
	end
	for _, base in Config.Offers do
		person(m, base, 2, 9)
	end
	for i = 1, 3 do
		prop("ArcScreen", Config.screen(i), { Glow = Config.MapColors[i] }, m).Name = "Screen" .. i
	end
	local n = 0
	for _, claw in m:GetChildren() do -- the client colours their light
		if claw.Name == "Claw" then
			n += 1
			claw.Name = "Tower" .. n
		end
	end
end

function Builder.build(): Model
	local model = Instance.new("Model")
	model.Name = "Lobby"
	model.ModelStreamingMode = Enum.ModelStreamingMode.Persistent
	ground(model)
	things(model)
	extras(model)
	for _, name in HOUSES do
		local info = Config.Sections[name]
		local section = Instance.new("Model")
		section.Name = name
		local base = Config.section(name)
		put(section, "Arc" .. name, base)
		if fill[name] then
			fill[name](section, info)
		end
		section.WorldPivot = base
		section.Parent = model
	end
	for i = 1, 5 do
		local spawnPoint = Instance.new("SpawnLocation")
		spawnPoint.Anchored = true
		spawnPoint.CanCollide = false
		spawnPoint.CanQuery = false
		spawnPoint.Transparency = 1
		spawnPoint.Neutral = true
		spawnPoint.Duration = 0
		spawnPoint.Size = v3(6, 1, 6)
		spawnPoint.CFrame = Config.Spawn * cfn((i - 3) * 6, 0.9, 0)
		spawnPoint.Parent = model
	end
	model.Parent = workspace
	workspace.GlobalWind = v3(1.8, 0, 0.9) -- the lobby has its own breath (client/Wind)
	return model
end

return Builder
