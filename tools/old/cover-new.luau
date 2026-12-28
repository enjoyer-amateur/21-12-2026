-- 1. Loading screen of a map: a sharp picture, who plays with whom, how far it is ----------------------------
local cover = make("Frame", { Name = "MapCover", Size = UDim2.new(1, 0, 1, 120), Position = UDim2.fromOffset(0, -60), BackgroundColor3 = hex("0c1020"), Visible = false, ZIndex = 60, ClipsDescendants = true }, gui) :: Frame
local coverPicture = make("ImageLabel", { Size = UDim2.fromScale(1.08, 1.08), AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), BackgroundTransparency = 1, ScaleType = Enum.ScaleType.Crop, ZIndex = 60 }, cover) :: ImageLabel
-- dark only where the words are: at the bottom and a little at the top
local coverShade = make("Frame", { Size = UDim2.fromScale(1, 1), BackgroundColor3 = hex("060914"), ZIndex = 61 }, cover)
make("UIGradient", { Rotation = 90, Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.7), NumberSequenceKeypoint.new(0.18, 1), NumberSequenceKeypoint.new(0.5, 1), NumberSequenceKeypoint.new(0.78, 0.35), NumberSequenceKeypoint.new(1, 0.02) }) }, coverShade)

local coverInfo = Kit.area(cover :: any, "Info", Vector2.new(0, 1), Vector2.new(48, -146), Vector2.new(640, 178))
local coverMode = make("Frame", { Name = "Mode", Size = UDim2.new(1, 0, 0, 40), BackgroundTransparency = 1, ZIndex = 5 }, coverInfo)
local coverName = Kit.title(coverInfo, "", 60, WHITE, Theme.Yellow, { Size = UDim2.new(1, 0, 0, 84), Position = UDim2.fromOffset(0, 42), TextXAlignment = Enum.TextXAlignment.Left })
local coverFacts = make("Frame", { Name = "Facts", Size = UDim2.new(1, 0, 0, 44), Position = UDim2.fromOffset(0, 134), BackgroundTransparency = 1, ZIndex = 5 }, coverInfo)
local coverTeams = Kit.area(cover :: any, "Teams", Vector2.new(1, 1), Vector2.new(-48, -146), Vector2.new(436, 232))
local coverFoot = Kit.area(cover :: any, "Progress", Vector2.new(0.5, 1), Vector2.new(0, -84), Vector2.new(1184, 46))
local coverStep = Kit.text(coverFoot, "", 13, { Size = UDim2.new(1, 0, 0, 20), TextXAlignment = Enum.TextXAlignment.Left })
local coverPart = Kit.text(coverFoot, "", 13, { Size = UDim2.new(1, 0, 0, 20), TextXAlignment = Enum.TextXAlignment.Right, TextColor3 = Theme.Yellow })
local coverBar = Kit.bar(coverFoot, UDim2.new(1, 0, 0, 18), UDim2.fromOffset(0, 26), hex("8cff6b"), hex("1fb52e"), 0)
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
	Kit.icon(plate, icon, 34, UDim2.new(0, 25, 0.5, 0), nil, 7)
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
		chip(coverMode, 0, "target", "TRAINING", hex("7a4100"))
		team("YOU", BLUE, 0, 111, all, 0)
		team("BOTS", RED, 121, 111, {}, Config.Bots)
	elseif ffa then
		chip(coverMode, 0, "star", "FREE FOR ALL", hex("5a3a00"))
		local high = if #all > 5 then 189 else 111
		team("EVERYONE FOR HIMSELF", Theme.Yellow, 232 - high, high, all, 0)
	else
		chip(coverMode, 0, "friends", "TEAM ELIMINATION", hex("0a3c8f"))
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
