--!strict
-- The zone: a glowing circle that gets smaller during a round and ends at a random place.
-- The server writes two circles into the match (ZoneFrom, ZoneTo: x, z, radius) and when it moves. Everybody counts the same circle from that.
local Zone = {}

-- Middle x, z (from the middle of the map), radius, how far it has moved (0 to 1)
function Zone.at(info: Instance, time: number): (number?, number, number, number)
	local from, to = info:GetAttribute("ZoneFrom") :: Vector3?, info:GetAttribute("ZoneTo") :: Vector3?
	local begin, stop = info:GetAttribute("ZoneBegin") :: number?, info:GetAttribute("ZoneEnd") :: number?
	if not from or not to or not begin or not stop then
		return nil, 0, 0, 0
	end
	local a = math.clamp((time - begin) / (stop - begin), 0, 1) ^ 1.2 -- starts gently
	local now = from:Lerp(to, a)
	return now.X, now.Y, now.Z, a
end

return Zone
