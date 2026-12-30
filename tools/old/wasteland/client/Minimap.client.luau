--!strict
-- The minimap bottom left (phones: top left), an old device with a cracked glass: the plan around you, the zone, your team, and the name of the place.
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
local area = Kit.area(gui, "Minimap", if touch then Vector2.zero else Vector2.new(0, 1), if touch then Vector2.new(28, 94) else Vector2.new(28, -28), Vector2.new(VIEW + 32, VIEW + NAME + 30))
area.Visible = false
local back = Kit.panel(area, UDim2.fromScale(1, 1), UDim2.new(), 20, Theme.Slate, "weld")
-- the window you look through
local view = make("Frame", { Name = "View", Size = UDim2.fromOffset(VIEW, VIEW), Position = UDim2.fromOffset(16, 16), BackgroundColor3 = Theme.Glass, BorderSizePixel = 0, ClipsDescendants = true, ZIndex = 3 }, back) :: Frame
local line = make("Frame", { Name = "Line", Size = UDim2.fromOffset(VIEW, VIEW), Position = UDim2.fromOffset(16, 16), BackgroundTransparency = 1, ZIndex = 21 }, back)
local glow = Kit.stroke(line, 3, hex("0b0b09"))
Art.texture(make("ImageLabel", { Name = "Glass", BackgroundTransparency = 1, Size = UDim2.fromScale(1, 1), ZIndex = 18 }, view), "glass")
Kit.bolts(back, 16, Kit.four(9), 22)
Kit.text(back, "N", 12, { Size = UDim2.fromOffset(24, 20), Position = UDim2.fromOffset(16 + VIEW / 2 - 12, 31), TextColor3 = Theme.Yellow, ZIndex = 22 })
-- the place you are in, written on a strip of tape
local strip, place = Kit.tape(back, "", if touch then 9 else 11, Vector2.new(VIEW + 6, 38), UDim2.new(0, 13, 1, -NAME - 9), 22)
strip.Rotation = -1.2
Kit.icon(strip, "pin", 30, UDim2.new(0, 30, 0.5, -1), nil, 24)
place.Size, place.Position = UDim2.new(1, -64, 1, 0), UDim2.fromOffset(48, 0)
place.TextXAlignment, place.TextTruncate = Enum.TextXAlignment.Left, Enum.TextTruncate.AtEnd
-- the zone: seconds until it moves or until it stops
local chip = make("Frame", { Name = "Zone", AnchorPoint = Vector2.new(1, 0), Position = UDim2.new(1, 12, 0, -14), Size = UDim2.fromOffset(92, 36), BackgroundColor3 = Color3.new(1, 1, 1), ZIndex = 23 }, back) :: Frame
Kit.corner(chip, 11)
Kit.stroke(chip, 3.5)
local tint = Kit.gradient(chip, hex("a184c6"), hex("543681"))
Kit.tile(chip, "stud", 24, 0, 3, 23)
Kit.edge(chip, 36, 23)
local chipIcon = Kit.icon(chip, "clock", 32, UDim2.new(0, 18, 0.5, 0), nil, 25)
local chipText = Kit.text(chip, "", 13, { Size = UDim2.new(1, -36, 1, 0), Position = UDim2.fromOffset(34, 0), ZIndex = 25 })
local beat = FX.scaleOf(chip)
-- outside of the white circle: a pin at the edge shows the way
local way = Kit.icon(view, "target", 30, UDim2.new(), Vector2.new(0.5, 0.5), 19)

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
		tint.Color = if hot then ColorSequence.new(hex("dc7a4c"), hex("8e2a1a")) else ColorSequence.new(hex("a184c6"), hex("543681"))
		beat.Scale = if hot then 1 + 0.045 * math.sin(now * 6) else 1
		glow.Color = if player:GetAttribute("ZoneOut") then hex("e0452c") else hex("0b0b09")
		local to = g:GetAttribute("ZoneTo") :: Vector3
		local goal = l.at(MapBuilder.origin(index) + Vector3.new(to.X, 0, to.Y)) - at
		if goal.Magnitude > to.Z * SCALE and moved < 1 or r < goal.Magnitude / SCALE then
			local edge = VIEW / 2 - 20
			local k = math.min(1, edge / math.max(math.abs(goal.X), math.abs(goal.Y), 1))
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
