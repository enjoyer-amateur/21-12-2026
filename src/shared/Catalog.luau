--!strict
-- TEST DATA: names, prices and rewards are placeholders until the real economy exists.
local hex = Color3.fromHex
local Catalog = {}

-- The looks are in Shared/Skins.luau, by id
Catalog.Rifles = {
	{ id = "classic", name = "OLD FAITHFUL", rarity = "Common", price = 0 },
	{ id = "viper", name = "SAND VIPER", rarity = "Uncommon", price = 800 },
	{ id = "frost", name = "FROSTBITE", rarity = "Rare", price = 2000 },
	{ id = "owl", name = "NIGHT OWL", rarity = "Rare", price = 2400 },
	{ id = "lava", name = "LAVA LINE", rarity = "Epic", price = 5000 },
	{ id = "candy", name = "SUGAR RUSH", rarity = "Epic", price = 5500 },
	{ id = "gold", name = "GOLD RUSH", rarity = "Legendary", price = 12000 },
	{ id = "prism", name = "PRISM", rarity = "Mythic", gems = 450 },
	{ id = "sakura", name = "SAKURA", rarity = "Epic", price = 6500 },
	{ id = "cyber", name = "NEON PULSE", rarity = "Legendary", price = 15000 },
	{ id = "void", name = "VOID REAPER", rarity = "Legendary", price = 18000 },
	{ id = "dragon", name = "DRAGON FURY", rarity = "Mythic", gems = 700 },
	{ id = "ember", name = "REGENT'S WRATH", rarity = "Exclusive", set = "ember" },
	{ id = "violet", name = "VIOLET SCYTHE", rarity = "Exclusive", set = "violet" },
	{ id = "tempest", name = "JUDGE'S VERDICT", rarity = "Exclusive", set = "tempest" },
}
Catalog.Bullets = {
	{ id = "round", name = "BRASS", rarity = "Common", price = 0 },
	{ id = "hollow", name = "HOLLOW", rarity = "Common", price = 300 },
	{ id = "tracer", name = "TRACER", rarity = "Uncommon", price = 900 },
	{ id = "piercer", name = "PIERCER", rarity = "Rare", price = 1800 },
	{ id = "twister", name = "TWISTER", rarity = "Epic", price = 4500 },
	{ id = "thunder", name = "THUNDER", rarity = "Epic", price = 4800 },
	{ id = "royal", name = "ROYAL", rarity = "Legendary", price = 11000 },
	{ id = "nova", name = "NOVA", rarity = "Mythic", gems = 400 },
	{ id = "glacier", name = "GLACIER", rarity = "Epic", price = 5200 },
	{ id = "phoenix", name = "PHOENIX", rarity = "Legendary", price = 13000 },
	{ id = "abyss", name = "ABYSS", rarity = "Mythic", gems = 550 },
	{ id = "drake", name = "DRAGONFIRE", rarity = "Mythic", gems = 600 },
	{ id = "ember", name = "RED ECLIPSE", rarity = "Exclusive", set = "ember" },
	{ id = "violet", name = "VIOLET", rarity = "Exclusive", set = "violet" },
	{ id = "tempest", name = "HOLY LIGHT", rarity = "Exclusive", set = "tempest" },
}
-- Outfits are worn over the player's own avatar
Catalog.Players = {
	{ id = "none", name = "MY AVATAR", rarity = "Common", price = 0 },
	{ id = "blazer", name = "NIGHT BLAZER", rarity = "Common", price = 400 },
	{ id = "vest", name = "MONARCH'S VEST", rarity = "Uncommon", price = 1000 },
	{ id = "pilgrim", name = "VEILED PILGRIM", rarity = "Uncommon", price = 1400 },
	{ id = "arcane", name = "ARCANE ATTIRE", rarity = "Rare", price = 2600 },
	{ id = "ringwarden", name = "RINGWARDEN", rarity = "Rare", price = 3200 },
	{ id = "bloodletter", name = "BLOODLETTER", rarity = "Rare", price = 3600 },
	{ id = "clockwork", name = "CLOCKWORK NOBLE", rarity = "Epic", price = 6500 },
	{ id = "cascade", name = "VOID CASCADE", rarity = "Epic", price = 7500 },
	{ id = "ember", name = "OBLIVION REGENT", rarity = "Exclusive", set = "ember" },
	{ id = "violet", name = "VIOLET REAPER", rarity = "Exclusive", set = "violet" },
	{ id = "tempest", name = "SERAPHIC JUDGE", rarity = "Exclusive", set = "tempest" },
}
Catalog.Auras = {
	{ id = "none", name = "NO AURA", rarity = "Common", price = 0 },
	{ id = "spark", name = "SPARKLE", rarity = "Uncommon", price = 1500 },
	{ id = "toxic", name = "TOXIC", rarity = "Rare", price = 3500 },
	{ id = "frost", name = "FROST", rarity = "Rare", price = 3800 },
	{ id = "inferno", name = "INFERNO", rarity = "Epic", price = 8000 },
	{ id = "storm", name = "STORM", rarity = "Epic", price = 8500 },
	{ id = "angel", name = "ANGELIC", rarity = "Legendary", price = 20000 },
	{ id = "galaxy", name = "GALAXY", rarity = "Legendary", price = 24000 },
	{ id = "king", name = "SUN KING", rarity = "Mythic", gems = 900 },
	{ id = "ember", name = "RED ECLIPSE", rarity = "Exclusive", set = "ember" },
	{ id = "violet", name = "VIOLET", rarity = "Exclusive", set = "violet" },
	{ id = "tempest", name = "HOLY LIGHT", rarity = "Exclusive", set = "tempest" },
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
