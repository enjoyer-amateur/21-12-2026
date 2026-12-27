# Oil Rig: audit and plan (v6)
Pictures: /root/v6/oil_rig/pics/s1, e1..e5.png. Baseline v5: chk 0 errors, routes 29/33/32 s, 229k triangles, 96 models, 468 parts. Overlaps only 2 tiny (stair ends in the helideck rim). No way out except the sea (wanted).

## a) Problems, worst first
1. EMPTY WORLD: sea is a flat plate +-1000 studs; you see its corners as a "hill" on the horizon and a gap to the sky (pics sea, horizon). No waves, no ship, no other rig, no landscape at all. Every view outward is a two-colour picture.
2. DECKS ARE BLANK SLABS: 5 decks, one flat blue-grey, no plates, seams, walk lines, drains, gratings. Fills half of every eye-level picture. Supply deck (86x98) and drill deck (112x92) are half empty.
3. EDGES: outer sides have solid yellow boxes 1x3.2 as a "railing": (-214,34) (-173,83) (-105.5,82) (-70,103.5) (-59.5,-72) (-4,-115.5) (50,107.5) (153.5,-87) (122,-123.5). All inner sides have nothing: supply z -14 and x -130, living z 10 and x -34, drill x 52 and z -24, process x 4, x 96, z 16, flare x 90 and z -50; the helideck has only its low sloping rim. No real rig looks like this.
4. HELIDECK (178,0) is a car park: 3 containers, crates, a lorry tanker and a street lamp around a helicopter. Nonsense, and it is the red spawn. Spawn (200,-2) is at the rotor tip, the nose of the helicopter fills the screen.
5. CONTAINERS: 10 copies + 1 open one carry the whole cover of the map (-160,35) (-160,65) (-186,72)x2 (-172,-6) (-60,30) (22,-46) (146,-72) (195,-32) (142,-3) (177,36). At the blue spawn you look at a red wall.
6. Land things at sea: concrete road barriers (-138,56) (4,-52) (51,56), concrete block (-84,30), two building-site tower cranes (-206,2) (8,30), street lamps, wooden crates.
7. DERRICK (-6,-72) stands on the bare deck: no drill floor, no driller's cabin, no pipe ramp. Raw parts next to it: grey block (4,-106), blue block (-12,-64), 9 plain cylinders 2.6 thick as pipe rack (-42,-98..-84).
8. HALLS: crew quarters (-72,74), drill shed (-38,-52), pump house (76,36) = same corrugated box with black flat roof; low window band; crew room nearly empty; white board (-72,57) and white ball on the roof without purpose.
9. PIPE DECK (y -14): three plain cylinders 160-186 long, no flanges, supports or valves, ends are flat discs in the air (89,8) (108,-16); yellow one hangs without holders; 3 posts (-32,2) (18,2) (68,2) end at y -6 and carry nothing. Slab without grating look, one thin rail in the north, none in the south.
10. PROCESS DECK: two copies of a smooth tank, 3 identical storage tanks, nothing is connected; pipe bridge begins and ends in the air (10,64) (90,64).
11. Lifeboat (-44,50) stands on the deck, 10 studs from the edge, with no way to launch it.
12. Low-poly round things look creased: tanks, vessels, pipes, reels (facet stripes at eye height); the vessel ends look like cones.
13. Flare: check that it is only the new fx (138,108,-108), no solid fire shape.
14. Invisible walls (319 hits): crane masts are solid blocks (8,33) (-204,4), stair undersides (-45,-3) (24,0) (118,34), helideck braces. Walk-through: tarp by the helipad (214,-9), stair rails (212 hits). Flicker 23 hits in hall roofs (-27,-61) (88,25), loft bed (-58,82), heli (183,-6).
15. No risers, boat landing, fire gear, signs or lights at the legs: from below (sneaky route) the rig looks unfinished.

## b) Plan
Story: "Bullet Alpha", a producing platform at sunset just before a storm. Each deck gets one job. Decks, heights, bridges, routes, spawns, 18 hides, 6 smokes, ladders stay. No terrain ground; only the sea.

### Sea and horizon
- Real terrain water, top -39 (sea bed out of sight, dark plate below), 1200x1200 around the rig, water plate beyond out to 4000+ in the same colour, haze at the seam. Falling still kills at -34.
- Far models: 2 other platforms (-900,.., -700) and (800,..,-1100) with small fx flare, a tanker (-1000, 500), 3 wind turbines in the south-east haze. Near: supply ship alongside at (-262, 30) under the crane, seen from the blue spawn; not reachable.
### Decks
- Deck surface as models per deck (0.15 above the slab): plate seams, diamond plate walkways (zone Q), painted green field, yellow walk lines leading to the bridges, drains, tie-down points, bolted hatches, coaming at the edge.
- Real handrail (3 bars, kick plate) on ALL edges with openings at bridges and stairs and 1 gate gap per deck; box walls go. Falling stays possible by jumping over and at the gaps.
- Outer sides under the decks: cable trays, fire water main, lamps, name board.
### Areas
1. Supply deck (blue): pipe and cargo deck. Offshore pedestal crane at (-206,2) (same reach), 3 containers stay (the double stack with ladder, one closed, the open one with the hide), others become open cargo baskets with casing pipes and chemical tote tanks, same cover sizes. Laydown field with markings, banksman cabin.
2. Living deck: accommodation block instead of the hut (same footprint 42x34, roof 13, doors, stair and landing): white modules, round windows, blue band, vents, satellite dome on a real mount, mast. Inside: mess with tables, galley, TV corner, bunks (loft hide), laundry. Lifeboat hangs in davits at the east edge (-31,56) over the sea, muster point sign; old place gets life raft drums (same cover).
3. Drill deck: raised drill floor 34x34, y +5 (11 in total) under the derrick with 2 stairs, wind walls, driller's cabin with glass, V-door and pipe ramp to a real pipe rack with threaded pipes (-42,-92). Mud tanks and shale shaker house instead of the shed. High route (0,-34) stays free. fx steam at the shaker.
4. Process deck: separators on skids joined by a 6 high steel frame with walkway (hide between stays), pipes really connected: rack (10..90,64) starts at the separators and ends in the pump house; 2 storage tanks + 1 cooler bank with fans instead of 3 tanks; pump house with big pumps and roof vents.
5. Flare deck: knock-out drum, compressor container with exhaust, boom lattice with fx flare, warm light; heat shield wall as new cover by the crate hide (96,-114).
6. Helideck (red): green deck, white ring, "H" square to the approach, better edge lights and net, wind sock, fire monitors, refuelling cabinet, tie-down chains. The 3 containers and lorry become: heli service hut (142,-3), fuel tank skid (203,25), fire cabinet block (195,-32), baggage/cargo sling pile (177,36): same cover sizes. Heli moved to (170,0) and turned so that the spawn is beside it, not under it.
7. Pipe deck: real pipe rack: 6 pipes with flanges, valves, clamps, supports every 26 studs, both ends enter a deck or bend down as risers; lattice floor (zone Q) with rail on both sides; welding place at (38,-2) with fx sparks; the 3 posts reach the decks as columns. Stair ladder down to a boat landing at (60,-30,-30) as decoration.
### Models, by value (budget: from 229k to at most 340k)
1. Deck tops: DeckTop per size from a kit of 4 tiles 24x24 (400-900 tris each) instead of 5 big ones
2. Railing 12 / 6 / corner with kick plate (250 tris) ~75x, replaces 25 boxes
3. AccommodationBlock 42x34x12 + roof set. 11k
4. PedestalCrane 58x96 and 40x52 (one mesh, scaled; lattice boom, cabin, winch). 7k x2
5. DrillFloor with cabin and V-door 9k; Derrick keeps, with foot 500
6. PipeRack section 26 long with 6 pipes 2.2k x7, elbow/riser 600 x4, valve station 900 x5
7. Separator skid (smooth, 32 sides, ladder, gauges, platform) 5k x2 + connecting pipes
8. StorageTank smooth 3k x4 (all tanks), CoolerBank 4k
9. PumpHouse 26x22 and ShakerHouse 22x18 from one wall/roof kit. 6k + 6k
10. SupplyShip 9k; FarRig 2.5k x2; Tanker 1.5k
11. Lifeboat in davits 4k (smooth orange), raft drums 500 x3
12. Helideck top with net and lights 5k; service hut 3k; fuel skid 2k; wind sock
13. CargoBasket with pipes 1.5k x3, ToteTank 700 x4 (replace crates and barriers)
14. FlareTower tip and heat shield 3k
15. Small set: fire hose cabinet, extinguisher, life ring, sign boards, cable tray, floodlight mast instead of street lamps (each <500)
From shared: container (only 4 left), hall kit if its walls suit, barrels.
### Need from the lead
- Is terrain water possible without ground (m.G = None)? Else a moving water plate, out to 4000 studs, not 1000.
- Handrails on all edges make falling rarer: assumed good for play. Tell me if the open edges were on purpose.
- Far models stand up to 1100 studs out: must not count as map border or be streamed out.
