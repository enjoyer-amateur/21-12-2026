--!strict
-- The windows: Play, Shop, Collection, Quests, Daily gift, Ranks, Settings. Only one is open at a time.
local Art = require(script.Parent.Art)
local Catalog = require(script.Parent.Catalog)
local CrateData = require(game:GetService("ReplicatedStorage"):WaitForChild("Shared"):WaitForChild("Crates")) :: any
local FX = require(script.Parent.FX)
local Kit = require(script.Parent.Kit)
local Models = require(script.Parent.Models)
local Skins = require(game:GetService("ReplicatedStorage"):WaitForChild("Shared"):WaitForChild("Skins")) :: any
local State = require(script.Parent.State)
local Theme = require(script.Parent.Theme)

local Windows = {}
local make = Kit.make
local hex = Color3.fromHex
local WHITE = Color3.new(1, 1, 1)

type Pane = { frame: ScrollingFrame, cards: { GuiObject }, tab: TextButton?, tabFill: Frame? }
type Window = { id: string, root: Frame, body: Frame, panes: { [string]: Pane }, order: { string }, shown: string, onOpen: (() -> ())? }
local windows: { [string]: Window } = {}
local open: Window?
local gui: ScreenGui
local center: Frame
local shade: TextButton
local burst: ImageLabel
local toasts: Frame
local ready = false
Windows.OnPlay = nil :: ((number) -> ())?

function Windows.commas(n: number): string
	local s = tostring(n)
	while true do
		local new, count = string.gsub(s, "^(%d+)(%d%d%d)", "%1,%2")
		s = new
		if count == 0 then
			return s
		end
	end
end
local commas = Windows.commas

-- Small messages at the top ------------------------------------------------------
function Windows.toast(text: string, icon: string, color: Color3?)
	local width = #text * 11 + 78
	local slot = make("Frame", { Size = UDim2.fromOffset(width, 50), BackgroundTransparency = 1, LayoutOrder = math.floor(os.clock() * 100) % 1000000 }, toasts)
	local note = make("Frame", { Size = UDim2.fromScale(1, 1), AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), BackgroundColor3 = color or Theme.Slate, ZIndex = 40 }, slot)
	Kit.corner(note, 12)
	Kit.stroke(note, 4)
	Kit.icon(note, icon, 38, UDim2.new(0, 28, 0.5, 0), nil, 42)
	Kit.text(note, text, 13, { Size = UDim2.new(1, -56, 1, 0), Position = UDim2.fromOffset(50, 1), ZIndex = 42 })
	FX.popIn(note, 0)
	task.delay(2.4, function()
		FX.tween(FX.scaleOf(note), 0.2, { Scale = 0 }, Enum.EasingStyle.Back, Enum.EasingDirection.In)
		task.wait(0.25)
		slot:Destroy()
	end)
end

-- Stars that fly out of a button: buying, claiming, equipping something new
function Windows.sparkle(from: GuiObject, iconName: string, count: number)
	if FX.ReduceMotion then
		return
	end
	local gui = from:FindFirstAncestorWhichIsA("SurfaceGui") or gui -- from a board in the lobby: onto that board
	local at = from.AbsolutePosition + from.AbsoluteSize / 2 - gui.AbsolutePosition
	for i = 1, count do
		local star = make("ImageLabel", { BackgroundTransparency = 1, AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromOffset(at.X, at.Y), Size = UDim2.fromOffset(12, 12), ZIndex = 60 }, gui)
		if i % 3 == 0 then
			Art.texture(star, "glint")
		else
			Art.icon(star, iconName)
		end
		local angle = i / count * math.pi * 2 + math.random() * 0.4
		local reach = (70 + math.random() * 60) * Kit.Scale
		local size = (24 + math.random() * 18) * Kit.Scale
		FX.tween(star, 0.45, { Position = UDim2.fromOffset(at.X + math.cos(angle) * reach, at.Y + math.sin(angle) * reach), Size = UDim2.fromOffset(size, size), Rotation = math.random(-90, 90) })
		FX.tween(star, 0.3, { ImageTransparency = 1, Size = UDim2.fromOffset(4, 4) }, nil, Enum.EasingDirection.In, 0.42)
		task.delay(0.8, function()
			star:Destroy()
		end)
	end
end

-- Opening and closing --------------------------------------------------------------
local function showPane(window: Window, name: string)
	window.shown = name
	for key, pane in window.panes do
		local on = key == name
		pane.frame.Visible = on
		if pane.tabFill then
			pane.tabFill.Visible = on
		end
		if on then
			pane.frame.CanvasPosition = Vector2.zero
			for i, card in pane.cards do
				FX.popIn(card, i)
			end
		end
	end
end

function Windows.close()
	local window = open
	if not window then
		return
	end
	open = nil
	FX.setActive(window.id, false)
	FX.tween(shade, 0.18, { BackgroundTransparency = 1 })
	FX.tween(FX.scaleOf(window.root), 0.15, { Scale = 0.82 }, Enum.EasingStyle.Quad, Enum.EasingDirection.In)
	task.delay(if FX.ReduceMotion then 0 else 0.15, function()
		if open ~= window then
			window.root.Visible = false
		end
		if not open then
			shade.Visible = false
		end
	end)
end

-- A window is built when it is opened the first time. All of them at the start were 21,000 things nobody had asked for.
local builders: { [string]: () -> () } = {}
-- The 3D models in it follow one after another, so it opens at once
local jobs: { () -> () } = {}
local working = false
local function later(job: () -> ())
	table.insert(jobs, job)
	if not working then
		working = true
		task.spawn(function()
			while #jobs > 0 do
				task.wait()
				local begin = os.clock()
				repeat
					(table.remove(jobs, 1) :: () -> ())()
				until #jobs == 0 or os.clock() - begin > 0.006
			end
			working = false
		end)
	end
end

function Windows.open(id: string, pane: string?)
	local build = builders[id]
	if build then
		builders[id] = nil
		build()
	end
	local window = windows[id]
	if not window or open == window then
		if window and pane then
			showPane(window, pane)
		end
		return
	end
	if open then
		FX.setActive(open.id, false)
		open.root.Visible = false
	end
	open = window
	FX.setActive(id, true)
	if window.onOpen then
		window.onOpen()
	end
	shade.Visible = true
	FX.tween(shade, 0.2, { BackgroundTransparency = 0.42 })
	window.root.Visible = true
	local scale = FX.scaleOf(window.root)
	scale.Scale = 0.5
	window.root.Rotation = -3
	FX.tween(scale, 0.38, { Scale = 1 }, Enum.EasingStyle.Back)
	FX.tween(window.root, 0.38, { Rotation = 0 }, Enum.EasingStyle.Back)
	-- Violet flash: rays burst out behind the window and its edge glows once, then everything is calm
	if not FX.ReduceMotion then
		burst.Size = UDim2.fromOffset(420, 420)
		burst.ImageTransparency = 0.6
		burst.Rotation = 0
		FX.tween(burst, 0.75, { Size = UDim2.fromOffset(1500, 1500), Rotation = 40 })
		FX.tween(burst, 0.6, { ImageTransparency = 1 }, nil, Enum.EasingDirection.In, 0.2)
		local halo = window.root:FindFirstChild("Halo") :: ImageLabel
		halo.ImageTransparency = 0.1
		FX.tween(halo, 1.1, { ImageTransparency = 0.72 }, Enum.EasingStyle.Quad, Enum.EasingDirection.Out, 0.35)
	end
	showPane(window, pane or window.order[1])
end

function Windows.toggle(id: string)
	if open and open.id == id then
		Windows.close()
	else
		Windows.open(id)
	end
end

function Windows.isReady(): boolean
	return ready
end

function Windows.isOpen(): boolean
	return open ~= nil
end

-- Window frame ------------------------------------------------------------------------
local function window(id: string, title: string, iconName: string, _a: Color3, _b: Color3, tabs: { { any } }?, height: number?): Window
	local root = make("Frame", { Name = id, Size = UDim2.fromOffset(900, height or 590), AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), BackgroundTransparency = 1, Visible = false, ZIndex = 20 }, center)
	local halo = Kit.glow(root, WHITE, 34, 0.72, 1)
	halo.Name = "Halo"
	halo.ImageColor3 = Theme.RimLow
	local drop = make("Frame", { Name = "Drop", Size = UDim2.new(1, 10, 1, 10), Position = UDim2.fromOffset(-5, 4), BackgroundColor3 = Theme.Ink, ZIndex = 2 }, root)
	Kit.corner(drop, 18)
	local panel = make("Frame", { Name = "Panel", Size = UDim2.fromScale(1, 1), BackgroundColor3 = Theme.Slate, Active = true, ZIndex = 3 }, root)
	Kit.corner(panel, 14)
	Kit.stroke(panel, 5)
	Kit.tile(panel, "weld", 26, 0.95, 14, 1)
	Kit.rim(panel, 14, 2.5, Theme.Edge, nil, 2)

	local header = make("Frame", { Name = "Header", Size = UDim2.new(1, 0, 0, 82), BackgroundColor3 = WHITE, ZIndex = 3 }, panel)
	Kit.corner(header, 14)
	Kit.stroke(header, 5)
	Kit.gradient(header, hex("9a5bd6"), hex("6a35a8")) -- every window has the violet head
	Kit.tile(header, "stud", 27, 0.35, 14, 1)
	Kit.rim(header, 14, 3.5, Theme.Rim, Theme.RimLow, 2)
	local badge = Kit.icon(header, iconName, 112, UDim2.fromOffset(62, 26), nil, 9)
	FX.loop(id, function(t)
		local q = t % 3.4
		badge.Rotation = -6 + (if q < 0.6 then math.sin(q * 21) * 9 * (1 - q / 0.6) else 0)
	end)
	Kit.title(header, title, 32, WHITE, hex("f3dcff"), { Size = UDim2.new(1, -230, 0, 70), Position = UDim2.fromOffset(132, 5), TextXAlignment = Enum.TextXAlignment.Left, ZIndex = 9 })
	Kit.button(header, { size = Vector2.new(58, 60), position = UDim2.new(1, -14, 0, 10), anchor = Vector2.new(1, 0), color = "red", text = "X", textSize = 24, group = id, onClick = Windows.close }).Parent.ZIndex = 10

	local top = if tabs then 134 else 100
	local body = make("Frame", { Name = "Body", Position = UDim2.fromOffset(18, top), Size = UDim2.new(1, -36, 1, -top - 18), BackgroundColor3 = Theme.Well, ZIndex = 3 }, panel)
	Kit.corner(body, 12)
	Kit.stroke(body, 4)
	Kit.tile(body, "weld", 26, 0, 12, 1)
	Kit.rim(body, 12, 2, hex("4a4b6e"), nil, 1)
	local result: Window = { id = id, root = root, body = body, panes = {}, order = {}, shown = "", onOpen = nil }
	local x = 22
	for _, tab in tabs or { { "main", "", "" } } do
		local name, text, icon = tab[1], tab[2], tab[3]
		local frame = make("ScrollingFrame", { Name = name, Position = UDim2.fromOffset(6, 6), Size = UDim2.new(1, -12, 1, -12), BackgroundTransparency = 1, Visible = false,
			ScrollBarThickness = 8, ScrollBarImageColor3 = Theme.Rim, CanvasSize = UDim2.new(), AutomaticCanvasSize = Enum.AutomaticSize.Y, ScrollingDirection = Enum.ScrollingDirection.Y, ZIndex = 4 }, body)
		make("UIPadding", { PaddingLeft = UDim.new(0, 10), PaddingTop = UDim.new(0, 10), PaddingBottom = UDim.new(0, 14), PaddingRight = UDim.new(0, 16) }, frame)
		local pane: Pane = { frame = frame, cards = {}, tab = nil, tabFill = nil }
		if tabs then
			local width = #text * 11 + 66
			local button = make("TextButton", { Name = "Tab " .. text, Text = "", AutoButtonColor = false, Size = UDim2.fromOffset(width, 48), Position = UDim2.fromOffset(x, 94), BackgroundColor3 = Theme.Row, ZIndex = 2 }, panel)
			Kit.corner(button, 10)
			Kit.stroke(button, 4)
			local fill = make("Frame", { Name = "Fill", Size = UDim2.fromScale(1, 1), BackgroundColor3 = WHITE, Visible = false, ZIndex = 2 }, button)
			Kit.corner(fill, 10)
			Kit.gradient(fill, hex("9a5bd6"), hex("6a35a8"))
			Kit.tile(fill, "halftone", 16, 0.7, 10, 2)
			Kit.rim(fill, 10, 2.5, Theme.Rim, Theme.RimLow, 2)
			Kit.icon(button, icon, 28, UDim2.fromOffset(26, 20))
			Kit.text(button, text, 13, { Size = UDim2.new(1, -52, 0, 40), Position = UDim2.fromOffset(46, 0), TextXAlignment = Enum.TextXAlignment.Left })
			button.Activated:Connect(function()
				showPane(result, name)
			end)
			pane.tab, pane.tabFill = button, fill
			x += width + 10
		end
		result.panes[name] = pane
		table.insert(result.order, name)
	end
	windows[id] = result
	return result
end

local function grid(pane: Pane, cell: Vector2, gap: number)
	make("UIGridLayout", { CellSize = UDim2.fromOffset(cell.X, cell.Y), CellPadding = UDim2.fromOffset(gap, gap), SortOrder = Enum.SortOrder.LayoutOrder }, pane.frame)
end

-- Items ---------------------------------------------------------------------------------
local function preview(parent: Instance, kind: string, item: any, size: UDim2, position: UDim2, group: string, turn: number): (() -> ())?
	local yaw = if kind == "Rifles" then -14 elseif kind == "Players" or kind == "Auras" then 200 else -25
	if kind == "Auras" then
		Models.aura(parent, item.id, size, position, group)
	end
	local function show(): (() -> ())?
		local model = if item.dressed then Models.of("Players", item.id) else Models.of(kind, item.id)
		local _, stop = Models.show(parent, model, size, position, group, turn, yaw)
		return stop
	end
	if turn > 0 then -- the big one in the collection, at once
		return show()
	end
	later(function()
		if parent.Parent then
			show()
		end
	end)
	return nil
end

local function itemColors(item: any): (Color3, Color3)
	local c = Theme.Rarity[item.rarity]
	return c[1]:Lerp(c[2], 0.25), c[2]
end

local function buyCard(pane: Pane, kind: string, item: any, order: number, group: string, slotSize: UDim2?, slotPosition: UDim2?)
	local a, b = itemColors(item)
	local card, face = Kit.card(pane.frame, a, b, order, slotSize, slotPosition)
	table.insert(pane.cards, card)
	if item.rarity == "Legendary" or item.rarity == "Mythic" or item.set then
		Kit.gleam(face, 12, group, 4.4)
	end
	local person = kind == "Players" or kind == "Auras" -- people are tall, rifles are wide
	preview(face, kind, item, if person then UDim2.fromOffset(170, 98) else UDim2.fromOffset(170, 78), UDim2.new(0.5, 0, 0, if person then 66 else 72), group, 0)
	Kit.text(face, item.name, 14, { Size = UDim2.new(1, 0, 0, 20), Position = UDim2.fromOffset(0, 113) })
	Kit.rarity(face, item.rarity, UDim2.fromOffset(8, 8), Vector2.zero, group)
	local bottom = UDim2.new(0.5, 0, 1, -8)
	local buy = Kit.button(face, { size = Vector2.new(150, 42), position = bottom, anchor = Vector2.new(0.5, 1), color = if item.set then "gold" else "green", icon = if item.set then "robux" elseif item.gems then "gem" else "coin", text = if item.set then "IN A SET" else commas(item.gems or item.price), textSize = if item.set then 11 else 14, iconSize = 28, group = group, onClick = function(button)
		if item.set then
			Windows.open("Shop", "featured")
		elseif State.buy(item) then
			Windows.sparkle(button, "star", 14)
			Windows.toast("NEW: " .. item.name, "check", hex("1d6b2a"))
		else
			FX.shake(button.Parent :: GuiObject)
			Windows.toast(if item.gems then "NOT ENOUGH GEMS" else "NOT ENOUGH COINS", if item.gems then "gem" else "coin", hex("8a1730"))
		end
	end })
	local wear = Kit.button(face, { size = Vector2.new(150, 42), position = bottom, anchor = Vector2.new(0.5, 1), color = "blue", text = "WEAR", textSize = 14, group = group, onClick = function(button)
		State.Equipped[kind] = item.id
		State.fire()
		Windows.sparkle(button, "star", 10)
	end })
	local owned = Kit.text(face, "EQUIPPED", 13, { Size = UDim2.new(1, 0, 0, 42), Position = UDim2.new(0, 0, 1, -50), TextColor3 = hex("a6ff8a") })
	local function refresh()
		local has = State.has(item);
		local on = State.Equipped[kind] == item.id;
		(buy.Parent :: GuiObject).Visible = not has;
		(wear.Parent :: GuiObject).Visible = has and not on
		owned.Visible = has and on
	end
	State.Changed:Connect(refresh)
	refresh()
end

local function find(kind: string, id: string): any
	for _, item in (Catalog :: any)[kind] do
		if item.id == id then
			return item
		end
	end
	return nil
end
Windows.find = find

-- Crates. What they cost and how they open is in client/Crates.luau, it puts its functions here
type CrateTools = { price: (any) -> string, free: (any) -> boolean, waiting: (any) -> number, open: (string, string) -> () }
Windows.CrateTools = nil :: CrateTools?
local function buyCrate(crate: any, button: GuiButton)
	local tools = Windows.CrateTools
	if not tools then
		return
	end
	local holder = button.Parent :: GuiObject
	if game:GetService("Players").LocalPlayer:GetAttribute("NoCrates") and not tools.free(crate) then
		FX.shake(holder)
		Windows.toast("NOT AVAILABLE IN YOUR COUNTRY", "lock", hex("8a1730"))
		return
	end
	if not tools.free(crate) then
		if (if crate.gems then State.Gems < crate.gems else State.Coins < (crate.coins or 0)) then
			FX.shake(holder)
			Windows.toast(if crate.gems then "NOT ENOUGH GEMS" else "NOT ENOUGH COINS", if crate.gems then "gem" else "coin", hex("8a1730"))
			return
		end
		State.add(if crate.gems then nil else -(crate.coins or 0), if crate.gems then -crate.gems else nil)
	end
	State.addCrate(crate.id, 1)
	Windows.sparkle(button, "star", 12)
	Windows.toast("+1 " .. crate.name, "crate" .. (crate.tier + 1), hex("1d6b2a"))
end
-- How many you have, a yellow plate in the corner
local function countBadge(parent: Instance, position: UDim2, z: number): (Frame, TextLabel)
	local plate = make("Frame", { Name = "Count", AnchorPoint = Vector2.new(1, 0), Position = position, Size = UDim2.fromOffset(50, 32), BackgroundColor3 = Theme.Yellow, ZIndex = z }, parent) :: Frame
	Kit.corner(plate, 9)
	Kit.stroke(plate, 4)
	return plate, Kit.text(plate, "", 14, { ZIndex = z + 1 })
end

local function crateCard(pane: Pane, crate: any, order: number)
	local a, b = itemColors(crate)
	local card, face = Kit.card(pane.frame, a, b, order)
	table.insert(pane.cards, card)
	if crate.tier >= 4 then
		Kit.gleam(face, 12, "Crates", 4)
	end
	local picture = Kit.icon(face, "crate" .. (crate.tier + 1), 122, UDim2.new(0.5, 0, 0, 74))
	FX.loop("Crates", function(t)
		picture.Position = UDim2.new(0.5, 0, 0, 74 + math.sin(t * 2 + order) * 4)
	end)
	Kit.rarity(face, crate.rarity, UDim2.fromOffset(8, 8), Vector2.zero, "Crates")
	Kit.text(face, crate.name, 15, { Size = UDim2.new(1, 0, 0, 22), Position = UDim2.fromOffset(0, 134) })
	local plate, count = countBadge(face, UDim2.new(1, -8, 0, 8), 8)
	local bottom = Vector2.new(0.5, 1)
	local buy, price = Kit.button(face, { size = Vector2.new(126, 46), position = UDim2.new(0.5, -64, 1, -10), anchor = bottom, color = "green", icon = if crate.gems then "gem" else "coin", text = "00,000", textSize = 13, iconSize = 28, group = "Crates", onClick = function(button)
		buyCrate(crate, button)
	end })
	local openButton, openText = Kit.button(face, { size = Vector2.new(110, 46), position = UDim2.new(0.5, 62, 1, -10), anchor = bottom, color = "gold", text = "OPEN", textSize = 14, group = "Crates", gleam = true, onClick = function(button)
		local tools = Windows.CrateTools
		if tools and (State.crates(crate.id) > 0 or crate.wait and tools.waiting(crate) <= 0) then
			tools.open(crate.id, "Crates")
		else
			FX.shake(button.Parent :: GuiObject)
		end
	end })
	local buyHolder, openHolder = buy.Parent :: GuiObject, openButton.Parent :: GuiObject
	local function refresh()
		local have = State.crates(crate.id)
		plate.Visible, count.Text = have > 0, "x" .. have
		local tools = Windows.CrateTools
		if crate.wait then -- the free one: only OPEN, with the time that is left
			buyHolder.Visible = false
			openHolder.Position, openHolder.Size = UDim2.new(0.5, 0, 1, -10), UDim2.fromOffset(190, 46);
			(openText :: TextLabel).Text = if tools and tools.waiting(crate) > 0 then string.gsub(tools.price(crate), "FREE IN ", "") else "OPEN FREE"
		else
			(price :: TextLabel).Text = if tools and tools.free(crate) then "FREE" else commas(crate.gems or crate.coins)
			openHolder.Visible = have > 0
			buyHolder.Position = UDim2.new(0.5, if have > 0 then -64 else 0, 1, -10)
		end
	end
	State.Changed:Connect(refresh)
	refresh()
	local last = 0
	FX.loop("Crates", function(t)
		if t - last > 0.5 then
			last = t
			refresh()
		end
	end)
end

local function soon()
	Windows.toast("COMING SOON", "robux")
end

local function buildShop()
	local w = window("Shop", "SHOP", "shop", hex("ffe14d"), hex("ff6a00"), { { "featured", "OFFERS", "robux" }, { "rifles", "RIFLES", "target" }, { "bullets", "BULLETS", "rocket" }, { "skins", "SKINS", "player" } })
	local pane = w.panes.featured
	for i, offer in State.Offers :: { any } do
		local c = Skins.Auras[offer.id]
		-- dark in the middle, so the fire shines
		local card, face = Kit.card(pane.frame, c[3]:Lerp(Color3.new(), 0.25), c[3]:Lerp(Color3.new(), 0.82), i, UDim2.fromOffset(264, 404), UDim2.fromOffset((i - 1) * 279, 0))
		table.insert(pane.cards, card)
		local frame = make("Frame", { Name = "Edge", Size = UDim2.new(1, -10, 1, -10), Position = UDim2.fromOffset(5, 5), BackgroundTransparency = 1, ZIndex = 4 }, face)
		Kit.corner(frame, 9)
		local line = Kit.stroke(frame, 3, WHITE)
		local shimmer = make("UIGradient", { Color = ColorSequence.new({ ColorSequenceKeypoint.new(0, c[2]), ColorSequenceKeypoint.new(0.5, c[1]), ColorSequenceKeypoint.new(1, c[3]) }) }, line)
		Kit.gleam(face, 12, "Shop", 3.4 + i * 0.5)
		-- you in the outfit, burning, looking left and right
		preview(face, "Auras", { id = offer.id, dressed = true }, UDim2.fromOffset(220, 186), UDim2.new(0.5, 0, 0, 160), "Shop", -24)
		Kit.title(face, offer.name, 15, WHITE, c[2], { Size = UDim2.new(1, 0, 0, 26), Position = UDim2.fromOffset(0, 10), ZIndex = 9 })
		local tag = Kit.rarity(face, "Exclusive", UDim2.new(0.5, 0, 0, 42), nil, "Shop")
		tag.ZIndex = 9
		-- the four things in the set
		for n, thing in { { "RIFLE", "Rifles" }, { "BULLET", "Bullets" }, { "SKIN", "player" }, { "AURA", "aura" } } do
			local x = 14 + (n - 1) * 60
			local well = make("Frame", { Name = thing[1], Size = UDim2.fromOffset(54, 50), Position = UDim2.fromOffset(x, 262), BackgroundColor3 = c[3]:Lerp(Color3.new(), 0.7), BackgroundTransparency = 0.15, ZIndex = 7 }, face)
			Kit.corner(well, 10)
			Kit.stroke(well, 2.5, c[2])
			if n <= 2 then
				preview(well, thing[2], { id = offer.id }, if n == 1 then UDim2.fromOffset(52, 40) else UDim2.fromOffset(44, 38), UDim2.fromScale(0.5, 0.5), "Shop", 0)
			else
				Kit.icon(well, thing[2], 42, UDim2.fromScale(0.5, 0.5), nil, 8)
			end
			Kit.text(face, thing[1], 8.5, { Size = UDim2.fromOffset(60, 14), Position = UDim2.fromOffset(x - 3, 315), ZIndex = 8 })
		end
		local buy: GuiButton
		buy = Kit.button(face, { size = Vector2.new(216, 54), position = UDim2.new(0.5, 0, 1, -10), anchor = Vector2.new(0.5, 1), color = "green", icon = "robux", text = tostring(offer.robux), textSize = 20, iconSize = 36, group = "Shop", gleam = true, onClick = function(button)
			local answer = State.buySet(offer.id)
			if answer == "bought" then
				State.wearSet(offer.id)
				Windows.sparkle(button, "star", 14)
				Windows.toast(offer.name .. " ON", "check", hex("1d6b2a"))
			elseif answer == "test" then
				Windows.sparkle(button, "star", 20)
				Windows.toast("STUDIO TEST: UNLOCKED", "check", hex("1d6b2a"))
			elseif answer == "soon" then
				soon()
			end
		end })
		local label = buy:FindFirstChildWhichIsA("TextLabel", true)
		if label then
			label.TextXAlignment = Enum.TextXAlignment.Left -- WEAR is wider than the price, it may not cover the sign
		end
		local calm = false
		buy.AnchorPoint, buy.Position = Vector2.new(0.5, 0.5), UDim2.fromScale(0.5, 0.5)
		local beat = make("UIScale", {}, buy)
		FX.loop("Shop", function(t) -- the button breathes until the set is yours
			beat.Scale = if calm then 1 else 1 + 0.03 * math.max(0, math.sin(t * 3.2 + i))
			shimmer.Rotation = 45 + math.sin(t * 1.4 + i) * 60
		end)
		local function refresh()
			if label then
				local owned = State.Owned["Rifles" .. offer.id]
				local on = owned and State.Equipped.Rifles == offer.id and State.Equipped.Bullets == offer.id and State.Equipped.Players == offer.id and State.Equipped.Auras == offer.id
				label.Text = if on then "ON" elseif owned then "WEAR" else tostring(offer.robux)
				calm = owned
			end
		end
		State.Changed:Connect(refresh)
		refresh()
	end
	Kit.text(pane.frame, "TODAY'S PICKS", 14, { Size = UDim2.fromOffset(300, 20), Position = UDim2.fromOffset(2, 420), TextXAlignment = Enum.TextXAlignment.Left, TextColor3 = Theme.Yellow })
	for i, pick in { { "Rifles", "dragon" }, { "Bullets", "phoenix" }, { "Players", "cascade" }, { "Auras", "inferno" } } do
		buyCard(pane, pick[1], find(pick[1], pick[2]), i + 3, "Shop", UDim2.fromOffset(194, 190), UDim2.fromOffset((i - 1) * 209, 452))
	end
	for name, kind in { rifles = "Rifles", bullets = "Bullets", skins = "Players" } do
		grid(w.panes[name], Vector2.new(194, 190), 15)
		for i, item in (Catalog :: any)[kind] do
			if item.id ~= "none" then
				buyCard(w.panes[name], kind, item, i, "Shop")
			end
		end
	end
end

-- Own windows, so the shop stays small: AURAS and CRATES (pictures on the right of the screen), COINS and GEMS (the + next to your money)
local function buildAuras()
	local w = window("Auras", "AURAS", "aura", hex("d9a6ff"), hex("6a1fd0"))
	grid(w.panes.main, Vector2.new(194, 190), 15)
	for i, item in Catalog.Auras :: { any } do
		if item.id ~= "none" then
			buyCard(w.panes.main, "Auras", item, i, "Auras")
		end
	end
end
local function buildCrates()
	local w = window("Crates", "CRATES", "crate3", hex("7ce0ff"), hex("1d5fe0"), nil, 640)
	grid(w.panes.main, Vector2.new(264, 234), 13) -- room between the name and the button
	for i, crate in CrateData.List :: { any } do
		crateCard(w.panes.main, crate, i)
	end
end
local function buildMoney(id: string, icon: string, list: { any }, a: Color3, b: Color3)
	local w = window(id, string.upper(id), icon, a, b, nil, 406)
	grid(w.panes.main, Vector2.new(196, 246), 13)
	for i, offer in list do
		local slot, face = Kit.card(w.panes.main.frame, a, b, i)
		table.insert(w.panes.main.cards, slot)
		if offer.tag then
			Kit.gleam(face, 12, id, 4)
		end
		Kit.icon(face, icon, 80 + i * 11, UDim2.new(0.5, 0, 0, 80))
		Kit.text(face, commas(offer.amount), 22, { Size = UDim2.new(1, 0, 0, 28), Position = UDim2.fromOffset(0, 148) })
		Kit.button(face, { size = Vector2.new(164, 50), position = UDim2.new(0.5, 0, 1, -10), anchor = Vector2.new(0.5, 1), color = "green", icon = "robux", text = tostring(offer.robux), textSize = 17, iconSize = 32, group = id, onClick = soon })
		if offer.tag then
			local tag = make("Frame", { Name = "Tag", Size = UDim2.fromOffset(#offer.tag * 9 + 16, 22), Position = UDim2.fromOffset(-6, 6), Rotation = -5, BackgroundColor3 = hex("ff2e48"), ZIndex = 8 }, face)
			Kit.corner(tag, 6)
			Kit.stroke(tag, 3)
			Kit.text(tag, offer.tag, 9, { ZIndex = 9 })
		end
	end
end

local function buildCollection()
	local w = window("Collection", "COLLECTION", "collection", hex("d68bff"), hex("7c22d6"), { { "Rifles", "RIFLES", "target" }, { "Bullets", "BULLETS", "rocket" }, { "Players", "SKINS", "player" }, { "Auras", "AURAS", "aura" }, { "Crates", "CRATES", "crate3" } })
	-- Right side: the chosen item, turning slowly
	local detail = Kit.panel(w.body, UDim2.new(0, 238, 1, -24), UDim2.new(1, -250, 0, 12), 12, Theme.Slate, "weld")
	detail.ZIndex = 6
	local stage = make("Frame", { Name = "Stage", Size = UDim2.new(1, -24, 0, 190), Position = UDim2.fromOffset(12, 12), BackgroundColor3 = WHITE, ZIndex = 4 }, detail)
	Kit.corner(stage, 12)
	Kit.stroke(stage, 4)
	local stageFill = Kit.gradient(stage, WHITE, WHITE)
	Kit.tile(stage, "halftone", 18, 0.8, 12, 4)
	local rays = make("ImageLabel", { BackgroundTransparency = 1, AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromOffset(190, 190), ImageTransparency = 0.4, ZIndex = 4 }, stage)
	Art.texture(rays, "rays")
	FX.loop("Collection", function(t)
		rays.Rotation = t * 16 % 360
	end)
	local holder = make("Frame", { Name = "Item", Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1, ZIndex = 5 }, stage)
	local name = Kit.text(detail, "", 14, { Size = UDim2.new(1, 0, 0, 20), Position = UDim2.fromOffset(0, 216) })
	local tagHolder = make("Frame", { Name = "TagHolder", Size = UDim2.new(1, 0, 0, 24), Position = UDim2.fromOffset(0, 246), BackgroundTransparency = 1, ZIndex = 5 }, detail)
	local buttons: { [string]: GuiObject } = {}
	local selected: { [string]: string } = table.clone(State.Equipped)
	selected.Crates = "common"
	local odds = make("Frame", { Name = "Odds", Size = UDim2.new(1, -24, 0, 78), Position = UDim2.fromOffset(12, 269), BackgroundTransparency = 1, ZIndex = 5 }, detail)
	local stop: (() -> ())? = nil
	local refreshDetail: () -> ()
	local function action(key: string, text: string, color: string, iconName: string, click: (GuiButton) -> ())
		buttons[key] = Kit.button(detail, { size = Vector2.new(200, 56), position = UDim2.new(0.5, 0, 1, -14), anchor = Vector2.new(0.5, 1), color = color, icon = iconName, text = text, textSize = 14, iconSize = 32, group = "Collection", onClick = click }).Parent :: GuiObject
	end
	action("equip", "EQUIP", "green", "check", function(button)
		local kind = w.shown
		State.Equipped[kind] = selected[kind]
		Windows.sparkle(button, "star", 12)
		State.fire()
	end)
	action("on", "EQUIPPED", "grey", "check", function() end)
	action("crate", "OPEN", "gold", "chest", function(button)
		local tools = Windows.CrateTools
		if tools and State.crates(selected.Crates) > 0 or tools and CrateData.byId[selected.Crates].wait and tools.waiting(CrateData.byId[selected.Crates]) <= 0 then
			(tools :: CrateTools).open(selected.Crates, "Collection")
		else
			FX.shake(button.Parent :: GuiObject)
		end
	end)
	action("shop", "GET IT", "gold", "shop", function()
		if w.shown == "Crates" then
			Windows.open("Crates")
			return
		end
		local item = find(w.shown, selected[w.shown])
		if item and item.set then
			Windows.open("Shop", "featured")
		elseif w.shown == "Auras" then
			Windows.open("Auras")
		else
			Windows.open("Shop", (({ Rifles = "rifles", Bullets = "bullets", Players = "skins" } :: any)[w.shown]))
		end
	end)
	local shownItem = ""
	-- a crate: its picture, how many you have, what is inside
	local function crateDetail()
		local crate = CrateData.byId[selected.Crates]
		local have = State.crates(crate.id)
		if shownItem ~= "Crates" .. crate.id then
			shownItem = "Crates" .. crate.id
			if stop then
				stop()
			end
			holder:ClearAllChildren()
			odds:ClearAllChildren()
			local picture = Kit.icon(holder, "crate" .. (crate.tier + 1), 178, UDim2.fromScale(0.5, 0.5))
			stop = FX.loop("Collection", function(t)
				picture.Position = UDim2.new(0.5, 0, 0.5, math.sin(t * 2) * 5)
			end)
			local a, b = itemColors(crate)
			stageFill.Color = ColorSequence.new(Kit.deep(b, 0.68), Kit.deep(b, 0.42))
			name.Text = crate.name
			tagHolder:ClearAllChildren()
			Kit.rarity(tagHolder, crate.rarity, UDim2.fromScale(0.5, 0))
			for i, chance in crate.chances do
				local x, y = (i - 1) % 2 * 108, (i - 1) // 2 * 25
				Kit.text(odds, chance[1], 9, { Size = UDim2.fromOffset(74, 20), Position = UDim2.fromOffset(x, y), TextXAlignment = Enum.TextXAlignment.Left, TextColor3 = Theme.Rarity[chance[1]][1] })
				Kit.text(odds, chance[2] .. "%", 9, { Size = UDim2.fromOffset(100, 20), Position = UDim2.fromOffset(x, y), TextXAlignment = Enum.TextXAlignment.Right })
			end
			FX.bump(stage)
		end
		local can = have > 0 or crate.wait ~= nil
		buttons.equip.Visible, buttons.on.Visible = false, false
		buttons.crate.Visible, buttons.shop.Visible = can, not can
	end
	refreshDetail = function()
		local kind = w.shown
		odds.Visible = kind == "Crates"
		if kind == "Crates" then
			crateDetail()
			return
		end
		buttons.crate.Visible = false
		local item = find(kind, selected[kind] or "")
		if not item then
			return
		end
		if shownItem ~= kind .. item.id then
			shownItem = kind .. item.id
			if stop then
				stop()
			end
			holder:ClearAllChildren()
			local size = if kind == "Players" or kind == "Auras" then UDim2.fromOffset(150, 176) else UDim2.fromOffset(206, 150)
			stop = preview(holder, kind, item, size, UDim2.fromScale(0.5, 0.5), "Collection", 26)
			local a, b = itemColors(item)
			stageFill.Color = ColorSequence.new(Kit.deep(b, 0.68), Kit.deep(b, 0.42))
			name.Text = item.name
			tagHolder:ClearAllChildren()
			Kit.rarity(tagHolder, item.rarity, UDim2.fromScale(0.5, 0))
			FX.bump(stage)
		end
		local has, on = State.has(item), State.Equipped[kind] == item.id
		buttons.equip.Visible = has and not on
		buttons.on.Visible = on
		buttons.shop.Visible = not has
	end
	for kind, pane in w.panes do
		pane.frame.Size = UDim2.new(1, -262, 1, -12)
		grid(pane, Vector2.new(176, 150), 15)
		pane.frame:GetPropertyChangedSignal("Visible"):Connect(function()
			if pane.frame.Visible then
				refreshDetail()
			end
		end)
		if kind == "Crates" then
			for i, crate in CrateData.List :: { any } do
				local a, b = itemColors(crate)
				local card, face = Kit.card(pane.frame, a, b, i)
				table.insert(pane.cards, card)
				local picture = Kit.icon(face, "crate" .. i, 104, UDim2.new(0.5, 0, 0, 66))
				Kit.text(face, string.gsub(crate.name, " CRATE", ""), 13, { Size = UDim2.new(1, 0, 0, 20), Position = UDim2.fromOffset(0, 119) })
				local chosen = Kit.stroke(make("Frame", { Name = "Chosen", Size = UDim2.new(1, -10, 1, -10), Position = UDim2.fromOffset(5, 5), BackgroundTransparency = 1, ZIndex = 8 }, face), 3, WHITE)
				Kit.corner(chosen.Parent :: Instance, 9)
				local plate, count = countBadge(face, UDim2.new(1, -8, 0, 8), 8)
				local hit = make("TextButton", { Name = "Pick", Text = "", BackgroundTransparency = 1, Size = UDim2.fromScale(1, 1), ZIndex = 10 }, face)
				local function refresh()
					local have = State.crates(crate.id)
					plate.Visible, count.Text = have > 0, "x" .. have
					picture.ImageTransparency = if have > 0 or crate.wait then 0 else 0.45;
					(chosen.Parent :: GuiObject).Visible = selected.Crates == crate.id
				end
				hit.Activated:Connect(function()
					selected.Crates = crate.id
					State.fire()
				end)
				State.Changed:Connect(refresh)
				refresh()
			end
			continue
		end
		for i, item in (Catalog :: any)[kind] do
			local a, b = itemColors(item)
			local card, face = Kit.card(pane.frame, a, b, i)
			table.insert(pane.cards, card)
			preview(face, kind, item, if kind == "Players" or kind == "Auras" then UDim2.fromOffset(150, 98) else UDim2.fromOffset(150, 80), UDim2.new(0.5, 0, 0, if kind == "Players" or kind == "Auras" then 66 else 74), "Collection", 0)
			Kit.text(face, item.name, 13, { Size = UDim2.new(1, 0, 0, 20), Position = UDim2.fromOffset(0, 119) })
			Kit.rarity(face, item.rarity, UDim2.fromOffset(10, 10), Vector2.zero)
			local chosen = Kit.stroke(make("Frame", { Name = "Chosen", Size = UDim2.new(1, -10, 1, -10), Position = UDim2.fromOffset(5, 5), BackgroundTransparency = 1, ZIndex = 8 }, face), 3, WHITE)
			Kit.corner(chosen.Parent :: Instance, 9)
			local tick = Kit.icon(face, "check", 36, UDim2.new(1, -12, 0, 12), nil, 9)
			local lock = make("Frame", { Name = "Locked", Size = UDim2.fromScale(1, 1), BackgroundColor3 = Theme.Ink, BackgroundTransparency = 0.45, ZIndex = 7 }, face)
			Kit.corner(lock, 12)
			Kit.icon(lock, "lock", 44, UDim2.new(0.5, 0, 0, 74), nil, 8)
			local hit = make("TextButton", { Name = "Pick", Text = "", BackgroundTransparency = 1, Size = UDim2.fromScale(1, 1), ZIndex = 10 }, face)
			local function refresh()
				lock.Visible = not State.has(item)
				tick.Visible = State.Equipped[kind] == item.id;
				(chosen.Parent :: GuiObject).Visible = selected[kind] == item.id
			end
			hit.Activated:Connect(function()
				selected[kind] = item.id
				State.fire()
			end)
			State.Changed:Connect(refresh)
			refresh()
		end
	end
	State.Changed:Connect(function()
		if open == w then
			refreshDetail()
		end
	end)
end

local function reward(parent: Instance, coins: number?, gems: number?, y: number)
	local list = {}
	if coins then
		table.insert(list, { "coin", commas(coins) })
	end
	if gems then
		table.insert(list, { "gem", commas(gems) })
	end
	for i, entry in list do
		local width = 38 + #entry[2] * 12 + 4
		local x = if #list == 1 then 0 else (i - 1.5) * 150
		Kit.icon(parent, entry[1], 32, UDim2.new(0.5, x - width / 2 + 16, 0, y))
		Kit.text(parent, entry[2], 13, { Size = UDim2.fromOffset(#entry[2] * 12 + 4, 20), Position = UDim2.new(0.5, x - width / 2 + 38, 0, y - 10), TextXAlignment = Enum.TextXAlignment.Left })
	end
end

-- The quests as rows. Used by the window and by the board in the lobby (Boards.client), both always show the same.
function Windows.questRows(parent: Instance, group: string, step: number): { Frame }
	local rows = {}
	for i, quest in Catalog.Quests :: { any } do
		local slot = make("Frame", { Name = "Slot", Size = UDim2.fromOffset(823, 98), Position = UDim2.fromOffset(2, (i - 1) * step), BackgroundTransparency = 1, ZIndex = 4 }, parent)
		local row = make("Frame", { Name = "Row", Size = UDim2.fromScale(1, 1), AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), BackgroundColor3 = if quest.have >= quest.need then hex("2b6a40") else Theme.Row, ZIndex = 4 }, slot)
		Kit.corner(row, 12)
		Kit.stroke(row, 4)
		Kit.tile(row, "halftone", 16, 0.9, 12, 4)
		Kit.rim(row, 12, 2.5, if quest.have >= quest.need then hex("7fe08a") else Theme.Edge, nil, 4)
		rows[i] = row
		Kit.icon(row, quest.icon, 70, UDim2.new(0, 50, 0.5, 0))
		Kit.text(row, quest.name, 15, { Size = UDim2.fromOffset(330, 22), Position = UDim2.fromOffset(100, 17), TextXAlignment = Enum.TextXAlignment.Left })
		local green = Theme.Buttons.green
		Kit.bar(row, UDim2.fromOffset(330, 24), UDim2.fromOffset(100, 54), green[1], green[2], quest.have / quest.need, commas(quest.have) .. " / " .. commas(quest.need))
		Kit.icon(row, if quest.coins then "coin" else "gem", 46, UDim2.new(0, 498, 0.5, 0))
		Kit.text(row, "+" .. (quest.coins or quest.gems), 16, { Size = UDim2.fromOffset(90, 24), Position = UDim2.new(0, 526, 0.5, -12), TextXAlignment = Enum.TextXAlignment.Left })
		if quest.have >= quest.need then
			local check = Kit.icon(row, "check", 58, UDim2.new(1, -92, 0.5, 0))
			local claim = Kit.button(row, { size = Vector2.new(150, 58), position = UDim2.new(1, -18, 0.5, 0), anchor = Vector2.new(1, 0.5), color = "gold", text = "CLAIM", textSize = 17, group = group, gleam = true, onClick = function(button)
				if quest.claimed then
					return
				end
				quest.claimed = true
				Windows.sparkle(button, if quest.coins then "coin" else "gem", 16)
				State.add(quest.coins, quest.gems)
			end })
			local function refresh()
				check.Visible = quest.claimed == true;
				(claim.Parent :: GuiObject).Visible = not quest.claimed
			end
			State.Changed:Connect(refresh)
			refresh()
		else
			Kit.text(row, math.floor(quest.have / quest.need * 100) .. "%", 18, { Size = UDim2.fromOffset(150, 30), Position = UDim2.new(1, -168, 0.5, -15), TextColor3 = Theme.Mute })
		end
	end
	return rows
end

local function buildQuests()
	local w = window("Quests", "QUESTS", "quests", hex("8cff6b"), hex("1f9e2c"))
	local pane = w.panes.main
	for _, row in Windows.questRows(pane.frame, "Quests", 110) do
		table.insert(pane.cards, row)
	end
end

local function buildDaily()
	local w = window("Daily", "DAILY GIFT", "gift", hex("ff9bd6"), hex("d6127a"))
	local pane = w.panes.main
	for day, gift in Catalog.Daily :: { any } do
		local column, line = (day - 1) % 4, (day - 1) // 4
		local last = day == #Catalog.Daily
		local taken, today = day < Catalog.Today, day == Catalog.Today
		local a, b = hex("9da0e0"), hex("4a4c96")
		if taken then
			a, b = hex("83859a"), hex("55566a")
		elseif today then
			a, b = hex("ffe14d"), hex("ff8a00")
		elseif last then
			a, b = hex("dd9bff"), hex("a030d0")
		end
		local card, face = Kit.card(pane.frame, a, b, day, UDim2.fromOffset(if last then 403 else 194, 206), UDim2.fromOffset(2 + column * 209, line * 222))
		table.insert(pane.cards, card)
		Kit.text(face, "DAY " .. day, 14, { Size = UDim2.new(1, 0, 0, 20), Position = UDim2.fromOffset(0, 12) })
		if last then -- a wall, soft light and the real crate of the game (the violet one, EPIC)
			local wall = face:FindFirstChild("Texture") :: ImageLabel
			Art.texture(wall, "brick")
			wall.TileSize, wall.ImageTransparency = UDim2.fromOffset(110, 110), 0.1
			make("ImageLabel", { Name = "Light", BackgroundTransparency = 1, AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.new(0.5, 0, 0, 88), Size = UDim2.fromOffset(330, 210), ImageColor3 = hex("e08cff"), ImageTransparency = 0.45, ZIndex = 4 }, face)
			Art.texture(face:FindFirstChild("Light") :: ImageLabel, "glow")
			for _, s in { { -92, 74, 26 }, { 90, 100, 18 } } do
				local spark = make("ImageLabel", { Name = "Spark", BackgroundTransparency = 1, AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.new(0.5, s[1], 0, s[2]), Size = UDim2.fromOffset(s[3], s[3]), ImageColor3 = hex("ffe9c4"), ZIndex = 5 }, face)
				Art.texture(spark, "glint")
			end
		end
		Kit.icon(face, if last then "crate4" elseif gift.gems then "gem" else "coin", if last then 118 else 74, UDim2.new(0.5, 0, 0, 86))
		reward(face, gift.coins, gift.gems, if today then 134 else 158)
		if today then
			Kit.button(face, { size = Vector2.new(150, 44), position = UDim2.new(0.5, 0, 1, -8), anchor = Vector2.new(0.5, 1), color = "green", text = "CLAIM", textSize = 14, group = "Daily", gleam = true, onClick = function(button)
				(button.Parent :: GuiObject).Visible = false
				Windows.sparkle(button, "coin", 16)
				Kit.icon(face, "check", 60, UDim2.new(0.5, 0, 1, -32), nil, 9)
				State.add(gift.coins, gift.gems)
				Windows.toast("SEE YOU TOMORROW", "gift", hex("1d6b2a"))
			end })
		elseif taken then
			local cover = make("Frame", { Name = "Taken", Size = UDim2.fromScale(1, 1), BackgroundColor3 = Theme.Ink, BackgroundTransparency = 0.68, ZIndex = 8 }, face)
			Kit.corner(cover, 12)
			Kit.icon(cover, "check", 74, UDim2.fromScale(0.5, 0.42), nil, 9)
		elseif last then
			Kit.gleam(face, 12, "Daily", 4)
		end
	end
end

local function buildRanks()
	local w = window("Ranks", "RANKS", "trophy", hex("6fd2ff"), hex("1d5fe0"))
	local pane = w.panes.main
	local wins, current = Catalog.Wins, 1
	for i, rank in Catalog.Ranks :: { any } do
		if wins >= rank.wins then
			current = i
		end
	end
	local nextRank = (Catalog.Ranks :: any)[current + 1]
	for i, stat in Catalog.Stats :: { any } do
		local card, face = Kit.card(pane.frame, hex("5ec8ff"), hex("1d5fe0"), i, UDim2.fromOffset(194, 104), UDim2.fromOffset(2 + (i - 1) * 209, 0))
		table.insert(pane.cards, card)
		Kit.text(face, stat[2], 26, { Size = UDim2.new(1, 0, 0, 34), Position = UDim2.fromOffset(0, 24) })
		Kit.text(face, stat[1], 11, { Size = UDim2.new(1, 0, 0, 16), Position = UDim2.fromOffset(0, 70) })
	end
	if nextRank then
		Kit.text(pane.frame, "NEXT RANK: " .. nextRank.name, 14, { Size = UDim2.fromOffset(500, 20), Position = UDim2.fromOffset(4, 134), TextXAlignment = Enum.TextXAlignment.Left, TextColor3 = Theme.Yellow })
		local from = (Catalog.Ranks :: any)[current].wins
		Kit.bar(pane.frame, UDim2.fromOffset(819, 28), UDim2.fromOffset(4, 164), hex("ffe866"), hex("ff9a00"), (wins - from) / (nextRank.wins - from), wins .. " / " .. nextRank.wins .. " WINS")
	end
	for i, rank in Catalog.Ranks :: { any } do
		local here = i == current
		local a, b = hex("5a6080"), hex("3a3f58")
		if here then
			a, b = hex("ffe14d"), hex("ff8a00")
		end
		local card, face = Kit.card(pane.frame, a, b, 10 + i, UDim2.fromOffset(153, 212), UDim2.fromOffset(2 + (i - 1) * 167, 216))
		table.insert(pane.cards, card)
		Kit.icon(face, rank.icon, 92, UDim2.new(0.5, 0, 0, 72))
		Kit.text(face, rank.name, 14, { Size = UDim2.new(1, 0, 0, 20), Position = UDim2.fromOffset(0, 132) })
		Kit.text(face, rank.wins .. " WINS", 11, { Size = UDim2.new(1, 0, 0, 16), Position = UDim2.fromOffset(0, 160), TextColor3 = hex("e8ecf8") })
		if here then
			Kit.gleam(face, 12, "Ranks", 4)
			Kit.text(face, "YOU", 12, { Size = UDim2.new(1, 0, 0, 18), Position = UDim2.fromOffset(0, 184) })
		elseif i > current then
			Kit.icon(face, "lock", 34, UDim2.new(1, -16, 0, 18), nil, 8)
		end
	end
end

local function buildSettings()
	local w = window("Settings", "SETTINGS", "settings", hex("d6d9e6"), hex("6b7086"))
	local pane = w.panes.main
	local function row(i: number, iconName: string, text: string): Frame
		local slot = make("Frame", { Name = "Slot", Size = UDim2.fromOffset(823, 76), Position = UDim2.fromOffset(2, (i - 1) * 88), BackgroundTransparency = 1, ZIndex = 4 }, pane.frame)
		local frame = make("Frame", { Name = "Row", Size = UDim2.fromScale(1, 1), AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), BackgroundColor3 = Theme.Row, ZIndex = 4 }, slot)
		Kit.corner(frame, 12)
		Kit.stroke(frame, 4)
		Kit.tile(frame, "halftone", 16, 0.9, 12, 4)
		Kit.rim(frame, 12, 2.5, Theme.Edge, nil, 4)
		table.insert(pane.cards, frame)
		Kit.icon(frame, iconName, 54, UDim2.new(0, 44, 0.5, 0))
		Kit.text(frame, text, 15, { Size = UDim2.new(0, 460, 1, 0), Position = UDim2.fromOffset(88, 1), TextXAlignment = Enum.TextXAlignment.Left })
		return frame
	end
	local function switch(i: number, iconName: string, text: string, on: boolean, changed: (boolean) -> ())
		local frame = row(i, iconName, text)
		local toggle = make("TextButton", { Name = "Switch", Text = "", AutoButtonColor = false, Size = UDim2.fromOffset(92, 46), AnchorPoint = Vector2.new(1, 0.5), Position = UDim2.new(1, -20, 0.5, 0), ZIndex = 5 }, frame)
		Kit.corner(toggle, 12)
		Kit.stroke(toggle, 4)
		local knob = make("Frame", { Name = "Knob", Size = UDim2.fromOffset(38, 38), AnchorPoint = Vector2.new(0, 0.5), BackgroundColor3 = WHITE, ZIndex = 6 }, toggle)
		Kit.corner(knob, 9)
		Kit.stroke(knob, 3)
		Kit.tile(knob, "stud", 38, 0.2, 9, 6)
		local function draw(time: number)
			FX.tween(knob, time, { Position = UDim2.new(0, if on then 50 else 4, 0.5, 0) }, Enum.EasingStyle.Back)
			FX.tween(toggle, time, { BackgroundColor3 = if on then hex("1fb52e") else hex("5b5f73") })
		end
		draw(0.01)
		toggle.Activated:Connect(function()
			on = not on
			draw(0.22)
			changed(on)
		end)
	end
	local player = game:GetService("Players").LocalPlayer
	switch(1, "music", "MUSIC", true, function(on) player:SetAttribute("Music", on) end)
	switch(2, "sound", "SOUNDS", true, function(on) player:SetAttribute("Sounds", on) end)
	switch(3, "bolt", "MOVING EFFECTS", true, function(on) FX.ReduceMotion = not on end)
	local speed = row(4, "rocket", "BULLET STEERING")
	local value = 5
	local label = Kit.text(speed, "5", 20, { Size = UDim2.fromOffset(60, 40), Position = UDim2.new(1, -142, 0.5, -19) })
	local function step(by: number)
		value = math.clamp(value + by, 1, 10)
		label.Text = tostring(value)
		player:SetAttribute("Steering", value)
		FX.bump(label)
	end
	Kit.button(speed, { size = Vector2.new(54, 52), position = UDim2.new(1, -20, 0.5, 0), anchor = Vector2.new(1, 0.5), color = "blue", text = "+", textSize = 20, group = "Settings", onClick = function() step(1) end })
	Kit.button(speed, { size = Vector2.new(54, 52), position = UDim2.new(1, -150, 0.5, 0), anchor = Vector2.new(1, 0.5), color = "blue", text = "-", textSize = 20, group = "Settings", onClick = function() step(-1) end })
end

local function buildPlay(maps: { any })
	local w = window("Play", "CHOOSE A MAP", "pin", hex("7cf0ff"), hex("0a84c9"))
	local pane = w.panes.main
	grid(pane, Vector2.new(194, 206), 15)
	local icons = { ["Oil Rig"] = "fire", ["Hydro Dam"] = "house", ["Airport"] = "cloud", ["Rocket Base"] = "rocket", ["Rail Yard"] = "clock", ["Cargo Ship"] = "chest", ["Frost Valley"] = "star" }
	local function card(order: number, name: string, tag: string, iconName: string, a: Color3, b: Color3, pick: () -> number, rainbow: boolean)
		local slot, face = Kit.card(pane.frame, a, b, order)
		table.insert(pane.cards, slot)
		if rainbow then
			local fill = face:FindFirstChildOfClass("UIGradient") :: UIGradient
			fill.Rotation = 0
			FX.rainbow("Play", fill)
		end
		if rainbow then
			Kit.icon(face, iconName, 86, UDim2.new(0.5, 0, 0, 58))
		else
			local picture = make("ImageLabel", { Name = "Picture", AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.new(0.5, 0, 0, 8), Size = UDim2.fromOffset(172, 97), BackgroundColor3 = b, ZIndex = 5 }, face)
			Kit.corner(picture, 8)
			Kit.stroke(picture, 3)
			Art.map(picture, name)
		end
		Kit.text(face, string.upper(name), 13, { Size = UDim2.new(1, 0, 0, 18), Position = UDim2.fromOffset(0, 108) })
		Kit.text(face, tag, 17, { FontFace = Theme.Body, Size = UDim2.new(1, 0, 0, 18), Position = UDim2.fromOffset(0, 130) })
		Kit.button(face, { size = Vector2.new(150, 44), position = UDim2.new(0.5, 0, 1, -8), anchor = Vector2.new(0.5, 1), color = if rainbow then "gold" else "green", text = "PLAY", textSize = 15, group = "Play", onClick = function()
			Windows.close()
			if Windows.OnPlay then
				Windows.OnPlay(pick())
			end
		end })
	end
	card(0, "ANY MAP", "SURPRISE ME", "dice", WHITE, WHITE, function() return math.random(#maps) end, true)
	for i, map in maps do
		local looks = (Catalog.MapLooks :: any)[map.Name] or { hex("d6d9e6"), hex("6b7086"), "" }
		card(i, map.Name, looks[3], (icons :: any)[map.Name] or "pin", looks[1], looks[2], function() return i end, false)
	end
end

function Windows.build(screen: ScreenGui, maps: { any })
	gui = screen
	shade = make("TextButton", { Name = "Shade", Modal = true, Text = "", AutoButtonColor = false, Size = UDim2.new(1, 0, 1, 200), Position = UDim2.fromOffset(0, -100), BackgroundColor3 = hex("060e1e"), BackgroundTransparency = 1, Visible = false, ZIndex = 20 }, screen)
	shade.Activated:Connect(function(input: InputObject) -- beside the window closes it, a click on the window itself does not
		local window = open
		if window and input then
			local panel = window.root:FindFirstChild("Panel") :: GuiObject
			local at, from, size = input.Position, panel.AbsolutePosition, panel.AbsoluteSize
			if at.X >= from.X and at.X <= from.X + size.X and at.Y >= from.Y and at.Y <= from.Y + size.Y then
				return
			end
		end
		Windows.close()
	end)
	center = Kit.area(screen, "Windows", Vector2.new(0.5, 0.5), Vector2.new(0, 14), Vector2.new(900, 590))
	center.ZIndex = 30
	burst = make("ImageLabel", { Name = "Burst", BackgroundTransparency = 1, AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromOffset(10, 10), ImageTransparency = 1, ZIndex = 1 }, center)
	Art.texture(burst, "rays")
	make("UIGradient", { Color = FX.rainbowAt(0), Rotation = 45 }, burst)
	toasts = Kit.area(screen, "Toasts", Vector2.new(0.5, 0), Vector2.new(0, 96), Vector2.new(600, 200))
	toasts.ZIndex = 50
	make("UIListLayout", { HorizontalAlignment = Enum.HorizontalAlignment.Center, Padding = UDim.new(0, 12), SortOrder = Enum.SortOrder.LayoutOrder }, toasts)
	builders = {
		Play = function()
			buildPlay(maps)
		end,
		Shop = buildShop, Auras = buildAuras, Crates = buildCrates, Collection = buildCollection, Quests = buildQuests, Daily = buildDaily, Ranks = buildRanks, Settings = buildSettings,
		Coins = function()
			buildMoney("Coins", "coin", Catalog.Coins, hex("ffe14d"), hex("ff8a00"))
		end,
		Gems = function()
			buildMoney("Gems", "gem", Catalog.Gems, hex("7ce0ff"), hex("1d5fe0"))
		end,
	}
	ready = true
end

return Windows
