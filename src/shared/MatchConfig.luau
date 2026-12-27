--!strict
-- All numbers of a match in one place
local Test = require(script.Parent.Test)
return {
	RoundsToWin = 4, -- first team with 4 rounds
	SoloRounds = 2, -- alone against the training bots
	SwapAfter = 3, -- the teams change sides after round 3
	PlanTime = if Test.On then 6 else 9, -- look at the map, nobody can walk or shoot
	RoundTime = 180, -- 3:00 on the clock
	ZoneWait = 30, -- the zone starts to close at 2:30
	ZoneStop = 160, -- and stands still at 0:20
	ZoneSize = 26, -- radius at the end, in studs
	ZoneOut = 8, -- seconds you survive outside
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
