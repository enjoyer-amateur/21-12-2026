--!strict
-- Building blocks of all screens, in the wasteland look (UI/Theme). Sizes are for a 1280 x 720 screen; every corner group scales by itself.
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

-- Metal has hard corners. The radius in the code only counts where it makes a circle.
function Kit.corner(parent: Instance, radius: number)
	local size = if parent:IsA("GuiObject") then parent.Size else UDim2.new()
	local circle = size.X.Scale == 0 and size.X.Offset > 0 and size.X.Offset <= radius * 2 + 1
	make("UICorner", { CornerRadius = UDim.new(0, if circle then radius else math.min(radius, 3)) }, parent)
end

-- Every fresh colour gets old: bleached by the sun, a bit of dust on it
function Kit.wear(color: Color3): Color3
	local h, s, v = color:ToHSV()
	if s < 0.04 and v > 0.96 then
		return color -- white is only a base for a gradient
	end
	if h > 0.1 and h < 0.19 then
		h = 0.1 -- old yellow turns to ochre, not to green
	end
	return Color3.fromHSV(h, s * 0.72, v * 0.64):Lerp(Color3.fromRGB(92, 80, 62), 0.16)
end
local wear = Kit.wear

function Kit.stroke(parent: Instance, thickness: number, color: Color3?, onText: boolean?): UIStroke
	return make("UIStroke", {
		Thickness = if color or onText then thickness else thickness * 0.6, Color = color or Theme.Ink, LineJoinMode = Enum.LineJoinMode.Round,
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

-- Texture over a plate. The three names are from the old look: weld = bare metal, stud = chipped paint, halftone = chipped paint, weaker.
local LOOKS = { weld = { "metal", 0.1 }, stud = { "chips", 0 }, halftone = { "chips", 0.3 }, hazard = { "hazard", 0.05 }, wear = { "wear", 0.35 } } :: { [string]: { any } }
local count = 0
function Kit.tile(parent: Instance, name: string, tile: number, transparency: number, radius: number?, z: number?): ImageLabel
	local look = LOOKS[name]
	count += 1
	local size = if name == "hazard" then tile else 190 + count * 47 % 110 -- so no two plates have the same scratches
	local image = make("ImageLabel", {
		Name = "Texture", BackgroundTransparency = 1, Size = UDim2.fromScale(1, 1), ImageTransparency = if look then look[2] else transparency,
		ScaleType = Enum.ScaleType.Tile, TileSize = UDim2.fromOffset(size, size), ZIndex = z or 2,
	}, parent)
	local picture = if look then look[1] else name
	if picture == "chips" then
		picture = ({ "chips", "chips2", "chips3" })[count % 3 + 1]
	end
	Art.texture(image, picture)
	if radius then
		Kit.corner(image, radius)
	end
	return image
end

-- The bent, rusty rim of a plate. short = its shorter side in pixels
function Kit.edge(parent: Instance, short: number, z: number?): ImageLabel
	local image = make("ImageLabel", {
		Name = "Edge", BackgroundTransparency = 1, Size = UDim2.fromScale(1, 1), ScaleType = Enum.ScaleType.Slice,
		SliceCenter = Rect.new(54, 54, 74, 74), SliceScale = math.clamp(short / 112, 0.2, 0.8), ZIndex = z or 2,
	}, parent)
	Art.texture(image, "edge")
	return image
end

-- Screws. Each place is { x scale, x offset, y scale, y offset }
function Kit.bolts(parent: Instance, size: number, places: { { number } }, z: number?)
	for i, p in places do
		local image = make("ImageLabel", {
			Name = "Bolt", BackgroundTransparency = 1, AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.new(p[1], p[2], p[3], p[4]),
			Size = UDim2.fromOffset(size, size), Rotation = i * 77 % 180, ZIndex = z or 6,
		}, parent)
		Art.texture(image, "bolt")
	end
end
local function four(inset: number): { { number } }
	return { { 0, inset, 0, inset }, { 1, -inset, 0, inset }, { 0, inset, 1, -inset }, { 1, -inset, 1, -inset } }
end
Kit.four = four

-- A strip of tape with something written on it
function Kit.tape(parent: Instance, text: string, size: number, wide: Vector2, position: UDim2, z: number): (ImageLabel, TextLabel)
	local strip = make("ImageLabel", {
		Name = "Tape", BackgroundTransparency = 1, Size = UDim2.fromOffset(wide.X, wide.Y), Position = position,
		ScaleType = Enum.ScaleType.Slice, SliceCenter = Rect.new(44, 30, 212, 34), SliceScale = wide.Y / 64, ZIndex = z,
	}, parent)
	Art.texture(strip, "tape")
	local label = Kit.text(strip, text, size * 1.9, { FontFace = Theme.Hand, TextColor3 = Color3.fromHex("26201a"), ZIndex = z + 1 })
	return strip, label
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
	if label.FontFace == Theme.Main then
		label.TextSize = math.round(size * Theme.TextScale)
		label.Position += UDim2.fromOffset(0, math.round(label.TextSize * Theme.TextShift))
		Kit.stroke(label, math.clamp(size * 0.1, 1.2, 3.5), nil, true)
		if label.TextTruncate ~= Enum.TextTruncate.None then -- the line of this font is high, it needs the room or nothing is shown
			local more = math.max(0, math.ceil(label.TextSize * 1.1) - label.Size.Y.Offset)
			label.Size += UDim2.fromOffset(0, more)
			label.Position -= UDim2.fromOffset(0, more * (0.5 - label.AnchorPoint.Y))
		end
	end
	return label
end

-- Big title with a hard shadow and a two-colour (or rainbow) fill
function Kit.title(parent: Instance, text: string, size: number, a: Color3, b: Color3, props: { [string]: any }?, rainbowGroup: string?): TextLabel
	local shadow = Kit.text(parent, text, size, props)
	shadow.Name = "Shadow"
	shadow.TextColor3 = Theme.Ink
	shadow.Position += UDim2.fromOffset(0, math.round(size * 0.1))
	local label = Kit.text(parent, text, size, props)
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

-- A weak warm light that sweeps across every few seconds. Only for the one thing we want people to notice.
function Kit.gleam(parent: Instance, radius: number, group: string, every: number?)
	local band = make("Frame", { Name = "Gleam", Size = UDim2.fromScale(1, 1), BackgroundColor3 = Color3.fromHex("ffdca0"), ZIndex = 8 }, parent)
	Kit.corner(band, radius)
	local n = NumberSequenceKeypoint.new
	local gradient = make("UIGradient", { Rotation = 18, Offset = Vector2.new(-1, 0), Transparency = NumberSequence.new({ n(0, 1), n(0.38, 1), n(0.5, 0.68), n(0.62, 1), n(1, 1) }) }, band)
	local period = every or 3.6
	FX.loop(group, function(t)
		gradient.Offset = Vector2.new(-1 + math.clamp((t % period) / 0.9, 0, 1) * 2, 0)
	end)
end

export type ButtonOptions = {
	size: Vector2, position: UDim2?, anchor: Vector2?, color: string?, text: string?, textSize: number?, icon: string?, iconSize: number?,
	group: string?, gleam: boolean?, glow: boolean?, onClick: ((GuiButton) -> ())?,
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

-- Button: a painted metal plate on a dark base, optional glow of embers behind it
function Kit.button(parent: Instance, o: ButtonOptions): (TextButton, TextLabel?)
	local color = Theme.Buttons[o.color or "blue"]
	local group = o.group or "hud"
	-- The holder keeps the glow behind the button; move or hide the holder (button.Parent)
	local holder = make("Frame", {
		Name = o.text or o.icon or "Button", BackgroundTransparency = 1, Size = UDim2.fromOffset(o.size.X, o.size.Y),
		Position = o.position or UDim2.new(), AnchorPoint = o.anchor or Vector2.zero, ZIndex = 5,
	}, parent)
	local button = make("TextButton", { Name = "Button", Text = "", AutoButtonColor = false, Size = UDim2.fromScale(1, 1), BackgroundColor3 = color[3], ZIndex = 4 }, holder)
	Kit.corner(button, 4)
	Kit.stroke(button, 3)
	if o.glow then
		local glow = Kit.glow(holder, color[4], 26, 0.6)
		FX.loop(group, function(t)
			glow.ImageTransparency = 0.62 + 0.1 * math.sin(t * 1.7) + 0.05 * math.sin(t * 7.3) -- like embers
		end)
	end
	local face = make("Frame", { Name = "Face", Size = UDim2.new(1, -4, 1, -8), Position = UDim2.fromOffset(2, 2), BackgroundColor3 = Color3.new(1, 1, 1), ZIndex = 4 }, button)
	Kit.corner(face, 3)
	Kit.gradient(face, color[1], color[2])
	Kit.tile(face, "stud", 24, 0.25, 3, 4)
	Kit.edge(face, math.min(o.size.X, o.size.Y), 4)
	if o.gleam then
		Kit.gleam(face, 9, group)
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
	if label and (o.textSize or 14) >= 30 then -- the paint of big letters flakes off too
		Kit.tile(face, "wear", 0, 0, 3, 7).ImageColor3 = color[2]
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
	local icon = Kit.icon(button, iconName, size, UDim2.fromScale(0.5, 0.5))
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

-- Only a picture with its name below, nothing behind it
function Kit.pictureButton(parent: Instance, name: string, iconName: string, size: number, position: UDim2, onClick: () -> ()): TextButton
	local holder = make("Frame", { Name = name, BackgroundTransparency = 1, Size = UDim2.fromOffset(size, size + 26), Position = position, ZIndex = 3 }, parent)
	local button = make("TextButton", { Name = "Button", Text = "", BackgroundTransparency = 1, Size = UDim2.fromScale(1, 1), ZIndex = 3 }, holder)
	local icon = Kit.icon(button, iconName, size, UDim2.new(0.5, 0, 0, size / 2))
	Kit.text(button, name, 18, { Size = UDim2.new(1, 30, 0, 26), Position = UDim2.new(0, -15, 1, -30), ZIndex = 7 })
	press(button, icon)
	button.Activated:Connect(onClick)
	return button
end

-- Menu plate: an old sign, screwed on a little crooked. A wide one has its name next to the picture.
local plates = 0
function Kit.menuButton(parent: Instance, name: string, iconName: string, a: Color3, b: Color3, position: UDim2, onClick: () -> (), wide: number?): TextButton
	plates += 1
	local w, h = wide or 112, if wide then 88 else 112
	local holder = make("Frame", { Name = name, BackgroundTransparency = 1, Size = UDim2.fromOffset(w, h), Position = position, Rotation = ({ -1.6, 1.1, 0.8, -1.3, 0.6 })[(plates - 1) % 5 + 1], ZIndex = 3 }, parent)
	local button = make("TextButton", { Name = "Button", Text = "", AutoButtonColor = false, Size = UDim2.fromScale(1, 1), BackgroundColor3 = Theme.Ink, ZIndex = 3 }, holder)
	Kit.corner(button, 4)
	local face = make("Frame", { Name = "Face", Size = UDim2.new(1, -4, 1, -7), Position = UDim2.fromOffset(2, 2), BackgroundColor3 = Color3.new(1, 1, 1), ZIndex = 3 }, button)
	Kit.corner(face, 3)
	Kit.gradient(face, wear(a), wear(b))
	Kit.tile(face, "stud", 23, 0.35, 3, 3)
	if not wide then -- the name stands on a dark strip
		make("Frame", { Name = "Strip", Size = UDim2.new(1, -8, 0, 27), Position = UDim2.new(0, 4, 1, -31), BackgroundColor3 = Theme.Ink, BackgroundTransparency = 0.3, ZIndex = 3 }, face)
	end
	Kit.edge(face, 88, 4)
	Kit.bolts(face, 15, if wide then { { 0, 11, 0.5, 0 }, { 1, -11, 0.5, 0 } } else { { 0, 12, 0, 12 }, { 1, -12, 0, 12 } }, 5)
	local icon = Kit.icon(button, iconName, if wide then 66 else 68, if wide then UDim2.new(0, 60, 0.5, -2) else UDim2.new(0.5, 0, 0, 42), nil, 6)
	if wide then
		Kit.text(button, name, 23, { Size = UDim2.new(1, -124, 1, -4), Position = UDim2.fromOffset(100, 0), ZIndex = 7 })
	else
		Kit.text(button, name, 14, { Size = UDim2.new(1, 0, 0, 26), Position = UDim2.new(0, 0, 1, -36), ZIndex = 7 })
	end
	press(button, face, icon)
	button.Activated:Connect(onClick)
	return button
end

-- Small red counter that wiggles now and then
function Kit.badge(parent: Instance, text: string): Frame
	local badge = make("Frame", { Name = "Badge", Size = UDim2.fromOffset(32, 30), AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.new(1, -5, 0, 5), BackgroundColor3 = Color3.fromHex("b03a26"), ZIndex = 9 }, parent)
	Kit.corner(badge, 9)
	Kit.stroke(badge, 3)
	Kit.edge(badge, 30, 9)
	Kit.text(badge, text, 13, { ZIndex = 10 })
	FX.loop("hud", function(t)
		local q = t % 2.6
		badge.Rotation = if q < 0.5 then math.sin(q * 25) * 13 * (1 - q * 2) else 0
	end)
	return badge
end

function Kit.panel(parent: Instance, size: UDim2, position: UDim2, radius: number, color: Color3?, texture: string?): Frame
	local frame = make("Frame", { Size = size, Position = position, BackgroundColor3 = color or Theme.Slate, ZIndex = 2 }, parent)
	Kit.corner(frame, radius)
	Kit.stroke(frame, 4)
	if texture then
		Kit.tile(frame, texture, 24, 0, radius, 2)
	end
	Kit.edge(frame, if size.Y.Scale == 0 then size.Y.Offset else 100, 2)
	return frame
end

-- Product card: a plate in an old colour with a hard shadow. Returns the card inside a fixed slot, so it can pop.
function Kit.card(parent: Instance, a: Color3, b: Color3, order: number, size: UDim2?, position: UDim2?): (Frame, Frame)
	local slot = make("Frame", { Name = "Slot", BackgroundTransparency = 1, LayoutOrder = order, Size = size or UDim2.fromScale(1, 1), Position = position or UDim2.new(), ZIndex = 3 }, parent)
	local card = make("Frame", { Name = "Card", Size = UDim2.fromScale(1, 1), AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), BackgroundTransparency = 1, ZIndex = 3 }, slot)
	local drop = make("Frame", { Name = "Drop", Size = UDim2.new(1, 4, 1, 5), Position = UDim2.fromOffset(-2, 0), BackgroundColor3 = Theme.Ink, ZIndex = 2 }, card)
	Kit.corner(drop, 15)
	local face = make("Frame", { Name = "Face", Size = UDim2.fromScale(1, 1), BackgroundColor3 = Color3.new(1, 1, 1), ZIndex = 3 }, card)
	Kit.corner(face, 12)
	Kit.gradient(face, wear(a), wear(b), 60)
	Kit.tile(face, "halftone", 18, 0.72, 12, 3)
	Kit.edge(face, 100, 3)
	return card, face
end

function Kit.rarity(parent: Instance, name: string, position: UDim2, anchor: Vector2?, group: string?): Frame
	local color = Theme.Rarity[name]
	local tag = make("Frame", { Name = "Rarity", Size = UDim2.fromOffset(#name * 9 + 20, 24), Position = position, AnchorPoint = anchor or Vector2.new(0.5, 0), BackgroundColor3 = Color3.new(1, 1, 1), ZIndex = 6 }, parent)
	Kit.corner(tag, 7)
	Kit.stroke(tag, 3)
	local gradient = Kit.gradient(tag, color[1]:Lerp(color[2], 0.3), color[2])
	if name == "Mythic" and group then
		gradient.Rotation = 0
		FX.rainbow(group, gradient)
	end
	Kit.text(tag, string.upper(name), 10, { ZIndex = 7 })
	return tag
end

function Kit.bar(parent: Instance, size: UDim2, position: UDim2, a: Color3, b: Color3, value: number, text: string?): (Frame, TextLabel?)
	local back = make("Frame", { Name = "Bar", Size = size, Position = position, BackgroundColor3 = Color3.fromHex("12120f"), ZIndex = 5 }, parent)
	Kit.corner(back, 7)
	Kit.stroke(back, 3)
	local fill = make("Frame", { Name = "Fill", Size = UDim2.fromScale(math.clamp(value, 0, 1), 1), BackgroundColor3 = Color3.new(1, 1, 1), ZIndex = 5 }, back)
	Kit.corner(fill, 7)
	Kit.gradient(fill, a, b)
	Kit.tile(back, "wear", 0, 0, 3, 6).ImageColor3 = Color3.fromHex("1c1a15") -- the glass over it is scratched
	return fill, if text then Kit.text(back, text, 12, { ZIndex = 7 }) else nil
end

return Kit
