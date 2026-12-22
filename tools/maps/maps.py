from kit import *
def oil_rig():
    m=Map("Oil Rig","Decks over the open sea, few bridges, one lower deck to sneak through",(460,300),fall=-34,sea=-38)
    m.blue=(-196,34,0); m.red=(196,8,12)
    def deck(x0,z0,x1,z1,y,holes=()):
        o=slab(x0,z0,x1,z1,y,holes,2.4,"deck"); o+=[cyl(x,z,9,44.6+y,"leg",-46) for x in(x0+9,x1-9) for z in(z0+9,z1-9)]; return o
    m.add(deck(-216,-14,-130,84,0),deck(-106,10,-34,104,0),deck(-60,-116,52,-24,6),deck(4,16,96,108,0),deck(90,-124,154,-50,6),cyl(178,0,92,2.4,"deck",9.6),cyl(178,0,22,55,"leg",-46),cyl(178,0,60,.12,"yellow",12),cyl(178,0,52,.16,"deck",12))
    m.add(slab(-80,-20,110,10,-14,(),1.6,"grate"),[cyl(x,-5,5,34,"leg",-49) for x in(-60,0,60,104)])
    m.add(box(0,0,900,700,1,"water",-40,deco=True))
    m.add(up(-130,38,0,-106,38,0,12,"grate"),up(-34,78,0,4,78,0,11,"grate"),up(-48,10,0,-48,-25,6,11,"grate"),up(26,16,0,26,-25,6,10,"grate"),up(52,-88,6,90,-88,6,11,"grate"),up(95,34,0,143,24,12,11,"grate"),up(141,-51,6,152,-32,12,10,"grate"),up(-79,-6,-14,-131,-6,0,11,"grate"),up(104,9,-14,104,58,0,9,"grate"),box(100,63,17,12,1.4,"grate",-1.4))
    # supply deck (blue)
    m.add(container(-160,40,90,"cargo"),container(-160,64,90,"cargo2"),container(-186,72,0,"yellow"),container(-186,72,4,"cargo",9),container(-172,-6,0,"cargo2",0,True),crane(-206,2,58,96,-28),crates(-142,14,20),barrier(-138,56,90,2),box(-214,34,1,84,3.2,"rail"),box(-173,83,82,1,3.2,"rail"),lamp(-134,80,24,180),box(-196,8,10,7,4,"wood"))
    m.hide("tarp",-205,58,90,0,"Under the tarp by the crane"); m.hide("spot",-174,-6,90,0,"Inside the open container"); m.hide("barrels",-140,-6,-60,0,"Barrels at the lower ramp")
    # living deck
    m.add(hall(-72,74,42,34,12,0,0,"WDWD","white","roof"),up(-56,51,0,-84,51,13,8,"stairs"),box(-89,51.5,11,10,1.4,"stairs",11.6),box(-72,57,1,1,8,"dark",13),box(-72,57,12,.6,6,"light",18),box(-58,86,10,8,5,"metal",13),box(-86,86,8,8,4,"metal",13),container(-60,30,0,"yellow"),hc(-44,50,12,6,"cargo",1.5,90),box(-44,50,3,13,1.5,"dark"),box(-84,30,10,2,3.4,"concrete"),box(-105.5,82,1,40,3.2,"rail"),box(-70,103.5,72,1,3.2,"rail"),lamp(-38,98,24,180),box(-66,70,9,4,3,"wood"),box(-80,78,4,9,6.4,"seat"))
    m.hide("vent",-70,80,200,13,"Air vent on the roof"); m.hide("locker",-56,80,-90,0,"Locker in the crew room"); m.hide("pipes",-96,14,0,0,"Pipe stack by the stairs")
    # drill deck
    m.add(tower_legs(-6,-72,26,78,"cargo",6,13,2.4),box(-6,-72,4,4,70,"dark",6),cyl(-6,-72,9,4,"yellow",6),box(-6,-72,30,30,1.4,"dark",80),[hc(-42,-98+i*3.2,30,2.6,"rust" if i%2 else "metal",6+(i%2)*.1) for i in range(5)],[hc(-42,-96.4+i*3.2,30,2.6,"metal",8.6) for i in range(4)],tank(34,-102,16,16,"light",6),tank(34,-82,16,16,"light",6),hall(-38,-52,22,18,11,0,6,"WDWD","yellow","roof",9),container(22,-46,90,"cargo2",6),crates(-14,-40,30,6),barrier(4,-52,0,2,6),box(-59.5,-72,1,86,3.2,"rail",6),box(-4,-115.5,110,1,3.2,"rail",6),lamp(48,-112,24,180,6),box(12,-100,8,8,6,"metal",6))
    m.hide("barrels",18,-94,60,6,"Behind the mud tanks"); m.hide("crate",-54,-34,180,6,"Hollow crate at the ramp"); m.hide("pipes",-20,-104,180,6,"Pipe rack")
    # process deck
    m.add(tank(24,94,20,26,"light"),tank(50,94,20,26,"light"),tank(76,94,18,20,"light"),hc(34,34,30,8,"metal",2),box(26,34,2,8,2.4,"dark"),box(42,34,2,8,2.4,"dark"),hc(34,48,30,8,"metal",2),box(26,48,2,8,2.4,"dark"),box(42,48,2,8,2.4,"dark"),pipes_over(10,64,90,64,14,3),hall(76,36,26,22,11,0,0,"DWWB","yellow","roof",10),container(82,74,0,"cargo"),crates(14,62,0),barrier(62,54,90,2),box(50,107.5,92,1,3.2,"rail"),crane(8,30,40,52,150),lamp(92,104,24,180))
    m.hide("spot",34,41,0,0,"Between the separators",(34,9,66)); m.hide("tarp",63,80,180,0,"Tarp between the tanks"); m.hide("locker",84,40,180,0,"Locker in the pump house")
    # flare deck
    m.add(tower_legs(138,-108,12,96,"metal",6,12,1.3),box(138,-108,3,3,98,"rust",6),ball(138,-108,8,"flame",106),hc(112,-74,26,9,"light",7),box(112,-74,20,7,1.4,"dark",6),hc(112,-112,20,7,"rust",7),box(112,-112,14,5,1.4,"dark",6),container(146,-72,90,"cargo2",6),crates(98,-98,40,6),box(153.5,-87,1,72,3.2,"rail",6),box(122,-123.5,62,1,3.2,"rail",6))
    m.hide("barrels",126,-92,30,6,"Barrels under the flare"); m.hide("crate",96,-114,0,6,"Crate behind the compressor")
    # helideck (red)
    m.add(heli(180,0,25,12),container(204,-22,120,"yellow",12),container(152,0,84,"cargo2",12),container(164,16,60,"cargo",12),fuel_truck(182,33,170,"light",12),lamp(214,14,20,180,12),crates(196,28,15,12))
    m.hide("tarp",200,-6,-60,12,"Tarp by the helipad")
    # lower pipe deck
    m.add([hc(15,z,186,3,c,y,0) for z,c,y in((-16,"rust",-13),(-16,"yellow",-9.6),(6.5,"metal",-13))],[cyl(x,2,5,8,"metal",-14) for x in(-32,18,68)],box(52,1,3,7,9,"dark",-14),box(-8,2,3,8,9,"dark",-14),[box(x,-19.5,1,1,3,"rail",-14) for x in range(-78,110,12)],box(15,-19.5,190,.5,.5,"rail",-11))
    m.hide("barrels",-62,2,180,-14,"Dark corner of the pipe deck"); m.hide("pipes",38,0,180,-14,"Between the pipes"); m.hide("crate",86,1,180,-14,"Crate under the process deck")
    m.smokes=[(-118,38,0),(-15,78,0),(-48,-10,3.5),(70,-88,6),(26,-4,3),(120,29,6)]
    m.areas=[("Supply deck",-172,26),("Living deck",-68,46),("Drill deck",0,-44),("Process deck",50,72),("Flare deck",120,-60),("Helideck",178,-30),("Pipe deck (below)",20,-6)]
    m.routes=[("Main",[(-118,38,0),(-60,45,0),(-15,78,0),(60,66,0),(120,29,6)]),("High",[(-118,38,0),(-48,-10,3.5),(0,-34,6),(70,-88,6),(120,-60,6)]),("Sneaky",[(-104,-6,-7),(10,-6,-14),(104,40,-5)])]
    m.hero=((-60,185,330),(0,-6,-6),50); m.views=[("Drill tower from the living deck",(-60,20,34),(0,26,-80),75),("Cross the bridge or go below",(-30,17,96),(40,8,60),72)]
    m.text=("Hold the living roof to watch two bridges, but its stairs and the vent leave you open. Smoke a bridge before you cross.","Storm after 60 s: rain and fog, long views disappear."); m.pick=(1,3,8,9,15,12)
    return m
def hydro_dam():
    m=Map("Hydro Dam","A fast road on top, a ledge half way, a river valley below",(480,320),fall=-40); g="grass"
    m.blue=(-212,-6,36); m.red=(212,2,36)
    # land
    m.add(box(-200,8,80,144,40,g,-4),box(202,0,76,128,40,g,-4),box(-136,76,48,72,22,g,-4),box(140,70,48,76,22,g,-4),slab(-160,12,-22,160,0,(),4,g),slab(22,12,164,160,0,(),4,g),box(0,86,44,148,3,"stone",-7),box(0,86,43.6,147,.2,"riverw",-2.6,deco=True))
    m.add(box(-200,120,80,80,38,"rock",-4),box(202,112,76,96,38,"rock",-4),box(-136,136,48,48,20,"rock",-4),box(140,134,48,52,20,"rock",-4))
    m.add(box(0,-110,560,196,1,"water",25,deco=True))
    # dam: thick wall, road on top
    m.add(box(0,0,326,24,40,"concrete",-4),box(0,17,300,2,34,"concrete",-2),[box(x,15.5,6,9,34,"concrete2",-2) for x in(-150,-104,-62,-30,30,62,104,150)])
    m.add([box(a,-11.4,l,1.2,3.4,"concrete2",36) for a,l in((-128,60),(-62,56),(64,60),(130,56))],[box(a,11.4,l,1.2,3.4,"concrete2",36) for a,l in((-132,54),(-70,52),(-18,20),(24,24),(76,56),(136,46))])
    m.add([p for x in(-34,0,34) for p in at(x,0,0,36,[box(0,-9.6,16,3,16,"concrete2"),box(0,9.6,16,3,16,"concrete2"),box(0,0,18,22,5,"yellow",16),box(0,-6,10,6,5,"metal",21)])])
    m.add(box_truck(-96,-3,180,"light",36),barrier(-126,3,90,2,36),fuel_truck(92,4,0,"cargo",36),barrier(122,-4,90,2,36),crates(62,-6,10,36),lamp(-150,-10,22,0,36),lamp(150,-10,22,180,36),lamp(-52,-10,22,0,36),lamp(52,-10,22,180,36))
    m.hide("spot",-94,-3,-90,38.8,"In the truck on the dam road"); m.hide("barrels",74,6,180,36,"Barrels by the fuel truck")
    # intake platform on the lake
    m.add(box(0,-58,56,34,3,"concrete",33),[cyl(x,-58,9,40,"concrete2",-7) for x in(-18,18)],up(-18,-11,36,-18,-42,36,9,"path"),up(18,-11,36,18,-42,36,9,"path"),hall(0,-62,24,18,12,0,36,"WDWD","white","roof",8),crane(-22,-70,24,26,60,36),box(0,-74.5,56,1,3.4,"concrete2",36))
    m.hide("locker",6,-65,-90,36,"Locker in the intake house"); m.hide("tarp",23,-66,-90,36,"Tarp on the lake platform")
    # plateaus
    m.add(hall(-208,38,36,26,13,0,36,"DWWB","white","roof"),container(-184,-22,90,"cargo2",36),rock(-228,-44,1,20,36),tree(-226,62,22,36),tree(-176,66,20,36),tree(-232,16,24,36),barrier(-180,12,90,2,36),box(-196,16,12,6,4,"wood",36),fence(-238,-62,-166,-62,36),
          hall(214,-38,34,26,13,0,36,"WWDB","cargo2","roof"),container(186,26,90,"yellow",36),rock(230,40,1.1,-30,36),tree(232,-8,22,36),tree(190,54,21,36),barrier(182,-14,90,2,36),crates(200,24,30,36),tree(178,-56,20,36))
    m.hide("bush",-222,-24,0,36,"Bush behind the visitor centre"); m.hide("rocks",226,22,180,36,"Rocks at the gate house")
    # terraces and ramps
    m.add(up(-122,60,18,-160,60,36,12),ramp(-92,86,12,40,18,"path",0,90),ramp(96,96,12,40,18,"path",0,-90),up(126,50,18,164,50,36,12))
    # ledge half way up the wall
    m.add(box(-66,24.5,104,11,2,"concrete2",16),box(66,27.5,104,17,2,"concrete2",16),box(0,24.5,30,11,2,"grate",16),box(-117,33,14,16,2,"concrete2",16),box(117,31,14,14,2,"concrete2",16),[box(x,29.7,.5,.5,3,"rail",18) for x in range(-108,14,12) if not -76<x<-56],box(-93,29.7,34,.5,.5,"rail",20.6),box(-38,29.7,34,.5,.5,"rail",20.6),box(66,35.7,100,.5,.5,"rail",20.6),[box(x,35.7,.5,.5,3,"rail",18) for x in range(20,116,12)],box(-72,21,3,4,8,"metal",18),box(-40,27,3,4,6,"metal",18),box(44,21,3,4,8,"metal",18),box(84,27,3,4,6,"metal",18))
    m.hide("vent",-84,23,-90,18,"Vent box on the ledge"); m.hide("crate",98,23,-90,18,"Crate on the ledge")
    # spillway
    m.add(ramp(0,46,34,32,12,"concrete",-4,0),box(-18.5,46,3,34,17,"concrete2",-4),box(18.5,46,3,34,17,"concrete2",-4),[])
    # power house, west bank
    m.add(hall(-66,52,72,38,15,0,0,"XOWO","glassw",None),box(-66,52,74,40,1.2,"roof",15.8),[p for x in(-84,-58,-36) for p in(cyl(x,48,13,5,"cargo2"),cyl(x,48,8,9,"yellow",0))],box(-66,64,8,4,4,"metal"),box(-74,42,3,8,6,"dark"),box(-92,26,1,1,1,"dark"))
    m.add(box(-66,30.9,16,2.2,1.2,"grate",15.8),box(-50,56,10,8,4,"metal",17),box(-86,60,8,8,5,"metal",17))
    m.hide("locker",-46,64,180,0,"Locker behind the last turbine"); m.hide("vent",-68,62,180,17,"Air vent on the power house")
    # transformer yard, east bank
    m.add([p for x,z in((44,50),(68,50),(44,78),(68,78)) for p in at(x,z,0,0,[box(0,0,11,8,8,"metal"),box(0,0,13,3,6,"dark",1),*[cyl(a,0,1.6,4,"cargo",8) for a in(-3.5,0,3.5)]])],tower_legs(146,140,14,58,"metal",20,12,1.4),box(146,140,40,2,2,"metal",66),box(146,140,28,2,2,"metal",76),tower_legs(-104,132,14,58,"metal",0,12,1.4),box(-104,132,40,2,2,"metal",46),fence(30,38,30,92),fence(82,38,82,64),fence(30,94,64,94),barrier(56,64,0,2))
    m.hide("spot",56,78,0,0,"Between the transformers",(56,10,104)); m.hide("barrels",38,106,150,0,"Barrels at the yard fence")
    # river bridge, valley
    m.add(up(-23,112,0,23,112,0,12,"path"),[rock(x,z,s,r) for x,z,s,r in((-52,96,1.1,30),(-118,120,.9,-20),(44,136,1.2,10),(-34,142,1,60),(112,128,1,-40),(-108,104,.8,70))],[tree(x,z,h) for x,z,h in((-74,120,21),(-60,134,24),(-46,118,19),(-88,146,22),(-120,146,20),(60,148,23),(80,136,20),(104,150,22),(32,122,18),(-28,92,18))],box_truck(-72,104,20,"yellow"),container(62,112,30,"cargo"))
    m.hide("spot",-70,105,-70,2.8,"In the yellow truck"); m.hide("bush",-54,150,0,0,"Bush in the pines"); m.hide("rocks",54,126,200,0,"Rock den by the river"); m.hide("bush",96,132,0,0,"Bush on the east bank")
    m.add(box(-240,8,2,150,30,"clear",36,deco=False),box(241,0,2,150,30,"clear",36),box(0,161,480,2,60,"clear",-4))
    m.smokes=[(-66,0,36),(66,0,36),(0,112,0),(0,24,18),(-92,86,9),(96,96,9)]
    m.areas=[("Visitor hill",-204,-2),("Gate hill",204,-2),("Dam road",-66,-1),("Lake platform",0,-46),("Ledge",-30,24),("Power house",-66,70),("Transformer yard",56,38),("River valley",0,128)]
    m.routes=[("Main",[(-150,0,36),(0,0,36),(150,0,36)]),("Ledge",[(-141,60,27),(-117,48,18),(0,24,18),(120,42,18),(145,50,27)]),("Valley",[(-141,60,27),(-92,86,9),(-66,60,0),(0,112,0),(60,64,0),(96,96,9),(145,50,27)])]
    m.hero=((-40,190,330),(0,6,22),48); m.views=[("The dam from the river",(26,8,150),(-30,26,0),78),("On the road, looking east",(-58,43,7),(70,39,-3),75)]
    m.text=("The road is the fastest way, but the whole valley can shoot at it. Send one player along the ledge to clear the gates from below.","Spillway opens: water pushes anyone off the middle of the ledge for 8 s."); m.pick=(8,9,7,11,3,15)
    return m
def airport():
    m=Map("Airport","Wide concrete, broken up by aircraft, trucks and one ditch",(500,340))
    m.blue=(-222,96,0); m.red=(224,-104,0)
    m.add(slab(-250,-170,250,170,0,[(-150,62,150,76)],2,"apron"),box(0,69,300,14,1,"dirt",-8),ramp(-143,69,14,14,7,"dirt",-7,90),ramp(143,69,14,14,7,"dirt",-7,-90),ramp(6,69,14,8,7,"dirt",-7,0) if 0 else [])
    m.add([box(x,69,16,16,1,"concrete2",-1) for x in(-70,48)],[box(x,69,1.4,14,2.6,"concrete2",-3.6) for x in(-70,48)] if 0 else [])
    m.add([box(x,122,18,2.4,.1,"white",0,deco=True) for x in range(-225,240,36)],box(0,104,500,1.2,.1,"white",0,deco=True),box(0,141,500,1.2,.1,"white",0,deco=True),[box(-60+i*.1,a,1,60,.1,"yellow",0,deco=True) for i,a in((0,-70),)],box(40,20,300,1,.1,"yellow",0,deco=True))
    # terminal
    m.add(hall(-48,-146,150,34,20,0,0,"WDOD","glassw","roof",14),[box(x,-146,2,2,20,"white") for x in(-96,-48,0)],[box(x,-150,14,3,3,"seat") for x in(-108,-80,-30,8)],box(-60,-140,10,5,4,"wood"),box(-4,-140,10,5,4,"wood"),up(12,-154,0,-14,-154,10,7,"stairs",False),box(-38,-154,48,12,1.4,"stairs",8.6),box(-46,-148.3,64,.6,3,"glass",10) if 0 else box(-30,-148.3,32,.6,3,"glass",10),box(-75,-154,28,12,1.4,"stairs",8.6),box(-84,-138.5,10,19,1.4,"stairs",8.6))
    m.add([p for x in(-84,) for p in(box(x,-116,10,26,1.2,"light",9),box(x-4.8,-116,.6,26,7,"light",10.2),box(x,-116,10,26,.8,"light",17.2),*[box(x+4.8,-116-9+i*9,1.4,1.4,6,"light",10.2) for i in range(3)],box(x,-105,4,4,9,"dark"),box(x,-131,3,3,8.6,"dark"))])
    m.hide("spot",-84,-116,0,10.2,"In the passenger bridge",(-62,18,-98)); m.hide("locker",-30,-158,0,0,"Under the terminal balcony")
    # planes
    m.add(plane(-92,-56,82,"light",0,(1,1),92),plane(34,2,-18,"light2",0,(1,1),104),[p for p in plane(152,92,150,"cargo2",0,(0,0),46)] if 0 else [])
    m.add(at(150,98,155,0,[hc(0,0,34,8,"white",2.6),box(18.5,0,4,5,4.6,"glass",4),box(0,0,9,50,1,"white",9.4),box(-15,0,6,18,.8,"white",6.6),box(-16,0,7,1,9,"cargo",9),hc(5,12,7,3.4,"dark",6.6),hc(5,-12,7,3.4,"dark",6.6),box(3,5,1,1,3,"dark"),box(3,-5,1,1,3,"dark"),box(14,0,1,1,3,"dark")]))
    m.hide("spot",26,-1,-18,10,"In the cabin of the big plane",(60,20,34)); m.hide("spot",-94,-40,0,10,"In the cabin at the gate",(-62,18,-36)); m.hide("barrels",146,90,60,0,"Under the small plane")
    # control tower
    m.add(cyl(-168,-52,16,40,"white"),cyl(-168,-52,30,2,"concrete2",24),cyl(-168,-52,26,1.4,"concrete2",40),cyl(-168,-52,22,9,"glass",41.4),cyl(-168,-52,27,1.4,"roof",50.4),box(-168,-52,1,1,14,"dark",51.8),up(-190,-20,0,-190,-60,13,8,"stairs",False),box(-190,-65,8,10,1.4,"stairs",11.6),up(-186,-66,13,-168,-66,26,0.1) if 0 else [],ramp(-186,-84,8,30,13,"stairs",13,0) if 0 else [])
    m.add(box(-183,-72,24,8,1.4,"stairs",11.6),up(-170,-72,13,-150,-72,13,8,"stairs",False),box(-147,-70,8,12,1.4,"stairs",11.6),up(-147,-65,13,-147,-38,26,8,"stairs",False),box(-151,-34,16,9,1.4,"stairs",24.6),box(-158,-38,8,14,1.4,"stairs",24.6),[box(x,z,1.2,1.2,h,"dark") for x,z,h in((-190,-68,11.6),(-150,-74,11.6),(-146,-33,24.6))])
    m.hide("spot",-179,-60,90,0,"Under the tower stairs",(-196,9,-82))
    # hangar (red side)
    m.add(hall(186,-132,92,54,34,0,0,"XBOX","metal","roof"),box(150,-126,8,24,5,"wood"),crates(218,-146,10),box(196,-140,14,8,1.4,"yellow",9),box(190,-140,1,7,9,"yellow"),box(202,-140,1,7,9,"yellow"),fuel_truck(166,-88,20,"cargo"),barrier(206,-86,0,3))
    m.hide("crate",228,-120,-90,0,"Crate at the back of the hangar"); m.hide("spot",196,-140,0,0,"Under the work platform",(180,8,-116))
    # fire station (blue)
    m.add(hall(-224,130,44,30,16,0,0,"OWXB","cargo","roof"),box_truck(-196,74,-60,"cargo"),barrier(-188,112,60,2),container(-206,48,20,"yellow"))
    m.hide("spot",-196,75,-150,2.8,"In the fire truck")
    # apron objects
    m.add(fuel_truck(-34,-76,100),at(-46,-30,40,0,[box(8,0,8,6,5,"cargo2"),*[box(-3-i*9,0,7,5,1,"dark",1.2) for i in range(4)],*[box(-3-i*9,0,6,4.4,3.6,("wood","tarp","seat","wood")[i],2.2) for i in range(4)]]),container(96,-54,70,"cargo"),container(110,-46,70,"cargo2"),container(103,-50,66,"yellow",9),container(84,-24,10,"cargo2",0,True),barrier(-10,38,10,3),barrier(66,36,-30,2),crates(120,14,10),box_truck(4,-106,190,"light2"),at(104,40,30,0,[box(0,0,10,7,3,"yellow",1.4),ramp(-13,0,7,16,9.6,"yellow",0,-90)]),hc(-20,-44,9,5,"metal",0,30),fuel_truck(-128,28,-15,"yellow"),container(-60,38,-20,"cargo"),crates(-112,-8,50))
    m.hide("spot",82,-24,-80,0,"In the open cargo container"); m.hide("tarp",-22,-54,90,0,"Tarp by the spare engine"); m.hide("crate",128,-28,100,0,"Hollow crate in the cargo row")
    # ditch, fuel farm, runway side
    m.add(tank(-112,146,24,18,"white"),tank(-82,150,20,18,"white"),tank(-140,152,18,14,"white"),barrier(-104,126,0,4),pipes_over(-70,150,-36,150,10,2),hall(-22,150,20,16,11,0,0,"DWXB","yellow","roof",9),rock(60,154,.9,20),[bush(x,z) for x,z in((196,160),(20,160))],box(150,140,1,1,18,"dark"),hc(153,140,8,2.4,"cargo",16),at(70,118,25,0,[box(0,0,24,7,1,"dark",1.6),box(8,0,7,7,6,"yellow",2.6),hc(-4,0,14,5,"light",2.6)]),container(-30,112,-8,"cargo2"),crates(116,128,20),barrier(36,140,70,2),container(196,36,85,"cargo"),box_truck(206,-20,100,"light"),barrier(170,40,40,2))
    m.hide("bush",92,152,0,0,"Bush at the runway edge"); m.hide("barrels",-97,136,180,0,"Between the fuel tanks"); m.hide("pipes",-20,66,0,-7,"Pipes in the ditch"); m.hide("spot",48,69,90,-7,"Under the ditch bridge",(26,-1,69)); m.hide("spot",206,-22,-170,2.8,"In the white truck")
    m.add([lamp(x,z,30,r) for x,z,r in((-130,-100,0),(60,-100,0),(-40,52,0),(130,-10,180),(-200,20,0),(200,90,180))],fence(-250,-168,-126,-168),fence(30,-168,138,-168))
    m.add(box(-250,0,2,340,60,"clear"),box(250,0,2,340,60,"clear"),box(0,-170,500,2,60,"clear"),box(0,170,500,2,60,"clear"))
    m.smokes=[(-66,-10,0),(66,-28,0),(-70,90,0),(120,60,0),(-10,-92,0),(170,-40,0)]
    m.areas=[("Fire station",-206,112),("Tower",-190,-44),("Terminal",-48,-134),("Gate plane",-92,-20),("Big plane",34,16),("Cargo row",110,-70),("Hangar",186,-116),("Ditch",-104,69),("Runway",60,122),("Fuel farm",-110,132)]
    m.routes=[("Main",[(-160,20,0),(-66,-10,0),(66,-28,0),(170,-60,0)]),("Terminal",[(-196,0,0),(-140,-120,0),(-48,-136,0),(60,-120,0),(150,-70,0)]),("Ditch",[(-143,69,-4),(0,69,-7),(143,69,-4),(214,20,0)])]
    m.hero=((-120,200,350),(6,-6,2),50); m.views=[("Under the wing, looking at the cargo row",(0,7,48),(90,6,-50),75),("From the terminal floor",(-70,8,-136),(20,6,10),78)]
    m.text=("The plane in the middle is a shortcut with two doors: whoever is inside sees both sides, but a bullet through a window ends it. The ditch is slow and hidden.","A plane rolls along the runway every 50 s and blocks the south side."); m.pick=(3,1,10,14,5,15)
    return m
def rocket_base():
    m=Map("Rocket Base","A giant launch pad in the middle: go around it or under it",(500,360))
    m.blue=(-224,-30,0); m.red=(224,40,0)
    m.add(slab(-250,-180,250,180,0,(),2,"sand"),box(-105,-2,170,26,.3,"road"),box(0,120,500,16,.3,"road"),box(150,20,14,200,.3,"road") )
    # pad: raised, trench underneath from north to south
    m.add(box(-37,0,54,104,12,"concrete"),box(37,0,54,104,12,"concrete"),box(0,0,20.2,104,2,"concrete2",10),box(0,0,22,190,.4,"burnt"),ramp(-86,0,26,44,12,"road",0,-90),ramp(84,26,20,40,12,"road",0,90),ramp(36,-72,18,40,12,"road",0,180),ramp(-40,72,18,40,12,"road",0,0))
    m.hide("spot",0,8,180,.4,"In the flame trench under the pad",(0,7,-72)); m.hide("barrels",6,38,-90,.4,"Dark side of the trench")
    # rocket and tower
    m.add(cyl(4,-6,16,4,"dark",12),cyl(4,-6,17,64,"white",18),cyl(4,-6,17.4,4,"dark",36),cyl(4,-6,17.4,3,"cargo",60),cyl(4,-6,13,10,"white",82),cyl(4,-6,8.5,8,"white",92),cyl(4,-6,4,6,"cargo",100),[cyl(4+a,-6+b,7,46,"cargo",14) for a,b in((-11.5,0),(11.5,0))],[cyl(4+a,-6+b,3,5,"cargo",60) for a,b in((-11.5,0),(11.5,0))],[box(4+a*7,-6+b*7,2.4,2.4,6,"dark",12) for a in(-1,1) for b in(-1,1)])
    m.add(tower_legs(34,-24,20,104,"cargo",12,14,1.8),box(34,-24,6,6,104,"dark",12),box(20,-14,16,5,3,"yellow",74),box(20,-14,16,5,3,"yellow",44),box(34,-24,24,24,1.2,"dark",116),up(52,-46,12,52,-22,24,7,"stairs",False),box(48,-17,15,11,1.4,"stairs",22.6),box(36,-13,14,7,1.4,"stairs",22.6),box(55.5,-14,.8,8,8,"dark",12))
    m.add(barrier(-34,32,0,3,12),barrier(-46,-24,90,2,12),crates(-24,-40,20,12),container(46,26,60,"yellow",12),box(20,40,8,6,6,"metal",12),hc(-18,14,16,5,"metal",12,40),lamp(-60,-48,26,-30,12),lamp(60,48,26,150,12))
    m.hide("tarp",-54,42,150,12,"Tarp on the pad"); m.hide("vent",12,-46,0,12,"Vent by the launch tower"); m.hide("crate",-12,46,180,12,"Crate at the pad edge")
    # assembly building
    m.add(hall(-150,78,86,58,50,0,0,"OBWX","white","roof"),box(-150,48.6,20,.6,10,"cargo2",34),[box(x,92,5,5,34,"yellow") for x in(-178,-122)],box(-150,92,60,5,5,"yellow",34),hc(-152,82,44,13,"white",7),box(-168,82,3,14,8,"dark"),box(-136,82,3,14,8,"dark"),box(-129,82,3,10,10,"cargo",8),crates(-182,64,0),box(-116,64,10,8,6,"metal"),up(-186,100,0,-186,74,12,7,"stairs",False),box(-181,68,17,12,1.4,"stairs",10.6))
    m.add(box(-160,68,14,3,5,"wood"),barrier(-97,-101,10,2),barrier(-111,-112,80,2),crates(-82,-120,30))
    m.hide("spot",-152,84,0,0,"Under the spare rocket",(-150,9,58)); m.hide("locker",-112,100,180,0,"Locker in the assembly hall")
    # control bunker (blue side) and tanks
    m.add(hall(-206,-84,40,28,10,0,0,"BWDX","concrete","concrete2"),rock(-236,-60,1,30),box(-218,-88,12,4,3.4,"dark"),fuel_truck(-184,-16,-20),barrier(-194,10,80,3),container(-168,-46,60,"cargo2"),crates(-196,44,10))
    m.hide("locker",-192,-90,-90,0,"Locker in the control bunker")
    # fuel farm
    for x,z,c in((-96,-116,"white"),(-58,-128,"white"),(-92,-76,"light2")): m.add(ball(x,z,28,c,7),[box(x+a*9,z+b*9,1.6,1.6,16,"dark") for a in(-1,1) for b in(-1,1)])
    m.add(pipes_over(-46,-116,30,-70,15,3),barrier(-74,-100,40,2),hall(-120,-148,24,18,11,0,0,"XWDB","yellow","roof",9),hc(-28,-100,26,8,"rust",1,20),fence(-126,-168,-30,-168),fence(-128,-130,-128,-96),container(-14,-142,15,"cargo"),box_truck(18,-120,60,"cargo2"))
    m.hide("spot",-96,-116,45,0,"Under the fuel sphere",(-116,8,-94)); m.hide("pipes",-40,-90,20,0,"Pipe stack at the fuel farm"); m.hide("spot",16.5,-117,150,2.8,"In the blue truck")
    # radar hill
    m.add(cyl(150,-108,96,7,"grass2"),cyl(152,-112,66,7,"grass2",7),cyl(154,-114,30,5,"concrete2",14),cyl(154,-114,5,14,"metal",19),box(154,-114,3,26,16,"white",31,35),box(151,-112,4,10,4,"white",37,35),up(94,-52,0,117,-75,7,12,"path"),up(152,-61,7,152,-79.6,14,11,"path"),up(226,-104,0,197.4,-107,7,12,"path"),rock(174,-126,.9,40,14),rock(186,-88,.9,10,7),tree(110,-112,18,7),tree(148,-150,18,7),hall(176,-104,18,14,10,30,7,"DWWX","concrete","roof",8) if 0 else [])
    m.hide("rocks",120,-137,-45,7,"Rock den on radar hill"); m.hide("bush",112,-94,0,7,"Bush on the slope")
    # crew building and supply yard (red)
    m.add(hall(214,84,44,30,13,0,0,"DWXW","cargo2","roof"),barrier(196,30,90,3),container(188,62,0,"yellow"),fuel_truck(200,-8,75,"cargo"),crates(206,-40,30),container(120,64,20,"cargo",0,True),container(116,82,14,"cargo2"),container(118,73,20,"light2",9.1),box_truck(92,104,-10,"yellow"),hc(98,-34,22,9,"white",1,70),barrier(120,-20,20,3),barrier(108,34,100,2),tower_legs(70,146,16,40,"metal",0,13,1.4),cyl(70,146,26,16,"white",40),cyl(70,146,18,5,"white",56),container(150,146,-15,"cargo"),rock(200,150,1.1,10),rock(110,152,.9,50),rock(-60,152,1,20),rock(-20,150,.8,70),rock(-226,150,1.2,0),box(20,150,10,8,6,"wood"),barrier(-6,96,20,3),container(-70,130,10,"yellow"),fuel_truck(34,102,5))
    m.hide("spot",118,65,110,0,"In the open container"); m.hide("spot",89.5,104.5,-100,2.8,"In the yellow truck"); m.hide("rocks",-42,152,200,0,"Rock den by the south road"); m.hide("bush",176,150,0,0,"Bush in the corner"); m.hide("tarp",184,84,-90,0,"Tarp at the crew building")
    m.add(box(-250,0,2,360,70,"clear"),box(250,0,2,360,70,"clear"),box(0,-180,500,2,70,"clear"),box(0,180,500,2,70,"clear"))
    m.smokes=[(-86,0,6),(84,26,6),(0,-72,.4),(0,74,.4),(-20,120,0),(80,-76,0)]
    m.areas=[("Bunker",-206,-62),("Assembly hall",-150,42),("Launch pad",-34,2),("Flame trench",0,70),("Fuel farm",-78,-98),("Radar hill",152,-78),("Supply yard",112,46),("Crew house",214,62),("South road",-20,120)]
    m.routes=[("Over the pad",[(-120,0,0),(-86,0,6),(-40,0,12),(20,24,12),(84,26,6),(140,30,0)]),("Fuel farm",[(-160,-70,0),(-76,-96,0),(0,-100,0),(122,-90,7) if 0 else (92,-70,0),(170,-20,0)]),("South and under",[(-206,30,0),(-100,120,0),(0,80,.4),(0,0,.4),(0,-70,.4),(80,-60,0),(160,-10,0)])]
    m.hero=((-150,170,340),(0,14,0),50); m.views=[("At the foot of the rocket",(-30,18,22),(8,42,-14),88),("The trench below the pad",(-3,6,-62),(1,5,40),75)]
    m.text=("The pad is the shortest way and the most exposed. The trench below it is dark and safe until somebody flies a bullet through it.","Engine test: smoke rolls out of the trench and covers the pad for 12 s."); m.pick=(1,3,9,10,4,16)
    return m
def rail_yard():
    m=Map("Rail Yard","Rows of trains make lanes, one bridge sees them all",(520,320))
    m.blue=(-236,20,0); m.red=(236,-22,0)
    m.add(slab(-260,-160,260,160,0,[(-120,96,120,110)],2,"gravel"),box(0,103,240,14,1,"road",-9),ramp(-108,103,14,24,8,"road",-8,90),ramp(108,103,14,24,8,"road",-8,-90),[box(x,103,18,18,1,"concrete",-1) for x in(-40,44)])
    TR=(-78,-54,-30,-6,18,42,66)
    for z in TR: m.add([box(0,z+s*2.6,430,.5,.5,"metal",0,deco=True) for s in(-1,1)],[box(x,z,2,8,.15,"tie",0,deco=True) for x in range(-212,214,9)])
    m.add(wagon(-150,-78),wagon(-99,-78),loco(-52,-78,0,"cargo2"),tanker(40,-78),tanker(83,-78),flat(140,-78),
          hopper(-140,-54,180),tanker(-94,-54,0,"yellow"),wagon(20,-54,0,"cargo"),wagon(71,-54,0,"cargo"),hopper(166,-54),
          flat(-66,-30),tanker(-20,-30),wagon(120,-30),loco(172,-30,180,"cargo"),
          # -6 is the live line, kept free
          wagon(-150,18,0,"cargo2"),wagon(-99,18,0,"cargo2"),hopper(-20,18),tanker(34,18,0,"cargo"),hopper(140,18,180),
          tanker(-132,42),hopper(-84,42,180),flat(10,42),wagon(92,42),wagon(143,42),
          loco(-154,66,0,"yellow"),flat(-104,66,180),tanker(-30,66,0,"light2"),wagon(36,66,0,"train"),tanker(120,66))
    m.hide("spot",-99,-78,90,2.2,"In the green train",(-112,8,-60)); m.hide("spot",-140,-53,-90,2.1,"In the open wagon"); m.hide("spot",46,-55,0,2.2,"Between seats in the red train",(33,9,-36)) if 0 else m.hide("spot",20,-54,0,2.2,"In the red train",(8,8,-36)); m.hide("spot",-22,18,90,2.1,"In the wagon under the bridge"); m.hide("spot",92,42,180,2.2,"In the last train",(104,8,24)); m.hide("spot",-84,43,-90,2.1,"In the rusty wagon"); m.hide("spot",140,19,-90,2.1,"In the eastern wagon")
    # footbridge
    m.add(box(-44,-6,11,186,1.6,"grate",16.4),[box(-44+s*5.2,-6,.5,186,.5,"rail",20.8) for s in(-1,1)],[box(-44+s*5.2,z,.5,.5,2.8,"rail",18) for s in(-1,1) for z in range(-96,90,12)],[box(-44+s*4,z,1.6,1.6,16.4,"dark") for s in(-1,1) for z in(-90,-42,6,54,82)],up(-44,130,0,-44,87,18,9,"stairs",False),up(-44,-142,0,-44,-99,18,9,"stairs",False),box(-44,-54,9,1.4,3.4,"light",18) if 0 else [])
    m.add(barrier(-46.5,-34,0,1,18),barrier(-41.5,28,0,1,18))
    # north: station
    m.add(box(60,-118,150,26,2,"concrete",0),box(60,-116,150,16,1.2,"roof",15),[box(x,-116,1.6,1.6,13,"dark",2) for x in(-8,26,60,94,128)],[box(x,-116,10,3,2.6,"seat",2) for x in(8,44,78,112)],hall(70,-143,70,24,17,0,0,"XBDB","brick","roof",12),box(70,-143,16,14,8,"brick",18),box(70,-135.6,6,.6,6,"white",19),box(54,-146,10,5,4,"wood"),box_truck(-94,-120,15,"light"),crates(-120,-108,30),container(-150,-116,0,"cargo2"),lamp(-70,-100,26),lamp(150,-100,26,180))
    m.hide("locker",96,-148,-90,0,"Locker in the ticket hall"); m.hide("tarp",124,-112,180,2,"Tarp on the platform"); m.hide("spot",-91.5,-120.5,-75,2.8,"In the mail truck")
    # signal tower
    m.add(box(196,-100,14,14,16,"brick"),box(196,-100,34,32,1.4,"stairs",16),hall(196,-100,18,16,10,0,17.4,"WWDW","white","roof",7),up(172,-62,0,172,-86,9,8,"stairs",False),box(172,-91,8,10,1.4,"stairs",7.6),up(172,-95.5,9,172,-116,17.4,8,"stairs",False),box(180,-120,24,8,1.4,"stairs",16),[box(x,z,1.2,1.2,h,"dark") for x,z,h in((169,-94,7.6),(170,-122,16))])
    m.hide("locker",193,-104,0,17.4,"Locker in the signal tower")
    # engine shed (blue)
    m.add(hall(-226,-34,44,40,20,0,0,"BOWX","brick","roof"),loco(-228,-34,0,"train"),crates(-240,-20,0),barrier(-204,8,80,3),container(-206,52,90,"cargo"),container(-214,20,90,"cargo2"),tank(-232,84,22,20,"light"),tank(-206,90,16,16,"light"),cyl(-170,118,44,.4,"concrete2"),box(-170,118,44,8,1.4,"metal",.4,20),loco(-170,118,20,"cargo2",1.8),hall(-226,130,34,30,15,0,0,"WOXB","brick","roof"))
    m.hide("crate",-212,-47,-90,0,"In the engine shed"); m.hide("barrels",-218,96,150,0,"Between the oil tanks"); m.hide("crate",-234,136,90,0,"Crate in the workshop")
    # freight yard with portal crane (red)
    m.add([box(x,z,4,4,44,"yellow") for x in(150,226) for z in(76,116)],box(188,76,82,4,5,"yellow",44),box(188,116,82,4,5,"yellow",44),box(176,96,8,46,4,"dark",49),box(176,96,8,8,4,"dark",40),box(176,96,.5,.5,16,"dark",24),container(176,96,0,"cargo",15),container(164,124,0,"cargo2"),container(190,126,0,"yellow"),container(164,124,3,"light2",9.1),container(208,96,90,"cargo",0,True),container(222,60,0,"cargo2"),container(160,92,90,"yellow"),box_truck(196,44,170,"cargo"),barrier(208,-4,80,3),container(214,-16,90,"yellow"),hall(232,-60,36,34,14,0,0,"WXWD","metal","roof"),crates(224,16,20),fuel_truck(190,-44,20))
    m.hide("spot",208,96,180,0,"In the open container",(196,12,122)); m.hide("spot",199.5,43.5,80,2.8,"In the red truck"); m.hide("crate",240,-66,-90,0,"Crate in the warehouse")
    # underpass side
    m.add([cyl(x,107,3,4.5,"concrete",-8) for x in(-70,0,74)],crates(-14,100,10,-8),box(60,98.5,8,4,5,"metal",-8),container(20,134,8,"cargo"),box_truck(70,130,-8,"yellow"),[tree(x,z,h) for x,z,h in((-100,140,21),(-84,148,19),(-116,150,23),(0,152,20),(110,144,21),(124,152,18))],rock(-66,146,.9,30),lamp(-90,86,26),lamp(100,86,26,180),barrier(-10,86,5,3))
    m.hide("pipes",24,100,0,-8,"Pipes in the underpass"); m.hide("bush",-128,138,0,0,"Bush by the south fence"); m.hide("bush",96,152,0,0,"Bush behind the truck")
    m.add(fence(-258,-158,20,-158),fence(120,-158,258,-158),fence(-258,158,258,158),box(-260,0,2,320,60,"clear"),box(260,0,2,320,60,"clear"),box(0,-160,520,2,60,"clear"),box(0,160,520,2,60,"clear"))
    m.smokes=[(-44,-6,18),(60,-6,0),(-120,-6,0),(110,82,0),(-10,-98,0),(180,-6,0)]
    m.areas=[("Engine shed",-222,-60),("Turntable",-170,140),("Footbridge",-44,-20),("Live line",80,-6),("Station",60,-92),("Signal tower",204,-124),("Freight yard",186,108),("Underpass",0,103),("Warehouse",232,-60)]
    m.routes=[("Live line",[(-150,-6,0),(0,-6,0),(150,-6,0)]),("Bridge and station",[(-180,-66,0),(-120,-96,0),(-44,-120,8),(-44,-90,18),(-44,-130,5),(20,-100,0),(110,-98,0),(214,-70,0) if 0 else (150,-90,0)]),("Underpass",[(-190,30,0),(-150,92,0),(-108,103,-4),(0,103,-8),(108,103,-4),(150,60,0)])]
    m.hero=((-150,170,330),(0,-4,0),52); m.views=[("On the footbridge",(-44,23.4,70),(-20,6,-60),80),("Between two rows of trains",(-172,6,-6),(0,8,-6),72)]
    m.text=("The bridge sees every lane, so both teams want it, but nothing covers you up there. Down between the trains you only see your own lane.","An express runs down the live line every 40 s. Wait, or get cut off from your team."); m.pick=(1,4,3,8,2,16)
    return m
MAPS=[oil_rig,hydro_dam,airport,rocket_base,rail_yard]
