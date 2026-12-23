--!strict
-- The lobby: where everything stands and the rules for gathering.
-- Plaza with the platform in the middle, four avenues, a promenade that passes all seven buildings:
-- shops on the left, rewards on the right, practice straight ahead. Buildings and paving: tools/models/lobby.
-- Angles go clockwise, 0 is straight ahead from the spawn.
local hex = Color3.fromHex
local Config = {}

Config.Origin = Vector3.new(1400, 200, 1300)
Config.Size = 1.35 -- places inside a building are written in the size of the first drawing
Config.SectionRadius = 122
Config.WallRadius = 175
Config.PadHalf = 27 -- the start platform is a square with round corners: half of its side, radius of the corners
Config.PadCorner = 12
Config.SpawnAngle = 180
Config.SpawnRadius = 118

Config.MaxPlayers = 10
Config.MinPlayers = 2
Config.Countdown = 20
Config.FullCountdown = 5
Config.VoteMaps = { "Oil Rig", "Hydro Dam", "Airport", "Rocket Base", "Rail Yard", "Cargo Ship", "Frost Valley" } -- three of them by chance
Config.MapColors = { hex("ff9f2e"), hex("38b6ff"), hex("ff5fae") } -- frames of the three map screens
Config.GrassFill = 0.53 -- 0.5 = level with the ground, 0.1 more = 0.4 studs higher
Config.TowerAt = 41.5 -- the four light towers at the corners of the platform

Config.Sections = {
	-- SHOPS
	Armory = { angle = 315, title = "ARMORY", icon = "target", color = hex("2f80f5"), dark = hex("16408f") },
	Lab = { angle = 270, title = "BULLET LAB", icon = "rocket", color = hex("ff8a1f"), dark = hex("9a4500") },
	Studio = { angle = 225, title = "SKIN STUDIO", icon = "player", color = hex("a24be8"), dark = hex("4d1a80") },
	-- TRAINING
	Range = { angle = 0, title = "PRACTICE RANGE", icon = "bolt", color = hex("ef4352"), dark = hex("8c1522") },
	-- REWARDS
	Ranks = { angle = 45, title = "HALL OF FAME", icon = "trophy", color = hex("f7c325"), dark = hex("8a6200") },
	Daily = { angle = 90, title = "GIFTS AND QUESTS", icon = "gift", color = hex("ff5fae"), dark = hex("9c1f5e") },
	Bank = { angle = 135, title = "COIN BANK", icon = "coin", color = hex("35bf58"), dark = hex("12652a") },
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
	Config.Slots[i] = CFrame.new(Config.Origin + Vector3.new(if i % 2 == 1 then -17.5 else 17.5, 1.6, (2 - (i - 1) // 2) * 7.9))
end

function Config.section(name: string): CFrame
	return Config.ring(Config.Sections[name].angle, Config.SectionRadius)
end

-- A point inside a section, in the size it was drawn
local function inside(name: string, x: number, y: number, z: number): CFrame
	return Config.section(name) * CFrame.new(x * Config.Size, y * Config.Size, z * Config.Size)
end

Config.Gift = inside("Daily", 10.2, 0.68, 5.2) -- the big present floats and turns here

-- A point of a building as it was modelled (front +Z, real studs)
function Config.on(name: string, x: number, y: number, z: number): CFrame
	return Config.section(name) * CFrame.new(-x, y, -z)
end
-- Screens on boards: place, width, height (client/Boards)
Config.Boards = {
	Quests = { Config.on("Daily", 15.6, 11.35, -6.05), 21.4, 16 },
	-- the outer panels of the Hall of Fame are turned to the middle
	Stats = { Config.on("Ranks", -22.6, 10.4, -12) * CFrame.Angles(0, math.rad(28), 0) * CFrame.new(0, 0, -0.3), 14.8, 11.4 },
	Ranks = { Config.on("Ranks", 22.6, 10.4, -12) * CFrame.Angles(0, math.rad(-28), 0) * CFrame.new(0, 0, -0.3), 14.8, 11.4 },
} :: { [string]: { any } }
-- Street lamps on the grass behind the kerb: angle, distance from the middle
Config.Lamps = {
	{ 348.8, 70 }, { 11.2, 70 }, { 78.8, 70 }, { 101.2, 70 }, { 258.8, 70 }, { 281.2, 70 }, { 45, 89.5 }, { 315, 89.5 }, { 20, 90.5 }, { 340, 90.5 }, { 70, 90.5 },
	{ 290, 90.5 }, { 110, 90.5 }, { 250, 90.5 }, { 21, 111 }, { 67.5, 111 }, { 111, 111 }, { 250, 111 }, { 292, 111 }, { 337.5, 111 }, { 203, 111 },
}
Config.Spawn = Config.ring(Config.SpawnAngle, Config.SpawnRadius)
Config.Auras = Config.ring(202.5, 75)
-- Six crates on the right of the way in (the auras are on the left), looking at people who arrive. Two rows with wide gaps:
-- the three cheaper ones in front, the three best behind them on a stage. The rows are shifted, so every crate can be seen.
Config.CrateMiddle = CFrame.lookAt((Config.Spawn * CFrame.new(30, 0, -37.5)).Position, Config.Spawn.Position)
Config.CrateStage = 3.2 -- height of the stage
Config.Crates = {} :: { CFrame }
for i = 1, 6 do
	local back = i > 3
	Config.Crates[i] = Config.CrateMiddle * CFrame.new((if back then 10.5 else 17.5) - (i - 1) % 3 * 14, if back then Config.CrateStage else 0, if back then 13 else 0)
end
-- Special offers: three places on the other side of the arrival, they look at people who come in
Config.Offers = {} :: { CFrame }
for i = 1, 3 do
	local at = Config.Spawn * CFrame.new(31, 0, -14 + (i - 1) * 12.5)
	Config.Offers[i] = CFrame.lookAt(at.Position, (Config.Spawn * CFrame.new(4, 0, -14)).Position)
end

-- Where the things for sale stand (top of the stand). Seen from the front, the first one is on the left.
function Config.stands(kind: string): { CFrame }
	local list = {}
	if kind == "Players" then
		for i = 1, 8 do
			list[i] = inside("Studio", (4.5 - i) * 6.8, 1.6, 7)
		end
		return list
	elseif kind == "Auras" then -- a round place next to the spawn, everyone looks outwards
		for i = 1, 8 do
			list[i] = Config.Auras * CFrame.Angles(0, -i * math.pi / 4, 0) * CFrame.new(0, 2.2, -10.5)
		end
		return list
	end
	for i = 1, 12 do
		local row = (i - 1) // 6
		list[i] = inside(if kind == "Rifles" then "Armory" else "Lab", (2.5 - (i - 1) % 6) * 8.7, 3 + row * 1.6, -1 + row * 11)
	end
	return list
end

-- The three map screens over the platform, tilted to the middle
function Config.screen(i: number): CFrame
	return Config.ring(180 + (i - 2) * 120, 40) * CFrame.new(0, 21, 0) * CFrame.Angles(math.rad(-10), 0, 0)
end

-- Things you walk up to. where, thing, action, window, tab
Config.Spots = {
	{ Config.on("Bank", 25, 3.6, 7), "Coins", "Get coins", "Shop", "coins" },
	{ Config.on("Bank", 15.6, 3.6, 8), "Gems", "Get gems", "Shop", "coins" },
	{ inside("Daily", 9, 2.4, -2), "Daily gift", "Open", "Daily", "" },
	{ Config.on("Ranks", 0, 3.6, 4), "Hall of fame", "See ranks", "Ranks", "" },
	{ inside("Studio", 0, 2.4, -1), "Your collection", "Look inside", "Collection", "Players" },
	{ Config.Offers[2] * CFrame.new(0, 3, -5), "Special offers", "Look at the sets", "Shop", "featured" },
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
-- Five booths at the counter, behind the closed front: E outside takes you in, A (or the button) brings you out again.
-- Everybody can use every booth at any time, each player has his own targets
Config.Booths = {} :: { CFrame }
Config.Doors = {} :: { CFrame } -- where you stand when you come out
for i = 1, 5 do
	Config.Booths[i] = inside("Range", (3 - i) * 7.6, 0, 8)
	Config.Doors[i] = Config.on("Range", (i - 3) * 10.26, 0, 9)
	table.insert(Config.Spots, { Config.on("Range", (i - 3) * 10.26, 3, 4.4), "Practice", "Shoot", "Fly", i })
end

return Config
