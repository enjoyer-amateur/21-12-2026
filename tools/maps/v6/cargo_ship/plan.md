# Cargo Ship: audit and plan (stage 1, nothing changed yet)
Pictures: /root/v6/cargo_ship/a/*.png. Tools: /root/v6/frost_valley/tools (R.py, void.py, bow.py, emp.py).
Coordinates (x, z), y where it matters; bow = +x, port = -z. "Measured" = by rays on the real layout and collision.

## (a) Problems, worst first
### Holes
1. **The raised bow deck has no front wall.** From the fore deck you look and shoot under it: opening x 158, y 0..4, z -49..+49. Measured free depth about 52 studs in the collision. The deck floor ends at x 162, behind that you fall into the empty hull. The wall was once there and is switched off in the layout (`box(158,0,1,98,...) if 0`). 4 high: bullets and camera go in, a standing figure does not.
2. **The bow is split open**: the two hull sides end 3 studs apart at x 238, a vertical slit of sky and sea from deck to waterline, seen from the fore deck through hole 1 and from the bow.
3. **Both stern corners are cracked** (-226, +-50, y -1..-31): side and back of the hull follow different curves, a wedge up to 2.7 studs wide (widest at y -20) shows the inside and the sea.
4. Hold: closed (0 of 60000 rays leave it). No walkable place looks into a void except over the sea edge, see 10.

### Floating / inside each other
5. **The funnel floats**: 13 x 17 x 30 red block at (-200, 0), underside at y 13 in mid-air over the stern deck, crew house wall ends at x -194. First thing the blue team sees.
6. Bulwarks at the bow are loose straight boxes: (230,0), (212,+-27.6), (194,+-40.6), they cross the curved hull edge, stick out over the sea and leave gaps. Deck slabs under them poke out of the hull as green blocks (bow_hull picture).
7. Anchor chains lie down on the deck at x about 226 and just stop, no hawse pipe, no anchor.
8. Mast stay (172, +12) crosses in front of the store window, 1 stud beside the ladder (180, 13).
9. Hall roof and catwalk landing overlap at (-156, 13, 32), 3.4 x 0.4 x 2.7.

### Looks cheap / wrong
10. Sea is a flat plate of 2000 x 2000: from 35-55 studs above the water its edge is a straight line under the real horizon with sky below it.
11. Yellow building-site tower cranes on deck, (-124,0) and (120,2): wrong kind, no base, standing in the lane.
12. Crew house: grey corrugated shed with black roof under a white bridge block; the bridge part (30 x 46) hangs over the shed (26 x 38). Inside one 40 x 64 room: 2 bunks, tables and a kitchen lost in it, black ceiling. Room on the second deck: two desks.
13. 34 containers from one model, 4 flat colours, no numbers, logos, dirt; the ajar look comes from a square window cut in the side.
14. Hull: 13 x 7 coarse patches, colours smear over the triangles, waterline is a zig-zag.
15. Deck: one flat green plate, 390 long, no plates, seams, paint lines, hatches, pipes, vents. Hold: flat brown boxes, middle wall (0, z) is three bare slabs.
16. Road things on a ship: 8 concrete barriers with stripes (-6,18) (4,-16) (190,24) (197,-19), 4 street lamps, tarp tents on wooden boxes, wooden crates.
17. Rails are single yellow bars with thin posts. In the layout the bar has gaps on both sides at x -157..-150 and x -50..-45 (z +-49.4): measured open in the collision as well: there you simply step overboard. (Close both, or make them real gangway gates.) White tube on the deck edge flickers in the preview.

### Layout
18. Both holds are empty in the middle: (-64,2) r24, (44,2) r24, (76,2) r20, (-32,6) r19. Bow tip (220,+-52) r20 dead corner. Blue spawn looks at a blank wall 18 studs away.
19. Port and starboard lane feel the same; no place on deck you can name except "yellow container". Catwalk: about 330 studs with crossing, without any cover, middle crossing wide open.
20. Stairs into the hold are all four the same, two bare ladders at x +-12.6. Nothing explains why holds are open.
21. Weak hides (chk): vent (-163,24) seen from 0.23, barrels (104,12) 0.28.

### Small
22. Flicker (audit): hall frames (163,35) (-165,-19) (-154,-31), barrier (191,21), loft (-191,20), tarp (-56,33), container (-132,24).
23. Gaps of 0.5 between containers and rail posts at (76,-44) (30,-44) (94,44); barrels touch the bollard (154,-47); lamp touches crate hide (6,-47) and tarp hide (9,47).
24. Cost 246k triangles, 76k of that containers (2244 each).

## (b) Plan
**Story:** feeder ship "Bullet Star" in heavy swell on her last trip: cargo broke loose, hatches are open because the crew tries to lash it. Stern = where people live, middle = work, bow = weather.
Fixed: spawns (-212,-20) and (206,6), 3 routes, 6 smokes, 16 hides, catwalk line and height 13, all stairs and ladders, hatches 84 x 52, hold floor -17, bow deck 6.

### Ground
- No terrain on the ship. Water as terrain or the lead's sea, level -31, out to the horizon: a plate of at least 8000 or fog that closes before 900 studs. No water voxels inside the hull (hull bottom -44, hold floor -17..-19).
- Deck as a mesh laid on the present flat collision: plate seams, welded doublers, drain channel at the edge, yellow walkway lines, worn grip paint, rust round fittings. Relief under 0.15 so nothing flickers or trips. Materials DiamondPlate on ways, Metal beside, CorrodedMetal in the hold.
- Collision and walking heights do not change: deck 0, bow 6, roof 13, hold -17.

### Models (14)
1. ShipHull new: smooth lines, closed stem with bulb, closed stern with corner radius and name, clean waterline, hawse pipes with anchors, plate seams. Solves 2, 3, 14.
2. BowFront: closed steel wall at x 158 with door frame, vents, pipes, fire hose box and the 3 stairs built into it. Solves 1.
3. Bulwark: one curved piece from (182,-48) round the tip to (182,48), 3.4 high, with ribs, fairleads and cap. Solves 6. Collision follows in 5-7 stud pieces.
4. CrewHouse: white steel superstructure round the same two halls, same doors and windows, deck edges, portholes, doors, stairs landings, pipes, vents.
5. Funnel with casing: base stands on the stern deck at (-200,0), 13 x 17, grille doors, ladder, ship logo; gives the blue spawn cover and closes the look through the house.
6. Bridge: wheelhouse with slanted windows, wings on brackets, radar mast.
7. DeckCrane x2: round pedestal 7 wide, cab, folding boom, hook over the hatch. Pedestal takes the place of the tower base, cover stays.
8. Container set: 20 ft closed (6 colours, 3 logos, number, doors, castings, dents), reefer, tank container, open-top, opened one with leaning door in place of the square window (bullet gap stays as torn side). At most 1200 triangles each.
9. LashBridge: steel frame with ladders between container rows at x -60 and x 60 under the catwalk; gives the catwalk two covered spots.
10. HatchCover: folded cover packs standing at the ends of both hatches (x -100, -8, 8, 100), cover for the middle deck in place of the concrete barriers.
11. HoldKit: cell guides, ribs, tank top plates, web frame in the middle wall with 2 real doorways (z +-22, as now), work lights, a tipped container and spilled goods in the middle of each hold.
12. WinchSet: mooring winches with rope, chain into the hawse pipe, chain stopper; foremast with stays that end on eyes away from the ladder.
13. FreeFallBoat on its slide at the stern (-208,40) in place of the oval ball boat; life ring, raft canisters.
14. Deck kit: flood light mast (replaces 4 street lamps), vent mushroom, pipe run with valves, drum rack, lashing rod box, twistlock bin, proper three-bar railing.
**Far away:** two freighters and a rocky coast strip as cheap silhouettes, so that the horizon has a direction.

### Places
- Stern: funnel casing, free-fall boat, mooring ropes. Crew house: lower hall split by half-height and full partitions into mess (north), cabins (south) and an open corridor in the middle (route stays 12 wide). Second deck: ship's office with chart table.
- Port lane: tidy, stacks, narrow, reefers with cables. Starboard lane: storm damage, tipped open-top, loose drums, long looks. The two sides finally differ.
- Middle deck: crane operator's place, hatch cover packs, toolbox. Hold one: cars or machine crates under nets round the middle; hold two: containers broken loose, one leaning on the guide.
- Fore deck: break wall with pump room door. Bow: winches, chains, mast, spare anchor, store.
Budget: at most 260k triangles with everything new. No fire on this ship; effects wanted: spray at the bow, funnel smoke (-200, 44, 0), sparks nowhere.

### Order in stage 2
hull + bow front + bulwark, funnel and house, deck mesh, containers, cranes, hold, stern and bow fittings, small things. After each step chk, audit, bow.py (openings must be gone), void.py.

### Needed from the lead
- Who owns the sea (size, waves, fog)? It must reach the horizon.
- Does the ship really roll? If yes, new models must be in the same moving group.
