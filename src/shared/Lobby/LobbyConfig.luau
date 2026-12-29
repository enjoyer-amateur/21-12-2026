--!strict
-- The lobby "THE ARCHIVE": where everything stands and the rules for gathering.
-- You arrive on a long bridge. Straight ahead is the start platform, the seven houses stand in a half circle behind it:
-- left the shops, in the middle the practice range, right the rewards. In front on the left the auras, on the right the special offers.
-- Models, floor and places: tools/models/lobby5 (layout.py has the same numbers). Angles go clockwise, 0 is straight ahead from the arrival.
local hex = Color3.fromHex
local Config = {}

Config.Origin = Vector3.new(1400, 200, 1300)
Config.Size = 1.35 -- the practice lane is written in the size of the first drawing
Config.SectionRadius = 124
Config.PadHalf = 27 -- the start platform is a square with cut corners: half of its side, how much is cut
Config.PadCorner = 12
Config.SpawnAngle = 180
Config.SpawnRadius = 176

Config.MaxPlayers = 10
Config.MinPlayers = 2
Config.Countdown = 20
Config.FullCountdown = 5
Config.VoteMaps = { "Oil Rig", "Hydro Dam", "Airport", "Rocket Base", "Rail Yard", "Cargo Ship", "Frost Valley" } -- three of them by chance
Config.MapColors = { hex("8f6bff"), hex("b98aff"), hex("d070ff") } -- frames of the three map screens
Config.Lilac = hex("6f6484") -- colour of the blossoms, over the pink picture of the store tree

Config.Sections = {
	-- SHOPS
	Armory = { angle = 260, title = "ARMORY", icon = "target", color = hex("3f86ff"), dark = hex("16408f") },
	Lab = { angle = 293, title = "BULLET LAB", icon = "rocket", color = hex("ff8f1f"), dark = hex("9a4500") },
	Studio = { angle = 327, title = "SKIN STUDIO", icon = "player", color = hex("a45cff"), dark = hex("4d1a80") },
	-- TRAINING
	Range = { angle = 0, title = "PRACTICE RANGE", icon = "bolt", color = hex("ff2f4a"), dark = hex("8c1522") },
	-- REWARDS
	Ranks = { angle = 33, title = "HALL OF FAME", icon = "trophy", color = hex("ffb93a"), dark = hex("8a6200") },
	Daily = { angle = 67, title = "GIFTS AND QUESTS", icon = "gift", color = hex("d95cff"), dark = hex("7a1f9c") },
	Bank = { angle = 100, title = "COIN BANK", icon = "coin", color = hex("2fe08a"), dark = hex("12652a") },
} :: { [string]: { angle: number, title: string, icon: string, color: Color3, dark: Color3 } }

-- A place on a ring that looks at the middle. Local -Z goes to the middle, +Z to the wall.
function Config.ring(angle: number, radius: number): CFrame
	local a = math.rad(angle)
	local position = Config.Origin + Vector3.new(math.sin(a) * radius, 0, -math.cos(a) * radius)
	return CFrame.lookAt(position, Config.Origin)
end

-- Is this place on the start platform?
function Config.onPad(position: Vector3): boolean
	local d = position - Config.Origin
	local straight = Config.PadHalf - Config.PadCorner
	local x, z = math.max(math.abs(d.X) - straight, 0), math.max(math.abs(d.Z) - straight, 0)
	return math.abs(d.Y) < 14 and x * x + z * z < (Config.PadCorner + 1) ^ 2
end
-- The ten places on it, two rows of five. They fill up from the front, left and right in turn
Config.Slots = {} :: { CFrame }
for i = 1, Config.MaxPlayers do
	Config.Slots[i] = CFrame.new(Config.Origin + Vector3.new(if i % 2 == 1 then -18 else 18, 1.72, (2 - (i - 1) // 2) * 7.2))
end

function Config.section(name: string): CFrame
	return Config.ring(Config.Sections[name].angle, Config.SectionRadius)
end
-- A point of a house as it was modelled (front +Z, real studs)
function Config.on(name: string, x: number, y: number, z: number): CFrame
	return Config.section(name) * CFrame.new(-x, y, -z)
end
-- A point inside the practice lane, in the size it was drawn
local function inside(name: string, x: number, y: number, z: number): CFrame
	return Config.section(name) * CFrame.new(x * Config.Size, y * Config.Size, z * Config.Size)
end

Config.Gift = Config.on("Daily", 0, 1.8, -10) -- the big present floats over the round stage of the library
-- Screens on boards: place, width, height (client/Boards)
Config.Boards = {
	Quests = { Config.on("Daily", 16.6, 8.5, 4.5) * CFrame.Angles(0, math.rad(-24), 0) * CFrame.new(0, 0, -0.35), 15.8, 14.4 },
	Stats = { Config.on("Ranks", -23.4, 7.5, -1.6) * CFrame.Angles(0, math.rad(28), 0) * CFrame.new(0, 0, -0.35), 14.2, 11.9 },
	Ranks = { Config.on("Ranks", 23.4, 7.5, -1.6) * CFrame.Angles(0, math.rad(-28), 0) * CFrame.new(0, 0, -0.35), 14.2, 11.9 },
} :: { [string]: { any } }
Config.Spawn = Config.ring(Config.SpawnAngle, Config.SpawnRadius)

-- The two round places in front: middle of them
Config.Auras = CFrame.new(Config.Origin + Vector3.new(-77, 0, 99))
Config.OfferPlace = CFrame.new(Config.Origin + Vector3.new(77, 0, 99))
-- Six crates left and right of the bridge, the cheap ones first. They look at people who arrive
Config.CrateMiddle = CFrame.new(Config.Origin + Vector3.new(0, 0, 130.5))
Config.Crates = {} :: { CFrame }
for i = 1, 6 do
	local side = if i % 2 == 1 then -1 else 1
	local at = Config.Origin + Vector3.new(side * 23, 0, 148.5 - (i - 1) // 2 * 18)
	Config.Crates[i] = CFrame.lookAt(at, at + Vector3.new(-side, 0, 0.62))
end
-- Five figures on the curved stand. The three sets for Robux stand in the middle, two outfits of the shop at the ends
Config.Offers = {} :: { CFrame }
do
	local look = math.atan2(-(77 - 6), (150 - 99) * 0.9)
	for i = 1, 5 do
		local a = math.rad((i - 3) * 25)
		Config.Offers[i] = Config.OfferPlace * CFrame.Angles(0, look, 0) * CFrame.new(22 * math.sin(a), 3.24, -22 * math.cos(a)) * CFrame.Angles(0, math.pi - a, 0)
	end
end

-- Where the things for sale stand (top of the stand)
local STUDIO = { { 19.6, 9.5, 38 }, { 16.7, 1.3, 33 }, { 13.8, -6.9, 28 }, { 10.9, -15.1, 23 } } -- x, z, how much they turn to the way in the middle
local RIFLES = { { 4, 0, { -19, -6.4, 6.4, 19 } }, { -6, 1.1, { -19, -6.4, 6.4, 19 } }, { -15.4, 2.2, { -19, -6.4, 6.4, 19 } } } -- z, height of the floor, x
local BULLETS = { { 4, 0, { -20.4, -10.2, 0, 10.2, 20.4 } }, { -5.4, 1.1, { -20.4, -10.2, 0, 10.2, 20.4 } }, { -13.6, 2.2, { -11.9, 11.9 } } }
Config.FootHeight = 2.7 -- of the tables for rifles and bullets
function Config.stands(kind: string): { CFrame }
	local list = {}
	if kind == "Players" then
		for _, s in STUDIO do
			for _, side in { -1, 1 } do
				table.insert(list, Config.on("Studio", side * s[1], 1.5, s[2]) * CFrame.Angles(0, math.rad(-side * s[3]), 0))
			end
		end
	elseif kind == "Auras" then -- glass columns round the crystal, everyone looks outwards
		for i = 1, 8 do
			local a = math.rad(i * 45 - 22.5)
			local out = Vector3.new(math.sin(a), 0, -math.cos(a))
			local at = Config.Auras.Position + out * 20.4 + Vector3.new(0, 2.02, 0)
			list[i] = CFrame.lookAt(at, at + out)
		end
	else
		for _, row in if kind == "Rifles" then RIFLES else BULLETS do
			for _, x in row[3] :: { number } do
				table.insert(list, Config.on(if kind == "Rifles" then "Armory" else "Lab", x, row[2] + Config.FootHeight, row[1]))
			end
		end
	end
	return list
end

-- The three map screens behind the platform
function Config.screen(i: number): CFrame
	return Config.ring((i - 2) * 28, if i == 2 then 45 else 43) * CFrame.new(0, 17.5, 0)
end

-- Things you walk up to. where, thing, action, window, tab
Config.Spots = {
	{ Config.on("Bank", -20.6, 3.6, 6), "Coins", "Get coins", "Coins", "" },
	{ Config.on("Bank", 20.6, 3.6, 6), "Gems", "Get gems", "Gems", "" },
	{ Config.on("Daily", 0, 3.4, -4.5), "Daily gift", "Open", "Daily", "" },
	{ Config.on("Ranks", 0, 4, 8), "Hall of fame", "See ranks", "Ranks", "" },
	{ Config.on("Studio", 0, 3, -13), "Your collection", "Look inside", "Collection", "Players" },
	{ Config.Offers[3] * CFrame.new(0, 0, -7), "Special offers", "Look at the sets", "Shop", "featured" },
} :: { { any } }

-- Practice range: distance from the counter, side, height
Config.TargetPlaces = { { 34, -9, 0 }, { 48, 10, 3 }, { 62, -3, 0 }, { 78, 12, 0 }, { 92, -12, 6 }, { 104, 3, 0 } }
Config.Targets = {} :: { CFrame }
for i, t in Config.TargetPlaces do
	Config.Targets[i] = inside("Range", t[2], t[3], 14 + t[1])
end
Config.RingRadius = 5
Config.Rings = {} :: { CFrame }
for i, t in { { 26, 0, 7 }, { 44, -7, 11 }, { 60, 8, 13 }, { 78, -4, 10 }, { 98, 6, 12 } } do
	Config.Rings[i] = inside("Range", t[2], t[3], 14 + t[1])
end
Config.RangeDirection = -Config.section("Range").LookVector
-- Five booths behind the five gates: E outside takes you in, A (or the button) brings you out again.
-- Everybody can use every booth at any time, each player has his own targets
Config.Booths = {} :: { CFrame }
Config.Doors = {} :: { CFrame } -- where you stand when you come out
for i = 1, 5 do
	Config.Booths[i] = Config.on("Range", (i - 3) * 10.26, -0.66, -9)
	Config.Doors[i] = Config.on("Range", (i - 3) * 10.26, 0, 11)
	table.insert(Config.Spots, { Config.on("Range", (i - 3) * 10.26, 3, 6.5), "Practice", "Shoot", "Fly", i })
end

return Config
