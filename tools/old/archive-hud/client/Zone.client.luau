--!strict
-- The zone wall: one big round see-through wall. It cuts straight through everything that stands in its way.
-- Here: how it looks, and that you can't walk out through it. The server counts who is outside (Match.luau).
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local UI = script.Parent:WaitForChild("UI")
local Kit = require(UI:WaitForChild("Kit"))
local FX = require(UI:WaitForChild("FX"))
local Theme = require(UI:WaitForChild("Theme"))
local Windows = require(UI:WaitForChild("Windows"))
local Sounds = require(script.Parent:WaitForChild("Sounds"))
local Shared = ReplicatedStorage:WaitForChild("Shared")
local MapBuilder = require(Shared:WaitForChild("Maps"):WaitForChild("MapBuilder"))
local ModelLib = require(Shared:WaitForChild("ModelLib"))
local Zone = require(Shared:WaitForChild("Zone"))
local matches = ReplicatedStorage:WaitForChild("Matches")
local player = Players.LocalPlayer
local make, hex = Kit.make, Color3.fromHex
while not Windows.isReady() do
	task.wait()
end

local COLOR = hex("a55cff") -- the same on every map, all the time (and on the minimap)
local HIGH = 640 -- studs, half of it is under the ground: no hill and no tower is higher than the wall
local CLEAR = 0.84 -- how much you see through it

type Wall = { folder: Folder, index: number, round: MeshPart, lamps: { PointLight }, spots: { Part }, hum: Sound }
local wall: Wall? = nil
local function build(index: number): Wall
	local folder = Instance.new("Folder")
	folder.Name = "Zone"
	local round = ModelLib.family("Zone")[1]:Clone() -- a round wall without top and bottom, made in tools/models/archive
	round.Name = "Wall"
	round.Material = Enum.Material.Neon
	round.Color = COLOR
	round.Transparency = 1
	round.CastShadow = false
	round.Parent = folder
	local w: Wall = { folder = folder, index = index, round = round, lamps = {}, spots = {}, hum = nil :: any }
	for i = 1, 3 do -- soft light on what stands next to the wall, always at the part of it that is next to you
		local p = Instance.new("Part")
		p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = true, false, false, false, false
		p.Transparency, p.Size = 1, Vector3.one
		local light = Instance.new("PointLight")
		light.Range, light.Brightness, light.Shadows, light.Color = 30, 1.1, false, COLOR
		light.Parent = p
		p.Parent = folder
		w.lamps[i], w.spots[i] = light, p
	end
	w.hum = Sounds.loop("zone", w.spots[2])
	folder.Parent = workspace
	return w
end

local look = RaycastParams.new()
look.FilterType = Enum.RaycastFilterType.Include
look.IgnoreWater = true -- the wall also pushes swimmers
local function floorAt(from: Vector3, far: number): RaycastResult?
	return workspace:Raycast(from, Vector3.new(0, -far, 0), look)
end

local function move(w: Wall, x: number, z: number, r: number)
	local origin = MapBuilder.origin(w.index)
	local map = MapBuilder.Data[w.index]
	local middle = origin + Vector3.new(x, (map.Spawn.Y + map.SpawnRed.Y) / 2, z)
	w.round.Size = Vector3.new(r * 2, HIGH, r * 2)
	w.round.CFrame = CFrame.new(middle)
	local eye = workspace.CurrentCamera.CFrame.Position
	local near = math.atan2(eye.Z - middle.Z, eye.X - middle.X)
	for i, p in w.spots do
		local a = near + (i - 2) * math.min(22 / r, 0.9)
		p.CFrame = CFrame.new(middle.X + math.cos(a) * r, eye.Y - 1, middle.Z + math.sin(a) * r)
	end
end
local function remove()
	if wall then
		wall.folder:Destroy()
		wall = nil
	end
end

-- Outside: red edge of the screen, the seconds you have left
local gui = player:WaitForChild("PlayerGui"):WaitForChild("Hud") :: ScreenGui
local red = make("Frame", { Name = "ZoneEdge", Size = UDim2.new(1, 0, 1, 120), Position = UDim2.fromOffset(0, -60), BackgroundTransparency = 1, Visible = false, ZIndex = 1 }, gui) :: Frame
for i = 0, 3 do
	local flat = i % 2 == 0 -- top, right, bottom, left
	local edge = make("Frame", { Size = if flat then UDim2.fromScale(1, 0.24) else UDim2.fromScale(0.15, 1), AnchorPoint = Vector2.new(if i == 1 then 1 else 0, if i == 2 then 1 else 0), Position = UDim2.fromScale(if i == 1 then 1 else 0, if i == 2 then 1 else 0), BackgroundColor3 = hex("ff1f4b"), BorderSizePixel = 0 }, red)
	make("UIGradient", { Rotation = ({ 90, 180, 270, 0 })[i + 1], Transparency = NumberSequence.new(0.45, 1) }, edge)
end
local warnArea = Kit.area(gui, "ZoneWarn", Vector2.new(0.5, 0), Vector2.new(0, 186), Vector2.new(420, 150))
warnArea.Visible = false
local seconds = Kit.title(warnArea, "", 60, Color3.new(1, 1, 1), hex("ff8fa6"), { Size = UDim2.new(1, 0, 0, 90) })
Kit.text(warnArea, "GO BACK", 18, { Size = UDim2.new(1, 0, 0, 30), Position = UDim2.fromOffset(0, 92), TextColor3 = Theme.Yellow })
local lastSecond = 0

-- The wall stops you. It also pushes you when it moves, but never through a wall and never over an edge: then it passes, and the seconds run.
local inside, INNER = true, 1.7
local function hold(index: number, x: number, z: number, r: number)
	local character = player.Character
	local root = character and character:FindFirstChild("HumanoidRootPart") :: BasePart?
	if not root then
		return
	end
	local rel = root.Position - MapBuilder.origin(index)
	local out = Vector3.new(rel.X - x, 0, rel.Z - z)
	local d = out.Magnitude
	if d < r - INNER then
		inside = true
		return
	elseif not inside or root.Anchored then
		return
	end
	local need = d - (r - INNER)
	local unit = out.Unit
	local free = need < 8 and not workspace:Raycast(root.Position, -unit * (need + 1.1), look)
	if free then
		local here = floorAt(root.Position, 13)
		if not here or floorAt(root.Position - unit * (need + 0.6), 17) then
			root.CFrame -= unit * need
			local v = root.AssemblyLinearVelocity
			local outward = v:Dot(unit)
			if outward > 0 then
				root.AssemblyLinearVelocity = v - unit * outward
			end
			return
		end
	end
	if d > r + 1 then
		inside = false
	end
end

local wasMoving, shown = false, 0
RunService.Heartbeat:Connect(function(dt)
	local index = player:GetAttribute("Map") :: number?
	local g = if index then matches:FindFirstChild(tostring(index)) else nil
	local phase = g and g:GetAttribute("Phase")
	local now = workspace:GetServerTimeNow()
	local x, z, r, moved = nil :: number?, 0, 0, 0
	if g and (phase == "Fight" or phase == "RoundEnd") then
		x, z, r, moved = Zone.at(g, now)
	end
	local out = player:GetAttribute("ZoneOut") :: number?
	red.Visible, warnArea.Visible = out ~= nil, out ~= nil
	if out then
		local left = math.max(0, math.ceil(out - now))
		if left ~= lastSecond then
			lastSecond = left
			seconds.Text = tostring(left)
			FX.bump(seconds)
			Sounds.play("tick")
		end
	end
	if not index or not g or not x then
		remove()
		inside, wasMoving, shown = true, false, 0
		return
	end
	local place = workspace:FindFirstChild("Maps") and workspace.Maps:FindFirstChild(tostring(index))
	if place and look.FilterDescendantsInstances[1] ~= place then
		look.FilterDescendantsInstances = { place, workspace.Terrain }
	end
	if phase == "Fight" and not player:GetAttribute("Out") then
		hold(index, x, z, r)
	end
	if not wall or wall.index ~= index then
		remove()
		wall = build(index)
	end
	local moving = moved > 0 and moved < 1
	if moving and not wasMoving then
		Sounds.play("zone_go")
	end
	wasMoving = moving
	shown = math.min(1, shown + dt)
	local w = wall :: Wall
	move(w, x, z, r)
	w.round.Transparency = 1 - (1 - CLEAR + 0.02 * math.sin(os.clock() * 1.6)) * shown -- breathes a little
end)
