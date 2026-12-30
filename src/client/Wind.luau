--!strict
-- The wind of the lobby and of the maps. One slow breath for everything: cloth, ivy, trees, chains, fog, leaves and the sound (client/LobbyLife, client/MapAir).
-- Slight on purpose. Everything asks the same gust, so it all moves together and never jumps.
local Wind = {}

Wind.Way = Vector3.new(0.9, 0, 0.44).Unit -- where it blows to
Wind.Calm, Wind.Strong = 1.6, 5.5 -- studs a second for fog and leaves, between two gusts and in one

-- 0 = nearly still, 1 = the strongest gust. A gust takes about ten seconds to come and go
function Wind.gust(t: number): number
	local slow = math.noise(t * 0.085, 3.7) * 1.15
	local fine = math.noise(t * 0.29, 11.3) * 0.28
	return math.clamp(0.4 + slow + fine, 0, 1)
end

-- The same gust reaches things further away a little later
function Wind.at(place: Vector3, t: number): number
	return Wind.gust(t - place:Dot(Wind.Way) / 24)
end

return Wind
