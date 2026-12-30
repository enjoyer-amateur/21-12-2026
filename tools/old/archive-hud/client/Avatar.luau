--!strict
-- Copies of the player's own avatar, for the stands and the menus. If it can't be loaded, a plain figure is used.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local ModelLib = require(Shared:WaitForChild("ModelLib"))
local Outfits = require(Shared:WaitForChild("Outfits"))

local Avatar = {}
local source: Model? = nil
local state = "new"

function Avatar.load()
	if state == "new" then
		state = "busy"
		local ok, result = pcall(function()
			return Players:CreateHumanoidModelFromUserId(Players.LocalPlayer.UserId)
		end)
		if ok and result:FindFirstChild("UpperTorso") then
			for _, d in result:GetDescendants() do
				if d:IsA("LuaSourceContainer") or d:IsA("Sound") then
					d:Destroy()
				elseif d:IsA("BasePart") then
					d.CanCollide, d.CanQuery, d.CanTouch, d.Massless = false, false, false, true
				end
			end
			local humanoid = result:FindFirstChildOfClass("Humanoid") :: Humanoid
			humanoid.DisplayDistanceType = Enum.HumanoidDisplayDistanceType.None
			humanoid.HealthDisplayType = Enum.HumanoidHealthDisplayType.AlwaysOff
			humanoid.EvaluateStateMachine = false
			-- hair, hats and clothes hang on welds, and those only work in the world. In a menu they would lie far away.
			for _, d in result:GetDescendants() do
				if d:IsA("Weld") and d.Name == "AccessoryWeld" and d.Part0 and d.Part1 then
					d.Part0.CFrame = d.Part1.CFrame * d.C1 * d.C0:Inverse()
				end
			end
			source = result
		else
			warn("Avatar could not be loaded: " .. tostring(result))
		end
		state = "done"
	end
	while state == "busy" do
		task.wait()
	end
end

function Avatar.isReady(): boolean
	return state == "done"
end

-- moving: stands in the world and breathes. Otherwise a still copy for the menus.
function Avatar.dressed(outfit: string, moving: boolean?): Model
	Avatar.load()
	if not source then
		return ModelLib.figure(outfit)
	end
	local model = source:Clone()
	model.Name = outfit
	local root = model:FindFirstChild("HumanoidRootPart") :: BasePart
	if moving then
		root.Anchored = true
	else
		for _, d in model:GetDescendants() do
			if d:IsA("BasePart") then
				d.Anchored = true
			end
		end
	end
	if outfit ~= "none" then
		Outfits.wear(model, outfit, not moving)
	end
	return model
end

local idle = Instance.new("Animation")
idle.AnimationId = "rbxassetid://507766388"
function Avatar.breathe(model: Model) -- after it is in the world
	local humanoid = model:FindFirstChildOfClass("Humanoid")
	if humanoid then
		local animator = humanoid:FindFirstChildOfClass("Animator") or Instance.new("Animator", humanoid)
		local track = (animator :: Animator):LoadAnimation(idle)
		track.Looped = true
		track:Play(0, 1, 0.8 + math.random() * 0.3)
	end
end

-- Height of the soles under the middle of the root part
function Avatar.feet(model: Model): number
	local root = model:FindFirstChild("HumanoidRootPart") :: BasePart?
	local humanoid = model:FindFirstChildOfClass("Humanoid")
	return if root and humanoid then humanoid.HipHeight + root.Size.Y / 2 else 2.8 * model:GetScale()
end

return Avatar
