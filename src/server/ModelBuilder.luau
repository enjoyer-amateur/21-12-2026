--!strict
-- Builds every 3D model of the game once, when the server starts, and puts the pieces into ReplicatedStorage.ModelAssets.
-- The shapes come from Sculta (tools/models). Needs "Allow Mesh / Image APIs" in the game's security settings.
local AssetService = game:GetService("AssetService")
local EncodingService = game:GetService("EncodingService")
local MaterialService = game:GetService("MaterialService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local ModelLib = require(Shared:WaitForChild("ModelLib"))
local Skins = require(Shared:WaitForChild("Skins")) :: any
local Data = script.Parent.ModelData
local Looks = require(script.Parent.ArchiveLooks)
-- Surfaces of the buildings and the landscape. Their colours are inside the model, the material adds the grain.
local M = Enum.Material
local SURFACE: { [string]: { any } } = {
	Wood = { M.Wood, 0 }, Pave = { M.Concrete, 0 }, Stone = { M.Concrete, 0 }, Rock = { M.Rock, 0 }, Leaf = { M.LeafyGrass, 0 }, Cloth = { M.Fabric, 0 },
	Gold = { M.SmoothPlastic, 0.12 }, Metal = { M.SmoothPlastic, 0.06 }, Glass = { M.Glass, 0, 0.6 },
	Water = { M.SmoothPlastic, 0.15, 0.25 }, Fall = { M.SmoothPlastic, 0.05, 0.5 }, Strip = { M.Neon, 0 },
}
-- THE ARCHIVE (tools/models/lobby5). material, reflection, see-through, colour over the painted one.
-- Stone, metal, wood, cloth and leaves get their store texture from ArchiveLooks, the material here is only the spare one.
-- The lights are old and weak: the fourth number says how much of their colour is left
local ARCHIVE: { [string]: { any } } = {
	Stone = { M.Concrete, 0 }, Trim = { M.Concrete, 0 }, Gold = { M.Metal, 0 }, Wood = { M.Wood, 0 }, Cloth = { M.Fabric, 0 }, Leaf = { M.Grass, 0 },
	Floor = { M.Slate, 0.03 }, Base = { M.Rock, 0 }, Mirror = { M.SmoothPlastic, 0.2, 0, 0.7 }, Glass = { M.SmoothPlastic, 0.06, 0.84 }, Liquid = { M.Neon, 0, 0.45, 0.7 },
	Glow = { M.Neon, 0, 0, 0.6 }, Sign = { M.Neon, 0, 0, 0.74 }, Strip = { M.Neon, 0, 0, 0.6 }, Gem = { M.Neon, 0, 0, 0.55 }, Cloud = { M.SmoothPlastic, 0 }, Sky = { M.Neon, 0 }, Main = { M.SmoothPlastic, 0 },
}
-- Only these throw a shadow, everything else would cost a lot and nobody would see it
local SHADOW = { ArcArmory = true, ArcLab = true, ArcStudio = true, ArcRange = true, ArcRanks = true, ArcDaily = true, ArcBank = true, ArcClaw = true, ArcCapsule = true, ArcStage = true, ArcCypress = true, ArcDebrisB = true, ArcDebrisC = true, ArcDebrisD = true } :: { [string]: boolean }
-- The client makes these (LobbyLife), nobody waits for them
local LATER = { ArcRuinA = true, ArcRuinB = true, ArcRuinC = true, ArcChain = true, ArcFlagA = true, ArcFlagB = true, ArcFlagC = true, ArcFlagD = true, ArcTowerA = true, ArcTowerB = true, ArcIsle = true, ArcRockA = true, ArcRockB = true, ArcRockC = true, ArcWords = true, ArcBook = true, ArcPage = true, ArcHalo = true, ArcCup = true, ArcCupRing = true, ArcOrbit = true } :: { [string]: boolean }
local Builder = {}

-- The store textures are MaterialVariants in MaterialService of the place. A running game may not make them, only Studio may:
-- after a change in ArchiveLooks run tools/models/lobby5/materials.luau in the command bar and save the place
local function materials()
	for name in Looks.Materials do
		if not MaterialService:FindFirstChild(name) then
			warn("The texture " .. name .. " is missing in MaterialService, the lobby looks plain")
		end
	end
end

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

-- How a map piece is painted over: gain = brighter, because its texture is grey. dirty = dark at the foot and stained (server/MapLooks)
export type Tone = { gain: Vector3, dirty: boolean }
local function paint(tone: Tone, positions: { Vector3 }, colors: { Color3 }, size: Vector3, foot: number)
	local g = tone.gain
	local dirt = tone.dirty and size.Y > 1.2
	local reach = math.min(size.Y * 0.8, 4)
	for i, c in colors do
		local k = 1
		if dirt then
			local p = positions[i]
			local up = foot + p.Y + size.Y / 2 -- how high over the ground
			k = 0.6 + 0.4 * math.clamp(up / reach, 0, 1) ^ 0.7
			k *= 1 - 0.2 * math.clamp(math.noise(p.X * 0.31, p.Y * 0.13, p.Z * 0.31) + 0.25, 0, 1) -- long stains
		end
		colors[i] = Color3.new(math.min(c.R * g.X * k, 1), math.min(c.G * g.Y * k, 1), math.min(c.B * g.Z * k, 1))
	end
end

-- Clothes: every point has its own normal and colour. Numbers are stored as the difference to the one before.
local function cloth(raw: buffer, row: any, mesh: EditableMesh, tone: Tone?)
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
	if tone then
		paint(tone, positions, colors, size, row[6].Y - size.Y / 2)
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
local function build(raw: buffer, row: any, precise: boolean?, tone: Tone?): MeshPart
	local name, middle, size = row[1], row[6], row[7]
	local mesh = AssetService:CreateEditableMesh()
	if row[4] < 0 then
		cloth(raw, row, mesh, tone)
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
	if family == "Arc" and ARCHIVE[zone :: string] then
		local look = ARCHIVE[zone :: string]
		part.Material, part.Reflectance, part.Transparency = look[1], look[2], look[3] or 0
		if look[4] then
			part.Color = Color3.new(look[4], look[4], look[4])
		end
		local texture = Looks.Pieces[name]
		if texture and MaterialService:FindFirstChild(texture) then
			part.Material = (Enum.Material :: any)[Looks.Materials[texture][1]]
			part.MaterialVariant = texture
		end
		part.CastShadow = SHADOW[string.match(name, "^(.-)_") :: string] == true and zone ~= "Glow" and zone ~= "Sign" and zone ~= "Glass" and zone ~= "Liquid" and zone ~= "Gem" and zone ~= "Strip"
	end
	part:SetAttribute("Middle", middle)
	return part
end

Builder.piece = build
-- Roblox needs about 20 ms for every model, no matter how small. So the order counts:
-- 1 the lobby itself, 2 what stands near the start (crates, special offers), 3 everything else while people already play.
local FIRST = { Wear_Man = true } :: { [string]: boolean }
local SOON = { ["Wear_" .. Skins.Base] = true } :: { [string]: boolean } -- the clothes of the special offers and what everybody wears under them
for _, set in Skins.Sets do
	SOON["Wear_" .. Skins.Players[set].model] = true
end
local function rank(name: string, family: string): number
	if FIRST[family] then
		return 1
	elseif LATER[family] then
		return 2
	end
	local kind = string.match(family, "^%a+") :: string
	if kind == "Crate" or kind == "HandL" or kind == "HandR" then
		return 2
	elseif kind == "Zone" then
		return 2
	elseif kind == "Wear" then
		return if SOON[family] then 2 else 3
	elseif kind == "Rifle" then
		return if string.find(name, "^Rifle_Base") then 2 else 3
	elseif kind == "Bullet" then
		return 3
	end
	return 1
end

-- Starts the work and comes back at once. Whoever needs a thing waits for it (ModelLib.family).
function Builder.build(): Folder
	materials()
	local folder = Instance.new("Folder")
	folder.Name = "ModelAssets"
	local raw, index = Builder.read(Data)
	local groups: { { any } } = { {}, {}, {} }
	local counts: { [string]: number } = {}
	for _, row in index.Meshes do
		local family = ModelLib.familyOf(row[1])
		counts[family] = (counts[family] or 0) + 1
		table.insert(groups[rank(row[1], family)], row)
	end
	for family, count in counts do
		folder:SetAttribute("N_" .. family, count)
	end
	folder:SetAttribute("Count", #index.Meshes)
	folder.Parent = ReplicatedStorage
	task.spawn(function()
		for number, group in groups do
			local open, rest = #group, os.clock()
			for _, row in group do
				if os.clock() - rest > (if number == 1 then 0.1 else 0.012) then -- let the server breathe
					task.wait()
					rest = os.clock()
				end
				task.spawn(function() -- all at once, waiting for each one would take longer
					local ok, part = pcall(build, raw, row)
					if ok then
						part.Parent = folder
					else
						warn("Model " .. row[1] .. " could not be built: " .. tostring(part))
						local family = "N_" .. ModelLib.familyOf(row[1])
						folder:SetAttribute(family, (folder:GetAttribute(family) :: number) - 1) -- nobody waits for it for ever
					end
					open -= 1
				end)
			end
			while open > 0 do
				if number == 1 then
					workspace:SetAttribute("BootStep", 0.9 * (1 - open / #group))
				end
				task.wait()
			end
			workspace:SetAttribute("BootGroup", number)
		end
	end)
	return folder
end

return Builder
