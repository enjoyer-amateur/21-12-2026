--!strict
-- The controls on the screen, with their key and a picture. Only what is special in this game: skill, smoke,
-- map, and what your bullet can do while you fly it. On phones the same things are buttons under your thumbs.
local GuiService = game:GetService("GuiService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local UserInputService = game:GetService("UserInputService")

local Art = require(script.Parent.Art)
local FX = require(script.Parent.FX)
local Kit = require(script.Parent.Kit)
local Theme = require(script.Parent.Theme)
local Shot = require(script.Parent.Parent:WaitForChild("Shot"))
local Sounds = require(script.Parent.Parent:WaitForChild("Sounds"))
local Skills = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("Skills"))

local player = Players.LocalPlayer
local make, hex = Kit.make, Color3.fromHex
local Controls = {}
Controls.Touch = UserInputService.TouchEnabled and not UserInputService.KeyboardEnabled

-- A key as it looks on the keyboard. "mouse_left" and other icon names show the picture instead.
function Controls.key(parent: Instance, name: string, position: UDim2, anchor: Vector2?, z: number?): (Frame, number)
	local layer = z or 8
	if string.find(name, "_") then
		local holder = make("Frame", { Name = name, BackgroundTransparency = 1, AnchorPoint = anchor or Vector2.zero, Size = UDim2.fromOffset(34, 34), Position = position, ZIndex = layer }, parent)
		Kit.icon(holder, name, 38, UDim2.fromScale(0.5, 0.5), nil, layer + 1)
		return holder, 34
	end
	local width = if #name == 1 then 32 else 18 + #name * 11
	local base = make("Frame", { Name = name, AnchorPoint = anchor or Vector2.zero, Size = UDim2.fromOffset(width, 34), Position = position, BackgroundColor3 = hex("8d94ad"), ZIndex = layer }, parent)
	Kit.corner(base, 8)
	Kit.stroke(base, 3)
	local top = make("Frame", { Name = "Top", Size = UDim2.new(1, 0, 1, -5), BackgroundColor3 = Color3.new(1, 1, 1), ZIndex = layer }, base)
	Kit.corner(top, 8)
	Kit.gradient(top, Color3.new(1, 1, 1), hex("d9deee"))
	make("TextLabel", { Name = "Letter", BackgroundTransparency = 1, Size = UDim2.fromScale(1, 1), Position = UDim2.fromOffset(0, 2), Text = name, FontFace = Theme.Main, TextSize = 21, TextColor3 = hex("1b1e2a"), ZIndex = layer + 1 }, top)
	return base, width
end

-- One line of help: keys, picture, word
type Hint = { keys: { string }, icon: string?, text: string }
local function row(parent: Instance, hints: { Hint }, order: number?): Frame
	local line = make("Frame", { Name = "Hints", AutomaticSize = Enum.AutomaticSize.X, Size = UDim2.fromOffset(0, 48), BackgroundColor3 = Theme.Slate, BackgroundTransparency = 0.22, LayoutOrder = order or 0, ZIndex = 3 }, parent)
	Kit.corner(line, 13)
	Kit.stroke(line, 3)
	make("UIPadding", { PaddingLeft = UDim.new(0, 12), PaddingRight = UDim.new(0, 14) }, line)
	make("UIListLayout", { FillDirection = Enum.FillDirection.Horizontal, VerticalAlignment = Enum.VerticalAlignment.Center, Padding = UDim.new(0, 20), SortOrder = Enum.SortOrder.LayoutOrder }, line)
	for i, hint in hints do
		local cell = make("Frame", { Name = hint.text, BackgroundTransparency = 1, LayoutOrder = i, ZIndex = 4 }, line)
		local x = 0
		for _, key in hint.keys do
			local _, width = Controls.key(cell, key, UDim2.new(0, x, 0.5, 0), Vector2.new(0, 0.5), 5)
			x += width + 5
		end
		if hint.icon then
			Kit.icon(cell, hint.icon, 34, UDim2.new(0, x + 18, 0.5, 0), nil, 6)
			x += 40
		end
		local width = math.ceil(#hint.text * 12.4) + 6
		Kit.text(cell, hint.text, 13, { Size = UDim2.new(0, width, 1, 0), Position = UDim2.fromOffset(x, 0), TextXAlignment = Enum.TextXAlignment.Left })
		cell.Size = UDim2.fromOffset(x + width, 44)
	end
	return line
end

local function remote(name: string)
	local folder = ReplicatedStorage:FindFirstChild("LobbyState")
	local event = folder and folder:FindFirstChild(name) :: RemoteEvent?
	if event then
		event:FireServer()
	end
end
function Controls.leave()
	if player:GetAttribute("Map") then
		remote("Leave")
	else
		player:SetAttribute("Practice", nil)
	end
end

-- The square buttons bottom right (FIRE and SCOPE only on phones, everybody knows the mouse) ---------------------------------------------------------------------------
local SIZE, GAP = 98, 13
export type Slot = { card: Frame, face: Frame, button: TextButton, off: Frame }
local function slot(parent: Instance, i: number, name: string, key: string, a: string, b: string): Slot
	local card, face = Kit.card(parent, hex(a), hex(b), 0, UDim2.fromOffset(SIZE, SIZE), UDim2.fromOffset((i - 1) * (SIZE + GAP), 0))
	card.Name = name
	Kit.text(face, name, 12, { Size = UDim2.new(1, 0, 0, 22), Position = UDim2.fromOffset(0, SIZE - 28) })
	if not Controls.Touch then
		Controls.key(face, key, UDim2.fromOffset(-9, -11), nil, 9)
	end
	local off = make("Frame", { Name = "Used", Size = UDim2.fromScale(1, 1), BackgroundColor3 = Theme.Ink, BackgroundTransparency = 0.5, Visible = false, ZIndex = 8 }, face)
	Kit.corner(off, 12)
	local button = make("TextButton", { Name = "Button", Text = "", BackgroundTransparency = 1, Size = UDim2.fromScale(1, 1), ZIndex = 12 }, face)
	button.MouseButton1Down:Connect(function()
		FX.bump(card)
	end)
	return { card = card, face = face, button = button, off = off }
end

-- A round button for the thumb that you hold down
local function hold(parent: Instance, x: number, y: number, size: number, icon: string, text: string, color: string, name: string)
	local c = Theme.Buttons[color]
	local button = make("TextButton", { Name = name, Text = "", AutoButtonColor = false, Size = UDim2.fromOffset(size, size), Position = UDim2.fromOffset(x, y), BackgroundColor3 = Color3.new(1, 1, 1), BackgroundTransparency = 0.12, ZIndex = 4 }, parent)
	Kit.corner(button, size // 2)
	Kit.stroke(button, 4)
	Kit.gradient(button, c[1], c[2])
	Kit.icon(button, icon, size * 0.6, UDim2.fromScale(0.5, 0.42), nil, 5)
	Kit.text(button, text, 11, { Size = UDim2.new(1, 0, 0, 20), Position = UDim2.new(0, 0, 1, -32) })
	button.InputBegan:Connect(function(input)
		if input.UserInputType == Enum.UserInputType.Touch or input.UserInputType == Enum.UserInputType.MouseButton1 then
			Shot.held[name] = true
			button.BackgroundTransparency = 0
			local connection: RBXScriptConnection
			connection = input:GetPropertyChangedSignal("UserInputState"):Connect(function()
				if input.UserInputState == Enum.UserInputState.End or input.UserInputState == Enum.UserInputState.Cancel then
					connection:Disconnect()
					Shot.held[name] = nil
					button.BackgroundTransparency = 0.12
				end
			end)
		end
	end)
end

export type State = { mode: string, flying: boolean, out: boolean, practice: boolean, pad: boolean, plan: boolean }

function Controls.build(gui: ScreenGui)
	local touch = Controls.Touch
	local slots = Kit.area(gui, "Slots", Vector2.new(1, 1), Vector2.new(-30, if touch then -210 else -32), Vector2.new(SIZE * 5 + GAP * 4, SIZE))
	local order = if touch then { SKILL = 1, FIRE = 2, SCOPE = 3, SMOKE = 4, MAP = 5 } else { SKILL = 3, FIRE = 1, SCOPE = 2, SMOKE = 4, MAP = 5 } -- places from the left
	local fire = slot(slots, order.FIRE, "FIRE", "mouse_left", "ffe14d", "ff8a00")
	local scope = slot(slots, order.SCOPE, "SCOPE", "mouse_right", "6fd2ff", "1d5fe0")
	Kit.icon(scope.face, "scope", 66, UDim2.new(0.5, 0, 0, 40))
	local smoke = slot(slots, 4, "SMOKE", "G", "d6d9e6", "6b7086")
	Kit.icon(smoke.face, "smoke", 68, UDim2.new(0.5, 0, 0, 42))
	local plan = slot(slots, 5, "MAP", "M", "a6ff8a", "1f9e2c")
	Kit.icon(plan.face, "map", 66, UDim2.new(0.5, 0, 0, 40))
	local skill = slot(slots, order.SKILL, "SKILL", "Q", "ffb25c", "e8400c")
	local skillIcon = Kit.icon(skill.face, "blast", 72, UDim2.new(0.5, 0, 0, 40))
	local skillName = skill.face:FindFirstChild("Text") :: TextLabel
	-- the 15 seconds until the next skill: a dark curtain that sinks, and the number
	skill.off.AnchorPoint, skill.off.Position = Vector2.new(0, 1), UDim2.fromScale(0, 1)
	skill.off.BackgroundTransparency = 0.35
	local wait = Kit.text(skill.face, "", 34, { Size = UDim2.fromScale(1, 1), ZIndex = 10 })
	local function cooldown(): number
		return math.max(0, ((player:GetAttribute("SkillReady") or 0) :: number) - workspace:GetServerTimeNow())
	end
	local function nextSkill() -- Q: the next one, after the last the first again
		local id = Skills.after(player:GetAttribute("Skill"))
		player:SetAttribute("Skill", id); -- you see it at once, the server gets it too
		(ReplicatedStorage:WaitForChild("Combat"):WaitForChild("Pick") :: RemoteEvent):FireServer(id)
		Sounds.play("pick")
	end
	skill.button.Activated:Connect(nextSkill)
	fire.button.Activated:Connect(function()
		if touch and Shot.trigger then
			Shot.trigger()
		end
	end)
	scope.button.Activated:Connect(function()
		if touch and Shot.scope then
			Shot.scope()
		end
	end)
	smoke.button.Activated:Connect(function()
		if Shot.smoke then
			Shot.smoke()
		end
	end)
	plan.button.Activated:Connect(function()
		if Shot.plan then
			Shot.plan()
		end
	end)

	-- watching others
	local watching = Kit.area(gui, "HelpWatch", Vector2.new(0.5, 1), Vector2.new(0, -112), Vector2.new(900, 48))
	make("UIListLayout", { FillDirection = Enum.FillDirection.Horizontal, HorizontalAlignment = Enum.HorizontalAlignment.Center }, watching)
	row(watching, { { keys = { "mouse_left" }, icon = "swap", text = "NEXT PLAYER" }, { keys = { "M" }, icon = "map", text = "MAP" }, { keys = { "L" }, icon = "exit", text = "LOBBY" } })

	-- flying: your skill, how to use it, and what is left of it
	local flight = Kit.area(gui, "FlightSkill", Vector2.new(0.5, 1), Vector2.new(0, -26), Vector2.new(400, 76))
	local card, face = Kit.card(flight, Color3.new(1, 1, 1), Color3.new(1, 1, 1), 0, UDim2.fromOffset(400, 76))
	local tint = face:FindFirstChildOfClass("UIGradient") :: UIGradient
	local flightIcon = Kit.icon(face, "blast", 72, UDim2.new(0, 50, 0.5, -2), nil, 6)
	local flightName = Kit.text(face, "", 21, { Size = UDim2.new(1, -110, 0, 32), Position = UDim2.fromOffset(98, 6), TextXAlignment = Enum.TextXAlignment.Left })
	local flightHow = Kit.text(face, "", 11, { Size = UDim2.new(1, -110, 0, 20), Position = UDim2.fromOffset(98, 43), TextXAlignment = Enum.TextXAlignment.Left, TextColor3 = hex("fff6d0") })
	local press = make("Frame", { Name = "Press", BackgroundTransparency = 1, AnchorPoint = Vector2.new(1, 0.5), Position = UDim2.new(1, -12, 0.5, 0), Size = UDim2.fromOffset(54, 54), ZIndex = 6 }, face) :: Frame
	Kit.icon(press, "mouse_left", 56, UDim2.fromScale(0.5, 0.5), nil, 7)
	local pulse = FX.scaleOf(press)
	local empty = make("Frame", { Name = "Empty", Size = UDim2.fromScale(1, 1), BackgroundColor3 = Theme.Ink, BackgroundTransparency = 0.45, Visible = false, ZIndex = 8 }, face) :: Frame
	Kit.corner(empty, 12)
	local shown = ""
	local function mine()
		local s = Skills.of(player:GetAttribute("Skill"))
		if s.id == shown then
			return -- the server only said yes
		end
		shown = s.id
		for _, pair in { { (skill.face:FindFirstChildOfClass("UIGradient") :: UIGradient), skillIcon, skillName }, { tint, flightIcon, flightName } } :: { any } do
			pair[1].Color = ColorSequence.new(Kit.deep(s.b, 0.66), Kit.deep(s.b, 0.44))
			Art.icon(pair[2], s.icon)
			pair[3].Text = s.name
		end
		for _, plate in { skill.face, face } do
			local rim = plate:FindFirstChild("Rim") :: Frame
			((rim:FindFirstChildOfClass("UIStroke") :: UIStroke):FindFirstChildOfClass("UIGradient") :: UIGradient).Color = ColorSequence.new(Kit.glint(s.a), Kit.glint(s.b):Lerp(Color3.new(), 0.3))
		end
		FX.bump(skill.card)
	end
	player:GetAttributeChangedSignal("Skill"):Connect(mine)
	mine()
	local function left(quiet: boolean?)
		local s = Skills.of(player:GetAttribute("Skill"))
		local n = player:GetAttribute("SkillLeft") or 0
		local rest = if n == s.uses then math.ceil(cooldown()) else 0
		empty.Visible = n <= 0 or rest > 0
		press.Visible = n > 0 and rest <= 0 and not s.auto and not touch
		flightHow.Text = if n <= 0 then "USED" elseif rest > 0 then "READY IN " .. rest elseif s.auto then s.act else (if touch then "TAP SKILL TO " else "CLICK TO ") .. s.act .. (if s.uses > 1 then "  x" .. n else "")
		if not quiet then
			FX.bump(card)
		end
	end
	player:GetAttributeChangedSignal("SkillLeft"):Connect(function()
		left()
	end)
	local last = 0
	FX.setActive("skill", true)
	FX.loop("skill", function(t)
		pulse.Scale = 1 + math.max(0, math.sin(t * 5)) * 0.13
		local rest = cooldown()
		skill.off.Visible = rest > 0
		if rest > 0 then
			skill.off.Size = UDim2.fromScale(1, math.min(rest / Skills.Cooldown, 1))
		end
		local whole = math.ceil(rest)
		if whole ~= last then
			wait.Text = if whole > 0 then tostring(whole) else ""
			if flight.Visible then
				left(whole > 0)
			end
			if whole == 0 and (slots.Visible or flight.Visible) then
				Sounds.play("found")
				FX.bump(skill.card)
			end
			last = whole
		end
	end)

	-- phone: flying
	local thumbs = Kit.area(gui, "FlightButtons", Vector2.new(1, 1), Vector2.new(-34, -40), Vector2.new(260, 260))
	if touch then
		hold(thumbs, 130, 130, 130, "boost", "BOOST", "green", "Boost")
		hold(thumbs, 0, 146, 112, "brake", "SLOW", "red", "Brake")
		hold(thumbs, 146, 6, 108, "exit", "LEAVE", "purple", "Leave")
		hold(thumbs, 14, 20, 112, "bolt", "SKILL", "gold", "Skill")
	end
	local run = Kit.area(gui, "RunButton", Vector2.new(0, 1), Vector2.new(230, -56), Vector2.new(100, 100))
	run.Visible = touch
	if touch then
		hold(run, 0, 0, 100, "boost", "RUN", "green", "Run")
	end

	local function show(s: State)
		local walking = (s.mode == "match" and not s.out or s.practice) and not s.flying
		slots.Visible = walking
		smoke.card.Visible = s.mode == "match"
		plan.card.Visible = s.mode == "match"
		-- on the range there is no smoke and no map, so the rest sits in the corner
		local shift = if s.mode == "match" then 0 else 2
		for name, one in { SKILL = skill, FIRE = fire, SCOPE = scope } do
			(one.card.Parent :: Frame).Position = UDim2.fromOffset((shift + order[name] - 1) * (SIZE + GAP), 0)
			one.card.Visible = touch or name == "SKILL"
		end
		flight.Visible = s.flying
		watching.Visible = not touch and s.mode == "match" and s.out and not s.flying
		if s.flying then
			left()
		end
		thumbs.Visible = touch and s.flying
		run.Visible = touch and not s.flying and not s.practice and not s.out
		if touch then
			GuiService.TouchControlsEnabled = not s.flying -- the joystick would be in the way
			if not s.flying then
				table.clear(Shot.held)
			end
		end
	end
	local landed = 0
	player:GetAttributeChangedSignal("Flying"):Connect(function()
		landed = os.clock()
	end)
	UserInputService.InputBegan:Connect(function(input, used)
		if not used and input.KeyCode == Enum.KeyCode.Q and slots.Visible then
			nextSkill()
		elseif not used and input.KeyCode == Enum.KeyCode.L and not player:GetAttribute("Flying") and player:GetAttribute("Map") then
			Controls.leave()
		elseif input.KeyCode == Enum.KeyCode.A and player:GetAttribute("Practice") and not player:GetAttribute("Flying") and os.clock() - landed > 0.7 and not UserInputService:GetFocusedTextBox() then
			Controls.leave() -- you can't walk in a booth, so A means: go away. Not right after a flight, A steers the bullet
		end
	end)
	-- steering with the finger: everything that is not a button counts
	UserInputService.TouchMoved:Connect(function(input, used)
		if not used and player:GetAttribute("Flying") then
			Shot.drag += Vector2.new(input.Delta.X, input.Delta.Y)
		end
	end)
	return { show = show, skill = skill, fire = fire, scope = scope, smoke = smoke, plan = plan }
end

return Controls
