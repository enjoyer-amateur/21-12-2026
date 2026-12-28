--!strict
-- Puts the pieces from ReplicatedStorage.ModelAssets together: rifles, bullets, characters and lobby things.
-- The pieces are built by the server (ModelBuilder). Rifles and bullets point to +X, characters look to -Z.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Skins = require(script.Parent.Skins)

local ModelLib = {}
local HALF = CFrame.Angles(0, math.pi, 0)
local folder: Folder? = nil
local pieces: { [string]: { MeshPart } }? = nil

local function assets(): Folder
	local found = folder
	if not found then
		found = ReplicatedStorage:WaitForChild("ModelAssets", 60) :: Folder
		while #found:GetChildren() < (found:GetAttribute("Count") or 0) do -- the pieces arrive one after another
			task.wait()
		end
		folder = found
	end
	return found :: Folder
end

local function piece(name: string, color: Color3, glow: boolean?): MeshPart
	local part = (assets():WaitForChild(name) :: MeshPart):Clone()
	part.Color = color
	if glow then -- a little darker, so it glows softly and doesn't burn out
		part.Material = Enum.Material.Neon
		part.Color = color:Lerp(Color3.new(), 0.18)
	end
	part.CastShadow = not glow
	return part
end

local function put(model: Model, part: MeshPart, extra: Vector3?)
	part.CFrame = CFrame.new((part:GetAttribute("Middle") :: Vector3) + (extra or Vector3.zero))
	part.Parent = model
end

function ModelLib.rifle(id: string): Model
	local s = Skins.Rifles[id] or Skins.Rifles.classic
	local m = Instance.new("Model")
	m.Name = id
	put(m, piece("Rifle_Base_Body", s.body))
	put(m, piece("Rifle_Base_Metal", s.metal))
	put(m, piece("Rifle_Base_Scope", s.scope))
	put(m, piece("Rifle_Base_Butt", s.accent))
	put(m, piece("Rifle_Base_Lens", s.lens))
	if s.muzzle == true then
		put(m, piece("Rifle_Base_Muzzle", s.accent))
	elseif s.muzzle then
		put(m, piece("Rifle_" .. s.muzzle, s.accent))
	end
	if s.extra then
		put(m, piece("Rifle_" .. s.extra[1], s.extra[2]))
	end
	if s.glow then
		put(m, piece("Rifle_" .. s.glow[1], s.glow[2], true))
	end
	m.WorldPivot = CFrame.new(1.8, -0.1, 0)
	return m
end

function ModelLib.bullet(id: string): Model
	local s = Skins.Bullets[id] or Skins.Bullets.round
	local m = Instance.new("Model")
	m.Name = id
	put(m, piece("Bullet" .. s[1] .. "_Case", s[2]))
	put(m, piece("Bullet" .. s[1] .. "_Tip", s[3]))
	if s[4] then
		put(m, piece("Bullet" .. s[1] .. "_Glow", s[4], true))
	end
	m.WorldPivot = CFrame.new()
	return m
end

-- Things for the lobby. only: just these pieces of it. base: middle of the ground under it, front to -Z. solid: people bump into it.
function ModelLib.prop(name: string, base: CFrame, colors: { [string]: Color3 }, parent: Instance?, scale: (number | Vector3)?, solid: boolean?, only: { [string]: boolean }?): Model
	local map = pieces
	if not map then
		map = {}
		for _, part in assets():GetChildren() do
			local group = string.match(part.Name, "^(.-)_") :: string
			map[group] = map[group] or {}
			table.insert(map[group], part :: MeshPart)
		end
		pieces = map
	end
	local s = if typeof(scale) == "Vector3" then scale else Vector3.one * (scale or 1)
	local m = Instance.new("Model")
	m.Name = name
	for _, template in (map :: any)[name] do
		local suffix = string.match(template.Name, "_(.+)$") :: string
		if only and not only[suffix] then
			continue
		end
		local part = template:Clone()
		local color = colors[suffix]
		if color then
			part.Color = color
		end
		if suffix == "Glow" or suffix == "Glow2" then
			part.Material = Enum.Material.Neon
			part.CastShadow = false
		end
		part.Size = template.Size * s
		part.CFrame = base * HALF * CFrame.new((template:GetAttribute("Middle") :: Vector3) * s)
		if solid and suffix ~= "Leaves" and suffix ~= "Water" and (suffix ~= "Glow" or name == "Crystal") then
			part.CanCollide = true
			part.CanQuery = true
		end
		part.Parent = m
	end
	m.WorldPivot = base
	m.Parent = parent
	return m
end

-- A plain person in an outfit. For statues, targets and avatars that could not be loaded.
local FIGURE = {
	Torso = { Vector3.new(0, 3.2, 0) }, Neck = { Vector3.new(0, 3.2, 0) }, Cape = { Vector3.new(0, 3.2, 0) }, Gems = { Vector3.new(0, 3.2, 0) }, Back = { Vector3.new(0, 3.2, 0) },
	Hips = { Vector3.new(0, 2.2, 0) }, Tail = { Vector3.new(0, 2.2, 0) }, ArmU = { Vector3.new(1.45, 3.42, 0), Vector3.new(-1.45, 3.42, 0) }, ArmL = { Vector3.new(1.45, 2.4, 0), Vector3.new(-1.45, 2.4, 0) },
	LegU = { Vector3.new(0.5, 1.45, 0), Vector3.new(-0.5, 1.45, 0) }, LegL = { Vector3.new(0.5, 0.75, 0), Vector3.new(-0.5, 0.75, 0) }, Foot = { Vector3.new(0.5, 0, 0), Vector3.new(-0.5, 0, 0) },
	Head = { Vector3.new(0, 4.6, 0) }, Crown = { Vector3.new(0, 5, 0) },
} :: { [string]: { Vector3 } }
function ModelLib.figure(id: string): Model
	local m = Instance.new("Model")
	local s = Skins.Players[id] or Skins.Players.recruit
	local function add(template: MeshPart, at: Vector3, turned: boolean)
		local part = template:Clone()
		part.CFrame = HALF * CFrame.new(at) * (if turned then HALF else CFrame.identity) * CFrame.new(template:GetAttribute("Middle") :: Vector3)
		local zone = string.match(template.Name, "^Fit_.*_(%a)$")
		if zone then
			part.Color = s[zone] or part.Color
		end
		if zone == "G" or string.find(template.Name, "_Gems$") then
			part.Material = Enum.Material.Neon
			part.Color = if zone then part.Color:Lerp(Color3.new(), 0.18) else s.gem
		end
		part.Parent = m
	end
	add(assets():WaitForChild("Wear_Man_Head") :: MeshPart, Vector3.new(0, 4.6, 0), false)
	for side = -1, 1, 2 do
		add(assets():WaitForChild("Wear_Man_Hand") :: MeshPart, Vector3.new(side * 1.45, 1.72, 0), false)
	end
	for _, template in assets():GetChildren() do
		local kind, model, slot = string.match(template.Name, "^(%a+)_(%a+)_(%a+)")
		if (kind == "Fit" or kind == "Wear") and model == s.model then
			for i, at in FIGURE[slot :: string] do
				add(template :: MeshPart, at, i == 2 and string.sub(slot :: string, 1, 3) == "Arm")
			end
		end
	end
	m.Name = id
	m.WorldPivot = CFrame.new(0, 2.8, 0)
	return m
end

return ModelLib
