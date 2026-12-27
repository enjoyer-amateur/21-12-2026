# Rail Yard: audit and plan (stage 1, nothing changed yet)
Pictures: /root/v6/rail_yard/w/ (a_over, b1..b6 from eye height; s1..s4 models with a 5.2 figure; halls.png). Scripts there too.
Checks on v5: chk err [] (routes 31/45/38 s, 20 hides, 9 ladders ok) · stairs 18 ramps ok · overlap 0 pairs · audit see-through 0, flicker 7 hits, invisible wall 34 hits, "walk-through" 3823 of which 3616 = track sleepers (harmless).
Downward rays from 1500 standing places (300 000): 0 fall out of the world. So there is NO hole under the map. What is wrong is the edge you SEE.

## (a) Problems, worst first
1. No border in the west and east: 2 x 320 studs without any fence or wall. Yard floor just meets lawn, you walk against an invisible wall (b1/5, b2/4, b6/2, b6/3). North: fence missing x 20..120, visible gaps beside the ticket hall at x 20..34 and 106..120 (b3/3).
2. Ground is one flat beige sheet: 24 % of all you see. No ballast bed, no paths, no road, no puddles, no weeds. No bumps.
3. Tracks go nowhere: 7 parallel lines, no switch, no curve, no line leaves the map. The live line starts and stops in the gravel at x +-215, so the express comes out of nothing. The turntable has NO track to it; a loco stands on it that could never get there.
4. Empty floor: 37 % of the ground nodes are >12 studs from any object, 22 % >16. Worst: north-west yard (64 %), north-east round the tower (61 %), blue spawn (51 %), crane yard (49 %).
5. Spawn views: blue looks at a dark blue container 10 studs away, red at a yellow one that fills the screen (b1/0, b2/0).
6. Copies: Wagon x10, Tanker x8 (all with the same orange band), Container x11, Hopper x5, Flat x4, all clean, same height, evenly spread. Lanes look the same; you do not know where you are.
7. Halls: engine shed, workshop, ticket hall and warehouse are the same open box with the same flat black lid. Shed has no pit, no smoke vents, no gates; ticket hall (70x24) is empty but for one snack machine and has no ticket window; a bare 16x14x8 brick block sits on its roof.
8. Signal tower = plain 14x14x16 brick cube with struts that end in the wall, no door, no window, lid of 34x32. The landmark of the map looks like a mock-up (b2/3).
9. Underpass: bare grey trench, open to the sky for most of its length, 3 loose round stumps (4.5 high, carry nothing), crates and a snack machine turned sideways in the way (b4/1, b6/4, b6/5). No reason to be there: no stairs, no sign, no lamp, no drain.
10. Footbridge (186 long): only two ends, nothing in the middle; black underside; legs beside the live line.
11. Contact: buffer (216,18) touches the goods at (226,18) (.03), buffer (173,-78) touches the tower stair (.05). Ballast of the live line (z -10.9) reaches 0.9 under the shed's south wall (z -10).
12. Inside of Wagon: black floor, 6 seats, no poles/luggage racks. Hopper inside: flat brown faces.
13. Speed: 687 000 triangles in 283 models, the heaviest of all maps. Houses outside the map take 272 000 (40 %), track 71 000, Footbridge 12 800, one fence is a single 516 long model (cannot be culled).

## (b) Plan
Story: "Bullet Central", an old town station: passengers north, goods in the middle, engines west, containers east. Every train has a reason to stand where it stands.

### Ground (height map, 4 grid, bumps +-0.25, nothing over 0.4 on routes)
- Each track: Pebble bed 12 wide, +0.5, soft shoulders. Between the lines: dark Ground with Mud ruts, trodden 5 wide paths where the routes cross.
- North: Cobblestone station square (x 0..150, z -158..-128) and Asphalt loading road from the west gate to the mail truck. East: Concrete slabs with joints and oil stains under the crane, Asphalt truck lane to the east gate. West: cinder-black Ground at shed and turntable. South strip and a 10-14 wide edge: Grass, weeds, soil bank rising 3-6 outside the fence so that you never see the seam.
- Puddles in the ruts (flat, not over the path), rail grass on the unused line -78.

### Edge (first job)
W and E: brick yard wall 9 high with pillars, on the live line a stone street bridge with a dark arch; service gates on the loading road. N gaps: station wing wall + iron gate. S: fence in 20-stud panels, hedge and bank behind. Invisible walls stay, now 1 behind something you see.

### Tracks
- Live line -6 runs on to x +-260 into the arches. Needs: container (224,-20) to (224,-27); barrier (221,4) to (221,10); shed 36 deep instead of 40.
- Line 66: west end curves (radius 29) from (-141,66) to the pit edge (-170,95): the turntable gets its lead. Second stub from the pit to the workshop door (bridge at 20 deg already points there). Yellow loco to about (-117,66), the flat at -104 goes.
- 4 switches: 18/42 and 42/66 at the west end, -54/-78 and -30/-54 at the east end; point levers and small dwarf signals. Then buffers only where a line really ends.

### Areas
1 Engine shed (-226,-30): saw-tooth/smoke-vent roof beside a flat walkable strip, folded gates, inspection pit look (0.4 deep, stays walkable), wheel sets, tool wall. 2 Turntable: control hut, rails, coal/sand bunker, water crane. 3 Oil corner: tanks in a low bund wall, pump, drip. 4 NW mail yard (now empty): loading ramp + canopy along line -78, parcel cages, mail truck docked at it, 2 vans. 5 Station: ticket hall with ticket windows, benches, timetable, clock front, small gabled middle part instead of the brick block; platform with edge line, kiosk, luggage carts. 6 Signal tower: real signal box, brick base with door and windows, timber/glass top, lever frame inside. 7 Goods lanes: accident scene on -54 east: the hopper at (160,-54), the only one without a hide, stands derailed, spilled gravel = cover, workers' camp with a real fire barrel (effect team) at the flat on 42, timber train on -30. 8 Crane yard: containers stacked in marked bays, reach stacker, driver cabin; stacks beside each other. 9 Warehouse: loading docks with roller doors, forklift. 10 Underpass: tiled tunnel; cover x -20..64 with a slab so it is really a tunnel, wall lamps, drain, posters, stairs to the bridge foot; stumps become real pillars up to the slab. 11 South strip: allotment gardens with shed, 4-5 good trees.

### Removed
Some of the 63 identical track pieces replaced by switch/curve pieces, up to 3 of 10 wagons (never the hide wagons at (-99,-78), (20,-54), (92,42)), 3 of 8 tankers, rock (-66,146), lone container (20,134), snack machine in the underpass, brick roof block, stumps. Hides stay: every hide wagon/hopper/truck keeps place and openings.

### New models (order of gain)
1 Track set (straight, half, switch, curve, crossing; ~450 per 43 studs instead of 1098) 2 Coach (2 looks: commuter, old express; graffiti/dirt variant) 3 Yard wall + arch bridge + gate 4 Signal box 5 Engine shed + workshop (one kit) 6 Ticket hall front and inside 7 Tank car (3 looks: milk, oil, gas) 8 Hopper + derailed + spill 9 Loco (shunter, big diesel) 10 Underpass kit 11 Loading ramp with canopy 12 Footbridge (halved triangles, small roofed middle) 13 Reach stacker/forklift 14 Turntable hut, bunker, water crane 15 Yard clutter set (levers, cable drums, sleepers stack, rail stack, bins, handcarts).
Shared halls, containers, trucks, fences, lamps: shared_plan.md.

### Triangles (target, not measured)
Houses: 37 houses in the near ring (121 000) keep their looks; 28 in ring 88 (100 000) and 13 in ring 138+ (51 000) get plain far versions of ~900, about -110 000 · track -40 000 · fences -9 000. Aim < 450 000 for the whole map.
### Must stay (test after each step)
chk err [], 3 routes, 6 smokes, 20 hides, 9 ladders, spawns not seeing each other (the live line opened at both ends is the risk: both spawns lie beside it).
### Question for the lead
How does the express run in the game script (start/end x, length, width)? The arches at x +-260 must fit it. I saw nothing about it in the map files but the text.
