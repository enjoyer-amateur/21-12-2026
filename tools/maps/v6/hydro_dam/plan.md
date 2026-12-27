# Hydro Dam: audit and plan (v6)
Pictures: /root/v6/hydro_dam/pics/s1, e1..e5.png. Baseline v5: chk 1 warning (hide 7 vent -84,24 seen from 0.24), routes 28/33/47 s, 238k triangles without landscape (Rock0grey alone 47k), 120 models, 475 parts.
Tools of mine here: look.py (pictures), border.py (map edge against landscape height).

## a) Problems, worst first
1. HOLES IN THE BORDER. v5 has only 3 clear walls: x=-240 for z -67..83 and x=241 for z -67..83 (y 36..66), z=161 (y -4..56). Nothing at |x|=240 for z>83 and z<-67, nothing below y 36, nothing in the north, nothing under y -4 in the river bed (x +-22, z 160). v6 engine closes this, but what you SEE there stays wrong:
   - West/east: hill top is y 34-36, landscape beside it is at x=+-242 only 2..19 (west z -58..-30: -7, east z<-20: -16..-32). So behind the hill edge is an open ditch 17-65 deep (pic trench, edgeW, edgeE).
   - South: hills (34) and terraces (16) end as a sawn-off box at z 160, landscape there is -4 (pic edgeS2).
   - North: lake has no bottom. Water is a plate y 14..26, below it air and a basin at y -34 with a visible hole to the sky and the underside of the hills (pic backL, gapN).
   - River ends as a straight cut at z 160, meadow begins (pic riverS).
2. LAKE is a trap: parapet 3.4 is jumped easily, lake hill edges (z -64) are open in the east (x 164..240) and west x -166..-160; whoever falls in cannot come back.
3. GROUND = 10 flat boxes in one green. Terraces 18/16 and hills 36/34 are stacked boxes with straight seams (dark slits at z 80 and z 110-112, pic seam); in the valley the bank is a knife edge.
4. CLIFFS: 8 cliff boxes, facetted low-poly rock, all vertical and straight; the relief stands in front of its collision (walk-through 5,900 hits: you sink into the rock), open at the top edge (see-through 397).
5. RAMPS: 4 plain sand coloured wedges: (-92,86), (96,96) 0->18; (-141,60), (145,50) 18->36. Bare side walls.
6. THE DAM IS A GREY BOX: 326x24x40 flat wall, 8 flat strips as buttresses, parapet of boxes (3.4 thick walls), road = same bare concrete, no asphalt, no markings, no joints, no water stains, no gates in the wall. Ledge = 5 slabs of different depth and a loose grate plate; 4 switch cabinets stand outdoors on it without reason (-72,21) (-40,27) (44,21) (84,27); wooden crate box on it.
7. SPILLWAY (0,46): one white wedge that starts at a blank wall. No gate, no water, no basin.
8. POWER HOUSE (-66,52): glass box with flat black slab roof (see-through 488 at -91,33), long low window band, 3 identical low-poly blue generators, half of the hall empty; no pipes from the dam, so nothing explains the power.
9. SAME CONTAINER HUT 3x in other colours: visitor centre (-208,38), gate hill (214,-38), lake platform (0,-62), all with black flat roof, nearly empty inside.
10. SPAWNS have no place: blue (-212,36,-6), red (212,36,2) stand on a bare lawn; the dam road just stops at x +-163 at the grass (pic spawnB, spawnR). A road that comes from nowhere.
11. River = light cyan plate, other blue than the lake, straight channel; pebbles, tufts and a flower stand ON the water: (6,76) (17,131) (-15,102) (-19,134) (20,97) (-8,156). Bridge (0,112) = sand coloured board. Bank is a 4 high step: river and spillway can only be left by jumping (walk check: spillway cut off).
12. TRANSFORMER YARD (56,64): 4 copies on lawn, no cables, fence ends in the open; pylons (-98,134) and (150,142) carry no wires. Fir (152,146) grows through the pylon.
13. Wrong things: sea container in the meadow (68,111), containers on both hills (-184,-22) (186,26), tower crane on the lake platform (-22,-69), fuel tanker between cable drums on the dam road (56..92,4), city barriers everywhere (10).
14. Scatter: 25 copies of one facetted rock; rocks in firs outside: (47,169) (126,183) (93,192) (254,28) (275,86).
15. Empty: valley corners (-100,150), (100,115), terraces, the whole south half of both hills (z 80..160): only trees, no reason to go there.

## b) Plan
Story: the power station "Hydro One" in the Alps, on a working day. Visitors come through the west tunnel, the crew works in the east. Nothing about the topology changes: same three levels (0 / 18 / 36), same 3 routes, spawns, 16 hides, 6 smokes, ladders.

### Ground (terra.Ground 480x320, margin 96, everything a height map)
- Remove: all 'grass' boxes and slabs, 'stone' and 'riverw' box, 8 Cliff models, 4 ramps, clear boxes, all Rock0/Rock1 (new rock models), m.water replaced.
- Hills y 36: +-1.2 noise, plain 36.0 in a 16 wide road band z -8..8 and under buildings. Knoll (-228,-44) to 41, south forest rises to 42 at (-225,150) and (225,150). Material leafygrass/grass, ground on the paths.
- RIM: outside |x|>232 the ground climbs to 48-58 within 24 studs (rock, slope >1.5, rock faces in front, firs on top), stays there to +-268, and only then runs down to the landscape. This hides the ditch. The landscape reaches 36 only 32-48 studs out in the west and 48-64 in the east, so the standard g.meet (outer 40) would dig a pit at x 256-300, z -80..0: own blend (inner 28, outer 84).
- South: hills go down as natural spurs z 150->215 (slope 0.6-0.9, wooded), valley floor continues.
- Terraces 17-20 with soft shoulders, 18.0 at the ramp ends. Between the levels steep rock (4-10 studs wide) covered with rock faces.
- The 4 ramps become dirt tracks cut into the slope, 14 wide, same start and end points, slope 0.45-0.5, material ground, shoulders of grass and stones, timber edge on the outer side.
- Valley 0: -1..+2 noise, 0.0 under power house and yard. River: centre line (0,63) (0,92) (-3,112) (5,150) (20,185) (75,205) (190,210), water 34 wide, bed -6 (rock/mud, gravel bank = sand), banks slope 0.5 so you can walk out anywhere. Water top -2.6. It bends east behind a wooded knoll (0,240, height 16), so no end is visible.
- Lake: bed y 8-12, water 26, rocky shores in west and east (z -64..-95) that slope into the water, flat landing at (-186,-82). Water reaches z -256, landscape beyond.
### Areas
1. West: TUNNEL PORTAL + VISITOR CENTRE (blue). Asphalt road with lines comes out of a stone tunnel in the rim (-236,0; closed by a steel gate 10 studs inside). Timber/glass visitor lodge instead of the hut (same footprint 36x26, same doors and roof ladder), terrace with telescopes, an old turbine runner as a monument (-190,14), tour coach instead of the container (-184,-22; same size, roof ladder stays).
2. East: TUNNEL + WORKSHOP (red). Maintenance hall (footprint 34x26), gravel yard with stop logs, work boat on a trailer, burning drum (fx barrel), forklift. Site cabin instead of container (186,26).
3. Dam road: asphalt, kerbs, lines, steel railing on top of a low wall, expansion joints, manholes. Truck (hide) stays; tanker and drums become a road crew: lorry crane lifting a gate part, hide barrels stays at (71,5).
4. Lake platform: intake house with trash rack rake (gantry on rails instead of the tower crane), 2 truss gangways, pier + ladder out of the water (-30,-58), log boom with buoys across the lake z -118 = visible end of the map.
5. Ledge: one clean inspection gallery of constant line with brackets, lattice floor, lamps, two steel doors into the dam, valve wheels; cabinets go, cover = pipe manifolds at the same places (-72,-40,44,84). Vent (hide 7) turned/closed on one side to fix the 0.24.
6. Spillway: 3 gates in the wall under the gate houses, curved chute, teeth and end sill, thin sheet of water over the middle gate, fx spray at the foot (0,-2,64).
7. Power house: concrete/brick machine hall with tall windows, roof with skylights and gutters, bridge crane, 3 generators in steel rings with stairs of 1 step, control room corner with glass, 2 penstocks 7 thick from the dam wall (y 13) over the back alley into the hall (6.5 free height below, alley route stays).
8. Switchyard: gravel, kerb, 2 big transformers + fire wall between them + breakers (same 4 places and cover sizes), gantry with insulators and bus bars, wires to pylon (-98,134) and (150,142) and on to one on each hill side. fx sparks at one breaker.
9. River valley: timber truss bridge (same place, 12 wide), fisher camp on the west bank with fx campfire (-44,126), logs as seats, tent, canoe; forest track with yellow truck (hide) and log pile; gauging hut of stone instead of the red container (same cover and roof ladder).
10. South forest on both hills: hiking path loop to a wooden lookout (-206,130) and a hunter's stand (208,132): new reason to go there, view into the valley only through trees (keep "most" < 0.7).
### Models, by value (budget: map from 238k to at most 330k)
1. DamBody 163-stud half, mirrored: battered face (foot z 20 at y 0, z 12 at top), lift joints, stains, drains, buttress piers, 3 gate bays. 8k x2
2. DamRoad section 40 long: asphalt, kerb, railing, lamp foot. 1.5k x8
3. Rock faces: MeshCliffA 36x20, B 24x20, C 16x14 (smooth strata, cracks, talus foot), turned and scaled ~26x. 2.5k each
4. MeshBoulder A/B/C smooth, 600-900, replace all 27 old rocks
5. PowerHouse 72x38 with roof and crane beam. 11k
6. Generator (new) 2.5k x3; Penstock 1k x2
7. Spillway chute with basin 5k; Gate 1k x3
8. TunnelPortal 3k x2 (one model, both ends)
9. VisitorLodge 9k
10. IntakeHouse + rake gantry 7k
11. Gantry/busbar 3k x2, SoftWires (one model per span), Breaker 700 x6, FireWall
12. TrussBridge 24 span 3k (valley) + Gangway 1.2k x2
13. Gallery section 26 long 1.2k x9
14. GaugeHut 3k; TourCoach 5k; WorkBoat on trailer 3k
15. Small set: tent, canoe, log pile, telescope, turbine runner, lookout, log boom section, trash rack (each <1.5k)
From shared: truck, barrier, lamp, workshop hall, site cabin.
### Need from the lead
- Landscape: water beyond the ground region (z < -256) and the back mesh lowered/removed inside |x|<336, z -256..256, or I deliver a new BackHydroDam with river and lake: say which.
- Humanoid.MaxSlopeAngle: Roblox default is 89 degrees, so players walk up steep terrain. Please set about 50 or cliffs stop being walls (matters on every terrain map).
- Lake: swimming allowed inside the map? Plan assumes yes, with 2 ways out (ladder at the pier, west landing). If not: same kill as the sea of the oil rig.
