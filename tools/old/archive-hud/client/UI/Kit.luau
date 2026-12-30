--!strict
-- Building blocks of all screens in the look of the lobby (UI/Theme). Sizes are for a 1280 x 720 screen; every corner group scales by itself.
local Art = require(script.Parent.Art)
local FX = require(script.Parent.FX)
local Theme = require(script.Parent.Theme)

local Kit = {}
Kit.Scale = 1
local groupScales: { UIScale } = {}

local function make(class: string, props: { [string]: any }, parent: Instance?): any
	local object = Instance.new(class)
	if object:IsA("GuiObject") then
		object.BorderSizePixel = 0
	end
	for key, value in props do
		(object :: any)[key] = value
	end
	object.Parent = parent
	return object
end
Kit.make = make

-- Cut stone has sharp corners. The radius in the code only counts where it makes a circle.
function Kit.corner(parent: Instance, radius: number)
	local size = if parent:IsA("GuiObject") then parent.Size else UDim2.new()
	local circle = size.X.Scale == 0 and size.X.Offset > 0 and size.X.Offset <= radius * 2 + 1
	make("UICorner", { CornerRadius = UDim.new(0, if circle then radius else math.min(radius, 2)) }, parent)
end

-- A colour as it looks at night. much: 0 = only the dark, 1 = the full light
function Kit.night(color: Color3, much: number): Color3
	return Theme.Well:Lerp(color, much)
end
-- Loud colours become quiet ones: the deep one for areas, the light one for lines
function Kit.hush(color: Color3): Color3
	local h, s, v = color:ToHSV()
	return Color3.fromHSV(h, s * 0.8, math.min(v, 0.68))
end
function Kit.light(color: Color3): Color3
	local h, s, v = color:ToHSV()
	return Color3.fromHSV(h, math.min(s, 0.42), math.max(v, 0.9))
end
-- Two bright colours become a dark case with coloured light at the bottom
function Kit.dusk(a: Color3, b: Color3): ColorSequence
	if a == Color3.new(1, 1, 1) and a == b then
		return ColorSequence.new(a)
	end
	local n = ColorSequenceKeypoint.new
	a, b = Kit.light(a), Kit.hush(b)
	return ColorSequence.new({ n(0, Kit.night(b, 0.2)), n(0.5, Kit.night(b, 0.3)), n(1, Kit.night(b:Lerp(a, 0.1), 0.76)) })
end

function Kit.stroke(parent: Instance, thickness: number, color: Color3?, onText: boolean?): UIStroke
	return make("UIStroke", {
		Thickness = if color or onText then thickness else thickness * 0.5, Color = color or Theme.Ink, LineJoinMode = Enum.LineJoinMode.Round,
		ApplyStrokeMode = if onText then Enum.ApplyStrokeMode.Contextual else Enum.ApplyStrokeMode.Border,
	}, parent)
end

function Kit.gradient(parent: Instance, a: Color3, b: Color3, rotation: number?): UIGradient
	return make("UIGradient", { Color = ColorSequence.new(a, b), Rotation = rotation or 90 }, parent)
end

-- A corner of the screen that scales with the screen size
function Kit.area(gui: ScreenGui, name: string, anchor: Vector2, offset: Vector2, size: Vector2): Frame
	local frame = make("Frame", {
		Name = name, AnchorPoint = anchor, Position = UDim2.new(anchor.X, offset.X, anchor.Y, offset.Y),
		Size = UDim2.fromOffset(size.X, size.Y), BackgroundTransparency = 1,
	}, gui)
	table.insert(groupScales, make("UIScale", { Scale = Kit.Scale }, frame))
	return frame
end

function Kit.setScale(scale: number)
	Kit.Scale = scale
	for _, s in groupScales do
		s.Scale = scale
	end
end

function Kit.icon(parent: Instance, name: string, size: number, position: UDim2, anchor: Vector2?, z: number?): ImageLabel
	local image = make("ImageLabel", {
		Name = "Icon", BackgroundTransparency = 1, Size = UDim2.fromOffset(size, size), Position = position,
		AnchorPoint = anchor or Vector2.new(0.5, 0.5), ZIndex = z or 5, ScaleType = Enum.ScaleType.Fit,
	}, parent)
	Art.icon(image, name)
	return image
end

-- Stone over a plate, each one a different piece of it
local count = 0
function Kit.stone(parent: Instance, transparency: number, z: number?): ImageLabel
	count += 1
	local size = 200 + count * 47 % 120
	local image = make("ImageLabel", {
		Name = "Texture", BackgroundTransparency = 1, Size = UDim2.fromScale(1, 1), ImageTransparency = transparency,
		ScaleType = Enum.ScaleType.Tile, TileSize = UDim2.fromOffset(size, size), ZIndex = z or 2,
	}, parent)
	Art.texture(image, "stone")
	return image
end
-- The old pieces ask for a texture by its old name. They all get stone.
function Kit.tile(parent: Instance, _name: string, _tile: number, _transparency: number, _radius: number?, z: number?): ImageLabel
	return Kit.stone(parent, 0.1, z)
end

-- The double line of light round a plate, with a diamond in every corner. short = its shorter side in pixels
function Kit.edge(parent: Instance, short: number, color: Color3?, transparency: number?, z: number?): ImageLabel
	local image = make("ImageLabel", {
		Name = "Edge", BackgroundTransparency = 1, Size = UDim2.fromScale(1, 1), ScaleType = Enum.ScaleType.Slice,
		SliceCenter = Rect.new(60, 60, 100, 100), SliceScale = math.clamp(short / 170, 0.24, 0.52),
		ImageColor3 = color or Theme.Line, ImageTransparency = transparency or 0.25, ZIndex = z or 2,
	}, parent)
	Art.texture(image, "frame")
	return image
end

-- A thin line that fades out to both sides, with a diamond in the middle
function Kit.rule(parent: Instance, position: UDim2, wide: number, color: Color3?, z: number?): Frame
	local c, layer = color or Theme.Line, z or 6
	local holder = make("Frame", { Name = "Rule", BackgroundTransparency = 1, AnchorPoint = Vector2.new(0.5, 0.5), Position = position, Size = UDim2.fromOffset(wide, 9), ZIndex = layer }, parent)
	for side = 0, 1 do
		local line = make("Frame", { AnchorPoint = Vector2.new(side, 0.5), Position = UDim2.fromScale(side, 0.5), Size = UDim2.new(0.5, -9, 0, 1.5), BackgroundColor3 = c, ZIndex = layer }, holder)
		make("UIGradient", { Transparency = if side == 0 then NumberSequence.new(1, 0) else NumberSequence.new(0, 1) }, line)
	end
	make("Frame", { Name = "Diamond", AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromOffset(6, 6), Rotation = 45, BackgroundColor3 = c, ZIndex = layer }, holder)
	return holder
end

-- A picture from the set of the archive: arch, ring, disc, star, crystal ...
function Kit.picture(parent: Instance, name: string, size: UDim2, position: UDim2, color: Color3?, transparency: number?, z: number?): ImageLabel
	local image = make("ImageLabel", {
		Name = name, BackgroundTransparency = 1, AnchorPoint = Vector2.new(0.5, 0.5), Size = size, Position = position,
		ImageColor3 = color or Color3.new(1, 1, 1), ImageTransparency = transparency or 0, ZIndex = z or 4,
	}, parent)
	Art.texture(image, name)
	return image
end

function Kit.glow(parent: Instance, color: Color3, spread: number, transparency: number, z: number?): ImageLabel
	local image = make("ImageLabel", {
		Name = "Glow", BackgroundTransparency = 1, AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5),
		Size = UDim2.new(1, spread * 2, 1, spread * 2), ImageColor3 = color, ImageTransparency = transparency,
		ScaleType = Enum.ScaleType.Slice, SliceCenter = Rect.new(46, 46, 50, 50), ZIndex = z or 0,
	}, parent)
	Art.texture(image, "glow")
	return image
end

function Kit.text(parent: Instance, text: string, size: number, props: { [string]: any }?): TextLabel
	local label = make("TextLabel", {
		Name = "Text", BackgroundTransparency = 1, Size = UDim2.fromScale(1, 1), Text = text, TextSize = size,
		FontFace = Theme.Main, TextColor3 = Theme.Bone, ZIndex = 6,
	}, parent)
	for key, value in props or {} do
		(label :: any)[key] = value
	end
	local head = label.FontFace == Theme.Head
	if head or label.FontFace == Theme.Main then
		label.TextSize = math.round(size * (if head then Theme.HeadScale else Theme.TextScale))
		label.Position += UDim2.fromOffset(0, math.round(label.TextSize * (if head then Theme.HeadShift else Theme.TextShift)))
		Kit.stroke(label, if head then math.clamp(size * 0.045, 1, 2) else math.clamp(size * 0.09, 1.2, 2), nil, true).Transparency = 0.25
		if label.TextTruncate ~= Enum.TextTruncate.None then -- the line of this font is high, it needs the room or nothing is shown
			local more = math.max(0, math.ceil(label.TextSize * 1.15) - label.Size.Y.Offset)
			label.Size += UDim2.fromOffset(0, more)
			label.Position -= UDim2.fromOffset(0, more * (0.5 - label.AnchorPoint.Y))
		end
	end
	return label
end

-- Big title with a hard shadow and a two-colour (or rainbow) fill
function Kit.title(parent: Instance, text: string, size: number, a: Color3, b: Color3, props: { [string]: any }?, rainbowGroup: string?): TextLabel
	local look = table.clone(props or {})
	look.FontFace = Theme.Head
	local shadow = Kit.text(parent, text, size, look)
	shadow.Name = "Shadow"
	shadow.TextColor3 = Theme.Ink
	shadow.Position += UDim2.fromOffset(0, math.max(2, math.round(size * 0.07)))
	local label = Kit.text(parent, text, size, look)
	label.ZIndex += 1
	local gradient = Kit.gradient(label, if a == Color3.new(1, 1, 1) then Theme.Bone else a, b, if rainbowGroup then 0 else 90)
	label.TextColor3 = Color3.new(1, 1, 1)
	if rainbowGroup then
		FX.rainbow(rainbowGroup, gradient)
	end
	label:GetPropertyChangedSignal("Text"):Connect(function()
		shadow.Text = label.Text
	end)
	return label
end

-- A weak moonbeam that sweeps across every few seconds. Only for the one thing we want people to notice.
function Kit.gleam(parent: Instance, radius: number, group: string, every: number?)
	local band = make("Frame", { Name = "Gleam", Size = UDim2.fromScale(1, 1), BackgroundColor3 = Color3.fromHex("d9c8ff"), ZIndex = 8 }, parent)
	Kit.corner(band, radius)
	local n = NumberSequenceKeypoint.new
	local gradient = make("UIGradient", { Rotation = 18, Offset = Vector2.new(-1, 0), Transparency = NumberSequence.new({ n(0, 1), n(0.38, 1), n(0.5, 0.76), n(0.62, 1), n(1, 1) }) }, band)
	local period = every or 3.6
	FX.loop(group, function(t)
		gradient.Offset = Vector2.new(-1 + math.clamp((t % period) / 0.9, 0, 1) * 2, 0)
	end)
end

export type ButtonOptions = {
	size: Vector2, position: UDim2?, anchor: Vector2?, color: string?, text: string?, textSize: number?, icon: string?, iconSize: number?,
	group: string?, gleam: boolean?, glow: boolean?, cut: boolean?, onClick: ((GuiButton) -> ())?,
}

local function press(button: GuiButton, face: GuiObject, icon: GuiObject?)
	local scale = FX.scaleOf(button.Parent :: GuiObject)
	local home = face.Position
	local iconHome = icon and icon.Position
	local over = false
	button.MouseEnter:Connect(function()
		over = true
		FX.tween(scale, 0.16, { Scale = 1.07 }, Enum.EasingStyle.Back)
		if icon and iconHome then
			FX.tween(icon, 0.13, { Position = iconHome - UDim2.fromOffset(0, 9), Rotation = -8 })
			FX.tween(icon, 0.22, { Position = iconHome, Rotation = 0 }, Enum.EasingStyle.Bounce, Enum.EasingDirection.Out, 0.13)
		end
	end)
	button.MouseLeave:Connect(function()
		over = false
		FX.tween(scale, 0.16, { Scale = 1 })
		FX.tween(face, 0.08, { Position = home })
	end)
	button.MouseButton1Down:Connect(function()
		FX.tween(scale, 0.07, { Scale = 0.94 })
		FX.tween(face, 0.07, { Position = home + UDim2.fromOffset(0, 4) })
	end)
	button.MouseButton1Up:Connect(function()
		FX.tween(scale, 0.2, { Scale = if over then 1.07 else 1 }, Enum.EasingStyle.Back)
		FX.tween(face, 0.1, { Position = home })
	end)
end

-- Button: a dark plate with light at its bottom and a line of light round it. cut = long plate with ends like a crystal (PLAY)
function Kit.button(parent: Instance, o: ButtonOptions): (TextButton, TextLabel?)
	local color = Theme.Buttons[o.color or "blue"]
	local group = o.group or "hud"
	-- The holder keeps the glow behind the button; move or hide the holder (button.Parent)
	local holder = make("Frame", {
		Name = o.text or o.icon or "Button", BackgroundTransparency = 1, Size = UDim2.fromOffset(o.size.X, o.size.Y),
		Position = o.position or UDim2.new(), AnchorPoint = o.anchor or Vector2.zero, ZIndex = 5,
	}, parent)
	local plain = if o.cut then 1 else 0
	local button = make("TextButton", { Name = "Button", Text = "", AutoButtonColor = false, Size = UDim2.fromScale(1, 1), BackgroundColor3 = color[3], BackgroundTransparency = plain, ZIndex = 4 }, holder)
	if o.glow then
		local glow = Kit.glow(holder, color[2], 30, 0.5)
		FX.loop(group, function(t)
			glow.ImageTransparency = 0.66 + 0.1 * math.sin(t * 1.3) -- it breathes slowly
		end)
	end
	local face = make("Frame", { Name = "Face", Size = UDim2.new(1, -2, 1, -2), Position = UDim2.fromOffset(1, 1), BackgroundColor3 = Color3.new(1, 1, 1), BackgroundTransparency = plain, ZIndex = 4 }, button)
	if o.cut then
		for i, name in { "blade", "bladerim" } do
			local image = Kit.picture(face, name, UDim2.fromScale(1, 1), UDim2.fromScale(0.5, 0.5), if i == 2 then color[4] else nil, 0, 4)
			image.ScaleType, image.SliceCenter, image.SliceScale = Enum.ScaleType.Slice, Rect.new(120, 100, 300, 108), o.size.Y / 208
		end
	else
		Kit.corner(button, 2)
		Kit.stroke(button, 3)
		Kit.gradient(face, color[1], color[2])
		Kit.stone(face, 0.35, 4)
		Kit.edge(face, math.min(o.size.X, o.size.Y), color[4], 0.12, 4)
		if o.gleam then
			Kit.gleam(face, 2, group)
		end
	end
	local icon: ImageLabel?, label: TextLabel? = nil, nil
	local size = o.iconSize or 30
	if o.icon and o.text then
		local textSize = o.textSize or 14
		local width = #o.text * textSize * Theme.CharWidth + 6
		local total = size + 8 + width
		icon = Kit.icon(face, o.icon, size, UDim2.new(0.5, -total / 2 + size / 2, 0.5, 0))
		label = Kit.text(face, o.text, textSize, { Size = UDim2.new(0, width, 1, 0), Position = UDim2.new(0.5, -total / 2 + size + 8, 0, 0) })
	elseif o.icon then
		icon = Kit.icon(face, o.icon, size, UDim2.fromScale(0.5, 0.5))
	elseif o.text then
		label = Kit.text(face, o.text, o.textSize or 14)
	end
	press(button, face, icon)
	if o.onClick then
		button.Activated:Connect(function()
			(o.onClick :: any)(button)
		end)
	end
	return button, label
end

-- Only a picture you can press, no brick behind it. It turns a little when you point at it.
function Kit.iconButton(parent: Instance, name: string, iconName: string, size: number, onClick: () -> ()): TextButton
	local holder = make("Frame", { Name = name, BackgroundTransparency = 1, Size = UDim2.fromOffset(size, size), ZIndex = 3 }, parent)
	local button = make("TextButton", { Name = "Button", Text = "", BackgroundTransparency = 1, Size = UDim2.fromScale(1, 1), ZIndex = 3 }, holder)
	Kit.picture(button, "disc", UDim2.fromScale(0.94, 0.94), UDim2.fromScale(0.5, 0.5), nil, 0.05, 3)
	Kit.picture(button, "ring", UDim2.fromScale(1, 1), UDim2.fromScale(0.5, 0.5), Theme.Line, 0.1, 3)
	local icon = Kit.icon(button, iconName, size * 0.56, UDim2.fromScale(0.5, 0.5))
	press(button, icon)
	button.MouseEnter:Connect(function()
		FX.tween(icon, 0.35, { Rotation = 45 }, Enum.EasingStyle.Back)
	end)
	button.MouseLeave:Connect(function()
		FX.tween(icon, 0.25, { Rotation = 0 })
	end)
	button.Activated:Connect(onClick)
	return button
end

-- A picture in a circle of light with its name below
function Kit.pictureButton(parent: Instance, name: string, iconName: string, size: number, position: UDim2, onClick: () -> ()): TextButton
	local holder = make("Frame", { Name = name, BackgroundTransparency = 1, Size = UDim2.fromOffset(size, size + 26), Position = position, ZIndex = 3 }, parent)
	local button = make("TextButton", { Name = "Button", Text = "", BackgroundTransparency = 1, Size = UDim2.fromScale(1, 1), ZIndex = 3 }, holder)
	local round = UDim2.fromOffset(size, size)
	Kit.picture(button, "disc", UDim2.fromOffset(size - 6, size - 6), UDim2.new(0.5, 0, 0, size / 2), nil, 0.05, 3)
	Kit.picture(button, "ring", round, UDim2.new(0.5, 0, 0, size / 2), Theme.Violet:Lerp(Color3.new(1, 1, 1), 0.3), 0.1, 3)
	local icon = Kit.icon(button, iconName, size * 0.64, UDim2.new(0.5, 0, 0, size / 2))
	Kit.text(button, name, 14, { Size = UDim2.new(1, 30, 0, 26), Position = UDim2.new(0, -15, 1, -30), ZIndex = 7 })
	press(button, icon)
	button.Activated:Connect(onClick)
	return button
end

-- Menu: a gothic arch with a sign of light in it, every one in its own colour. A wide one is a plate with its name next to the sign.
function Kit.menuButton(parent: Instance, name: string, iconName: string, a: Color3, b: Color3, position: UDim2, onClick: () -> (), wide: number?): TextButton
	local w, h = wide or 116, if wide then 74 else 132
	local light = Kit.light(a)
	local holder = make("Frame", { Name = name, BackgroundTransparency = 1, Size = UDim2.fromOffset(w, h), Position = position, ZIndex = 3 }, parent)
	local button = make("TextButton", { Name = "Button", Text = "", BackgroundTransparency = 1, Size = UDim2.fromScale(1, 1), ZIndex = 3 }, holder)
	local face = make("Frame", { Name = "Face", Size = UDim2.fromScale(1, 1), BackgroundColor3 = Color3.new(1, 1, 1), BackgroundTransparency = if wide then 0.04 else 1, ZIndex = 3 }, button)
	local rim: ImageLabel
	if wide then
		make("UIGradient", { Color = Kit.dusk(a, b), Rotation = 90 }, face)
		Kit.stroke(face, 3)
		Kit.stone(face, 0.2, 3)
		rim = Kit.edge(face, 84, light, 0.1, 3)
	else
		local size = UDim2.new(1, 14, 1, 18) -- the picture has room for the glow round it
		Kit.picture(face, "arch", size, UDim2.fromScale(0.5, 0.5), nil, 0, 3)
		rim = Kit.picture(face, "archrim", size, UDim2.fromScale(0.5, 0.5), light, 0.1, 3)
	end
	local icon = Kit.icon(button, iconName, if wide then 56 else 62, if wide then UDim2.new(0, 52, 0.5, 0) else UDim2.new(0.5, 0, 0, 62), nil, 6)
	icon.ImageColor3 = a:Lerp(Color3.new(1, 1, 1), 0.72)
	if wide then
		Kit.text(button, name, 18, { Size = UDim2.new(1, -104, 1, 0), Position = UDim2.fromOffset(84, 0), ZIndex = 7 })
	else
		Kit.text(button, name, if #name > 5 then 11 else 12, { Size = UDim2.new(1, 0, 0, 24), Position = UDim2.new(0, 0, 1, -41), ZIndex = 7 })
	end
	press(button, face, icon)
	button.MouseEnter:Connect(function()
		FX.tween(rim, 0.2, { ImageColor3 = Color3.new(1, 1, 1), ImageTransparency = 0 })
	end)
	button.MouseLeave:Connect(function()
		FX.tween(rim, 0.35, { ImageColor3 = light, ImageTransparency = 0.1 })
	end)
	button.Activated:Connect(onClick)
	return button
end

-- Small red counter that wiggles now and then
function Kit.badge(parent: Instance, text: string): Frame
	local badge = make("Frame", { Name = "Badge", Size = UDim2.fromOffset(28, 28), AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.new(1, -14, 0, 24), BackgroundColor3 = Color3.fromHex("8e1f45"), ZIndex = 9 }, parent)
	Kit.corner(badge, 14)
	Kit.stroke(badge, 1.5, Color3.fromHex("ffb3c4"))
	Kit.text(badge, text, 12, { ZIndex = 10 })
	FX.loop("hud", function(t)
		local q = t % 2.6
		badge.Rotation = if q < 0.5 then math.sin(q * 25) * 13 * (1 - q * 2) else 0
	end)
	return badge
end

function Kit.panel(parent: Instance, size: UDim2, position: UDim2, radius: number, color: Color3?, texture: string?): Frame
	local frame = make("Frame", { Size = size, Position = position, BackgroundColor3 = color or Theme.Slate, ZIndex = 2 }, parent)
	Kit.corner(frame, radius)
	Kit.stroke(frame, 3)
	if texture then
		Kit.stone(frame, 0, 2)
	end
	Kit.edge(frame, if size.Y.Scale == 0 then size.Y.Offset else 100, nil, nil, 2)
	return frame
end

-- Product card: a dark glass case with coloured light from below, like the ones in the lobby. Returns the card inside a fixed slot, so it can pop.
function Kit.card(parent: Instance, a: Color3, b: Color3, order: number, size: UDim2?, position: UDim2?): (Frame, Frame)
	local slot = make("Frame", { Name = "Slot", BackgroundTransparency = 1, LayoutOrder = order, Size = size or UDim2.fromScale(1, 1), Position = position or UDim2.new(), ZIndex = 3 }, parent)
	local card = make("Frame", { Name = "Card", Size = UDim2.fromScale(1, 1), AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), BackgroundTransparency = 1, ZIndex = 3 }, slot)
	local drop = make("Frame", { Name = "Drop", Size = UDim2.new(1, 4, 1, 5), Position = UDim2.fromOffset(-2, -1), BackgroundColor3 = Theme.Ink, BackgroundTransparency = 0.3, ZIndex = 2 }, card)
	Kit.corner(drop, 15)
	local face = make("Frame", { Name = "Face", Size = UDim2.fromScale(1, 1), BackgroundColor3 = Color3.new(1, 1, 1), ZIndex = 3 }, card)
	Kit.corner(face, 12)
	make("UIGradient", { Color = Kit.dusk(a, b), Rotation = 90 }, face)
	Kit.stone(face, 0.35, 3)
	Kit.edge(face, 96, Kit.light(a), 0.15, 3)
	return card, face
end

function Kit.rarity(parent: Instance, name: string, position: UDim2, anchor: Vector2?, _group: string?): Frame
	local color = Theme.Rarity[name]
	local tag = make("Frame", { Name = "Rarity", Size = UDim2.fromOffset(#name * 9 + 22, 22), Position = position, AnchorPoint = anchor or Vector2.new(0.5, 0), BackgroundColor3 = Kit.night(color[2], 0.42), ZIndex = 6 }, parent)
	Kit.stroke(tag, 1.2, color[1])
	Kit.text(tag, string.upper(name), 9, { TextColor3 = color[1]:Lerp(Color3.new(1, 1, 1), 0.35), ZIndex = 7 })
	return tag
end

function Kit.bar(parent: Instance, size: UDim2, position: UDim2, a: Color3, b: Color3, value: number, text: string?): (Frame, TextLabel?)
	local back = make("Frame", { Name = "Bar", Size = size, Position = position, BackgroundColor3 = Color3.fromHex("08070d"), ZIndex = 5 }, parent)
	Kit.corner(back, 7)
	Kit.stroke(back, 1.2, Theme.Line)
	local fill = make("Frame", { Name = "Fill", Size = UDim2.fromScale(math.clamp(value, 0, 1), 1), BackgroundColor3 = Color3.new(1, 1, 1), ZIndex = 5 }, back)
	Kit.corner(fill, 7)
	Kit.gradient(fill, a, b)
	return fill, if text then Kit.text(back, text, 12, { ZIndex = 7 }) else nil
end

return Kit
