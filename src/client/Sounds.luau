--!strict
-- All sounds of the bullet and its skills. From the licensed library in the Creator Store (Pro Sound Effects, Roblox).
-- Settings > SOUNDS switches them off (attribute "Sounds").
local Debris = game:GetService("Debris")
local Players = game:GetService("Players")
local SoundService = game:GetService("SoundService")
local player = Players.LocalPlayer
local Sounds = {}

type Entry = { ids: { number }, volume: number, speed: number?, far: number?, skip: number?, near: number? }
local LIST: { [string]: Entry } = {
	blast = { ids = { 9114224354 }, volume = 1, speed = 1.35, far = 420 },
	boom = { ids = { 9120769331 }, volume = 0.8, speed = 1.2, far = 420 },
	split = { ids = { 9118786213 }, volume = 0.6, speed = 1.25, far = 200 },
	ghost = { ids = { 9125646918 }, volume = 0.6, far = 110 },
	unghost = { ids = { 9126229255 }, volume = 0.4 },
	bounce = { ids = { 9113634061 }, volume = 0.8, far = 200 },
	scan = { ids = { 9125981410 }, volume = 0.7, speed = 1.2, far = 260 },
	found = { ids = { 9126072453 }, volume = 0.45 },
	shock = { ids = { 9114277402 }, volume = 0.9, far = 300 },
	thunder = { ids = { 9126082854, 9126082657, 9126083085 }, volume = 0.9, far = 520, skip = 0.14 },
	jammed = { ids = { 9117869243 }, volume = 0.7 },
	static = { ids = { 9114246318 }, volume = 0.35 },
	wall = { ids = { 9113632382, 9113632067, 9113632114 }, volume = 0.6, far = 160 },
	hit = { ids = { 9120728815 }, volume = 0.8, far = 200 },
	ding = { ids = { 9126073001 }, volume = 0.45 },
	whiz = { ids = { 9113634444, 9113634361 }, volume = 0.9, far = 60 },
	smoke = { ids = { 9113079144 }, volume = 0.5, far = 120 },
	pick = { ids = { 15675059323 }, volume = 0.5 },
	no = { ids = { 15675032796 }, volume = 0.4, speed = 0.7 },
	-- crates
	latch = { ids = { 9119238576 }, volume = 0.8 },
	open_hit = { ids = { 9125401735 }, volume = 1, speed = 1.35 }, -- opening: hit + burst + air = "bdshhh"
	open_big = { ids = { 9125401735 }, volume = 1.2, speed = 1 },
	open_burst = { ids = { 9125561371 }, volume = 1, speed = 0.9 },
	open_air = { ids = { 9116496074 }, volume = 0.9, speed = 1.1 },
	open_shine = { ids = { 9126074189 }, volume = 0.4 },
	tick = { ids = { 9125759320 }, volume = 0.55, speed = 1.25 },
	win = { ids = { 9116418035 }, volume = 0.7 },
	win_big = { ids = { 9116420454 }, volume = 0.9 },
	flight = { ids = { 9119412790 }, volume = 0.4, far = 95 },
	zone = { ids = { 9119807833 }, volume = 0.35, far = 75 }, -- hum of the zone wall
	zone_go = { ids = { 9126073001 }, volume = 0.6, speed = 0.8 }, -- the zone starts to close
	-- the lobby (LobbyLife): real recordings of wind (very quiet files, so they need a high volume), and old iron somewhere in the fog
	wind = { ids = { 9114057128 }, volume = 6 }, -- desert wind, light gusts
	howl = { ids = { 9113286969 }, volume = 3 }, -- wind with a low howl
	deep = { ids = { 9118747853 }, volume = 0.2 }, -- far rumble
	creak = { ids = { 9114882891 }, volume = 0.45, speed = 0.8, far = 170 },
	-- the storm in the background (Storm): recorded thunder, far artillery and explosions, played slower so they sound bigger
	storm_crack = { ids = { 9126082854, 9126082657, 9126083085 }, volume = 1.3, speed = 0.7, near = 120, far = 1400 },
	storm_roll = { ids = { 9113169264, 9113169435 }, volume = 0.85, speed = 0.85, near = 160, far = 1600 },
	storm_boom = { ids = { 9120769331 }, volume = 0.32, speed = 0.62, near = 150, far = 1500 },
	storm_fly = { ids = { 9120698415, 9120698185, 9120697823 }, volume = 0.45, speed = 0.8, near = 110, far = 900 },
	storm_hit = { ids = { 9114224354 }, volume = 0.75, speed = 0.72, near = 120, far = 1400 },
	storm_rocks = { ids = { 9114221261, 9114221443, 9114221327 }, volume = 0.6, speed = 0.75, near = 100, far = 900 },
	-- water (Water, Bullet)
	splash = { ids = { 9117822527 }, volume = 0.9, far = 160 },
	swim = { ids = { 9120348233 }, volume = 0.6, far = 70 },
	plop = { ids = { 9119481909 }, volume = 0.7, speed = 1.3, far = 140 },
	under = { ids = { 9112752570 }, volume = 0.35, speed = 0.8 },
	fire = { ids = { 150367086 }, volume = 0.45, far = 70 }, -- crackles as long as it burns
}
local function on(): boolean
	return player:GetAttribute("Sounds") ~= false
end
local function new(name: string, parent: Instance): Sound
	local e = LIST[name]
	local s = Instance.new("Sound")
	s.Name = name
	s.SoundId = "rbxassetid://" .. string.format("%d", e.ids[math.random(#e.ids)])
	s.Volume = e.volume
	s.PlaybackSpeed = (e.speed or 1) * (0.96 + math.random() * 0.08)
	s.RollOffMode = Enum.RollOffMode.InverseTapered
	s.RollOffMinDistance, s.RollOffMaxDistance = e.near or 12, e.far or 150
	s.Parent = parent
	return s
end
-- at: a place in the world, nothing = the same everywhere
function Sounds.play(name: string, at: Vector3?)
	if not on() then
		return
	end
	local parent: Instance = SoundService
	if at then
		local point = Instance.new("Attachment")
		point.Position = at -- the terrain never moves
		point.Parent = workspace.Terrain
		parent = point
		Debris:AddItem(point, 9)
	end
	local s = new(name, parent)
	s.TimePosition = LIST[name].skip or 0 -- silence at the start of the file
	s:Play()
	Debris:AddItem(s, 9)
end
-- Something big far away: long sounds, through its own group
function Sounds.far(name: string, at: Vector3, group: SoundGroup)
	if not on() then
		return
	end
	local point = Instance.new("Attachment")
	point.Position = at
	point.Parent = workspace.Terrain
	local s = new(name, point)
	s.SoundGroup = group
	s:Play()
	Debris:AddItem(point, 26)
end
-- The hum of a flying bullet. parent: a part (you hear where it is) or nothing for your own.
function Sounds.loop(name: string, parent: Instance?): Sound
	local s = new(name, parent or SoundService)
	s.Looped = true
	if not on() then
		s.Volume = 0
	end
	s:Play()
	return s
end
return Sounds
