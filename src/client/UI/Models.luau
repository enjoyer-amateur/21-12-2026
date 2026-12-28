--!strict
-- 3D previews of rifles, bullets and characters inside the menus. The models come from ModelLib.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local FX = require(script.Parent.FX)
local Avatar = require(script.Parent.Parent:WaitForChild("Avatar"))
local ModelLib = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("ModelLib"))
local Effects = require(script.Parent.Parent:WaitForChild("Effects"))
local Skins = require(ReplicatedStorage.Shared:WaitForChild("Skins")) :: any
local Models = {}

function Models.of(kind: string, id: string): Model
	if kind == "Rifles" then
		return ModelLib.rifle(id)
	elseif kind == "Players" then
		return Avatar.dressed(id)
	elseif kind == "Auras" then
		return Avatar.dressed("none") -- the aura itself is drawn by Models.aura
	end
	return ModelLib.bullet(id)
end

-- Middle and size of a model. For a person only the body and the outfit count: hats and jackets of Roblox have very big invisible boxes.
local function measure(model: Model): (Vector3, Vector3)
	local body: { BasePart } = {}
	if model:FindFirstChild("HumanoidRootPart") then
		local outfit = model:FindFirstChild("Outfit")
		for _, from in { model, outfit } :: { Instance } do
			for _, part in from:GetChildren() do
				if part:IsA("BasePart") and part.Name ~= "Float" and part.Name ~= "Ring" then
					table.insert(body, part)
				end
			end
		end
	end
	if #body == 0 then
		local center, bounds = model:GetBoundingBox()
		return center.Position, bounds
	end
	local low, high = Vector3.one * math.huge, Vector3.one * -math.huge
	for _, part in body do
		local at, half = part.CFrame, part.Size / 2
		local x, y, z = at.RightVector * half.X, at.UpVector * half.Y, at.LookVector * half.Z
		local reach = Vector3.new(math.abs(x.X) + math.abs(y.X) + math.abs(z.X), math.abs(x.Y) + math.abs(y.Y) + math.abs(z.Y), math.abs(x.Z) + math.abs(y.Z) + math.abs(z.Z))
		low, high = low:Min(at.Position - reach), high:Max(at.Position + reach)
	end
	return (low + high) / 2, high - low
end

-- Shows a model in a frame. turn = degrees per second (0 = still, under 0 = looks left and right that far)
function Models.show(parent: Instance, model: Model, size: UDim2, position: UDim2, group: string, turn: number, yaw: number?): (ViewportFrame, (() -> ())?)
	local view = Instance.new("ViewportFrame")
	view.Name = "Model"
	view.BackgroundTransparency = 1
	view.Size = size
	view.Position = position
	view.AnchorPoint = Vector2.new(0.5, 0.5)
	view.ZIndex = 5
	view.Ambient = Color3.fromRGB(170, 175, 190)
	view.LightColor = Color3.fromRGB(255, 250, 240)
	view.LightDirection = Vector3.new(-0.4, -1, -0.7)
	if model:FindFirstChild("Outfit") then -- dark clothes need more light
		view.Ambient, view.LightColor = Color3.fromRGB(215, 218, 232), Color3.new(1, 1, 1)
	end
	model.Parent = view
	local center, bounds = measure(model)
	local camera = Instance.new("Camera")
	camera.FieldOfView = 24
	camera.Parent = view
	view.CurrentCamera = camera
	view.Parent = parent
	local function place(angle: number)
		local aspect = math.max(view.AbsoluteSize.X, 1) / math.max(view.AbsoluteSize.Y, 1)
		local half = math.tan(math.rad(12))
		local wide = math.sqrt(bounds.X ^ 2 + bounds.Z ^ 2) / 2
		local distance = math.max(bounds.Y / 2 / half, wide / (half * aspect)) * 1.12 + bounds.Z / 2
		camera.CFrame = CFrame.new(center) * CFrame.Angles(0, angle, 0) * CFrame.Angles(math.rad(-9), 0, 0) * CFrame.new(0, 0, distance)
	end
	local start = math.rad(yaw or 0)
	place(start)
	view:GetPropertyChangedSignal("AbsoluteSize"):Connect(function()
		place(start)
	end)
	local stop: (() -> ())? = nil
	if turn ~= 0 then
		stop = FX.loop(group, function(t)
			if view.Parent then
				place(start + math.rad(if turn > 0 then t * turn % 360 else math.sin(t * 1.1) * turn))
			end
		end)
	end
	return view, stop
end

-- Particles don't show inside menus, so the fire of an aura is drawn there from the same flame pictures. Put it in before the avatar.
-- A flame picture is a sheet with many small pictures: a window that is as big as one of them, and the sheet moves behind it.
local function film(parent: Instance, texture: string, grid: number, width: number, height: number, position: UDim2, color: Color3, low: number, z: number): (Frame, (number) -> ())
	local window = Instance.new("Frame")
	window.Name = "Flame"
	window.AnchorPoint = Vector2.new(0.5, 0.5)
	window.Position, window.Size = position, UDim2.fromOffset(width, height)
	window.BackgroundTransparency, window.ClipsDescendants, window.ZIndex = 1, true, z
	local sheet = Instance.new("ImageLabel")
	sheet.BackgroundTransparency = 1
	sheet.Size = UDim2.fromScale(grid, grid)
	sheet.Image = "rbxassetid://" .. string.format("%d", Effects.Textures[texture][1])
	sheet.ImageColor3, sheet.ImageTransparency, sheet.ZIndex = color, low, z
	sheet.Parent = window
	window.Parent = parent
	return window, function(frame: number)
		local n = math.floor(frame) % (grid * grid)
		sheet.Position = UDim2.fromScale(-(n % grid), -(n // grid))
	end
end
function Models.aura(parent: Instance, id: string, size: UDim2, position: UDim2, group: string)
	local colors = Skins.Auras[id]
	if not colors then
		return
	end
	local tall = size.Y.Offset
	local function at(x: number, y: number): UDim2
		return position + UDim2.fromOffset(x * tall, y * tall)
	end
	local glow = Instance.new("ImageLabel")
	glow.Name = "Glow"
	glow.BackgroundTransparency = 1
	glow.AnchorPoint, glow.Position, glow.Size = Vector2.new(0.5, 0.5), position, UDim2.fromOffset(tall * 1.7, tall * 1.7)
	glow.Image = "rbxassetid://" .. string.format("%d", Effects.Textures.glow[1])
	glow.ImageColor3, glow.ImageTransparency, glow.ZIndex = colors[2], 0.25, 4
	glow.Parent = parent
	local films: { { any } } = {} -- step, pictures per second, start
	local function add(texture: string, grid: number, width: number, height: number, x: number, y: number, color: Color3, low: number, z: number, speed: number, start: number)
		local _, step = film(parent, texture, grid, width * tall, height * tall, at(x, y), color, low, z)
		table.insert(films, { step, speed, start })
	end
	-- one big flame round the body, two streaks at its sides
	add("flare", 2, 1.5, 1.5, 0, -0.06, colors[3], 0.1, 4, 10, 0)
	add("flare", 2, 1.22, 1.3, 0, -0.02, colors[2], 0.05, 4, 10, 2)
	add("sides", 4, 1.35, 1.35, 0, -0.04, colors[1], 0.25, 4, 18, 0)
	-- tongues of fire at the feet, some of them in front
	for i = 1, 6 do
		local x = (i - 3.5) * 0.15
		add("lick", 4, 0.36, 0.42, x, 0.3 - math.abs(x) * 0.25, if i % 2 == 0 then colors[1] else colors[2], 0.1, if i % 3 == 0 then 6 else 4, 15 + i, i * 2.7)
	end
	local sparks: { Frame } = {}
	for i = 1, 6 do
		local spark = Instance.new("Frame")
		spark.AnchorPoint = Vector2.new(0.5, 0.5)
		spark.BackgroundColor3, spark.BorderSizePixel, spark.ZIndex = colors[1], 0, 6
		local round = Instance.new("UICorner")
		round.CornerRadius = UDim.new(0.5, 0)
		round.Parent = spark
		spark.Parent = parent
		sparks[i] = spark
	end
	local function draw(t: number)
		for _, f in films do
			f[1](t * f[2] + f[3])
		end
		glow.ImageTransparency = 0.25 + 0.1 * math.sin(t * 5)
		for i, spark in sparks do
			local q = (t * (0.4 + i * 0.03) + i * 0.37) % 1
			local wide = tall * 0.035 * (1 - q)
			spark.Size = UDim2.fromOffset(wide, wide)
			spark.Position = at(math.sin(i * 2.4) * 0.42 + math.sin(t * 2 + i) * 0.03, 0.4 - q)
			spark.BackgroundTransparency = math.clamp(q * 1.2 - 0.2, 0, 1)
		end
	end
	draw(0)
	FX.loop(group, draw)
end

return Models
