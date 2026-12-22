--!strict
-- Puts an outfit on any character: smooth clothes over the body, the head, hair and hands stay the player's own.
-- Every piece sits on one body part and takes over its size, so it fits slim and wide avatars.
-- The body under the clothes is hidden (only on this screen), otherwise its corners would look through.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Skins = require(script.Parent.Skins)

local Outfits = {}
local HALF = CFrame.Angles(0, math.pi, 0) -- the models look to +Z, characters to -Z

-- piece -> body parts, size of the body part it was drawn for. Limbs are turned round on the second side.
type Slot = { parts: { string }, size: Vector3, turn: boolean? }
local Slots: { [string]: Slot } = {
	-- extra things
	Head = { parts = { "Head" }, size = Vector3.one * 1.12 },
	Back = { parts = { "UpperTorso" }, size = Vector3.new(1.92, 1.6, 0.96) },
	-- clothes
	Crown = { parts = { "Head" }, size = Vector3.one * 1.16 },
	Torso = { parts = { "UpperTorso" }, size = Vector3.new(2, 1.6, 1) },
	Neck = { parts = { "UpperTorso" }, size = Vector3.new(2, 1.6, 1) },
	Gems = { parts = { "UpperTorso" }, size = Vector3.new(2, 1.6, 1) },
	Cape = { parts = { "UpperTorso" }, size = Vector3.new(2, 1.6, 1) },
	Hips = { parts = { "LowerTorso" }, size = Vector3.new(2, 0.4, 1) },
	Tail = { parts = { "LowerTorso" }, size = Vector3.new(2, 0.4, 1) },
	ArmU = { parts = { "LeftUpperArm", "RightUpperArm" }, size = Vector3.new(1, 1.17, 1), turn = true },
	ArmL = { parts = { "LeftLowerArm", "RightLowerArm" }, size = Vector3.new(1, 1.05, 1), turn = true },
	LegU = { parts = { "LeftUpperLeg", "RightUpperLeg" }, size = Vector3.new(1, 1.22, 1) },
	LegL = { parts = { "LeftLowerLeg", "RightLowerLeg" }, size = Vector3.new(1, 1.19, 1) },
	Foot = { parts = { "LeftFoot", "RightFoot" }, size = Vector3.one },
}
local BODY = { "UpperTorso", "LowerTorso", "LeftUpperArm", "RightUpperArm", "LeftLowerArm", "RightLowerArm", "LeftUpperLeg", "RightUpperLeg", "LeftLowerLeg", "RightLowerLeg", "LeftFoot", "RightFoot" }
local A = Enum.AccessoryType
local HEADWEAR = { [A.Hat] = true, [A.Hair] = true, [A.Face] = true }
local CLOTHES = { [A.Jacket] = true, [A.Shirt] = true, [A.TShirt] = true, [A.Pants] = true, [A.Sweater] = true, [A.Shorts] = true, [A.DressSkirt] = true, [A.LeftShoe] = true, [A.RightShoe] = true, [A.Waist] = true, [A.Front] = true, [A.Neck] = true, [A.Shoulder] = true }

-- Coat tails and capes that swing. Looks.client moves them.
export type Swinging = { weld: Weld, at: CFrame, pivot: Vector3, middle: Vector3, root: BasePart, cape: boolean, lean: number, side: number }
Outfits.Swinging = {} :: { Swinging }

local function hide(part: BasePart, on: boolean)
	if part:GetAttribute("Shown") == nil then
		if not on then
			return
		end
		part:SetAttribute("Shown", part.Transparency)
	end
	part.Transparency = if on then 1 else part:GetAttribute("Shown") :: number
end

local function show(character: Model, skin: any?, hasBack: boolean)
	for _, name in BODY do
		local part = character:FindFirstChild(name)
		if part and part:IsA("BasePart") then
			hide(part, skin ~= nil)
		end
	end
	for _, thing in character:GetChildren() do
		local handle = thing:IsA("Accessory") and thing:FindFirstChild("Handle") :: BasePart?
		if handle then
			local kind = (thing :: Accessory).AccessoryType
			hide(handle, skin ~= nil and (CLOTHES[kind] or (skin.helmet and HEADWEAR[kind]) or (not skin.hats and kind == A.Hat) or (hasBack and kind == A.Back)) == true)
		end
	end
end

function Outfits.clear(character: Model)
	local old = character:FindFirstChild("Outfit")
	if old then
		old:Destroy()
		show(character, nil, false)
	end
end

local function clamp(v: Vector3): Vector3
	return Vector3.new(math.clamp(v.X, 0.4, 2.4), math.clamp(v.Y, 0.4, 2.4), math.clamp(v.Z, 0.4, 2.4))
end

-- still: the character is a display that doesn't move by itself (menus)
function Outfits.wear(character: Model, id: string, still: boolean?)
	Outfits.clear(character)
	local skin = Skins.Players[id]
	local torso = character:FindFirstChild("UpperTorso") :: BasePart?
	if not skin or not torso then -- old R6 bodies have no elbows and knees, the clothes don't fit them
		return
	end
	local assets = ReplicatedStorage:WaitForChild("ModelAssets")
	local folder = Instance.new("Folder")
	folder.Name = "Outfit"
	local extras, clothes = "Fit_" .. skin.model .. "_", "Wear_" .. skin.model .. "_"
	local leg = character:FindFirstChild("LeftUpperLeg") :: BasePart?
	local legs = if leg then leg.Size.Y / 1.22 else 1
	local hasBack = false
	for _, template in assets:GetChildren() do
		local extra = string.sub(template.Name, 1, #extras) == extras
		if extra or string.sub(template.Name, 1, #clothes) == clothes then
			local slotName, zone = string.match(template.Name, "^%a+_%a+_(%a+)_?(%a*)")
			local slot = Slots[slotName :: string]
			hasBack = hasBack or slotName == "Back" or slotName == "Cape"
			for i, partName in slot.parts do
				local body = character:FindFirstChild(partName)
				if body and body:IsA("BasePart") then
					local fit = body.Size / slot.size
					local shift = CFrame.identity
					if slotName == "Head" or slotName == "Crown" then
						fit = Vector3.one * math.max(body.Size.X, body.Size.Z) / slot.size.X
						if slotName == "Crown" then
							shift = CFrame.new(0, body.Size.Y * 0.34, 0)
						end
					elseif slotName == "Tail" then
						fit = Vector3.new(fit.X, legs, fit.Z)
					elseif slotName == "Foot" then -- shoes stand on the ground
						fit = Vector3.new(fit.X * 1.02, (fit.X + 0.75) / 2, math.min(fit.Z, fit.X * 1.35))
						shift = CFrame.new(0, -body.Size.Y / 2, 0)
					elseif slotName == "Hips" then
						fit = Vector3.new(torso.Size.X / 2 * 0.99, math.max(fit.Y, 1), torso.Size.Z)
					end
					fit = clamp(fit)
					local piece = (template :: MeshPart):Clone()
					if extra then
						local color = (skin[zone :: string] or Color3.new(1, 1, 1)) :: Color3
						piece.Color = color
						if zone == "G" then
							piece.Material = Enum.Material.Neon
							piece.Color = color:Lerp(Color3.new(), 0.18)
							piece.CastShadow = false
						end
					elseif slotName == "Gems" then
						piece.Color = skin.gem
						piece.Material = Enum.Material.Neon
					else
						piece.Material = Enum.Material.Fabric
						piece.MaterialVariant = ""
					end
					piece.Size = template.Size * fit
					piece.Massless = true
					local middle = (template:GetAttribute("Middle") :: Vector3) * fit
					local at = shift * (if i == 2 and slot.turn then CFrame.identity else HALF)
					piece.CFrame = body.CFrame * at * CFrame.new(middle)
					if still then
						piece.Anchored = true
					else
						local weld = Instance.new("Weld")
						weld.Part0, weld.Part1, weld.C0 = body, piece, at * CFrame.new(middle)
						weld.Parent = piece
						piece.Anchored = false
						local root = character:FindFirstChild("HumanoidRootPart") :: BasePart?
						if root and (slotName == "Tail" or slotName == "Cape") then
							local cape = slotName == "Cape"
							table.insert(Outfits.Swinging, { weld = weld, at = at, pivot = if cape then Vector3.new(0, 0.8, -0.6) * fit else Vector3.new(0, 0.3, 0) * fit, middle = middle, root = root, cape = cape, lean = 0, side = 0 })
						end
					end
					piece.Parent = folder
				end
			end
		end
	end
	folder.Parent = character
	show(character, skin, hasBack)
end

return Outfits
