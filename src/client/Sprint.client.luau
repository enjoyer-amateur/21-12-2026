--!strict
-- Shift = run (left stick click on a gamepad, RUN button on phones). Aiming is slower, flying and practice stand still.
local ContextActionService = game:GetService("ContextActionService")
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")
local Shot = require(script.Parent:WaitForChild("Shot"))

local WALK, RUN, AIM = 16, 25, 9
local player = Players.LocalPlayer
-- Roblox's own shift lock would turn the camera with the same key: our action comes first and keeps the key
ContextActionService:BindActionAtPriority("Run", function()
	return Enum.ContextActionResult.Sink
end, false, 4000, Enum.KeyCode.LeftShift, Enum.KeyCode.RightShift)

local pad = false
UserInputService.InputBegan:Connect(function(input)
	if input.KeyCode == Enum.KeyCode.ButtonL3 then
		pad = true
	end
end)
RunService.Heartbeat:Connect(function(dt)
	local character = player.Character
	local humanoid = character and character:FindFirstChildOfClass("Humanoid")
	if not humanoid or humanoid.Health <= 0 or player:GetAttribute("Flying") then -- the bullet flight sets its own speed
		return
	end
	local steep = if player:GetAttribute("Map") then 50 else 60 -- all ramps and stairs are flatter, rocks and cliffs are steeper
	if humanoid.MaxSlopeAngle ~= steep then
		humanoid.MaxSlopeAngle = steep
	end
	local moving = humanoid.MoveDirection.Magnitude > 0.1
	if not moving then
		pad = false
	end
	local aiming = player:GetAttribute("Aiming") == true
	local held = UserInputService:IsKeyDown(Enum.KeyCode.LeftShift) or UserInputService:IsKeyDown(Enum.KeyCode.RightShift) or pad or Shot.held.Run
	local running = held and moving and not aiming and not player:GetAttribute("Practice")
	if (player:GetAttribute("Running") == true) ~= running then
		player:SetAttribute("Running", if running then true else nil)
	end
	local goal = if player:GetAttribute("Practice") then 0 elseif aiming then AIM elseif running then RUN else WALK
	-- quick but soft, so starting and stopping doesn't jerk
	local now = humanoid.WalkSpeed
	humanoid.WalkSpeed = if math.abs(goal - now) < 0.3 then goal else now + (goal - now) * math.min(1, dt * 12)
end)
