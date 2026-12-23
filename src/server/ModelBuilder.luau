--!strict
-- Builds every 3D model of the game once, when the server starts, and puts the pieces into ReplicatedStorage.ModelAssets.
-- The shapes come from Sculta (tools/models). Needs "Allow Mesh / Image APIs" in the game's security settings.
local AssetService = game:GetService("AssetService")
local EncodingService = game:GetService("EncodingService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Data = script.Parent.ModelData
-- Surfaces of the buildings and the landscape. Their colours are inside the model, the material adds the grain.
local M = Enum.Material
local SURFACE: { [string]: { any } } = {
	Wood = { M.Wood, 0 }, Pave = { M.Concrete, 0 }, Stone = { M.Concrete, 0 }, Rock = { M.Rock, 0 }, Leaf = { M.LeafyGrass, 0 }, Cloth = { M.Fabric, 0 },
	Gold = { M.SmoothPlastic, 0.12 }, Metal = { M.SmoothPlastic, 0.06 }, Glass = { M.Glass, 0, 0.6 },
	Water = { M.SmoothPlastic, 0.15, 0.25 }, Fall = { M.SmoothPlastic, 0.05, 0.5 }, Strip = { M.Neon, 0 },
}
local Builder = {}

function Builder.read(from: Instance): (buffer, any)
	local Data = from :: any
	local index = require(Data.Index) :: any
	local text = {}
	for i = 1, index.Files do
		text[i] = (require :: any)(Data["Data" .. i])
	end
	local packed = EncodingService:Base64Decode(buffer.fromstring(table.concat(text)))
	return EncodingService:DecompressBuffer(packed, Enum.CompressionAlgorithm.Zstd), index
end

-- Clothes: every point has its own normal and colour. Numbers are stored as the difference to the one before.
local function cloth(raw: buffer, row: any, mesh: EditableMesh)
	local _, at, points, _, faces, _, size = table.unpack(row)
	local function u16(count: number): { number }
		local list, sum = table.create(count), 0
		for i = 1, count do
			sum = (sum + buffer.readu16(raw, at)) % 65536
			list[i] = sum
			at += 2
		end
		return list
	end
	local function u8(count: number): { number }
		local list, sum = table.create(count), 0
		for i = 1, count do
			sum = (sum + buffer.readu8(raw, at)) % 256
			list[i] = sum
			at += 1
		end
		return list
	end
	local x, y, z = u16(points), u16(points), u16(points)
	local nx, ny, nz = u8(points), u8(points), u8(points)
	local cr, cg, cb = u8(points), u8(points), u8(points)
	local a, b, c = u16(faces), u16(faces), u16(faces)
	local function signed(v: number): number
		return if v > 127 then v - 256 else v
	end
	local positions, directions, colors, alphas = table.create(points), table.create(points), table.create(points), table.create(points, 1)
	for i = 1, points do
		positions[i] = Vector3.new(x[i] / 65535 - 0.5, y[i] / 65535 - 0.5, z[i] / 65535 - 0.5) * size
		local n = Vector3.new(signed(nx[i]), signed(ny[i]), signed(nz[i]))
		directions[i] = if n.Magnitude > 0 then n.Unit else Vector3.yAxis
		colors[i] = Color3.fromRGB(cr[i], cg[i], cb[i])
	end
	local v = mesh:BatchAdd(Enum.MeshAttribute.Vertex, positions)
	local n = mesh:BatchAdd(Enum.MeshAttribute.Normal, directions)
	local k = (mesh :: any):BatchAdd(Enum.MeshAttribute.Color, colors, alphas)
	local corners, normals, tints = table.create(faces), table.create(faces), table.create(faces)
	for i = 1, faces do
		local p, q, o = a[i] + 1, b[i] + 1, c[i] + 1
		corners[i], normals[i], tints[i] = { v[p], v[q], v[o] }, { n[p], n[q], n[o] }, { k[p], k[q], k[o] }
	end
	local f = mesh:BatchAdd(Enum.MeshAttribute.Face, corners)
	mesh:BatchSetFaceAttributes(f, normals)
	mesh:BatchSetFaceAttributes(f, tints)
end

local function plain(raw: buffer, row: any, mesh: EditableMesh)
	local _, at, points, normals, faces, _, size = table.unpack(row)
	local positions, directions = table.create(points), table.create(normals)
	for i = 1, points do
		positions[i] = Vector3.new(buffer.readu16(raw, at) / 65535 - 0.5, buffer.readu16(raw, at + 2) / 65535 - 0.5, buffer.readu16(raw, at + 4) / 65535 - 0.5) * size
		at += 6
	end
	for i = 1, normals do
		local n = Vector3.new(buffer.readi8(raw, at), buffer.readi8(raw, at + 1), buffer.readi8(raw, at + 2))
		directions[i] = if n.Magnitude > 0 then n.Unit else Vector3.yAxis
		at += 3
	end
	local v = mesh:BatchAdd(Enum.MeshAttribute.Vertex, positions)
	local n = mesh:BatchAdd(Enum.MeshAttribute.Normal, directions)
	local corners, corner = table.create(faces), table.create(faces)
	for i = 1, faces do
		corners[i] = { v[buffer.readu16(raw, at) + 1], v[buffer.readu16(raw, at + 2) + 1], v[buffer.readu16(raw, at + 4) + 1] }
		at += 6
	end
	for i = 1, faces do
		corner[i] = { n[buffer.readu16(raw, at) + 1], n[buffer.readu16(raw, at + 2) + 1], n[buffer.readu16(raw, at + 4) + 1] }
		at += 6
	end
	mesh:BatchSetFaceAttributes(mesh:BatchAdd(Enum.MeshAttribute.Face, corners), corner)
end

-- Things you bump into get the exact shape of their model. Everything else only has a box, which is never used:
-- buildings bring their own list of blocks (LobbyData.Solids, map data "Shapes")
local EXACT = { Crystal_Rock = true, Crystal_Glow = true, Table_Base = true, Table_Panel = true } :: { [string]: boolean }
local function exact(name: string): boolean
	return EXACT[name] or string.find(name, "^LandHedge") ~= nil or string.find(name, "^LandBoulder") ~= nil
end

-- precise: the piece is solid and needs its exact shape
local function build(raw: buffer, row: any, precise: boolean?): MeshPart
	local name, middle, size = row[1], row[6], row[7]
	local mesh = AssetService:CreateEditableMesh()
	if row[4] < 0 then
		cloth(raw, row, mesh)
	else
		plain(raw, row, mesh)
	end
	local result, content = AssetService:CreateDataModelContentAsync(Content.fromObject(mesh))
	if result ~= Enum.CreateContentResult.Success then
		error("mesh content: " .. result.Name)
	end
	local part = AssetService:CreateMeshPartAsync(content, { CollisionFidelity = if precise or exact(name) then Enum.CollisionFidelity.PreciseConvexDecomposition else Enum.CollisionFidelity.Box, RenderFidelity = Enum.RenderFidelity.Precise })
	mesh:Destroy()
	part.Name = name
	part.Size = size
	part.Anchored = true
	part.CanCollide = false
	part.CanQuery = false
	part.CanTouch = false
	part.Material = Enum.Material.SmoothPlastic
	part.Color = Color3.new(1, 1, 1) -- clothes have their colours inside
	local family, zone = string.match(name, "^(%u%l+)%w*_(%w+)$")
	if (family == "House" or family == "Land") and SURFACE[zone :: string] then
		part.Material, part.Reflectance = SURFACE[zone :: string][1], SURFACE[zone :: string][2]
		part.Transparency = SURFACE[zone :: string][3] or 0
	end
	part:SetAttribute("Middle", middle)
	return part
end

Builder.piece = build
function Builder.build(): Folder
	local folder = Instance.new("Folder")
	folder.Name = "ModelAssets"
	local raw, index = Builder.read(Data)
	local problems, open, rest = 0, #index.Meshes, os.clock()
	for _, row in index.Meshes do
		if os.clock() - rest > 0.03 then -- let the server breathe
			task.wait()
			rest = os.clock()
		end
		task.spawn(function() -- all at once, waiting for each one would take seconds
			local ok, part = pcall(build, raw, row)
			if ok then
				part.Parent = folder
			else
				problems += 1
				warn("Model " .. row[1] .. " could not be built: " .. tostring(part))
			end
			open -= 1
		end)
	end
	while open > 0 do
		task.wait()
	end
	folder:SetAttribute("Count", #index.Meshes - problems)
	folder.Parent = ReplicatedStorage
	return folder
end

return Builder
