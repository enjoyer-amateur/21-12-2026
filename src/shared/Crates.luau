--!strict
-- Crates: what is inside, how likely it is, what they cost. The server rolls (server/Crates.server.luau),
-- the client only shows it (client/Crates.luau). Special sets for Robux are never inside.
-- chances: percent per rarity, always shown to the player before he opens one (Roblox wants that).
local Catalog = require(script.Parent.Catalog)
local hex = Color3.fromHex

-- Models after Kyrylo's picture (tools/models/crates). moves: how each part goes when the crate opens, seen from the front (+Z to you):
-- hinge, turn in degrees, slide. rest: how far it is open all the time (the best ones float apart a little). loose: drawn round its own middle.
export type Move = { hinge: Vector3, turn: Vector3, slide: Vector3, loose: boolean? }
export type Crate = { id: string, name: string, model: string, rarity: string, tier: number, color: Color3, glow: Color3, coins: number?, gems: number?, wait: number?, rest: number, height: number, shards: number, moves: { [string]: Move }, chances: { { any } }, purse: { { number } } }
local v3, ZERO = Vector3.new, Vector3.zero
local Crates = {}
-- purse: { how many coins, how often } for the coin prizes
Crates.List = {
	{ id = "common", name = "COMMON CRATE", model = "Crate1", rarity = "Common", tier = 0, color = hex("cfd5e2"), glow = hex("e9eefa"), rest = 0, height = 2.8, shards = 0, wait = 300, -- free, once in 5 minutes
		moves = { LidA = { hinge = v3(0, 2.9, -2.26), turn = v3(-66, 0, 0), slide = ZERO } },
		chances = { { "Coins", 50 }, { "Common", 28 }, { "Uncommon", 16 }, { "Rare", 5.5 }, { "Epic", 0.5 } }, purse = { { 100, 60 }, { 200, 30 }, { 400, 10 } } },
	{ id = "uncommon", name = "UNCOMMON CRATE", model = "Crate2", rarity = "Uncommon", tier = 1, color = hex("4fd68a"), glow = hex("6fe6a4"), rest = 0, height = 2.7, shards = 0, coins = 800,
		moves = { LidA = { hinge = v3(3.2, 2.8, 0), turn = v3(0, 0, -58), slide = ZERO }, LidB = { hinge = v3(-3.2, 2.8, 0), turn = v3(0, 0, 58), slide = ZERO } },
		chances = { { "Coins", 40 }, { "Uncommon", 38 }, { "Rare", 18 }, { "Epic", 3.6 }, { "Legendary", 0.4 } }, purse = { { 300, 60 }, { 600, 30 }, { 1200, 10 } } },
	{ id = "rare", name = "RARE CRATE", model = "Crate3", rarity = "Rare", tier = 2, color = hex("3fb8ff"), glow = hex("2fd0ff"), rest = 0, height = 2.45, shards = 0, coins = 2000,
		moves = { LidA = { hinge = v3(0, 2.65, 0), turn = v3(0, 0, 4), slide = v3(2.35, 0.32, 0) } },
		chances = { { "Coins", 35 }, { "Uncommon", 12 }, { "Rare", 37 }, { "Epic", 14 }, { "Legendary", 2 } }, purse = { { 800, 60 }, { 1500, 30 }, { 3000, 10 } } },
	{ id = "epic", name = "EPIC CRATE", model = "Crate4", rarity = "Epic", tier = 3, color = hex("a855ff"), glow = hex("b05cff"), rest = 0.12, height = 2.8, shards = 4, coins = 4500,
		moves = { LidA = { hinge = v3(0, 2.8, 0), turn = v3(0, 45, 0), slide = v3(0, 1.9, 0) } },
		chances = { { "Coins", 30 }, { "Rare", 27 }, { "Epic", 34 }, { "Legendary", 8 }, { "Mythic", 1 } }, purse = { { 2000, 60 }, { 3500, 30 }, { 7000, 10 } } },
	{ id = "legendary", name = "LEGENDARY CRATE", model = "Crate5", rarity = "Legendary", tier = 4, color = hex("ffae2e"), glow = hex("ffb638"), rest = 0, height = 2.55, shards = 0, coins = 10000,
		moves = { LidA = { hinge = v3(3.12, 2.67, 0), turn = v3(0, 0, -62), slide = ZERO }, LidB = { hinge = v3(-3.12, 2.67, 0), turn = v3(0, 0, 62), slide = ZERO } },
		chances = { { "Coins", 25 }, { "Epic", 42 }, { "Legendary", 28 }, { "Mythic", 5 } }, purse = { { 5000, 60 }, { 8000, 30 }, { 15000, 10 } } },
	{ id = "mythic", name = "MYTHIC CRATE", model = "Crate6", rarity = "Mythic", tier = 5, color = hex("ff3b52"), glow = hex("ff2f48"), rest = 0.16, height = 3.7, shards = 7, gems = 250,
		moves = { LidA = { hinge = v3(0, 4, 0), turn = v3(0, 90, 0), slide = v3(0, 1.9, 0) }, LidB = { hinge = ZERO, turn = ZERO, slide = v3(0.75, 0.5, 0) }, LidC = { hinge = ZERO, turn = ZERO, slide = v3(-0.75, 0.5, 0) }, Core = { hinge = v3(0, 3, 0), turn = ZERO, slide = v3(0, 1.5, 0), loose = true } },
		chances = { { "Coins", 15 }, { "Legendary", 58 }, { "Mythic", 27 } }, purse = { { 15000, 60 }, { 25000, 30 }, { 50000, 10 } } },
} :: { Crate }
-- what you get instead when you already have the thing
Crates.Refund = { Common = 100, Uncommon = 250, Rare = 600, Epic = 1500, Legendary = 4000, Mythic = 9000 } :: { [string]: number }

Crates.byId = {} :: { [string]: Crate }
for _, crate in Crates.List do
	Crates.byId[crate.id] = crate
end

-- everything that can be won, by rarity
local pools: { [string]: { any } } = {}
for _, kind in { "Rifles", "Bullets", "Players", "Auras" } do
	for _, item in (Catalog :: any)[kind] do
		if not item.set and item.price ~= 0 then
			pools[item.rarity] = pools[item.rarity] or {}
			table.insert(pools[item.rarity], { kind = kind, id = item.id, name = item.name, rarity = item.rarity })
		end
	end
end
-- a coin prize looks like any other prize, only with an amount
local function coins(n: number): any
	local text = tostring(n)
	return { kind = "Coins", id = text, name = string.gsub(text, "^(%d+)(%d%d%d)$", "%1,%2"), rarity = "Coins", coins = n }
end
function Crates.pool(crate: Crate): { any }
	local list = {}
	for _, chance in crate.chances do
		if chance[1] == "Coins" then
			for _, entry in crate.purse do
				table.insert(list, coins(entry[1]))
			end
		else
			for _, item in pools[chance[1]] do
				table.insert(list, item)
			end
		end
	end
	return list
end

-- first the rarity (or coins), then one of its things, all equally likely
function Crates.roll(crate: Crate, random: Random): any
	local function pick(list: { { any } }): any
		local all = 0
		for _, entry in list do
			all += entry[2]
		end
		local n = random:NextNumber(0, all)
		for _, entry in list do
			if n < entry[2] then
				return entry[1]
			end
			n -= entry[2]
		end
		return list[1][1]
	end
	local rarity = pick(crate.chances)
	if rarity == "Coins" then
		return coins(pick(crate.purse :: any))
	end
	local pool = pools[rarity]
	return pool[random:NextInteger(1, #pool)]
end

return Crates
