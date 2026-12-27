# Shared models (loaded on every map by itself: /root/v6/shared/models.pkl + edit.py)
Use: `mod(name,x,z,r,y,colour,sx,sy,sz)`. Colour only tints zone P ("paint"). Foot of everything at y 0 unless said. A piece with `look=1` keeps exactly its model (no random look).
Old names keep working and get the new look by themselves: Container, OpenBox, Truck, Fueler, Barrier, Lamp<h>, Fence<L>x8, all Hall..., Rock0/1<theme>, Crates, Good*, Hide*, Stair/Landing/Walk/Plank, Tank, Crane.

| name | size x,y,z | colour | note |
|---|---|---|---|
| Container, ContainerWorn, ContainerRusty | 23.4 x 9 x 8.4 | paint | doors at +x. 'Container' is mixed by itself: 5 clean, 3 worn, 2 rusty; colour light/light2 -> ContainerCool |
| ContainerCool | same | paint (white) | cooling unit at -x |
| OpenBox, OpenBoxRusty | same + doors to x 17 | paint | open at +x, window at x 5, y 4.6 on +z |
| Truck | x -13..13.8, y 10.9 | paint = cab + stripe | hide in the back, open at -x |
| Fueler | x -13..13, y 11 | paint = cab + tank | |
| Barrier, BarrierPlain, BarrierLight | 6.6 x 3.4 x 2.1 | - | 'Barrier' is mixed by itself |
| BarrierRed, BarrierWhite | 6.2 x 3.4 x 1.9 | - | plastic, put them in turn |
| LampMast, LampTwin, LampShip, LampWood | 24 high (scale sy) | - | lamp head at x 4.7 (Twin also -4.7). Lamp<h> becomes Ship on ship/rig, Wood on frost, else Mast |
| Fence20, FenceHole20 | 20 x 8 (barbed wire to 9.2, leans to +z) | - | middle at x 0, posts at both ends, foot goes .6 into the ground |
| FenceGate20 | 20 x 8.8 | - | closed double gate |
| MeshRockA..F + grey / sand / snow | A boulder 15x9x12, B crag 13x15x9, C flat slab 20x4x13 (walkable), D split boulder 17x8x11, E loose stones 12x3x8, F rock wall 25x9x9 | - | exact collision. Foot is 1.2 below y 0: put them AT ground height. Scale .6-1.6, turn freely |
| Rock0<theme>, Rock1<theme> | as before | - | Rock1 = cave hide |
| Hall<w>x<d>x<h><NESW><colour><door> | w x d, roof top h+1 | - | sides D door, O open, W window band, B bullet hole, X closed. colours brick concrete metal cargo cargo2 yellow white glassw wood. Any new size is built by itself the first time. Collision still comes from kit.hall parts: use props.hall(...) |
| RoofVent, RoofAC, RoofLight, RoofSaw | 2.4x3x2.4 / 6x3.1x3.6 / 9x2.2x4.2 / 12x4.8x7.4 | - | put on hall roofs by themselves where nothing stands. Off: hall piece bare=1 or m.shared=dict(roof=0) |
