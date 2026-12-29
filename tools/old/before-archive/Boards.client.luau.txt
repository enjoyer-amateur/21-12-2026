--!strict
-- Screens on the boards of the lobby, drawn with the same pieces as the HUD: the quests (CLAIM works right there),
-- your numbers and the ranks in the Hall of Fame.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local UI = script.Parent:WaitForChild("UI")
local Catalog = require(UI:WaitForChild("Catalog")) :: any
local FX = require(UI:WaitForChild("FX"))
local Kit = require(UI:WaitForChild("Kit"))
local State = require(UI:WaitForChild("State"))
local Theme = require(UI:WaitForChild("Theme"))
local Windows = require(UI:WaitForChild("Windows"))
local Config = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("Lobby"):WaitForChild("LobbyConfig"))
local player = Players.LocalPlayer
local playerGui = player:WaitForChild("PlayerGui")
local make, hex = Kit.make, Color3.fromHex
local WHITE = Color3.new(1, 1, 1)
while not Windows.isReady() do
	task.wait()
end

local GROUP = "Boards"
local faces: { SurfaceGui } = {}
-- wide: pixels from left to right
local function board(name: string, wide: number): Frame
	local place = Config.Boards[name]
	local plate = make("Part", { Name = "Board" .. name, Anchored = true, CanCollide = false, CanTouch = false, CastShadow = false, Transparency = 1, Size = Vector3.new(place[2], place[3], 0.05), CFrame = place[1] }, workspace)
	-- the plate must stay CanQuery, otherwise nobody can click on it. In PlayerGui, so buttons work for mouse, finger and gamepad
	local gui = make("SurfaceGui", { Name = "Board" .. name, Adornee = plate, Face = Enum.NormalId.Front, SizingMode = Enum.SurfaceGuiSizingMode.PixelsPerStud, PixelsPerStud = wide / place[2], LightInfluence = 0, Brightness = 1, MaxDistance = 170, ResetOnSpawn = false, ZIndexBehavior = Enum.ZIndexBehavior.Sibling, ClipsDescendants = true }, playerGui)
	table.insert(faces, gui)
	local back = make("Frame", { Name = "Back", Size = UDim2.fromScale(1, 1), BackgroundColor3 = Theme.Slate }, gui)
	Kit.tile(back, "weld", 60, 0.88, 0, 1)
	return back
end
local function head(back: Frame, icon: string, text: string, a: Color3, b: Color3): Frame
	local bar = make("Frame", { Name = "Head", Size = UDim2.new(1, 0, 0, 92), BackgroundColor3 = WHITE, ZIndex = 2 }, back)
	Kit.gradient(bar, a, b)
	Kit.tile(bar, "stud", 30, 0.8, 0, 2)
	make("Frame", { Size = UDim2.new(1, 0, 0, 6), Position = UDim2.new(0, 0, 1, 0), BackgroundColor3 = Theme.Ink, ZIndex = 3 }, bar)
	Kit.icon(bar, icon, 74, UDim2.new(0, 60, 0.5, 0))
	Kit.text(bar, text, 30, { Size = UDim2.new(1, -220, 1, 0), Position = UDim2.fromOffset(112, 0), TextXAlignment = Enum.TextXAlignment.Left })
	Kit.gleam(bar, 0, GROUP, 6)
	return bar
end

-- Quests --------------------------------------------------------------------------
do
	local back = board("Quests", 860)
	local bar = head(back, "quests", "TODAY", hex("8cff6b"), hex("1f9e2c"))
	local count = Kit.text(bar, "", 26, { Size = UDim2.new(0, 150, 1, 0), Position = UDim2.new(1, -170, 0, 0), TextXAlignment = Enum.TextXAlignment.Right })
	local rows = make("Frame", { Name = "Rows", Size = UDim2.new(1, -36, 1, -120), Position = UDim2.fromOffset(18, 114), BackgroundTransparency = 1, ZIndex = 3 }, back)
	Windows.questRows(rows, GROUP, 126)
	local function refresh()
		local done = 0
		for _, quest in Catalog.Quests do
			if quest.claimed then
				done += 1
			end
		end
		count.Text = done .. " / " .. #Catalog.Quests
	end
	State.Changed:Connect(refresh)
	refresh()
end

-- Hall of Fame: your numbers ---------------------------------------------------------
do
	local back = board("Stats", 700)
	head(back, "player", string.upper(player.DisplayName), hex("6fd2ff"), hex("1d5fe0"))
	for i, stat in Catalog.Stats do
		local card = Kit.card(back, hex("5ec8ff"), hex("1d5fe0"), i, UDim2.fromOffset(318, 124), UDim2.fromOffset(22 + (i - 1) % 2 * 338, 122 + (i - 1) // 2 * 142))
		Kit.text(card, stat[2], 36, { Size = UDim2.new(1, 0, 0, 46), Position = UDim2.fromOffset(0, 24), ZIndex = 6 })
		Kit.text(card, stat[1], 15, { Size = UDim2.new(1, 0, 0, 20), Position = UDim2.fromOffset(0, 82), ZIndex = 6 })
	end
	local from, goal = Catalog.Ranks[1], nil
	for i, rank in Catalog.Ranks do
		if Catalog.Wins >= rank.wins then
			from, goal = rank, Catalog.Ranks[i + 1]
		end
	end
	if goal then
		Kit.text(back, "NEXT RANK: " .. goal.name, 19, { Size = UDim2.new(1, -48, 0, 26), Position = UDim2.fromOffset(24, 418), TextXAlignment = Enum.TextXAlignment.Left, TextColor3 = Theme.Yellow, ZIndex = 5 })
		Kit.bar(back, UDim2.fromOffset(652, 40), UDim2.fromOffset(24, 456), hex("ffe866"), hex("ff9a00"), (Catalog.Wins - from.wins) / (goal.wins - from.wins), Catalog.Wins .. " / " .. goal.wins .. " WINS")
	end
end

-- Hall of Fame: all ranks ------------------------------------------------------------
do
	local back = board("Ranks", 700)
	head(back, "trophy", "RANKS", hex("ffe14d"), hex("ff8a00"))
	local current = 1
	for i, rank in Catalog.Ranks do
		if Catalog.Wins >= rank.wins then
			current = i
		end
	end
	for i, rank in Catalog.Ranks do
		local here = i == current
		local row = make("Frame", { Name = "Row", Size = UDim2.fromOffset(656, 72), Position = UDim2.fromOffset(22, 114 + (i - 1) * 82), BackgroundColor3 = if here then WHITE else Theme.Row, ZIndex = 4 }, back)
		Kit.corner(row, 12)
		Kit.stroke(row, 4)
		if here then
			Kit.gradient(row, hex("ffe14d"), hex("ff8a00"))
			Kit.gleam(row, 12, GROUP, 4)
		else
			Kit.tile(row, "halftone", 16, 0.9, 12, 4)
		end
		Kit.icon(row, rank.icon, 62, UDim2.new(0, 48, 0.5, 0))
		Kit.text(row, rank.name, 22, { Size = UDim2.new(0, 300, 1, 0), Position = UDim2.fromOffset(96, 0), TextXAlignment = Enum.TextXAlignment.Left })
		Kit.text(row, if here then "YOU" else rank.wins .. " WINS", 18, { Size = UDim2.new(0, 220, 1, 0), Position = UDim2.new(1, -290, 0, 0), TextXAlignment = Enum.TextXAlignment.Right })
		Kit.icon(row, if i < current then "check" elseif i > current then "lock" else "crown", 42, UDim2.new(1, -36, 0.5, 0))
	end
end

-- Only drawn while you are in the lobby and near
task.spawn(function()
	while true do
		local eye = workspace.CurrentCamera.CFrame.Position
		local near = player:GetAttribute("Map") == nil and (eye - Config.Origin).Magnitude < 400
		for _, gui in faces do
			local close = near and ((gui.Adornee :: BasePart).Position - eye).Magnitude < 170
			gui.Enabled = close
		end
		FX.setActive(GROUP, near)
		task.wait(0.5)
	end
end)
