--!strict
-- Puts the chosen outfit and aura on every player, and tells the server what you chose.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Outfits = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("Outfits"))
local Auras = require(script.Parent:WaitForChild("Auras"))
local State = require(script.Parent:WaitForChild("UI"):WaitForChild("State"))
local remote = ReplicatedStorage:WaitForChild("SetLook") :: RemoteEvent
ReplicatedStorage:WaitForChild("ModelAssets", 60)

local function dress(player: Player)
	local character = player.Character
	if not character or not character:FindFirstChild("HumanoidRootPart") then
		return
	end
	local outfit = player:GetAttribute("Outfit") or "none"
	if outfit == "none" then
		Outfits.clear(character)
	else
		Outfits.wear(character, outfit :: string)
	end
end
local function shine(player: Player)
	local character = player.Character
	if character and character:FindFirstChild("HumanoidRootPart") then
		if player == Players.LocalPlayer and player:GetAttribute("Holding") then
			Auras.clear(character) -- in first person your own flames would be in your eyes, the others still see them
		else
			Auras.wear(character, (player:GetAttribute("Aura") or "none") :: string)
		end
	end
end

-- The rifle in the hands of a character, for everyone who looks at him
local ModelLib = require(ReplicatedStorage.Shared:WaitForChild("ModelLib"))
local SCALE = 0.33
local function hold(player: Player)
	local character = player.Character
	local old = character and character:FindFirstChild("HeldRifle")
	if old then
		old:Destroy()
	end
	local humanoid = character and character:FindFirstChildOfClass("Humanoid")
	for _, thing in if humanoid then humanoid:GetChildren() else {} do
		if thing.Name == "HoldRifle" then
			thing:Destroy()
		end
	end
	local torso = character and character:FindFirstChild("UpperTorso") :: BasePart?
	local wants = player:GetAttribute("Map") ~= nil or player:GetAttribute("Holding") == true
	if not character or not humanoid or not torso or not wants then
		return
	end
	local rifle = ModelLib.rifle((player:GetAttribute("Rifle") or "classic") :: string)
	rifle.Name = "HeldRifle"
	rifle.WorldPivot = CFrame.identity
	rifle:ScaleTo(SCALE)
	local wide = torso.Size.X / 2
	-- grip in front of the right side of the chest, barrel ahead and a little to the left and up
	local at = CFrame.new(0.5 * wide, -0.25, -torso.Size.Z / 2 - 0.35) * CFrame.Angles(math.rad(7), math.rad(20), 0) * CFrame.Angles(0, math.pi / 2, 0) * CFrame.new(Vector3.new(1.85, 0.75, 0) * SCALE)
	for _, part in rifle:GetChildren() do
		local p = part :: BasePart
		local weld = Instance.new("Weld")
		weld.Part0, weld.Part1, weld.C0 = torso, p, at * p.CFrame
		weld.Parent = p
		p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.Massless = false, false, false, false, true
	end
	for side, place in { Right = Vector3.new(-1.85, -0.75, 0), Left = Vector3.new(1.2, -0.45, 0) } do
		local hand, upper = character:FindFirstChild(side .. "Hand"), character:FindFirstChild(side .. "UpperArm")
		if hand and upper then
			local target = Instance.new("Attachment")
			target.Name = "Hold" .. side
			target.CFrame = at * CFrame.new(place * SCALE)
			target.Parent = torso
			rifle.Destroying:Once(function()
				target:Destroy()
			end)
			local ik = Instance.new("IKControl")
			ik.Name = "HoldRifle"
			ik.Type = Enum.IKControlType.Position
			ik.EndEffector, ik.ChainRoot = hand, upper
			ik.Target = target
			ik.SmoothTime = 0
			ik.Parent = humanoid
		end
	end
	rifle.Parent = character
end

local function watch(player: Player)
	local function arrived(character: Model)
		character:WaitForChild("HumanoidRootPart", 15)
		if not player:HasAppearanceLoaded() then
			player.CharacterAppearanceLoaded:Wait()
		end
		task.wait(0.3) -- body sizes settle
		if player.Character == character then
			dress(player)
			shine(player)
			hold(player)
		end
	end
	player.CharacterAdded:Connect(arrived)
	player:GetAttributeChangedSignal("Outfit"):Connect(function()
		dress(player)
	end)
	player:GetAttributeChangedSignal("Aura"):Connect(function()
		shine(player)
	end)
	for _, name in { "Rifle", "Map", "Holding" } do
		player:GetAttributeChangedSignal(name):Connect(function()
			hold(player)
			if name == "Holding" then
				shine(player)
			end
		end)
	end
	if player.Character then
		arrived(player.Character)
	end
end
Players.PlayerAdded:Connect(watch)
for _, player in Players:GetPlayers() do
	task.spawn(watch, player)
end

local sent = ""
local function send()
	local now = State.Equipped.Players .. "/" .. State.Equipped.Auras .. "/" .. State.Equipped.Rifles .. "/" .. State.Equipped.Bullets
	if now ~= sent then
		sent = now
		remote:FireServer(State.Equipped.Players, State.Equipped.Auras, State.Equipped.Rifles, State.Equipped.Bullets)
	end
end
State.Changed:Connect(function()
	task.delay(0.2, send)
end)
send()

-- Coats and capes swing: back when you run, up when you fall, a little wind when you stand. Halos, cards and crystals hover. ------------------
local RunService = game:GetService("RunService")
local function alive(weld: Weld, list: { any }, i: number): boolean
	if not weld.Parent then
		table.remove(list, i)
		return false
	end
	return weld:IsDescendantOf(game)
end
RunService.Heartbeat:Connect(function(dt)
	local t, eye = os.clock(), workspace.CurrentCamera.CFrame.Position
	local list = Outfits.Swinging
	for i = #list, 1, -1 do
		local s = list[i]
		if alive(s.weld, list, i) and (s.root.Position - eye).Magnitude < 130 then
			local speed = s.root.CFrame:VectorToObjectSpace(s.root.AssemblyLinearVelocity)
			local lean = math.clamp(-speed.Z * 0.017, -0.1, 0.3) + math.clamp(-speed.Y * 0.008, -0.05, 0.3)
			local side = math.clamp(speed.X * 0.012, -0.2, 0.2)
			local w = t + s.start -- all pieces of one coat move together
			local wind = math.sin(w * 1.7) * 0.025 + math.sin(w * 3.1) * 0.013 + (if math.abs(speed.Z) > 4 then math.sin(w * 13) * 0.03 else 0)
			local q = math.min(1, dt * 7)
			s.lean += (lean - s.lean) * q
			s.side += (side - s.side) * q
			local k = s.model:GetScale() / s.scale -- the persons on the stands are made bigger after they are dressed
			s.weld.C0 = CFrame.new(s.at.Position * k) * s.at.Rotation * CFrame.new(s.pivot * k) * CFrame.Angles(s.lean + wind, 0, s.side + wind * 0.4) * CFrame.new((s.middle - s.pivot) * k)
		end
	end
	local floating = Outfits.Hovering
	for i = #floating, 1, -1 do
		local s = floating[i]
		if alive(s.weld, floating, i) and (s.root.Position - eye).Magnitude < 90 then
			local k = s.model:GetScale() / s.scale
			s.weld.C0 = s.at.Rotation + (s.at.Position + Vector3.new(0, math.sin((t + s.start) * 1.5) * s.far, 0)) * k
		end
	end
	-- first person: the clothes fade together with your head
	local character = Players.LocalPlayer.Character
	local head = character and character:FindFirstChild("Head") :: BasePart?
	local outfit = character and character:FindFirstChild("Outfit")
	if head and outfit then
		local fade = head.LocalTransparencyModifier
		if outfit:GetAttribute("Fade") ~= fade then
			outfit:SetAttribute("Fade", fade)
			for _, piece in outfit:GetChildren() do
				(piece :: BasePart).LocalTransparencyModifier = fade
			end
		end
	end
end)
