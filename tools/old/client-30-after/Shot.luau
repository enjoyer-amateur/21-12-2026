--!strict
-- Connects the rifle in your hands (FirstPerson), the bullet (Bullet), the plan and the spectator camera (Match) and the buttons (UI/Controls).
local Shot = {}
Shot.fly = nil :: ((CFrame) -> boolean)? -- start of the bullet
Shot.trigger = nil :: (() -> ())?
Shot.scope = nil :: (() -> ())? -- scope on or off (button on phones)
Shot.smoke = nil :: (() -> ())?
Shot.plan = nil :: (() -> ())? -- open or close the plan of the map
Shot.skill = nil :: (() -> ())? -- use the skill of the bullet you are flying
Shot.held = {} :: { [string]: boolean? } -- Boost, Brake, Leave, Skill, Run: buttons on phones
Shot.drag = Vector2.zero -- finger movement since the last picture
Shot.ghosts = {} :: { [Player]: CFrame } -- bullets of the others, where they are right now
return Shot
