--!strict
-- Icons and textures, drawn at runtime from packed data (nothing uploaded).
-- Before release: upload them and swap this file, or allow "Mesh / Image APIs" in the game's security settings.
local AssetService = game:GetService("AssetService")
local EncodingService = game:GetService("EncodingService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Picture = require(script.Parent:WaitForChild("Picture"))
local Data = ReplicatedStorage:WaitForChild("Shared"):WaitForChild("UIArt")
local Index = require(Data:WaitForChild("Index")) :: any

local Art = {}
local textures: { [string]: Content } = {}
local offsets: { [string]: Vector2 } = {}
local atlas: Content?
local Worn = require(Data:WaitForChild("WornIndex")) :: any -- metal, chipped paint, tape (tools/ui/worn_art.py)
local SIZE = Index.IconSize

local function unpackFiles(name: string, count: number): buffer
	local text = {}
	for i = 1, count do
		text[i] = (require :: any)(Data:WaitForChild(name .. i))
	end
	local packed = EncodingService:Base64Decode(buffer.fromstring(table.concat(text)))
	return EncodingService:DecompressBuffer(packed, Enum.CompressionAlgorithm.Zstd)
end

local function toContent(width: number, height: number, pixels: buffer): Content
	local image = AssetService:CreateEditableImage({ Size = Vector2.new(width, height) })
	image:WritePixelsBuffer(Vector2.zero, Vector2.new(width, height), pixels)
	return Content.fromObject(image)
end

-- The icons of the pack are shiny and new. Here they get old: less colour, a little darker, the white turns to bone.
local function old(r: number, g: number, b: number): (number, number, number)
	local grey = r * 0.3 + g * 0.59 + b * 0.11
	r, g, b = grey + (r - grey) * 0.62, grey + (g - grey) * 0.62, grey + (b - grey) * 0.62
	return math.floor(r * 0.93 + 4), math.floor(g * 0.87 + 4), math.floor(b * 0.76 + 3)
end
local function buildWorn()
	local raw = unpackFiles("Worn", Worn.Files)
	local at = 0
	for _, entry in Worn.Pictures do
		local wide, high = entry[2], entry[3]
		local count = wide * high
		local pixels = buffer.create(count * 4)
		local colors = table.create(64, 0)
		for c = 0, 63 do
			colors[c + 1] = buffer.readu8(raw, at + c * 3) + buffer.readu8(raw, at + c * 3 + 1) * 256 + buffer.readu8(raw, at + c * 3 + 2) * 65536
		end
		at += 192
		for i = 0, count - 1 do
			buffer.writeu32(pixels, i * 4, colors[buffer.readu8(raw, at + i) + 1] + buffer.readu8(raw, at + count + i) * 16777216)
		end
		at += count * 2
		textures[entry[1]] = toContent(wide, high, pixels)
	end
end

local function buildAtlas()
	local raw = unpackFiles("Icons", Index.IconFiles)
	local side = 1024
	local perRow = side // SIZE
	local pixels = buffer.create(side * side * 4)
	local stride = 96 + SIZE * SIZE
	for i, name in Index.Icons do
		local base = (i - 1) * stride
		local ox, oy = ((i - 1) % perRow) * SIZE, ((i - 1) // perRow) * SIZE
		offsets[name] = Vector2.new(ox, oy)
		local colors = table.create(256, 0)
		for v = 0, 255 do -- 5 bits colour, 3 bits opacity
			local p, a = base + (v % 32) * 3, (v // 32) * 255 // 7
			local r, g, b = old(buffer.readu8(raw, p), buffer.readu8(raw, p + 1), buffer.readu8(raw, p + 2))
			colors[v + 1] = r + g * 256 + b * 65536 + a * 16777216
		end
		for y = 0, SIZE - 1 do
			local from, to = base + 96 + y * SIZE, ((oy + y) * side + ox) * 4
			for x = 0, SIZE - 1 do
				buffer.writeu32(pixels, to + x * 4, colors[buffer.readu8(raw, from + x) + 1])
			end
		end
	end
	atlas = toContent(side, side, pixels)
end

function Art.load(): boolean
	local ok, problem = pcall(function()
		local raw = unpackFiles("Textures", Index.TextureFiles)
		local at = 0
		for _, entry in Index.Textures do
			local name, size = entry[1], entry[2]
			local pixels = buffer.create(size * size * 4)
			buffer.copy(pixels, 0, raw, at, size * size * 4)
			at += size * size * 4
			textures[name] = toContent(size, size, pixels)
		end
		buildWorn()
		buildAtlas()
	end)
	if not ok then
		warn("UI pictures could not be drawn: " .. tostring(problem))
	end
	return ok
end

function Art.icon(image: ImageLabel, name: string)
	if atlas and offsets[name] then
		image.ImageContent = atlas
		image.ImageRectOffset = offsets[name]
		image.ImageRectSize = Vector2.new(SIZE, SIZE)
		image:SetAttribute("Pic", name)
	end
end

function Art.texture(image: ImageLabel, name: string)
	if textures[name] then
		image.ImageContent = textures[name]
		image:SetAttribute("Pic", name)
	end
end

-- Pictures of the maps (Shared/MapPictures, one file for each map), unpacked when they are needed.
-- Cards and voting screens get them at half size, they stay in memory. The loading screen gets the full size, only one is kept.
local small: { [string]: Content } = {}
local large: { name: string, content: Content }? = nil
local busy, urgent = false, 0
local function unpackMap(name: string, half: boolean, first: boolean?): Content?
	local file = ReplicatedStorage.Shared:WaitForChild("MapPictures"):WaitForChild((string.gsub(name, " ", "")), 10)
	if not file then
		warn("There is no picture of " .. name)
		return nil
	end
	-- one after the other, the loading screen goes first
	urgent += if first then 1 else 0
	while busy or urgent > 0 and not first do
		task.wait()
	end
	urgent -= if first then 1 else 0
	local have = if half then small[name] else (if large and large.name == name then large.content else nil)
	if have then
		return have
	end
	busy = true
	local begin = os.clock()
	local ok, result = pcall(function()
		local packed = (require :: any)(file)
		local wide, high, pixels = Picture.unpack(packed, half, function()
			if os.clock() - begin > (if first then 0.012 else 0.005) then -- never longer than this in one frame
				task.wait()
				begin = os.clock()
			end
		end)
		return toContent(wide, high, pixels)
	end)
	busy = false
	if not ok then
		warn("Map picture " .. name .. ": " .. tostring(result))
		return nil
	end
	if half then
		small[name] = result
	else
		local old = large
		large = { name = name, content = result }
		if old then
			task.delay(2, function()
				(old.content.Object :: any):Destroy()
			end)
		end
	end
	return result
end
function Art.map(image: ImageLabel, name: string, full: boolean?)
	image:SetAttribute("Map", name)
	local function show(content: Content?)
		if content and image:GetAttribute("Map") == name then
			image.ImageContent = content
		end
	end
	if full and large and large.name == name then
		show(large.content)
		return
	end
	if small[name] then
		show(small[name])
	end
	if full or not small[name] then
		task.spawn(function()
			if not small[name] then
				show(unpackMap(name, true, full))
			end
			if full then
				show(unpackMap(name, false, true)) -- the sharp one comes a moment later
			end
		end)
	end
end

return Art
