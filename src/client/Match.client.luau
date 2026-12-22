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
local WHITE, BLUE, RED, GREEN = Color3.new(1, 1, 1), hex("6cc4ff"), hex("ff7f8c"), hex("7dff8a")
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

-- 1. Loading picture -------------------------------------------------------------------------
local cover = make("Frame", { Name = "MapCover", Size = UDim2.new(1, 0, 1, 120), Position = UDim2.fromOffset(0, -60), BackgroundColor3 = hex("0c1020"), Visible = false, ZIndex = 60 }, gui) :: Frame
local coverPicture = make("ImageLabel", { Size = UDim2.fromScale(1.08, 1.08), AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), BackgroundTransparency = 1, ScaleType = Enum.ScaleType.Crop, ZIndex = 60 }, cover) :: ImageLabel
local coverShade = make("Frame", { Size = UDim2.fromScale(1, 1), BackgroundColor3 = hex("080b16"), ZIndex = 61 }, cover)
make("UIGradient", { Rotation = 90, Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.55), NumberSequenceKeypoint.new(0.35, 0.8), NumberSequenceKeypoint.new(1, 0.06) }) }, coverShade)
local coverArea = Kit.area(cover :: any, "Info", Vector2.new(0.5, 1), Vector2.new(0, -96), Vector2.new(1080, 330))
coverArea.ZIndex = 62
local coverName = Kit.title(coverArea, "", 58, WHITE, Theme.Yellow, { Size = UDim2.new(1, 0, 0, 84), ZIndex = 64 })
local coverMode = Kit.text(coverArea, "", 20, { Size = UDim2.new(1, 0, 0, 32), Position = UDim2.fromOffset(0, 92), ZIndex = 64 })
local coverTip = Kit.text(coverArea, "", 22, { FontFace = Theme.Body, Size = UDim2.new(0, 860, 0, 60), Position = UDim2.new(0.5, -430, 0, 132), TextWrapped = true, TextColor3 = Theme.Mute, ZIndex = 64 })
local coverTeams = make("Frame", { Size = UDim2.new(1, 0, 0, 80), Position = UDim2.fromOffset(0, 204), BackgroundTransparency = 1, ZIndex = 63 }, coverArea)
local coverBar = Kit.bar(coverArea, UDim2.fromOffset(460, 18), UDim2.new(0.5, -230, 0, 304), hex("8cff6b"), hex("1fb52e"), 0)
for _, d in coverArea:GetDescendants() do
	if d:IsA("GuiObject") then
		d.ZIndex += 58
	end
end
local coverOn = false
local function names(side: string, x: number, all: boolean)
	local list = {}
	for _, p in mates() do
		if all or p:GetAttribute("Side") == side then
			table.insert(list, string.upper(p.DisplayName))
		end
	end
	Kit.text(coverTeams, if all then "EVERYONE FOR HIMSELF" elseif side == "Blue" then "TEAM BLUE" else "TEAM RED", 17, { Size = UDim2.fromOffset(500, 28), Position = UDim2.fromOffset(x, 0), TextColor3 = if all then Theme.Yellow else sideColor(side), ZIndex = 130 })
	Kit.text(coverTeams, table.concat(list, "   "), 13, { Size = UDim2.fromOffset(500, 44), Position = UDim2.fromOffset(x, 32), TextWrapped = true, TextYAlignment = Enum.TextYAlignment.Top, ZIndex = 130 })
end
local function showCover()
	local index = player:GetAttribute("Loading") :: number?
	if not index or coverOn then
		return
	end
	coverOn = true
	Windows.close()
	local map = MapBuilder.Data[index]
	Art.map(coverPicture, map.Name)
	coverName.Text = string.upper(map.Name)
	coverTip.Text = map.Tip
	task.wait(0.1) -- the match arrives a moment later
	local g = info()
	local solo, ffa = g and g:GetAttribute("Solo"), g and g:GetAttribute("Ffa")
	coverMode.Text = if solo then "TRAINING: FIND ALL " .. Config.Bots .. " BOTS" elseif ffa then "FREE FOR ALL, FIRST TO " .. Config.RoundsToWin else "TEAM ELIMINATION, FIRST TO " .. Config.RoundsToWin
	coverTeams:ClearAllChildren()
	if ffa then
		names("Blue", 290, true)
	elseif solo then
		names("Blue", 290, false)
	else
		names("Blue", 30, false)
		names("Red", 550, false)
	end
	cover.Position = UDim2.fromOffset(0, -60)
	cover.Visible = true
	cover.BackgroundTransparency = 0
	coverPicture.Size = UDim2.fromScale(1.2, 1.2)
	FX.tween(coverPicture, 9, { Size = UDim2.fromScale(1.02, 1.02) }, Enum.EasingStyle.Linear)
	coverBar.Size = UDim2.fromScale(0.04, 1)
	FX.tween(coverBar, 3, { Size = UDim2.fromScale(0.6, 1) })
end
local function hideCover()
	if coverOn then
		coverOn = false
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
				FX.tween(coverBar, 0.15, { Size = UDim2.fromScale(math.clamp(0.6 + 0.4 * have / need, 0, 1), 1) })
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
local PW, PH = 736, 414
local plan = Kit.area(gui, "MapPlan", Vector2.new(0.5, 0.5), Vector2.new(0, 16), Vector2.new(PW + 24, PH + 98))
plan.Visible = false
local planBack = Kit.panel(plan, UDim2.fromScale(1, 1), UDim2.new(), 16, Theme.Slate, "weld")
local planTitle = Kit.text(planBack, "", 22, { Size = UDim2.new(1, -40, 0, 40), Position = UDim2.fromOffset(22, 8), TextXAlignment = Enum.TextXAlignment.Left })
local planClock = Kit.text(planBack, "", 22, { Size = UDim2.new(1, -44, 0, 40), Position = UDim2.fromOffset(22, 8), TextXAlignment = Enum.TextXAlignment.Right, TextColor3 = Theme.Yellow })
local picture = make("ImageLabel", { Name = "Plan", Size = UDim2.fromOffset(PW, PH), Position = UDim2.fromOffset(12, 50), BackgroundColor3 = hex("1b2036"), ZIndex = 3, ClipsDescendants = true }, planBack) :: ImageLabel
Kit.corner(picture, 10)
Kit.stroke(picture, 4)
local ringMark = make("Frame", { AnchorPoint = Vector2.new(0, 0.5), Position = UDim2.new(0, 22, 1, -24), Size = UDim2.fromOffset(20, 20), BackgroundTransparency = 1, ZIndex = 4 }, planBack)
Kit.corner(ringMark, 10)
Kit.stroke(ringMark, 2.5, WHITE)
Kit.text(planBack, "GOOD PLACE FOR SMOKE", 11, { Size = UDim2.fromOffset(300, 24), Position = UDim2.new(0, 52, 1, -36), TextXAlignment = Enum.TextXAlignment.Left, TextColor3 = Theme.Mute })
if not Controls.Touch then
	Controls.key(planBack, "M", UDim2.new(1, -112, 1, -24), Vector2.new(1, 0.5), 6)
end
Kit.text(planBack, "CLOSE", 11, { Size = UDim2.fromOffset(90, 24), Position = UDim2.new(1, -104, 1, -36), TextXAlignment = Enum.TextXAlignment.Left, TextColor3 = Theme.Mute })
local labels = make("Frame", { Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1, ZIndex = 4 }, picture) :: Frame
local dots = make("Frame", { Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1, ZIndex = 8 }, picture) :: Frame
local planOpen = false
local function onPlan(map: any, x: number, z: number): UDim2
	local studs = math.max(map.Wide / 480, map.Deep / 270) * 1.03 -- one pixel of the picture (tools/maps/pics.py)
	return UDim2.fromScale(0.5 + x / studs / 480, 0.5 + z / studs / 270)
end
local function drawPlan()
	local index = player:GetAttribute("Map") :: number?
	local map = index and MapBuilder.Data[index]
	if not map then
		return
	end
	planTitle.Text = string.upper(map.Name)
	Art.map(picture, map.Name .. " Plan")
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
		local spot = make("Frame", { AnchorPoint = Vector2.new(0.5, 0.5), Position = onPlan(map, at.X, at.Z), Size = UDim2.fromOffset(40, 40), BackgroundColor3 = if side == "Blue" then hex("1f7bff") else hex("e0173f"), BackgroundTransparency = 0.35, ZIndex = 4 }, labels)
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
local marks: { [Player]: Frame } = {}
local function moveMarks()
	local index = player:GetAttribute("Map") :: number?
	local map = index and MapBuilder.Data[index]
	if not index or not map then
		return
	end
	local origin = MapBuilder.origin(index)
	local seen: { [Player]: boolean } = {}
	for _, p in mates() do
		local root = p.Character and p.Character:FindFirstChild("HumanoidRootPart") :: BasePart?
		local friend = p == player or not player:GetAttribute("FreeForAll") and p:GetAttribute("Side") == player:GetAttribute("Side")
		if root and friend and not p:GetAttribute("Out") then
			seen[p] = true
			local mark = marks[p]
			if not mark then
				mark = make("Frame", { AnchorPoint = Vector2.new(0.5, 0.5), Size = if p == player then UDim2.fromOffset(20, 20) else UDim2.fromOffset(15, 15), BackgroundColor3 = if p == player then Theme.Yellow else GREEN, ZIndex = 9 }, dots) :: Frame
				Kit.corner(mark, 10)
				Kit.stroke(mark, 3)
				local nose = make("Frame", { AnchorPoint = Vector2.new(0.5, 1), Position = UDim2.fromScale(0.5, 0.2), Size = UDim2.fromOffset(5, 11), BackgroundColor3 = mark.BackgroundColor3, ZIndex = 9 }, mark)
				Kit.stroke(nose, 2)
				marks[p] = mark
			end
			local at = root.Position - origin
			mark.Position = onPlan(map, at.X, at.Z)
			local look = if p == player then workspace.CurrentCamera.CFrame.LookVector else root.CFrame.LookVector
			mark.Rotation = math.deg(math.atan2(look.X, -look.Z))
		end
	end
	for p, mark in marks do
		if not seen[p] then
			mark:Destroy()
			marks[p] = nil
		end
	end
end

-- 3. Where you are, and the big countdown --------------------------------------------------------------
local where = Kit.area(gui, "MatchArea", Vector2.new(0, 1), Vector2.new(30, -30), Vector2.new(330, 50))
where.Visible = false
local whereBack = Kit.panel(where, UDim2.fromOffset(300, 44), UDim2.fromOffset(0, 6), 12, Theme.Slate, "weld")
local whereText = Kit.text(whereBack, "", 14, {})
local big = Kit.area(gui, "BigCount", Vector2.new(0.5, 0), Vector2.new(0, 104), Vector2.new(700, 120))
local bigText = Kit.title(big, "", 40, WHITE, Theme.Yellow, { Size = UDim2.new(1, 0, 0, 60) })
local bigUnder = Kit.text(big, "", 16, { Size = UDim2.new(1, 0, 0, 26), Position = UDim2.fromOffset(0, 64) })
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
local function entry(killer: string?, killerSide: string?, victim: string, victimSide: string?, mine: boolean, me: boolean)
	local ffa = player:GetAttribute("FreeForAll")
	local first, last = if killer then string.upper(killer) else "FELL", string.upper(victim)
	local w1, w2 = #first * 13 * Theme.CharWidth + 8, #last * 13 * Theme.CharWidth + 8
	local row = make("Frame", { AnchorPoint = Vector2.new(1, 0), Position = UDim2.new(1, 460, 0, #rows * 42), Size = UDim2.fromOffset(w1 + w2 + 74, 36), BackgroundColor3 = if mine then hex("1d5b2b") elseif me then hex("6b1626") else Theme.Slate, BackgroundTransparency = 0.12, ZIndex = 5 }, feedArea) :: Frame
	Kit.corner(row, 9)
	Kit.stroke(row, 3)
	Kit.text(row, first, 13, { Size = UDim2.new(0, w1, 1, 0), Position = UDim2.fromOffset(12, 0), TextColor3 = if ffa then WHITE else sideColor(killerSide) })
	Kit.icon(row, "target", 28, UDim2.new(0, w1 + 34, 0.5, 0), nil, 7)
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
(matches:WaitForChild("Feed") :: RemoteEvent).OnClientEvent:Connect(function(killer: string?, killerSide: string?, victim: string, victimSide: string?, mine: boolean, me: boolean)
	entry(killer, killerSide, victim, victimSide, mine, me)
	if mine then
		announce("YOU GOT " .. string.upper(victim), (player:GetAttribute("Kills") or 1) .. " IN THIS MATCH", GREEN, 2)
	elseif me then
		lastKiller = killer
		announce("YOU ARE OUT", if killer then "BY " .. string.upper(killer) else "WATCH YOUR STEP", RED, 2.6)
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
	Kit.button(watchArea, { size = Vector2.new(66, 66), position = UDim2.fromOffset(if i == 1 then 0 else 494, 0), color = "blue", text = sign, textSize = 26, group = "match", onClick = function()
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
	Kit.title(back, if draw then "DRAW" elseif won then "VICTORY" else "DEFEAT", 56, WHITE, if draw then Theme.Mute elseif won then Theme.Yellow else RED, { Size = UDim2.new(1, 0, 0, 80), Position = UDim2.fromOffset(0, 14) })
	local line = if ffa then "WINNER: " .. string.upper(tostring(winner)) elseif solo then (g:GetAttribute("Blue") or 0) .. " ROUNDS WON, " .. (g:GetAttribute("Red") or 0) .. " LOST" else (g:GetAttribute("Blue") or 0) .. "  :  " .. (g:GetAttribute("Red") or 0)
	Kit.text(back, line, 24, { Size = UDim2.new(1, 0, 0, 36), Position = UDim2.fromOffset(0, 100) })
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
		local row = make("Frame", { Size = UDim2.fromOffset(w, 48), Position = UDim2.fromOffset(x, y), BackgroundColor3 = if p == player then hex("4a4f66") else Theme.Row, ZIndex = 4 }, back) :: Frame
		Kit.corner(row, 10)
		Kit.stroke(row, 3)
		local strip = make("Frame", { Size = UDim2.new(0, 10, 1, 0), BackgroundColor3 = if ffa then Theme.Yellow elseif p:GetAttribute("Side") == "Blue" then hex("1f7bff") else hex("e0173f"), ZIndex = 5 }, row)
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
	Kit.icon(back, "coin", 44, UDim2.new(0.5, -66, 1, -96), nil, 7)
	Kit.text(back, "+" .. coins, 24, { Size = UDim2.fromOffset(150, 40), Position = UDim2.new(0.5, -40, 1, -116), TextXAlignment = Enum.TextXAlignment.Left, TextColor3 = Theme.Yellow })
	Kit.button(back, { size = Vector2.new(300, 56), position = UDim2.new(0.5, 0, 1, -14), anchor = Vector2.new(0.5, 1), color = "green", text = "BACK TO LOBBY", textSize = 18, group = "match", onClick = function()
		(ReplicatedStorage:WaitForChild("LobbyState"):WaitForChild("Leave") :: RemoteEvent):FireServer()
	end })
	result.Visible = true
	FX.popIn(back, 0)
	State.add(coins, nil) -- test money, the server will own it later
end

-- 7. The course of the match ------------------------------------------------------------------------------------
local listening: Configuration? = nil
local shownPhase = ""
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
		where.Visible = false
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
	local left = math.max(0, (g:GetAttribute("Ends") or 0) - workspace:GetServerTimeNow())
	if planOpen then
		moveMarks()
		planClock.Text = if name == "Plan" then "STARTS IN " .. math.ceil(left) else ""
	end
	where.Visible = not out and not player:GetAttribute("Flying") and (name == "Fight" or name == "Plan" or name == "RoundEnd")
	local root = player.Character and player.Character:FindFirstChild("HumanoidRootPart") :: BasePart?
	if root and where.Visible then
		local text = string.upper(MapBuilder.area(map :: number, root.Position))
		if whereText.Text ~= text then
			whereText.Text = text
			FX.bump(whereBack)
		end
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
