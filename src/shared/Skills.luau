--!strict
-- Bullet skills. Q switches to the next one, all of them are free. Every bullet eliminates when it hits, whatever its skill.
-- speed, fuel: 1 = like the normal bullet. uses: how often per shot. auto: works by itself.
local hex = Color3.fromHex
export type Skill = { id: string, name: string, icon: string, a: Color3, b: Color3, act: string, speed: number, fuel: number, boost: boolean, uses: number, auto: boolean? }
local Skills = {}
Skills.List = {
	{ id = "blast", name = "BLAST", icon = "blast", a = hex("ffb25c"), b = hex("e8400c"), act = "EXPLODE", speed = 0.78, fuel = 1, boost = true, uses = 1 },
	{ id = "split", name = "SPLIT", icon = "split", a = hex("ffe866"), b = hex("ff9a00"), act = "SPLIT", speed = 1, fuel = 1, boost = true, uses = 1 },
	{ id = "ghost", name = "GHOST", icon = "ghost", a = hex("f1f4ff"), b = hex("8b95b8"), act = "VANISH", speed = 1, fuel = 0.67, boost = true, uses = 1 },
	{ id = "bounce", name = "BOUNCE", icon = "bounce", a = hex("8cff6b"), b = hex("1fa32e"), act = "BOUNCES BY ITSELF", speed = 1, fuel = 1, boost = false, uses = 1, auto = true },
	{ id = "scan", name = "SCAN", icon = "scan", a = hex("6fe6ff"), b = hex("1d6ee6"), act = "SCAN", speed = 1, fuel = 1, boost = true, uses = 2 },
	{ id = "shock", name = "SHOCK", icon = "shock", a = hex("e09bff"), b = hex("6a22d6"), act = "STUN", speed = 1, fuel = 1, boost = true, uses = 1 },
} :: { Skill }
Skills.Default = "blast"
Skills.Cooldown = 15 -- seconds after you used one, the same clock for all six. Attribute SkillReady = server time when it is over

Skills.BlastRadius = 13 -- a wall protects you
Skills.SplitSpeed, Skills.SplitTime, Skills.SplitAngle, Skills.SplitFuel = 130, 0.95, 9, 1.4 -- studs/s, seconds, degrees, seconds left for the middle one
Skills.GhostTime = 2.5
Skills.ScanRadius, Skills.ScanTime, Skills.ScanWait = 85, 4, 0.8
Skills.ShockRadius, Skills.ShockTime = 40, 3

local byId: { [string]: Skill } = {}
for _, s in Skills.List do
	byId[s.id] = s
end
function Skills.of(id: unknown): Skill
	return byId[id :: string] or byId[Skills.Default]
end
-- The one that comes after this (Q)
function Skills.after(id: unknown): string
	local i = table.find(Skills.List, Skills.of(id)) or 0
	return Skills.List[i % #Skills.List + 1].id
end
function Skills.has(id: unknown): boolean
	return typeof(id) == "string" and byId[id] ~= nil
end
-- The two side bullets of SPLIT
function Skills.sides(look: Vector3): { Vector3 }
	local cf = CFrame.lookAlong(Vector3.zero, look)
	local angle = math.rad(Skills.SplitAngle)
	return { (cf * CFrame.Angles(0, angle, 0)).LookVector, (cf * CFrame.Angles(0, -angle, 0)).LookVector }
end
return Skills
