--!strict
-- The minimap bottom left (phones: top left), a round window in a stone plate, like an astrolabe: the plan around you, the zone, your team, and the name of the place.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local UI = script.Parent:WaitForChild("UI")
local Art = require(UI:WaitForChild("Art"))
local Controls = require(UI:WaitForChild("Controls"))
local FX = require(UI:WaitForChild("FX"))
local Kit = require(UI:WaitForChild("Kit"))
local Radar = require(UI:WaitForChild("Radar"))
local Theme = require(UI:WaitForChild("Theme"))
local Windows = require(UI:WaitForChild("Windows"))
local Shared = ReplicatedStorage:WaitForChild("Shared")
local MapBuilder = require(Shared:WaitForChild("Maps"):WaitForChild("MapBuilder"))
local Zone = require(Shared:WaitForChild("Zone"))
local matches = ReplicatedStorage:WaitForChild("Matches")

local player = Players.LocalPlayer
local gui = player:WaitForChild("PlayerGui"):WaitForChild("Hud") :: ScreenGui
local make, hex = Kit.make, Color3.fromHex
while not Windows.isReady() do
	task.wait()
end

local touch = Controls.Touch
local VIEW, NAME = if touch then 168 else 224, 36
local SCALE = if touch then 1.05 else 1.3 -- pixels for one stud
local SIGHT = VIEW * 0.452 -- half of the round window
local area = Kit.area(gui, "Minimap", if touch then Vector2.zero else Vector2.new(0, 1), if touch then Vector2.new(28, 94) else Vector2.new(28, -26), Vector2.new(VIEW, VIEW + NAME + 8))
area.Visible = false
local back = area
-- the map lies under the stone, only the round window shows it
local view = make("Frame", { Name = "View", Size = UDim2.fromOffset(VIEW, VIEW), BackgroundColor3 = Theme.Glass, BorderSizePixel = 0, ClipsDescendants = true, ZIndex = 3 }, back) :: Frame
Kit.stroke(view, 3)
Art.texture(make("ImageLabel", { Name = "Stone", BackgroundTransparency = 1, Size = UDim2.fromScale(1, 1), ZIndex = 18 }, view), "astro")
local line = make("Frame", { Name = "Line", AnchorPoint = Vector2.new(0.5, 0.5), Size = UDim2.fromOffset(SIGHT * 2, SIGHT * 2), Position = UDim2.fromOffset(VIEW / 2, VIEW / 2), BackgroundTransparency = 1, ZIndex = 21 }, back)
make("UICorner", { CornerRadius = UDim.new(0.5, 0) }, line)
local glow = Kit.stroke(line, 3, hex("ff6d88"))
glow.Enabled = false
Kit.text(back, "N", 10, { Size = UDim2.fromOffset(24, 20), Position = UDim2.fromOffset(VIEW / 2 - 12, VIEW / 2 - SIGHT + 13), TextColor3 = Theme.Yellow, ZIndex = 22 })
-- the place you are in, like the names under the pictures of the archive
local caption = Kit.panel(back, UDim2.new(1, 0, 0, NAME), UDim2.new(0, 0, 0, VIEW + 6), 2, Theme.Slate, "weld")
local place = Kit.text(caption, "", if touch then 10 else 11.5, { Size = UDim2.new(1, -28, 1, 0), Position = UDim2.fromOffset(14, 0), TextTruncate = Enum.TextTruncate.AtEnd, ZIndex = 22 })
-- the zone: seconds until it moves or until it stops
local chip = make("Frame", { Name = "Zone", AnchorPoint = Vector2.new(1, 0), Position = UDim2.new(1, 12, 0, -14), Size = UDim2.fromOffset(92, 34), BackgroundColor3 = Color3.new(1, 1, 1), ZIndex = 23 }, back) :: Frame
Kit.stroke(chip, 3)
local tint = Kit.gradient(chip, hex("20163a"), hex("533696"))
Kit.edge(chip, 40, hex("cfb4ff"), 0.05, 23)
Kit.icon(chip, "clock", 24, UDim2.new(0, 20, 0.5, 0), nil, 25)
local chipText = Kit.text(chip, "", 13, { Size = UDim2.new(1, -36, 1, 0), Position = UDim2.fromOffset(34, 0), ZIndex = 25 })
local beat = FX.scaleOf(chip)
-- outside of the white circle: a pin at the edge shows the way
local way = Kit.icon(view, "star", 26, UDim2.new(), Vector2.new(0.5, 0.5), 19)

local layer: Radar.Layer? = nil
local function clear()
	if layer then
		layer.frame:Destroy()
		layer = nil
	end
end
local nextName = 0
local function step()
	local index = player:GetAttribute("Map") :: number?
	local g = if index then matches:FindFirstChild(tostring(index)) else nil
	local phase = g and g:GetAttribute("Phase")
	local on = index ~= nil and g ~= nil and (phase == "Fight" or phase == "Plan" or phase == "RoundEnd") and not player:GetAttribute("PlanOpen") and not player:GetAttribute("Out")
	area.Visible = on
	if not index or not g then
		clear()
		return
	elseif not on then
		return
	end
	if not layer or layer.index ~= index then
		clear()
		layer = Radar.layer(view, index, SCALE, if touch then 20 else 24, 4)
	end
	local l = layer :: Radar.Layer
	local root = player.Character and player.Character:FindFirstChild("HumanoidRootPart") :: BasePart?
	if not root then
		return
	end
	local eye = if player:GetAttribute("Flying") then workspace.CurrentCamera.CFrame.Position else root.Position
	local at = l.at(eye)
	l.frame.Position = UDim2.fromOffset(VIEW / 2 - at.X, VIEW / 2 - at.Y)
	l.step()

	-- the zone
	local now = workspace:GetServerTimeNow()
	local x, _, r, moved = Zone.at(g, now)
	chip.Visible, way.Visible = x ~= nil and phase == "Fight", false
	if x then
		local begin, stop = g:GetAttribute("ZoneBegin") :: number, g:GetAttribute("ZoneEnd") :: number
		local moving = now >= begin and now < stop
		local left = math.max(0, math.ceil((if now < begin then begin else stop) - now))
		chipText.Text = if moved >= 1 then "0:00" else string.format("%d:%02d", left // 60, left % 60)
		local hot = moving or now < begin and left <= 5
		tint.Color = if hot then ColorSequence.new(hex("2c101c"), hex("9a2a4c")) else ColorSequence.new(hex("20163a"), hex("533696"))
		beat.Scale = if hot then 1 + 0.045 * math.sin(now * 6) else 1
		glow.Enabled = player:GetAttribute("ZoneOut") ~= nil
		local to = g:GetAttribute("ZoneTo") :: Vector3
		local goal = l.at(MapBuilder.origin(index) + Vector3.new(to.X, 0, to.Y)) - at
		if goal.Magnitude > to.Z * SCALE and moved < 1 or r < goal.Magnitude / SCALE then
			local k = math.min(1, (SIGHT - 18) / math.max(goal.Magnitude, 1))
			way.Visible = k < 1
			way.Position = UDim2.fromOffset(VIEW / 2 + goal.X * k, VIEW / 2 + goal.Y * k)
		end
	end
	if now > nextName then
		nextName = now + 0.25
		local text = string.upper(MapBuilder.area(index, eye))
		if place.Text ~= text then
			place.Text = text
			FX.bump(place)
		end
	end
end
RunService:BindToRenderStep("Minimap", Enum.RenderPriority.Camera.Value + 8, step)
