--!strict
--!native
-- The plan of a map with everything that moves on it: you, your team, the zone. Used by the minimap and by the big map (M).
-- Pictures: tools/maps/v6/doors/radar.py -> Shared/MapRadar
local AssetService = game:GetService("AssetService")
local EncodingService = game:GetService("EncodingService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Kit = require(script.Parent.Kit)
local Theme = require(script.Parent.Theme)
local Shared = ReplicatedStorage:WaitForChild("Shared")
local MapBuilder = require(Shared:WaitForChild("Maps"):WaitForChild("MapBuilder"))
local Zone = require(Shared:WaitForChild("Zone"))
local matches = ReplicatedStorage:WaitForChild("Matches")
local player = Players.LocalPlayer
local make, hex = Kit.make, Color3.fromHex
local Radar = {}
Radar.Violet = hex("b46bff")

local function image(width: number, height: number, pixels: buffer): (Content, EditableImage)
	local picture = AssetService:CreateEditableImage({ Size = Vector2.new(width, height) })
	picture:WritePixelsBuffer(Vector2.zero, Vector2.new(width, height), pixels)
	return Content.fromObject(picture), picture
end

-- 1. The plan. Only the last one stays in memory.
local shown: { index: number, content: Content, picture: EditableImage }? = nil
local function plan(index: number): Content?
	if shown and shown.index == index then
		return shown.content
	end
	local name = string.gsub(MapBuilder.Data[index].Name, " ", "")
	local ok, content, picture = pcall(function()
		local d = (require :: any)(Shared:WaitForChild("MapRadar"):WaitForChild(name))
		local raw = EncodingService:DecompressBuffer(EncodingService:Base64Decode(buffer.fromstring(d.Data)), Enum.CompressionAlgorithm.Zstd)
		local colors = table.create(64, 0)
		for c = 0, 63 do
			-- a map by moonlight: most of the colour is gone, what is left is violet
			local r, gr, b = buffer.readu8(raw, c * 3), buffer.readu8(raw, c * 3 + 1), buffer.readu8(raw, c * 3 + 2)
			local grey = r * 0.3 + gr * 0.59 + b * 0.11
			r, gr, b = (grey + (r - grey) * 0.3) * 0.62, (grey + (gr - grey) * 0.3) * 0.57, math.min(255, (grey + (b - grey) * 0.3) * 0.84 + 10)
			colors[c + 1] = math.floor(r) + math.floor(gr) * 256 + math.floor(b) * 65536 + 4278190080
		end
		local count = d.Width * d.Height
		local pixels = buffer.create(count * 4)
		for i = 0, count - 1 do
			buffer.writeu32(pixels, i * 4, colors[buffer.readu8(raw, 192 + i) + 1])
		end
		return image(d.Width, d.Height, pixels)
	end)
	if not ok then
		warn("Plan of " .. name .. ": " .. tostring(content))
		return nil
	end
	local old = shown
	shown = { index = index, content = content, picture = picture :: any }
	if old then
		task.delay(1, function()
			old.picture:Destroy()
		end)
	end
	return content
end

-- 2. Small drawn pictures: white, they get their colour from ImageColor3
local sprites: { [string]: Content } = {}
local function sprite(name: string): Content
	if not sprites[name] then
		local n = if name == "hole" then 256 else 96
		local pixels, half = buffer.create(n * n * 4), n / 2
		for y = 0, n - 1 do
			for x = 0, n - 1 do
				local u, v = (x + 0.5 - half) / half, (y + 0.5 - half) / half
				local alpha, light = 0, 255
				if name == "hole" then -- clear inside, tinted outside: the closed part of the map
					alpha = math.clamp((math.sqrt(u * u + v * v) - 0.5) * 128 + 0.5, 0, 1) * 96
				elseif name == "cone" then -- where you look: opens upwards
					local d, a = math.sqrt(u * u + v * v), math.abs(math.atan2(u, -v))
					alpha = math.clamp((0.6 - a) * 14, 0, 1) * math.clamp(1 - d, 0, 1) * 170
				else -- arrow: a dart that points up, with a dark edge
					local function dart(grow: number): number
						local side = 0.5 * (v + 0.78) / 1.36 + grow * 1.1 -- half width at this height
						local foot = 0.62 - (0.5 - math.abs(u)) * 0.55 -- the notch at the back
						return math.clamp(math.min(side - math.abs(u), foot + grow - v, v + 0.78 + grow * 2) * half * 0.9 + 0.5, 0, 1)
					end
					alpha = dart(0.13) * 255
					light = dart(0) * 255
				end
				buffer.writeu32(pixels, (y * n + x) * 4, math.floor(light) * 65793 + math.floor(alpha) * 16777216)
			end
		end
		sprites[name] = (image(n, n, pixels))
	end
	return sprites[name]
end

local function info(index: number): Instance?
	return matches:FindFirstChild(tostring(index))
end
local function friends(index: number): { Player }
	local list = {}
	for _, p in Players:GetPlayers() do
		local mine = p == player or not player:GetAttribute("FreeForAll") and p:GetAttribute("Side") == player:GetAttribute("Side")
		if p:GetAttribute("Map") == index and mine and not p:GetAttribute("Out") then
			table.insert(list, p)
		end
	end
	return list
end

export type Layer = { frame: Frame, at: (Vector3) -> Vector2, step: () -> (), index: number, arrow: ImageLabel }

-- s = pixels for one stud, big = size of the arrows
function Radar.layer(parent: Instance, index: number, s: number, big: number, z: number): Layer
	local map, origin = MapBuilder.Data[index], MapBuilder.origin(index)
	local wide, deep = map.Wide * s, map.Deep * s
	local frame = make("Frame", { Name = "Plan", Size = UDim2.fromOffset(wide, deep), BackgroundColor3 = Theme.Glass, BorderSizePixel = 0, ZIndex = z }, parent) :: Frame
	local content = plan(index)
	if content then
		make("ImageLabel", { Name = "Picture", Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1, ImageContent = content, ZIndex = z }, frame)
	end
	local function at(position: Vector3): Vector2
		return Vector2.new((position.X - origin.X) * s + wide / 2, (position.Z - origin.Z) * s + deep / 2)
	end
	-- the part of the map that is closed already
	local shade = make("Frame", { Name = "Closed", BackgroundTransparency = 1, Size = UDim2.fromScale(1, 1), ZIndex = z + 1 }, frame) :: Frame
	local hole = make("ImageLabel", { Name = "Hole", AnchorPoint = Vector2.new(0.5, 0.5), BackgroundTransparency = 1, ImageContent = sprite("hole"), ImageColor3 = hex("7a2bff"), ZIndex = z + 1 }, shade) :: ImageLabel
	local rest: { Frame } = {}
	for i = 1, 4 do
		rest[i] = make("Frame", { BackgroundColor3 = hex("7a2bff"), BackgroundTransparency = 1 - 96 / 255, BorderSizePixel = 0, ZIndex = z + 1 }, shade) :: Frame
	end
	local function circle(name: string, color: Color3, thick: number): (Frame, UIStroke)
		local ring = make("Frame", { Name = name, AnchorPoint = Vector2.new(0.5, 0.5), BackgroundTransparency = 1, ZIndex = z + 2 }, frame) :: Frame
		make("UICorner", { CornerRadius = UDim.new(0.5, 0) }, ring)
		return ring, Kit.stroke(ring, thick, color)
	end
	local safeRing, safeLine = circle("Next", Color3.new(1, 1, 1), 2)
	local wallRing = circle("Wall", hex("d9a6ff"), 3.5)
	-- arrows
	local marks: { [Player]: ImageLabel } = {}
	local function arrow(size: number, color: Color3, layer: number): ImageLabel
		return make("ImageLabel", { AnchorPoint = Vector2.new(0.5, 0.5), Size = UDim2.fromOffset(size, size), BackgroundTransparency = 1, ImageContent = sprite("arrow"), ImageColor3 = color, ZIndex = layer }, frame)
	end
	local cone = make("ImageLabel", { Name = "Look", AnchorPoint = Vector2.new(0.5, 0.5), Size = UDim2.fromOffset(big * 5, big * 5), BackgroundTransparency = 1, ImageContent = sprite("cone"), ImageColor3 = hex("f4e6c0"), ZIndex = z + 3 }, frame) :: ImageLabel
	local me = arrow(big, Theme.Yellow, z + 6)
	me.Name = "Me"

	local function step()
		local g = info(index)
		local now = workspace:GetServerTimeNow()
		local x, zz, r, moved
		if g then
			x, zz, r, moved = Zone.at(g, now)
		end
		shade.Visible, wallRing.Visible, safeRing.Visible = x ~= nil, x ~= nil, x ~= nil
		if g and x and zz and r then
			local cx, cy, pr = x * s + wide / 2, zz * s + deep / 2, r * s
			hole.Position, hole.Size = UDim2.fromOffset(cx, cy), UDim2.fromOffset(pr * 4, pr * 4)
			local l, t, w, b = cx - pr * 2, cy - pr * 2, cx + pr * 2, cy + pr * 2
			local far = 2000
			rest[1].Position, rest[1].Size = UDim2.fromOffset(-far, -far), UDim2.fromOffset(wide + far * 2, math.max(t + far, 0))
			rest[2].Position, rest[2].Size = UDim2.fromOffset(-far, b), UDim2.fromOffset(wide + far * 2, math.max(deep + far - b, 0))
			rest[3].Position, rest[3].Size = UDim2.fromOffset(-far, t), UDim2.fromOffset(math.max(l + far, 0), pr * 4)
			rest[4].Position, rest[4].Size = UDim2.fromOffset(w, t), UDim2.fromOffset(math.max(wide + far - w, 0), pr * 4)
			wallRing.Position, wallRing.Size = UDim2.fromOffset(cx, cy), UDim2.fromOffset(pr * 2, pr * 2)
			local to = g:GetAttribute("ZoneTo") :: Vector3
			safeRing.Position, safeRing.Size = UDim2.fromOffset(to.X * s + wide / 2, to.Y * s + deep / 2), UDim2.fromOffset(to.Z * s * 2, to.Z * s * 2)
			safeRing.Visible = (moved or 0) < 1
			safeLine.Transparency = 0.25 + 0.25 * math.sin(now * 4)
		end
		local camera = workspace.CurrentCamera
		local look = camera.CFrame.LookVector
		local seen: { [Player]: boolean } = {}
		me.Visible, cone.Visible = false, false
		for _, p in friends(index) do
			local root = p.Character and p.Character:FindFirstChild("HumanoidRootPart") :: BasePart?
			if not root then
				continue
			end
			local spot = at(root.Position)
			if p == player then
				local turn = math.deg(math.atan2(look.X, -look.Z))
				me.Visible, cone.Visible = true, true
				me.Position, cone.Position = UDim2.fromOffset(spot.X, spot.Y), UDim2.fromOffset(spot.X, spot.Y)
				me.Rotation, cone.Rotation = turn, turn
				if player:GetAttribute("Flying") then -- the bullet carries the view
					local b = at(camera.CFrame.Position)
					cone.Position = UDim2.fromOffset(b.X, b.Y)
				end
			else
				seen[p] = true
				local mark = marks[p] or arrow(big * 0.85, hex("8df0c2"), z + 5)
				marks[p] = mark
				local dir = root.CFrame.LookVector
				mark.Position, mark.Rotation = UDim2.fromOffset(spot.X, spot.Y), math.deg(math.atan2(dir.X, -dir.Z))
			end
		end
		for p, mark in marks do
			if not seen[p] then
				mark:Destroy()
				marks[p] = nil
			end
		end
	end
	return { frame = frame, at = at, step = step, index = index, arrow = me }
end

return Radar
