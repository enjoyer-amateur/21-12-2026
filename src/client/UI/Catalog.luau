--!strict
-- TEST DATA: names, prices and rewards are placeholders until the real economy exists.
local hex = Color3.fromHex
local Catalog = {}

-- body, accent, metal, glow (glow only for the top tiers)
Catalog.Rifles = {
	{ id = "classic", name = "OLD FAITHFUL", rarity = "Common", price = 0, colors = { hex("4f7a45"), hex("2f4d2a"), hex("33383f") } },
	{ id = "viper", name = "SAND VIPER", rarity = "Uncommon", price = 800, colors = { hex("d9b26a"), hex("8a6432"), hex("4a4238") } },
	{ id = "frost", name = "FROSTBITE", rarity = "Rare", price = 2000, colors = { hex("dff3ff"), hex("59b8f0"), hex("5a7590") } },
	{ id = "owl", name = "NIGHT OWL", rarity = "Rare", price = 2400, colors = { hex("2d3358"), hex("7f6cf0"), hex("191c30") } },
	{ id = "lava", name = "LAVA LINE", rarity = "Epic", price = 5000, colors = { hex("3a2422"), hex("ff5a1f"), hex("221614") } },
	{ id = "candy", name = "SUGAR RUSH", rarity = "Epic", price = 5500, colors = { hex("ff8ad1"), hex("7cf0ff"), hex("ffffff") } },
	{ id = "gold", name = "GOLD RUSH", rarity = "Legendary", price = 12000, colors = { hex("ffc933"), hex("fff0a8"), hex("8a5a10") } },
	{ id = "prism", name = "PRISM", rarity = "Mythic", gems = 450, colors = { hex("ffffff"), hex("ff3b6b"), hex("3a3f5c") }, rainbow = true },
}
Catalog.Bullets = {
	{ id = "round", name = "BRASS", rarity = "Common", price = 0, model = true },
	{ id = "pencil", name = "PENCIL", rarity = "Common", price = 300, icon = "pencil" },
	{ id = "carrot", name = "CARROT", rarity = "Uncommon", price = 900, icon = "carrot" },
	{ id = "banana", name = "BANANA", rarity = "Rare", price = 1800, icon = "banana" },
	{ id = "rocket", name = "ROCKET", rarity = "Epic", price = 4500, icon = "rocket" },
	{ id = "bolt", name = "THUNDER", rarity = "Epic", price = 4800, icon = "bolt" },
	{ id = "crown", name = "ROYAL", rarity = "Legendary", price = 11000, icon = "crown" },
	{ id = "star", name = "WISH STAR", rarity = "Mythic", gems = 400, icon = "star" },
}
-- skin, shirt, trousers, hat
Catalog.Players = {
	{ id = "recruit", name = "RECRUIT", rarity = "Common", price = 0, colors = { hex("ffcf9f"), hex("4f7a45"), hex("3b4430"), hex("4f7a45") } },
	{ id = "ranger", name = "RANGER", rarity = "Uncommon", price = 1000, colors = { hex("e0a878"), hex("a8683a"), hex("5a4630"), hex("d9b26a") } },
	{ id = "polar", name = "POLAR SCOUT", rarity = "Rare", price = 2600, colors = { hex("ffcf9f"), hex("eaf4fb"), hex("8fb4cf"), hex("59b8f0") } },
	{ id = "deck", name = "DECKHAND", rarity = "Rare", price = 2600, colors = { hex("b57b4e"), hex("ff9a00"), hex("2f3a55"), hex("ffe066") } },
	{ id = "astro", name = "ASTRONAUT", rarity = "Epic", price = 6000, colors = { hex("f2f5fa"), hex("f2f5fa"), hex("cfd8e6"), hex("2f7fd8") } },
	{ id = "agent", name = "GOLD AGENT", rarity = "Legendary", price = 14000, colors = { hex("ffcf9f"), hex("ffc933"), hex("8a5a10"), hex("fff0a8") } },
}
Catalog.Coins = {
	{ amount = 1000, robux = 49 }, { amount = 3000, robux = 129 }, { amount = 8000, robux = 299, tag = "POPULAR" }, { amount = 25000, robux = 799, tag = "BEST VALUE" },
}
Catalog.Gems = {
	{ amount = 80, robux = 79 }, { amount = 220, robux = 199 }, { amount = 600, robux = 499, tag = "POPULAR" }, { amount = 1500, robux = 999, tag = "BEST VALUE" },
}
Catalog.Quests = {
	{ icon = "target", name = "HIT 5 ENEMIES", have = 5, need = 5, coins = 250 },
	{ icon = "rocket", name = "FLY 2000 STUDS", have = 1340, need = 2000, coins = 300 },
	{ icon = "cloud", name = "USE 3 SMOKES", have = 1, need = 3, coins = 200 },
	{ icon = "trophy", name = "WIN 2 MATCHES", have = 0, need = 2, gems = 15 },
}
Catalog.Daily = {
	{ coins = 100 }, { coins = 200 }, { gems = 10 }, { coins = 400 }, { coins = 600 }, { gems = 25 }, { coins = 1500, gems = 50 },
}
Catalog.Today = 3 -- test: days 1 and 2 are taken, day 3 can be claimed
Catalog.Ranks = {
	{ name = "BRONZE", icon = "medal1", wins = 0 }, { name = "SILVER", icon = "medal2", wins = 10 }, { name = "GOLD", icon = "medal3", wins = 30 },
	{ name = "SHARP", icon = "target", wins = 75 }, { name = "MASTER", icon = "crown", wins = 150 },
}
Catalog.Stats = { { "WINS", "14" }, { "HITS", "212" }, { "ACCURACY", "38%" }, { "BEST STREAK", "6" } }
Catalog.Wins = 14
Catalog.MapLooks = {
	["Oil Rig"] = { hex("5ec8ff"), hex("1d5fe0"), "LONG BRIDGES" }, ["Hydro Dam"] = { hex("7cf05c"), hex("18a02c"), "HIGH AND LOW" },
	["Airport"] = { hex("d6d9e6"), hex("6b7086"), "WIDE OPEN" }, ["Rocket Base"] = { hex("ffe14d"), hex("ff8a00"), "OVER OR UNDER" },
	["Rail Yard"] = { hex("ff8f9c"), hex("c3123a"), "TRAIN LANES" }, ["Cargo Ship"] = { hex("ffb347"), hex("d9480f"), "TWO DECKS" },
	["Frost Valley"] = { hex("d6f4ff"), hex("4aa3d8"), "SNOW HUNT" },
}
return Catalog
