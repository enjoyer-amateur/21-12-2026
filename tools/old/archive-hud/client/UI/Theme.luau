--!strict
-- The look of all screens: THE ARCHIVE, the same as the lobby. Dark violet stone, thin lines of light, stars, crystals, letters like carved in stone.
-- (Older looks: tools/old/before-wasteland = Brick Pop, tools/old/wasteland = rusty metal. Kyrylo did not want them.)
local hex = Color3.fromHex
local Theme = {
	Ink = hex("07060c"),
	Slate = hex("191524"), -- plates
	Row = hex("211c31"),
	Well = hex("0d0b15"), -- holes in a plate
	Mute = hex("a9a0c6"),
	Bone = hex("efebfa"), -- normal text: moonlight
	Yellow = hex("ecd097"), -- pale gold: numbers and everything important
	Violet = hex("b592ff"), -- the light of the lobby
	Line = hex("9d8cc9"), -- thin lines
	Glass = hex("15121f"), -- behind the maps
	-- Main font: Lora. TextScale: sizes in the code mean the height of the letters, Roblox counts the whole line.
	-- Shift: moves every label down by this part of its size, because the letters are not in the middle of the line.
	Main = Font.new("rbxassetid://12187366657", Enum.FontWeight.Bold),
	TextScale = 1.72,
	TextShift = -0.012,
	CharWidth = 0.82, -- average letter width compared with the size
	Head = Font.new("rbxassetid://12187365769", Enum.FontWeight.Bold), -- titles: Libre Baskerville
	HeadScale = 1.52,
	HeadShift = 0.028,
	Body = Font.new("rbxassetid://12187366657", Enum.FontWeight.Medium),
	-- button colours: top, bottom, dark base, light
	Buttons = {
		blue = { hex("16203a"), hex("2f4c86"), hex("080b16"), hex("9cc6ff") },
		green = { hex("10281f"), hex("22624c"), hex("06100c"), hex("8df0c2") },
		red = { hex("2c101c"), hex("7a2440"), hex("12060b"), hex("ff9fb0") },
		gold = { hex("2e2014"), hex("80592a"), hex("130c06"), hex("ffdf9c") },
		purple = { hex("20163a"), hex("533696"), hex("0c0818"), hex("cfb4ff") },
		pink = { hex("2c1430"), hex("7c3676"), hex("120814"), hex("ffb4ea") },
		grey = { hex("1c1929"), hex("3f3a5c"), hex("0a0910"), hex("d2cce8") },
		rainbow = { hex("2a1b56"), hex("6d47cc"), hex("0c0818"), hex("d9c4ff") }, -- only PLAY
	} :: { [string]: { Color3 } },
	Rarity = {
		Common = { hex("c9c4da"), hex("5a5474") },
		Uncommon = { hex("8ee6b8"), hex("20704e") },
		Rare = { hex("8fc2ff"), hex("2a5cb0") },
		Epic = { hex("c9a2ff"), hex("6a34c0") },
		Legendary = { hex("ffd68a"), hex("a5681c") },
		Mythic = { hex("ff93ac"), hex("a42452") },
		Coins = { hex("f0d9a4"), hex("7d5a26") }, -- coin prizes in crates
		Exclusive = { hex("ffcf8a"), hex("b0482a") }, -- only for Robux
	} :: { [string]: { Color3 } },
}
return Theme
