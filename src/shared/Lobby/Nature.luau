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

function Nature.plant(parent: Instance, kind: string, base: CFrame, height: number)
	local store = ServerStorage:FindFirstChild("Nature")
	local template = store and store:FindFirstChild(kind) :: Model?
	if template then
		local m = template:Clone()
		m:ScaleTo(template:GetScale() * height)
		m:PivotTo(base)
		for _, p in m:GetDescendants() do
			if p:IsA("BasePart") then
				p.CastShadow = Trunk[kind] ~= nil
			end
		end
		m.Parent = parent
	elseif Trunk[kind] then
		local leaves = if kind == "Cherry" then hex("ff9fc4") elseif kind == "Fir" then hex("3f9a63") else hex("66bd54")
		ModelLib.prop(if kind == "Fir" then "Pine" else "Tree", base, { Trunk = hex("8a5d3c"), Leaves = leaves }, parent, height / 17)
	elseif kind == "Bush" or kind == "RedBush" then
		ModelLib.prop("Bush", base, { Leaves = if kind == "Bush" then hex("66bd54") else hex("ff7a9a") }, parent, height / 3.5)
	end
	if Trunk[kind] then
		local stop = Instance.new("Part")
		stop.Name = "Trunk"
		stop.Shape = Enum.PartType.Cylinder
		stop.Size = Vector3.new(height * 0.5, height * Trunk[kind] * 2, height * Trunk[kind] * 2)
		stop.CFrame = base * CFrame.new(0, height * 0.25, 0) * CFrame.Angles(0, 0, math.pi / 2)
		stop.Transparency = 1
		stop.Anchored = true
		stop.CastShadow = false
		stop.Parent = parent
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

return Nature
