--!strict
-- PROTOTYPE: walk the maps and try the smoke grenade. Runs in Studio only.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")

if not RunService:IsStudio() then
	return
end

local Maps = ReplicatedStorage:WaitForChild("Shared"):WaitForChild("Maps")
local MapBuilder = require(Maps.MapBuilder)
local Smoke = require(Maps.SmokeConfig)

local remotes = Instance.new("Folder")
remotes.Name = "MapTest"
local goTo = Instance.new("RemoteEvent")
goTo.Name = "GoTo"
goTo.Parent = remotes
local throw = Instance.new("RemoteEvent")
throw.Name = "ThrowSmoke"
throw.Parent = remotes

local folder = workspace:FindFirstChild(MapBuilder.FolderName) or MapBuilder.buildAll(workspace)
local smokes = Instance.new("Folder")
smokes.Name = "Smokes"
smokes.Parent = workspace
remotes.Parent = ReplicatedStorage

local function startRound(player: Player, index: number)
	local character = player.Character
	if not character then
		return
	end
	player:SetAttribute("Map", index)
	player:SetAttribute("Smokes", Smoke.PerRound)
	local spawnPoint = MapBuilder.origin(index) + MapBuilder.Data[index].Spawn + Vector3.new(0, 4, 0)
	local middle = MapBuilder.origin(index)
	character:PivotTo(CFrame.lookAt(spawnPoint, Vector3.new(middle.X, spawnPoint.Y, middle.Z)))
	player:SetAttribute("Round", (player:GetAttribute("Round") or 0) + 1)
end

goTo.OnServerEvent:Connect(function(player, index)
	if typeof(index) == "number" and index % 1 == 0 and MapBuilder.Data[index] then
		startRound(player, index)
	end
end)

-- Solid white balls, so the smoke hides you on every graphics setting. Bullets fly through.
local function openSmoke(position: Vector3)
	local cloud = Instance.new("Model")
	cloud.Name = "Smoke"
	cloud:SetAttribute("Center", position + Vector3.new(0, 5, 0))
	cloud.Parent = smokes
	local rng = Random.new()
	for i = 1, 14 do
		local ball = Instance.new("Part")
		ball.Shape = Enum.PartType.Ball
		ball.Anchored = true
		ball.CanCollide = false
		ball.CanQuery = false
		ball.CanTouch = false
		ball.CastShadow = false
		ball.Material = Enum.Material.SmoothPlastic
		ball.Color = Color3.fromRGB(205, 212, 220):Lerp(Color3.fromRGB(232, 236, 241), rng:NextNumber())
		local angle = i * 2.4
		local reach = Smoke.Radius * 0.62 * math.sqrt(i / 14)
		local size = rng:NextNumber(10, 13)
		ball.Size = Vector3.one
		ball.Position = position + Vector3.new(0, 1, 0)
		ball.Parent = cloud
		TweenService:Create(ball, TweenInfo.new(0.7, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), {
			Size = Vector3.one * size,
			Position = position + Vector3.new(math.cos(angle) * reach, rng:NextNumber(3, 7), math.sin(angle) * reach),
		}):Play()
		task.delay(Smoke.Duration, function()
			TweenService:Create(ball, TweenInfo.new(1.5), { Transparency = 1, Size = Vector3.one * size * 0.6 }):Play()
		end)
	end
	task.delay(Smoke.Duration + 1.6, function()
		cloud:Destroy()
	end)
end

throw.OnServerEvent:Connect(function(player, direction)
	local character = player.Character
	local root = character and character:FindFirstChild("HumanoidRootPart") :: BasePart?
	local left = player:GetAttribute("Smokes")
	if not character or not root or typeof(left) ~= "number" or left < 1 then
		return
	end
	if typeof(direction) ~= "Vector3" or direction ~= direction or direction.Magnitude < 0.5 or direction.Magnitude > 2 then
		return
	end
	player:SetAttribute("Smokes", left - 1)

	local params = RaycastParams.new()
	params.FilterDescendantsInstances = { character, smokes }
	params.FilterType = Enum.RaycastFilterType.Exclude
	local position = root.Position + Vector3.new(0, 1.5, 0)
	local velocity = direction.Unit * Smoke.ThrowSpeed + Vector3.new(0, 18, 0)
	local can = Instance.new("Part")
	can.Name = "Grenade"
	can.Size = Vector3.new(0.8, 1.2, 0.8)
	can.Color = Color3.fromRGB(70, 170, 95)
	can.Anchored = true
	can.CanCollide = false
	can.CanQuery = false
	can.CanTouch = false
	can.Position = position
	can.Parent = smokes
	local flown = 0
	while flown < Smoke.MaxFlight do
		local dt = RunService.Heartbeat:Wait()
		flown += dt
		velocity -= Vector3.new(0, Smoke.Gravity * dt, 0)
		local step = velocity * dt
		local hit = workspace:Raycast(position, step, params)
		if hit then
			position = hit.Position + hit.Normal * 0.6
			if hit.Normal.Y > 0.5 then
				break
			end
			velocity = Vector3.new(0, math.min(velocity.Y, 0), 0) -- hit a wall: drop down
		else
			position += step
		end
		can.CFrame = CFrame.new(position) * CFrame.Angles(flown * 9, 0, flown * 6)
	end
	can:Destroy()
	openSmoke(position)
end)

local function setup(player: Player)
	player.CharacterAdded:Connect(function(character)
		character:WaitForChild("HumanoidRootPart")
		task.wait(0.3)
		startRound(player, player:GetAttribute("Map") or 1)
	end)
	if player.Character then
		startRound(player, 1)
	end
end
Players.PlayerAdded:Connect(setup)
for _, player in Players:GetPlayers() do
	task.spawn(setup, player)
end

-- Falling off the ship or a roof ends your round
while true do
	task.wait(0.25)
	for _, player in Players:GetPlayers() do
		local character = player.Character
		local root = character and character:FindFirstChild("HumanoidRootPart") :: BasePart?
		local humanoid = character and character:FindFirstChildOfClass("Humanoid")
		local index = player:GetAttribute("Map")
		if root and humanoid and humanoid.Health > 0 and typeof(index) == "number" then
			if root.Position.Y < MapBuilder.origin(index).Y + MapBuilder.Data[index].Fall then
				humanoid.Health = 0
			end
		end
	end
end
