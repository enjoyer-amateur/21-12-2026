--!strict
-- Trees, bushes, flowers and real grass for the lobby. Server only.
-- The plants are free Creator Store meshes without scripts, kept in ServerStorage.Nature of the place (each one 1 stud high).
-- Without that folder the simple trees from ModelLib are used.
local ServerStorage = game:GetService("ServerStorage")
local Config = require(script.Parent.LobbyConfig)
local ModelLib = require(script.Parent.Parent.ModelLib)
local Nature = {}
local hex = Color3.fromHex

-- radius of the trunk you bump into, part of the height
local Trunk = { Fir = 0.02, Broad = 0.03, Cherry = 0.045 } :: { [string]: number }
-- crowns are solid too: from, to, radius (parts of the height). They start over your head
local Crown = {
	Fir = { { 0.35, 0.6, 0.17 }, { 0.6, 0.8, 0.14 }, { 0.8, 0.98, 0.07 } },
	Broad = { { 0.33, 0.72, 0.25 }, { 0.72, 0.92, 0.14 } },
	Cherry = { { 0.35, 0.75, 0.24 }, { 0.75, 0.92, 0.14 } },
} :: { [string]: { { number } } }

-- How wide a plant is: radius for a height of 1
-- For the foggy lobby: Ivy (hangs from its top) from 13414398302, Rubble from 9619209440
local wide: { [string]: number } = {}
function Nature.wide(kind: string): number
	if not wide[kind] then
		local store = ServerStorage:FindFirstChild("Nature")
		local template = store and store:FindFirstChild(kind) :: Model?
		local size = if template then template:GetExtentsSize() else Vector3.new(0.6, 1, 0.6)
		wide[kind] = math.max(size.X, size.Z) / 2 * 0.94
	end
	return wide[kind]
end

-- soft: you can walk into it (bushes that are hiding places). tint: colour over the picture, and nothing to bump into
function Nature.plant(parent: Instance, kind: string, base: CFrame, height: number, soft: boolean?, tint: Color3?)
	local store = ServerStorage:FindFirstChild("Nature")
	local template = store and store:FindFirstChild(kind) :: Model?
	if template then
		local m = template:Clone()
		m:ScaleTo(template:GetScale() * height)
		m:PivotTo(base)
		for _, p in m:GetDescendants() do
			if p:IsA("BasePart") then
				p.CastShadow = Trunk[kind] ~= nil or kind == "Rubble"
				p.CanCollide, p.CanQuery, p.CanTouch = false, false, false
				if tint and p.Name ~= "Trunk" then
					local skin = p:FindFirstChildOfClass("SurfaceAppearance")
					if skin then
						skin.Color = tint
					else
						p.Color = tint
					end
				end
			end
		end
		m.Parent = parent
	elseif Trunk[kind] then
		local leaves = if kind == "Cherry" then hex("ff9fc4") elseif kind == "Fir" then hex("3f9a63") else hex("66bd54")
		ModelLib.prop(if kind == "Fir" then "Pine" else "Tree", base, { Trunk = hex("8a5d3c"), Leaves = leaves }, parent, height / 17)
	elseif kind == "Bush" or kind == "RedBush" then
		ModelLib.prop("Bush", base, { Leaves = if kind == "Bush" then hex("66bd54") else hex("ff7a9a") }, parent, height / 3.5)
	end
	if tint then
		return
	end
	local function stop(from: number, to: number, radius: number, name: string)
		local block = Instance.new("Part")
		block.Name = name
		block.Shape = Enum.PartType.Cylinder
		block.Size = Vector3.new(height * (to - from), height * radius * 2, height * radius * 2)
		block.CFrame = base * CFrame.new(0, height * (from + to) / 2, 0) * CFrame.Angles(0, 0, math.pi / 2)
		block.Transparency = 1
		block.Anchored, block.CanTouch, block.CastShadow = true, false, false
		block.Parent = parent
	end
	if Trunk[kind] then
		stop(0, 0.5, Trunk[kind], "Trunk")
		for _, c in Crown[kind] do
			stop(c[1], c[2], c[3], "Crown")
		end
	elseif (kind == "Bush" or kind == "RedBush") and not soft then
		-- straight sides: a character walks up everything round and low
		stop(0, math.max(0.9, 2.7 / height), 0.58, "BushBlock")
	end
end

-- Terrain grass on the free ground between the paths. free(x, z): is this spot allowed (seen from the middle)
function Nature.grass(radius: number, free: (number, number) -> boolean)
	local terrain = workspace.Terrain
	local cells = math.ceil(radius / 4)
	local o = Config.Origin
	local low = Vector3.new(o.X - cells * 4, o.Y - 8, o.Z - cells * 4)
	local region = Region3.new(low, low + Vector3.new(cells * 8, 8, cells * 8))
	local materials, amounts = {}, {}
	for x = 1, cells * 2 do
		materials[x], amounts[x] = { {}, {} }, { {}, {} }
		for z = 1, cells * 2 do
			local ok = free((x - 0.5 - cells) * 4, (z - 0.5 - cells) * 4)
			materials[x][1][z] = if ok then Enum.Material.Grass else Enum.Material.Air
			amounts[x][1][z] = if ok then 1 else 0
			materials[x][2][z] = if ok then Enum.Material.Grass else Enum.Material.Air
			amounts[x][2][z] = if ok then Config.GrassFill else 0
		end
	end
	terrain:WriteVoxels(region, 4, materials, amounts)
	terrain:SetMaterialColor(Enum.Material.Grass, hex("6fb04a"))
end

-- Earth banks from a height map. x and z from the middle of the lobby, height(x, z): how high, nil = leave it empty
function Nature.hills(x0: number, x1: number, z0: number, z1: number, height: (number, number) -> number?)
	local terrain = workspace.Terrain
	local o, low, layers = Config.Origin, -36, 18
	local nx, nz = (x1 - x0) // 4, (z1 - z0) // 4
	local materials, amounts = {}, {}
	for i = 1, nx do
		materials[i], amounts[i] = {}, {}
		for y = 1, layers do
			materials[i][y], amounts[i][y] = table.create(nz, Enum.Material.Air), table.create(nz, 0)
		end
		for k = 1, nz do
			local h = height(x0 + (i - 0.5) * 4, z0 + (k - 0.5) * 4)
			if h then
				for y = 1, layers do
					local fill = math.clamp((h - (low + (y - 1) * 4) - 2) / 4, 0, 1)
					if fill > 0 then
						materials[i][y][k], amounts[i][y][k] = Enum.Material.Grass, fill
					end
				end
			end
		end
	end
	local from = Vector3.new(o.X + x0, o.Y + low, o.Z + z0)
	terrain:WriteVoxels(Region3.new(from, from + Vector3.new(nx * 4, layers * 4, nz * 4)), 4, materials, amounts)
end

return Nature
