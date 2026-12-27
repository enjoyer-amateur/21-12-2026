--!strict
--!native
-- The zone wall: how it looks, and that you can't walk out through it. The server counts who is outside (Match.luau).
local AssetService = game:GetService("AssetService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local UI = script.Parent:WaitForChild("UI")
local Kit = require(UI:WaitForChild("Kit"))
local FX = require(UI:WaitForChild("FX"))
local Theme = require(UI:WaitForChild("Theme"))
local Windows = require(UI:WaitForChild("Windows"))
local Effects = require(script.Parent:WaitForChild("Effects"))
local Sounds = require(script.Parent:WaitForChild("Sounds"))
local Shared = ReplicatedStorage:WaitForChild("Shared")
local MapBuilder = require(Shared:WaitForChild("Maps"):WaitForChild("MapBuilder"))
local Zone = require(Shared:WaitForChild("Zone"))
local matches = ReplicatedStorage:WaitForChild("Matches")
local player = Players.LocalPlayer
local make, hex = Kit.make, Color3.fromHex
while not Windows.isReady() do
	task.wait()
end

local COUNT, ARCS = 44, 16 -- glass panels, pieces of the honeycomb
local HIGH = 170 -- studs, the wall is brightest in the middle (at the height of the ground)
local CALM, MOVE, LAST = hex("4fb4ff"), hex("a55cff"), hex("ff3d78") -- waits, moves, last seconds

-- Honeycomb, drawn once. Bright lines with a soft glow, fades to the top and to the bottom, repeats sideways.
local comb: Content? = nil
local function honeycomb(): Content?
	if comb then
		return comb
	end
	local ok, problem = pcall(function()
		local w, h = 256, 512
		local across = 6 -- cells in one picture
		local a = w / across -- width of a cell
		local row = h / 12 -- height of a row (close to a regular honeycomb)
		local pixels = buffer.create(w * h * 4)
		for y = 0, h - 1 do
			local v = math.abs(y + 0.5 - h / 2) / (h / 2)
			local fade = (1 - v) ^ 1.5
			for x = 0, w - 1 do
				local best, second = math.huge, math.huge
				local n = math.floor(y / row)
				for r = n - 1, n + 1 do
					local shift = if r % 2 == 0 then 0 else 0.5
					local c = math.floor(x / a - shift + 0.5)
					for q = c - 1, c + 1 do
						local dx, dy = x - (q + shift) * a, (y - (r + 0.5) * row) * 0.8660254 * a / row
						local d = math.sqrt(dx * dx + dy * dy)
						if d < best then
							best, second = d, best
						elseif d < second then
							second = d
						end
					end
				end
				local gap = second - best -- 0 on the line between two cells
				local alpha = (math.clamp(1 - gap / 2.4, 0, 1) * 0.9 + math.clamp(1 - gap / 17, 0, 1) ^ 2 * 0.36 + 0.05) * fade
				buffer.writeu32(pixels, (y * w + x) * 4, 16777215 + math.floor(math.min(alpha, 1) * 255) * 16777216)
			end
			if y % 64 == 63 then
				task.wait()
			end
		end
		local picture = AssetService:CreateEditableImage({ Size = Vector2.new(w, h) })
		picture:WritePixelsBuffer(Vector2.zero, Vector2.new(w, h), pixels)
		comb = Content.fromObject(picture)
	end)
	if not ok then
		warn("Zone picture: " .. tostring(problem))
	end
	return comb
end

type Wall = {
	folder: Folder, index: number, panels: { Part }, points: { Attachment }, beams: { Beam }, waves: { Beam },
	feet: { Attachment }, heights: { number }, line: { Beam }, lamps: { PointLight }, sparks: { Part }, emitters: { ParticleEmitter }, hum: Sound, at: number, shown: number,
}
local wall: Wall? = nil
local function part(parent: Instance): Part
	local p = Instance.new("Part")
	p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = true, false, false, false, false
	p.Transparency = 1
	p.Parent = parent
	return p
end
local function build(index: number): Wall
	local folder = Instance.new("Folder")
	folder.Name = "Zone"
	local hub = part(folder) -- carries all points
	hub.Size = Vector3.one
	hub.CFrame = CFrame.new(MapBuilder.origin(index))
	local function point(): Attachment
		local a = Instance.new("Attachment")
		a.Parent = hub
		return a
	end
	local w: Wall = { folder = folder, index = index, panels = {}, points = {}, beams = {}, waves = {}, feet = {}, heights = {}, line = {}, lamps = {}, sparks = {}, emitters = {}, hum = nil :: any, at = 0, shown = 0 }
	for i = 1, COUNT do
		local p = part(folder)
		p.Material = Enum.Material.Neon
		p.Transparency = 0.9
		w.panels[i] = p
		w.feet[i] = point()
		w.heights[i] = 0
	end
	for i = 1, ARCS do
		w.points[i] = point()
	end
	local picture = honeycomb()
	for i = 1, ARCS do
		for layer = 1, 2 do
			local b = Instance.new("Beam")
			b.Attachment0, b.Attachment1 = w.points[i], w.points[i % ARCS + 1]
			b.FaceCamera, b.Segments = false, 10
			b.Width0, b.Width1 = HIGH, HIGH
			b.LightInfluence, b.LightEmission, b.Brightness = 0, 0.7, if layer == 1 then 1.7 else 1.1
			b.TextureMode = Enum.TextureMode.Static
			b.TextureLength = if layer == 1 then 86 else 210
			b.TextureSpeed = if layer == 1 then 0.03 else -0.05
			b.Transparency = NumberSequence.new(if layer == 1 then 0.25 else 0.62)
			if picture then
				b.TextureContent = picture
			end
			b.Parent = folder
			table.insert(if layer == 1 then w.beams else w.waves, b)
		end
	end
	for i = 1, COUNT do -- the bright line where the wall touches the ground
		local b = Instance.new("Beam")
		b.Attachment0, b.Attachment1 = w.feet[i], w.feet[i % COUNT + 1]
		b.FaceCamera, b.Segments = true, 1
		b.Width0, b.Width1 = 0.9, 0.9
		b.LightInfluence, b.LightEmission, b.Brightness = 0, 1, 2.4
		b.Transparency = NumberSequence.new(0.15)
		b.Parent = folder
		w.line[i] = b
	end
	for i = 1, 5 do -- light on the ground, always at the part of the wall next to you
		local p = part(folder)
		p.Size = Vector3.new(26, 0.4, 0.4)
		local light = Instance.new("PointLight")
		light.Range, light.Brightness, light.Shadows = 34, 1.5, false
		light.Parent = p
		w.lamps[i], w.sparks[i] = light, p
		local n, k = NumberSequence.new, NumberSequenceKeypoint.new
		w.emitters[i] = Effects.emitter(p, "glow", { Enabled = true, Rate = 13, LightEmission = 1, LightInfluence = 0, Brightness = 2, Lifetime = NumberRange.new(1.6, 3), Speed = NumberRange.new(3, 7), EmissionDirection = Enum.NormalId.Top, SpreadAngle = Vector2.new(5, 5), Size = n({ k(0, 0.12), k(0.3, 0.42), k(1, 0) }), Transparency = n({ k(0, 1), k(0.2, 0.15), k(1, 1) }) })
	end
	w.hum = Sounds.loop("zone", w.sparks[3])
	folder.Parent = workspace
	return w
end

local look = RaycastParams.new()
look.FilterType = Enum.RaycastFilterType.Include
local function floorAt(from: Vector3, far: number): RaycastResult?
	return workspace:Raycast(from, Vector3.new(0, -far, 0), look)
end

local function move(w: Wall, x: number, z: number, r: number, color: Color3, power: number)
	local origin = MapBuilder.origin(w.index)
	local map = MapBuilder.Data[w.index]
	local base = (map.Spawn.Y + map.SpawnRed.Y) / 2
	local middle = origin + Vector3.new(x, base, z)
	local wide = 2 * r * math.tan(math.pi / COUNT)
	local frames = table.create(COUNT)
	for i, p in w.panels do
		local a = (i - 0.5) / COUNT * math.pi * 2
		p.Size = Vector3.new(0.15, HIGH * 0.62, wide)
		p.Color = color
		p.Transparency = 0.915 - 0.03 * power + 0.018 * math.sin(os.clock() * 1.7 + i * 0.9)
		frames[i] = CFrame.new(middle) * CFrame.Angles(0, -a, 0) * CFrame.new(r * math.cos(math.pi / COUNT), 0, 0)
	end
	workspace:BulkMoveTo(w.panels, frames, Enum.BulkMoveMode.FireCFrameChanged)
	-- honeycomb: curved ribbons that stand upright. A ribbon leaves its point along X and is wide along Z.
	local curve = 4 / 3 * math.tan(math.pi / ARCS / 2) * r
	local tones = ColorSequence.new(color:Lerp(Color3.new(1, 1, 1), 0.25), color)
	for i, point in w.points do
		local a = (i - 1) / ARCS * math.pi * 2
		local out = Vector3.new(math.cos(a), 0, math.sin(a))
		local along = Vector3.new(-math.sin(a), 0, math.cos(a))
		point.CFrame = CFrame.fromMatrix(Vector3.new(x, base, z) + out * r, along, out, along:Cross(out))
	end
	for i, b in w.beams do
		b.CurveSize0, b.CurveSize1 = curve, curve
		b.Color = tones
		local other = w.waves[i]
		other.CurveSize0, other.CurveSize1 = curve, curve
		other.Color = tones
	end
	-- foot line: a few new heights in every step
	for _ = 1, 6 do
		w.at = w.at % COUNT + 1
		local a = (w.at - 1) / COUNT * math.pi * 2
		local hit = floorAt(middle + Vector3.new(math.cos(a) * r, 70, math.sin(a) * r), 170)
		w.heights[w.at] = if hit then hit.Position.Y - origin.Y + 0.25 else -500
	end
	local bright = ColorSequence.new(color:Lerp(Color3.new(1, 1, 1), 0.45))
	for i, foot in w.feet do
		local a = (i - 1) / COUNT * math.pi * 2
		foot.Position = Vector3.new(x + math.cos(a) * r, w.heights[i], z + math.sin(a) * r)
	end
	for i, b in w.line do
		local h, g = w.heights[i], w.heights[i % COUNT + 1]
		b.Enabled = math.abs(h - g) < 26 and h > -400
		b.Color = bright
	end
	-- light, sparks and sound at the nearest part
	local eye = workspace.CurrentCamera.CFrame.Position - middle
	local near = math.atan2(eye.Z, eye.X)
	for i, p in w.sparks do
		local a = near + (i - 3) * math.min(24 / r, 0.9)
		local spot = middle + Vector3.new(math.cos(a) * r, 0, math.sin(a) * r)
		local k = math.floor((a / (math.pi * 2)) % 1 * COUNT + 0.5) % COUNT + 1
		local y = if w.heights[k] > -400 then origin.Y + w.heights[k] else workspace.CurrentCamera.CFrame.Position.Y - 4
		p.CFrame = CFrame.lookAlong(Vector3.new(spot.X, y + 2.5, spot.Z), Vector3.new(math.cos(a), 0, math.sin(a)))
		w.lamps[i].Color = color
		w.lamps[i].Brightness = 1.2 + 0.8 * power + 0.2 * math.sin(os.clock() * 2.2 + i)
		w.emitters[i].Color = bright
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
local seconds = Kit.title(warnArea, "", 60, Color3.new(1, 1, 1), hex("ff6b85"), { Size = UDim2.new(1, 0, 0, 90) })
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

local wasMoving, clock = false, 0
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
		inside, wasMoving = true, false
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
	clock += dt
	if clock > 1 / 20 then -- the wall itself moves slowly
		local w = wall :: Wall
		w.shown = math.min(1, w.shown + clock)
		clock = 0
		local rest = (g:GetAttribute("Ends") or now) - now
		local color = if moved <= 0 then CALM:Lerp(MOVE, math.clamp(1 - ((g:GetAttribute("ZoneBegin") or now) - now) / 4, 0, 1)) else MOVE:Lerp(LAST, math.clamp((moved - 0.6) / 0.35, 0, 1))
		move(w, x, z, r, color, if moving then 1 elseif rest < 25 then 0.8 else 0)
	end
end)
