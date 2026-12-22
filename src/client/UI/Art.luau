--!strict
-- Icons and textures, drawn at runtime from packed data (nothing uploaded).
-- Before release: upload them and swap this file, or allow "Mesh / Image APIs" in the game's security settings.
local AssetService = game:GetService("AssetService")
local EncodingService = game:GetService("EncodingService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Data = ReplicatedStorage:WaitForChild("Shared"):WaitForChild("UIArt")
local Index = require(Data:WaitForChild("Index")) :: any

local Art = {}
local textures: { [string]: Content } = {}
local offsets: { [string]: Vector2 } = {}
local atlas: Content?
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
			colors[v + 1] = buffer.readu8(raw, p) + buffer.readu8(raw, p + 1) * 256 + buffer.readu8(raw, p + 2) * 65536 + a * 16777216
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
	end
end

function Art.texture(image: ImageLabel, name: string)
	if textures[name] then
		image.ImageContent = textures[name]
	end
end

return Art
