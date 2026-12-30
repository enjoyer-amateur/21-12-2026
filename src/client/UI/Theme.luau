--!strict
-- Brick Pop by night, after Kyrylo's two pictures (2026-12-30): the same bricks and letters, but dark plates with violet rims.
-- (bright version: tools/old/before-wasteland)
local hex = Color3.fromHex
local Theme = {
	Ink = Color3.new(0, 0, 0),
	Slate = hex("2d2f47"), -- windows and plates
	Row = hex("3a3c58"),
	Well = hex("222337"), -- deeper parts
	Rim = hex("c9a0ff"), -- violet rim: light above, deep below
	RimLow = hex("7d45e2"),
	Edge = hex("6f6d98"), -- quiet thin rim of plates and windows
	Mute = hex("c6cbe0"),
	Yellow = hex("ffe066"),
	-- Main font. TextScale: sizes in the code mean the height of the letters, Roblox counts the whole line.
	-- Shift: this font sits too high in its line, so every label moves down by this part of its size.
	Main = Font.new("rbxasset://fonts/families/LuckiestGuy.json"),
	TextScale = 1.5,
	TextShift = 0.14,
	CharWidth = 0.8, -- average letter width compared with the size
	Body = Font.new("rbxasset://fonts/families/FredokaOne.json"),
	-- button colours: top, bottom, dark base, glow
	Buttons = {
		blue = { hex("58a8ff"), hex("2c5fd6"), hex("10286b"), hex("4a9cff") },
		green = { hex("6fe87a"), hex("22a447"), hex("0b4a20"), hex("4ade80") },
		red = { hex("e0566c"), hex("a51f3f"), hex("4a0a1a"), hex("ff4d6d") },
		gold = { hex("ffc94a"), hex("e07f10"), hex("5e3003"), hex("ffb52e") },
		purple = { hex("b273ff"), hex("6a2fd0"), hex("2a0f5c"), hex("a566ff") },
		pink = { hex("ee7cc0"), hex("b32a78"), hex("520c34"), hex("ff6ec7") },
		grey = { hex("8c90b4"), hex("565a7c"), hex("262840"), hex("9aa0b8") },
		rainbow = { hex("9a4df0"), hex("5a23b8"), hex("22094e"), hex("a35cff") }, -- PLAY
	} :: { [string]: { Color3 } },
	Rarity = {
		Common = { hex("b9bfd0"), hex("7f869c") },
		Uncommon = { hex("8cff6b"), hex("1fa32e") },
		Rare = { hex("6fd2ff"), hex("1d6ee6") },
		Epic = { hex("e29bff"), hex("8a1fd6") },
		Legendary = { hex("ffe866"), hex("ff9000") },
		Mythic = { hex("ff6ea8"), hex("c02560") },
		Coins = { hex("ffdf8a"), hex("b07414") }, -- coin prizes in crates
		Exclusive = { hex("ffd34d"), hex("ff3b1f") }, -- only for Robux
	} :: { [string]: { Color3 } },
}
return Theme
