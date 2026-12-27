# Rocket Base: audit and plan (stage 1)
Pictures: pics/S_a*, S_b*.png. Tools: audit.txt, ../airport/run/ovl.txt, close_r.txt, ../airport/flood.py.
Base numbers: routes 31/34/50 s, all hides + smokes reachable, 9 ladders ok, 336k triangles of placed models + 46k landscape (26 big rocks 49k, 23 cactus 34k). New total should not be higher than about 340k: rocks and cactus must get cheaper.

## A. Problems, worst first
1. RADAR HILL (150,-108): two-layer cake. Two round discs r 48 (7 high) and r 33 (14), saw-tooth lip all round, S/W/E blunt beige wedges (152,-73) (105,-64) (212,-105) pushed into it. Audit: walk-through 1768 hits, model edge bigger than collision (156,1,-157); see-through 67 (142,14,-144).
2. LAUNCH PAD: plain box 128x104x12 with bare grey walls, no rail at a 12 stud drop, top is one empty plate. 4 ramps are plain wedges (-86,0)(84,26)(36,-72)(-40,72) with naked triangle sides, wedge foot ends as a line in the sand. Rocket stands on closed concrete: no flame hole.
3. FLAME TRENCH x -10..10: straight grey corridor 104 long, no lamps, pipes, deflector or burn marks. Its floor is a brown plate 0.4 high lying on the sand (0,-95)..(0,95) with a visible edge.
4. GROUND: flat 500x360 plate of one sand colour; roads (-105,-2)(0,120)(150,20) are grey strips 0.3 high with sharp edges: they start from nothing at (-190,-2), end at the hill, end at x +-250. Straight colour line all round where the plate meets the dunes.
5. ASSEMBLY HALL (-150,78): 86x58x50 corrugated box, black flat roof, sign plate as only detail. No doors, windows, steps, crane rail; same wall sheet over 50 studs.
6. FLOATING / WRONG PLACES of scattered things: stones hang 6.6 studs in the air over the S ramp (-46,74,y 12); stones on the hall roof (-184,56)(-130,104)(-154,80) y 51; bush on the bunker roof (-210,-86) y 11; bushes and stones on the road (-145,-13)(-122,-6)(153,-6). Cause: natural.ground() uses the highest point of a ramp and accepts roofs.
7. MAP EDGE: no fence, gate or rock wall anywhere except (-126..-30,-168) and (-128,-130..-96): invisible wall in open sand on all sides, e.g. (0,172), (245,0), (-245,20). A secret base without a fence.
8. EMPTY (distance to next object): N side (95,-165) 71, (80,-135) 52, (50,-60) 47; NW corner (-235,-165) 62, (-190,-150) 45; NE corner (245,-165) 60; SW (-160,165) 52; W road (-115,-15) 51; (-55,75) 45.
9. BUNKER (-206,-84): thin house with big windows, not a blast bunker; inside 1 desk, 5 screens, one row of cabinets, bare walls.
10. CREW HOUSE (214,84): blue corrugated box; same wall as a container next to it (188,62). No porch, paths, life.
11. CONTAINERS AND BARRIERS as filler: 8 containers + open box, 22 barriers in random angles, one on top of the pad (46,26), 3 equal fuel trucks (-184,-16)(200,-8)(34,102), 2 equal box trucks, barriers at the foot of ramps.
12. FUEL FARM: 3 times the same ball (-96,-116)(-58,-128)(-92,-76); faces visible on the big round surface, pipe stumps end in the sand, pipe bridge (-45,-118)..(-23,-49) ends above the chiller. Fence is two loose pieces.
13. ROCKET AND TOWER: good silhouette, but service arm and rocket in each other at (13,75,-11), tower floors are closed black plates without stairs, only level 24 can be reached, no lift, arms are yellow boxes. Rocket looks like a toy (big checkers, thick legs).
14. WATER TOWER (70,146): no place around it, ladder starts in sand.
15. BUSHES: single cards, see-through from behind (DryBush 598, HideDryBush 236 hits). Hide bush (128,-76) seen from 30 %. Cactus same shape 23 times.
16. FLICKER 19: barrier stripes 5, sphere top (-58,35,-128) 3, roof trims of all 4 halls 2 each, truck, tarp, rock 1 each. Invisible wall: rock (-217,3,156) 230 hits, rocket feet (-3,15,-9) 98, vessel (102,1,-34) 18.
17. WAYS OUT: jump flood finds no exit and no trap; highest place hall roof 51, clear walls 70 high, corners closed. With new dunes at the edge the walls must stay 70 above the new ground. Repeat in the game.

## B. Story
Desert launch site the evening before the launch: rocket is being fuelled (white vapour), last stage waits in the hall, tracks of the crawler lead from the hall to the pad, radar on the rock follows a satellite.

## C. Ground (Terrain, 4 stud grid, margin 64)
- Sand with long low dunes +-1.2 in the playing area, up to +4 along the edges, small ripples; hard Ground/Sandstone round buildings and where people drive. Flat y 0 under all buildings, spawns and smokes.
- Roads Asphalt level with the sand, edges broken by drifts: main road z 112..128, branch x 143..157 up to the radar rock, gate W (-250,120) and E (250,120). New: hall forecourt Concrete x -196..-106, z 10..48.
- CRAWLERWAY: two gravel tracks (Pavement, Ground between) from hall (-150,48) over (-130,0) to W ramp (-108,0).
- PAD: walls stay (12 high, tactical), sand drifts up to 3 against them. W ramp becomes an embankment (Sandstone sides 35 degrees, concrete lane), the other 3 get wall models at the sides.
- TRENCH: ground cut 1.0 lower, Concrete floor with burnt Basalt in the middle, walls spread at both mouths z +-52..95, soot fan in the sand.
- RADAR ROCK: natural table mountain, uneven outline about 110 x 90, plateau at 14, lower shoulder at 7 in the S and W. N and E side steep with cliff models, S side sand slope. The 3 ways up stay where they are (94,-52)->(117,-75), (152,-66)->(152,-80), (226,-104)->(197,-107), as 14 wide gravel tracks cut into the slope.
- Dry river bed (Ground, -2, stones) from (60,-180) to (250,-30) fills the empty N side with cover; small rock group (95,-160).
- Outside with g.meet('Rocket Base').

## D. Models: new or rebuilt
1. PadShell: wall panels with pillars, joints, stains, pipes, cable trays, stairs niche; deck with slab joints, drains, burnt circle, ring rail for hoses, railings with openings at ramps and jump-down places.
2. FlameHole + LaunchTable: opening 16x18 under the engines with grating, steel table with 4 hold-down arms, light falls into the trench; two half deflectors at the trench walls, 12 clear in the middle.
3. RampSides + kerbs, track plates, foot slab for the E, N, S ramp.
4. RocketV2 (same collision): fine panel rings, engine bells, fuel lines, hatch, frost on the tank band, small flag and lettering instead of big checkers, slim fins.
5. TowerV2: steel tower with open grating floors, stairs up to 24 and a new crew arm there, lift cage, 3 real swing arms with hoses that stop 1 stud before the rocket, lightning mast.
6. AssemblyHall 86x58x50: concrete base, wall panels in fields with frames, giant stacked sliding doors half open, stair tower at the corner, office annex, roof with ridge vents and trusses inside, big emblem.
7. CrawlerTransporter (empty, parked on the way at (-128,0) beside the route): 4 track units, deck 8 high with ladder = new cover and view point.
8. BlastBunker: low thick concrete, sand banked up on N and W, slit windows, steel door, periscopes and masts; inside 2 rows of consoles, wall of screens, cable floor, countdown clock.
9. LoxFarm: 2 smooth spheres with panel seams and stairs, the third (-92,-76) becomes 3 lying cryo tanks with frost, vaporiser fins, pump skids, continuous pipe bridge to the pad, low bund wall. (Sphere hide (-96,-116) and its ladder stay.)
10. CrewCamp: 3 white module houses round a wooden porch with shade sail, air conditioners, antenna, bench, basketball hoop, bikes. Same rooms and doors as now.
11. BaseFence: 24 long bay with barbed wire, sand drift at the foot, guard house with boom at both road ends, warning signs, light masts.
12. RockTable cliffs: 4 cliff pieces and 3 sandstone boulders (700-900 triangles each) which also replace the 1879-triangle rock.
13. DesertPlants: 3 cactus shapes (400 triangles), agave, bush with double faces, dry grass.
14. Vehicles: pick-up, white van, forklift, tank trailer instead of the 4th and 5th copy of the trucks.
15. YardShed: open steel roof 40x24 with shelves, fairing half on a trailer, cable drums, for the supply yard.

## E. Remove / move
- Out: sand plate, road and burnt boxes, HillR + 2 cylinders + 3 ramps, containers (-168,-46)(-70,130)(150,146)(-14,-142)(188,62) and (46,26,12), 16 of 22 barriers, fuel trucks (200,-8)(34,102), loose fence pieces.
- Container stack (120,64)(123,72)(121,68) stays (hide + ladder) as part of the supply yard, plus shed and fairing.
- Nature: own scatter in edit.py (nature=False) that asks the ground height: never on roofs, ramps, roads, walls.
- Cover back as real things: crawler (W road), swing arm crate and hose reels on the pad, rocks + river bed (N), pump skids (fuel farm), forklift + pallets (yard).

## F. Places
Bunker: control room in the sand. Assembly hall: stage on its cradle, doors open to the crawlerway. Pad: fuelling, table, hoses. Trench: burnt, lamps, pipes, light from above. Fuel farm: cold tanks with frost. Radar rock: dish, equipment hut, cable, look-out. Supply yard: shed + fairing. Crew camp: porch, shade, life. Water tower: pump house and pipe to the pad (sound suppression water). South road: checkpoint and rocks.

## G. Stay exactly
Spawns (-224,-30) (224,40), 3 routes, 6 smokes, 18 hides (kind and place), ladders, smoke event out of the trench.

## H. Questions for the lead
- Steam / vapour at the rocket and smoke marks: only the fx entries, or will the effects agent deliver more kinds?
- May the pad get a hole under the rocket (bullets fly from the pad into the trench)? I would like it: it is a new line for the bullet. Players cannot fall in (grating).
