# Frost Valley: audit and plan (stage 1, nothing changed yet)
Pictures: /root/v6/frost_valley/a/*.png. Tools: /root/v6/frost_valley/tools (R.py = render from any eye point, void.py = rays that see nothing / back faces, hole.py = openings in the river banks, m.py = triangles).
Coordinates (x, z), y where it matters. "Measured" = by rays on the real layout and collision; "seen" = in the preview pictures.

## (a) Problems, worst first
### Holes (this is the owner's "come in and get out of the map")
1. **River banks are open under the snow plate.** The bank walls (Bank64/52/40 + rock box) do not cover the whole river. The ground is only a 3 thick plate (y -3..0) and the ice lies at y -8, so every gap is a 5 stud high slot into nothing. The ice stops at x = +-15.5, one step behind the slot you fall out of the world. Measured openings (collision, y -7 to -3.5):
   - west bank x -15: z -116..-65, 64..75 (beside the ramp), 86..91, 132..179
   - east bank x +15: z -116..-86, -75..-65, 64..91, 142..179
   - both sides also 2-3 stud slits at the stone bridge, z -12..-9 and 9..11
   Why a walk test can miss it: the slot is 5.0 high, the figure 5.2. A real character (or the flying bullet, the camera, a ragdoll) can still get in; bullets surely. The invisible walls at x = +-240 start at y 0, so nothing stops you underneath.
2. **Both river ends are open** (0, +-164..180). The landscape mesh reaches 16 studs into the map and lies as a paper-thin sheet at y -0.4 over the river: from the bank a plate floats over the water, from the ice you look up through its back, and at z = +-180 the ice ends in front of blue sky. Behind it there is no river in the landscape at all; trees stand in the air there.
3. void.py: 3429 of 840000 looks from walkable places see below-horizon nothing, all of them at 1 and 2. Hills, mine tunnel, portals and the map border are closed (no void ray, no wrong back face).

### Looks cheap / wrong
4. West hill (-120, -60): two-layer cake, circles r 46 and 29, vertical walls, flat top (y 7 and 14).
5. Mine hill (120, 79): a 96 x 80 x 18 box with rock wallpaper and a flat roof 96 x 80 on which only one rock den, one tarp and one stair stand.
6. All ground is one flat plate at y 0; the edge of the map is a visible straight crease (seen at (-240, z), (x, 180)), because the landscape lies 0.2-0.4 lower.
7. Ways down to the ice (-9,74) (9,-74) (9,130) (-9,-130) and the flat blocks (+-9, +-88), (+-9, +-152): white wedges and boxes with sharp edges.
8. 15 snow banks: one sausage model, visible saw-tooth foot, steep sides. Same saw-tooth on the lips of Bank*, HillW, HillE (long zig-zag line along the whole river).
9. **The solid flames are in the model `Fireplace` (props3.py line 115: three orange cones, zone G), 9 times, one in every cabin. `Fire` in props2.py has no flame shapes**, only stones, logs, three seat logs; its fire is the fx 'campfire' (-82, 24), an emitter. So: cut the cones out of Fireplace and give each cabin a fire effect; the campfire needs a better effect plus embers and ash in the model.
10. Lift cable ends in the air inside the map at (-216, -120) y 16, and at (226, 120) y 40; it also runs straight through the legs of the watch tower (-126, -68) at y 27-28. No station at either end, a lift with no reason.
11. Sawmill (104, -46): dark steel hall with black flat roof, yellow beams, no snow on it, in a log cabin village. Inside only one plain block with a blade, a log and a red cube.
12. Wooden bridges (0, +-52): grey steel grating with yellow industrial rails. Stone bridge: straight blocks, no snow on the roadway.
13. Modern street lights (8), a concrete road barrier on the mine rails (104, 79), white fitted kitchens and blue plastic chairs in log cabins.
14. Firs: umbrella layers, all 38 the same shape, only the size differs; low branches 6-7 wide that you walk through while a cylinder stops you further in.
15. Cabin roofs: snow edge shades as saw-tooth, interiors very dark.

### Layout
16. Empty circles without any object (centre, radius): blue spawn (-200,168) r49, red spawn (192,-156) r41, river north (-8,-160) r36, river (4,96) r32, (4,168) r31, (0,-88) r31, in front of the mine (100,4) r30, (-36,-28) r27.
17. East is the west turned by 180 degrees (4 cabins mirrored, same angles). Only 9 rocks, 5 wood piles, 3 snowmen as cover; no landmark except the tower. The "chapel" of the layout comment is a normal cabin.
18. Watch tower: only way up is one ladder; hill has one stair. Mine tunnel is one straight 96 stud tube, you see through it end to end.
19. Weak hides (chk): bush (-104,-150) seen from 0.23, tarp (-52,-110) 0.21, bush (66,140) 0.28, bush (220,0) 0.30.

### Small
20. Flicker (audit): WoodPile (140,-23), hall frame (82,-60), NookLoft (-175,91), Watch (-118,-59), HideTarp (151,100).
21. Barrier touches the mine wall (104,79); kitchen and loft bed touch in the west cabin (-177,90); rocks and firs outside grow into each other at (-235,-212), (365,274), (112,216), (346,100).
22. Cost: 482k triangles in models + 46k landscape. Firs 144k, 9 cabins 110k, 22 tiny pebble groups 18k (800 each!), wood piles 20k (4k each).

## (b) Plan
**Story:** mining village "No. 7", cut off by an avalanche. The mine and the sawmill feed it, the river is the old transport road, a rescue team (blue) and the mine crew (red) camp at the two ends.
Fixed: both spawns, 3 routes, 6 smokes, 18 hides, 9 cabin footprints and door sides, 3 bridges, 4 ways to the ice, both hill tops, tunnel x 72..168, z 65..93.

### Ground (height map, 4 stud grid, solid, at least 12 deep, replaces slab + ice box + banks + ramps + HillW + SnowBank)
| where | height y | material |
|---|---|---|
| village floors, 6 studs round every cabin | 0 exactly | Snow |
| open snow | -0.6..+0.9, waves 30-60 long | Snow |
| trodden paths door-door-bridge-mine, 9 wide | 0.35 lower than beside | Ground/Mud with snow edge |
| drifts in place of the 15 banks, same spots, wind side long, lee side steep | up to 3.6 | Snow |
| river | -8 flat, cracks and snow patches | Ice |
| banks | -8 to 0 over 5-8 studs, line wobbles x 13..19 | Rock, Snow on top |
| 4 ways down | -8 to 0 over 24 studs (19 degrees), trodden | Snow/Ground |
| west hill | dome, top 14 round the tower (r 20), shoulder 7 in the south and east, foot r 52; north and west flank rock | Snow, Rock from 45 degrees |
| mine hill | 16-19 uneven, west and north rock face, east side falls in two terraces 12 and 6 | Rock, Snow |
| tunnel strip | 0; the roof over it is a mesh, a height map can't have a cave | Ground |
| border, last 16 studs | rises to +0.5..+2 and laps over the landscape, no crease | Snow |
River ends: north = frozen waterfall; south = ice jam of slabs and logs in front of a gorge that bends away. BackFrostValley is built again from my own copy with that gorge cut in, and without the 16 stud overlap.

### Models (15)
1. FrozenFall: 44 wide, 40 high, ice curtain in a rock niche, closes (0,-180). Landmark for the whole river.
2. IceJam: slabs and logs, closes (0,176), 6-7 high.
3. BankCliff A/B/C: rock faces with icicles, set into the terrain banks, no zig-zag lip.
4. MineRoof + 2 portals: rock and timber over the tunnel, bend made by a rockfall in the middle (you no longer see through, still 12 wide), side niche for the crate hide.
5. MineTower: headframe with wheel and winch hut on the north half of the mine hill, about (134,52), log stairs on the north face = second way up, cover on top.
6. OreCart (full, empty, tipped) + rail end at the ice.
7. Sawmill: open timber hall, same 46 x 28 posts and openings, snowy gable roof, loft with a landing for the ladder.
8. SawLine: roller table, log on carriage, big blade, sawdust heap.
9. Chapel: replaces the cabin (54,-92), same footprint and doors, bell tower 34 high, pews. Landmark for red.
10. LiftStation x2: on the west hill shoulder (-88,-44) and on the mine hill (80,48); cable ends on the wheels and passes clear of the tower. Poles and chairs stay.
11. SnowCat (tracked, red) + sled trailer + tent: blue camp (-200,165). Red camp (195,-158): mine lorry with snow chains, timber stacks.
12. LogBridge x2: planks, log rails, snow on the edges. StoneBridge with arched back and snow.
13. Fir A/B/C (900 triangles, hanging branches, uneven) + FirFar (300) beyond 60 studs outside; dead and broken trees for the avalanche strip in the woods (-150..-60, -170..-100).
14. FirePit (stones, burnt logs, embers, ash ring, kettle on a tripod) and Fireplace without cones. **Effect points for the lead:** (-82,.6,24) and one in each cabin at local (0.28w, .6, -0.18d); chimney smoke exists already.
15. Village set: well, lantern post (replaces 8 street lights), sled with goods, wood stove kitchen, benches, fish hut on the ice (4,100).

### Places
- Blue camp: rescue base, cover inside r49. West square: well, fire, lanterns, two benches; you cross between the fire and the drift.
- West hill: lookout; ladder + new log steps round the back. Woods: avalanche strip, broken trees, hunter's lean-to over the tarp hide.
- River: three rooms (fall to north bridge, between the bridges, south bridge to jam) with fish hut, frozen boat at (-4,-100), ice blocks; no straight look over 360 studs any more.
- Sawmill yard: log deck, saw, sawdust, lorry. Mine: portal, carts, rockfall, headframe above. Red village: chapel square.
Budget: at most 420k triangles with everything new.

### Order in stage 2
ground and river ends, then hills and mine, sawmill, chapel, lift, bridges, firs, camps, small things. After each step chk, audit, void.py (must be 0), hole.py (must be empty).

### Needed from the lead
- Height map edge: may I raise terrain above the landscape mesh, or do you cut the mesh? (my plan: I deliver a new mesh without overlap)
- Steep banks: Humanoid.MaxSlopeAngle of about 50, otherwise players walk straight up the 8 stud banks and rock faces.
- chk.py / solids.py must read terrain heights.
