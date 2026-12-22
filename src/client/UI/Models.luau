--!strict
-- Small 3D previews built from parts: rifles, a bullet and player skins. Stand-ins until the real models are made.
local FX = require(script.Parent.FX)
local Models = {}

local function part(model: Model, size: Vector3, position: Vector3, color: Color3, shape: Enum.PartType?): Part
	local p = Instance.new("Part")
	p.Anchored = true
	p.Size = size
	p.CFrame = CFrame.new(position)
	p.Color = color
	p.Material = Enum.Material.SmoothPlastic
	if shape then
		p.Shape = shape
	end
	p.Parent = model
	return p
end

function Models.rifle(colors: { Color3 }): Model
	local m = Instance.new("Model")
	local body, accent, metal = colors[1], colors[2], colors[3]
	local v = Vector3.new
	local cylinder = Enum.PartType.Cylinder
	part(m, v(3.2, 0.62, 0.5), v(0, 0, 0), body) -- receiver
	part(m, v(2.4, 0.42, 0.44), v(2.6, 0.02, 0), body) -- fore-end
	part(m, v(2.4, 0.14, 0.5), v(2.6, -0.2, 0), accent)
	part(m, v(3.6, 0.2, 0.2), v(5.4, 0.14, 0), metal, cylinder) -- barrel
	part(m, v(0.7, 0.36, 0.36), v(7.3, 0.14, 0), accent, cylinder) -- muzzle
	part(m, v(1.5, 0.5, 0.44), v(-2.2, -0.12, 0), body) -- stock
	part(m, v(1.1, 0.34, 0.46), v(-2.2, 0.28, 0), accent)
	part(m, v(0.5, 1.05, 0.46), v(-3.1, -0.22, 0), body)
	part(m, v(0.22, 1.1, 0.5), v(-3.42, -0.22, 0), metal)
	local grip = part(m, v(0.42, 0.95, 0.4), v(-0.95, -0.7, 0), metal)
	grip.CFrame *= CFrame.Angles(0, 0, math.rad(-18))
	part(m, v(0.7, 0.75, 0.36), v(0.7, -0.62, 0), metal) -- magazine
	part(m, v(2.7, 0.42, 0.42), v(0.3, 0.86, 0), metal, cylinder) -- scope
	part(m, v(0.5, 0.62, 0.62), v(1.75, 0.86, 0), accent, cylinder)
	part(m, v(0.4, 0.54, 0.54), v(-1.1, 0.86, 0), accent, cylinder)
	part(m, v(0.24, 0.34, 0.3), v(-0.4, 0.46, 0), metal)
	part(m, v(0.24, 0.34, 0.3), v(0.95, 0.46, 0), metal)
	part(m, v(0.16, 0.16, 0.7), v(-0.7, 0.12, 0.42), metal) -- bolt
	for _, z in { -0.34, 0.34 } do
		local leg = part(m, v(0.13, 1.25, 0.13), v(3.5, -0.72, z), metal)
		leg.CFrame *= CFrame.Angles(math.rad(if z > 0 then -16 else 16), 0, 0)
	end
	return m
end

function Models.bullet(): Model
	local m = Instance.new("Model")
	local brass, tip = Color3.fromHex("ffb833"), Color3.fromHex("d9703a")
	part(m, Vector3.new(2.2, 1.1, 1.1), Vector3.new(-0.6, 0, 0), brass, Enum.PartType.Cylinder)
	part(m, Vector3.new(0.25, 1.3, 1.3), Vector3.new(-1.75, 0, 0), Color3.fromHex("c98518"), Enum.PartType.Cylinder)
	part(m, Vector3.new(0.7, 0.95, 0.95), Vector3.new(0.8, 0, 0), tip, Enum.PartType.Cylinder)
	part(m, Vector3.new(0.95, 0.95, 0.95), Vector3.new(1.15, 0, 0), tip, Enum.PartType.Ball)
	return m
end

function Models.player(colors: { Color3 }): Model
	local m = Instance.new("Model")
	local v = Vector3.new
	local skin, shirt, legs, hat = colors[1], colors[2], colors[3], colors[4]
	part(m, v(0.95, 2, 1), v(-0.5, 1, 0), legs)
	part(m, v(0.95, 2, 1), v(0.5, 1, 0), legs)
	part(m, v(2, 2, 1), v(0, 3, 0), shirt)
	part(m, v(0.95, 1.4, 1), v(-1.5, 3.3, 0), shirt)
	part(m, v(0.95, 1.4, 1), v(1.5, 3.3, 0), shirt)
	part(m, v(0.95, 0.6, 1), v(-1.5, 2.3, 0), skin)
	part(m, v(0.95, 0.6, 1), v(1.5, 2.3, 0), skin)
	part(m, v(1.25, 1.2, 1.2), v(0, 4.6, 0), skin)
	part(m, v(1.4, 0.45, 1.35), v(0, 5.3, 0), hat)
	part(m, v(1.4, 0.16, 0.6), v(0, 5.1, -0.9), hat)
	for _, x in { -0.26, 0.26 } do
		part(m, v(0.16, 0.28, 0.06), v(x, 4.68, -0.62), Color3.new(0.08, 0.08, 0.1))
	end
	return m
end

-- Shows a model in a frame. turn = degrees per second (0 = still)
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
	model.Parent = view
	local center, bounds = model:GetBoundingBox()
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
		camera.CFrame = CFrame.new(center.Position) * CFrame.Angles(0, angle, 0) * CFrame.Angles(math.rad(-9), 0, 0) * CFrame.new(0, 0, distance)
	end
	local start = math.rad(yaw or 0)
	place(start)
	view:GetPropertyChangedSignal("AbsoluteSize"):Connect(function()
		place(start)
	end)
	local stop: (() -> ())? = nil
	if turn > 0 then
		stop = FX.loop(group, function(t)
			if view.Parent then
				place(start + math.rad(t * turn % 360))
			end
		end)
	end
	return view, stop
end

return Models
