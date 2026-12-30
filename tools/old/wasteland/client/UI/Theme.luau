--!strict
-- The look of all screens: things people build after the end. Old painted metal, screws, tape, chipped paint, amber light.
-- (Until 2026-12-30: "Brick Pop", bright plastic bricks. Old files: tools/old/before-wasteland)
local hex = Color3.fromHex
local Theme = {
	Ink = hex("0b0b09"),
	Slate = hex("2b2c26"), -- plates
	Row = hex("37382f"),
	Well = hex("181914"), -- holes in a plate
	Mute = hex("b0a993"),
	Bone = hex("ece3ce"), -- normal text
	Yellow = hex("e8ab42"), -- amber: numbers and everything important
	Glass = hex("1d2018"), -- behind the maps
	-- Main font: Teko. TextScale: sizes in the code mean the height of the letters, Roblox counts the whole line.
	-- Shift: this font sits too high in its line, so every label moves down by this part of its size.
	Main = Font.new("rbxassetid://12187376174", Enum.FontWeight.Bold),
	TextScale = 2.3,
	TextShift = 0.055,
	CharWidth = 0.76, -- average letter width compared with the size
	Body = Font.new("rbxasset://fonts/families/PermanentMarker.json"),
	Hand = Font.new("rbxasset://fonts/families/PermanentMarker.json"), -- written on tape
	-- button colours: top, bottom, dark base, glow
	Buttons = {
		blue = { hex("7197a8"), hex("3b5a6b"), hex("121d24"), hex("7fb0c4") },
		green = { hex("8d9d57"), hex("4c5c2a"), hex("191f0e"), hex("a9bf66") },
		red = { hex("b95540"), hex("76281e"), hex("260d09"), hex("d8604a") },
		gold = { hex("dba143"), hex("96591a"), hex("2b1806"), hex("e8a544") },
		purple = { hex("8a6d97"), hex("4d3a5b"), hex("1a1320"), hex("a888b8") },
		pink = { hex("ad667e"), hex("6b3447"), hex("241017"), hex("c57a94") },
		grey = { hex("918c7d"), hex("524f46"), hex("1b1a16"), hex("a8a292") },
		rainbow = { hex("db9a3e"), hex("9b501b"), hex("2b1507"), hex("e07a2a") }, -- only PLAY
	} :: { [string]: { Color3 } },
	Rarity = {
		Common = { hex("a29d90"), hex("5c594f") },
		Uncommon = { hex("97ab60"), hex("4a602c") },
		Rare = { hex("74a6c0"), hex("315c78") },
		Epic = { hex("a680bd"), hex("573872") },
		Legendary = { hex("e2ac4a"), hex("955516") },
		Mythic = { hex("d65f6e"), hex("67285a") },
		Coins = { hex("cdae6e"), hex("765222") }, -- coin prizes in crates
		Exclusive = { hex("e8a83e"), hex("9a361a") }, -- only for Robux
	} :: { [string]: { Color3 } },
}
return Theme
