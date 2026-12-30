--!strict
-- Puts the pieces from ReplicatedStorage.ModelAssets together: rifles, bullets, characters and lobby things.
-- The pieces are built by the server (ModelBuilder). Rifles and bullets point to +X, characters look to -Z.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Skins = require(script.Parent.Skins)

local ModelLib = {}
local HALF = CFrame.Angles(0, math.pi, 0)
local folder: Folder? = nil

-- The pieces arrive one after another while the game starts. A family is one thing with all its pieces ("Table", "Wear_Judge").
-- The folder knows how many pieces each family has (attribute N_<family>), so everybody waits only for what he needs.
local families: { [string]: { MeshPart } } = {}
function ModelLib.familyOf(name: string): string
	local kind, model = string.match(name, "^(%a+)_(%a+)_")
	if kind == "Wear" then
		return kind .. "_" .. (model :: string)
	end
	return string.match(name, "^(.-)_") or name
end
local function assets(): Folder
	local found = folder
	if not found then
		found = ReplicatedStorage:WaitForChild("ModelAssets", 60) :: Folder
		if folder then -- somebody else was faster while we waited
			return folder :: Folder
		end
		folder = found
		local function sort(part: Instance)
			local name = ModelLib.familyOf(part.Name)
			local list = families[name] or {}
			families[name] = list
			table.insert(list, part :: MeshPart)
		end;
		(found :: Folder).ChildAdded:Connect(sort)
		for _, part in (found :: Folder):GetChildren() do
			sort(part)
		end
	end
	return found :: Folder
end
function ModelLib.family(name: string): { MeshPart }
	local from = assets()
	while #(families[name] or {}) < (from:GetAttribute("N_" .. name) or 0) do
		task.wait()
	end
	return families[name] or {}
end

local function piece(name: string, color: Color3, glow: boolean?): MeshPart
	local part = (assets():WaitForChild(name, 90) :: MeshPart):Clone()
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
	for _, part in m:GetChildren() do -- used steel instead of smooth plastic (server/MapLooks)
		if part.Name == "Rifle_Base_Metal" or part.Name == "Rifle_Base_Scope" then
			ModelLib.coat(part :: BasePart, "MpSteel")
		end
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

-- Puts a store texture of the lobby (server/ArchiveLooks) on a part
function ModelLib.coat(part: BasePart, name: string)
	local look = game:GetService("MaterialService"):FindFirstChild(name) :: MaterialVariant?
	if look then
		part.Material = look.BaseMaterial
		part.MaterialVariant = look.Name
	end
end
-- ... or on the parts of a model: { Base = "ArcGrime" }
function ModelLib.wear(model: Instance, looks: { [string]: string })
	for _, part in model:GetDescendants() do
		local name = part:IsA("BasePart") and looks[string.match(part.Name, "_(.+)$") or part.Name]
		if name then
			ModelLib.coat(part :: BasePart, name)
		end
	end
end

-- Things for the lobby. only: just these pieces of it. base: middle of the ground under it, front to -Z. solid: people bump into it.
function ModelLib.prop(name: string, base: CFrame, colors: { [string]: Color3 }, parent: Instance?, scale: (number | Vector3)?, solid: boolean?, only: { [string]: boolean }?): Model
	local list = ModelLib.family(name)
	local s = if typeof(scale) == "Vector3" then scale else Vector3.one * (scale or 1)
	local m = Instance.new("Model")
	m.Name = name
	for _, template in list do
		local suffix = string.match(template.Name, "_(.+)$") :: string
		if only and not only[suffix] then
			continue
		end
		local part = template:Clone()
		local color = colors[suffix]
		if color then
			part.Color = if suffix == "Glow" and string.sub(name, 1, 3) == "Arc" then color:Lerp(Color3.new(), 0.36) else color -- old lamps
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

-- The clothes of an outfit together with the plain black ones under it. A piece is called Wear_<model>_<slot> or Wear_<model>_<slot>_<surface>
export type Cloth = { template: MeshPart, slot: string, surface: string }
function ModelLib.clothes(skin: any): { Cloth }
	local list: { Cloth }, own: { [string]: boolean } = {}, {}
	for _, model in { skin.model, Skins.Base } do
		for _, template in ModelLib.family("Wear_" .. model) do
			local slot, surface = string.match(template.Name, "^%a+_%a+_(%a+)_?(%a*)")
			if model == skin.model then
				own[slot :: string] = true
			elseif (skin.bare and slot == "Neck") or (own[slot :: string] and (slot == "ArmU" or slot == "ArmL")) then
				continue
			end
			table.insert(list, { template = template, slot = slot :: string, surface = surface :: string })
		end
	end
	return list
end
-- Surfaces: cloth, M metal, G glows, S fur. Small things throw no shadow, that saves a lot.
function ModelLib.surface(part: BasePart, surface: string)
	part.CastShadow = surface == ""
	if surface == "G" then
		part.Material = Enum.Material.Neon
		part.Color = Color3.new(0.82, 0.82, 0.82) -- glows softly and doesn't burn out
	elseif surface == "M" then
		part.Material, part.Reflectance = Enum.Material.SmoothPlastic, 0.12
	else
		part.Material = if surface == "S" then Enum.Material.SmoothPlastic else Enum.Material.Fabric
	end
end

-- A plain person in an outfit. For statues, targets and avatars that could not be loaded.
local v3 = Vector3.new
local FIGURE = {
	Torso = { v3(0, 3.2, 0) }, Neck = { v3(0, 3.2, 0) }, Cape = { v3(0, 3.2, 0) }, Ring = { v3(0, 3.2, 0) }, Float = { v3(0, 3.2, 0) }, Hips = { v3(0, 2.2, 0) }, Tail = { v3(0, 2.2, 0) },
	ArmU = { v3(1.45, 3.42, 0), v3(-1.45, 3.42, 0) }, ArmL = { v3(1.45, 2.4, 0), v3(-1.45, 2.4, 0) }, ArmUL = { v3(1.45, 3.42, 0) }, ArmLL = { v3(1.45, 2.4, 0) }, ArmUR = { v3(-1.45, 3.42, 0) }, ArmLR = { v3(-1.45, 2.4, 0) },
	LegU = { v3(0.5, 1.45, 0), v3(-0.5, 1.45, 0) }, LegL = { v3(0.5, 0.75, 0), v3(-0.5, 0.75, 0) }, Foot = { v3(0.5, 0, 0), v3(-0.5, 0, 0) },
	Hood = { v3(0, 4.6, 0) }, Halo = { v3(0, 4.6, 0) }, Crown = { v3(0, 4.6, 0) },
} :: { [string]: { Vector3 } }
function ModelLib.figure(id: string): Model
	local m = Instance.new("Model")
	local s = Skins.Players[id] or Skins.Players.blazer
	local function add(template: MeshPart, at: Vector3, turned: boolean): BasePart
		local part = template:Clone()
		part.CFrame = HALF * CFrame.new(at) * (if turned then HALF else CFrame.identity) * CFrame.new(template:GetAttribute("Middle") :: Vector3)
		part.Parent = m
		return part
	end
	add(assets():WaitForChild("Wear_Man_Head") :: MeshPart, v3(0, 4.6, 0), false)
	for side = -1, 1, 2 do
		add(assets():WaitForChild("Wear_Man_Hand") :: MeshPart, v3(side * 1.45, 1.72, 0), false)
	end
	for _, piece in ModelLib.clothes(s) do
		for i, at in FIGURE[piece.slot] do
			ModelLib.surface(add(piece.template, at, i == 2 and string.sub(piece.slot, 1, 3) == "Arm"), piece.surface)
		end
	end
	m.Name = id
	m.WorldPivot = CFrame.new(0, 2.8, 0)
	return m
end

return ModelLib
