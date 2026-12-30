--!strict
--!native
--!optimize 2
-- Unpacks the pictures of the maps (made by tools/maps/pictures.py): 8 x 8 blocks of cosine waves like in a JPEG.
-- half = true gives the picture at half size, four times faster: enough for cards and voting screens.
local EncodingService = game:GetService("EncodingService")

export type Packed = { Width: number, Height: number, Keep: { number }, Light: { number }, Color: { number }, Data: string }
local Picture = {}

-- the way through a block, from slow waves to fast ones
local ZIGZAG: { number } = table.create(64, 0)
do
	local list = {}
	for i = 0, 63 do
		local v, u = i // 8, i % 8
		table.insert(list, { i, (v + u) * 16 + (if (v + u) % 2 == 1 then v else u) })
	end
	table.sort(list, function(a, b)
		return a[2] < b[2]
	end)
	for k, item in list do
		ZIGZAG[k] = item[1]
	end
end

local function waves(n: number): { number } -- [wave * n + place + 1]
	local t = table.create(n * n, 0)
	for k = 0, n - 1 do
		for x = 0, n - 1 do
			t[k * n + x + 1] = math.sqrt((if k == 0 then 1 else 2) / n) * math.cos((2 * x + 1) * k * math.pi / 2 / n)
		end
	end
	return t
end
local WAVES = { [4] = waves(4), [8] = waves(8) }

-- One colour plane -> numbers 0..255. Returns where the next plane begins.
local function plane(raw: buffer, at: number, across: number, down: number, keep: number, steps: { number }, n: number, rest: () -> ()): (buffer, number)
	local blocks, wide = across * down, across * n
	local out = buffer.create(blocks * n * n)
	local wave, small = WAVES[n], n / 8
	local c, half = table.create(64, 0), table.create(64, 0)
	local last = 0
	-- the waves that matter for this size
	local ks, vs, us, qs = {}, {}, {}, {}
	for k = 2, keep do
		local v, u = ZIGZAG[k] // 8, ZIGZAG[k] % 8
		if v < n and u < n then
			table.insert(ks, k)
			table.insert(vs, v)
			table.insert(us, u)
			table.insert(qs, steps[k] * small)
		end
	end
	local waveCount, first = #ks, steps[1] * small
	for b = 0, blocks - 1 do
		if b % (across * 2) == 0 and b > 0 then
			rest()
		end
		local step = buffer.readu8(raw, at + b) + buffer.readu8(raw, at + blocks + b) * 256
		last += if step > 32767 then step - 65536 else step
		for i = 1, n * n do
			c[i] = 0
		end
		c[1] = last * first
		local top, right = 0, 0 -- the highest waves of this block
		for j = 1, waveCount do
			local value = buffer.readi8(raw, at + blocks * ks[j] + b)
			if value ~= 0 then
				local v, u = vs[j], us[j]
				c[v * n + u + 1] = value * qs[j]
				if v > top then
					top = v
				end
				if u > right then
					right = u
				end
			end
		end
		local from = (b // across) * n * wide + (b % across) * n
		if top == 0 and right == 0 then
			local v = math.clamp(math.round(c[1] / n + 128), 0, 255)
			for y = 0, n - 1 do
				buffer.fill(out, from + y * wide, v, n)
			end
			continue
		end
		for v = 0, top do -- across
			for x = 0, n - 1 do
				local sum = 0
				for u = 0, right do
					sum += c[v * n + u + 1] * wave[u * n + x + 1]
				end
				half[v * n + x + 1] = sum
			end
		end
		for y = 0, n - 1 do -- down
			for x = 0, n - 1 do
				local sum = 128.5
				for v = 0, top do
					sum += half[v * n + x + 1] * wave[v * n + y + 1]
				end
				buffer.writeu8(out, from + y * wide + x, if sum < 0 then 0 elseif sum > 255 then 255 else sum // 1)
			end
		end
	end
	return out, at + blocks * (keep + 1)
end

-- rest() is called again and again: the caller decides when to wait a frame
function Picture.unpack(p: Packed, halfSize: boolean, rest: () -> ()): (number, number, buffer)
	local raw = EncodingService:DecompressBuffer(EncodingService:Base64Decode(buffer.fromstring(p.Data)), Enum.CompressionAlgorithm.Zstd)
	local n = if halfSize then 4 else 8
	local across, down = p.Width // 8, p.Height // 8
	local light, toBlue = plane(raw, 0, across, down, p.Keep[1], p.Light, n, rest)
	local blue, toRed = plane(raw, toBlue, across // 2, down // 2, p.Keep[2], p.Color, n, rest)
	local red = plane(raw, toRed, across // 2, down // 2, p.Keep[3], p.Color, n, rest)
	local wide, high = across * n, down * n
	local pixels = buffer.create(wide * high * 4)
	local small = wide // 2
	for y = 0, high - 1 do
		if y % 48 == 0 then
			rest()
		end
		-- the colours are half as big: mixed between their neighbours, so edges stay clean
		local row = y // 2
		local other = math.clamp(if y % 2 == 0 then row - 1 else row + 1, 0, high // 2 - 1)
		for x = 0, wide - 1 do
			local col = x // 2
			local side = if x % 2 == 0 then col - 1 else col + 1
			side = if side < 0 then 0 elseif side >= small then small - 1 else side
			local a, b, c, d = row * small + col, row * small + side, other * small + col, other * small + side
			local cb = (buffer.readu8(blue, a) * 9 + buffer.readu8(blue, b) * 3 + buffer.readu8(blue, c) * 3 + buffer.readu8(blue, d)) / 16 - 128
			local cr = (buffer.readu8(red, a) * 9 + buffer.readu8(red, b) * 3 + buffer.readu8(red, c) * 3 + buffer.readu8(red, d)) / 16 - 128
			local l = buffer.readu8(light, y * wide + x) + 0.5
			local rr, gg, bb = l + 1.402 * cr, l - 0.344 * cb - 0.714 * cr, l + 1.772 * cb
			rr = if rr < 0 then 0 elseif rr > 255 then 255 else rr // 1
			gg = if gg < 0 then 0 elseif gg > 255 then 255 else gg // 1
			bb = if bb < 0 then 0 elseif bb > 255 then 255 else bb // 1
			buffer.writeu32(pixels, (y * wide + x) * 4, rr + gg * 256 + bb * 65536 + 4278190080)
		end
	end
	return wide, high, pixels
end

return Picture
