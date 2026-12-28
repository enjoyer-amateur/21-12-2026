--!strict
-- Colours of every skin. Pieces: body, metal, scope, accent (muzzle and pad), lens, extra and glow (the special parts).
local hex = Color3.fromHex
local Skins = {}

export type Rifle = { body: Color3, metal: Color3, scope: Color3, accent: Color3, lens: Color3, extra: { any }?, glow: { any }?, muzzle: any }
-- muzzle: true = the normal one, a name = its own, false = the special part already has one
Skins.Rifles = {
	classic = { body = hex("5b7a45"), metal = hex("3a3f47"), scope = hex("23262b"), accent = hex("2b2e33"), lens = hex("6fc3ea"), muzzle = true },
	viper = { body = hex("dcb878"), metal = hex("6a5a44"), scope = hex("4a3d2c"), accent = hex("b98544"), lens = hex("ffd27a"), extra = { "Viper_Extra", hex("8a5a2c") }, muzzle = "Viper_Muzzle" },
	frost = { body = hex("e8f5ff"), metal = hex("6f93b4"), scope = hex("3f6288"), accent = hex("8fc9ee"), lens = hex("b5f0ff"), glow = { "Frost_Glow", hex("8fdcff") }, muzzle = true },
	owl = { body = hex("2f3566"), metal = hex("23264a"), scope = hex("1b1d38"), accent = hex("4b4fa0"), lens = hex("c9b8ff"), extra = { "Owl_Extra", hex("7f6cf0") }, glow = { "Owl_Glow", hex("b9a6ff") }, muzzle = true },
	lava = { body = hex("4a2b28"), metal = hex("2c1c1c"), scope = hex("1f1414"), accent = hex("33201e"), lens = hex("ffb14a"), extra = { "Lava_Extra", hex("2a1917") }, glow = { "Lava_Glow", hex("ff6a24") }, muzzle = false },
	candy = { body = hex("ff9bd8"), metal = hex("fff4fb"), scope = hex("7ce9ff"), accent = hex("ff6fc4"), lens = hex("fff3a0"), extra = { "Candy_Extra", hex("6fe3ff") }, glow = { "Candy_Glow", hex("ffffff") }, muzzle = false },
	gold = { body = hex("f2b632"), metal = hex("8a5a14"), scope = hex("5a3a0c"), accent = hex("ffe08a"), lens = hex("ff6b7d"), extra = { "Gold_Extra", hex("fff0b0") }, glow = { "Gold_Glow", hex("ff3b58") }, muzzle = false },
	prism = { body = hex("f7f4ff"), metal = hex("4a4f78"), scope = hex("34385c"), accent = hex("c9b6ff"), lens = hex("ff8ae0"), extra = { "Prism_Extra", hex("8ff0ff") }, glow = { "Prism_Glow", hex("ff7ad0") }, muzzle = false },
	sakura = { body = hex("fff2f7"), metal = hex("5a4652"), scope = hex("3a2a34"), accent = hex("e8789f"), lens = hex("ffc2d9"), extra = { "Sakura_Extra", hex("ff9fc4") }, glow = { "Sakura_Glow", hex("ffe27a") }, muzzle = true },
	cyber = { body = hex("e9edf5"), metal = hex("2b313d"), scope = hex("171b24"), accent = hex("2b313d"), lens = hex("4dfcff"), extra = { "Cyber_Extra", hex("3c4557") }, glow = { "Cyber_Glow", hex("2ff3ff") }, muzzle = false },
	void = { body = hex("1d1430"), metal = hex("2b2140"), scope = hex("140e22"), accent = hex("3d2a66"), lens = hex("c77bff"), extra = { "Void_Extra", hex("6a3fd0") }, glow = { "Void_Glow", hex("c46bff") }, muzzle = false },
	dragon = { body = hex("7d1420"), metal = hex("2a1a20"), scope = hex("1c1216"), accent = hex("3a1015"), lens = hex("ffb347"), extra = { "Dragon_Extra", hex("c8202e") }, glow = { "Dragon_Glow", hex("ff9a2e") }, muzzle = false },
	-- only in special offers
	ember = { body = hex("2b1a16"), metal = hex("d9921f"), scope = hex("1f1310"), accent = hex("d9921f"), lens = hex("fff0a0"), extra = { "Dragon_Extra", hex("f0a62a") }, glow = { "Dragon_Glow", hex("ff7a1e") }, muzzle = false },
	violet = { body = hex("f1eafb"), metal = hex("4a3670"), scope = hex("2a1c45"), accent = hex("a56bff"), lens = hex("ff9df5"), extra = { "Void_Extra", hex("b98aff") }, glow = { "Void_Glow", hex("e04dff") }, muzzle = false },
	tempest = { body = hex("223a6e"), metal = hex("dfe8f7"), scope = hex("16264a"), accent = hex("dfe8f7"), lens = hex("9ff0ff"), extra = { "Cyber_Extra", hex("e9f0fb") }, glow = { "Cyber_Glow", hex("4fc8ff") }, muzzle = false },
} :: { [string]: any }

-- number of the model, case, tip, glow
Skins.Bullets = {
	round = { 1, hex("ffb83d"), hex("d9703a") },
	hollow = { 2, hex("8f96a5"), hex("e08a4a"), hex("ff5a4a") },
	tracer = { 3, hex("38435c"), hex("c3ccda"), hex("ff5a30") },
	piercer = { 4, hex("4a525c"), hex("dfe5ec"), hex("6df08a") },
	twister = { 5, hex("23687e"), hex("c6f2ff"), hex("4fe6ff") },
	thunder = { 6, hex("3b3570"), hex("ccd2f2"), hex("ffe45a") },
	royal = { 7, hex("ffc933"), hex("fff8e8"), hex("f0365a") },
	nova = { 8, hex("5a3aa0"), hex("dcc8ff"), hex("ff86ea") },
	drake = { 9, hex("8e1c28"), hex("c93a2e"), hex("ffb02e") },
	phoenix = { 10, hex("ff7a2a"), hex("fff0c0"), hex("ffc21f") },
	glacier = { 11, hex("5fb2e8"), hex("dff6ff"), hex("8ff0ff") },
	abyss = { 12, hex("241a3d"), hex("7d4be0"), hex("d07bff") },
	ember = { 9, hex("2b1a16"), hex("ffb02e"), hex("ff7a1e") },
	violet = { 12, hex("f1eafb"), hex("b98aff"), hex("e04dff") },
	tempest = { 11, hex("223a6e"), hex("e9f6ff"), hex("4fc8ff") },
} :: { [string]: any }

-- Outfits. model = clothes "Wear_<model>_...", they have their colours inside (tools/models/cloth.py).
-- A, B, G = colours of the extra things "Fit_<model>_..." (hats, wings, backpacks), G glows. helmet = hides hair and face things.
Skins.Players = {
	recruit = { model = "Recruit" },
	ranger = { model = "Ranger", A = hex("7a4a2a"), B = hex("4b3524") },
	polar = { model = "Polar", A = hex("4fa8ea"), B = hex("f4f8fc"), G = hex("ffb347"), helmet = true },
	ronin = { model = "Ronin", A = hex("9c2331"), B = hex("2b2b36"), helmet = true },
	astro = { model = "Astro", A = hex("f2f5fa"), B = hex("ff8a1f"), G = hex("4fd8ff"), helmet = true },
	shadow = { model = "Shadow", B = hex("6a3fd0") },
	agent = { model = "Agent" },
	dragon = { model = "Dragon", A = hex("7d1420"), B = hex("f0d9a8"), G = hex("ff7a1f") },
	-- only in special offers
	ember = { model = "Ember", hats = true },
	violet = { model = "Violet", hats = true },
	tempest = { model = "Tempest", hats = true, gem = hex("5fe0ff") },
} :: { [string]: any }

-- hot, main, deep colour. What they do: client/Auras.luau
Skins.Auras = {
	spark = { hex("fff9e0"), hex("ffd45c"), hex("e08a1e") },
	toxic = { hex("e6ffe0"), hex("3dff8f"), hex("0f9a5a") },
	frost = { hex("ffffff"), hex("9fe6ff"), hex("3f8fe0") },
	inferno = { hex("fff3b0"), hex("ff8a1e"), hex("d0261a") },
	storm = { hex("ffffff"), hex("6fb0ff"), hex("3a48e0") },
	angel = { hex("ffffff"), hex("ffe9a0"), hex("ffb52e") },
	galaxy = { hex("ffe6ff"), hex("d05cff"), hex("5a2fe0") },
	king = { hex("fffbd0"), hex("ffb01e"), hex("ff4a1a") },
	ember = { hex("fffbd8"), hex("ff9a1e"), hex("ff4a0a") },
	violet = { hex("fff0ff"), hex("c84dff"), hex("7a1fff") },
	tempest = { hex("ffffff"), hex("4fc8ff"), hex("1f6bff") },
} :: { [string]: { Color3 } }

-- Special offers for Robux: everything in one set. Prices and pass numbers: Shared/Offers.luau
Skins.Sets = { "ember", "violet", "tempest" }

return Skins
