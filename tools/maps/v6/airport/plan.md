# Airport: audit and plan (stage 1)
Pictures: pics/S_a*, S_b*, S_c*.png. Tools: audit.txt, run/ovl.txt, run/close_a.txt, flood.py, shots.py.
Base numbers: routes 34/42/38 s, all hides + smokes reachable, 10 ladders ok, 206k triangles of placed models + 30k landscape. New total must stay under about 260k.

## A. Problems, worst first
1. WHOLE MAP: the ground is one flat 500x340 plate in one grey (slab y 0). No joints, no grass, no kerb, no height. 88 % of all standing points have open sky, longest sight line 510. It reads as a tray with toys on it.
2. MAP EDGE, all four sides: the grey plate stops in a ruler-straight line at x +-250 / z +-170, next to it empty green (step 0.4-0.6). You run into an invisible wall in the open: S (40,165), E (245,0), W (-245,0). Fence only on z -168, x -250..-126 and 30..138. The runway just stops at x +-250.
3. RUNWAY IS NOT A RUNWAY (z 104-141): only 37 wide, and things stand on it: fire station (-224,130), barrier (-97,124), container (-30,112), fuel truck (70,118), crates (116,128), small jet (150,98 turned 155), barrels (163,116), tank fronts from z 134. m.text says a plane rolls along it every 50 s: it would drive through them.
4. TERMINAL (-48,-146) = glass box 150x34 with the front completely open, black flat roof (seen from tower, roofs, plane), no entrance, no road or car park behind it, columns are plain 2x2 boxes, dark glass looks black.
5. HANGAR (186,-132) = corrugated box 92x54x34, black flat roof, nearly empty inside (2 benches, stand, rack), no doors, no aircraft.
6. FIRE STATION (-224,130) = red corrugated box with one rack; the "fire truck" (-196,74) is the normal box truck with a red cab. No fire engine on the map.
7. DITCH z 62-76, x -150..150: plain concrete trench with vertical walls, flat brown floor, two bare plates as bridges (-70,69) (48,69) without railing. No reason to exist.
8. RANDOM SCATTER, every angle different, no order: containers (96,-54)(104,-51)(100,-52)(84,-24)(-60,38)(-206,48)(-30,112)(196,36), 18 jersey barriers, 4 identical fuel trucks (166,-88)(10,-72)(-128,28)(70,118), 3 identical box trucks. Nothing says cargo area / stand / service road.
9. EMPTY (distance to next object): SE corner (245,160) 83, (230,145) 62, (245,70) 49; NW corner (-235,-110) 54, (-190,-125) 43; W side (-235,-5) 42; (-130,85) 42; (35,70) 41; (245,-50) 39.
10. PLANES (-69,-68) and (34,2): plain tube, tail is a flat trapezoid, no doors, no engine detail, hoses, cones or chocks; seats are blue cubes; nose gear a stick. Cabin has no lockers, galley, lights.
11. TOWER (-168,-52): good shape, but outside stairs of grey steel lead to nowhere official, no base building or door, cab windows black. Overlap Tower x Landing23x9 at (-165,25,-39), 4.7 deep. Bag train (-120,-18) 0.1 from the leg of that landing.
12. FUEL FARM (-112,146)(-82,150)(-140,152): tanks on bare ground, no bund, no pumps, pipe rack (-70..-36,150) ends in the air above hut (-22,150).
13. SMALL: rock (60,154) and bushes (196,160)(20,160)(92,152) stand on concrete; each bush = 3 balls in each other (overlap 44 points). Hide bush (92,152) seen from 30 % and tarp (10,-52) from 29 %, barrels (-96,138) 23 %. Truck wings/box walls have shading folds. Lines are 0.1 high plates (rule 0.15 -> shimmer far away). Lamps stand in the middle of driving areas.
14. LANDSCAPE: good, but the mountains start at once behind bare meadow; no airport surroundings. Trees near the edge (-190,306)x(-183,293) in each other.
15. TOOL FINDINGS: see-through 0. Flicker 17: Hall150 own trim (26,16,-131) 7x, Barrier stripes 4x, hut 3x, fire station 2x, air stair 1x. Walk-through 310, 251 of them cabin lining of the plane (-67,12,-51). Invisible-wall hits 493: jet (137,7,88), (163,10,82) and plane wing/engine boxes are bigger than the models.
16. WAYS OUT: jump flood (step 2.2, jump 7, ladders) finds no exit and no trap; highest place hangar roof 35, clear walls 60 high, corners closed. Must be repeated in the game (Studio flood), because the tool does not know the bullet or physics glitches.

## B. Story
Small regional airport between hills, morning, everything stopped in the middle of work: flight at gate A1 is boarding, second plane is being loaded, one engine is changed in the hangar, fire crew is on alert.

## C. Ground (Terrain, 4 stud grid, margin 64)
- Apron Concrete, y 0, x -250..250, z -128..52. Last 12 studs fall to -0.5 towards the ditch. Oil stains, tyre marks, joints as Soft models at 0.16+.
- Service road Asphalt, 14 wide: along terminal and hangar front z -124..-110, W side x -244..-230, E side x 232..246.
- GREEN STRIP z 52..100: Grass, uneven +-0.6, dry LeafyGrass/Ground patches. Ditch inside it becomes a real drainage channel: floor -7 (Mud, z 64-73, puddles, stones), S bank grass slope about 40 degrees up to z 84, N side concrete wall model. Ends run out as earth slopes x -166..-143 and 143..166. Hides (-20,66) and (48,69) stay on the floor at -7.
- Two crossings (-70,69) and (48,69) stay, as culvert bridges with head walls and railings, 6 clear below.
- TAXIWAY z 104..141 in Asphalt with Pavement shoulders; goes on to the E past x 250 on the margin, turns N at x -196..-170 to the apron. It is called Taxiway A: 37 wide is right for that. The real runway lies outside, z 186..222, only to look at, with threshold and lights. Signs "09"/"27" go in late(m).
- S edge z 145..170: grass bank up to +4, SE corner mound up to +6 at (232,156), so the edge is a hill instead of a line.
- N outside z -174..-234: road, car park (Asphalt), hedge. All outside parts end with g.meet('Airport').

## D. Models: new or rebuilt (each max 12k triangles, most under 5k)
1. TerminalShell: same walls and floor plan, curved white roof with overhang and skylights, slim steel columns, light blue glass, front with glass bays and open gates (openings stay where the walk routes are), roof edge with TERMINAL letters, rooftop units.
2. TerminalKit: check-in desks, departure board, gate door A1, queue posts, bag carousel, bench rows, plants.
3. HangarArch 92x54x34: arched roof, steel trusses, sliding doors pushed aside, skylights, wall lamps, painted floor lines.
4. HangarJet: the small jet moved out of the taxiway into the hangar, one engine off, docking steps round it.
5. AirlinerSkin: new outside for the 2 planes on the SAME collision: smooth fuselage, real fin, winglets, engine with fan, doors, gear, livery; inside seats with headrests, lockers, light strips, galley.
6. FireStation: brick/plaster, 2 bays with roller doors, hose tower, siren, lockers, watch window.
7. FireEngine (airport crash tender, 6 wheels, roof cannon) for the hide at (-196,75), walk-in rear box like now; second one closed in the bay.
8. TowerBase: 2 storey base building round the shaft, real door, concrete stairs in place of the free steel stairs, clear cab glass with desks.
9. ChannelWall (24 long) + CulvertBridge: joints, drain pipes, moss, railing, ladder rungs.
10. Perimeter: fence bay 24 with 3 barbed wires, corner, gate with boom + guard hut, BlastFence (curved steel) at x 246, z 100..145 where the taxiway leaves.
11. GroundCrew: tug with towbar, belt loader, container dollies with aluminium ULDs, ground power unit, cones, chocks, stand lights.
12. FuelFarmKit: bund wall 3 high with steps, pump skid, valves, pipe bridge that ends in the pump house.
13. TaxiLights + signs (blue edge lights, yellow A / B1 / STOP boards), light mast 40 high with 6 heads.
14. Outside: parked cars (3 types), bus stop, lamps, far row of hangars, approach lights.

## E. Remove / move
- Out: apron slab + dirt boxes + white dashes, rock (60,154), bushes on concrete, 12 of 18 barriers, containers (-206,48)(-30,112)(-60,38)(196,36), fuel trucks (70,118)(-128,28), crates (116,128), box truck (4,-106).
- Cargo yard gets order: E side x 84..130, z -64..-20, rows at 0/90 degrees; open container hide (82,-24) and crate hide (128,-28) stay.
- Cover that is lost comes back as real things in the same places: belt loader and dollies at both planes, GPU, tug (-60,38), cars of the crew (-206,48), snow plough / mower shed (196,36), bund (-97,124), taxi signs and earth bank in the SE.
- Bushes for hide (92,152) grow on the grass bank with 3 separate shrubs around; tarp (10,-52) gets engine crates on the open side.

## F. Places
Terminal: boarding hall with gate A1. Gate plane: boarding, bridge attached. Big plane: loading, belt loader at the rear door. Cargo row: fenced cargo yard. Hangar: engine change. Fire station: alarm, engines ready. Tower: entrance, stairs, outside gallery. Channel: wet, green, pipes under repair. Fuel farm: bund and pump house. SE corner: windsock, glide path mast and mower shed on the grass hill. NW corner: staff car park with bus and smoking shelter.

## G. Stay exactly
Spawns (-222,96) (224,-104), 3 routes, 6 smokes, 17 hides (kind and place), ladders, plane doors, bridge.

## H. Questions for the lead
- Path of the rolling plane (z, width, x range)? It must be free of solid things; I plan z 104-141 empty.
- m.text and area "Runway" would become "Taxiway".
