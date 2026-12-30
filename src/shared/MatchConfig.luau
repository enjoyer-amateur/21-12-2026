--!strict
-- All numbers of a match in one place
local Test = require(script.Parent.Test)
return {
	RoundsToWin = 4, -- first team with 4 rounds
	SoloRounds = 2, -- alone against the training bots
	SwapAfter = 3, -- the teams change sides after round 3
	PlanTime = if Test.On then 6 else 9, -- look at the map, nobody can walk or shoot
	RoundTime = 240, -- 4:00 on the clock
	ZoneWait = 60, -- the zone starts to close at 3:00
	ZoneStop = 220, -- and stands still at 0:20
	-- radius of the last circle, in studs. Measured: it always holds about a quarter of the ground you can walk on (tools/maps/zones.py)
	ZoneSize = {
		["Oil Rig"] = 90, ["Hydro Dam"] = 125, ["Airport"] = 130, ["Rocket Base"] = 125, ["Rail Yard"] = 125, ["Cargo Ship"] = 75, ["Frost Valley"] = 130,
	} :: { [string]: number },
	-- the oil rig and the cargo ship are much smaller than the other maps: there the zone starts at 2:00
	ZoneSmall = { ["Oil Rig"] = true, ["Cargo Ship"] = true } :: { [string]: boolean },
	ZoneWaitSmall = 120,
	ZoneOut = 8, -- seconds you survive outside
	ZoneOutWater = 16, -- ... in the water: long enough to swim to a ladder and climb up
	MaxRounds = 9, -- if nobody wins the rounds (everybody away from the keyboard), the match still ends
	LastBullet = 4, -- time is up but a bullet is still in the air: it may finish its flight, at most this long
	RoundEndTime = 4,
	ResultTime = 11,
	Bots = 5,
	Fuel = 6, -- seconds a bullet can fly
	Speed = 90,
	Boost = 150,
	Brake = 45,
	Reload = 1, -- the server allows no faster shots
	CoinsWin = 250,
	CoinsLose = 100,
	CoinsKill = 50,
}
