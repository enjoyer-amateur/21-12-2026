--!strict
-- Builds the lobby when the server starts, from the 3D models in ModelLib. Only floors, steps and paths are parts.
-- Change it here, not in Studio. ModelBuilder must have run before.
-- Bright and simple. No LEGO studs here, those are only for the HUD.
local Config = require(script.Parent.LobbyConfig)
local ModelLib = require(script.Parent.Parent.ModelLib)
local Nature = require(script.Parent.Nature)
local hex = Color3.fromHex
local v3, cfn = Vector3.new, CFrame.new
local BLOCK, CYL, BALL = Enum.PartType.Block, Enum.PartType.Cylinder, Enum.PartType.Ball
local WHITE, INK, SAND, STONE = hex("f4f6fb"), hex("2b2e3b"), hex("e9dcc0"), hex("cfd5e2")
local FONT = Font.new("rbxasset://fonts/families/LuckiestGuy.json")
local UP = CFrame.Angles(0, 0, math.pi / 2) -- turns a cylinder so it stands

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
-- Block. y is the bottom.
local function block(parent: Instance, base: CFrame, x: number, y: number, z: number, w: number, h: number, d: number, color: Color3, name: string?): Part
	return part(parent, v3(w, h, d), base * cfn(x, y + h / 2, z), color, BLOCK, name)
end
local function decoration(p: BasePart)
	p.CanCollide = false
	p.CanTouch = false
	p.CanQuery = false
	p.CastShadow = false
end
local prop = ModelLib.prop
local S = 1 / Config.Size -- models have their final size, sections grow afterwards

-- pixels: detail of the text. Sections get bigger afterwards, so theirs is lower.
local function sign(parent: Instance, base: CFrame, y: number, z: number, info: any, pixels: number?)
	local width = #info.title * 1.9 + 9
	prop("Sign", base * cfn(0, y, z), { Back = info.dark, Face = info.color }, parent, v3(width / 30, 0.75, 0.8))
	local face = part(parent, v3(width - 1, 5, 0.1), base * cfn(0, y + 3, z - 0.93), WHITE, BLOCK, "SignText")
	face.Transparency = 1
	decoration(face)
	local gui = Instance.new("SurfaceGui")
	gui.Face = Enum.NormalId.Front
	gui.SizingMode = Enum.SurfaceGuiSizingMode.PixelsPerStud
	gui.PixelsPerStud = pixels or 24 / Config.Size
	gui.LightInfluence = 0.3
	gui.Parent = face
	local icon = Instance.new("ImageLabel")
	icon.Name = "Icon"
	icon:SetAttribute("Icon", info.icon) -- Lobby.client fills it
	icon.BackgroundTransparency = 1
	icon.AnchorPoint = Vector2.new(0, 0.5)
	icon.Position = UDim2.new(0, 16, 0.5, 0)
	icon.Size = UDim2.fromOffset(104, 104)
	icon.Parent = gui
	local label = Instance.new("TextLabel")
	label.BackgroundTransparency = 1
	label.Position = UDim2.new(0, 122, 0.12, 8)
	label.Size = UDim2.new(1, -136, 0.76, 0)
	label.Text = info.title
	label.FontFace = FONT
	label.TextScaled = true
	label.TextColor3 = Color3.new(1, 1, 1)
	label.Parent = gui
	local stroke = Instance.new("UIStroke")
	stroke.Thickness = 7
	stroke.Parent = label
end

-- Open stall: floor, back wall, two pillars, striped awning, sign, two warm lights under the roof
local function stall(parent: Instance, base: CFrame, info: any, width: number, depth: number)
	block(parent, base, 0, 0, depth / 2 - 6, width - 0.4, 0.4, depth - 0.3, info.color:Lerp(WHITE, 0.55), "Floor")
	prop("Back", base * cfn(0, 0, depth - 6), { Main = info.dark, Inset = info.color:Lerp(info.dark, 0.35) }, parent, v3(width / 54, S, S), true)
	for _, side in { -1, 1 } do
		prop("Pillar", base * cfn(side * (width / 2 - 1.4), 0, -5), { Main = WHITE, Band = info.color }, parent, v3(S, S * 0.88, S), true)
		block(parent, base, side * (width / 2 - 0.5), 0, depth / 2 - 5, 1, 5, depth - 3, info.color, "Side")
		local light = Instance.new("PointLight")
		light.Color = hex("ffe9c4")
		light.Brightness = 0.7
		light.Range = 26
		local holder = part(parent, Vector3.one * 0.5, base * cfn(side * width / 4, 10, 2), WHITE, BLOCK, "Light")
		holder.Transparency = 1
		decoration(holder)
		light.Parent = holder
	end
	local stripes = math.floor(width * Config.Size / 5.4 / 2) * 2 + 1 -- odd, so both ends have the same colour
	for i = 1, stripes do
		local x = (i - (stripes + 1) / 2) * (width / stripes)
		prop("Awning", base * cfn(x, -1.8 * S, depth / 2 - 6.5), { Main = if i % 2 == 0 then WHITE else info.color }, parent, v3(width / stripes / 5.4, S, (depth + 1.5) / 34.5))
	end
	sign(parent, base, 14.2, -6.6, info)
end

local function figure(parent: Instance, id: string, base: CFrame, size: number)
	local model = ModelLib.figure(id)
	model:ScaleTo(size)
	model:PivotTo(base * cfn(0, 2.8 * size, 0))
	model.Parent = parent
end

-- The seven sections ---------------------------------------------------------------
local build: { [string]: (Model, CFrame, any) -> () } = {}
local STAND = hex("333c60")

-- The foot of a spinning table. The turning top and its lights are made by Lobby.client, in the colour of the rarity.
local function tables(m: Model, base: CFrame, kind: string, foot: number, info: any)
	for _, stand in Config.stands(kind) do
		local at = base:ToObjectSpace(stand).Position * S
		prop("Table", base * cfn(at.X, at.Y - foot, at.Z), { Base = STAND, Panel = info.color:Lerp(STAND, 0.35) }, m, v3(S, S * foot * Config.Size / 3.28, S), true, { Base = true, Panel = true })
	end
end
local function shelves(m: Model, base: CFrame, info: any, kind: string)
	stall(m, base, info, 56, 24)
	block(m, base, 0, 0.4, 11, 53, 1.6, 11, info.color:Lerp(WHITE, 0.25), "Step")
	block(m, base, 0, 0.4, 4.7, 53, 0.8, 1.8, WHITE, "Step")
	tables(m, base, kind, 2.6, info)
end

build.Armory = function(m, base, info)
	shelves(m, base, info, "Rifles")
end

build.Lab = function(m, base, info)
	shelves(m, base, info, "Bullets")
end

build.Studio = function(m, base, info)
	stall(m, base, info, 58, 22)
	tables(m, base, "Players", 1.2, info)
	for i, stand in Config.stands("Players") do
		local at = base:ToObjectSpace(stand).Position * S
		local tone = info.color:Lerp(WHITE, if i % 2 == 0 then 0.6 else 0.35)
		prop("Back", base * cfn(at.X, 1.2, 14.7), { Main = WHITE, Inset = tone }, m, v3(6.2 / 54, S * 0.68, S))
	end
end

build.Daily = function(m, base, info)
	-- a present as big as a house, the quest board next to it
	-- (the present itself is made by Lobby.client, because it turns. Here is its table and something to bump into)
	local gift = base * cfn(10.2, 0, 6.5)
	prop("Table", gift, { Base = STAND, Panel = info.color }, m, v3(2.3 * S, 0.42 * S, 2.3 * S), true, { Base = true, Panel = true })
	block(m, gift, 0, 1, 0, 12 * S, 16 * S, 12 * S, WHITE, "GiftBlock").Transparency = 1
	prop("Board", base * cfn(-11, 0, 5), { Frame = hex("8c5c38"), Cork = hex("d8a366"), Paper = hex("fff7db"), Pin = hex("ff4d61") }, m, S * 0.86, true)
	for _, side in { -1, 1 } do
		prop("Pillar", base * cfn(side * 18, 0, 14), { Main = WHITE, Band = info.color }, m, v3(S, S * 1.17, S), true)
	end
	sign(m, base, 17, 14, info)
end

build.Ranks = function(m, base, info)
	stall(m, base, info, 38, 22)
	prop("Podium", base * cfn(0, 0.4, 6), { ["1"] = hex("ffcc40"), ["2"] = hex("d6deeb"), ["3"] = hex("db8f52") }, m, v3(S, S * 0.72, S), true) -- low enough to see the winner under the awning
	figure(m, "agent", base * cfn(0, 0.4 + 4.9 * S, 6), 1.05)
	figure(m, "astro", base * cfn(-11 * S, 0.4 + 3.31 * S, 6), 1.05)
	figure(m, "polar", base * cfn(11 * S, 0.4 + 2.3 * S, 6), 1.05)
	for _, side in { -1, 1 } do
		local at = base * cfn(side * 24, 0, -2)
		prop("Table", at, { Base = STAND, Panel = info.color, Disc = WHITE, Glow = info.color }, m, v3(S, S * 0.5, S), true)
		prop("Trophy", at * cfn(0, 1.25, 0), { Main = hex("ffcc40"), Star = WHITE }, m, S * 0.8)
	end
end

build.Bank = function(m, base, info)
	stall(m, base, info, 40, 22)
	prop("Vault", base * cfn(0, 0.4, 13.2), { Frame = hex("474f66"), Door = hex("ccd4e3"), Wheel = hex("ffcc40") }, m, S * 0.86, true)
	prop("Coins", base * cfn(11.5, 0.4, 5), { Main = hex("ffc933") }, m, S * 0.85)
	prop("Gems", base * cfn(-11.5, 0.4, 5), { Main = hex("66ccff") }, m, S)
end

build.Range = function(m, base, info)
	-- counter at the wall, then a long lane outside the plaza
	local panel = info.color:Lerp(WHITE, 0.15)
	for _, side in { -1, 1 } do
		prop("Back", base * cfn(side * 12, 0, 11.4), { Main = info.dark, Inset = info.color }, m, v3(15 / 54, 3.4 / 20, S * 2), true)
		block(m, base, side * 12, 3.4, 12, 16.3, 0.6, 4.4, WHITE, "CounterTop")
		prop("Pillar", base * cfn(side * 20.5, 0, 12), { Main = WHITE, Band = info.color }, m, v3(S, S * 1.17, S), true)
		for i = 0, 7 do
			prop("Wall", base * cfn(side * 21, 0, 19.5 + i * 14.6) * CFrame.Angles(0, side * math.pi / 2, 0), { Trim = WHITE, Panel = panel }, m, v3(S, S, S), true)
		end
	end
	block(m, base, 0, -4.05, 72, 44, 4, 124, hex("8fd07a"), "LaneFloor")
	for i = -1, 1 do
		prop("Wall", base * cfn(i * 14.67, 0, 129), { Trim = WHITE, Panel = info.dark:Lerp(info.color, 0.4) }, m, v3(S, S * 1.7, S), true)
	end
	for i = 1, 5 do -- things to fly around
		local color = ({ hex("2f80f5"), hex("f7c325"), hex("35bf58"), hex("a24be8"), hex("ff8a1f") })[i]
		prop("Back", base * cfn(if i % 2 == 0 then -7 else 7, 0, 24 + i * 14), { Main = WHITE, Inset = color }, m, v3(9 / 54, (5 + i % 3 * 2) / 20, 1.6), true)
	end
	for i, t in Config.TargetPlaces do
		if t[3] > 0 then
			prop("Table", base * cfn(t[2], 0, 14 + t[1]), { Base = STAND, Panel = info.color, Disc = WHITE, Glow = info.color }, m, v3(S, t[3] / 3.28, S), true)
		end
	end
	sign(m, base, 17, 12, info)
	prop("Board", base * cfn(25, 0, 0) * CFrame.Angles(0, math.pi / 2, 0), { Frame = hex("8c5c38"), Cork = hex("d8a366"), Paper = hex("cfe6ff"), Pin = hex("ff4d61") }, m, 0.5, true)
end

local function lamp(parent: Instance, base: CFrame)
	local model = prop("Lamp", base, { Post = hex("343a4e"), Glow = hex("ffe9b0") }, parent, 1, true)
	local light = Instance.new("PointLight")
	light.Color = hex("ffdf9e")
	light.Brightness = 0.6
	light.Range = 24
	light.Parent = model:FindFirstChild("Lamp_Glow")
end

-- A gate over the path with the name of the zone
local function gate(m: Model, zone: any)
	local model = Instance.new("Model")
	model.Name = "Gate " .. zone.title
	local base = Config.ring(zone.angle, 58)
	for _, side in { -1, 1 } do
		prop("Gate", base * cfn(side * 15.2, 0, 0), { Post = WHITE, Band = zone.color }, model, 1, true)
	end
	sign(model, base, 15.4, 0, zone, 24)
	block(model, base, 0, 17.6, 0.4, 27, 1.6, 1, zone.dark, "Beam")
	model.Parent = m
end

local function plaza(m: Model)
	local o = cfn(Config.Origin)
	local R = Config.WallRadius
	disc(m, o, 0, -4.4, 0, R + 3, 4, hex("7fbf5c"), "Grass")
	disc(m, o, 0, -3.98, 0, 66, 4, hex("dfe4ee"), "InnerGround")
	disc(m, o, 0, -3.8, 0, 46, 4, SAND, "Middle")
	-- one wide path in its own colour to each section, a plain one from the spawn
	-- (edges lie next to the path, not under it: two surfaces close to each other flicker from far away)
	local function path(base: CFrame, wide: number, long: number, color: Color3)
		for _, side in { -1, 1 } do
			block(m, base, side * (wide / 2 + 0.75), -0.9, 0, 1.5, 1.2, long, WHITE, "PathEdge")
		end
		block(m, base, 0, -0.9, 0, wide, 1.35, long, color, "Path")
	end
	for _, info in Config.Sections do
		path(Config.ring(info.angle, 80), 14, 84, info.color:Lerp(WHITE, 0.4))
	end
	path(Config.ring(Config.SpawnAngle, 80), 17, 96, SAND)
	disc(m, Config.Spawn, 0, -3.45, 4, 24, 4, SAND, "Arrival")
	for _, zone in Config.Zones do
		gate(m, zone)
	end
	-- wall, calm colours: each third in the colour of its zone. Open at the practice range.
	local pieces = 56
	local step = 360 / pieces
	local width = 2 * R * math.tan(math.rad(step / 2)) + 0.4
	for i = 0, pieces - 1 do
		local angle = i * step
		local fromRange = math.min(angle, 360 - angle)
		if fromRange > 10 then
			local base = Config.ring(angle, R)
			local color = if angle > 200 then hex("2f80f5") elseif angle < 160 then hex("f7a81f") else hex("35bf58")
			prop("Wall", base, { Trim = WHITE, Panel = color:Lerp(WHITE, 0.2) }, m, v3((width - 0.4) / 19.8, 1, 1))
			local stop = block(m, base, 0, 0, 1, width, 70, 1, WHITE, "InvisibleWall")
			stop.Transparency = 1
			stop.CastShadow = false
			stop.CanQuery = false
		end
	end
	for k = 0, 7 do -- a bench and two lamps in front of every garden
		local angle = 22.5 + k * 45
		if k ~= 3 and k ~= 4 then
			prop("Bench", Config.ring(angle, 66), { Wood = hex("d99a5c"), Leg = hex("343a4e") }, m, 1, true)
			lamp(m, Config.ring(angle - 8, 70))
			lamp(m, Config.ring(angle + 8, 70))
		end
	end
end

-- Is this spot free for plants? x, z from the middle of the lobby
local clear: { { CFrame | number } } = {}
local function free(x: number, z: number, extra: number): boolean
	local away = math.sqrt(x * x + z * z)
	if away < 68 + extra or away > Config.WallRadius - 5 then
		return false
	end
	local spot = Config.Origin + v3(x, 0, z)
	for _, c in clear do -- place, half width, front, back
		local at = (c[1] :: CFrame):PointToObjectSpace(spot)
		if math.abs(at.X) < (c[2] :: number) + extra and at.Z > (c[3] :: number) - extra and at.Z < (c[4] :: number) + extra then
			return false
		end
	end
	return true
end

local function gardens(m: Model)
	for _, info in Config.Sections do
		table.insert(clear, { Config.ring(info.angle, 80), 9, -45, 45 }) -- path
	end
	for name in Config.Sections do
		if name ~= "Range" then
			table.insert(clear, { Config.section(name), 40, -11, 27 })
		else
			table.insert(clear, { Config.section(name), 34, -14, 60 })
		end
	end
	table.insert(clear, { Config.ring(Config.SpawnAngle, 80), 11, -50, 50 })
	table.insert(clear, { Config.Spawn * cfn(0, 0, 4), 25, -25, 25 })
	table.insert(clear, { Config.Auras, 16, -16, 16 })
	table.insert(clear, { Config.CrateMiddle, 27, -10, 21 })
	table.insert(clear, { Config.Offers[2], 17, -10, 9 })
	Nature.grass(Config.WallRadius, function(x, z)
		return free(x, z, 3)
	end)

	local folder = Instance.new("Model")
	folder.Name = "Garden"
	local rng = Random.new(7) -- the same garden every time
	local used: { Vector3 } = {}
	-- tries spots until the plant has room
	local function scatter(kind: string, count: number, from: number, to: number, low: number, high: number, room: number)
		for _ = 1, count do
			for _ = 1, 40 do
				local a, away = rng:NextNumber(0, math.pi * 2), math.sqrt(rng:NextNumber(from * from, to * to))
				local spot = v3(math.sin(a) * away, 0, -math.cos(a) * away)
				local ok = free(spot.X, spot.Z, math.min(room, 5))
				for _, other in used do
					if ok and v3(other.X - spot.X, 0, other.Z - spot.Z).Magnitude < math.max(room, other.Y) then
						ok = false
					end
				end
				if ok then
					table.insert(used, v3(spot.X, room, spot.Z))
					Nature.plant(folder, kind, cfn(Config.Origin + spot) * CFrame.Angles(0, rng:NextNumber(0, 6.28), 0), rng:NextNumber(low, high))
					break
				end
			end
		end
	end
	-- gardens in front: two fountains, two crystal places, the rest cherry trees
	for k = 0, 7 do
		local base = Config.ring(22.5 + k * 45, 84)
		if k == 1 or k == 6 then
			prop("Fountain", base, { Stone = hex("e6e9f2"), Water = hex("6fd0ff") }, folder, 0.95, true).Name = "Fountain"
			table.insert(used, v3(base.X - Config.Origin.X, 11, base.Z - Config.Origin.Z))
		elseif k ~= 3 and k ~= 4 then
			Nature.plant(folder, "Cherry", base * CFrame.Angles(0, k * 1.3, 0), 24)
			table.insert(used, v3(base.X - Config.Origin.X, 9, base.Z - Config.Origin.Z))
			for _, side in { -1, 1 } do
				local glow = if k % 2 == 0 then hex("8f7bff") else hex("4fd8ff")
				prop("Crystal", base * cfn(side * 8, 0, -4) * CFrame.Angles(0, side + k, 0), { Rock = hex("6b7183"), Glow = glow }, folder, 1.1).Name = "Crystal"
			end
		end
	end
	scatter("Cherry", 5, 128, 150, 19, 24, 13)
	scatter("Broad", 9, 135, 162, 22, 29, 13)
	scatter("Fir", 16, 150, 168, 30, 42, 9)
	for _ = 1, 10 do
		local a = rng:NextNumber(0, 6.28)
		local spot = v3(math.sin(a), 0, -math.cos(a)) * rng:NextNumber(90, 165)
		if free(spot.X, spot.Z, 2) then
			prop("Rock", cfn(Config.Origin + spot) * CFrame.Angles(0, a * 5, 0), { Main = hex("8d93a3") }, folder, rng:NextNumber(0.8, 1.8), true)
		end
	end
	scatter("Bush", 34, 70, 168, 2.6, 4.4, 5)
	scatter("RedBush", 12, 70, 160, 2.4, 3.6, 5)
	scatter("Flower1", 16, 69, 160, 1.4, 2, 2.4)
	scatter("Flower2", 18, 69, 160, 1.8, 2.6, 2)
	scatter("Flower3", 16, 69, 160, 1.8, 2.6, 2)
	scatter("Flower4", 16, 69, 160, 1.6, 2.4, 2.4)
	scatter("Tuft", 40, 69, 168, 1.2, 2, 2.6)
	-- planters and flags where people walk
	for _, info in Config.Sections do
		for _, side in { -1, 1 } do
			local at = Config.ring(info.angle, 68) * cfn(side * 12.5, 0, 0)
			prop("Planter", at, { Pot = hex("e9dcc0"), Soil = hex("6b4a34") }, folder, 0.8, true)
			Nature.plant(folder, if side < 0 then "RedBush" else "Bush", at * cfn(0, 2, 0), 2.6)
			prop("Flag", Config.ring(info.angle, 100) * cfn(side * 11.5, 0, 0) * CFrame.Angles(0, if side < 0 then math.pi else 0, 0), { Pole = WHITE, Cloth = info.color, Mark = WHITE }, folder, 0.9)
		end
	end
	folder.Parent = m
	-- islands in the sky round the lobby
	local sky = Instance.new("Model")
	sky.Name = "Islands"
	for i, land in { { 28, 265, 18, 1.7 }, { 75, 300, 46, 2.3 }, { 118, 262, 4, 1.4 }, { 160, 310, 34, 2 }, { 206, 280, 52, 1.6 }, { 250, 305, 12, 2.4 }, { 296, 262, 40, 1.5 }, { 335, 300, 26, 2 } } do
		local base = Config.ring(land[1], land[2]) * cfn(0, land[3], 0) * CFrame.Angles(0, i, 0)
		local size = land[4]
		prop("Island", base, { Rock = hex("8b7a68"), Grass = hex("6fb04a") }, sky, size)
		for t = 1, 3 do
			local a = t * 2.1 + i
			Nature.plant(sky, ({ "Cherry", "Broad", "Fir" })[(i + t) % 3 + 1], base * cfn(math.cos(a) * 5 * size, 0.8 * size, math.sin(a) * 5 * size), 9 * size + t * 2)
		end
		Nature.plant(sky, "Bush", base * cfn(0, 0.8 * size, 0), 3 * size)
	end
	sky.Parent = m
end

-- Round place with the auras, the crates, the walls and screens of the platform
local function extras(m: Model)
	local a = Config.Auras
	disc(m, a, 0, -0.5, 0, 15.5, 1.1, STAND, "AuraFloor")
	disc(m, a, 0, -0.4, 0, 14.8, 1.15, WHITE, "AuraFloor")
	disc(m, a, 0, 0.6, 0, 5, 0.5, hex("7a5cff"), "AuraMiddle")
	prop("Crystal", a * cfn(0, 1.1, 0), { Rock = STAND, Glow = hex("a06bff") }, m, 2.1).Name = "Crystal"
	for _, stand in Config.stands("Auras") do
		prop("Table", stand * cfn(0, -1.5, 0), { Base = STAND, Panel = hex("7a5cff") }, m, v3(0.72, 0.46, 0.72), true, { Base = true, Panel = true })
	end
	-- the stage for the best three, with a step in front and a gold edge
	local mid, high = Config.CrateMiddle, Config.CrateStage
	block(m, mid, -3.5, -0.5, 13, 40, high + 0.3, 10.6, STAND, "CrateStage")
	block(m, mid, -3.5, high - 0.2, 13, 39.2, 0.2, 9.8, hex("f4f6fb"), "CrateStage")
	block(m, mid, -3.5, high - 0.75, 7.6, 40.3, 0.35, 0.4, hex("ffc93c"), "CrateEdge")
	block(m, mid, -3.5, -0.5, 6.4, 30, high / 2 + 0.5, 2.6, hex("4a5580"), "CrateStep")
	for i, base in Config.Crates do -- the crates float over these, Crates.luau on the client makes them
		local color = ({ hex("b9bfd0"), hex("4fd68a"), hex("3fb8ff"), hex("a855ff"), hex("ffae2e"), hex("ff4a5e") })[i]
		disc(m, base, 0, -0.5, 0, 4.3, 1.1, STAND, "CrateFloor")
		disc(m, base, 0, -0.4, 0, 3.8, 1.2, color, "CrateFloor")
		disc(m, base, 0, -0.3, 0, 3.1, 1.25, WHITE, "CrateFloor")
		block(m, base, 0, 0.9, 0, 5.8, 5.6, 4.4, WHITE, "CrateBlock").Transparency = 1
	end
	for i, base in Config.Offers do
		local colors = { hex("ff9a1e"), hex("c84dff"), hex("4fc8ff") }
		disc(m, base, 0, -0.5, 0, 5.4, 1.1, STAND, "OfferFloor")
		disc(m, base, 0, -0.4, 0, 4.9, 1.15, colors[i], "OfferFloor")
		prop("Table", base * cfn(0, 0.7, 0), { Base = STAND, Panel = colors[i] }, m, v3(1.1, 0.7, 1.1), true, { Base = true, Panel = true })
	end
	for i = 0, 7 do
		local pylon = prop("Pylon", Config.ring(22.5 + i * 45, Config.WallAt), { Post = hex("2e3347"), Glow = hex("4fe6ff") }, m, 0.95, true)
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
	plaza(model)
	pad(model)
	extras(model)
	for name, info in Config.Sections do
		local section = Instance.new("Model")
		section.Name = name
		local base = Config.section(name)
		build[name](section, base, info)
		section.WorldPivot = base
		section:ScaleTo(Config.Size)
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
		spawnPoint.CFrame = Config.Spawn * cfn((i - 3) * 7, 0.6, 0)
		spawnPoint.Parent = model
	end
	model.Parent = workspace
	return model
end

return Builder
