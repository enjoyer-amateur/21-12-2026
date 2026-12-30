--!strict
-- Everything you see around a match: loading picture, plan of the map, who was eliminated, spectator camera, results.
-- All facts come from the server: ReplicatedStorage.Matches.<map> and the attributes of the players.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")

local UI = script.Parent:WaitForChild("UI")
local Art = require(UI:WaitForChild("Art"))
local FX = require(UI:WaitForChild("FX"))
local Controls = require(script.Parent:WaitForChild("UI"):WaitForChild("Controls"))
local Kit = require(UI:WaitForChild("Kit"))
local Radar = require(UI:WaitForChild("Radar"))
local State = require(UI:WaitForChild("State"))
local Theme = require(UI:WaitForChild("Theme"))
local Windows = require(UI:WaitForChild("Windows"))
local Shot = require(script.Parent:WaitForChild("Shot"))
local Shared = ReplicatedStorage:WaitForChild("Shared")
local Config = require(Shared:WaitForChild("MatchConfig"))
local MapBuilder = require(Shared:WaitForChild("Maps"):WaitForChild("MapBuilder"))
local matches = ReplicatedStorage:WaitForChild("Matches")

local player = Players.LocalPlayer
local gui = player:WaitForChild("PlayerGui"):WaitForChild("Hud") :: ScreenGui
local make, hex = Kit.make, Color3.fromHex
local WHITE, BLUE, RED, GREEN = Theme.Bone, hex("9cc6ff"), hex("ff9fb0"), hex("a4f0cb")
while not Windows.isReady() do
	task.wait()
end
local function sideColor(side: string?): Color3
	return if side == "Blue" then BLUE elseif side == "Red" then RED else WHITE
end
local function info(): Configuration?
	local map = player:GetAttribute("Map") or player:GetAttribute("Loading")
	return if map then matches:FindFirstChild(tostring(map)) :: Configuration? else nil
end
local function mates(): { Player } -- everybody in my match
	local list, map = {}, player:GetAttribute("Map") or player:GetAttribute("Loading")
	for _, p in Players:GetPlayers() do
		if map and (p:GetAttribute("Map") == map or p:GetAttribute("Loading") == map) then
			table.insert(list, p)
		end
	end
	return list
end

-- 1. Loading screen of a map: a sharp picture, who plays with whom, how far it is ----------------------------
local cover = make("Frame", { Name = "MapCover", Size = UDim2.new(1, 0, 1, 120), Position = UDim2.fromOffset(0, -60), BackgroundColor3 = hex("0b0912"), Visible = false, ZIndex = 60, ClipsDescendants = true }, gui) :: Frame
local coverPicture = make("ImageLabel", { Size = UDim2.fromScale(1.08, 1.08), AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), BackgroundTransparency = 1, ScaleType = Enum.ScaleType.Crop, ZIndex = 60 }, cover) :: ImageLabel
-- dark only where the words are: at the bottom and a little at the top
local coverShade = make("Frame", { Size = UDim2.fromScale(1, 1), BackgroundColor3 = hex("07050d"), ZIndex = 61 }, cover)
make("UIGradient", { Rotation = 90, Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.7), NumberSequenceKeypoint.new(0.18, 1), NumberSequenceKeypoint.new(0.5, 1), NumberSequenceKeypoint.new(0.78, 0.35), NumberSequenceKeypoint.new(1, 0.02) }) }, coverShade)

local coverInfo = Kit.area(cover :: any, "Info", Vector2.new(0, 1), Vector2.new(48, -146), Vector2.new(640, 178))
local coverMode = make("Frame", { Name = "Mode", Size = UDim2.new(1, 0, 0, 40), BackgroundTransparency = 1, ZIndex = 5 }, coverInfo)
local coverName = Kit.title(coverInfo, "", 48, WHITE, hex("bda2f5"), { Size = UDim2.new(1, 0, 0, 84), Position = UDim2.fromOffset(0, 44), TextXAlignment = Enum.TextXAlignment.Left })
local coverFacts = make("Frame", { Name = "Facts", Size = UDim2.new(1, 0, 0, 44), Position = UDim2.fromOffset(0, 134), BackgroundTransparency = 1, ZIndex = 5 }, coverInfo)
local coverTeams = Kit.area(cover :: any, "Teams", Vector2.new(1, 1), Vector2.new(-48, -146), Vector2.new(436, 232))
local coverFoot = Kit.area(cover :: any, "Progress", Vector2.new(0.5, 1), Vector2.new(0, -84), Vector2.new(1184, 46))
local coverStep = Kit.text(coverFoot, "", 13, { Size = UDim2.new(1, 0, 0, 20), TextXAlignment = Enum.TextXAlignment.Left })
local coverPart = Kit.text(coverFoot, "", 13, { Size = UDim2.new(1, 0, 0, 20), TextXAlignment = Enum.TextXAlignment.Right, TextColor3 = Theme.Yellow })
local coverBar = Kit.bar(coverFoot, UDim2.new(1, 0, 0, 18), UDim2.fromOffset(0, 26), hex("b592ff"), hex("5c38b4"), 0)
make("UISizeConstraint", { MinSize = Vector2.new(14, 0) }, coverBar)

-- everything on the picture has to be in front of the game's own buttons
local function lift(root: Instance)
	for _, d in root:GetDescendants() do
		if d:IsA("GuiObject") and not d:GetAttribute("Up") then
			d.ZIndex += 58
			d:SetAttribute("Up", true)
		end
	end
end
for _, area in { coverInfo, coverTeams, coverFoot } do
	area.ZIndex = 62
	lift(area)
end

local coverOn, shownPart = false, 0
local function progress(step: string, part: number)
	part = math.clamp(math.max(part, shownPart), 0, 1) -- it never runs backwards
	shownPart = part
	coverStep.Text = step
	coverPart.Text = math.floor(part * 100) .. "%"
	FX.tween(coverBar, 0.25, { Size = UDim2.fromScale(part, 1) })
end
-- icon + short word on a dark plate. Returns where the next one begins.
local function chip(parent: Instance, x: number, icon: string, text: string, color: Color3?): number
	local wide = 50 + #text * 14 * Theme.CharWidth + 14
	local plate = make("Frame", { Size = UDim2.fromOffset(wide, 38), Position = UDim2.fromOffset(x, 0), BackgroundColor3 = color or Theme.Slate, ZIndex = 5 }, parent)
	Kit.corner(plate, 10)
	Kit.stroke(plate, 3)
	Kit.stone(plate, 0.1, 5)
	Kit.edge(plate, 38, nil, 0.35, 5)
	Kit.icon(plate, icon, 26, UDim2.new(0, 26, 0.5, 0), nil, 7)
	Kit.text(plate, text, 14, { Size = UDim2.new(1, -52, 1, 0), Position = UDim2.fromOffset(46, 0), TextXAlignment = Enum.TextXAlignment.Left })
	return x + wide + 10
end
-- one team: its colour, its name and the faces of its players
local function team(title: string, color: Color3, y: number, high: number, list: { Player }, bots: number)
	local plate = Kit.panel(coverTeams, UDim2.new(1, 0, 0, high), UDim2.fromOffset(0, y), 14, Theme.Slate, "weld")
	local line = make("Frame", { Size = UDim2.new(0, 8, 1, -16), Position = UDim2.fromOffset(8, 8), BackgroundColor3 = color, ZIndex = 6 }, plate)
	Kit.corner(line, 4)
	Kit.text(plate, title, 14, { Size = UDim2.new(1, -40, 0, 22), Position = UDim2.fromOffset(26, 7), TextXAlignment = Enum.TextXAlignment.Left, TextColor3 = color })
	for i = 1, math.min(#list + bots, 10) do
		local who = list[i]
		local x, row = 26 + ((i - 1) % 5) * 80, 32 + ((i - 1) // 5) * 78
		local ring = make("Frame", { Size = UDim2.fromOffset(52, 52), Position = UDim2.fromOffset(x + 10, row), BackgroundColor3 = color:Lerp(Theme.Ink, 0.45), ZIndex = 6 }, plate)
		Kit.corner(ring, 26)
		Kit.stroke(ring, 3, if who == player then Theme.Yellow else Theme.Ink)
		if who then
			local face = make("ImageLabel", { Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1, Image = "rbxthumb://type=AvatarHeadShot&id=" .. math.max(who.UserId, 1) .. "&w=150&h=150", ZIndex = 7 }, ring)
			Kit.corner(face, 26)
			Kit.text(plate, string.upper(who.DisplayName), 8, { Size = UDim2.fromOffset(78, 14), Position = UDim2.fromOffset(x - 3, row + 55), TextTruncate = Enum.TextTruncate.AtEnd, ZIndex = 7 })
		else
			Kit.icon(ring, "target", 38, UDim2.fromScale(0.5, 0.5), nil, 7)
		end
	end
end
local function showCover()
	local index = player:GetAttribute("Loading") :: number?
	if not index or coverOn then
		return
	end
	coverOn = true
	shownPart = 0
	Windows.close()
	local map = MapBuilder.Data[index]
	Art.map(coverPicture, map.Name, true)
	coverName.Text = string.upper(map.Name)
	task.wait(0.1) -- the match arrives a moment later
	local g = info()
	local solo, ffa = g and g:GetAttribute("Solo"), g and g:GetAttribute("Ffa")
	for _, area in { coverMode, coverFacts, coverTeams } do
		for _, old in area:GetChildren() do
			if old:IsA("GuiObject") then
				old:Destroy()
			end
		end
	end
	local all, blue, red = {}, {}, {}
	for _, p in mates() do
		table.insert(all, p)
		table.insert(if p:GetAttribute("Side") == "Red" then red else blue, p)
	end
	if solo then
		chip(coverMode, 0, "target", "TRAINING", hex("33241a"))
		team("YOU", BLUE, 0, 111, all, 0)
		team("BOTS", RED, 121, 111, {}, Config.Bots)
	elseif ffa then
		chip(coverMode, 0, "star", "FREE FOR ALL", hex("33241a"))
		local high = if #all > 5 then 189 else 111
		team("EVERYONE FOR HIMSELF", Theme.Yellow, 232 - high, high, all, 0)
	else
		chip(coverMode, 0, "friends", "TEAM ELIMINATION", hex("1a2440"))
		team("BLUE", BLUE, 0, 111, blue, 0)
		team("RED", RED, 121, 111, red, 0)
	end
	local x = chip(coverFacts, 0, "trophy", "FIRST TO " .. (if solo then Config.SoloRounds else Config.RoundsToWin))
	x = chip(coverFacts, x, "clock", string.format("%d:%02d", Config.RoundTime // 60, Config.RoundTime % 60))
	chip(coverFacts, x, "smoke", if player:GetAttribute("ExtraSmoke") then "2 SMOKES" else "1 SMOKE")
	lift(coverInfo)
	lift(coverTeams)
	cover.Position = UDim2.fromOffset(0, -60)
	cover.Visible = true
	cover.BackgroundTransparency = 0
	coverPicture.Size = UDim2.fromScale(1.16, 1.16)
	FX.tween(coverPicture, 10, { Size = UDim2.fromScale(1.01, 1.01) }, Enum.EasingStyle.Linear)
	coverBar.Size = UDim2.fromScale(0, 1)
	coverFoot.Size = UDim2.new(1 / Kit.Scale, -96 / Kit.Scale, 0, 46) -- from edge to edge, whatever the scale is
	progress("BUILDING THE MAP", 0.02)
	task.spawn(function() -- first the server builds the map, then it comes to you
		while coverOn and not player:GetAttribute("Map") do
			local now = info()
			progress("BUILDING THE MAP", 0.02 + 0.58 * ((now and now:GetAttribute("Built") or 0) :: number))
			task.wait(0.1)
		end
	end)
end
local function hideCover()
	if coverOn then
		coverOn = false
		progress("GO!", 1)
		FX.tween(cover, 0.55, { Position = UDim2.new(0, 0, -1, -240) }, Enum.EasingStyle.Quart, Enum.EasingDirection.In)
		task.delay(0.6, function()
			if not coverOn then
				cover.Visible = false
			end
		end)
	end
end
-- Tell the server when the whole map has arrived
local function arrived()
	local index = player:GetAttribute("Map")
	if not index then
		return
	end
	task.spawn(function()
		local maps = workspace:WaitForChild("Maps")
		local begin = os.clock()
		while player:GetAttribute("Map") == index and os.clock() - begin < 20 do
			local place = maps:FindFirstChild(tostring(index))
			local need = place and place:GetAttribute("Count")
			if place and need then
				local have = #place:GetChildren()
				progress("GETTING READY", 0.6 + 0.4 * have / need)
				if have >= need * 0.98 then
					break
				end
			end
			task.wait(0.15)
		end
		task.wait(0.4);
		(matches:WaitForChild("Loaded") :: RemoteEvent):FireServer()
	end)
end
player:GetAttributeChangedSignal("Loading"):Connect(showCover)
player:GetAttributeChangedSignal("Map"):Connect(arrived)

-- 2. Plan of the map: open while planning, later with M ---------------------------------------------
local PW, PH = 860, 510 -- the most it can take
local plan = Kit.area(gui, "MapPlan", Vector2.new(0.5, 0.5), Vector2.new(0, 16), Vector2.new(PW + 24, PH + 98))
plan.Visible = false
local planBack = Kit.panel(plan, UDim2.fromScale(1, 1), UDim2.new(), 20, Theme.Slate, "weld")
Kit.icon(planBack, "map", 32, UDim2.fromOffset(40, 28), nil, 7)
local planTitle = Kit.text(planBack, "", 20, { Size = UDim2.new(1, -80, 0, 40), Position = UDim2.fromOffset(66, 8), TextXAlignment = Enum.TextXAlignment.Left })
local planClock = Kit.text(planBack, "", 20, { Size = UDim2.new(1, -44, 0, 40), Position = UDim2.fromOffset(22, 8), TextXAlignment = Enum.TextXAlignment.Right, TextColor3 = Theme.Yellow })
local picture = make("Frame", { Name = "Plan", Size = UDim2.fromOffset(PW, PH), Position = UDim2.fromOffset(12, 50), BackgroundColor3 = Theme.Glass, ZIndex = 3, ClipsDescendants = true }, planBack) :: Frame
local planRim = make("Frame", { Size = UDim2.new(1, -30, 1, -104), Position = UDim2.fromOffset(15, 53), BackgroundTransparency = 1, ZIndex = 20 }, planBack)
Kit.corner(planRim, 12)
Kit.stroke(planRim, 7, Theme.Slate)
local planLine = make("Frame", { Size = UDim2.new(1, -30, 1, -104), Position = UDim2.fromOffset(15, 53), BackgroundTransparency = 1, ZIndex = 21 }, planBack)
Kit.corner(planLine, 12)
Kit.stroke(planLine, 1.5, Theme.Line)
local ringMark = make("Frame", { AnchorPoint = Vector2.new(0, 0.5), Position = UDim2.new(0, 22, 1, -24), Size = UDim2.fromOffset(20, 20), BackgroundTransparency = 1, ZIndex = 4 }, planBack)
Kit.corner(ringMark, 10)
Kit.stroke(ringMark, 2.5, WHITE)
Kit.icon(planBack, "smoke", 30, UDim2.new(0, 60, 1, -24), nil, 7)
Kit.text(planBack, "SMOKE", 11, { Size = UDim2.fromOffset(90, 24), Position = UDim2.new(0, 78, 1, -36), TextXAlignment = Enum.TextXAlignment.Left, TextColor3 = Theme.Mute })
if not Controls.Touch then
	Controls.key(planBack, "M", UDim2.new(1, -112, 1, -24), Vector2.new(1, 0.5), 6)
end
Kit.text(planBack, "CLOSE", 11, { Size = UDim2.fromOffset(90, 24), Position = UDim2.new(1, -104, 1, -36), TextXAlignment = Enum.TextXAlignment.Left, TextColor3 = Theme.Mute })
local labels = make("Frame", { Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1, ZIndex = 8 }, picture) :: Frame
local layer: Radar.Layer? = nil
local planOpen = false
local function onPlan(map: any, x: number, z: number): UDim2
	return UDim2.fromScale(0.5 + x / map.Wide, 0.5 + z / map.Deep)
end
local function drawPlan()
	local index = player:GetAttribute("Map") :: number?
	local map = index and MapBuilder.Data[index]
	if not map then
		return
	end
	planTitle.Text = string.upper(map.Name)
	local s = math.min(PW / map.Wide, PH / map.Deep)
	local size = Vector2.new(math.floor(map.Wide * s), math.floor(map.Deep * s))
	plan.Size = UDim2.fromOffset(size.X + 24, size.Y + 98)
	picture.Size = UDim2.fromOffset(size.X, size.Y)
	if not layer or layer.index ~= index then
		if layer then
			layer.frame:Destroy()
		end
		layer = Radar.layer(picture, index :: number, s, 26, 3)
	end
	labels:ClearAllChildren()
	for _, s in map.Smokes do
		local ring = make("Frame", { AnchorPoint = Vector2.new(0.5, 0.5), Position = onPlan(map, s[1], s[3]), Size = UDim2.fromOffset(26, 26), BackgroundTransparency = 1, ZIndex = 4 }, labels)
		Kit.corner(ring, 13)
		Kit.stroke(ring, 2.5, WHITE)
	end
	for _, a in map.Areas do
		Kit.text(labels, string.upper(a[1]), 8.5, { AnchorPoint = Vector2.new(0.5, 0.5), Position = onPlan(map, a[2], a[3]), Size = UDim2.fromOffset(150, 18), ZIndex = 6 })
	end
	local g = info()
	local swapped = g and (g:GetAttribute("Round") or 1) > Config.SwapAfter and not g:GetAttribute("Ffa")
	for side, at in { Blue = if swapped then map.SpawnRed else map.Spawn, Red = if swapped then map.Spawn else map.SpawnRed } do
		if g and (g:GetAttribute("Ffa") or g:GetAttribute("Solo") and side == "Red") then
			continue
		end
		local spot = make("Frame", { AnchorPoint = Vector2.new(0.5, 0.5), Position = onPlan(map, at.X, at.Z), Size = UDim2.fromOffset(40, 40), BackgroundColor3 = if side == "Blue" then hex("5a86d8") else hex("b83a5c"), BackgroundTransparency = 0.35, ZIndex = 4 }, labels)
		Kit.corner(spot, 20)
		Kit.stroke(spot, 3, WHITE)
	end
end
local function setPlan(on: boolean)
	if on == planOpen then
		return
	end
	planOpen = on
	player:SetAttribute("PlanOpen", on)
	if on then
		drawPlan()
		plan.Visible = true
		FX.popIn(planBack, 0)
	else
		plan.Visible = false
	end
end
-- 3. The big words in the middle --------------------------------------------------------------
local big = Kit.area(gui, "BigCount", Vector2.new(0.5, 0), Vector2.new(0, 104), Vector2.new(700, 120))
local bigText = Kit.title(big, "", 36, WHITE, hex("cbb2ff"), { Size = UDim2.new(1, 0, 0, 60) })
Kit.rule(big, UDim2.new(0.5, 0, 0, 62), 320, Theme.Line, 6)
local bigUnder = Kit.text(big, "", 13, { Size = UDim2.new(1, 0, 0, 26), Position = UDim2.fromOffset(0, 70), TextColor3 = hex("d8cff0") })
big.Visible = false
local bigId = 0
local function announce(text: string, under: string, a: Color3?, seconds: number)
	bigId += 1
	local id = bigId
	bigText.Text, bigUnder.Text = text, under
	bigText.TextColor3 = a or WHITE
	big.Visible = true
	FX.bump(bigText)
	task.delay(seconds, function()
		if bigId == id then
			big.Visible = false
		end
	end)
end

-- 4. Who was eliminated --------------------------------------------------------------------------------------
local feedArea = Kit.area(gui, "KillFeed", Vector2.new(1, 0), Vector2.new(-24, 14), Vector2.new(420, 260))
local rows: { Frame } = {}
local function rowPlaces()
	for i, row in rows do
		FX.tween(row, 0.2, { Position = UDim2.new(1, 0, 0, (i - 1) * 42) })
	end
end
local function entry(killer: string?, killerSide: string?, victim: string, victimSide: string?, mine: boolean, me: boolean, why: string?)
	local ffa = player:GetAttribute("FreeForAll")
	local first, last = if killer then string.upper(killer) elseif why == "zone" then "ZONE" else "FELL", string.upper(victim)
	local w1, w2 = #first * 13 * Theme.CharWidth + 8, #last * 13 * Theme.CharWidth + 8
	local row = make("Frame", { AnchorPoint = Vector2.new(1, 0), Position = UDim2.new(1, 460, 0, #rows * 42), Size = UDim2.fromOffset(w1 + w2 + 74, 36), BackgroundColor3 = if mine then hex("1a3c32") elseif me then hex("4c1a2e") else Theme.Slate, BackgroundTransparency = 0.12, ZIndex = 5 }, feedArea) :: Frame
	make("UIGradient", { Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.7), NumberSequenceKeypoint.new(0.35, 0.1), NumberSequenceKeypoint.new(1, 0) }) }, row)
	Kit.rule(row, UDim2.new(0.5, 0, 1, 0), w1 + w2 + 50, if mine then GREEN elseif me then RED else Theme.Line, 6)
	Kit.text(row, first, 13, { Size = UDim2.new(0, w1, 1, 0), Position = UDim2.fromOffset(12, 0), TextColor3 = if ffa then WHITE else sideColor(killerSide) })
	Kit.icon(row, "target", 24, UDim2.new(0, w1 + 34, 0.5, 0), nil, 7)
	Kit.text(row, last, 13, { Size = UDim2.new(0, w2, 1, 0), Position = UDim2.fromOffset(w1 + 54, 0), TextColor3 = if ffa then WHITE else sideColor(victimSide) })
	table.insert(rows, row)
	rowPlaces()
	if #rows > 5 then
		(table.remove(rows, 1) :: Frame):Destroy()
		rowPlaces()
	end
	task.delay(6, function()
		local at = table.find(rows, row)
		if at then
			table.remove(rows, at)
			FX.tween(row, 0.25, { Position = UDim2.new(1, 460, 0, row.Position.Y.Offset) })
			task.wait(0.3)
			row:Destroy()
			rowPlaces()
		end
	end)
end
local lastKiller: string? = nil;
(matches:WaitForChild("Feed") :: RemoteEvent).OnClientEvent:Connect(function(killer: string?, killerSide: string?, victim: string, victimSide: string?, mine: boolean, me: boolean, why: string?)
	entry(killer, killerSide, victim, victimSide, mine, me, why)
	if mine then
		announce("YOU GOT " .. string.upper(victim), (player:GetAttribute("Kills") or 1) .. " IN THIS MATCH", GREEN, 2)
	elseif me then
		lastKiller = killer
		announce("YOU ARE OUT", if killer then "BY " .. string.upper(killer) elseif why == "zone" then "THE ZONE GOT YOU" else "WATCH YOUR STEP", RED, 2.6)
	end
end)

-- 5. Spectator camera: behind a team mate, or behind his bullet ------------------------------------------------
local watchArea = Kit.area(gui, "Spectate", Vector2.new(0.5, 1), Vector2.new(0, -28), Vector2.new(560, 74))
watchArea.Visible = false
local watchBack = Kit.panel(watchArea, UDim2.fromOffset(400, 66), UDim2.fromOffset(80, 0), 14, Theme.Slate, "weld")
Kit.text(watchBack, "YOU ARE WATCHING", 11, { Size = UDim2.new(1, 0, 0, 18), Position = UDim2.fromOffset(0, 8), TextColor3 = Theme.Mute })
local watchName = Kit.text(watchBack, "", 19, { Size = UDim2.new(1, 0, 0, 30), Position = UDim2.fromOffset(0, 28) })
local watched: Player? = nil
local function candidates(): { Player }
	local friends, all = {}, {}
	for _, p in mates() do
		if p ~= player and not p:GetAttribute("Out") then
			table.insert(all, p)
			if p:GetAttribute("Side") == player:GetAttribute("Side") then
				table.insert(friends, p)
			end
		end
	end
	return if #friends > 0 and not player:GetAttribute("FreeForAll") then friends else all
end
local function nextOne(step: number)
	local list = candidates()
	local at = (if watched then table.find(list, watched) else nil) or 0
	watched = if #list > 0 then list[(at - 1 + step) % #list + 1] else nil
end
for i, sign in { "<", ">" } do
	Kit.button(watchArea, { size = Vector2.new(66, 66), position = UDim2.fromOffset(if i == 1 then 0 else 494, 0), color = "grey", text = sign, textSize = 26, group = "match", onClick = function()
		nextOne(if i == 1 then -1 else 1)
	end })
end
local spectating, eye = false, CFrame.identity
RunService:BindToRenderStep("Spectate", Enum.RenderPriority.Camera.Value + 6, function(dt)
	local camera = workspace.CurrentCamera
	local g = info()
	local phase = g and g:GetAttribute("Phase")
	local on = player:GetAttribute("Map") ~= nil and player:GetAttribute("Out") == true and phase ~= "Plan" and phase ~= "End" and not player:GetAttribute("Flying")
	if on ~= spectating then
		spectating = on
		watchArea.Visible = on
		if on then
			eye = camera.CFrame
			nextOne(1)
		else
			camera.CameraType = Enum.CameraType.Custom
			local humanoid = player.Character and player.Character:FindFirstChildOfClass("Humanoid")
			if humanoid then
				camera.CameraSubject = humanoid
			end
		end
	end
	if not on then
		return
	end
	camera.CameraType = Enum.CameraType.Scriptable
	local target = watched
	if not target or target:GetAttribute("Out") or not target.Parent then
		nextOne(1)
		target = watched
	end
	watchName.Text = if target then string.upper(target.DisplayName) else "THE MAP"
	local goal: CFrame
	local bullet = if target then Shot.ghosts[target] else nil
	local root = target and target.Character and target.Character:FindFirstChild("HumanoidRootPart") :: BasePart?
	if bullet then
		goal = bullet * CFrame.new(0, 1.4, 7)
	elseif root then
		goal = root.CFrame * CFrame.new(2.4, 3.2, 9) * CFrame.Angles(-0.16, 0, 0)
	else -- nobody left: look at the map from above
		local middle = MapBuilder.origin(player:GetAttribute("Map") :: number)
		local a = os.clock() * 0.08
		goal = CFrame.lookAt(middle + Vector3.new(math.cos(a) * 210, 120, math.sin(a) * 210), middle + Vector3.new(0, 10, 0))
	end
	eye = eye:Lerp(goal, 1 - math.exp(-dt * (if bullet then 12 else 7)))
	camera.CFrame = eye
	camera.FieldOfView = 70
end)

-- 6. Results ------------------------------------------------------------------------------------------------------
local result = Kit.area(gui, "Results", Vector2.new(0.5, 0.5), Vector2.new(0, 6), Vector2.new(760, 560))
result.Visible = false
local board: Frame? = nil
local function showResults(g: Configuration)
	if board then
		board:Destroy()
	end
	local winner, side = g:GetAttribute("Winner"), player:GetAttribute("Side")
	local ffa, solo = g:GetAttribute("Ffa"), g:GetAttribute("Solo")
	local won = if ffa then winner == player.DisplayName else winner == side
	local draw = winner == "Draw"
	local back = Kit.panel(result, UDim2.fromScale(1, 1), UDim2.new(), 20, Theme.Slate, "weld")
	board = back
	Kit.title(back, if draw then "DRAW" elseif won then "VICTORY" else "DEFEAT", 46, WHITE, if draw then Theme.Mute elseif won then Theme.Yellow else RED, { Size = UDim2.new(1, 0, 0, 80), Position = UDim2.fromOffset(0, 14) })
	local line = if ffa then "WINNER: " .. string.upper(tostring(winner)) elseif solo then (g:GetAttribute("Blue") or 0) .. " ROUNDS WON, " .. (g:GetAttribute("Red") or 0) .. " LOST" else (g:GetAttribute("Blue") or 0) .. "  :  " .. (g:GetAttribute("Red") or 0)
	Kit.rule(back, UDim2.new(0.5, 0, 0, 94), 420, Theme.Line, 6)
	Kit.picture(back, "star", UDim2.fromOffset(54, 54), UDim2.new(0.5, 0, 0, 2), Theme.Bone, 0, 7)
	Kit.text(back, line, 20, { Size = UDim2.new(1, 0, 0, 36), Position = UDim2.fromOffset(0, 104) })
	local list = mates()
	table.sort(list, function(a, b)
		local x, y = a:GetAttribute("Kills") or 0, b:GetAttribute("Kills") or 0
		return if x == y then a.UserId < b.UserId else x > y
	end)
	for i, p in list do
		if i > 10 then
			break
		end
		local two = #list > 5 -- two columns
		local w = if two then 348 else 640
		local x = if two then (if i % 2 == 1 then 24 else 388) else 60
		local y = 156 + (if two then (i - 1) // 2 else i - 1) * 56
		local row = make("Frame", { Size = UDim2.fromOffset(w, 48), Position = UDim2.fromOffset(x, y), BackgroundColor3 = if p == player then hex("3a2f5c") else Theme.Row, ZIndex = 4 }, back) :: Frame
		Kit.corner(row, 10)
		Kit.stroke(row, 3)
		Kit.stone(row, 0.1, 4)
		Kit.edge(row, 48, nil, 0.45, 4)
		local strip = make("Frame", { Size = UDim2.new(0, 4, 1, 0), BackgroundColor3 = if ffa then Theme.Yellow elseif p:GetAttribute("Side") == "Blue" then hex("5a86d8") else hex("b83a5c"), ZIndex = 5 }, row)
		Kit.corner(strip, 10)
		Kit.text(row, string.upper(p.DisplayName), 15, { Size = UDim2.new(1, -140, 1, 0), Position = UDim2.fromOffset(24, 0), TextXAlignment = Enum.TextXAlignment.Left, TextTruncate = Enum.TextTruncate.AtEnd })
		if p.UserId == g:GetAttribute("Mvp") then
			Kit.icon(row, "star", 34, UDim2.new(1, -112, 0.5, 0), nil, 7)
		end
		Kit.icon(row, "target", 26, UDim2.new(1, -72, 0.5, 0), nil, 7)
		Kit.text(row, tostring(p:GetAttribute("Kills") or 0), 17, { Size = UDim2.new(0, 46, 1, 0), Position = UDim2.new(1, -54, 0, 0) })
		FX.popIn(row, i)
	end
	local coins = (if won then Config.CoinsWin else Config.CoinsLose) + (player:GetAttribute("Kills") or 0) * Config.CoinsKill
	Kit.icon(back, "coin", 38, UDim2.new(0.5, -66, 1, -96), nil, 7)
	Kit.text(back, "+" .. coins, 24, { Size = UDim2.fromOffset(150, 40), Position = UDim2.new(0.5, -40, 1, -116), TextXAlignment = Enum.TextXAlignment.Left, TextColor3 = Theme.Yellow })
	Kit.button(back, { size = Vector2.new(300, 56), position = UDim2.new(0.5, 0, 1, -14), anchor = Vector2.new(0.5, 1), color = "purple", text = "BACK TO LOBBY", textSize = 15, group = "match", onClick = function()
		(ReplicatedStorage:WaitForChild("LobbyState"):WaitForChild("Leave") :: RemoteEvent):FireServer()
	end })
	result.Visible = true
	FX.popIn(back, 0)
	State.add(coins, nil) -- test money, the server will own it later
end

-- 7. The course of the match ------------------------------------------------------------------------------------
local listening: Configuration? = nil
local shownPhase = ""
local zoneSaid = 0
local function armed(value: string?)
	if player:GetAttribute("Armed") ~= value then
		player:SetAttribute("Armed", value)
	end
end
local function phase(g: Configuration, name: string)
	if name == "Plan" then
		hideCover()
		result.Visible = false
		lastKiller = nil
		local r = g:GetAttribute("Round") or 1
		announce("ROUND " .. r, if r == Config.SwapAfter + 1 and not g:GetAttribute("Ffa") and not g:GetAttribute("Solo") then "THE TEAMS CHANGE SIDES" else "MAKE A PLAN", nil, 2)
		task.delay(0.7, function()
			if shownPhase == "Plan" then
				setPlan(true)
			end
		end)
	elseif name == "Fight" then
		setPlan(false)
		announce("GO", if g:GetAttribute("Solo") then "FIND ALL BOTS" else "ELIMINATE THE OTHER TEAM", GREEN, 1.6)
	elseif name == "RoundEnd" then
		setPlan(false)
		local w = g:GetAttribute("Winner")
		local won = w == player:GetAttribute("Side") or w == player.DisplayName
		if w == "Draw" then
			announce("DRAW", "NOBODY GETS THE POINT", Theme.Mute, 3.6)
		elseif g:GetAttribute("Ffa") then
			announce(if won then "ROUND WON" else string.upper(tostring(w)) .. " WINS", "", if won then GREEN else RED, 3.6)
		else
			announce(if won then "ROUND WON" else "ROUND LOST", (g:GetAttribute("Blue") or 0) .. "  :  " .. (g:GetAttribute("Red") or 0), if won then GREEN else RED, 3.6)
		end
	elseif name == "End" then
		setPlan(false)
		big.Visible = false
		task.wait(0.2) -- all numbers are here
		showResults(g)
	end
end
RunService.Heartbeat:Connect(function()
	local g = info()
	local map = player:GetAttribute("Map")
	if g ~= listening then
		listening = g
		shownPhase = ""
	end
	if not g or not map then
		armed(nil)
		if layer and not planOpen then
			layer.frame:Destroy()
			layer = nil
		end
		if result.Visible or planOpen then
			result.Visible = false
			setPlan(false)
		end
		if coverOn and not player:GetAttribute("Loading") then
			hideCover()
		end
		if shownPhase ~= "" then
			shownPhase = ""
			big.Visible = false
		end
		return
	end
	local name = g:GetAttribute("Phase") or "Load"
	if name ~= shownPhase then
		shownPhase = name
		task.spawn(phase, g, name)
	end
	local out = player:GetAttribute("Out")
	armed(if out or name == "Load" or name == "End" then nil elseif name == "Fight" then "fire" else "hold")
	local begin = g:GetAttribute("ZoneBegin")
	if name == "Fight" and begin and begin ~= zoneSaid and workspace:GetServerTimeNow() >= begin then
		zoneSaid = begin
		announce("THE ZONE CLOSES", "STAY INSIDE THE CIRCLE", hex("cdb4ff"), 2.6)
	end
	local left = math.max(0, (g:GetAttribute("Ends") or 0) - workspace:GetServerTimeNow())
	if planOpen then
		if layer then
			layer.step()
		end
		planClock.Text = if name == "Plan" then "STARTS IN " .. math.ceil(left) else ""
	end
end)
Shot.plan = function()
	if player:GetAttribute("Map") and not player:GetAttribute("Flying") and shownPhase ~= "End" and shownPhase ~= "Load" then
		setPlan(not planOpen)
	end
end
UserInputService.InputBegan:Connect(function(input, used)
	if used or not player:GetAttribute("Map") then
		return
	end
	if input.KeyCode == Enum.KeyCode.M then
		(Shot.plan :: () -> ())()
	elseif input.UserInputType == Enum.UserInputType.MouseButton1 and spectating then
		nextOne(1)
	end
end)
player:GetAttributeChangedSignal("Flying"):Connect(function()
	if player:GetAttribute("Flying") then
		setPlan(false)
	end
end)
showCover()
arrived()
