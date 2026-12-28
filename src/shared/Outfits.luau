--!strict
-- Puts an outfit on any character: smooth clothes over the body, the head, hair and hands stay the player's own.
-- Every piece sits on one body part and takes over its size, so it fits slim and wide avatars.
-- The body under the clothes is hidden (only on this screen), otherwise its corners would look through.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ModelLib = require(script.Parent.ModelLib)
local Skins = require(script.Parent.Skins)

local Outfits = {}
local HALF = CFrame.Angles(0, math.pi, 0) -- the models look to +Z, characters to -Z

-- piece -> body parts, size of the body part it was drawn for. Limbs are turned round on the second side.
type Slot = { parts: { string }, size: Vector3, turn: boolean? }
local CHEST, HIPS, UPPER, LOWER, HEAD = Vector3.new(2, 1.6, 1), Vector3.new(2, 0.4, 1), Vector3.new(1, 1.17, 1), Vector3.new(1, 1.05, 1), Vector3.one * 1.2
local Slots: { [string]: Slot } = {
	Hood = { parts = { "Head" }, size = HEAD },
	Halo = { parts = { "Head" }, size = HEAD },
	Crown = { parts = { "Head" }, size = HEAD },
	Torso = { parts = { "UpperTorso" }, size = CHEST },
	Neck = { parts = { "UpperTorso" }, size = CHEST },
	Cape = { parts = { "UpperTorso" }, size = CHEST },
	Ring = { parts = { "UpperTorso" }, size = CHEST },
	Float = { parts = { "UpperTorso" }, size = CHEST },
	Hips = { parts = { "LowerTorso" }, size = HIPS },
	Tail = { parts = { "LowerTorso" }, size = HIPS },
	ArmU = { parts = { "LeftUpperArm", "RightUpperArm" }, size = UPPER, turn = true },
	ArmL = { parts = { "LeftLowerArm", "RightLowerArm" }, size = LOWER, turn = true },
	-- things that only one arm has
	ArmUL = { parts = { "LeftUpperArm" }, size = UPPER },
	ArmUR = { parts = { "RightUpperArm" }, size = UPPER },
	ArmLL = { parts = { "LeftLowerArm" }, size = LOWER },
	ArmLR = { parts = { "RightLowerArm" }, size = LOWER },
	LegU = { parts = { "LeftUpperLeg", "RightUpperLeg" }, size = Vector3.new(1, 1.22, 1) },
	LegL = { parts = { "LeftLowerLeg", "RightLowerLeg" }, size = Vector3.new(1, 1.19, 1) },
	Foot = { parts = { "LeftFoot", "RightFoot" }, size = Vector3.one },
}
local ONEHEAD = { Hood = true, Halo = true, Crown = true } :: { [string]: boolean } -- keep their shape on every head
local HOVER = { Halo = 0.035, Ring = 0.06, Float = 0.09 } :: { [string]: number } -- these things float a little up and down
local BODY = { "UpperTorso", "LowerTorso", "LeftUpperArm", "RightUpperArm", "LeftLowerArm", "RightLowerArm", "LeftUpperLeg", "RightUpperLeg", "LeftLowerLeg", "RightLowerLeg", "LeftFoot", "RightFoot" }
local A = Enum.AccessoryType
local HEADWEAR = { [A.Hat] = true, [A.Hair] = true, [A.Face] = true }
local CLOTHES = { [A.Jacket] = true, [A.Shirt] = true, [A.TShirt] = true, [A.Pants] = true, [A.Sweater] = true, [A.Shorts] = true, [A.DressSkirt] = true, [A.LeftShoe] = true, [A.RightShoe] = true, [A.Waist] = true, [A.Front] = true, [A.Neck] = true, [A.Shoulder] = true }

-- Coat tails and capes that swing. Looks.client moves them.
export type Swinging = { weld: Weld, at: CFrame, pivot: Vector3, middle: Vector3, root: BasePart, lean: number, side: number, start: number, model: Model, scale: number }
Outfits.Swinging = {} :: { Swinging }
-- Halos, rings, cards and crystals that hover
export type Hovering = { weld: Weld, at: CFrame, far: number, start: number, root: BasePart, model: Model, scale: number }
Outfits.Hovering = {} :: { Hovering }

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
	local skin = Skins.Players[id]
	local clothes = if skin then ModelLib.clothes(skin) else {} -- may wait a moment while the game is starting
	Outfits.clear(character)
	local torso = character:FindFirstChild("UpperTorso") :: BasePart?
	if not skin or not torso then -- old R6 bodies have no elbows and knees, the clothes don't fit them
		return
	end
	local folder = Instance.new("Folder")
	folder.Name = "Outfit"
	local leg = character:FindFirstChild("LeftUpperLeg") :: BasePart?
	local root = character:FindFirstChild("HumanoidRootPart") :: BasePart?
	local legs = if leg then leg.Size.Y / 1.22 else 1
	local hasBack, start, scale = false, math.random() * 60, character:GetScale()
	for _, cloth in clothes do
		local template, name = cloth.template, cloth.slot
		local slot = Slots[name]
		hasBack = hasBack or name == "Cape" or HOVER[name] ~= nil
		for i, partName in slot.parts do
			local body = character:FindFirstChild(partName)
			if not body or not body:IsA("BasePart") then
				continue
			end
			local fit = body.Size / slot.size
			local shift = CFrame.identity
			if ONEHEAD[name] then
				fit = Vector3.one * math.max(body.Size.X, body.Size.Z) / slot.size.X
			elseif name == "Ring" or name == "Float" then
				fit = Vector3.one * fit.X
			elseif name == "Tail" then
				fit = Vector3.new(fit.X, legs, fit.Z)
			elseif name == "Foot" then -- shoes stand on the ground
				fit = Vector3.new(fit.X * 1.02, (fit.X + 0.75) / 2, math.min(fit.Z, fit.X * 1.35))
				shift = CFrame.new(0, -body.Size.Y / 2, 0)
			elseif name == "Hips" then
				fit = Vector3.new(torso.Size.X / 2 * 0.99, math.max(fit.Y, 1), torso.Size.Z)
			end
			fit = clamp(fit)
			local piece = template:Clone()
			piece.Name = name
			ModelLib.surface(piece, cloth.surface)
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
				if root and (name == "Tail" or name == "Cape") then
					table.insert(Outfits.Swinging, { weld = weld, at = at, pivot = if name == "Cape" then Vector3.new(0, 0.8, 0) * fit else Vector3.new(0, 0.3, 0) * fit, middle = middle, root = root, lean = 0, side = 0, start = start, model = character, scale = scale })
				elseif root and HOVER[name] then
					table.insert(Outfits.Hovering, { weld = weld, at = weld.C0, far = HOVER[name], start = start, root = root, model = character, scale = scale })
				end
			end
			piece.Parent = folder
		end
	end
	folder.Parent = character
	show(character, skin, hasBack)
end

return Outfits
