--!strict
-- Screen of the player: lobby HUD, match HUD and windows. the look of the lobby (UI/Theme).
-- Numbers are test data for now (UI/Catalog, UI/State).
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local StarterGui = game:GetService("StarterGui")

local UI = script.Parent:WaitForChild("UI")
local Art = require(UI:WaitForChild("Art"))
local Catalog = require(UI:WaitForChild("Catalog"))
local Controls = require(UI:WaitForChild("Controls"))
local FX = require(UI:WaitForChild("FX"))
local Kit = require(UI:WaitForChild("Kit"))
local Models = require(UI:WaitForChild("Models"))
local State = require(UI:WaitForChild("State"))
local Theme = require(UI:WaitForChild("Theme"))
local Windows = require(UI:WaitForChild("Windows"))
local MapBuilder = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("Maps"):WaitForChild("MapBuilder"))

local player = Players.LocalPlayer
local hex = Color3.fromHex
local make = Kit.make
Art.load()
task.spawn(require(script.Parent:WaitForChild("Avatar")).load) -- Roblox takes a few seconds for it, nobody waits

local gui = make("ScreenGui", { Name = "Hud", ResetOnSpawn = false, ZIndexBehavior = Enum.ZIndexBehavior.Sibling, DisplayOrder = 5 }, player:WaitForChild("PlayerGui"))
local function fit()
	local size = gui.AbsoluteSize
	Kit.setScale(math.clamp(math.min(size.X / 1280, size.Y / 690), 0.42, 1.6))
end

for _, item in { Enum.CoreGuiType.PlayerList, Enum.CoreGuiType.Health, Enum.CoreGuiType.Backpack } do
	pcall(StarterGui.SetCoreGuiEnabled, StarterGui, item, false)
end

-- Lobby ------------------------------------------------------------------------
local lobby: { Frame } = {}
local function area(list: { Frame }, name: string, anchor: Vector2, offset: Vector2, size: Vector2): Frame
	local frame = Kit.area(gui, name, anchor, offset, size)
	table.insert(list, frame)
	return frame
end

-- Money sits top right, the menu is in the middle of the left edge (-29 = half of Roblox's top bar), PLAY at the bottom, settings is a gear in the corner.
local money = area(lobby, "LobbyMoney", Vector2.new(1, 0), Vector2.new(-26, -10), Vector2.new(444, 48))
local function pill(iconName: string, x: number, value: number, id: string): (GuiObject, TextLabel)
	local frame = Kit.panel(money, UDim2.fromOffset(192, 48), UDim2.fromOffset(x, 0), 12, Theme.Slate, "weld")
	Kit.picture(frame, "disc", UDim2.fromOffset(58, 58), UDim2.new(0, 8, 0.5, 0), nil, 0, 6)
	Kit.picture(frame, "ring", UDim2.fromOffset(64, 64), UDim2.new(0, 8, 0.5, 0), if iconName == "coin" then Theme.Yellow else hex("a8ccff"), 0.05, 6)
	local icon = Kit.icon(frame, iconName, 38, UDim2.new(0, 8, 0.5, 0), nil, 7)
	local label = Kit.text(frame, Windows.commas(value), 15, { Size = UDim2.new(1, -88, 1, 0), Position = UDim2.fromOffset(42, 0) })
	Kit.button(frame, { size = Vector2.new(34, 34), position = UDim2.new(1, -7, 0.5, 0), anchor = Vector2.new(1, 0.5), color = "purple", text = "+", textSize = 17, onClick = function()
		Windows.open(id)
	end })
	return icon, label
end
local coinPill, coinText = pill("coin", 14, State.Coins, "Coins")
local gemPill, gemText = pill("gem", 252, State.Gems, "Gems")

local function open(id: string): () -> ()
	return function()
		Windows.toggle(id)
	end
end
local menu = area(lobby, "LobbyMenu", Vector2.new(0, 0.5), Vector2.new(26, -29), Vector2.new(240, 364))
local function brick(column: number, row: number, name: string, icon: string, a: string, b: string, id: string): TextButton
	return Kit.menuButton(menu, name, icon, hex(a), hex(b), UDim2.fromOffset(column * 124, row * 142), open(id))
end
brick(0, 0, "SHOP", "shop", "ff9fce", "a02a68", "Shop")
brick(1, 0, "ITEMS", "collection", "c9a2ff", "6a34c0", "Collection")
local quests = brick(0, 1, "QUESTS", "quests", "8df0c2", "1f7a58", "Quests")
local gift = brick(1, 1, "GIFT", "gift", "ffd08a", "a5601c", "Daily")
Kit.menuButton(menu, "RANKS", "trophy", hex("9cc6ff"), hex("2f55a8"), UDim2.fromOffset(4, 288), open("Ranks"), 232)
-- On phones the jump button is in that corner, so the gear goes above it
local touch = Controls.Touch
-- Right edge: only pictures with their name below, no bricks
local side = area(lobby, "LobbySide", Vector2.new(1, 0.5), Vector2.new(-22, if touch then -95 else -29), Vector2.new(120, 272))
Kit.pictureButton(side, "AURAS", "aura", 104, UDim2.fromOffset(8, 0), open("Auras"))
Kit.pictureButton(side, "CRATES", "crate3", 104, UDim2.fromOffset(8, 142), open("Crates"))
local gear = area(lobby, "LobbySettings", Vector2.new(1, 1), Vector2.new(-26, if touch then -190 else -30), Vector2.new(76, 76))
Kit.iconButton(gear, "SETTINGS", "settings", 76, open("Settings"))
local questBadge = Kit.badge(quests, "1")
local giftBadge = Kit.badge(gift, "!")
quests.Activated:Connect(function() questBadge.Visible = false end)
gift.Activated:Connect(function() giftBadge.Visible = false end)
local bottom = area(lobby, "LobbyPlay", Vector2.new(0.5, 1), Vector2.new(0, -30), Vector2.new(360, 104))
local play = Kit.button(bottom, { size = Vector2.new(360, 104), color = "rainbow", text = "", textSize = 40, glow = true, cut = true, onClick = function()
	local state = ReplicatedStorage:FindFirstChild("LobbyState")
	local join = state and state:FindFirstChild("Join") :: RemoteEvent?
	if join then
		Windows.close()
		join:FireServer() -- puts you on the platform
	end
end })
do -- the word between two stars, a line with a diamond under it
	local face = play:FindFirstChild("Face") :: Frame
	Kit.title(face, "PLAY", 34, Color3.new(1, 1, 1), hex("cdb6ff"), { Size = UDim2.new(1, 0, 0, 62), Position = UDim2.fromOffset(0, 14), ZIndex = 7 })
	Kit.rule(face, UDim2.new(0.5, 0, 0, 79), 190, hex("d9c4ff"), 7)
	for side = -1, 1, 2 do
		Kit.picture(face, "star", UDim2.fromOffset(34, 34), UDim2.new(0.5, side * 98, 0.5, -7), hex("e6d8ff"), 0.05, 7)
	end
end

-- Match --------------------------------------------------------------------------
local match: { Frame } = {}
local score = area(match, "MatchScore", Vector2.new(0.5, 0), Vector2.new(0, 8), Vector2.new(470, 96))
local points: { [string]: TextLabel } = {}
local lives: { [string]: { ImageLabel } } = {}
local function team(name: string, color: string, x: number)
	local c = Theme.Buttons[color]
	local box = Kit.panel(score, UDim2.fromOffset(150, 56), UDim2.fromOffset(x, 8), 12, Color3.new(1, 1, 1))
	Kit.gradient(box, c[1], c[2])
	Kit.stone(box, 0.3, 1);
	(box:FindFirstChild("Edge") :: ImageLabel).ImageColor3 = c[4]
	points[name] = Kit.text(box, "0", 28, { FontFace = Theme.Head })
	-- one crystal per player, dark when out
	lives[name] = {}
	for i = 1, 5 do
		local dot = Kit.picture(score, "crystal", UDim2.fromOffset(16, 29), UDim2.fromOffset(x + 23 + (i - 1) * 26, 84), c[4], 0, 3)
		dot.Name = name .. i
		lives[name][i] = dot
	end
end
team("Blue", "blue", 4)
team("Red", "red", 316)
local clock = Kit.panel(score, UDim2.fromOffset(142, 78), UDim2.fromOffset(164, 0), 12, Theme.Slate, "weld")
clock.ZIndex = 4
Kit.picture(clock, "star", UDim2.fromOffset(34, 34), UDim2.new(0.5, 0, 0, 1), Theme.Bone, 0, 7)
Kit.rule(clock, UDim2.new(0.5, 0, 0, 50), 104, Theme.Line, 6)
local timeText = Kit.text(clock, "0:00", 22, { FontFace = Theme.Head, Size = UDim2.new(1, 0, 0, 36), Position = UDim2.fromOffset(0, 13), TextColor3 = Theme.Yellow })
local roundText = Kit.text(clock, "ROUND 1", 9.5, { Size = UDim2.new(1, 0, 0, 20), Position = UDim2.fromOffset(0, 54), TextColor3 = Theme.Mute })

local leaveArea = area(match, "MatchLeave", Vector2.new(0, 0), Vector2.new(30, 22), Vector2.new(190, 58))
-- What you can use right now: the key, a picture, the name (UI/Controls)
local controls = Controls.build(gui)
local bulletModel = make("Frame", { Name = "Model", BackgroundTransparency = 1, Size = UDim2.new(1, 0, 0, 74), ZIndex = 5 }, controls.fire.face)
local smokeText = Kit.text(controls.smoke.face, "x1", 12, { Size = UDim2.fromOffset(36, 20), Position = UDim2.new(1, -40, 0, 6), ZIndex = 9 })

-- While you fly the bullet
local flight: { Frame } = {}
local fuel = area(flight, "FlightFuel", Vector2.new(0.5, 1), Vector2.new(0, -116), Vector2.new(460, 50))
local fuelBack = Kit.panel(fuel, UDim2.fromOffset(440, 46), UDim2.fromOffset(10, 0), 12, Theme.Slate, "weld")
local fuelFill, fuelText = Kit.bar(fuelBack, UDim2.new(1, -62, 0, 22), UDim2.fromOffset(50, 12), hex("ffffff"), hex("ffffff"), 1, "6.0")
FX.rainbow("flight", fuelFill:FindFirstChildOfClass("UIGradient") :: UIGradient);
(fuelFill:FindFirstChildOfClass("UIGradient") :: UIGradient).Rotation = 0
Kit.picture(fuel, "disc", UDim2.fromOffset(58, 58), UDim2.fromOffset(20, 23), nil, 0, 6)
Kit.picture(fuel, "ring", UDim2.fromOffset(64, 64), UDim2.fromOffset(20, 23), Theme.Violet:Lerp(Color3.new(1, 1, 1), 0.3), 0.05, 6)
Kit.icon(fuel, "rocket", 38, UDim2.fromOffset(20, 23), nil, 7)
local aim = area(flight, "FlightAim", Vector2.new(0.5, 0.5), Vector2.zero, Vector2.new(40, 40))
for _, bar in { { 18, 0 }, { 18, 28 }, { 0, 18 }, { 28, 18 } } do
	local tall = bar[1] == 18
	local tick = make("Frame", { Size = if tall then UDim2.fromOffset(3, 12) else UDim2.fromOffset(12, 3), Position = UDim2.fromOffset(bar[1], bar[2]), BackgroundColor3 = Theme.Bone, ZIndex = 3 }, aim)
	Kit.stroke(tick, 1.5)
end

-- Big words in the middle: "HIT!", "OUT OF FUEL"
local shout = Kit.area(gui, "Shout", Vector2.new(0.5, 0.5), Vector2.new(0, -150), Vector2.new(900, 60))
local shoutText = Kit.title(shout, "", 34, Color3.new(1, 1, 1), hex("c7abff"))
local shoutId = 0
local function say(text: string)
	shoutId += 1
	local id = shoutId
	shoutText.Text = string.upper(text)
	shout.Visible = text ~= ""
	if text ~= "" then
		local inner = shoutText.Parent :: Frame
		FX.bump(inner)
		task.delay(1.5, function()
			if shoutId == id then
				shout.Visible = false
			end
		end)
	end
end

-- Switching between lobby and match ------------------------------------------------
local mode = "lobby"
local function show()
	local flying = player:GetAttribute("Flying") == true
	for _, frame in lobby do
		frame.Visible = mode == "lobby" and not flying and not player:GetAttribute("Practice")
	end
	bottom.Visible = bottom.Visible and not player:GetAttribute("OnPad")
	local out = player:GetAttribute("Out") == true
	for _, frame in match do
		frame.Visible = mode == "match" and not flying and not out
	end
	score.Visible, leaveArea.Visible = mode == "match", (mode == "match" or player:GetAttribute("Practice") == true) and not flying
	for _, frame in flight do
		frame.Visible = flying
	end
	controls.show({ mode = mode, flying = flying, out = out, practice = player:GetAttribute("Practice") == true, pad = player:GetAttribute("OnPad") == true, plan = false })
	FX.setActive("hud", mode == "lobby")
	FX.setActive("match", mode == "match")
	FX.setActive("flight", flying)
end
local function setMode(new: string)
	mode = new
	show()
end
Kit.button(leaveArea, { size = Vector2.new(190, 58), color = "grey", text = "LOBBY", textSize = 15, icon = "exit", iconSize = 32, group = "match", onClick = Controls.leave })
if not Controls.Touch then
	local keys = {}
	for _, key in { "L", "A" } do
		keys[key] = Controls.key(leaveArea, key, UDim2.fromOffset(-10, -10), nil, 9)
	end
	local function which() -- in a booth you can't walk, there A takes you out
		keys.A.Visible, keys.L.Visible = player:GetAttribute("Practice") == true, player:GetAttribute("Practice") ~= true
	end
	player:GetAttributeChangedSignal("Practice"):Connect(which)
	which()
end
Windows.build(gui, MapBuilder.Data)
Windows.OnPlay = function(index: number)
	local remote = ReplicatedStorage:FindFirstChild("LobbyState")
	local go = remote and remote:FindFirstChild("Explore") :: RemoteEvent?
	if go then
		go:FireServer(index)
	end
end
-- The server decides where you are: a map number means a match, nothing means the lobby
local function whereAmI()
	local index = player:GetAttribute("Map")
	setMode(if index then "match" else "lobby")
	if typeof(index) == "number" then
		Windows.close()
	end
end
player:GetAttributeChangedSignal("Map"):Connect(whereAmI)
player:GetAttributeChangedSignal("Practice"):Connect(function()
	show()
end)
player:GetAttributeChangedSignal("OnPad"):Connect(function()
	show()
end)
player:GetAttributeChangedSignal("Out"):Connect(function()
	show()
end)

-- Live values -----------------------------------------------------------------------
local shownCoins, shownGems = State.Coins, State.Gems
local shownBullet = ""
local function refresh()
	if State.Coins ~= shownCoins then
		FX.count(coinText, shownCoins, State.Coins, Windows.commas)
		FX.bump(coinPill)
		shownCoins = State.Coins
	end
	if State.Gems ~= shownGems then
		FX.count(gemText, shownGems, State.Gems, Windows.commas)
		FX.bump(gemPill)
		shownGems = State.Gems
	end
	if State.Equipped.Bullets ~= shownBullet then
		shownBullet = State.Equipped.Bullets
		local id = shownBullet
		task.spawn(function() -- the model may still be on its way
			local model = Models.of("Bullets", id)
			if id == shownBullet then
				bulletModel:ClearAllChildren()
				Models.show(bulletModel, model, UDim2.fromOffset(92, 68), UDim2.new(0.5, 0, 0, 44), "match", 0, -25)
			end
		end)
	end
end
State.Changed:Connect(refresh)
refresh()

local function smokes()
	local left_ = player:GetAttribute("Smokes") or 0
	smokeText.Text = "x" .. left_
	controls.smoke.off.Visible = left_ == 0
	FX.bump(controls.smoke.card)
end
player:GetAttributeChangedSignal("Smokes"):Connect(smokes)
smokes()
player:GetAttributeChangedSignal("Flying"):Connect(function()
	if player:GetAttribute("Flying") then
		Windows.close()
		FX.bump(controls.fire.card)
	end
	show()
end)
player:GetAttributeChangedSignal("Fuel"):Connect(function()
	local left_ = player:GetAttribute("Fuel") or 0
	fuelFill.Size = UDim2.fromScale(math.clamp(left_ / (player:GetAttribute("Tank") or 6), 0, 1), 1)
	if fuelText then
		fuelText.Text = string.format("%.1f", left_)
	end
end)
player:GetAttributeChangedSignal("Shout"):Connect(function()
	local text = player:GetAttribute("Shout")
	if typeof(text) == "string" and text ~= "" then
		say(text)
	end
end)

gui:GetPropertyChangedSignal("AbsoluteSize"):Connect(fit)
fit()
shout.Visible = false
show()
if player:GetAttribute("Map") then
	whereAmI()
end

player:SetAttribute("BootHud", true)

-- Score, players and clock of the match, straight from the server
local matches = ReplicatedStorage:WaitForChild("Matches")
while true do
	task.wait(0.1)
	local index = player:GetAttribute("Map")
	local g = if index then matches:FindFirstChild(tostring(index)) else nil
	if g and mode == "match" then
		local ffa = g:GetAttribute("Ffa")
		local mine, best = player:GetAttribute("Rounds") or 0, 0
		for _, other in Players:GetPlayers() do
			if other ~= player and other:GetAttribute("Map") == index then
				best = math.max(best, other:GetAttribute("Rounds") or 0)
			end
		end
		for name, label in points do -- everyone for himself: left you, right the best of the others
			local text = tostring(if ffa then (if name == "Blue" then mine else best) else g:GetAttribute(name) or 0)
			if label.Text ~= text then
				label.Text = text
				FX.bump(label)
			end
			local size, left = g:GetAttribute(name .. "Size") or 0, g:GetAttribute(name .. "Left") or 0
			for i, dot in lives[name] do
				dot.Visible = i <= size
				dot.ImageColor3 = if i <= left then Theme.Buttons[if name == "Blue" then "blue" else "red"][4] else hex("3a3550")
				dot.ImageTransparency = if i <= left then 0 else 0.3
			end
		end
		local seconds = math.max(0, math.ceil((g:GetAttribute("Ends") or 0) - workspace:GetServerTimeNow()))
		timeText.Text = string.format("%d:%02d", seconds // 60, seconds % 60)
		timeText.TextColor3 = if seconds <= 10 and g:GetAttribute("Phase") == "Fight" then hex("ff8296") else Theme.Yellow
		roundText.Text = if g:GetAttribute("Phase") == "Plan" then "GET READY" else "ROUND " .. (g:GetAttribute("Round") or 1)
	end
end
