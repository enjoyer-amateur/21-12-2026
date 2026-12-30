--!strict
-- Design 2 "Brick Pop" (vault: Library/UI Kit/Design 2 - Brick Pop)
local hex = Color3.fromHex
local Theme = {
	Ink = Color3.new(0, 0, 0),
	Slate = hex("2b2e3b"),
	Row = hex("363a4a"),
	Well = hex("20222d"),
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
		blue = { hex("5ce1ff"), hex("1f7bff"), hex("0a3c8f"), hex("22d3ee") },
		green = { hex("8cff6b"), hex("1fb52e"), hex("0d5c16"), hex("4ade80") },
		red = { hex("ff7b8a"), hex("e0173f"), hex("6e0a1d"), hex("ff4d6d") },
		gold = { hex("ffe866"), hex("ff9a00"), hex("7a4100"), hex("ffc233") },
		purple = { hex("e09bff"), hex("8a2be2"), hex("3e0f6e"), hex("c084fc") },
		pink = { hex("ff9bd6"), hex("ff2e9a"), hex("7a0a47"), hex("ff6ec7") },
		grey = { hex("d6d9e6"), hex("7d8298"), hex("3a3d4d"), hex("9aa0b8") },
		rainbow = { hex("ffffff"), hex("ffffff"), hex("2a1050"), hex("ffffff") },
	} :: { [string]: { Color3 } },
	Rarity = {
		Common = { hex("b9bfd0"), hex("7f869c") },
		Uncommon = { hex("8cff6b"), hex("1fa32e") },
		Rare = { hex("6fd2ff"), hex("1d6ee6") },
		Epic = { hex("e29bff"), hex("8a1fd6") },
		Legendary = { hex("ffe866"), hex("ff9000") },
		Mythic = { hex("ff6ec7"), hex("7a5cff") },
		Coins = { hex("ffdf8a"), hex("b07414") }, -- coin prizes in crates
		Exclusive = { hex("ffd34d"), hex("ff3b1f") }, -- only for Robux
	} :: { [string]: { Color3 } },
}
return Theme
