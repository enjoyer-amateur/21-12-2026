--!strict
-- Smoke grenades. Only in a match, only while the round runs.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")

local Smoke = require(ReplicatedStorage:WaitForChild("Shared").Maps.SmokeConfig)
local Match = require(script.Parent.Match)
local MapBuilder = require(ReplicatedStorage.Shared.Maps.MapBuilder)
local Water = require(ReplicatedStorage.Shared.Maps.WaterConfig)
require(script.Parent.Combat)
local throw = ReplicatedStorage:WaitForChild("Combat"):WaitForChild("Smoke") :: RemoteEvent
local smokes = Instance.new("Folder")
smokes.Name = "Smokes"
smokes.Parent = workspace

-- Solid grey balls in the middle, so the smoke hides you on every graphics setting. The real smoke rolls round them (client/Boom.cloud). Bullets fly through.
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
		ball.Color = Color3.fromRGB(150, 155, 163):Lerp(Color3.fromRGB(172, 177, 184), rng:NextNumber())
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
	local g = Match.fighting(player)
	if not g or (player:GetAttribute("Jammed") or 0) > workspace:GetServerTimeNow() then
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
	local origin = MapBuilder.origin(g.index)
	local level = Water.level(g.index, position - origin)
	if level then -- thrown by a swimmer: smoke can't open under water
		position = Vector3.new(position.X, origin.Y + level + 0.5, position.Z)
	end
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
	if g.phase == "Fight" then -- not into the next round
		openSmoke(position)
	end
end)
