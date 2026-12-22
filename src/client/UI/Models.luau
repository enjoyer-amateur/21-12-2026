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

-- Particles don't show inside menus, so an aura is drawn there from pictures. Put it in before the avatar.
function Models.aura(parent: Instance, id: string, size: UDim2, position: UDim2, group: string)
	local colors = Skins.Auras[id]
	if not colors then
		return
	end
	local height = size.Y.Offset
	local function picture(texture: string, scale: number, y: number, color: Color3, low: number, z: number, flat: number?): ImageLabel
		local image = Instance.new("ImageLabel")
		image.BackgroundTransparency = 1
		image.AnchorPoint = Vector2.new(0.5, 0.5)
		image.Position = position + UDim2.fromOffset(0, y * height)
		image.Size = UDim2.fromOffset(height * scale, height * scale * (flat or 1))
		image.Image = "rbxassetid://" .. string.format("%d", Effects.Textures[texture][1])
		image.ImageColor3, image.ImageTransparency, image.ZIndex = color, low, z
		image.Parent = parent
		return image
	end
	local shine = picture("hit", 1.5, -0.08, colors[2], 0.35, 4)
	picture("glow", 1.7, 0, colors[2], 0.25, 4)
	picture("ring", 1, 0.42, colors[1], 0.1, 4, 0.3)
	local stars = {}
	for i = 1, 7 do
		stars[i] = picture("star", 0.2, 0, colors[1], 0, 6)
	end
	FX.loop(group, function(t)
		shine.Rotation = t * 22 % 360
		for i, star in stars do
			local q = (t * 0.45 + i * 0.37) % 1
			star.Position = position + UDim2.fromOffset(math.sin(i * 2.4) * height * 0.42, (0.45 - q * 0.95) * height)
			star.ImageTransparency = 0.1 + math.abs(q - 0.5) * 1.7
		end
	end)
end

return Models
