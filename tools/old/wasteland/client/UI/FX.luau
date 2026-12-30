--!strict
-- All looping and one-shot UI effects. One loop drives everything; hidden screens cost nothing.
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")

local FX = {}
FX.ReduceMotion = false
local COLD, WARM, HOT = Color3.fromHex("7a3317"), Color3.fromHex("c9692a"), Color3.fromHex("f0b45c")

type Loop = { group: string, step: (t: number, dt: number) -> () }
local loops: { Loop } = {}
local active: { [string]: boolean } = {}
local rainbows: { { group: string, gradient: UIGradient } } = {}

function FX.setActive(group: string, on: boolean)
	active[group] = on
end

-- Returns a function that stops the loop
function FX.loop(group: string, step: (t: number, dt: number) -> ()): () -> ()
	local loop = { group = group, step = step }
	table.insert(loops, loop)
	return function()
		local at = table.find(loops, loop)
		if at then
			table.remove(loops, at)
		end
	end
end

-- Scrolls a glow of embers through a gradient (it was a rainbow before the wasteland look, the name stayed)
function FX.rainbow(group: string, gradient: UIGradient)
	table.insert(rainbows, { group = group, gradient = gradient })
	gradient.Color = FX.rainbowAt(0)
end

function FX.rainbowAt(shift: number): ColorSequence
	local keys = {}
	for i = 0, 8 do
		local heat = 0.5 - 0.5 * math.cos((i / 8 + shift) * math.pi * 2)
		keys[i + 1] = ColorSequenceKeypoint.new(i / 8, if heat < 0.6 then COLD:Lerp(WARM, heat / 0.6) else WARM:Lerp(HOT, (heat - 0.6) / 0.4))
	end
	return ColorSequence.new(keys)
end

local last = 0
RunService.RenderStepped:Connect(function(dt)
	local t = os.clock()
	if FX.ReduceMotion then
		return
	end
	for _, loop in loops do
		if active[loop.group] then
			loop.step(t, dt)
		end
	end
	if t - last > 1 / 30 then
		last = t
		local color = FX.rainbowAt(-t * 0.22 % 1)
		for _, r in rainbows do
			if active[r.group] then
				r.gradient.Color = color
			end
		end
	end
end)

function FX.tween(object: Instance, time: number, goal: { [string]: any }, style: Enum.EasingStyle?, direction: Enum.EasingDirection?, delay: number?): Tween
	local info = TweenInfo.new(if FX.ReduceMotion then 0.01 else time, style or Enum.EasingStyle.Quad, direction or Enum.EasingDirection.Out, 0, false, if FX.ReduceMotion then 0 else delay or 0)
	local tween = TweenService:Create(object, info, goal)
	tween:Play()
	return tween
end

function FX.scaleOf(gui: GuiObject): UIScale
	local scale = gui:FindFirstChildOfClass("UIScale")
	if not scale then
		scale = Instance.new("UIScale")
		scale.Parent = gui
	end
	return scale :: UIScale
end

-- Cards appear one after another
function FX.popIn(gui: GuiObject, order: number)
	local scale = FX.scaleOf(gui)
	scale.Scale = 0
	FX.tween(scale, 0.38, { Scale = 1 }, Enum.EasingStyle.Back, Enum.EasingDirection.Out, 0.08 + math.min(order, 12) * 0.04)
end

function FX.bump(gui: GuiObject)
	local scale = FX.scaleOf(gui)
	scale.Scale = 1.15
	FX.tween(scale, 0.35, { Scale = 1 }, Enum.EasingStyle.Back)
end

function FX.shake(gui: GuiObject)
	local home = gui.Position
	for i, x in { -9, 8, -5, 3, 0 } do
		task.delay((i - 1) * 0.06, function()
			FX.tween(gui, 0.06, { Position = home + UDim2.fromOffset(x, 0) }, Enum.EasingStyle.Sine)
		end)
	end
end

function FX.count(label: TextLabel, from: number, to: number, write: (number) -> string)
	task.spawn(function()
		local start = os.clock()
		while true do
			local q = math.min(1, (os.clock() - start) / 0.6)
			label.Text = write(math.round(from + (to - from) * (1 - (1 - q) ^ 3)))
			if q >= 1 then
				break
			end
			RunService.RenderStepped:Wait()
		end
	end)
end

return FX
