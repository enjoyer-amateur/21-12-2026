--!strict
-- Choosing the map: while you stand on the platform three pictures appear in a row. Press one (or key 1, 2, 3).
-- The line above them says which map you have chosen. You can change your mind until the countdown ends.
local UserInputService = game:GetService("UserInputService")
local Art = require(script.Parent.Art)
local Controls = require(script.Parent.Controls)
local FX = require(script.Parent.FX)
local Kit = require(script.Parent.Kit)
local Theme = require(script.Parent.Theme)

local Vote = {}
Vote.OnPick = nil :: ((map: number) -> ())?

local WIDE, TALL, GAP = 240, 135, 16
local WHITE, GREEN = Theme.Bone, Color3.fromHex("cdb4ff")
local make = Kit.make

type Card = { slot: Frame, scale: UIScale, picture: ImageLabel, edge: UIStroke, name: TextLabel, count: TextLabel, shade: Frame, chosen: Frame, map: number, title: string, over: boolean }
local cards: { Card } = {}
local area: Frame
local info: Frame
local infoText: TextLabel
local infoIcon: ImageLabel
local mine: number? = nil
local shown = false

local function pick(i: number)
	local card = cards[i]
	if shown and card and card.map > 0 and Vote.OnPick then
		Vote.OnPick(card.map)
	end
end

local function paint()
	local title: string? = nil
	for _, card in cards do
		local on = mine ~= nil and card.map == mine
		if on then
			title = card.title
		end
		card.edge.Color = if on then GREEN else Theme.Ink
		card.edge.Thickness = if on then 4 else 2
		card.chosen.Visible = on
		-- the ones you did not take step back a little
		card.shade.BackgroundTransparency = if mine == nil or on or card.over then 1 else 0.55
		if shown then
			FX.tween(card.scale, 0.18, { Scale = if on then 1.05 elseif card.over then 1.03 else 0.98 }, Enum.EasingStyle.Back)
		end
	end
	infoIcon.Visible = title ~= nil
	infoText.Text = if title then "YOU CHOSE  " .. title else "CHOOSE A MAP"
	infoText.TextColor3 = if title then GREEN else WHITE
end

function Vote.build(gui: ScreenGui)
	local all = WIDE * 3 + GAP * 2
	area = Kit.area(gui, "Vote", Vector2.new(0.5, 1), Vector2.new(0, -30), Vector2.new(all, TALL + 66))
	area.Visible = false
	info = Kit.panel(area, UDim2.fromOffset(460, 46), UDim2.fromOffset((all - 460) / 2, 0), 12, Theme.Slate, "weld")
	infoText = Kit.text(info, "", 17, {})
	infoIcon = Kit.icon(info, "check", 40, UDim2.new(0, 28, 0.5, 0), nil, 7)
	for i = 1, 3 do
		local slot = make("Frame", { Name = "Map" .. i, BackgroundTransparency = 1, AnchorPoint = Vector2.new(0.5, 0.5), Size = UDim2.fromOffset(WIDE, TALL), Position = UDim2.fromOffset((i - 1) * (WIDE + GAP) + WIDE / 2, 62 + TALL / 2), ZIndex = 3 }, area) :: Frame
		local button = make("TextButton", { Name = "Button", Text = "", AutoButtonColor = false, Size = UDim2.fromScale(1, 1), BackgroundColor3 = Theme.Well, ZIndex = 3 }, slot) :: TextButton
		Kit.corner(button, 14)
		local edge = Kit.stroke(button, 4)
		local picture = make("ImageLabel", { Name = "Picture", Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1, ScaleType = Enum.ScaleType.Crop, ZIndex = 3 }, button) :: ImageLabel
		Kit.corner(picture, 14)
		local dark = make("Frame", { Size = UDim2.fromScale(1, 0.5), Position = UDim2.fromScale(0, 0.5), BackgroundColor3 = Theme.Ink, ZIndex = 4 }, button)
		Kit.corner(dark, 14)
		Kit.edge(button, 110, nil, 0.1, 4)
		make("UIGradient", { Rotation = 90, Transparency = NumberSequence.new(1, 0.15) }, dark)
		local shade = make("Frame", { Name = "Shade", Size = UDim2.fromScale(1, 1), BackgroundColor3 = Theme.Ink, BackgroundTransparency = 1, ZIndex = 5 }, button) :: Frame
		Kit.corner(shade, 14)
		local name = Kit.text(button, "", 15, { Size = UDim2.new(1, -20, 0, 26), Position = UDim2.new(0, 12, 1, -34), TextXAlignment = Enum.TextXAlignment.Left })
		local count = Kit.text(button, "", 12, { Size = UDim2.new(1, -22, 0, 24), Position = UDim2.fromOffset(0, 7), TextXAlignment = Enum.TextXAlignment.Right })
		if not Controls.Touch then
			Controls.key(button, tostring(i), UDim2.new(1, -9, 1, -9), Vector2.new(1, 1), 7)
		end
		local chosen = make("Frame", { Name = "Chosen", AnchorPoint = Vector2.new(0.5, 0.5), Size = UDim2.fromOffset(46, 46), Position = UDim2.fromOffset(26, 26), BackgroundTransparency = 1, Visible = false, ZIndex = 8 }, button) :: Frame
		Kit.icon(chosen, "check", 46, UDim2.fromScale(0.5, 0.5), nil, 8)
		local card: Card = { slot = slot, scale = FX.scaleOf(slot), picture = picture, edge = edge, name = name, count = count, shade = shade, chosen = chosen, map = 0, title = "", over = false }
		cards[i] = card
		button.MouseEnter:Connect(function()
			card.over = true
			paint()
		end)
		button.MouseLeave:Connect(function()
			card.over = false
			paint()
		end)
		button.Activated:Connect(function()
			pick(i)
		end)
	end
	paint()
end

UserInputService.InputBegan:Connect(function(input, used)
	if used then
		return
	end
	for i, key in { Enum.KeyCode.One, Enum.KeyCode.Two, Enum.KeyCode.Three } do
		if input.KeyCode == key then
			pick(i)
		end
	end
end)

-- What the server says: map number, its name and the votes for each place in the row
function Vote.set(i: number, map: number, name: string, votes: number)
	local card = cards[i]
	if card.map ~= map then
		card.map, card.title = map, string.upper(name)
		card.name.Text = card.title
		Art.map(card.picture, name)
		paint()
	end
	card.count.Text = if votes == 0 then "" elseif votes == 1 then "1 VOTE" else votes .. " VOTES"
end

function Vote.choose(map: number?)
	if map ~= mine then
		mine = map
		paint()
		if map then
			FX.bump(info)
		end
	end
end

function Vote.show(on: boolean)
	if on == shown then
		return
	end
	shown = on
	area.Visible = on
	for i, card in cards do
		card.over = false
		if on then
			FX.popIn(card.slot, i * 2)
		end
	end
end

return Vote
