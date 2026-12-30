--!strict
-- The first thing you see: how far the game is. The server says how much of the lobby is built (workspace.BootStep),
-- the client scripts say when the screen and the things near you are ready (attributes BootHud, BootLobby of the player).
local ContentProvider = game:GetService("ContentProvider")
local Players = game:GetService("Players")
local ReplicatedFirst = game:GetService("ReplicatedFirst")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")

local player = Players.LocalPlayer
local hex = Color3.fromHex
local FONT = Font.new("rbxasset://fonts/families/Merriweather.json", Enum.FontWeight.Bold) -- the fonts of the HUD are not here yet at this moment
local BODY = Font.new("rbxasset://fonts/families/Merriweather.json")
local function make(class: string, props: { [string]: any }, parent: Instance): any
	local thing = Instance.new(class)
	for name, value in props do
		(thing :: any)[name] = value
	end
	thing.Parent = parent
	return thing
end
local function round(parent: Instance, radius: number)
	make("UICorner", { CornerRadius = UDim.new(0, radius) }, parent)
end
local function edge(parent: Instance, thick: number, text: boolean?)
	make("UIStroke", { Thickness = thick, Color = Color3.new(), ApplyStrokeMode = if text then Enum.ApplyStrokeMode.Contextual else Enum.ApplyStrokeMode.Border, LineJoinMode = Enum.LineJoinMode.Round }, parent)
end

local gui = make("ScreenGui", { Name = "Loading", IgnoreGuiInset = true, DisplayOrder = 1000, ResetOnSpawn = false, ZIndexBehavior = Enum.ZIndexBehavior.Sibling }, player:WaitForChild("PlayerGui")) :: ScreenGui
local back = make("CanvasGroup", { Size = UDim2.fromScale(1, 1), BackgroundColor3 = Color3.new(1, 1, 1), BorderSizePixel = 0, Active = true }, gui) :: CanvasGroup
make("UIGradient", { Rotation = 90, Color = ColorSequence.new(hex("2b2344"), hex("0a0811")) }, back)
local middle = make("Frame", { AnchorPoint = Vector2.new(0.5, 0.5), Position = UDim2.fromScale(0.5, 0.5), Size = UDim2.fromOffset(720, 330), BackgroundTransparency = 1 }, back) :: Frame
local scale = make("UIScale", {}, middle) :: UIScale
local title = make("TextLabel", { Size = UDim2.new(1, 0, 0, 130), BackgroundTransparency = 1, Text = "BULLET", FontFace = FONT, TextSize = 104, TextColor3 = Color3.new(1, 1, 1) }, middle)
edge(title, 3, true)
make("UIGradient", { Rotation = 90, Color = ColorSequence.new(hex("efebfa"), hex("a884f5")) }, title)

local bar = make("Frame", { AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.new(0.5, 0, 0, 176), Size = UDim2.fromOffset(600, 22), BackgroundColor3 = hex("0b0912") }, middle) :: Frame
round(bar, 2)
make("UIStroke", { Thickness = 1.5, Color = hex("9d8cc9"), ApplyStrokeMode = Enum.ApplyStrokeMode.Border }, bar)
local fill = make("Frame", { Size = UDim2.new(0, 34, 1, 0), BackgroundColor3 = Color3.new(1, 1, 1) }, bar) :: Frame
round(fill, 2)
make("UIGradient", { Rotation = 90, Color = ColorSequence.new(hex("cdb4ff"), hex("6a40c8")) }, fill)
local shine = make("Frame", { Position = UDim2.fromOffset(6, 3), Size = UDim2.new(1, -12, 0, 3), BackgroundColor3 = Color3.new(1, 1, 1), BackgroundTransparency = 0.55 }, fill)
round(shine, 5)
local percent = make("TextLabel", { Size = UDim2.fromScale(1, 1), Position = UDim2.fromOffset(0, 0), BackgroundTransparency = 1, Text = "0%", FontFace = FONT, TextSize = 17, TextColor3 = Color3.new(1, 1, 1), ZIndex = 3 }, bar)
edge(percent, 3, true)
local step = make("TextLabel", { Position = UDim2.fromOffset(0, 230), Size = UDim2.new(1, 0, 0, 30), BackgroundTransparency = 1, Text = "STARTING", FontFace = FONT, TextSize = 21, TextColor3 = hex("efebfa") }, middle)
edge(step, 3, true)
local tip = make("TextLabel", { Position = UDim2.fromOffset(0, 272), Size = UDim2.new(1, 0, 0, 50), BackgroundTransparency = 1, Text = "", FontFace = BODY, TextSize = 17, TextColor3 = hex("a9a0c6"), TextWrapped = true }, middle)
local function fit()
	scale.Scale = math.clamp(math.min(gui.AbsoluteSize.X / 900, gui.AbsoluteSize.Y / 520), 0.4, 1.6)
end
gui:GetPropertyChangedSignal("AbsoluteSize"):Connect(fit)
fit()
ReplicatedFirst:RemoveDefaultLoadingScreen()

local TIPS = { "You don't aim once. You fly the bullet all the way.", "Press Q to change the skill of your bullet.", "Every round ends in a small circle. Look for the white ring on your minimap.", "Smoke hides you, but it hides them too.", "Bullets fly through the zone wall. You don't." }
local start = os.clock()

local function standing(): number
	local character = player.Character
	return if character and character:FindFirstChild("HumanoidRootPart") and workspace:FindFirstChild("Lobby") then 1 else 0
end
-- how much of the bar, how far it is, what we say
local parts: { { any } } = {
	{ 0.1, function() return if game:IsLoaded() then 1 else 0 end, "CONNECTING" },
	{ 0.5, function() return workspace:GetAttribute("BootStep") or 0 end, "BUILDING THE LOBBY" },
	{ 0.1, function() return if player:GetAttribute("BootHud") then 1 else 0 end, "LOADING MENUS" },
	{ 0.25, function() return player:GetAttribute("BootLobby") or 0 end, "SETTING UP THE SHOP" },
	{ 0.05, standing, "ALMOST THERE" },
}
local shown = 0
while true do
	local dt = RunService.Heartbeat:Wait()
	local sum, word = 0, nil :: string?
	for _, part in parts do
		local q = part[2]()
		sum += part[1] * q
		if q < 1 and not word then
			word = part[3]
		end
	end
	shown += (sum - shown) * (1 - math.exp(-dt * 7))
	if not word and shown > 0.985 then
		shown = 1
	end
	fill.Size = UDim2.new(0.06 + 0.94 * shown, 0, 1, 0)
	percent.Text = math.floor(shown * 100 + 0.5) .. "%"
	step.Text = word or "READY"
	tip.Text = TIPS[math.floor((os.clock() - start) / 4) % #TIPS + 1]
	if shown >= 1 or os.clock() - start > 120 then -- never locks anybody out
		break
	end
end
local begin = os.clock()
while ContentProvider.RequestQueueSize > 12 and os.clock() - begin < 0.8 do -- the last pictures
	task.wait(0.1)
end
player:SetAttribute("Booted", math.floor((os.clock() - start) * 10) / 10) -- seconds, to compare after changes
TweenService:Create(scale, TweenInfo.new(0.4, Enum.EasingStyle.Back, Enum.EasingDirection.In), { Scale = scale.Scale * 0.7 }):Play()
local out = TweenService:Create(back, TweenInfo.new(0.45), { GroupTransparency = 1 })
out:Play()
out.Completed:Wait()
gui:Destroy()
