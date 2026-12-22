--!strict
-- Screen of the player: lobby HUD, match HUD and windows. Design 2 "Brick Pop".
-- Numbers are test data for now (UI/Catalog, UI/State).
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local StarterGui = game:GetService("StarterGui")

local UI = script.Parent:WaitForChild("UI")
local Art = require(UI:WaitForChild("Art"))
local Catalog = require(UI:WaitForChild("Catalog"))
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

local left = area(lobby, "LobbyLeft", Vector2.new(0, 0), Vector2.new(26, 14), Vector2.new(240, 390))
local function pill(iconName: string, y: number, value: number, tab: string): (Frame, TextLabel)
	local frame = Kit.panel(left, UDim2.fromOffset(216, 50), UDim2.fromOffset(14, y), 12, Theme.Slate, "weld")
	local icon = Kit.icon(frame, iconName, 66, UDim2.new(0, 12, 0.5, 0), nil, 7)
	local label = Kit.text(frame, Windows.commas(value), 15, { Size = UDim2.new(1, -100, 1, 0), Position = UDim2.fromOffset(52, 1), TextXAlignment = Enum.TextXAlignment.Left })
	Kit.button(frame, { size = Vector2.new(38, 38), position = UDim2.new(1, -6, 0.5, 0), anchor = Vector2.new(1, 0.5), color = "green", icon = "plus", iconSize = 20, onClick = function()
		Windows.open("Shop", tab)
	end })
	return icon.Parent :: Frame, label
end
local coinPill, coinText = pill("coin", 6, State.Coins, "coins")
local gemPill, gemText = pill("gem", 72, State.Gems, "coins")

local function open(id: string): () -> ()
	return function()
		Windows.toggle(id)
	end
end
local shop = Kit.menuButton(left, "SHOP", "shop", hex("ff8ad1"), hex("ff2e9a"), UDim2.fromOffset(0, 146), open("Shop"))
Kit.menuButton(left, "ITEMS", "collection", hex("e29bff"), hex("7c22d6"), UDim2.fromOffset(126, 146), open("Collection"))
local quests = Kit.menuButton(left, "QUESTS", "quests", hex("a6ff8a"), hex("1f9e2c"), UDim2.fromOffset(0, 272), open("Quests"))
local gift = Kit.menuButton(left, "GIFT", "gift", hex("ffc56b"), hex("e8590c"), UDim2.fromOffset(126, 272), open("Daily"))
local questBadge = Kit.badge(quests, "1")
local giftBadge = Kit.badge(gift, "!")
quests.Activated:Connect(function() questBadge.Visible = false end)
gift.Activated:Connect(function() giftBadge.Visible = false end)
local _ = shop

local right = area(lobby, "LobbyRight", Vector2.new(1, 0), Vector2.new(-26, 20), Vector2.new(234, 108))
Kit.menuButton(right, "RANKS", "trophy", hex("6fd2ff"), hex("1d5fe0"), UDim2.fromOffset(0, 0), open("Ranks"))
Kit.menuButton(right, "SETTINGS", "settings", hex("d6d9e6"), hex("6b7086"), UDim2.fromOffset(126, 0), open("Settings"))

local bottom = area(lobby, "LobbyPlay", Vector2.new(0.5, 1), Vector2.new(0, -30), Vector2.new(360, 104))
Kit.button(bottom, { size = Vector2.new(360, 104), color = "rainbow", text = "PLAY", textSize = 46, glow = true, gleam = true, onClick = open("Play") })

-- What you are carrying. Click to change it.
local loadout = area(lobby, "LobbyLoadout", Vector2.new(1, 1), Vector2.new(-28, -30), Vector2.new(250, 148))
local loadCard, loadFace = Kit.card(loadout, hex("6fd2ff"), hex("1d6ee6"), 0)
local loadModel = make("Frame", { Name = "Model", BackgroundTransparency = 1, Size = UDim2.new(1, 0, 0, 96), ZIndex = 5 }, loadFace)
local loadName = Kit.text(loadFace, "", 13, { Size = UDim2.new(1, 0, 0, 18), Position = UDim2.fromOffset(0, 94) })
Kit.text(loadFace, "tap to change", 15, { FontFace = Theme.Body, Size = UDim2.new(1, 0, 0, 18), Position = UDim2.fromOffset(0, 118) })
local loadHit = make("TextButton", { Name = "Change", Text = "", BackgroundTransparency = 1, Size = UDim2.fromScale(1, 1), ZIndex = 9 }, loadFace)
loadHit.Activated:Connect(open("Collection"))
loadHit.MouseEnter:Connect(function() FX.tween(FX.scaleOf(loadCard), 0.16, { Scale = 1.05 }, Enum.EasingStyle.Back) end)
loadHit.MouseLeave:Connect(function() FX.tween(FX.scaleOf(loadCard), 0.16, { Scale = 1 }) end)

-- Match --------------------------------------------------------------------------
local match: { Frame } = {}
local score = area(match, "MatchScore", Vector2.new(0.5, 0), Vector2.new(0, 8), Vector2.new(470, 96))
local function team(name: string, color: string, x: number, points: string)
	local c = Theme.Buttons[color]
	local box = Kit.panel(score, UDim2.fromOffset(150, 60), UDim2.fromOffset(x, 4), 12, Color3.new(1, 1, 1))
	Kit.gradient(box, c[1], c[2])
	Kit.tile(box, "stud", 24, 0.35, 12, 2)
	Kit.text(box, points, 28, { Position = UDim2.fromOffset(0, 2) })
	-- one dot per player, dark when out
	for i = 1, 4 do
		local dot = make("Frame", { Name = name .. i, Size = UDim2.fromOffset(18, 18), Position = UDim2.fromOffset(x + 27 + (i - 1) * 26, 74), BackgroundColor3 = if (name == "Red" and i > 2) then hex("2b2e3b") else c[2], ZIndex = 3 }, score)
		Kit.corner(dot, 6)
		Kit.stroke(dot, 3)
	end
end
team("Blue", "blue", 4, "2")
team("Red", "red", 316, "1")
local clock = Kit.panel(score, UDim2.fromOffset(142, 70), UDim2.fromOffset(164, 0), 12, Theme.Slate, "weld")
clock.ZIndex = 4
local timeText = Kit.text(clock, "1:30", 24, { Size = UDim2.new(1, 0, 0, 40), Position = UDim2.fromOffset(0, 6) })
Kit.text(clock, "ROUND 4", 10, { Size = UDim2.new(1, 0, 0, 14), Position = UDim2.fromOffset(0, 48), TextColor3 = Theme.Yellow })

local leaveArea = area(match, "MatchLeave", Vector2.new(0, 0), Vector2.new(26, 16), Vector2.new(150, 50))
local health = area(match, "MatchHealth", Vector2.new(0, 1), Vector2.new(30, -30), Vector2.new(330, 60))
local healthBack = Kit.panel(health, UDim2.fromOffset(300, 44), UDim2.fromOffset(28, 8), 12, Theme.Slate, "weld")
local healthFill, healthText = Kit.bar(healthBack, UDim2.new(1, -52, 0, 22), UDim2.fromOffset(40, 11), hex("8cff6b"), hex("1fb52e"), 1, "100")
local heart = Kit.icon(health, "heart", 66, UDim2.fromOffset(32, 30), nil, 7)

local kit = area(match, "MatchKit", Vector2.new(1, 1), Vector2.new(-30, -30), Vector2.new(396, 104))
local function slot(x: number, width: number, a: Color3, b: Color3, key: string): (Frame, Frame)
	local card, face = Kit.card(kit, a, b, 0, UDim2.fromOffset(width, 104), UDim2.fromOffset(x, 0))
	if key ~= "" then
		local cap = make("Frame", { Name = "Key", Size = UDim2.fromOffset(30, 28), Position = UDim2.fromOffset(-6, -8), BackgroundColor3 = Color3.new(1, 1, 1), ZIndex = 8 }, face)
		Kit.corner(cap, 7)
		Kit.stroke(cap, 3)
		Kit.text(cap, key, 13, { TextColor3 = hex("ffe066"), ZIndex = 9 })
	end
	return card, face
end
local _, rifleSlot = slot(0, 164, hex("6fd2ff"), hex("1d6ee6"), "")
local rifleModel = make("Frame", { Name = "Model", BackgroundTransparency = 1, Size = UDim2.new(1, 0, 0, 76), ZIndex = 5 }, rifleSlot)
local rifleName = Kit.text(rifleSlot, "", 11, { Size = UDim2.new(1, 0, 0, 16), Position = UDim2.fromOffset(0, 78) })
local bulletCard, bulletSlot = slot(180, 100, hex("ffe14d"), hex("ff8a00"), "F")
local bulletModel = make("Frame", { Name = "Model", BackgroundTransparency = 1, Size = UDim2.new(1, 0, 0, 80), ZIndex = 5 }, bulletSlot)
Kit.text(bulletSlot, "FLY", 11, { Size = UDim2.new(1, 0, 0, 16), Position = UDim2.fromOffset(0, 78) })
local smokeCard, smokeSlot = slot(296, 100, hex("d6d9e6"), hex("6b7086"), "G")
Kit.icon(smokeSlot, "cloud", 74, UDim2.new(0.5, 0, 0, 44))
local smokeText = Kit.text(smokeSlot, "x1", 13, { Size = UDim2.new(1, 0, 0, 16), Position = UDim2.fromOffset(0, 78) })
local smokeOff = make("Frame", { Name = "Used", Size = UDim2.fromScale(1, 1), BackgroundColor3 = Theme.Ink, BackgroundTransparency = 0.5, Visible = false, ZIndex = 7 }, smokeSlot)
Kit.corner(smokeOff, 12)

-- While you fly the bullet
local flight: { Frame } = {}
local fuel = area(flight, "FlightFuel", Vector2.new(0.5, 1), Vector2.new(0, -34), Vector2.new(460, 86))
local fuelBack = Kit.panel(fuel, UDim2.fromOffset(440, 46), UDim2.fromOffset(10, 0), 12, Theme.Slate, "weld")
local fuelFill, fuelText = Kit.bar(fuelBack, UDim2.new(1, -62, 0, 22), UDim2.fromOffset(50, 12), hex("ffffff"), hex("ffffff"), 1, "6.0")
FX.rainbow("flight", fuelFill:FindFirstChildOfClass("UIGradient") :: UIGradient);
(fuelFill:FindFirstChildOfClass("UIGradient") :: UIGradient).Rotation = 0
Kit.icon(fuel, "rocket", 64, UDim2.fromOffset(24, 22), nil, 7)
Kit.text(fuel, "W boost     S slow     A D sharp turn     F leave", 17, { FontFace = Theme.Body, Size = UDim2.new(1, 0, 0, 22), Position = UDim2.fromOffset(0, 60) })
local aim = area(flight, "FlightAim", Vector2.new(0.5, 0.5), Vector2.zero, Vector2.new(40, 40))
for _, bar in { { 18, 0 }, { 18, 28 }, { 0, 18 }, { 28, 18 } } do
	local tall = bar[1] == 18
	local tick = make("Frame", { Size = if tall then UDim2.fromOffset(4, 12) else UDim2.fromOffset(12, 4), Position = UDim2.fromOffset(bar[1], bar[2]), BackgroundColor3 = Color3.new(1, 1, 1), ZIndex = 3 }, aim)
	Kit.stroke(tick, 1.5)
end

-- Big words in the middle: "HIT!", "OUT OF FUEL"
local shout = Kit.area(gui, "Shout", Vector2.new(0.5, 0.5), Vector2.new(0, -150), Vector2.new(900, 60))
local shoutText = Kit.title(shout, "", 34, Color3.new(1, 1, 1), hex("ffe066"))
local shoutId = 0
local function say(text: string)
	shoutId += 1
	local id = shoutId
	shoutText.Text = string.upper(text)
	shout.Visible = text ~= ""
	if text ~= "" then
		local inner = shoutText.Parent :: Frame
		inner.Rotation = -4
		FX.tween(inner, 0.35, { Rotation = 0 }, Enum.EasingStyle.Back)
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
		frame.Visible = mode == "lobby"
	end
	for _, frame in match do
		frame.Visible = mode == "match" and not flying
	end
	score.Visible = mode == "match"
	for _, frame in flight do
		frame.Visible = flying
	end
	FX.setActive("hud", mode == "lobby")
	FX.setActive("match", mode == "match")
	FX.setActive("flight", flying)
end
local seconds = 90
local function setMode(new: string)
	mode = new
	seconds = 90
	show()
end
Kit.button(leaveArea, { size = Vector2.new(150, 50), color = "purple", icon = "house", text = "LOBBY", textSize = 13, iconSize = 30, group = "match", onClick = function()
	setMode("lobby")
end })
Windows.build(gui, MapBuilder.Data)
Windows.OnPlay = function(index: number)
	local remote = ReplicatedStorage:FindFirstChild("MapTest")
	local go = remote and remote:FindFirstChild("GoTo") :: RemoteEvent?
	if go then
		go:FireServer(index)
	end
	setMode("match")
	say(MapBuilder.Data[index].Name)
end

-- Live values -----------------------------------------------------------------------
local shownCoins, shownGems = State.Coins, State.Gems
local shownRifle, shownBullet = "", ""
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
	if State.Equipped.Rifles ~= shownRifle then
		shownRifle = State.Equipped.Rifles
		local rifle = Windows.find("Rifles", shownRifle)
		loadModel:ClearAllChildren()
		rifleModel:ClearAllChildren()
		Models.show(loadModel, Models.rifle(rifle.colors), UDim2.fromOffset(226, 96), UDim2.new(0.5, 0, 0, 50), "hud", 0, -14)
		Models.show(rifleModel, Models.rifle(rifle.colors), UDim2.fromOffset(150, 70), UDim2.new(0.5, 0, 0, 42), "match", 0, -14)
		loadName.Text = rifle.name
		rifleName.Text = rifle.name
	end
	if State.Equipped.Bullets ~= shownBullet then
		shownBullet = State.Equipped.Bullets
		local bullet = Windows.find("Bullets", shownBullet)
		bulletModel:ClearAllChildren()
		if bullet.icon then
			Kit.icon(bulletModel, bullet.icon, 66, UDim2.new(0.5, 0, 0, 42))
		else
			Models.show(bulletModel, Models.bullet(), UDim2.fromOffset(86, 62), UDim2.new(0.5, 0, 0, 44), "match", 0, -25)
		end
	end
end
State.Changed:Connect(refresh)
refresh()

local function smokes()
	local left_ = player:GetAttribute("Smokes") or 0
	smokeText.Text = "x" .. left_
	smokeOff.Visible = left_ == 0
	FX.bump(smokeCard)
end
player:GetAttributeChangedSignal("Smokes"):Connect(smokes)
smokes()
player:GetAttributeChangedSignal("Flying"):Connect(function()
	if player:GetAttribute("Flying") then
		Windows.close()
		FX.bump(bulletCard)
	end
	show()
end)
player:GetAttributeChangedSignal("Fuel"):Connect(function()
	local left_ = player:GetAttribute("Fuel") or 0
	fuelFill.Size = UDim2.fromScale(math.clamp(left_ / 6, 0, 1), 1)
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

local function watchHealth(character: Model)
	local humanoid = character:WaitForChild("Humanoid") :: Humanoid
	local function update()
		local q = math.clamp(humanoid.Health / math.max(humanoid.MaxHealth, 1), 0, 1)
		FX.tween(healthFill, 0.2, { Size = UDim2.fromScale(q, 1) })
		if healthText then
			healthText.Text = tostring(math.ceil(humanoid.Health))
		end
		FX.bump(heart)
	end
	humanoid.HealthChanged:Connect(update)
	update()
end
player.CharacterAdded:Connect(watchHealth)
if player.Character then
	task.spawn(watchHealth, player.Character)
end

gui:GetPropertyChangedSignal("AbsoluteSize"):Connect(fit)
fit()
shout.Visible = false
show()

while true do -- test clock
	task.wait(1)
	if mode == "match" then
		seconds = if seconds > 0 then seconds - 1 else 90
		timeText.Text = string.format("%d:%02d", seconds // 60, seconds % 60)
		timeText.TextColor3 = if seconds <= 10 then hex("ff6b7d") else Color3.new(1, 1, 1)
	end
end
