--!strict
-- Everything alive in the lobby: things on the stands, prices, buying by walking up, voting, the lights round the platform.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local UI = script.Parent:WaitForChild("UI")
local Auras = require(script.Parent:WaitForChild("Auras"))
local Avatar = require(script.Parent:WaitForChild("Avatar"))
local Effects = require(script.Parent:WaitForChild("Effects"))
local Art = require(UI:WaitForChild("Art"))
local Catalog = require(UI:WaitForChild("Catalog"))
local FX = require(UI:WaitForChild("FX"))
local Kit = require(UI:WaitForChild("Kit"))
local Models = require(UI:WaitForChild("Models"))
local State = require(UI:WaitForChild("State"))
local Theme = require(UI:WaitForChild("Theme"))
local Vote = require(UI:WaitForChild("Vote"))
local Windows = require(UI:WaitForChild("Windows"))
local Shared = ReplicatedStorage:WaitForChild("Shared")
local Config = require(Shared:WaitForChild("Lobby"):WaitForChild("LobbyConfig"))
local Test = require(Shared:WaitForChild("Test"))
local Skins = require(Shared:WaitForChild("Skins")) :: any
local ModelLib = require(Shared:WaitForChild("ModelLib"))
local MapBuilder = require(Shared:WaitForChild("Maps"):WaitForChild("MapBuilder"))

local player = Players.LocalPlayer
local playerGui = player:WaitForChild("PlayerGui")
local gui = playerGui:WaitForChild("Hud") :: ScreenGui
local lobby = workspace:WaitForChild("Lobby")
local state = ReplicatedStorage:WaitForChild("LobbyState")
local make = Kit.make
local WHITE = Color3.new(1, 1, 1)
while not Windows.isReady() do -- the HUD builds the windows and loads the pictures
	task.wait()
end

local folder = make("Folder", { Name = "LobbyLocal" }, workspace)
local tags = make("Folder", { Name = "LobbyTags" }, workspace) -- not in PlayerGui: everything there is deleted when you respawn

for _, thing in lobby:GetDescendants() do -- pictures on the signs
	if thing:IsA("ImageLabel") and thing:GetAttribute("Icon") then
		Art.icon(thing, thing:GetAttribute("Icon") :: string)
	end
end

local function anchor(position: Vector3): Part
	return make("Part", { Anchored = true, CanCollide = false, CanQuery = false, CanTouch = false, Transparency = 1, Size = Vector3.one, Position = position }, folder)
end
local function tag(at: BasePart, width: number, height: number, distance: number, lift: number): Frame
	local board = make("BillboardGui", { Adornee = at, Size = UDim2.fromOffset(width, height), StudsOffsetWorldSpace = Vector3.new(0, lift, 0), MaxDistance = distance, LightInfluence = 0, ResetOnSpawn = false }, tags)
	return make("Frame", { Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1 }, board)
end
local function prompt(at: BasePart, object: string, text: string, hold: number, distance: number, act: () -> ()): ProximityPrompt
	local p = make("ProximityPrompt", { ObjectText = object, ActionText = text, HoldDuration = hold, MaxActivationDistance = distance, RequiresLineOfSight = false, KeyboardKeyCode = Enum.KeyCode.E }, at) :: ProximityPrompt
	p.Triggered:Connect(act)
	return p
end

-- Things on the stands ----------------------------------------------------------------
type Shown = { model: Model, base: CFrame, turn: number, float: number, disc: Model, discBase: CFrame, light: BasePart, rings: { Model }, follow: { BasePart } }
local shown: { Shown } = {}
local GAP = 0.85 -- how high the table tops float over their feet
local TIER = { Common = 0, Uncommon = 0, Rare = 1, Epic = 2, Legendary = 3, Mythic = 4, Exclusive = 5 } :: { [string]: number }

-- Particles far away are switched off, so the lobby stays fast
type Watched = { list: { any }, at: Vector3, far: number, on: boolean }
local watched: { Watched } = {}
local function watchParticles(where: Instance, at: Vector3, far: number)
	local list = {}
	for _, d in where:GetDescendants() do
		if d:IsA("ParticleEmitter") or d:IsA("Trail") or (d:IsA("Beam") and d.Name ~= "Bolt") or d:IsA("PointLight") then
			table.insert(list, d);
			(d :: any).Enabled = false
		end
	end
	table.insert(watched, { list = list, at = at, far = far, on = false })
end
task.spawn(function()
	while true do
		local eye = workspace.CurrentCamera.CFrame.Position
		for _, w in watched do
			local on = (w.at - eye).Magnitude < w.far
			if on ~= w.on then
				w.on = on
				for _, e in w.list do
					e.Enabled = on
				end
			end
		end
		task.wait(0.4)
	end
end)

local function stand(kind: string, item: any, base: CFrame)
	local person = kind == "Players" or kind == "Auras"
	local rare = Theme.Rarity[item.rarity][1]
	local tier = TIER[item.rarity]
	-- the turning top of the table with its lights, in the colour of the rarity
	local tall = if kind == "Players" then 0.5 elseif kind == "Auras" then 0.46 else 1.07
	local wide = if kind == "Auras" then 0.72 else 1
	local under = base * CFrame.new(0, -3.28 * tall, 0)
	local disc = ModelLib.prop("Table", under, { Disc = Color3.fromHex("f5f7fc"), Glow = rare:Lerp(Color3.new(), 0.1) }, folder, Vector3.new(wide, tall, wide), false, { Disc = true, Glow = true })

	local model: Model = if kind == "Players" then Avatar.dressed(item.id, true) elseif kind == "Auras" then Avatar.dressed("none", true) else Models.of(kind, item.id)
	local height, turn, float = 5.6, 0.6, 0.28
	local middle: CFrame
	if person then
		model:ScaleTo(model:GetScale() * (if kind == "Players" then 1.3 else 1.05))
		height, turn, float = if kind == "Players" then 10 else 8.6, 0.35, 0.12
		middle = base * CFrame.new(0, Avatar.feet(model) + GAP, 0)
	else
		model:ScaleTo(if kind == "Rifles" then 0.74 else 1.25)
		local box, size = model:GetBoundingBox()
		model.WorldPivot = CFrame.new(box.Position)
		middle = base * CFrame.new(0, size.Y / 2 + GAP + (if kind == "Rifles" then 1.3 else 1.5), 0)
	end
	for _, p in model:GetDescendants() do
		if p:IsA("BasePart") and not person then
			p.CastShadow = false
		end
	end
	model:PivotTo(middle)
	model.Parent = folder
	if person then
		Avatar.breathe(model)
	end
	if kind == "Auras" then
		Auras.wear(model, item.id)
		watchParticles(model, middle.Position, 58)
	end
	local light = anchor(base.Position)
	light.CFrame = base * CFrame.new(0, GAP + 0.05, 0)
	light.Size = Vector3.new(6 * wide, 0.2, 6 * wide)
	Effects.table(light, rare, tier, GAP + 0.3)
	watchParticles(light, base.Position, 65)
	-- rings that turn round the best bullets in all directions
	light:SetAttribute("Rise", (under:ToObjectSpace(light.CFrame)).Y)
	local rings, follow = {}, {}
	if kind == "Bullets" and tier >= 2 then
		for n = 1, if tier >= 4 then 2 else 1 do
			local ring = ModelLib.prop("Ring", middle, { Main = rare, Clamp = rare:Lerp(WHITE, 0.6) }, folder, 0.44 - n * 0.05)
			for _, p in ring:GetChildren() do
				(p :: BasePart).Material = Enum.Material.Neon;
				(p :: BasePart).Color = (p :: BasePart).Color:Lerp(Color3.new(), 0.15);
				(p :: BasePart).CastShadow = false
			end
			rings[n] = ring
		end
	end
	if kind == "Bullets" then
		local around = anchor(middle.Position)
		around.Size = Vector3.new(2.8, 1.1, 1.1)
		Effects.bulletAura(around, item.id)
		watchParticles(around, middle.Position, 58)
		table.insert(follow, around)
	elseif kind == "Rifles" and tier >= 2 then
		local around = anchor(middle.Position)
		around.Size = Vector3.new(8.4, 0.9, 0.7)
		local look = Skins.Rifles[item.id]
		local main = if look.glow then look.glow[2] else rare
		if tier >= 3 then -- the best rifles burn
			Effects.flames(around, { main:Lerp(WHITE, 0.75), main, main:Lerp(rare, 0.5) }, { power = 0.6 + tier * 0.45, size = 0.8 + tier * 0.12, front = 0.5, up = 5 })
		end
		Effects.idle(around, rare, 2 + tier * 1.5)
		if item.id == "cyber" or item.id == "tempest" or item.id == "void" then
			Effects.lightning(around, { WHITE, main }, 2, function()
				local x0, x1, side = -4 + math.random() * 3, 1 + math.random() * 3.4, math.random() * 6.28
				return function(q)
					return Vector3.new(x0 + (x1 - x0) * q, math.cos(side + q * 2) * 0.7, math.sin(side + q * 2) * 0.7)
				end
			end, 0.3, 0.05, 0.4)
		end
		watchParticles(around, middle.Position, 58)
		table.insert(follow, around)
	end
	table.insert(shown, { model = model, base = middle, turn = turn, float = float, disc = disc, discBase = under, light = light, rings = rings, follow = follow })

	local at = anchor(base.Position + Vector3.new(0, 1, 0))
	local frame = tag(at, 190, 62, 32, height)
	Kit.text(frame, item.name, 12, { Size = UDim2.new(1, 0, 0, 22), TextColor3 = Theme.Rarity[item.rarity][1]:Lerp(WHITE, 0.35) })
	local price = Kit.text(frame, "", 13, { Size = UDim2.new(1, -20, 0, 26), Position = UDim2.fromOffset(16, 28) })
	local icon = Kit.icon(frame, if item.set then "robux" elseif item.gems then "gem" else "coin", 26, UDim2.new(0.5, -44, 0, 41))
	local cost = if item.set then "SPECIAL SET" else Windows.commas(item.gems or item.price)
	local p: ProximityPrompt
	p = prompt(at, item.name, "", 0.4, 8.5, function()
		if State.has(item) then
			State.Equipped[kind] = item.id
			State.fire()
			Effects.cheer(base.Position, Theme.Rarity[item.rarity][1])
			Windows.toast(item.name .. " EQUIPPED", "check", Color3.fromHex("1d6b2a"))
		elseif item.set then
			Windows.open("Shop", "featured")
		elseif State.buy(item) then
			Effects.cheer(base.Position, Theme.Rarity[item.rarity][1])
			Windows.toast("NEW: " .. item.name, "check", Color3.fromHex("1d6b2a"))
		else
			Windows.toast(if item.gems then "NOT ENOUGH GEMS" else "NOT ENOUGH COINS", if item.gems then "gem" else "coin", Color3.fromHex("8a1730"))
		end
	end)
	local function refresh()
		local owned, on = State.has(item), State.Equipped[kind] == item.id
		icon.Visible = not owned
		icon.Position = UDim2.new(0.5, -(#cost * 5 + 12), 0, 41)
		price.Text = if on then "EQUIPPED" elseif owned then "OWNED" else cost
		price.TextColor3 = if on then Color3.fromHex("a6ff8a") else WHITE
		price.Position = UDim2.fromOffset(if owned then 10 else 24, 28 + math.round(price.TextSize * Theme.TextShift))
		p.ActionText = if owned then "Equip" elseif item.set then "See the offer" else "Buy for " .. cost .. (if item.gems then " gems" else " coins")
		p.Enabled = not on
	end
	State.Changed:Connect(refresh)
	refresh()
end
for _, kind in { "Rifles", "Bullets", "Players", "Auras" } do
	local items = {}
	for _, item in (Catalog :: any)[kind] do
		if item.id ~= "none" and not item.set then
			table.insert(items, item)
		end
	end
	-- the rarest ones stand at the end
	table.sort(items, function(a, b)
		local x, y = TIER[a.rarity] * 1e6 + (a.price or a.gems * 40), TIER[b.rarity] * 1e6 + (b.price or b.gems * 40)
		return if x == y then a.id < b.id else x < y
	end)
	for i, base in Config.stands(kind) do
		if items[i] then
			stand(kind, items[i], base)
		end
	end
end

-- Special offers: you, dressed in the whole set, burning, with the rifle over your head ------------------------
for i, offer in State.Offers :: { any } do
	local base = Config.Offers[i] * CFrame.new(0, 3, 0)
	local c = Skins.Auras[offer.id]
	local under = base * CFrame.new(0, -3.28 * 0.7, 0)
	local disc = ModelLib.prop("Table", under, { Disc = Color3.fromHex("f5f7fc"), Glow = c[2] }, folder, Vector3.new(1.1, 0.7, 1.1), false, { Disc = true, Glow = true })
	local model = Avatar.dressed(offer.id, true)
	model:ScaleTo(model:GetScale() * 1.35)
	local middle = base * CFrame.new(0, Avatar.feet(model) + GAP, 0)
	model:PivotTo(middle)
	model.Parent = folder
	Avatar.breathe(model)
	Auras.wear(model, offer.id)
	watchParticles(model, middle.Position, 95)
	local light = anchor(base.Position)
	light.CFrame = base * CFrame.new(0, GAP + 0.05, 0)
	light.Size = Vector3.new(6.6, 0.2, 6.6)
	light:SetAttribute("Rise", (under:ToObjectSpace(light.CFrame)).Y)
	Effects.table(light, c[2], 5, GAP + 0.3)
	watchParticles(light, base.Position, 95)
	table.insert(shown, { model = model, base = middle, turn = 0, float = 0.12, disc = disc, discBase = under, light = light, rings = {}, follow = {} })

	local rifle = ModelLib.rifle(offer.id)
	rifle:ScaleTo(0.6)
	local box = rifle:GetBoundingBox()
	rifle.WorldPivot = CFrame.new(box.Position)
	local over = base * CFrame.new(0, 11.2, 0)
	rifle:PivotTo(over)
	rifle.Parent = folder
	local fire = anchor(over.Position)
	fire.Size = Vector3.new(6.6, 0.7, 0.6)
	Effects.flames(fire, c, { power = 2, size = 1.1, front = 0.6, up = 5 })
	watchParticles(fire, over.Position, 95)
	table.insert(shown, { model = rifle, base = over, turn = 0.7, float = 0.3, disc = nil :: any, discBase = under, light = nil :: any, rings = {}, follow = { fire } })

	local frame = tag(anchor(base.Position), 260, 70, 90, 14)
	Kit.title(frame, offer.name, 15, WHITE, c[2], { Size = UDim2.new(1, 0, 0, 32) })
	local label = Kit.text(frame, "", 14, { Size = UDim2.new(1, -30, 0, 26), Position = UDim2.fromOffset(20, 38), TextColor3 = Color3.fromHex("a6ff8a") })
	Kit.icon(frame, "robux", 26, UDim2.new(0.5, -48, 0, 50))
	local function refresh()
		label.Text = if State.Owned["Rifles" .. offer.id] then "YOURS" else tostring(offer.robux)
	end
	State.Changed:Connect(refresh)
	refresh()
end

-- Lucky wheel ------------------------------------------------------------------------------
local wheel = ModelLib.prop("Wheel", Config.Wheel * CFrame.new(0, 0.4, 0), { A = Color3.fromHex("ef4352"), B = Color3.fromHex("f7c325"), C = Color3.fromHex("35bf58"), D = Color3.fromHex("2f80f5"), Rim = Color3.fromHex("2a2350") }, folder, Config.WheelScale, false, { A = true, B = true, C = true, D = true, Rim = true })
local hub = Config.Wheel * CFrame.new(0, 0.4 + 12 * Config.WheelScale, 0)
wheel.WorldPivot = hub
for i, prize in Catalog.Wheel :: { any } do -- pictures on the slices
	local a = (i - 1) * math.pi / 4
	-- you look at the wheel from its front (-Z), so right and left are swapped
	local plate = make("Part", { Name = "Prize", Anchored = true, CanCollide = false, CanQuery = false, CanTouch = false, CastShadow = false, Transparency = 1, Size = Vector3.new(4.4, 4.4, 0.05),
		CFrame = hub * CFrame.new(-math.sin(a) * 5.6 * Config.WheelScale, math.cos(a) * 5.6 * Config.WheelScale, -0.36 * Config.WheelScale) * CFrame.Angles(0, 0, a) }, wheel) :: Part
	local face = make("SurfaceGui", { Name = "Prize" .. i, Adornee = plate, Face = Enum.NormalId.Front, SizingMode = Enum.SurfaceGuiSizingMode.PixelsPerStud, PixelsPerStud = 40, LightInfluence = 0.2, ResetOnSpawn = false }, tags)
	Kit.icon(face, prize.icon, 100, UDim2.new(0.5, 0, 0.36, 0))
	Kit.text(face, prize.text, 24, { Size = UDim2.new(1, 0, 0, 40), Position = UDim2.new(0, 0, 0.68, 0) })
end
local wheelTag = tag(anchor(hub.Position + Vector3.new(0, 12.5, 0)), 330, 90, 170, 2.5)
Kit.title(wheelTag, "LUCKY WHEEL", 22, WHITE, Color3.fromHex("ffb03a"), { Size = UDim2.new(1, 0, 0, 44) })
local wheelText = Kit.text(wheelTag, "FREE SPIN", 14, { Size = UDim2.new(1, 0, 0, 26), Position = UDim2.fromOffset(0, 54), TextColor3 = Color3.fromHex("a6ff8a") })
local SIZE = Config.WheelScale
-- lamps on the rim, each one has its own colour
local rimLamps: { BasePart } = {}
for i = 1, 24 do
	local a = i / 24 * math.pi * 2
	rimLamps[i] = make("Part", { Name = "Lamp", Shape = Enum.PartType.Ball, Anchored = true, CanCollide = false, CanQuery = false, CanTouch = false, CastShadow = false, Material = Enum.Material.Neon, Size = Vector3.one * 0.7 * SIZE,
		CFrame = hub * CFrame.new(math.sin(a) * 8.5 * SIZE, math.cos(a) * 8.5 * SIZE, -0.65 * SIZE) }, wheel) :: BasePart
end
make("Part", { Name = "Middle", Shape = Enum.PartType.Ball, Anchored = true, CanCollide = false, CanQuery = false, CanTouch = false, CastShadow = false, Material = Enum.Material.Neon, Color = Color3.fromHex("e8a62a"), Size = Vector3.one * 2.4 * SIZE, CFrame = hub * CFrame.new(0, 0, -0.5) }, wheel)
local pointer = ModelLib.prop("Wheel", Config.Wheel * CFrame.new(0, 0.4, 0), { Pointer = Color3.fromHex("ff3b58") }, folder, SIZE, false, { Pointer = true })
local pointerHome = hub * CFrame.new(0, 11 * SIZE, 0)
pointer.WorldPivot = pointerHome
-- turning light behind the wheel
local glory = anchor(Vector3.zero)
glory.Size = Vector3.new(34, 34, 0.05)
glory.CFrame = hub * CFrame.new(0, 0, 3.4)
local rays: { ImageLabel } = {}
for _, side in { Enum.NormalId.Front, Enum.NormalId.Back } do
	local face = make("SurfaceGui", { Name = "Glory", Adornee = glory, Face = side, SizingMode = Enum.SurfaceGuiSizingMode.PixelsPerStud, PixelsPerStud = 14, LightInfluence = 0, Brightness = 1.6, ResetOnSpawn = false }, tags)
	for n, texture in { "hit", "ring", "spiral" } do
		table.insert(rays, make("ImageLabel", { BackgroundTransparency = 1, AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(1 - n * 0.06, 1 - n * 0.06), Image = "rbxassetid://" .. string.format("%d", Effects.Textures[texture][1]), ImageTransparency = 0.35 + n * 0.1 }, face) :: ImageLabel)
	end
end
-- fire round the rim and lightning over it
local FIRE = { Color3.fromHex("fff6c8"), Color3.fromHex("ffb01e"), Color3.fromHex("ff3d6e") }
local blaze: { ParticleEmitter } = {}
for i = 1, 14 do
	local a = i / 14 * math.pi * 2
	local p = anchor(Vector3.zero)
	p.Size = Vector3.new(3.4, 1, 0.8)
	p.CFrame = hub * CFrame.new(math.sin(a) * 9 * SIZE, math.cos(a) * 9 * SIZE, 0.6) * CFrame.Angles(0, 0, -a)
	Effects.flames(p, FIRE, { power = 0.7, size = 1.5, up = 4, shine = 0.05 })
	for _, e in p:GetDescendants() do
		if e:IsA("ParticleEmitter") then
			e:SetAttribute("Rate", e.Rate)
			table.insert(blaze, e)
		end
	end
	watchParticles(p, hub.Position, 120)
end
local storm = anchor(hub.Position)
storm.CFrame = hub
Effects.lightning(storm, { WHITE, Color3.fromHex("7fc8ff") }, 7, function()
	local a, turn = math.random() * 6.28, (0.5 + math.random() * 0.9) * (if math.random() > 0.5 then 1 else -1)
	local far = (9.2 + math.random() * 1.6) * SIZE
	return function(q)
		local w = a + turn * q
		return Vector3.new(math.sin(w) * far, math.cos(w) * far, -0.8)
	end
end, 0.7, 0.09, 0.5)
local wheelLight = anchor(hub.Position)
wheelLight.CFrame = hub * CFrame.new(0, 0, -1)
wheelLight.Size = Vector3.new(20, 20, 0.4)
Effects.idle(wheelLight, Color3.fromHex("ffc83a"), 12)
make("PointLight", { Color = Color3.fromHex("ffc070"), Brightness = 1.6, Range = 30 }, wheelLight)
watchParticles(wheelLight, hub.Position, 120)
local spinPower, kick = 0, 0 -- 0..1 how fast it turns, how far the pointer is pushed
local nextSpin, spinning, wheelAngle = 0, false, 0

local function wheelPrize(prize: any)
	if prize.skin then -- an Epic rifle, bullet or outfit you don't have yet
		local pool = {}
		for _, kind in { "Rifles", "Bullets", "Players" } do
			for _, item in (Catalog :: any)[kind] do
				if item.rarity == "Epic" and not State.has(item) then
					table.insert(pool, item)
				end
			end
		end
		local won = pool[math.random(math.max(#pool, 1))]
		if won then
			State.Owned[won.kind .. won.id] = true
			State.fire()
			Windows.toast("NEW: " .. won.name, "star", Color3.fromHex("6a1fb0"))
		else
			State.add(5000, nil)
			Windows.toast("+5,000", "coin", Color3.fromHex("1d6b2a"))
		end
		return
	end
	State.add(prize.coins, prize.gems)
	Windows.toast("+" .. Windows.commas(prize.coins or prize.gems), prize.icon, Color3.fromHex("1d6b2a"))
end
local function spin()
	if spinning then
		return
	elseif os.clock() < nextSpin then
		Windows.toast("NEXT SPIN IN " .. math.ceil((nextSpin - os.clock()) / 60) .. " MIN", "clock")
		return
	end
	spinning = true
	nextSpin = os.clock() + (if Test.On then 3 else Catalog.WheelWait)
	local roll, index = math.random() * 100, 1
	for i, prize in Catalog.Wheel :: { any } do
		roll -= prize.chance
		if roll <= 0 then
			index = i
			break
		end
	end
	local from = wheelAngle
	-- slices go clockwise for the viewer, so the wheel turns until slice "index" is on top, a little off the middle
	local to = math.floor(from / (math.pi * 2)) * math.pi * 2 + math.pi * 16 - (index - 1) * math.pi / 4 + (math.random() - 0.5) * 0.5
	local camera = workspace.CurrentCamera
	local before = camera.CFrame
	local seat = hub * CFrame.new(0, -1.5, -27) * CFrame.Angles(0, math.pi, 0)
	camera.CameraType = Enum.CameraType.Scriptable
	local start, last, tick = os.clock(), os.clock(), 0
	local long = 6.6
	while true do
		RunService.RenderStepped:Wait()
		local now = os.clock()
		local q = math.min((now - start) / long, 1)
		-- pull back, shoot forward, roll out slowly
		local way
		if q < 0.09 then
			way = -0.012 * math.sin(q / 0.09 * math.pi / 2)
		else
			local z = (q - 0.09) / 0.91
			local rush = if z < 0.16 then z * z / 0.32 else z - 0.08
			local all = 0.92
			local flat = rush / all
			way = -0.012 + 1.012 * (1 - (1 - flat) ^ 3.2)
		end
		local angle = from + (to - from) * way
		spinPower = math.clamp(math.abs(angle - wheelAngle) / math.max(now - last, 0.001) / 14, 0, 1)
		last = now
		local peg = math.floor(angle / (math.pi / 12))
		if peg ~= tick then -- every lamp pushes the pointer
			tick = peg
			kick = math.min(kick + 0.3, 0.55)
		end
		wheelAngle = angle
		local close = math.min((now - start) / 0.9, 1)
		close = close * close * (3 - 2 * close)
		local near = math.clamp((q - 0.55) / 0.45, 0, 1)
		camera.CFrame = before:Lerp(seat * CFrame.new(0, near * 4.5, -near * 9) * CFrame.new((math.random() - 0.5) * spinPower * 0.12, (math.random() - 0.5) * spinPower * 0.12, 0), close)
		if q >= 1 then
			break
		end
	end
	spinPower = 0
	-- the winner: burst, stars, a beat to enjoy it
	local front = hub * CFrame.new(0, 5.6 * SIZE, -1.5)
	Effects.hit(front.Position, "royal")
	for i = 1, 6 do
		local a = i / 6 * math.pi * 2
		Effects.cheer((hub * CFrame.new(math.sin(a) * 9, math.cos(a) * 9, -1.5)).Position, Color3.fromHSV(i / 6, 0.65, 1))
	end
	task.wait(1.3)
	camera.CameraType = Enum.CameraType.Custom
	wheelPrize((Catalog.Wheel :: { any })[index])
	spinning = false
end
task.spawn(function()
	while true do
		local wait = nextSpin - os.clock()
		wheelText.Text = if spinning then "GOOD LUCK" elseif wait <= 0 then "FREE SPIN" else string.format("NEXT SPIN %d:%02d", wait // 60, wait % 60)
		task.wait(0.5)
	end
end)

-- Places that open a window ---------------------------------------------------------------
for _, spot in Config.Spots do
	local at = anchor(spot[1].Position)
	local window, pane = spot[4], spot[5]
	prompt(at, spot[2], spot[3], 0, 13, function()
		if window == "Wheel" then
			spin()
		elseif window == "Fly" then
			player:SetAttribute("Practice", true)
		else
			Windows.open(window, if pane ~= "" then pane else nil)
		end
	end)
end

local auraTag = tag(anchor(Config.Auras.Position + Vector3.new(0, 13, 0)), 300, 80, 170, 2)
Kit.title(auraTag, "AURAS", 28, WHITE, Color3.fromHex("c79bff"), { Size = UDim2.new(1, 0, 0, 50) })
Kit.text(auraTag, "SHINE IN EVERY MATCH", 11, { Size = UDim2.new(1, 0, 0, 22), Position = UDim2.fromOffset(0, 54), TextColor3 = Color3.fromHex("e6d4ff") })

-- Fountains, crystals and trees that lose petals
for _, thing in lobby:GetDescendants() do
	if thing:IsA("Model") then
		if thing.Name == "Fountain" then
			local at = anchor(thing:GetPivot().Position + Vector3.new(0, 9.6, 0))
			local a = Instance.new("Attachment")
			a.Parent = at
			Effects.fountain(a)
			watchParticles(at, at.Position, 110)
		elseif thing.Name == "Crystal" then
			local glow = thing:FindFirstChild("Crystal_Glow") :: BasePart
			local at = anchor(glow.Position)
			at.Size = glow.Size
			Effects.crystal(at, glow.Color)
			watchParticles(at, at.Position, 80)
		elseif thing.Name == "Cherry" and thing.Parent and thing.Parent.Name == "Garden" then
			local box, size = thing:GetBoundingBox()
			local at = anchor(box.Position + Vector3.new(0, size.Y * 0.1, 0))
			at.Size = Vector3.new(size.X * 0.7, size.Y * 0.3, size.Z * 0.7)
			Effects.petals(at, Color3.fromHex("ffb3d1"))
			watchParticles(at, at.Position, 120)
		end
	end
end

-- Rings to fly through on the practice range
for _, ring in Config.Rings do
	ModelLib.prop("Ring", ring, { Main = Color3.fromHex("ffcc4d"), Clamp = Color3.fromHex("404760") }, folder)
end
do -- slow dust in the sunlight
	local air = anchor(Config.Origin + Vector3.new(0, 14, 0))
	air.Size = Vector3.new(230, 24, 230)
	Effects.motes(air)
end
-- The three big map screens over the platform (choosing happens on your own screen, UI/Vote) ---------
local MAX = 1 -- most votes at the moment
type Screen = { pictures: { ImageLabel }, names: { TextLabel }, counts: { TextLabel }, bars: { Frame }, map: string }
local screens: { Screen } = {}
for i = 1, 3 do
	local color = Config.MapColors[i]
	local screen: Screen = { pictures = {}, names = {}, counts = {}, bars = {}, map = "" }
	for side = 1, 2 do -- front to the platform, back for people who walk past
		local plate = anchor(Vector3.zero)
		plate.Size = Vector3.new(18.2, 10.3, 0.05)
		plate.CFrame = Config.screen(i) * (if side == 1 then CFrame.new(0, 0, 0.08) else CFrame.new(0, 0, 0.64) * CFrame.Angles(0, math.pi, 0))
		local face = make("SurfaceGui", { Name = "Screen" .. i, Adornee = plate, Face = Enum.NormalId.Front, SizingMode = Enum.SurfaceGuiSizingMode.PixelsPerStud, PixelsPerStud = 36, LightInfluence = 0, Brightness = 1.05, ResetOnSpawn = false }, tags)
		local picture = make("ImageLabel", { Name = "Map", Size = UDim2.fromScale(1, 1), BackgroundColor3 = Color3.fromHex("1b2036"), BorderSizePixel = 0, ScaleType = Enum.ScaleType.Crop }, face) :: ImageLabel
		local shade = make("Frame", { Size = UDim2.fromScale(1, 0.42), Position = UDim2.fromScale(0, 0.58), BackgroundColor3 = Color3.new(), BorderSizePixel = 0, ZIndex = 2 }, picture)
		make("UIGradient", { Rotation = 90, Transparency = NumberSequence.new(1, 0.1) }, shade)
		screen.pictures[side] = picture
		screen.names[side] = Kit.text(picture, "", 32, { Size = UDim2.new(1, -40, 0, 56), Position = UDim2.new(0, 22, 1, -108), TextXAlignment = Enum.TextXAlignment.Left, ZIndex = 4 })
		screen.counts[side] = Kit.text(picture, "", 22, { Size = UDim2.new(1, -40, 0, 56), Position = UDim2.new(0, 18, 1, -108), TextXAlignment = Enum.TextXAlignment.Right, TextColor3 = color:Lerp(WHITE, 0.3), ZIndex = 4 })
		local rail = make("Frame", { Size = UDim2.new(1, -40, 0, 20), Position = UDim2.new(0, 20, 1, -38), BackgroundColor3 = Color3.fromHex("0e1222"), BackgroundTransparency = 0.3, ZIndex = 3 }, picture)
		Kit.corner(rail, 10)
		local bar = make("Frame", { Size = UDim2.fromScale(0, 1), BackgroundColor3 = color, ZIndex = 4 }, rail) :: Frame
		Kit.corner(bar, 10)
		screen.bars[side] = bar
	end
	screens[i] = screen
end
Vote.build(gui)
Vote.OnPick = function(map: number)
	(state:WaitForChild("Pick") :: RemoteEvent):FireServer(map)
end
local function myVote()
	Vote.choose(player:GetAttribute("Vote") :: number?)
end
player:GetAttributeChangedSignal("Vote"):Connect(myVote)
local function votes()
	MAX = 1
	for i = 1, 3 do
		MAX = math.max(MAX, state:GetAttribute("Votes" .. i) or 0)
	end
	for i, screen in screens do
		local index = state:GetAttribute("Option" .. i)
		local map = index and MapBuilder.Data[index]
		if map then
			local count = state:GetAttribute("Votes" .. i) or 0
			local fresh = screen.map ~= map.Name
			screen.map = map.Name
			Vote.set(i, index, map.Name, count)
			for side = 1, 2 do
				screen.names[side].Text = string.upper(map.Name)
				screen.counts[side].Text = if count == 1 then "1 VOTE" else count .. " VOTES"
				FX.tween(screen.bars[side], 0.25, { Size = UDim2.fromScale(count / MAX, 1) })
				if fresh then
					Art.map(screen.pictures[side], map.Name)
					screen.pictures[side].ImageTransparency = 1
					FX.tween(screen.pictures[side], 0.6, { ImageTransparency = 0 })
				end
			end
		end
	end
end

-- See-through walls between the pillars round the platform, turning pictures on the floor, rising sparks
local walls: { { Frame } } = {}
for i = 0, 7 do
	local a, b = Config.ring(22.5 + i * 45, Config.WallAt).Position, Config.ring(67.5 + i * 45, Config.WallAt).Position
	local long = (a - b).Magnitude - 2
	local plate = anchor(Vector3.zero)
	plate.Size = Vector3.new(long, 9, 0.05)
	plate.CFrame = CFrame.lookAt((a + b) / 2, Config.Origin) + Vector3.new(0, 4.6, 0)
	for _, side in { Enum.NormalId.Front, Enum.NormalId.Back } do
		local face = make("SurfaceGui", { Name = "Wall", Adornee = plate, Face = side, SizingMode = Enum.SurfaceGuiSizingMode.PixelsPerStud, PixelsPerStud = 14, LightInfluence = 0, ResetOnSpawn = false }, tags)
		local glow = make("Frame", { Size = UDim2.fromScale(1, 1), BackgroundColor3 = WHITE, BorderSizePixel = 0 }, face) :: Frame
		make("UIGradient", { Rotation = 90, Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(0.55, 0.88), NumberSequenceKeypoint.new(1, 0.5) }) }, glow)
		local line = make("Frame", { Size = UDim2.new(1, 0, 0, 5), Position = UDim2.new(0, 0, 1, -5), BackgroundColor3 = WHITE, BackgroundTransparency = 0.25, BorderSizePixel = 0 }, face) :: Frame
		local wave = make("Frame", { Size = UDim2.new(1, 0, 0, 3), BackgroundColor3 = WHITE, BackgroundTransparency = 0.6, BorderSizePixel = 0 }, face) :: Frame
		table.insert(walls, { glow, line, wave })
	end
end
local floorPlate = anchor(Config.Origin + Vector3.new(0, 1.72, 0))
floorPlate.Size = Vector3.new(60, 0.05, 60)
local floorGui = make("SurfaceGui", { Name = "Floor", Adornee = floorPlate, Face = Enum.NormalId.Top, SizingMode = Enum.SurfaceGuiSizingMode.PixelsPerStud, PixelsPerStud = 14, LightInfluence = 0, ResetOnSpawn = false }, tags)
local function floorPicture(texture: string, size: number, low: number): ImageLabel
	return make("ImageLabel", { BackgroundTransparency = 1, AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromScale(size, size), Image = "rbxassetid://" .. string.format("%d", Effects.Textures[texture][1]), ImageTransparency = low }, floorGui) :: ImageLabel
end
local floorRing, floorSpiral = floorPicture("ring", 1, 0.45), floorPicture("spiral", 0.62, 0.6)
local rising = anchor(Config.Origin + Vector3.new(0, 2, 0))
rising.Size = Vector3.new(46, 0.4, 46)
local risers = Effects.circle(rising, Color3.fromHex("5fd0ff"))
local IDLE, READY, HURRY = Color3.fromHex("4fc8ff"), Color3.fromHex("7dff8a"), Color3.fromHex("ffd24a")
local circleColor = IDLE

-- The big sign over the platform, and the same facts on your screen while you stand on it
local top = tag(anchor(Config.Origin + Vector3.new(0, 1, 0)), 420, 110, 260, 17)
local topCount = Kit.title(top, "", 30, WHITE, Color3.fromHex("ffe066"), { Size = UDim2.new(1, 0, 0, 50) })
local topText = Kit.text(top, "", 15, { Size = UDim2.new(1, 0, 0, 30), Position = UDim2.fromOffset(0, 62) })
local banner = Kit.area(gui, "Gather", Vector2.new(0.5, 0), Vector2.new(0, 10), Vector2.new(430, 52))
local back = Kit.panel(banner, UDim2.fromOffset(430, 52), UDim2.new(), 14, Theme.Slate, "weld")
local bannerTitle = Kit.text(back, "", 20, { Size = UDim2.new(1, 0, 0, 36), Position = UDim2.fromOffset(0, 8) })
local function onPad(on: boolean) -- the pictures take the place of the PLAY button
	banner.Visible = on
	Vote.show(on)
	player:SetAttribute("OnPad", if on then true else nil)
end
banner.Visible = false

local lastSecond = -1
local function gather()
	local count, seconds, need = state:GetAttribute("Count") or 0, state:GetAttribute("Seconds") or -1, state:GetAttribute("Need") or 2
	topCount.Text = count .. " / " .. Config.MaxPlayers
	local text
	if seconds >= 0 then
		text = "STARTS IN " .. seconds
	elseif count == 0 then
		text = "STEP ON TO PLAY"
	else
		text = "NEED " .. (need - count) .. " MORE"
	end
	topText.Text = text
	bannerTitle.Text = count .. " / " .. Config.MaxPlayers .. "   " .. text
	bannerTitle.TextColor3 = if seconds >= 0 and seconds <= 3 then Theme.Yellow else WHITE
	if seconds >= 0 and seconds ~= lastSecond and player:GetAttribute("Map") == nil then
		Effects.wave(Config.Origin + Vector3.new(0, 2.2, 0), 10, Theme.Yellow)
	end
	lastSecond = seconds
	if seconds >= 0 and seconds <= 3 and banner.Visible then
		FX.bump(back)
	end
end
state.AttributeChanged:Connect(function(name)
	if string.find(name, "Vote") or string.find(name, "Option") then
		votes()
	else
		gather()
	end
end)
votes()
myVote()
gather()

-- Slow movement. Stops when you leave the lobby. -----------------------------------------------
-- Lamps round the platform. They fill up like a clock while the countdown runs.
local lamps: { BasePart } = {}
for i = 1, 48 do
	local a = i / 48 * math.pi * 2
	lamps[i] = make("Part", { Anchored = true, CanCollide = false, CanQuery = false, CanTouch = false, CastShadow = false, Size = Vector3.new(2.6, 0.5, 1.2), Material = Enum.Material.SmoothPlastic,
		CFrame = CFrame.new(Config.Origin) * CFrame.Angles(0, a, 0) * CFrame.new(0, 1.3, Config.PadRadius + 1.1) }, folder)
end
local OFF = Color3.fromHex("565c6e")
local total = 20
local last = 0
RunService.Heartbeat:Connect(function()
	local t = os.clock()
	if t - last < 1 / 30 then
		return
	end
	last = t
	local inLobby = player:GetAttribute("Map") == nil
	tags.Parent = if inLobby then workspace else nil
	local character = player.Character
	local root = character and character:FindFirstChild("HumanoidRootPart") :: BasePart?
	if not inLobby or not root then
		onPad(false)
		return
	end
	local away = root.Position - Config.Origin
	onPad(Vector3.new(away.X, 0, away.Z).Magnitude < Config.PadRadius + 1 and math.abs(away.Y) < 14 and not player:GetAttribute("Flying") and not Windows.isOpen())
	if FX.ReduceMotion then
		return
	end
	local seconds = state:GetAttribute("Seconds") or -1
	if seconds < 0 then
		total = 0
	else
		total = math.max(total, seconds)
	end
	local filled = if seconds < 0 then 0 else 1 - (seconds - 1) / math.max(total, 1)
	for i, lamp in lamps do
		-- waiting: a slow soft rainbow. Countdown: the rainbow fills the circle like a clock.
		local lit = seconds < 0 or i / #lamps <= filled
		lamp.Color = if lit then Color3.fromHSV((i / #lamps + t * 0.06) % 1, 0.55, 0.95) else OFF
	end
	-- walls and floor: blue while waiting, green when people gather, yellow at the end of the countdown
	local goal = if seconds >= 0 and seconds <= 5 then HURRY elseif (state:GetAttribute("Count") or 0) > 0 then READY else IDLE
	circleColor = circleColor:Lerp(goal, 0.12)
	local strong = if seconds >= 0 then 0.12 + 0.1 * math.sin(t * (if seconds <= 5 then 12 else 5)) else 0.04 * math.sin(t * 2)
	for i, wall in walls do
		wall[1].BackgroundColor3, wall[2].BackgroundColor3, wall[3].BackgroundColor3 = circleColor, circleColor, circleColor
		wall[1].BackgroundTransparency = math.clamp(0.2 - strong, 0, 1)
		wall[3].Position = UDim2.fromScale(0, 1 - (t * 0.22 + i * 0.13) % 1)
		wall[3].BackgroundTransparency = 0.5 + 0.5 * ((t * 0.22 + i * 0.13) % 1)
	end
	floorRing.Rotation, floorSpiral.Rotation = t * 12 % 360, -t * (if seconds >= 0 then 90 else 26) % 360
	floorRing.ImageColor3, floorSpiral.ImageColor3 = circleColor, circleColor
	for _, e in risers do
		e.Color = ColorSequence.new(circleColor:Lerp(WHITE, 0.5), circleColor)
		e.TimeScale = if seconds >= 0 then 1 else 0.6
	end
	-- wheel: lamps run round it, the rays turn faster and the fire grows while it spins
	if (hub.Position - root.Position).Magnitude < 170 then
		wheel:PivotTo(hub * CFrame.Angles(0, 0, wheelAngle))
		kick *= 0.72
		pointer:PivotTo(pointerHome * CFrame.Angles(0, 0, -kick))
		for i, lamp in rimLamps do
			local on = 0.5 + 0.5 * math.sin(i / 24 * math.pi * 6 - t * (3 + spinPower * 22))
			lamp.Color = Color3.fromHSV((i / 24 + t * 0.12) % 1, 0.55 - on * 0.25, 0.35 + on * 0.6)
		end
		for i, ray in rays do
			ray.Rotation = t * ({ 14, -30, 60 })[(i - 1) % 3 + 1] * (1 + spinPower * 5) % 360
			ray.ImageColor3 = Color3.fromHSV((t * 0.05 + i * 0.05) % 1, 0.45, 1)
			ray.ImageTransparency = 0.68 - spinPower * 0.3 + 0.08 * math.sin(t * 2 + i)
		end
		for _, e in blaze do
			e.Rate = (e:GetAttribute("Rate") :: number) * (1 + spinPower * 2.5)
		end
	end
	for i, s in shown do
		if (s.base.Position - root.Position).Magnitude < 85 then
			local up = math.sin(t * 1.5 + i * 0.8)
			local spin = CFrame.Angles(0, t * s.turn + (if s.turn == 0 then math.sin(t * 0.6 + i) * 0.35 else i), 0)
			local tilt = if #s.follow > 0 then CFrame.Angles(math.sin(t * 1.1 + i) * 0.05, 0, math.cos(t * 0.9 + i) * 0.07) else CFrame.identity
			s.model:PivotTo(s.base * CFrame.new(0, up * s.float, 0) * spin * tilt)
			for _, p in s.follow do
				p.CFrame = s.base * CFrame.new(0, up * s.float, 0) * spin * tilt
			end
			if s.disc then -- table tops float, breathe up and down and turn against the thing on them
				local top = CFrame.new(0, GAP + up * 0.12, 0)
				s.disc:PivotTo(s.discBase * top * CFrame.Angles(math.sin(t * 0.8 + i) * 0.03, -t * 0.5 + i, math.cos(t * 0.7 + i) * 0.03))
				s.light.CFrame = s.discBase * CFrame.new(0, (s.light:GetAttribute("Rise") or 0) + up * 0.12, 0)
			end
			for n, ring in s.rings do
				ring:PivotTo(s.base * CFrame.new(0, up * s.float, 0) * CFrame.Angles(t * (0.9 + n * 0.5), t * (if n == 1 then 0.7 else -1.1), n * 1.2))
			end
		end
	end
end)
