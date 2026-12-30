--!strict
-- The six crates where you arrive. Walk up, press E: the camera goes to the crate, you see what can be inside and how likely.
-- OPEN: the crate opens in its own way (Shared/Crates, moves), a row of cards races past like in Counter-Strike and stops on your prize.
-- What you win comes from the server (OpenCrate), everything here is only the show. Numbers: Shared/Crates.luau
local Players = game:GetService("Players")
local ProximityPromptService = game:GetService("ProximityPromptService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local UI = script.Parent:WaitForChild("UI")
local Effects = require(script.Parent:WaitForChild("Effects"))
local Sounds = require(script.Parent:WaitForChild("Sounds"))
local Art = require(UI:WaitForChild("Art"))
local FX = require(UI:WaitForChild("FX"))
local Kit = require(UI:WaitForChild("Kit"))
local Models = require(UI:WaitForChild("Models"))
local State = require(UI:WaitForChild("State"))
local Theme = require(UI:WaitForChild("Theme"))
local Windows = require(UI:WaitForChild("Windows"))
local Shared = ReplicatedStorage:WaitForChild("Shared")
local Config = require(Shared:WaitForChild("Lobby"):WaitForChild("LobbyConfig"))
local Data = require(Shared:WaitForChild("Crates"))
local ModelLib = require(Shared:WaitForChild("ModelLib"))
local Skins = require(Shared:WaitForChild("Skins")) :: any
local Test = require(Shared:WaitForChild("Test"))

local player = Players.LocalPlayer
local make, hex = Kit.make, Color3.fromHex
local WHITE = Color3.new(1, 1, 1)
local Crates = {}

-- Numbers to play with
local SCALE = 1 -- of the crate models
local HOVER = 1.75 -- how high they float
local SPIN_TIME = 6.4
local STEP, CARD, TALL, WIDE = 184, 172, 168, 1130 -- cards of the reel, width of the window
local FURTHER = 46 -- cards that race past

local HALF = CFrame.Angles(0, math.pi, 0)

type Piece = { part: BasePart, rel: CFrame, move: Data.Move? }
type Flier = { part: BasePart, start: number, speed: number, radius: number, high: number, wave: number, shard: boolean }
type Box = { data: Data.Crate, base: CFrame, pieces: { Piece }, fliers: { Flier }, open: number, shake: number, light: PointLight, inside: { any }, lit: boolean, tag: BillboardGui, price: TextLabel, icon: ImageLabel, at: Vector3 }
local boxes: { Box } = {}
local current: Box? = nil
local folder: Folder
local busy = false

local function free(crate: Data.Crate): boolean
	return crate.wait ~= nil or Test.On
end
local function waiting(crate: Data.Crate): number
	return if crate.wait then math.max(0, ((player:GetAttribute("FreeCrate") or 0) :: number) - workspace:GetServerTimeNow()) else 0
end
local function owned(crate: Data.Crate): boolean -- bought in the shop, not opened yet
	return State.crates(crate.id) > 0
end
local function priceOf(crate: Data.Crate): string
	local left = waiting(crate)
	if left > 0 then
		return string.format("FREE IN %d:%02d", left // 60, left % 60)
	end
	return if free(crate) then "FREE" else Windows.commas((crate.gems or crate.coins) :: number)
end

-- The screen ---------------------------------------------------------------------------------------------
local gui = make("ScreenGui", { Name = "CrateScreen", ResetOnSpawn = false, ZIndexBehavior = Enum.ZIndexBehavior.Sibling, DisplayOrder = 6, Enabled = false }, player:WaitForChild("PlayerGui")) :: ScreenGui
local shade = make("Frame", { Name = "Shade", Size = UDim2.fromScale(1, 1), BackgroundColor3 = hex("0b0d1c"), BorderSizePixel = 0, ZIndex = 1 }, gui)
make("UIGradient", { Rotation = 90, Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.45), NumberSequenceKeypoint.new(0.2, 1), NumberSequenceKeypoint.new(0.45, 1), NumberSequenceKeypoint.new(0.7, 0.25), NumberSequenceKeypoint.new(1, 0.1) }) }, shade)
local dim = make("Frame", { Name = "Dim", Size = UDim2.fromScale(1, 1), BackgroundColor3 = hex("0b0d1c"), BackgroundTransparency = 1, BorderSizePixel = 0, ZIndex = 1 }, gui) :: Frame

local head = Kit.area(gui, "Head", Vector2.new(0.5, 0), Vector2.new(0, 18), Vector2.new(700, 100))
local title = Kit.title(head, "", 34, WHITE, WHITE, { Size = UDim2.new(1, 0, 0, 54) })
local titleTint = title:FindFirstChildOfClass("UIGradient") :: UIGradient
local under = Kit.text(head, "ONE OF THESE IS INSIDE", 13, { Size = UDim2.new(1, 0, 0, 24), Position = UDim2.fromOffset(0, 62), TextColor3 = hex("dfe6ff") })

-- the reel
local reel = Kit.area(gui, "Reel", Vector2.new(0.5, 1), Vector2.new(0, -160), Vector2.new(WIDE, TALL + 32))
local back = Kit.panel(reel, UDim2.fromScale(1, 1), UDim2.new(), 16, hex("171a2a"))
local glow = Kit.glow(reel, WHITE, 26, 0.45)
local window = make("Frame", { Name = "Window", BackgroundTransparency = 1, Position = UDim2.fromOffset(8, 6), Size = UDim2.new(1, -16, 1, -12), ClipsDescendants = true, ZIndex = 4 }, back) :: Frame
local strip = make("Frame", { Name = "Strip", BackgroundTransparency = 1, Size = UDim2.fromScale(1, 1), ZIndex = 4 }, window) :: Frame
for side = 0, 1 do -- darker towards the edges
	local edge = make("Frame", { Size = UDim2.new(0, 190, 1, 0), Position = UDim2.fromScale(side, 0), AnchorPoint = Vector2.new(side, 0), BackgroundColor3 = hex("171a2a"), BorderSizePixel = 0, ZIndex = 20 }, window)
	make("UIGradient", { Transparency = if side == 0 then NumberSequence.new(0, 1) else NumberSequence.new(1, 0) }, edge)
end
local needle = make("Frame", { Name = "Needle", AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.new(0, 6, 1, 14), BackgroundColor3 = Theme.Yellow, ZIndex = 22 }, reel) :: Frame
Kit.corner(needle, 3)
Kit.stroke(needle, 3)
for side = 0, 1 do
	local tip = make("Frame", { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, side), Size = UDim2.fromOffset(22, 22), Rotation = 45, BackgroundColor3 = Theme.Yellow, ZIndex = 23 }, needle)
	Kit.corner(tip, 4)
	Kit.stroke(tip, 3)
end

-- chances
local odds = Kit.area(gui, "Odds", Vector2.new(0.5, 1), Vector2.new(0, -112), Vector2.new(1000, 36))
make("UIListLayout", { FillDirection = Enum.FillDirection.Horizontal, HorizontalAlignment = Enum.HorizontalAlignment.Center, VerticalAlignment = Enum.VerticalAlignment.Center, Padding = UDim.new(0, 14), SortOrder = Enum.SortOrder.LayoutOrder }, odds)

-- buttons
local bar = Kit.area(gui, "Buttons", Vector2.new(0.5, 1), Vector2.new(0, -26), Vector2.new(620, 72))

-- the prize
local prize = Kit.area(gui, "Prize", Vector2.new(0.5, 0.5), Vector2.new(0, -40), Vector2.new(720, 460))
local rays = make("ImageLabel", { Name = "Rays", BackgroundTransparency = 1, AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.42), Size = UDim2.fromOffset(640, 640), ZIndex = 1 }, prize) :: ImageLabel
local halo = make("ImageLabel", { Name = "Halo", BackgroundTransparency = 1, AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.42), Size = UDim2.fromOffset(620, 460), ZIndex = 1, ImageTransparency = 0.35 }, prize) :: ImageLabel
halo.Image = "rbxassetid://" .. string.format("%d", Effects.Textures.glow[1])
local prizeModel = make("Frame", { Name = "Model", BackgroundTransparency = 1, Size = UDim2.new(1, 0, 0, 340), ZIndex = 3 }, prize) :: Frame
local prizeScale = FX.scaleOf(prizeModel)
local prizeName = Kit.title(prize, "", 34, WHITE, WHITE, { Size = UDim2.new(1, 0, 0, 50), Position = UDim2.fromOffset(0, 346) })
local prizeTint = prizeName:FindFirstChildOfClass("UIGradient") :: UIGradient
local prizeTag = make("Frame", { Name = "Tag", BackgroundTransparency = 1, Size = UDim2.new(1, 0, 0, 30), Position = UDim2.fromOffset(0, 402), ZIndex = 5 }, prize) :: Frame
local prizeNote = Kit.text(prize, "", 14, { Size = UDim2.new(1, 0, 0, 26), Position = UDim2.fromOffset(0, 436), TextColor3 = hex("a6ff8a") })
prize.Visible = false

-- One picture per thing, made once, then copied. The cards that leave the window give their picture back.
local KINDS = { Rifles = "RIFLE", Bullets = "BULLET", Players = "OUTFIT", Auras = "AURA", Coins = "COINS" } :: { [string]: string }
local YAW = { Rifles = -14, Bullets = -25, Players = 200, Auras = 200 } :: { [string]: number }
local masters: { [string]: Frame }, spare = {}, {} :: { [string]: { Frame } }
local function picture(item: any): Frame
	local key = item.kind .. item.id
	local list = spare[key]
	if list and #list > 0 then
		return table.remove(list) :: Frame
	end
	local master = masters[key]
	if not master then
		master = make("Frame", { Name = "Picture", BackgroundTransparency = 1, Size = UDim2.new(1, 0, 0, 104), Position = UDim2.fromOffset(0, 10), ZIndex = 5 }) :: Frame
		if item.kind == "Coins" then
			local c = item.coins
			for n = 1, if c >= 5000 then 3 elseif c >= 1000 then 2 else 1 do -- more coins, more pictures
				Kit.icon(master, "coin", 84 - n * 4, UDim2.new(0.5, ({ 0, -38, 38 })[n], 0.5, if n == 1 then 0 else 6), nil, 6 - math.min(n, 2))
			end
			masters[key] = master
			return master:Clone()
		end
		if item.kind == "Auras" then
			local c = Skins.Auras[item.id]
			for n, texture in { "hit", "glow" } do
				make("ImageLabel", { BackgroundTransparency = 1, AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromOffset(150, 150), Image = "rbxassetid://" .. string.format("%d", Effects.Textures[texture][1]), ImageColor3 = c[2], ImageTransparency = 0.1 + n * 0.1, ZIndex = 4 }, master)
			end
		end
		Models.show(master, Models.of(item.kind, item.id), UDim2.fromOffset(164, 100), UDim2.fromScale(0.5, 0.5), "crate", 0, YAW[item.kind])
		masters[key] = master
	end
	local copy = master:Clone()
	if item.kind == "Coins" then
		return copy
	end
	local view = copy:FindFirstChild("Model") :: ViewportFrame
	local first = master:FindFirstChild("Model") :: ViewportFrame
	local camera = Instance.new("Camera") -- a copied frame loses its camera
	camera.FieldOfView = (first.CurrentCamera :: Camera).FieldOfView
	camera.CFrame = (first.CurrentCamera :: Camera).CFrame
	camera.Parent = view
	view.CurrentCamera = camera
	return copy
end

type Card = { slot: Frame, face: Frame, tint: UIGradient, name: TextLabel, kind: TextLabel, index: number, key: string?, picture: Frame? }
local cards: { Card } = {}
for i = 1, math.ceil(WIDE / STEP) + 2 do
	local slot = make("Frame", { Name = "Card", BackgroundTransparency = 1, Size = UDim2.fromOffset(CARD, TALL), ZIndex = 5 }, strip) :: Frame
	local face = make("Frame", { Name = "Face", Size = UDim2.fromScale(1, 1), AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), BackgroundColor3 = WHITE, ZIndex = 5 }, slot) :: Frame
	Kit.corner(face, 12)
	Kit.stroke(face, 4)
	local tint = Kit.gradient(face, WHITE, WHITE)
	Kit.tile(face, "halftone", 18, 0.75, 12, 5)
	Kit.rim(face, 12, 3, WHITE, nil, 5)
	local name = Kit.text(face, "", 11, { Size = UDim2.new(1, 0, 0, 20), Position = UDim2.new(0, 0, 1, -50) })
	local kind = Kit.text(face, "", 9, { Size = UDim2.new(1, 0, 0, 16), Position = UDim2.new(0, 0, 1, -26), TextColor3 = hex("eef1ff") })
	cards[i] = { slot = slot, face = face, tint = tint, name = name, kind = kind, index = 0, key = nil, picture = nil }
end
local function put(card: Card, index: number, item: any)
	if card.picture and card.key then
		card.picture.Parent = nil
		spare[card.key] = spare[card.key] or {}
		table.insert(spare[card.key], card.picture)
	end
	card.index = index
	local color = Theme.Rarity[item.rarity]
	card.tint.Color = ColorSequence.new(Kit.deep(color[2], 0.62), Kit.deep(color[2], 0.42));
	((card.face:FindFirstChild("Rim") :: Frame):FindFirstChildOfClass("UIStroke") :: UIStroke).Color = Kit.glint(color[1])
	card.name.Text, card.kind.Text = item.name, KINDS[item.kind]
	card.key = item.kind .. item.id
	local image = picture(item)
	image.Parent = card.face
	card.picture = image
	card.slot.Position = UDim2.fromOffset((index - 1) * STEP + (STEP - CARD) // 2, 10)
end

local pool: { any } = {}
local special: { [number]: any } = {} -- what the server and chance put there, by number of the card
local function itemAt(i: number): any
	return special[i] or pool[(i - 1) % #pool + 1]
end
local offset, passed = 0, 0
local function layout()
	strip.Position = UDim2.fromOffset(-offset, 0)
	local from = math.floor(offset / STEP) + 1
	for i = from, from + #cards - 1 do
		local card = cards[(i - 1) % #cards + 1]
		if card.index ~= i then
			put(card, i, itemAt(i))
		end
	end
end
local MIDDLE = (WIDE - 16) / 2
local function under_(): number -- the card at the needle
	return math.floor((offset + MIDDLE) / STEP) + 1
end

-- Opening and closing the screen ---------------------------------------------------------------------------
local mode = "closed" -- look, spin, prize
local hidden: { [Instance]: any } = {}
local before = CFrame.identity
local came = 0

local function seat(box: Box): CFrame
	local tier = box.data.tier -- the two that float apart need more room
	local far, high = if tier == 5 then 1.38 elseif tier == 3 then 1.2 else 1.1, if tier == 5 then 0.9 elseif tier == 3 then 0.6 else 0.3
	local eye = box.base * CFrame.new(0, high + 6.6 * far, -14.5 * far)
	return CFrame.lookAt(eye.Position, (box.base * CFrame.new(0, high, 0)).Position)
end
local function body(on: boolean) -- nobody stands in the picture
	if on then
		for _, other in Players:GetPlayers() do
			for _, d in if other.Character then other.Character:GetDescendants() else {} do
				if d:IsA("ParticleEmitter") or d:IsA("Beam") or d:IsA("Trail") or d:IsA("PointLight") then
					hidden[d] = (d :: any).Enabled;
					(d :: any).Enabled = false
				end
			end
		end
	else
		for d, was in hidden do
			(d :: any).Enabled = was
		end
		table.clear(hidden)
		for _, other in Players:GetPlayers() do
			for _, d in if other.Character then other.Character:GetDescendants() else {} do
				if d:IsA("BasePart") then
					d.LocalTransparencyModifier = 0
				end
			end
		end
	end
end
local function root(): BasePart?
	return if player.Character then player.Character:FindFirstChild("HumanoidRootPart") :: BasePart? else nil
end

local from: string? = nil -- the window it was opened from
local function close()
	if mode == "closed" then
		return
	end
	mode = "closed"
	RunService:UnbindFromRenderStep("CrateCamera")
	workspace.CurrentCamera.CameraType = Enum.CameraType.Custom
	workspace.CurrentCamera.CFrame = before
	gui.Enabled = false
	FX.setActive("crate", false)
	local hud = (player:WaitForChild("PlayerGui")):FindFirstChild("Hud") :: ScreenGui?
	if hud then
		hud.Enabled = true
	end
	ProximityPromptService.Enabled = true
	player:SetAttribute("Crate", nil)
	body(false)
	local r = root()
	if r then
		r.Anchored = false
	end
	if current then
		current.tag.Enabled = true
	end
	current = nil
	if from then -- opened from the shop or the collection: back to it
		local window = from
		from = nil
		task.delay(0.1, Windows.open, window, if window == "Collection" then "Crates" else nil)
	end
end

local buttons: { GuiObject } = {}
local function clearButtons()
	for _, b in buttons do
		b:Destroy()
	end
	table.clear(buttons)
end
local function button(x: number, width: number, color: string, text: string, icon: string?, gleam: boolean?, act: (GuiButton) -> ())
	local b = Kit.button(bar, { size = Vector2.new(width, 66), position = UDim2.new(0.5, x, 0, 0), anchor = Vector2.new(0.5, 0), color = color, text = text, textSize = 19, icon = icon, iconSize = 42, group = "crate", gleam = gleam, onClick = act })
	table.insert(buttons, b.Parent :: GuiObject)
end

local spin: (Box) -> ()
local function look(box: Box) -- what is inside, before you open it
	mode = "look"
	prize.Visible, dim.BackgroundTransparency = false, 1
	reel.Visible, odds.Visible, head.Visible = true, true, true
	for _, card in cards do
		card.index = 0
		FX.scaleOf(card.face).Scale = 1
	end
	table.clear(special)
	offset = 0
	pool = Data.pool(box.data)
	layout()
	local data = box.data
	local c = Theme.Rarity[data.rarity]
	title.Text = data.name
	titleTint.Color = ColorSequence.new(WHITE, c[1])
	glow.ImageColor3 = data.color
	for _, d in odds:GetChildren() do
		if d:IsA("Frame") then
			d:Destroy()
		end
	end
	for i, chance in data.chances do
		local width = #chance[1] * 9 + 20 + 58
		local cell = make("Frame", { Name = "Chance", BackgroundTransparency = 1, Size = UDim2.fromOffset(width, 30), LayoutOrder = i, ZIndex = 5 }, odds)
		Kit.rarity(cell, chance[1], UDim2.fromOffset(0, 3), Vector2.zero, "crate")
		Kit.text(cell, chance[2] .. "%", 13, { Size = UDim2.fromOffset(54, 30), Position = UDim2.new(1, -52, 0, -1), TextXAlignment = Enum.TextXAlignment.Left })
	end
	clearButtons()
	local price = priceOf(data)
	button(-76, 330, "green", if owned(data) then "OPEN  (x" .. State.crates(data.id) .. ")" elseif waiting(data) > 0 then price else "OPEN  " .. price, if free(data) or owned(data) then "chest" elseif data.gems then "gem" else "coin", true, function(b)
		if busy then
			return
		elseif not owned(data) and waiting(data) > 0 then
			FX.shake(b.Parent :: GuiObject)
			under.Text = priceOf(data)
			Sounds.play("no")
			return
		elseif not owned(data) and not free(data) and (if data.gems then State.Gems < data.gems else State.Coins < (data.coins or 0)) then
			FX.shake(b.Parent :: GuiObject)
			under.Text = if data.gems then "NOT ENOUGH GEMS" else "NOT ENOUGH COINS"
			Sounds.play("no")
			return
		end
		spin(box)
	end)
	button(178, 140, "red", "BACK", nil, nil, function()
		if not busy then
			close()
		end
	end)
	under.Text = "ONE OF THESE IS INSIDE"
end

local function open(box: Box)
	local r = root()
	if mode ~= "closed" or not r or player:GetAttribute("Map") then
		return
	end
	Windows.close()
	current = box
	before = workspace.CurrentCamera.CFrame
	came = if (before.Position - box.at).Magnitude > 70 then 0 else os.clock() -- far away: no flight across the whole lobby
	r.Anchored = true
	player:SetAttribute("Crate", box.data.id)
	ProximityPromptService.Enabled = false
	local hud = (player:WaitForChild("PlayerGui")):FindFirstChild("Hud") :: ScreenGui?
	if hud then
		hud.Enabled = false
	end
	box.tag.Enabled = false
	body(true)
	FX.setActive("crate", true)
	look(box)
	gui.Enabled = true
	for i, frame in { head, reel, odds, bar } do -- slides in from below
		local home = UDim2.new(frame.AnchorPoint.X, 0, frame.AnchorPoint.Y, ({ 18, -160, -112, -26 })[i])
		frame.Position = home + UDim2.fromOffset(0, if i == 1 then -160 else 420)
		FX.tween(frame, 0.45, { Position = home }, Enum.EasingStyle.Back, Enum.EasingDirection.Out, i * 0.04)
	end
	workspace.CurrentCamera.CameraType = Enum.CameraType.Scriptable
	RunService:BindToRenderStep("CrateCamera", Enum.RenderPriority.Last.Value, function(dt)
		if player:GetAttribute("Map") or not root() then -- the match starts or you are gone
			close()
			return
		end
		for _, other in Players:GetPlayers() do
			for _, d in if other.Character then other.Character:GetDescendants() else {} do
				if d:IsA("BasePart") then
					d.LocalTransparencyModifier = 1
				end
			end
		end
		local q = math.min((os.clock() - came) / 0.7, 1)
		q = q * q * (3 - 2 * q)
		local s = box.shake
		local wild = CFrame.new((math.random() - 0.5) * s * 0.12, (math.random() - 0.5) * s * 0.12, 0)
		workspace.CurrentCamera.CFrame = before:Lerp(seat(box) * CFrame.new(0, 0, -box.open * 1.2) * wild, q)
		if mode == "look" then -- the row drifts past slowly
			offset += dt * 46
			layout()
		end
	end)
end

-- Yours now. Twice the same: coins instead. Returns whether you had it before.
local function give(item: any): boolean
	if item.coins then
		State.add(item.coins, nil)
		return false
	end
	local has = State.has(item)
	if has then
		State.add(Data.Refund[item.rarity], nil)
	else
		State.Owned[item.kind .. item.id] = true
		State.fire()
	end
	return has
end

local function reveal(box: Box, item: any)
	mode = "prize"
	local c = Theme.Rarity[item.rarity]
	local tier = ({ Common = 0, Uncommon = 0, Rare = 1, Epic = 2, Legendary = 3, Mythic = 4, Coins = if item.coins and item.coins >= 5000 then 2 else 1 } :: { [string]: number })[item.rarity]
	local top = box.at + Vector3.new(0, 2, 0)
	Effects.cheer(top, c[1])
	if tier >= 2 then
		Effects.hit(top, if tier == 2 then "abyss" elseif tier == 3 then "royal" else "drake")
		task.delay(0.25, Effects.cheer, top + Vector3.new(0, 1, 0), c[2])
	end
	Sounds.play(if tier >= 3 then "win_big" elseif tier >= 1 then "win" else "ding")
	if tier >= 3 then
		Sounds.play("boom")
	end
	local has, back_ = give(item), Data.Refund[item.rarity]
	reel.Visible, odds.Visible, head.Visible = false, false, false
	FX.tween(dim, 0.3, { BackgroundTransparency = 0.35 })
	prizeModel:ClearAllChildren()
	prizeScale = Instance.new("UIScale")
	prizeScale.Scale = 0
	prizeScale.Parent = prizeModel
	if item.kind == "Auras" then
		Models.aura(prizeModel, item.id, UDim2.fromOffset(300, 300), UDim2.fromScale(0.5, 0.5), "crate")
	end
	if item.coins then
		for n, x in { 0, -118, 118 } do
			local coin = Kit.icon(prizeModel, "coin", if n == 1 then 230 else 150, UDim2.new(0.5, x, 0.5, if n == 1 then 0 else 48), nil, if n == 1 then 6 else 5)
			FX.loop("crate", function(now)
				coin.Rotation = math.sin(now * 2 + n) * 7
			end)
		end
	else
		Models.show(prizeModel, Models.of(item.kind, item.id), UDim2.fromOffset(560, 320), UDim2.fromScale(0.5, 0.5), "crate", 40, YAW[item.kind])
	end
	FX.tween(prizeScale, 0.5, { Scale = 1 }, Enum.EasingStyle.Back)
	Art.texture(rays, "rays")
	rays.ImageColor3, halo.ImageColor3 = c[1], c[2]
	rays.ImageTransparency = 0.72 - tier * 0.07
	prizeName.Text = if item.coins then "+" .. item.name .. " COINS" else item.name
	prizeTint.Color = ColorSequence.new(WHITE, c[1])
	prizeTag:ClearAllChildren()
	Kit.rarity(prizeTag, item.rarity, UDim2.fromScale(0.5, 0), nil, "crate")
	prizeNote.Text = if item.coins then "ADDED TO YOUR COINS" elseif has then "YOU HAVE IT ALREADY   +" .. Windows.commas(back_) .. " COINS" else "NEW " .. KINDS[item.kind]
	prize.Visible = true
	clearButtons()
	if not item.coins then
		button(-206, 190, "blue", "EQUIP", "check", nil, function(b)
		State.Equipped[item.kind] = item.id
		State.fire()
		prizeNote.Text = "EQUIPPED"
		FX.bump(b.Parent :: GuiObject)
		Sounds.play("pick")
		end)
	end
	button(6, 210, "green", "AGAIN", "chest", true, function()
		if not busy then
			look(box)
		end
	end)
	button(206, 170, "red", "BACK", nil, nil, function()
		close()
	end)
end

function spin(box: Box)
	busy = true
	local data = box.data
	local remote = ReplicatedStorage:WaitForChild("OpenCrate") :: RemoteFunction
	local ok, item, why = pcall(remote.InvokeServer, remote, data.id)
	if not ok or not item then
		busy = false
		under.Text = if why == "wait" then priceOf(data) elseif why == "region" then "NOT AVAILABLE IN YOUR COUNTRY" else "ONE MOMENT"
		Sounds.play("no")
		return
	end
	if owned(data) then
		State.addCrate(data.id, -1)
	elseif not free(data) then
		State.add(if data.gems then nil else -(data.coins or 0), if data.gems then -data.gems else nil)
	end
	if mode ~= "look" then -- the match has started in the meantime: the prize is yours all the same
		busy = false
		give(item)
		Windows.toast(if item.coins then "+" .. item.name else item.name, if item.coins then "coin" else "chest", hex("1d6b2a"))
		return
	end
	mode = "spin"
	clearButtons()
	under.Text = "GOOD LUCK"
	-- what comes behind the cards you see: real chances, and the prize far behind
	local random = Random.new()
	local target = under_() + FURTHER
	for i = math.floor(offset / STEP) + #cards + 1, target + #cards do
		special[i] = Data.roll(data, random)
	end
	special[target] = item

	-- the crate shakes, the lid jumps open, light comes out
	Sounds.play("latch")
	local start = os.clock()
	while os.clock() - start < 0.9 do
		box.shake = ((os.clock() - start) / 0.9) ^ 2
		RunService.RenderStepped:Wait()
	end
	-- "bdshhh": a deep hit, a burst, air that rushes out. The better the crate, the more comes on top
	Sounds.play(if data.tier >= 3 then "open_big" else "open_hit")
	Sounds.play("open_burst")
	Sounds.play("open_air")
	if data.tier >= 2 then
		task.delay(0.12, Sounds.play, "open_shine")
	end
	local top = box.at + Vector3.new(0, 1.4, 0)
	Effects.cheer(top, data.glow)
	if data.tier >= 2 then
		Effects.hit(top, ({ "twister", "abyss", "royal", "drake" })[data.tier - 1])
	end
	task.spawn(function()
		local from = os.clock()
		while mode == "spin" do
			local q = math.min((os.clock() - from) / 0.55, 1)
			local p = q - 1
			box.open = if q >= 1 then 1 else 1 + 2.7 * p * p * p + 1.7 * p * p -- a little too far and back
			box.shake = 0.4 * (1 - q)
			if q >= 1 then
				break
			end
			RunService.RenderStepped:Wait()
		end
		box.shake = 0
	end)

	-- the race
	local from = offset
	local to = (target - 0.5) * STEP - MIDDLE + (math.random() - 0.5) * CARD * 0.84
	passed = under_()
	local lastTick = 0
	start = os.clock()
	while mode == "spin" do
		local q = math.min((os.clock() - start) / SPIN_TIME, 1)
		local w = math.min(q / 0.08, 1) -- starts softly
		offset = from + (to - from) * (1 - (1 - q) ^ 4.2) * (0.35 + 0.65 * w * w * (3 - 2 * w))
		layout()
		local now = under_()
		if now ~= passed then
			passed = now
			if os.clock() - lastTick > 0.035 then
				lastTick = os.clock()
				Sounds.play("tick")
				needle.Rotation = -5
				FX.tween(needle, 0.12, { Rotation = 0 })
			end
		end
		if q >= 1 then
			break
		end
		RunService.RenderStepped:Wait()
	end
	if mode ~= "spin" then -- left in the middle: the prize is yours all the same
		busy = false
		give(item)
		Windows.toast(if item.coins then "+" .. item.name else item.name, if item.coins then "coin" else "chest", hex("1d6b2a"))
		return
	end
	for _, card in cards do -- the winner jumps forward
		if card.index == target then
			FX.tween(FX.scaleOf(card.face), 0.35, { Scale = 1.1 }, Enum.EasingStyle.Back)
		else
			FX.tween(FX.scaleOf(card.face), 0.3, { Scale = 0.86 })
		end
	end
	glow.ImageColor3 = Theme.Rarity[item.rarity][1]
	Sounds.play("found")
	task.wait(0.75)
	busy = false
	if mode == "spin" then
		reveal(box, item)
	end
end

-- The crates in the world ------------------------------------------------------------------------------------
type Tools = { folder: Folder, tags: Folder, anchor: (Vector3) -> Part, tag: (BasePart, number, number, number, number) -> Frame, prompt: (BasePart, string, string, number, number, () -> ()) -> ProximityPrompt, watch: (Instance, Vector3, number) -> (), rays: (BasePart, number, Color3, number) -> () }
-- Something small that flies round a crate and leaves a line of light
local function comet(t: Tools, at: Vector3, color: Color3, wide: number, life: number): Part
	local part = t.anchor(at)
	part.Size = Vector3.one * 0.2
	local a, b = Instance.new("Attachment"), Instance.new("Attachment")
	a.Position, b.Position = Vector3.new(0, wide, 0), Vector3.new(0, -wide, 0)
	a.Parent, b.Parent = part, part
	local trail = Instance.new("Trail")
	trail.Attachment0, trail.Attachment1 = a, b
	trail.FaceCamera, trail.Lifetime, trail.LightEmission, trail.LightInfluence, trail.Brightness = true, life, 0.8, 0, 1.6
	trail.Color = ColorSequence.new(color:Lerp(WHITE, 0.55), color)
	trail.Transparency = NumberSequence.new(0.1, 1)
	trail.WidthScale = NumberSequence.new(1, 0.1)
	trail.Parent = part
	Effects.emitter(part, "glow", { Enabled = true, Rate = 14, LockedToPart = true, Color = ColorSequence.new(color:Lerp(WHITE, 0.5), color), LightEmission = 1, Lifetime = NumberRange.new(0.3), Speed = NumberRange.new(0), Size = NumberSequence.new(wide * 7), Transparency = Effects.fade(0.45, 0.5) })
	Effects.emitter(part, "star", { Enabled = true, Rate = 5, Color = ColorSequence.new(color), Lifetime = NumberRange.new(0.5, 0.9), Speed = NumberRange.new(0.2, 0.8), SpreadAngle = Vector2.new(180, 180), Size = NumberSequence.new(0.35, 0), Transparency = NumberSequence.new(0.1, 0.8) })
	t.watch(part, at, 90)
	return part
end

-- What comes out while it is open, different for every rarity. Only on then.
local function inside(part: BasePart, data: Data.Crate): { any }
	local c, hot = data.glow, data.glow:Lerp(WHITE, 0.6)
	local two = ColorSequence.new(hot, c)
	local list: { any } = {
		Effects.emitter(part, "glow", { Enabled = true, Rate = 9, LockedToPart = true, Color = two, LightEmission = 1, Lifetime = NumberRange.new(0.5), Speed = NumberRange.new(0.1), Size = NumberSequence.new(5), Transparency = Effects.fade(0.66, 0.85) }),
		Effects.emitter(part, "star", { Enabled = true, Rate = 16 + data.tier * 8, Color = two, LightEmission = 1, Lifetime = NumberRange.new(0.9, 1.6), Speed = NumberRange.new(4, 9), Drag = 2, SpreadAngle = Vector2.new(26, 26), RotSpeed = NumberRange.new(-120, 120), Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0), NumberSequenceKeypoint.new(0.2, 0.7), NumberSequenceKeypoint.new(1, 0) }), Transparency = NumberSequence.new(0.1, 0.5) }),
	}
	if data.tier <= 1 or data.tier == 3 then -- mist: white, green, purple
		table.insert(list, Effects.emitter(part, "smoke", { Enabled = true, Rate = 12, Color = two, LightEmission = 0.5, Lifetime = NumberRange.new(1.4, 2.2), Speed = NumberRange.new(1.5, 3), Drag = 0.6, SpreadAngle = Vector2.new(16, 16), RotSpeed = NumberRange.new(-40, 40), Size = NumberSequence.new(1.4, 3.6), Transparency = Effects.fade(if data.tier == 1 then 0.4 else 0.65) }))
	end
	if data.tier >= 4 then -- fire and rays
		table.insert(list, Effects.emitter(part, "lick", { Enabled = true, Rate = 14, Color = two, LightEmission = 0.9, Lifetime = NumberRange.new(0.4, 0.7), Speed = NumberRange.new(1, 3), Acceleration = Vector3.new(0, 6, 0), SpreadAngle = Vector2.new(20, 20), Rotation = NumberRange.new(-30, 30), Size = NumberSequence.new(1.6, 2.4), Transparency = Effects.fade(0.3) }))
		table.insert(list, Effects.emitter(part, "hit", { Enabled = true, Rate = 3, LockedToPart = true, Color = two, LightEmission = 0.9, Lifetime = NumberRange.new(0.9), Speed = NumberRange.new(0.05), RotSpeed = NumberRange.new(30, 50), Size = NumberSequence.new(4.5, 7), Transparency = Effects.fade(0.65) }))
	end
	for _, e in list do
		e.Enabled = false
	end
	return list
end

-- Surface of every kind of piece: the end of its name says what it is
local function dress(part: BasePart, name: string, data: Data.Crate): string
	local group, kind = string.match(name, "^(%u%l+%u?)(.*)$")
	for _, k in { "Metal", "Glow", "Gem", "Pearl", "Stone" } do
		local g = string.match(name, "^(.-)" .. k .. "$")
		if g then
			group, kind = g, k
		end
	end
	if kind == "Glow" then
		part.Material = Enum.Material.Neon
		part.Color = data.glow:Lerp(Color3.new(), 0.12)
		part.CastShadow = false
	elseif kind == "Gem" then -- colours inside, glows softly
		part.Material = Enum.Material.Neon
		part.Color = Color3.new(0.86, 0.86, 0.86)
		part.CastShadow = false
	elseif kind == "Metal" then
		part.Material = Enum.Material.SmoothPlastic
		part.Reflectance = 0.04
		ModelLib.coat(part, "ArcGrime") -- scratched and dirty
	elseif kind == "Pearl" then
		part.Material = Enum.Material.SmoothPlastic
		part.Reflectance = 0.16
	else
		part.Reflectance = if data.tier == 4 then 0.05 else 0
		ModelLib.coat(part, if data.tier == 0 then "ArcWood" else "ArcGrime")
	end
	return group :: string
end

function Crates.start(t: Tools)
	folder = t.folder
	for i, data in Data.List do
		local base = Config.Crates[i]
		local at = base * CFrame.new(0, HOVER, 0)
		local model = ModelLib.prop(data.model, at, {}, folder, SCALE)
		model.Name = data.name
		local pieces: { Piece }, fliers: { Flier } = {}, {}
		local top = 0 -- highest point of the crate, seen from its floor
		for _, part in model:GetChildren() do
			if not part:IsA("BasePart") then
				continue
			end
			local c, s = part.CFrame, part.Size
			top = math.max(top, c.Y - base.Y + (math.abs(c.RightVector.Y) * s.X + math.abs(c.UpVector.Y) * s.Y + math.abs(c.LookVector.Y) * s.Z) / 2)
			local group = dress(part, string.match(part.Name, "_(.+)$") :: string, data)
			if group == "Shard" then -- crystals that fly round it
				for n = 1, data.shards do
					local shard = if n == 1 then part else part:Clone()
					shard.Size = part.Size * (if n % 2 == 0 then 0.75 else 1)
					shard.Parent = model
					table.insert(fliers, { part = shard, start = n / data.shards * 6.28, speed = 0.5, radius = if data.tier == 5 then 5.2 + n % 3 * 0.4 else 4.2, high = 3 + (n % 3 - 1) * 1.6, wave = 0.3, shard = true })
				end
			else
				table.insert(pieces, { part = part, rel = HALF:Inverse() * at:ToObjectSpace(part.CFrame), move = data.moves[group] })
			end
		end
		local color = Theme.Rarity[data.rarity][1]
		-- light from below and sparkles
		local light = t.anchor(base.Position)
		light.CFrame = base * CFrame.new(0, 1.05, 0)
		light.Size = Vector3.new(6.4, 0.2, 6.4)
		Effects.table(light, data.color, math.min(data.tier, 4), 0.5)
		t.watch(light, base.Position, 90)
		local around = t.anchor(at.Position)
		around.CFrame = at * CFrame.new(0, 2.6 * SCALE, 0)
		around.Size = Vector3.new(6.4, 4.4, 4.8)
		Effects.idle(around, color, 4 + data.tier * 2.5)
		if data.tier == 1 then -- green mist
			Effects.emitter(around, "smoke", { Enabled = true, Rate = 3.5, Color = ColorSequence.new(data.glow, data.color), LightEmission = 0.35, Lifetime = NumberRange.new(2, 3), Speed = NumberRange.new(0.4, 1), RotSpeed = NumberRange.new(-25, 25), Size = NumberSequence.new(1, 2.6), Transparency = Effects.fade(0.72) })
		elseif data.tier == 2 or data.tier == 5 then -- lightning over it
			Effects.lightning(around, { WHITE, data.glow }, if data.tier == 2 then 4 else 3, function()
				local a, turn = math.random() * 6.28, (0.5 + math.random()) * (if math.random() > 0.5 then 1 else -1)
				local high = (math.random() - 0.5) * 3
				return function(q)
					local w = a + turn * q
					return Vector3.new(math.cos(w) * 3.9, high + (q - 0.5) * 1.6, math.sin(w) * 2.6)
				end
			end, 0.4, 0.06, 0.6)
		elseif data.tier == 4 then -- fire at both hinges
			for side = -1, 1, 2 do
				local fire = t.anchor(base.Position)
				fire.CFrame = at * CFrame.new(side * 3.5 * SCALE, 3.1 * SCALE, 0)
				fire.Size = Vector3.new(0.8, 0.8, 1)
				Effects.flames(fire, { hex("fff3c0"), hex("ffa21e"), hex("e0481a") }, { power = 1.4, size = 1.5, front = 0.6, up = 7, shine = 0.05 })
				t.watch(fire, base.Position, 90)
			end
		end
		-- lines of light round the best ones: 2 purple, 2 gold in one ring, 3 red
		for n = 1, ({ 0, 0, 0, 2, 2, 3 })[i] do
			local gold = data.tier == 4
			table.insert(fliers, { part = comet(t, at.Position, data.glow, if gold then 0.09 else 0.13, if gold then 1.1 else 0.8), start = n / (if data.tier == 5 then 3 else 2) * 6.28, speed = if gold then 1.7 else (if n % 2 == 0 then -1.5 else 1.8), radius = if data.tier == 5 then 5.4 else 4.4, high = if gold then 1.7 else 1.2 + n * 1.1, wave = if gold then 0.15 else 1.1, shard = false })
		end
		if data.tier >= 1 then
			t.rays(around, 10 + data.tier * 1.4, data.color, 0.86 - data.tier * 0.04)
		end
		t.watch(around, base.Position, 90)
		-- the light inside, dark while it is closed
		local inner = t.anchor(at.Position)
		inner.CFrame = at * CFrame.new(0, (data.height - 0.6) * SCALE, 0)
		inner.Size = Vector3.new(3.2, 0.4, 2)
		local bulb = Instance.new("PointLight")
		bulb.Color, bulb.Range, bulb.Brightness = data.glow, 16, 0
		bulb.Parent = inner

		-- name and price over the crate. It stands on this point, so it never sinks into the crate when you are far away
		local frame = t.tag(t.anchor(base.Position), 270, 70, 44, top + 0.4);
		(frame.Parent :: BillboardGui).SizeOffset = Vector2.new(0, 0.5)
		Kit.title(frame, data.name, 15, WHITE, color, { Size = UDim2.new(1, 0, 0, 30) })
		local price = Kit.text(frame, "", 14, { Size = UDim2.new(1, -20, 0, 26), Position = UDim2.fromOffset(16, 38) })
		local icon = Kit.icon(frame, if data.gems then "gem" else "coin", 28, UDim2.new(0.5, -46, 0, 51))
		icon.Visible = not free(data)
		local box: Box = { data = data, base = base, pieces = pieces, fliers = fliers, open = 0, shake = 0, light = bulb, inside = inside(inner, data), lit = false, tag = frame.Parent :: BillboardGui, price = price, icon = icon, at = at.Position }
		boxes[i] = box
		t.prompt(t.anchor((base * CFrame.new(0, 3, -3)).Position), data.name, "Open", 0, 10, function()
			open(box)
		end)
	end
	for side = -1, 1, 2 do -- one over each side of the bridge
		local sign = t.tag(t.anchor((Config.CrateMiddle * CFrame.new(side * 23, 13, 0)).Position), 300, 60, 95, 8)
		Kit.title(sign, "CRATES", 26, WHITE, hex("c79bff"), { Size = UDim2.new(1, 0, 0, 46) })
	end

	FX.loop("crate", function(now)
		rays.Rotation = now * 26 % 360
	end)
	task.spawn(function()
		while true do
			for _, box in boxes do
				local text = if owned(box.data) then "YOU HAVE " .. State.crates(box.data.id) else priceOf(box.data)
				box.icon.Visible = not free(box.data) and not owned(box.data)
				if box.price.Text ~= text then
					box.price.Text = text
					box.price.TextColor3 = if text == "FREE" then hex("a6ff8a") else WHITE
				end
			end
			task.wait(0.5)
		end
	end)
	-- floating, and the lids
	RunService.Heartbeat:Connect(function(dt)
		local r = root()
		if not r or player:GetAttribute("Map") or not current and (r.Position - Config.CrateMiddle.Position).Magnitude > 110 then
			return
		end
		local now = os.clock()
		local parts, frames = {}, {}
		for i, box in boxes do
			local mine = box == current
			if not mine or mode == "look" then
				box.open = math.max(0, box.open - dt * 3)
			end
			box.light.Brightness = box.open * 4
			local calm = if mine then 0.25 else 1
			local s = box.shake
			local jump = CFrame.new((math.random() - 0.5) * s * 0.5, math.abs(math.sin(now * 34)) * s * 0.4, 0) * CFrame.Angles(0, (math.random() - 0.5) * s * 0.12, math.sin(now * 40) * s * 0.09)
			local middle = box.base * CFrame.new(0, HOVER + math.sin(now * 1.5 + i) * 0.16, 0)
			local where = middle * CFrame.Angles(0, math.sin(now * 0.7 + i * 1.3) * 0.3 * calm, 0) * jump * HALF
			local rest = box.data.rest * (1 + 0.45 * math.sin(now * 1.9 + i))
			local far = rest + (1 - rest) * box.open
			for _, p in box.pieces do
				local m = p.move
				table.insert(parts, p.part)
				if m then
					local turn = m.turn * box.open
					local spot = CFrame.new((m.hinge + m.slide * far) * SCALE) * CFrame.Angles(math.rad(turn.X), math.rad(turn.Y), math.rad(turn.Z))
					table.insert(frames, where * (if m.loose then spot * CFrame.Angles(0, now, 0) else spot * CFrame.new(-m.hinge * SCALE)) * p.rel)
				else
					table.insert(frames, where * p.rel)
				end
			end
			for n, f in box.fliers do
				local a = f.start + now * f.speed
				local wide = f.radius * (1 + 0.12 * box.open)
				local spot = middle * CFrame.new(math.cos(a) * wide, (f.high + math.sin(a * 2 + n) * f.wave + math.sin(now * 1.3 + n) * 0.2) * SCALE, math.sin(a) * wide * 0.82)
				table.insert(parts, f.part)
				table.insert(frames, if f.shard then spot * CFrame.Angles(0.25, now * 1.1 + n, 0.2) else spot)
			end
			local lit = box.open > 0.4
			if lit ~= box.lit then
				box.lit = lit
				for _, e in box.inside do
					e.Enabled = lit
				end
			end
		end
		workspace:BulkMoveTo(parts, frames, Enum.BulkMoveMode.FireCFrameChanged)
	end)
	Windows.CrateTools = { price = priceOf, free = free, waiting = waiting, open = function(id: string, window: string)
		for _, box in boxes do
			if box.data.id == id and mode == "closed" and not player:GetAttribute("Practice") and not player:GetAttribute("Flying") then
				open(box)
				from = window
				return
			end
		end
	end }
	State.fire()
	-- opens a crate from outside, for tests: player:SetAttribute("TestCrate", 3)
	if RunService:IsStudio() then
		player:GetAttributeChangedSignal("TestCrate"):Connect(function()
			local box = boxes[player:GetAttribute("TestCrate") :: number]
			if box then
				open(box)
				task.wait(1)
				spin(box)
			end
		end)
	end
end

return Crates
