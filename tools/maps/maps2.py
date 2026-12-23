from kit import *
from props2 import *
from props3 import put, GOODS
import props, kit, props3
kit.hide=hide
CUR=['']
def crates(x,z,r=0,y=0):
    """goods that fit the place: drums, cable reels, boxes on pallets, cases or wooden crates"""
    g=GOODS[CUR[0]]; n=g[int(abs(x*7+z*13+y))%len(g)]; return hull(K._crates0(x,z,r,y))+[mod(n,x,z,r,y)]
K._crates0=props._c
_Map=Map
def Map(name,*a,**k): CUR[0]=name; return _Map(name,*a,**k)
tree=trees
def oil_rig():
    m=Map("Oil Rig","Decks over the open sea, few bridges, one lower deck to sneak through",(460,300),fall=-34,sea=-38)
    m.blue=(-196,34,0); m.red=(200,-2,12)
    def deck(x0,z0,x1,z1,y,holes=()):
        o=slab(x0,z0,x1,z1,y,holes,2.4,"deck"); o+=[cyl(x,z,9,44.6+y,"leg",-46) for x in(x0+9,x1-9) for z in(z0+9,z1-9)]; W,D=x1-x0,z1-z0; return o+[mod(reg(f"Deck{W}x{D}",m_(deckframe(W,D))),(x0+x1)/2,(z0+z1)/2,0,y)]
    m.add(deck(-216,-14,-130,84,0),deck(-106,10,-34,104,0),deck(-60,-116,52,-24,6),deck(4,16,96,108,0),deck(90,-124,154,-50,6),cyl(178,0,92,2.4,"deck",9.6),cyl(178,0,22,55,"leg",-46),cyl(178,0,60,.12,"yellow",12,deco=True),cyl(178,0,52,.16,"deck",12,deco=True),mod("Helideck",178,0,0,12),[box(178+a,b,w,d,.12,"white",12.1,deco=True) for a,b,w,d in((-7,0,3,20),(7,0,3,20),(0,0,14,3))])
    m.add(slab(-80,-20,110,10,-14,(),1.6,"grate"),[cyl(x,-5,5,34,"leg",-49) for x in(-60,0,60,104)])
    m.water=[(0,0,2000,2000,-39,8)]
    m.add(up(-130,38,0,-106,38,0,12,"grate"),up(-34,78,0,4,78,0,11,"grate"),up(-48,10,0,-48,-25,6,11,"grate"),up(26,16,0,26,-25,6,10,"grate"),up(52,-88,6,90,-88,6,11,"grate"),up(95,34,0,140,26.2,12,11,"grate"),up(141,-50.5,6,148.6,-35.6,12,10,"grate"),up(-79,-6,-14,-131,-6,0,11,"grate"),up(104,9,-14,104,58,0,9,"grate"),box(100,63,17,12,1.4,"grate",-1.4))
    # supply deck (blue)
    m.add(container(-160,35,90,"cargo"),container(-160,65,90,"cargo2"),container(-186,72,0,"yellow"),container(-186,72,0,"cargo",9.1),container(-172,-6,0,"cargo2",0,True),crane(-206,2,58,96,-28),crates(-142,14,20),barrier(-138,56,90,2),kit.ladder_at(-186,72,23.4,8.4,0,0,18.2,"S",-6),kit.ladder_at(-160,35,23.4,8.4,90,0,9.1,"W"),box(-214,34,1,84,3.2,"rail"),box(-173,83,82,1,3.2,"rail"),lamp(-134,80,24,180),box(-196,8,10,7,4,"wood"))
    m.hide("tarp",-205,58,90,0,"Under the tarp by the crane"); m.hide("spot",-174,-6,90,0,"Inside the open container"); m.hide("barrels",-140,-6,-60,0,"Barrels at the lower ramp")
    # living deck
    m.add(hall(-72,74,42,34,12,0,0,"WDWD","white","roof"),up(-56,51,0,-84,51,13,8,"stairs"),landing(-94,46.5,-84,55.9,13,[(-94,46.5,-94,55.9),(-94,46.5,-84,46.5)],[(-92.6,48),(-92.6,54.4)]),box(-72,57,1,1,8,"dark",13),box(-72,57,12,.6,6,"light",18),box(-58,86,10,8,5,"metal",13),box(-86,86,8,8,4,"metal",13),container(-60,30,0,"yellow"),hull(hc(-44,50,12,6,"cargo",1.5,90),box(-44,50,3,13,1.5,"dark")),mod("Lifeboat",-44,50,90),hull(cyl(-54,62,4.4,6,"white",13)),mod("Dome",-54,62,0,13),box(-84,30,10,2,3.4,"concrete"),box(-105.5,82,1,40,3.2,"rail"),box(-70,103.5,72,1,3.2,"rail"),lamp(-38,98,24,180),box(-66,70,9,4,3,"wood"),box(-80,78,4,9,6.4,"seat"))
    m.hide("vent",-70,80,200,13,"Air vent on the roof"); m.hide("loft",-56,80,-90,0,"Under the loft bed in the crew room"); m.hide("pipes",-96,14,0,0,"Pipe stack by the stairs")
    # drill deck
    m.add(hull([box(-6+a*12.6,-72+b*12.6,2.6,2.6,12,"cargo",6) for a in(-1,1) for b in(-1,1)],[box(-6+a*10.6,-72+b*10.6,2.6,2.6,20,"cargo",18) for a in(-1,1) for b in(-1,1)],box(-6,-72,2.4,2.4,70,"dark",6),cyl(-6,-72,9,4,"yellow",6),box(-12,-64,7,4.6,4.4,"dark",6)),mod("Derrick",-6,-72,0,6),[hc(-42,-98+i*3.2,30,2.6,"rust" if i%2 else "metal",6+(i%2)*.1) for i in range(5)],[hc(-42,-96.4+i*3.2,30,2.6,"metal",8.6) for i in range(4)],tank(34,-103,16,16,"light",6,90),tank(34,-81,16,16,"light",6,90),hall(-38,-52,22,18,11,0,6,"WDWD","yellow","roof",9),kit.ladder_at(-38,-52,24,20,0,6,18,"N",9),container(22,-46,90,"cargo2",6),crates(-14,-40,30,6),barrier(4,-52,0,2,6),box(-59.5,-72,1,86,3.2,"rail",6),box(-4,-115.5,110,1,3.2,"rail",6),lamp(48,-112,24,180,6),box(4,-106,8,8,6,"metal",6))
    m.hide("barrels",19,-92,60,6,"Behind the mud tanks"); m.hide("crate",-54,-34,180,6,"Hollow crate at the ramp"); m.hide("pipes",-20,-104,180,6,"Pipe rack")
    # process deck
    m.add(tank(24,94,20,26,"light",0,180),tank(50,94,20,26,"light",0,180),tank(76,94,18,20,"light",0,90),hull(hc(34,34,30,8,"metal",2),box(26,34,2,8,2.4,"dark"),box(42,34,2,8,2.4,"dark")),mod("Vessel30x8",34,34,0,0,"#c9d3dc"),hull(hc(34,48,30,8,"metal",2),box(26,48,2,8,2.4,"dark"),box(42,48,2,8,2.4,"dark")),mod("Vessel30x8",34,48,0,0,"#e0a93a"),pipes_over(10,64,90,64,14,3),hall(76,36,26,22,11,0,0,"DWWB","yellow","roof",10),kit.ladder_at(76,36,28,24,0,0,12,"W",8),crates(87,75.4,90),crates(11,54,90),barrier(51,56,0,2),box(50,107.5,92,1,3.2,"rail"),crane(8,30,40,52,150),lamp(92,104,24,180))
    m.hide("spot",34,41,0,0,"Between the separators",(34,9,66)); m.hide("tarp",62,79.5,180,0,"Tarp between the tanks"); m.hide("rack",83.4,40,180,0,"Between the shelves in the pump house")
    # flare deck
    m.add(hull(K.tower_legs(138,-108,12,26,"metal",6,12,1.3),box(138,-108,3,3,98,"rust",6)),mod("Flare",138,-108,0,6),fx("flare",138,108,-108,2.4),light(138,112,-108,"#ff9a4a",60,3),hull(hc(112,-74,26,9,"light",8),box(112,-74,16,7,2,"dark",6),hc(112,-112,20,7,"rust",8),box(112,-112,12,5,2,"dark",6)),mod("Vessel26x9",112,-74,0,6,"#e9edf2"),mod("Vessel20x7",112,-112,0,6,"#b5673f"),container(146,-72,90,"cargo2",6),crates(98,-98,40,6),box(153.5,-87,1,72,3.2,"rail",6),box(122,-123.5,62,1,3.2,"rail",6))
    m.hide("barrels",126,-92,30,6,"Barrels under the flare"); m.hide("crate",96,-114,0,6,"Crate behind the compressor")
    # helideck (red)
    m.add(heli(178,0,25,12),[f(178+R*math.cos(math.radians(a)),R*math.sin(math.radians(a)),90-a,c,12) for f,a,R,c in((container,-62,36.5,"yellow"),(container,184,36.5,"cargo2"),(container,92,36.5,"cargo"),(fuel_truck,45,36,"light"))],lamp(222.6,4,20,180,12),crates(178+36*math.cos(1.66),-36*math.sin(1.66),0,12))
    m.add(kit.ladder_at(178+36.5*math.cos(math.radians(92)),36.5*math.sin(math.radians(92)),23.4,8.4,-2,12,21.1,"N",6))
    m.hide("tarp",178+36*math.cos(-.42),36*math.sin(-.42),-90+24,12,"Tarp by the helipad")
    # lower pipe deck
    m.add([hc(15 if z<0 else 6,z,186 if z<0 else 166,3,c,y,0) for z,c,y in((-16,"rust",-13),(-16,"yellow",-9.6),(8,"metal",-13))],[cyl(x,2,5,8,"metal",-14) for x in(-32,18,68)],box(52,1,3,7,9,"dark",-14),box(-8,2,3,8,9,"dark",-14),[box(x,-19.5,1,1,3,"rail",-14) for x in range(-78,110,12)],box(15,-19.5,190,.5,.5,"rail",-11))
    m.hide("barrels",-62,-1,180,-14,"Dark corner of the pipe deck"); m.hide("pipes",38,0,180,-14,"Between the pipes"); m.hide("crate",86,1,180,-14,"Crate under the process deck")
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
    m.add(box(-200,120,80,80,38,g,-4),box(202,112,76,96,38,g,-4),box(-136,136,48,48,20,g,-4),box(140,134,48,52,20,g,-4))
    m.add([tree(x,z,h,34) for x,z,h in((-226,96,26),(-206,140,30),(-184,150,24),(-232,146,28),(-180,104,22),(186,84,24),(222,100,29),(206,142,26),(230,150,30),(182,150,22))],[tree(x,z,h,16) for x,z,h in((-150,150,22),(-122,146,20),(-140,122,24),(126,150,22),(152,146,25),(146,120,20))],rock(-204,112,1.2,20,34),rock(204,118,1.3,60,34),rock(-124,128,.9,10,16),rock(130,128,.9,80,16))
    m.add([mod(f"Cliff{w}x{d}",x,z,0,-4) for x,z,w,d in((-200,8,80,144),(202,0,76,128),(-136,76,48,72),(140,70,48,76),(-200,120,80,80),(202,112,76,96),(-136,136,48,48),(140,134,48,52))])
    m.water=[(0,-372,1400,720,26,12)]
    # dam: thick wall, road on top
    m.add(box(0,0,326,24,40,"concrete",-4),box(0,17,300,2,34,"concrete",-2),[box(x,15.5,6,9,34,"concrete2",-2) for x in(-150,-104,-62,-30,30,62,104,150)])
    m.add([box(a,-11.4,l,1.2,3.4,"concrete2",36) for a,l in((-128,60),(-68,44),(69,49.6),(130,56))],[box(a,11.4,l,1.2,3.4,"concrete2",36) for a,l in((-132,54),(-71,49.6),(-17,11.6),(17,11.6),(75,58),(136,46))])
    m.add([hull(at(x,0,0,36,[box(0,-9.6,16,3,16,"concrete2"),box(0,9.6,16,3,16,"concrete2"),box(0,0,18,22,5,"yellow",16),box(0,-6,10,6,5,"metal",21)]))+[mod("GateHouse",x,0,0,36),light(x,50,0,"#ffe2b0",22,1)] for x in(-34,0,34)])
    m.add(box_truck(-96,-3,180,"light",36),barrier(-126,3,90,2,36),fuel_truck(92,4,0,"cargo",36),barrier(122,-3,90,2,36),crates(56,4,10,36),lamp(-150,-9,22,0,36),lamp(150,-9,22,180,36),lamp(-52,-9,22,0,36),lamp(52,-9,22,180,36))
    m.hide("spot",-94,-3,-90,38.8,"In the truck on the dam road"); m.hide("barrels",71,5,180,36,"Barrels by the fuel truck")
    # intake platform on the lake
    m.add(box(0,-58,56,34,3,"concrete",33),[cyl(x,-58,9,40,"concrete2",-7) for x in(-18,18)],up(-18,-11,36,-18,-42,36,9,"path"),up(18,-11,36,18,-42,36,9,"path"),hall(0,-62,24,18,12,0,36,"WDWD","white","roof",8),kit.ladder_at(0,-62,26,20,0,36,49,"S",8),crane(-22,-69,24,26,60,36),box(0,-74.5,56,1,3.4,"concrete2",36))
    m.hide("power",6,-65,-90,36,"Between the switch cabinets"); m.hide("tarp",23,-66,-90,36,"Tarp on the lake platform")
    # plateaus
    m.add(hall(-208,38,36,26,13,0,36,"DWWB","white","roof"),kit.ladder_at(-208,38,38,28,0,36,50,"W",8),container(-184,-22,90,"cargo2",36),kit.ladder_at(-184,-22,23.4,8.4,90,36,45.1,"W"),rock(-228,-44,1,20,36),tree(-226,62,22,36),tree(-176,66,20,36),tree(-232,16,24,36),barrier(-180,12,90,2,36),box(-196,16,12,6,4,"wood",36),fence(-238,-62,-166,-62,36),
          hall(214,-38,34,26,13,0,36,"WWDB","cargo2","roof"),kit.ladder_at(214,-38,36,28,0,36,50,"W",-9),container(186,26,90,"yellow",36),rock(230,40,1.1,-30,36),tree(232,-8,22,36),tree(190,54,21,36),barrier(182,-14,90,2,36),crates(200,24,30,36),tree(178,-56,20,36))
    m.hide("bush",-222,-24,0,36,"Bush behind the visitor centre"); m.hide("rocks",226,22,180,36,"Rocks at the gate house")
    # terraces and ramps
    m.add(up(-122,60,18,-160,60,36,12),ramp(-92,86,12,40,18,"path",0,90),ramp(96,96,12,40,18,"path",0,-90),up(126,50,18,164,50,36,12))
    # ledge half way up the wall
    m.add(box(-66,24.5,104,11,2,"concrete2",16),box(66,27.5,104,17,2,"concrete2",16),box(0,24.5,30,11,2,"grate",16),box(-117,33,14,16,2,"concrete2",16),box(117,31,14,14,2,"concrete2",16),[box(x,29.7,.5,.5,3,"rail",18) for x in range(-108,14,12) if not -76<x<-56],box(-93,29.7,34,.5,.5,"rail",20.6),box(-38,29.7,34,.5,.5,"rail",20.6),box(66,35.7,100,.5,.5,"rail",20.6),[box(x,35.7,.5,.5,3,"rail",18) for x in range(20,116,12)],box(-72,21,3,4,8,"metal",18),box(-40,27,3,4,6,"metal",18),box(44,21,3,4,8,"metal",18),box(84,27,3,4,6,"metal",18))
    m.hide("vent",-84,24.4,-90,18,"Vent box on the ledge"); m.hide("crate",95,25,-90,18,"Crate on the ledge")
    # spillway
    m.add(ramp(0,46,34,32,12,"concrete",-4,0),box(-18.5,46,3,34,17,"concrete2",-4),box(18.5,46,3,34,17,"concrete2",-4),[])
    # power house, west bank
    m.add(hall(-66,52,72,38,15,0,0,"XOWO","glassw",None),box(-66,52,74,40,1.2,"roof",15.8),[hull(cyl(x,48,13,5,"cargo2"),cyl(x,48,8,9,"yellow",0))+[mod("Turbine",x,48,0,0,"#2f7fc8")] for x in(-84,-58,-36)],box(-66,64,8,4,4,"metal"),box(-74,42,3,8,6,"dark"),box(-92,26,1,1,1,"dark"))
    m.add(box(-66,30.9,16,2.2,1.2,"grate",15.8),kit.ladder_at(-66,52,74,40,0,0,17,"S",31),box(-50,56,10,8,4,"metal",17),box(-86,60,8,8,5,"metal",17))
    m.hide("power",-46,64,180,0,"Switch cabinets behind the last turbine"); m.hide("vent",-68,62,180,17,"Air vent on the power house")
    # transformer yard, east bank
    m.add([hull(at(x,z,0,0,[box(0,0,11,8,8,"metal"),box(0,0,13,3,6,"dark",1),*[cyl(a,0,1.6,4,"cargo",8) for a in(-3.5,0,3.5)]]))+[mod("Transformer",x,z)] for x,z in((44,50),(68,50),(44,78),(68,78))],[hull(K.tower_legs(x,z,13,26,"metal",y,12,1.4))+[mod("Pylon",x,z,20,y)] for x,z,y in((150,142,20),(-98,134,0))],fence(30,38,30,92),fence(82,38,82,64),fence(30,94,64,94),barrier(56,64,0,2))
    m.hide("spot",56,78,0,0,"Between the transformers",(56,10,104)); m.hide("barrels",38,106,150,0,"Barrels at the yard fence")
    # river bridge, valley
    m.add(up(-23,112,0,23,112,0,12,"path"),[rock(x,z,s,r) for x,z,s,r in((-44,101,.9,30),(33,139,.9,10),(-34,142,1,60),(103,121,.9,-40),(-103,103,.6,70))],[tree(x,z,h) for x,z,h in((-74,120,21),(-60,134,24),(-46,118,19),(-78,148,22),(60,148,23),(80,136,20),(104,150,22),(32,122,18),(-28,92,18))],box_truck(-72,104,20,"yellow"),container(68,111.5,0,"cargo"),kit.ladder_at(68,111.5,23.4,8.4,0,0,9.1,"S",6))
    m.hide("spot",-70,105,-70,2.8,"In the yellow truck"); m.hide("bush",-54,150,0,0,"Bush in the pines"); m.hide("rocks",54,126,200,0,"Rock den by the river"); m.hide("bush",94,136,0,0,"Bush on the east bank")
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
    m.add(slab(-250,-170,250,170,0,[(-150,62,150,76)],2,"apron"),box(0,69,300,14,1,"dirt",-8),[box(0,69+q*8,302,2,6,"concrete2",-8) for q in(-1,1)],[box(q*151,69,2,14,6,"concrete2",-8) for q in(-1,1)],ramp(-143,69,14,14,7,"dirt",-7,90),ramp(143,69,14,14,7,"dirt",-7,-90),ramp(6,69,14,8,7,"dirt",-7,0) if 0 else [])
    m.add([box(x,69,16,16,1,"concrete2",-1) for x in(-70,48)],[box(x,69,1.4,14,2.6,"concrete2",-3.6) for x in(-70,48)] if 0 else [])
    m.add([box(x,122,18,2.4,.1,"white",0,deco=True) for x in range(-225,240,36)],box(0,104,500,1.2,.1,"white",0,deco=True),box(0,141,500,1.2,.1,"white",0,deco=True),[box(-60+i*.1,a,1,60,.1,"yellow",0,deco=True) for i,a in((0,-70),)],box(40,20,300,1,.1,"yellow",0,deco=True))
    # terminal
    m.add(hall(-48,-146,150,34,20,0,0,"WDOD","glassw","roof",14),kit.ladder_at(-48,-146,152,36,0,0,21,"E",-12),[box(x,-146,2,2,20,"white") for x in(-96,-48,0)],[box(x,-150,14,3,3,"seat") for x in(-108,-80,-30,8)],box(-60,-140,10,5,4,"wood"),box(-4,-140,10,5,4,"wood"),up(12,-154,0,-14,-154,10,7,"stairs",False),landing(-62,-160,-14,-148,10,[(-46,-148,-14,-148),(-62,-160,-14,-160)],[(-15.4,-149.2),(-38,-149.2)]),landing(-89,-160,-62,-148,10,[(-79,-148,-62,-148),(-89,-160,-62,-160),(-89,-160,-89,-148)],[(-64,-149.2)]),landing(-89,-148,-79,-128.4,10.14,[(-89,-148,-89,-128.4),(-79,-148,-79,-128.4)],[(-88,-138),(-80,-138)]))
    # the bridge runs beside the plane and turns to its left front door
    m.add(hull(at(-84,-108.3,0,0,[box(0,0,10.4,40.2,1.2,"light",9),box(0,0,10.8,40.4,1,"light",17.2),box(-4.9,0,.6,40,7,"light",10.2),*[box(4.9,(a+b)/2,.6,b-a,h,"light",y) for a,b in((-20,11),(18,20)) for h,y in((2.6,10.2),(1.8,15.4))],*[box(4.9,z,.6,1.2,2.6,"light",12.8) for z in(-11.6,-4,3.6,10.4,18.6)],box(0,19.7,9.2,.6,2.6,"light",10.2),box(0,19.7,9.2,.6,1.8,"light",15.4),box(7,14.5,3.8,8.4,1.2,"dark",9),box(7,14.5,3.8,8.8,.9,"dark",17.2),box(7,10.6,3.6,.6,7,"dark",10.2),box(7,18.4,3.6,.6,7,"dark",10.2),box(0,12,4,4,9,"dark"),box(0,-12,3,3,9,"dark")])),mod("JetBridge",-84,-108.3),light(-84,16,-109,"#fff0d0",26,.8))
    m.hide("spot",-84,-104,0,10.2,"In the passenger bridge",(-62,18,-98)); m.hide("vend",-30,-157.6,0,0,"Snack machines under the balcony")
    # planes
    m.add([p for p in plane(-69.2,-67.8,90,"light",0,(1,1),92) if not(p.get("m")=="AirStair" and p["x"]<-69.2) and not(p["s"]=="ramp" and p["x"]<-69.2)],plane(34,2,-18,"light2",0,(1,1),104),[p for p in plane(152,92,150,"cargo2",0,(0,0),46)] if 0 else [])
    m.add(hull(at(150,98,155,0,[hc(0,0,34,8,"white",2.6),box(18.5,0,4,5,4.6,"glass",4),box(0,0,9,50,1,"white",9.4),box(-15,0,6,18,.8,"white",6.6),box(-16,0,7,1,9,"cargo",9),hc(5,12,7,3.4,"dark",6.6),hc(5,-12,7,3.4,"dark",6.6),box(3,5,1,1,3,"dark"),box(3,-5,1,1,3,"dark"),box(14,0,1,1,3,"dark")])),mod("Jet",150,98,155,0,"#2f7fc8"))
    m.hide("spot",26,-1,-18,10,"In the cabin of the big plane",(60,20,34)); m.hide("spot",-69.2,-52,0,10,"In the cabin at the gate",(-40,18,-36)); m.hide("barrels",163,116,-30,0,"Under the small plane")
    # control tower
    m.add(hull(cyl(-168,-52,16,40,"white"),cyl(-168,-52,30,2,"concrete2",24),cyl(-168,-52,26,1.4,"concrete2",40),cyl(-168,-52,22,9,"glass",41.4),cyl(-168,-52,27,1.4,"roof",50.4)),mod("Tower",-168,-52),up(-190,-20,0,-190,-60,13,8,"stairs",False),
          landing(-194,-76,-186,-60,13,[(-194,-76,-194,-60),(-194,-76,-186,-76),(-186,-68,-186,-60)],[(-192.6,-74.6),(-192.6,-61.4)]),up(-186,-72,13,-151,-72,13,8,"grate"),landing(-151,-76,-143,-65,13,[(-151,-76,-143,-76),(-143,-76,-143,-65)],[(-144.4,-74.6)]),
          up(-147,-65,13,-147,-39,26,8,"stairs",False),landing(-166,-39,-143,-30,25.94,[(-166,-30,-143,-30),(-143,-39,-143,-30),(-166,-36,-166,-30),(-160,-39,-151,-39)],[(-144.4,-31.4),(-158,-31.4)]))
    m.hide("spot",-179,-60,90,0,"Under the tower stairs",(-196,9,-82))
    # hangar (red side)
    m.add(hall(186,-132,92,54,34,0,0,"XBOX","metal","roof"),kit.ladder_at(186,-132,94,56,0,0,35,"W",12),put("Rack",146,-126,5,10,24),crates(218,-146,10),hull(box(196,-140,14,8,1.4,"yellow",9),box(190,-140,1,7,9,"yellow"),box(202,-140,1,7,9,"yellow")),mod("WorkStand",196,-140),fuel_truck(166,-88,20,"cargo"),barrier(206,-86,0,3))
    m.hide("crate",228,-120,-90,0,"Crate at the back of the hangar"); m.hide("spot",196,-140,0,0,"Under the work platform",(180,8,-116))
    # fire station (blue)
    m.add(hall(-224,130,44,30,16,0,0,"OWXB","cargo","roof"),kit.ladder_at(-224,130,46,32,0,0,17,"S",12),box_truck(-196,74,-60,"cargo"),barrier(-188,112,60,2),container(-206,48,20,"yellow"))
    m.hide("spot",-196,75,-150,2.8,"In the fire truck")
    # apron objects
    m.add(fuel_truck(10,-72,100),mod("BagTrain",-120,-18,-20),hull(at(-120,-18,-20,0,[box(8,0,8,6,5,"cargo2"),*[box(-3-i*9,0,7,5,1,"dark",1.2) for i in range(4)],*[box(-3-i*9,0,6,4.4,4.2,"wood",2.2) for i in range(4)]])),container(96,-54,70,"cargo"),container(104.3,-51,70,"cargo2"),container(100.1,-52.5,70,"yellow",9.1),kit.ladder_at(96,-54,23.4,8.4,70,0,9.1,"N",7),kit.ladder_at(104.3,-51,23.4,8.4,70,0,18.2,"S",-6),container(84,-24,10,"cargo2",0,True),barrier(-10,38,10,3),barrier(66,36,-30,2),crates(120,14,10),box_truck(4,-106,190,"light2"),mod("StairTruck",104,40,30),hull(box(104,40,10,7,3,"yellow",1.4,30)),[dict(p,hull=True,c="stairs") for p in at(104,40,30,0,[ramp(-13,0,7,16,9.6,"yellow",0,-90)])],hull(hc(-8,-50,9,5,"metal",0,30)),mod("SpareEngine",-8,-50,30),fuel_truck(-128,28,-15,"yellow"),container(-60,38,-20,"cargo"),crates(-104,2,50),kit.ladder_at(-60,38,23.4,8.4,-20,0,9.1,"S",7))
    m.hide("spot",82,-24,-80,0,"In the open cargo container"); m.hide("tarp",10,-52,90,0,"Tarp by the spare engine"); m.hide("crate",128,-28,100,0,"Hollow crate in the cargo row")
    # ditch, fuel farm, runway side
    m.add(tank(-112,146,24,18,"white",0,180),tank(-82,150,20,18,"white",0,180),tank(-140,152,18,14,"white",0,180),barrier(-97,124,0,4),pipes_over(-70,150,-36,150,10,2),hall(-22,150,20,16,11,0,0,"DWXB","yellow","roof",9),kit.ladder_at(-22,150,22,18,0,0,12,"E",4),rock(60,154,.9,20),[bush(x,z) for x,z in((196,160),(20,160))],hull(box(150,140,1,1,18,"dark")),mod("Windsock",150,140,-20),fuel_truck(70,118,25,"yellow"),container(-30,112,-8,"cargo2"),crates(116,128,20),barrier(36,140,70,2),container(196,36,85,"cargo"),box_truck(206,-20,100,"light"),barrier(170,40,40,2))
    m.hide("bush",92,152,0,0,"Bush at the runway edge"); m.hide("barrels",-96,137.6,180,0,"Between the fuel tanks"); m.hide("pipes",-20,66,0,-7,"Pipes in the ditch"); m.hide("spot",48,69,90,-7,"Under the ditch bridge",(26,-1,69)); m.hide("spot",206,-22,-170,2.8,"In the white truck")
    m.add([lamp(x,z,30,r) for x,z,r in((-130,-100,0),(60,-100,0),(-40,52,0),(130,-10,180),(-200,20,0),(200,90,180))],fence(-250,-168,-126,-168),fence(30,-168,138,-168))
    m.add(box(-250,0,2,340,60,"clear"),box(250,0,2,340,60,"clear"),box(0,-170,500,2,60,"clear"),box(0,170,500,2,60,"clear"))
    m.smokes=[(-66,-10,0),(66,-28,0),(-70,90,0),(120,60,0),(-10,-92,0),(170,-40,0)]
    m.areas=[("Fire station",-206,112),("Tower",-190,-44),("Terminal",-48,-134),("Gate plane",-69,-20),("Big plane",34,16),("Cargo row",110,-70),("Hangar",186,-116),("Ditch",-104,69),("Runway",60,122),("Fuel farm",-110,132)]
    m.routes=[("Main",[(-160,20,0),(-66,-10,0),(66,-28,0),(170,-60,0)]),("Terminal",[(-196,0,0),(-140,-120,0),(-48,-136,0),(60,-120,0),(150,-70,0)]),("Ditch",[(-143,69,-4),(0,69,-7),(143,69,-4),(214,20,0)])]
    m.hero=((-120,200,350),(6,-6,2),50); m.views=[("Under the wing, looking at the cargo row",(0,7,48),(90,6,-50),75),("From the terminal floor",(-70,8,-136),(20,6,10),78)]
    m.text=("The plane in the middle is a shortcut with two doors: whoever is inside sees both sides, but a bullet through a window ends it. The ditch is slow and hidden.","A plane rolls along the runway every 50 s and blocks the south side."); m.pick=(3,1,10,14,5,15)
    return m
def rocket_base():
    props.THEME[0]="sand"
    m=Map("Rocket Base","A giant launch pad in the middle: go around it or under it",(500,360))
    m.blue=(-224,-30,0); m.red=(224,40,0)
    m.add(slab(-250,-180,250,180,0,(),2,"sand"),box(-105,-2,170,26,.3,"road"),box(0,120,500,16,.3,"road"),box(150,20,14,200,.3,"road") )
    # pad: raised, trench underneath from north to south
    m.add(box(-37,0,54,104,12,"concrete"),box(37,0,54,104,12,"concrete"),box(0,0,20.2,104,2,"concrete2",10),box(0,0,22,190,.4,"burnt"),ramp(-86,0,26,44,12,"road",0,-90),ramp(84,26,20,40,12,"road",0,90),ramp(36,-72,18,40,12,"road",0,180),ramp(-40,72,18,40,12,"road",0,0))
    m.hide("spot",0,8,180,.4,"In the flame trench under the pad",(0,7,-72)); m.hide("barrels",6,38,-90,.4,"Dark side of the trench")
    # rocket and tower
    m.add(hull(cyl(4,-6,16,4,"dark",12),cyl(4,-6,17,64,"white",18),cyl(4,-6,17.4,4,"dark",36),cyl(4,-6,17.4,3,"cargo",60),cyl(4,-6,13,10,"white",82),cyl(4,-6,8.5,8,"white",92),cyl(4,-6,4,6,"cargo",100),[cyl(4+a,-6+b,7,46,"cargo",14) for a,b in((-11.5,0),(11.5,0))],[cyl(4+a,-6+b,3,5,"cargo",60) for a,b in((-11.5,0),(11.5,0))],[box(4+a*7,-6+b*7,2.4,2.4,6,"dark",12) for a in(-1,1) for b in(-1,1)]),mod("Rocket",4,-6,0,12),fx("steam",4,13,-6,2.2))
    m.add(hull(K.tower_legs(34,-24,20,52,"cargo",12,14,1.8),box(34,-24,6,6,104,"dark",12),box(20,-14,16,5,3,"yellow",74),box(20,-14,16,5,3,"yellow",44)),mod("LaunchTower",34,-24,0,12),up(52,-46,12,52,-22,24,7,"stairs",False),landing(46.5,-22,55.5,-6,24,[(55.5,-22,55.5,-6),(46.5,-6,55.5,-6),(46.5,-22,46.5,-13)],[(54.2,-7.4)],12),landing(32,-13,46.5,-6,24,[(32,-13,32,-6),(32,-6,46.5,-6),(32,-13,46.5,-13)],[(33.4,-7.4),(44,-7.4)],12))
    m.add(barrier(-34,32,0,3,12),barrier(-46,-24,90,2,12),crates(-52,-4,20,12),container(46,26,60,"yellow",12),box(20,40,8,6,6,"metal",12),hull(hc(-20,14,16,5,"metal",14,40),box(-20,14,10,4,2,"dark",12,40)),mod("Vessel16x5",-20,14,40,12,"#e0a93a"),lamp(-60,-48,26,-30,12),lamp(60,48,26,150,12))
    m.hide("tarp",-54,42,150,12,"Tarp on the pad"); m.hide("vent",12,-46,0,12,"Vent by the launch tower"); m.hide("crate",-12,46,180,12,"Crate at the pad edge")
    # assembly building
    m.add(hall(-150,78,86,58,50,0,0,"OBWX","white","roof"),kit.ladder_at(-150,78,88,60,0,0,51,"W",18),box(-150,48.6,20,.6,10,"cargo2",34),hull([box(x,92,5,5,34,"yellow") for x in(-178,-122)],box(-150,92,60,5,5,"yellow",34),hc(-152,82,44,13,"white",7),box(-168,82,3,14,8,"dark"),box(-136,82,3,14,8,"dark")),mod("BridgeCrane",-150,92),mod("Stage",-152,82),crates(-182,64,0),box(-116,64,10,8,6,"metal"),up(-186,100,0,-186,74,12,7,"stairs",False),box(-181,68,17,12,1.4,"stairs",10.6))
    m.add(box(-160,68,14,3,5,"wood"),barrier(-113,-97,40,2),crates(-62,-96,30))
    m.hide("spot",-152,84,0,0,"Under the spare rocket",(-150,9,58)); m.hide("rack",-113,99.6,180,0,"Between the shelves in the assembly hall")
    # control bunker (blue side) and tanks
    m.add(hall(-206,-84,40,28,10,0,0,"BWDX","concrete","concrete2"),kit.ladder_at(-206,-84,42,30,0,0,11,"W",9),rock(-236,-60,1,30),box(-218,-88,12,4,3.4,"dark"),fuel_truck(-184,-16,-20),barrier(-194,10,80,3),container(-168,-46,60,"cargo2"),crates(-196,44,10))
    m.hide("power",-192,-90,-90,0,"Between the server cabinets")
    # fuel farm
    SF={-96:200,-58:0,-92:0}
    for x,z,c in((-96,-116,"white"),(-58,-128,"white"),(-92,-76,"light2")): m.add(hull(ball(x,z,28,c,7),[box(x+a*11.8,z+b*4.9,1.6,1.6,16,"dark") for a in(-1,1) for b in(-1,1)],[box(x+a*4.9,z+b*11.8,1.6,1.6,16,"dark") for a in(-1,1) for b in(-1,1)]),mod("Sphere",x,z,SF[x],0,c),kit.ladder_at(x,z,30.6,30.6,SF[x],0,35,"S"),hull([cyl(x,z,10.8,.8,"white",34.2)],at(x,z,SF[x],0,[box(0,9.8,3.2,11.4,.6,"dark",34.4)])))
    m.add(pipes_over(-45,-118,-23,-49,15,3),box(-22,-44,10,6,5,"metal",12),barrier(-76,-98,40,1),hall(-120,-148,24,18,11,0,0,"XWDB","yellow","roof",9),kit.ladder_at(-120,-148,26,20,0,0,12,"W",-5),hull(hc(-84,-154,26,8,"rust",2,0),box(-84,-154,16,6,2,"dark")),mod("Vessel26x8",-84,-154,0,0,"#b5673f"),fence(-126,-168,-30,-168),fence(-128,-130,-128,-96),container(-14,-142,15,"cargo"),box_truck(18,-120,60,"cargo2"))
    m.hide("spot",-96,-116,45,0,"Under the fuel sphere",(-116,8,-94)); m.hide("pipes",-14,-104,20,0,"Pipe stack at the fuel farm"); m.hide("spot",16.5,-117,150,2.8,"In the blue truck")
    # radar hill
    m.add(hull(cyl(150,-108,96,7,"grass2"),cyl(152,-112,66,7,"grass2",7)),mod("HillR",150,-108),cyl(154,-114,30,5,"concrete2",14),hull(cyl(154,-114,6,14,"metal",19),box(153,-113,5,20,18,"white",32,35)),mod("Radar",154,-114,215,19),up(94,-52,0,117,-75,7,12,"path"),up(152,-66,7,152,-79.6,14,11,"path"),up(226,-104,0,197.4,-107,7,12,"path"),rock(174,-126,.9,40,14),rock(186,-88,.9,10,7),tree(148,-150,18,7),hall(176,-104,18,14,10,30,7,"DWWX","concrete","roof",8) if 0 else [])
    m.hide("rocks",110.6,-114,-90,7,"Rock den on radar hill"); m.hide("bush",128,-76,0,7,"Bush on the slope")
    # crew building and supply yard (red)
    m.add(hall(214,84,44,30,13,0,0,"DWXW","cargo2","roof"),kit.ladder_at(214,84,46,32,0,0,14,"S",12),barrier(196,30,90,3),container(188,62,0,"yellow"),fuel_truck(200,-8,75,"cargo"),crates(206,-40,30),container(120,64,20,"cargo",0,True),container(123.1,72.5,20,"cargo2"),container(121.6,68.3,20,"light2",9.1),kit.ladder_at(123.1,72.5,23.4,8.4,20,0,18.2,"S",5,0),box_truck(92,104,-10,"yellow"),hull(hc(98,-34,22,9,"white",2,70),box(98,-34,14,7,2,"dark",0,70)),mod("Vessel22x9",98,-34,70,0,"#eef1f4"),barrier(120,-20,20,3),barrier(108,34,100,2),hull(K.tower_legs(70,146,16,40,"metal",0,13,1.4),cyl(70,146,26,16,"white",41),cyl(70,146,3,40,"white",0)),mod("WaterTower",70,146),kit.ladder(70,146+16.7,0,44.2,0),hull([box(70+14.5*math.cos(a),146+14.5*math.sin(a),4.4,4.2,.6,"white",43.6,-math.degrees(a)) for a in [i*math.pi/10 for i in range(20)]]),container(150,146,-15,"cargo"),rock(200,150,1.1,10),rock(110,152,.9,50),rock(-73,154,.9,20),rock(-20,150,.8,70),rock(-226,150,1.2,0),box(20,150,10,8,6,"wood"),barrier(-6,96,20,3),container(-70,130,10,"yellow"),fuel_truck(34,102,5))
    m.hide("spot",118,65,110,0,"In the open container"); m.hide("spot",89.5,104.5,-100,2.8,"In the yellow truck"); m.hide("rocks",-42,152,200,0,"Rock den by the south road"); m.hide("bush",176,150,0,0,"Bush in the corner"); m.hide("tarp",184,84,-90,0,"Tarp at the crew building")
    m.add(box(-250,0,2,360,70,"clear"),box(250,0,2,360,70,"clear"),box(0,-180,500,2,70,"clear"),box(0,180,500,2,70,"clear"))
    m.smokes=[(-86,0,6),(84,26,6),(0,-72,.4),(0,74,.4),(-20,120,0),(80,-76,0)]
    m.areas=[("Bunker",-206,-62),("Assembly hall",-150,42),("Launch pad",-34,2),("Flame trench",0,70),("Fuel farm",-78,-98),("Radar hill",152,-78),("Supply yard",112,46),("Crew house",214,62),("South road",-20,120)]
    m.routes=[("Over the pad",[(-120,0,0),(-86,0,6),(-40,0,12),(20,24,12),(84,26,6),(140,30,0)]),("Fuel farm",[(-160,-70,0),(-76,-96,0),(0,-100,0),(122,-90,7) if 0 else (92,-70,0),(170,-20,0)]),("South and under",[(-206,30,0),(-100,120,0),(0,80,.4),(0,0,.4),(0,-70,.4),(80,-60,0),(160,-10,0)])]
    m.hero=((-150,170,340),(0,14,0),50); m.views=[("At the foot of the rocket",(-30,18,22),(8,42,-14),88),("The trench below the pad",(-3,6,-62),(1,5,40),75)]
    m.text=("The pad is the shortest way and the most exposed. The trench below it is dark and safe until somebody flies a bullet through it.","Engine test: smoke rolls out of the trench and covers the pad for 12 s."); m.pick=(1,3,9,10,4,16)
    return m
def rail_yard():
    props.THEME[0]="grey"
    m=Map("Rail Yard","Rows of trains make lanes, one bridge sees them all",(520,320))
    m.blue=(-236,20,0); m.red=(236,-22,0)
    m.add(slab(-260,-160,260,160,0,[(-120,96,120,110)],2,"gravel"),box(0,103,240,14,1,"road",-9),[box(0,103+q*8,242,2,7,"concrete2",-9) for q in(-1,1)],[box(q*121,103,2,14,7,"concrete2",-9) for q in(-1,1)],ramp(-108,103,14,24,8,"road",-8,90),ramp(108,103,14,24,8,"road",-8,-90),[box(x,103,18,18,1,"concrete",-1) for x in(-40,44)])
    TR=(-78,-54,-30,-6,18,42,66)
    OFF={-78:(0,9),-54:(1,9.5),18:(1,10),42:(1,10),66:(1,9)} # which pieces of 43 studs lie there; -6 is the live line, -30 runs into the shed
    for z in TR:
        a,b=OFF.get(z,(0,10)); m.add([mod("Track",-193.5+i*43,z,90) for i in range(a,int(b))],[mod("TrackHalf",-215+43*int(b)+10.75,z,90)] if b%1 else [])
        if z!=-6: m.add([hull(box(-215+43*b+2,z,3,8,5,"dark")),mod("Buffer",-215+43*b+1,z,-90)],[] if z==-30 else [hull(box(-215+43*a-2,z,3,8,5,"dark")),mod("Buffer",-215+43*a-1,z,90)])
    m.add(mod("TrackHalf",-225.75,-30,90))
    m.add(wagon(-150,-78),wagon(-99,-78),loco(-52,-78,0,"cargo2"),tanker(40,-78),tanker(83,-78),flat(140,-78),
          hopper(-140,-54,180),tanker(-94,-54,0,"yellow"),wagon(20,-54,0,"cargo"),wagon(71,-54,0,"cargo"),hopper(160,-54),
          flat(-73,-30),tanker(-20,-30),wagon(120,-30),loco(172,-30,180,"cargo"),
          # -6 is the live line, kept free
          wagon(-150,18,0,"cargo2"),wagon(-99,18,0,"cargo2"),hopper(-20,18),tanker(34,18,0,"cargo"),hopper(140,18,180),
          tanker(-132,42),hopper(-84,42,180),flat(10,42),wagon(92,42),wagon(143,42),
          loco(-154,66,0,"yellow"),flat(-104,66,180),tanker(-30,66,0,"light2"),wagon(36,66,0,"train"),tanker(120,66))
    m.hide("spot",-99,-78,90,2.2,"In the green train",(-112,8,-60)); m.hide("spot",-140,-53,-90,2.1,"In the open wagon"); m.hide("spot",46,-55,0,2.2,"Between seats in the red train",(33,9,-36)) if 0 else m.hide("spot",20,-54,0,2.2,"In the red train",(8,8,-36)); m.hide("spot",-22,18,90,2.1,"In the wagon under the bridge"); m.hide("spot",92,42,180,2.2,"In the last train",(104,8,24)); m.hide("spot",-84,43,-90,2.1,"In the rusty wagon"); m.hide("spot",140,19,-90,2.1,"In the eastern wagon")
    # footbridge
    m.add(hull(box(-44,-6,11,186,1.6,"grate",16.4),[box(-44+s*5.2,-6,.5,186,.5,"rail",20.8) for s in(-1,1)],[box(-44+s*5.2,z,.5,.5,2.8,"rail",18) for s in(-1,1) for z in range(-96,90,12)],[box(-44+s*4,z,1.6,1.6,16.4,"dark") for s in(-1,1) for z in(-90,-42,6,54,82)]),mod("Footbridge",-44,-6,0,18),[light(-41,26.4,-6+q,"#ffdca0",26,1.2) for q in(-80,-16,48)],up(-44,130,0,-44,87,18,9,"stairs",False),up(-44,-142,0,-44,-99,18,9,"stairs",False),box(-44,-54,9,1.4,3.4,"light",18) if 0 else [])
    m.add(box(-46.6,-34,4,3,3.6,"wood",18),box(-41.4,28,4,3,3.6,"wood",18))
    # north: station
    m.add(box(60,-118,150,26,2,"concrete",0),hull(box(60,-116,150,16,1.2,"roof",15),[box(x,-116,1.6,1.6,13,"dark",2) for x in(-8,26,60,94,128)]),mod("Station",60,-116,0,2),[light(x,13,-116,"#ffe2b0",26,1.1) for x in(9,77,111)],[box(x,-116,10,3,2.6,"seat",2) for x in(8,44,78,112)],hall(70,-143,70,24,17,0,0,"XBDB","brick","roof",12),kit.ladder_at(70,-143,72,26,0,0,18,"W",-7),kit.ladder_at(60,-116,151,16.8,0,0,16.2,"W",0,.2),box(70,-143,16,14,8,"brick",18),box(70,-135.6,6,.6,6,"white",19),box(54,-146,10,5,4,"wood"),box_truck(-94,-120,15,"light"),crates(-124,-106,30),container(-150,-116,0,"cargo2"),lamp(-70,-100,26),lamp(150,-100,26,180))
    m.hide("vend",96,-148,-90,0,"Snack machines in the ticket hall"); m.hide("tarp",120.4,-110.2,180,2,"Tarp on the platform"); m.hide("spot",-91.5,-120.5,-75,2.8,"In the mail truck")
    # signal tower
    m.add(box(196,-100,14,14,16,"brick"),hull(box(196,-100,34,32,1.4,"stairs",16)),mod("SignalBase",196,-100),hall(196,-100,18,16,10,0,17.4,"WWDW","white","roof",7),up(172,-62,0,172,-86,9,8,"stairs",False),landing(168,-96,176,-86,9,[(168,-96,168,-86),(176,-96,176,-86)],[(169.4,-91),(174.6,-91)]),up(172,-96,9,172,-116,17.4,8,"stairs",False),landing(168,-124,192,-116,17.4,[(168,-124,168,-116),(168,-124,192,-124),(192,-124,192,-116)],[(169.4,-122.6),(190,-122.6)]))
    m.hide("power",193,-104,0,17.4,"Relay cabinets in the signal tower")
    # engine shed (blue)
    m.add(hall(-226,-30,44,40,20,0,0,"BOWX","brick","roof"),kit.ladder_at(-226,-30,46,42,0,0,21,"W",10),loco(-225,-30,0,"train",.9),crates(-220,-17.4,0),barrier(-204,10,90,2),container(-206,52,90,"cargo"),kit.ladder_at(-206,52,23.4,8.4,90,0,9.1,"N",-6),container(-214,20,90,"cargo2"),tank(-234,84,22,20,"light",0,0),tank(-202,94,16,16,"light",0,90),hull(cyl(-170,118,44,.4,"concrete2"),box(-170,118,44,8,1.4,"metal",.4,20)),mod("Turntable",-170,118,20),loco(-170,118,20,"cargo2",1.8),hall(-226,130,34,30,15,0,0,"WOXB","brick","roof"),kit.ladder_at(-226,130,36,32,0,0,16,"W",9))
    m.hide("crate",-212,-44.4,-90,0,"In the engine shed"); m.hide("barrels",-218,97,150,0,"Between the oil tanks"); m.hide("crate",-235,135,90,0,"Crate in the workshop")
    # freight yard with portal crane (red)
    m.add(hull([box(x,z,4,4,44,"yellow") for x in(150,226) for z in(76,116)],box(188,76,82,4,5,"yellow",44),box(188,116,82,4,5,"yellow",44),box(176,96,8,46,4,"dark",49),box(176,96,8,8,4,"dark",40),box(176,96,.5,.5,16,"dark",24)),mod("Portal",188,96),container(176,96,0,"cargo",15),container(166,128,0,"cargo2"),container(192,128,0,"yellow"),container(166,128,0,"light2",9.1),kit.ladder_at(166,128,23.4,8.4,0,0,18.2,"S",0),container(208,96,90,"cargo",0,True),container(228,52,0,"cargo2"),container(162,95,90,"yellow"),box_truck(194,54,180,"cargo"),barrier(221,4,90,2),container(224,-20,90,"yellow"),hall(232,-60,36,34,14,0,0,"WXWD","metal","roof"),kit.ladder_at(232,-60,38,36,0,0,15,"E",8),crates(226,18,20),fuel_truck(188,-42,0))
    m.hide("spot",208,96,180,0,"In the open container",(196,12,122)); m.hide("spot",197.4,54,90,2.8,"In the red truck"); m.hide("crate",240,-66,-90,0,"Crate in the warehouse")
    # underpass side
    m.add([cyl(x,107,3,4.5,"concrete",-8) for x in(-70,0,74)],crates(-14,100,10,-8),box(60,98.5,8,4,5,"metal",-8),container(20,134,8,"cargo"),box_truck(70,130,-8,"yellow"),[tree(x,z,h) for x,z,h in((-100,140,21),(-84,148,19),(-116,150,23),(0,152,20),(110,144,21),(124,152,18))],rock(-66,146,.9,30),lamp(-90,86,26),lamp(100,86,26,180),barrier(-10,86,5,3))
    m.hide("pipes",24,100,0,-8,"Pipes in the underpass"); m.hide("bush",-128,138,0,0,"Bush by the south fence"); m.hide("bush",96,152,0,0,"Bush behind the truck")
    m.add(fence(-258,-158,20,-158),fence(120,-158,258,-158),fence(-258,158,258,158),box(-260,0,2,320,60,"clear"),box(260,0,2,320,60,"clear"),box(0,-160,520,2,60,"clear"),box(0,160,520,2,60,"clear"))
    m.add([hull(box(x,z,1,1,14,"dark"))+[mod("Signal",x,z,r)] for x,z,r in((-190,-18,0),(196,6,180),(-60,-66,0),(100,30,180))])
    m.smokes=[(-44,-6,18),(60,-6,0),(-120,-6,0),(110,82,0),(-10,-98,0),(180,-6,0)]
    m.areas=[("Engine shed",-222,-60),("Turntable",-170,140),("Footbridge",-44,-20),("Live line",80,-6),("Station",60,-92),("Signal tower",204,-124),("Freight yard",186,108),("Underpass",0,103),("Warehouse",232,-60)]
    m.routes=[("Live line",[(-150,-6,0),(0,-6,0),(150,-6,0)]),("Bridge and station",[(-180,-66,0),(-120,-96,0),(-44,-120,8),(-44,-90,18),(-44,-130,5),(20,-100,0),(110,-98,0),(214,-70,0) if 0 else (150,-90,0)]),("Underpass",[(-190,30,0),(-150,92,0),(-108,103,-4),(0,103,-8),(108,103,-4),(150,60,0)])]
    m.hero=((-150,170,330),(0,-4,0),52); m.views=[("On the footbridge",(-44,23.4,70),(-20,6,-60),80),("Between two rows of trains",(-172,6,-6),(0,8,-6),72)]
    m.text=("The bridge sees every lane, so both teams want it, but nothing covers you up there. Down between the trains you only see your own lane.","An express runs down the live line every 40 s. Wait, or get cut off from your team."); m.pick=(1,4,3,8,2,16)
    return m
def cargo_ship():
    props.THEME[0]="grey"; m=Map("Cargo Ship","A big container ship at sea: lanes on deck, a catwalk above, the hold below",(464,124),fall=-34); m.water=[(0,0,2000,2000,-31,8)]
    m.blue=(-212,-20,0); m.red=(206,6,6)
    m.add(slab(-224,-50,162,50,0,[(-96,-26,-12,26),(12,-26,96,26)],2,"deck2"),slab(158,-49,184,49,6,(),2,"deck2"),box(194,0,20,82,2,"deck2",4),box(211,0,16,56,2,"deck2",4),box(224,0,12,30,2,"deck2",4),box(158,0,1,98,5,"white2",-.5) if 0 else [],mod("ShipHull"),hull(box(0,51,390,1.4,44,"white",-44),box(0,-51,390,1.4,44,"white",-44)))
    m.add(slab(-110,-44,110,44,-17,(),2,"hold"),box(0,44.5,222,1,15,"hold",-17),box(0,-44.5,222,1,15,"hold",-17),box(110.5,0,1,88,15,"hold",-17),box(-110.5,0,1,88,15,"hold",-17),mod("Hold",0,0,0,-17),mod("Hatch",-54,0),mod("Hatch",54,0))
    # rails round the deck
    m.add([box(x,s*49.4,w,.5,.5,"rail",2.6) for s in(-1,1) for x,w in((-190,66),(-100,100),(0,90),(100,110))],[box(x,s*49.4,.5,.5,3,"rail") for s in(-1,1) for x in range(-220,160,12)],box(-223.4,0,.5,98,.5,"rail",2.6),[box(-223.4,z,.5,.5,3,"rail") for z in range(-44,50,11)],[box(170,s*48.4,26,.5,.5,"rail",8.6) for s in(-1,1)],[box(x,s*48.4,.5,.5,3,"rail",6) for s in(-1,1) for x in(160,170,182)],box(230,0,1.4,29,3.6,"white",6),[box(212,s*27.6,17,1,3.4,"white",6) for s in(-1,1)],[box(194,s*40.6,20,1,3.4,"white",6) for s in(-1,1)])
    # house at the stern: pass through below, walk on the roof
    m.add(hall(-174,0,40,64,12,0,0,"WDWD","white","roof",12),hall(-178,0,26,38,11,0,13,"DWDW","white","roof",9),hull(box(-178,0,30,46,9,"white",25),box(-172,0,16,38,9,"white",35)),mod("BridgeHouse",-178,0,0,25),hull(box(-200,0,13,17,30,"cargo",13)),up(-146,42,0,-172,42,13,7,"stairs",False),landing(-182,33,-172,46,13,[(-182,33,-182,46),(-182,46,-172,46)],[(-180.6,44.6),(-173.4,44.6)]),up(-202,-42,0,-176,-42,13,7,"stairs",False),landing(-176,-46,-166,-33,13,[(-166,-46,-166,-33),(-176,-46,-166,-46)],[(-167.4,-44.6),(-174.6,-44.6)]),
          hull(hc(-206,40,12,6,"cargo",1.5,0),box(-206,40,3,6,1.5,"dark")),mod("Lifeboat",-206,40,0),box(-168,8,8,4,3,"wood"),box(-184,-20,4,10,6.4,"seat"))
    m.hide("loft",-188,22,180,0,"Under the loft bed in the crew room"); m.hide("vent",-163,24,-90,13,"Air vent on the balcony"); m.hide("barrels",-214,20,150,0,"Barrels at the stern")
    # catwalk above the deck, reached from the balcony and from the bow
    m.add(up(-153,30,13,-153,40,13,8,"grate",False),up(-149,36,13,-70,36,13,8,"grate"),up(-70,36,13,4,36,13,8,"grate"),up(8,40,13,8,32,13,8,"grate",False),up(8,32,13,8,-32,13,8,"grate"),up(8,-32,13,8,-40,13,8,"grate",False),up(12,-36,13,104,-36,13,8,"grate"),up(104,-36,13,108,-36,13,8,"grate",False),up(140,-36,0,108,-36,13,8,"stairs",False),[hull(box(x,z,1.6,1.6,11.6,"dark"))+[mod(reg("Post",m_(lambda m:(m.box(0,0,0,1.6,11.6,1.6,"#59626e",.2),m.box(0,0,0,3,.5,3,"#59626e",.1),m.bar((0,7.6,0),(0,11.4,3.4),.5,"#59626e"),m.bar((0,7.6,0),(0,11.4,-3.4),.5,"#59626e")))),x,z)] for x,z in((-130,36),(-100,36),(-70,36),(-34,36),(8,36),(8,-36),(40,-36),(72,-36),(102,-36))])
    # cranes
    m.add(crane(-124,0,46,62,14),crane(120,2,46,56,196),hull(box(-2,0,9,9,2,"concrete2")) if 0 else [])
    # containers on deck
    for x,z,r,c,y in((-132,-33,0,"cargo",0),(-132,-33,0,"cargo2",9.1),(-104,-42,0,"yellow",0),(-76,-42,0,"cargo2",0),(-76,-42,0,"cargo",9.1),(-44,-33,0,"light2",0),(-18,-42,0,"cargo",0),(-136,14,90,"cargo2",0),(-108,46,0,"light2",0) if 0 else (-112,20,90,"cargo",0),(-46,46-2,0,"cargo2",0),(-20,44,0,"yellow",0),(40,44,0,"cargo",0),(40,44,0,"light2",9.1),(66,33,0,"cargo2",0),(94,44,0,"yellow",0),(122,33,0,"cargo",0),(122,33,0,"cargo2",9.1),(110,-18.6,90,"light2",0),(134,14,90,"cargo2",0),(30,-44.4,0,"cargo2",0),(135,-13,90,"yellow",0)): m.add(container(x,z,r,c,y))
    m.add(container(-76,31,180,"cargo2",0,True) if 0 else [],container(76,-44.4,0,"cargo",0,True),container(-106,-14,-90,"cargo2",0,True))
    m.hide("spot",74,-44.4,90,0,"In the open red container"); m.hide("spot",-106,-16,0,0,"In the open blue container"); m.hide("tarp",1,41.6,180,0,"Tarp at the rail"); m.hide("crate",1,-44,0,0,"Hollow crate at the rail"); m.hide("barrels",104,12,-90,0,"Barrels by the hatch"); m.hide("pipes",148,25.4,-90,0,"Pipe rack below the bow")
    m.add(crates(-146,-14,20),crates(100,-6,10) if 0 else [],barrier(-6,18,90,2),barrier(4,-16,90,2),crates(146,-43.6,0),barrier(-150,20,90,2) if 0 else [],[mod("Bollard",x,s*47.4,0) for x in(-150,13,154) for s in(-1,1)],[lamp(x,z,24,r) for x,z,r in((-142,-46,60),(9.4,47.4,-90),(6.4,-47.4,90),(141.4,46,-120))])
    m.add(kit.ladder_at(-132,-33,23.4,8.4,0,0,18.2,"S",4),kit.ladder_at(-76,-42,23.4,8.4,0,0,18.2,"S",0),kit.ladder_at(40,44,23.4,8.4,0,0,18.2,"N",0),kit.ladder_at(122,33,23.4,8.4,0,0,18.2,"N",-6),kit.ladder_at(-66,-36,23.4,8.4,0,-17,-7.9,"S",0),kit.ladder_at(66,36,23.4,8.4,0,-17,-7.9,"N",0),kit.ladder(-12.6,-6,-17,1.1,-90),kit.ladder(12.6,6,-17,1.1,90))
    # hold
    m.add(up(-58,-21,-17,-96,-21,0,8,"stairs",False),up(-46,21,-17,-12,21,0,8,"stairs",False),up(58,21,-17,96,21,0,8,"stairs",False),up(46,-21,-17,12,-21,0,8,"stairs",False),
          [box(0,z,2,w,15,"hold",-17) for z,w in((-36,16),(0,32),(36,16))],[box(0,s*22,2,12,5,"hold",-7) for s in(-1,1)],container(-86,18,0,"cargo",-17),container(-86,30,0,"yellow",-17),container(-40,-6,90,"cargo2",-17),container(-66,-36,0,"light2",-17),container(-25,-31.4,30,"cargo",-17),container(-66,2,90,"yellow",-17),container(-26,34,0,"cargo2",-17,True),container(86,-18,0,"cargo2",-17),container(86,-30,0,"cargo",-17),container(40,6,90,"yellow",-17),container(66,36,0,"cargo",-17),container(25,31.4,-30,"light2",-17),container(68,-4,90,"cargo2",-17),container(28,-37,180,"cargo",-17,True),crates(-96,-2,0,-17),crates(96,4,0,-17),crates(-10,2,0,-17) if 0 else [],[light(x,-4,z,"#ffcf8a",40,1.5) for x,z in((-90,-34),(-30,34),(90,34),(30,-34),(-54,0),(54,0))])
    m.hide("spot",-28,34,0,-17,"In the container below deck"); m.hide("spot",30,-37,180,-17,"In the red container below deck"); m.hide("barrels",-100,-36,60,-17,"Dark corner of the hold"); m.hide("crate",100,38,200,-17,"Crate in the hold"); m.hide("tarp",-52,37,180,-17,"Tarp in the hold")
    # bow
    m.add(up(144,40,0,158,40,6,10,"stairs",False),up(144,-22,0,158,-22,6,10,"stairs",False),up(144,10,0,158,10,6,8,"stairs",False),hull(box(214,-11,9,9,5,"metal",6),box(214,11,9,9,5,"metal",6)),mod("Windlass",213,2,0,6,sz=.9),hull(cyl(186,0,2.6,34,"white",6)),mod("Foremast",186,0,0,6),container(171.4,-36,0,"cargo",6),hall(173,24,20,22,10,0,6,"WDWD","white","roof",9),kit.ladder_at(173,24,22,24,0,6,17,"N",7),crates(178,-18,20,6),barrier(190,24,90,2,6),barrier(197,-19,80,2,6),mod("Bollard",199,37.4,0,6),mod("Bollard",199,-37.4,0,6))
    m.hide("rack",176.6,29,180,6,"Between the shelves in the bow store"); m.hide("tarp",193,-30.6,0,6,"Tarp at the anchor winch")
    m.smokes=[(-104,-30,0),(8,0,13),(-6,-36,0),(0,22,-17),(132,40,0),(150,10,3)]
    m.areas=[("Stern",-210,0),("Crew house",-174,0),("Balcony",-153,20),("Port lane",-60,-34),("Starboard lane",60,34),("Mid deck",0,0),("Hold one",-54,8),("Hold two",54,-8),("Catwalk",-40,36),("Fore deck",138,-4),("Bow",194,0)]
    m.routes=[("Port lane",[(-206,-34,0),(-146,-24,0),(-60,-30,0),(0,-30,0),(60,-30,0),(126,-6,0),(151,-22,3)]),("Catwalk",[(-206,-42,0),(-171,-38,13),(-153,30,13),(-60,36,13),(8,0,13),(60,-36,13),(108,-36,13),(142,-36,0),(151,-22,3)]),("Hold",[(-140,0,0),(-98,-21,0),(-56,-21,-17),(-6,-22,-17),(6,22,-17) if 0 else (6,-22,-17),(56,21,-17),(98,21,0),(151,40,3)])]
    m.hero=((-150,150,250),(0,-10,0),52); m.views=[("From the catwalk",(-40,20,38),(60,2,-20),75),("Down in the hold",(-92,-10,10),(40,-14,-10),78)]
    m.text=("The catwalk sees both lanes but nothing covers you. The hold is dark and full of corners.","Waves: the ship rolls."); m.pick=(1,2,3,4,5,6)
    return m
def frost_valley():
    props.THEME[0]="snow"; m=Map("Frost Valley","A snowed in village on both sides of a frozen river",(480,360)); m.blue=(-206,150,0); m.red=(206,-150,0)
    m.add(slab(-240,-180,240,180,0,[(-15,-180,15,180)],3,"snow"),box(0,0,31,360,2,"ice",-10),[[box(s*14.6,z,1.2,d,8,"rock",-8),mod(f"Bank{d}",s*14.6,z,0,-8)] for s in(-1,1) for z,d in((-148,64),(-38,52),(38,52),(112,40) )],[ramp(s*22,z,14,18,8,"snow",-8,-s*90) if 0 else [] for s in(-1,1) for z in(0,)])
    # ways down to the ice: ramps cut into the banks run along the river
    m.add(ramp(-8,-108,13,28,8,"snow",-8,0) if 0 else [],up(-9,-88,-8,-9,-116,0,12,"snowp") if 0 else [],[ramp(-9,74,11,22,8,"snow",-8,180),box(-21,90,14,14,3,"snow",-3) if 0 else [],ramp(9,-74,11,22,8,"snow",-8,0)],box(-9,88,12,8,2,"snow",-2),box(9,-88,12,8,2,"snow",-2),box(9,152,12,22,2,"snow",-2),ramp(9,130,11,22,8,"snow",-8,180),box(-9,-152,12,22,2,"snow",-2),ramp(-9,-130,11,22,8,"snow",-8,0))
    # bridges
    m.add(hull(box(0,0,34,16,1.5,"rock",-1.5),box(0,7.2,34,1.6,3.6,"rock"),box(0,-7.2,34,1.6,3.6,"rock")),mod("StoneBridge",0,0,90),up(-17,-52,0,17,-52,0,9,"wood2"),up(-17,52,0,17,52,0,9,"wood2"))
    # west village (blue)
    m.add(cabin(-168,96,34,26,11,20,0,"DWDW"),cabin(-104,132,30,24,11,-12,0,"WDWD"),cabin(-108,52,36,26,12,8,0,"DBDW"),cabin(-52,96,30,24,11,-30,0,"WDBD"),cabin(-196,24,28,24,11,80,0,"DWDB"))
    m.hide("loft",-174,88,20,0,"Under the loft bed in the west cabin"); m.hide("spot",-168,112,20,0,"Behind the west cabin") if 0 else None; m.hide("crate",-62,120,150,0,"Crate behind the mill cabin"); m.hide("barrels",-132,68,-60,0,"Barrels at the long cabin")
    # west hill with the watch tower
    m.add([hull(cyl(-120,-60,d,7,"snow",y)) for d,y in((92,0),(58,7))],mod("HillW",-120,-60),up(-120,10,0,-120,-14.4,7,12,"snowp"),up(-88,-60,7,-104,-60,14,10,"snowp") if 0 else up(-120,-17,7,-120,-31.4,14,11,"snowp"),at(-126,-68,0,14,hull([box(a*8,b*8,1.4,1.4,26,"wood") for a in(-1,1) for b in(-1,1)],box(0,0,17,17,1,"wood",15),box(0,-7.6,16,1,3.4,"wood",16),box(0,7.6,16,1,3.4,"wood",16),box(7.6,0,1,14,3.4,"wood",16),box(-7.6,-5,1,5,3.4,"wood",16),box(-7.6,5,1,5,3.4,"wood",16),box(0,0,17,17,3,"wood",27))+[mod("Watch"),light(0,24,0,"#ffbf73",26,1.2)]),kit.ladder(-134.5,-68,14,30,-90),up(-156,-68,14 if 0 else 7,-134.6,-68,30,6,"stairs",False) if 0 else [])
    m.add(up(-126,-94,14,-126,-68,14,1,"path") if 0 else [],at(-126,-68,0,14,[*up(-26,0,0-7+7,-8,0,16,6,"stairs",False)]) if 0 else [])
    m.hide("rocks",-82.6,-60,90,7,"Rock den on the west hill"); m.hide("bush",-150,-40,0,7,"Bush on the west hill")
    # north west woods
    m.add([tree(x,z,h) for x,z,h in((-210,-40,24),(-196,-70,28),(-214,-104,25),(-180,-120,27),(-200,-150,24),(-150,-150,26),(-120,-160,28),(-90,-140,24),(-60,-160,26),(-168,-20,22),(-70,-116,25),(-44,-134,22),(-226,60,24),(-222,-10,26))],pile(-60,-88,30),bank(-90,-116,10),bank(-172,-90,70),logpile(-150,-124,60),rock(-40,-96,1,20),rock(-200,-128,.9,60),hull(K.box(-36,-60,8,4,3,"wood")),mod("Sled",-36,-60,30))
    m.hide("bush",-104,-150,0,0,"Bush in the woods"); m.hide("tarp",-52,-110,-40,0,"Tarp in the woods")
    # square of the west village
    m.add(bank(-140,20,0),bank(-70,18,90),bank(-46,34,20),pile(-138,142,-20),pile(-66,62,60),bank(-84,96,60),bank(-30,140,80),rock(-40,160,1.1,30),[tree(x,z,h) for x,z,h in((-140,168,26),(-80,164,24),(-28,122,22),(-160,60,22),(-216,110,24),(-60,150,25),(-134,96,21),(-34,72,20))],mod("Snowman",-84,74,40),mod("Snowman",-150,130,-60),fx("campfire",-82,.2,24),light(-82,3,24,"#ff9a4a",30,2.4),hull(cyl(-82,24,5,1,"rock")),mod("Fire",-82,24),[lamp(x,z,22,r) for x,z,r in((-128,112,0),(-76,44,180),(-190,64,0),(-30,14,0))])
    m.hide("spot",-60,164,0,0,"Under the pines",(-60,8,190)) if 0 else m.hide("bush",-50,170,0,0,"Bush by the south fence")
    # east: sawmill, mine hill, chapel (red)
    m.add(cabin(168,-96,34,26,11,20,0,"DWDW"),cabin(104,-134,30,24,11,-12,0,"WDWD"),cabin(196,-24,28,24,11,80,0,"DBDW"),cabin(54,-92,30,24,11,-30,0,"WDWD"),hall(104,-46,46,28,13,0,0,"ODOB","wood","roof",12),kit.ladder_at(104,-46,48,30,0,0,14,"W",9),mod("Saw",104,-46),hull(box(104,-46,20,5,3.4,"wood")),logpile(142,-54,10),logpile(66,-46,0),pile(138,-24,90))
    m.hide("loft",174,-88,200,0,"Under the loft bed in the east cabin"); m.hide("spot",120,-52,0,0,"Behind the saw") if 0 else m.hide("crate",121,-39,180,0,"Crate in the sawmill"); m.hide("barrels",62,-116,-30,0,"Barrels behind the chapel cabin")
    m.add([hull(q) for q in(box(120,78,30,84,16,"rock"),box(88,60,34,24,16,"rock"),box(88,100,34,26,16,"rock"),box(152,60,34,24,16,"rock"),box(152,100,34,26,16,"rock"))] if 0 else [],
          hull(box(120,52,96,26,18,"rock"),box(120,106,96,26,18,"rock"),box(120,79,96,28,5,"rock",13)),mod("HillE",120,79),[light(x,10,79,"#ffb870",26,1.4) for x in(88,120,152)],barrier(104,79,90,1),crates(136,81,10),up(120,150,0,120,119,18,12,"snowp"),up(58,40,0,72,52,0,1,"path") if 0 else [])
    m.hide("crate",110,70,0,0,"Crate in the mine"); m.hide("rocks",96,108,180,18,"Rock den on the mine hill"); m.hide("tarp",150,104,-90,18,"Tarp on the mine hill")
    m.add(bank(140,-4,0),bank(70,-18,90),bank(46,-30,20),bank(84,-92,60),bank(30,-140,80),bank(60,18,40),bank(44,120,10),bank(190,40,80),pile(66,-66,60) if 0 else [],pile(40,60,20),pile(176,-140,-20) if 0 else [],rock(40,-160,1.1,30),rock(44,90,1,50),rock(204,120,1.1,10),logpile(196,90,70) if 0 else [],[tree(x,z,h) for x,z,h in((210,40,24),(200,70,28),(216,104,25),(196,150,27),(60,150,24),(150,156,26),(90,166,28),(40,150,24),(186,20,22),(226,-60,24),(140,-166,26),(80,-164,24),(28,-122,22),(216,-110,24),(36,-72,20),(30,30,21))],mod("Snowman",84,-74,-140),[lamp(x,z,22,r) for x,z,r in((128,-112,180),(76,-24,0),(190,-60,180),(30,-14,180))],hull(K.box(150,-14,8,4,3,"wood")) if 0 else [])
    m.hide("bush",66,140,0,0,"Bush by the east ramp"); m.hide("bush",220,0,0,0,"Bush at the east cabin"); m.hide("pipes",0,-30,0,-8,"Pipes on the ice") if 0 else m.hide("rocks",-6,20,90,-8,"Ice rocks under the bridge"); m.hide("crate",7,-36,-90,-8,"Crate on the ice")
    # ski lift from hill to hill (only to look at)
    m.add(mod("LiftCable"),[mod("Chair",x,z,-36,y) for x,z,y in((-40,-23,33.2),(-8,7,33),(26,2,33.4),(48,31,33.6))],[hull(cyl(x,z,2.2,20,"metal"))+[mod("LiftPole",x,z,-43 if i<1 else -36)] for i,(x,z) in enumerate(((-66,-34),(66,30)))])
    m.add(box(-240,0,2,360,60,"clear"),box(240,0,2,360,60,"clear"),box(0,-180,480,2,60,"clear",-8),box(0,180,480,2,60,"clear",-8))
    m.smokes=[(0,0,0),(0,-52,0),(0,52,0),(-104,18,0),(104,-20,0),(80,79,0)]
    m.areas=[("Blue camp",-206,150),("West village",-108,92),("Fire place",-82,24),("West hill",-120,-56),("Woods",-140,-140),("Stone bridge",0,0),("North bridge",0,-52),("South bridge",0,52),("River",0,110),("Sawmill",104,-46),("Mine",120,79),("Mine hill",120,112),("East village",130,-116),("Red camp",206,-150)]
    m.routes=[("Stone bridge",[(-140,110,0),(-82,34,0),(-20,0,0),(20,0,0),(82,-24,0),(150,-70,0)]),("North woods",[(-216,70,0),(-160,-10,0),(-60,-60,0),(-17,-52,0),(17,-52,0),(80,-70,0),(140,-116,0)]),("Mine and river",[(-120,160,0),(-24,86,0),(-9,60,-8),(0,20,-8),(9,-60,-8),(24,-88,0),(80,-114,0),(140,-150,0)])]
    m.hero=((-170,190,330),(0,0,0),54); m.views=[("On the stone bridge",(-40,8,10),(40,4,-10),75),("The west village",(-200,16,150),(-90,4,60),72)]
    m.text=("Three bridges and the ice below them. The hills see far, the cabins are warm and full of windows.","Snow storm."); m.pick=(1,2,3,4,5,6)
    return m
MAPS=[oil_rig,hydro_dam,airport,rocket_base,rail_yard,cargo_ship,frost_valley]

FURNITURE={
"Oil Rig":[("Kitchen",-80,59.4,12,3.4,2.6),("Pump",70,43,8,5,4),("Switchgear",72,45.4,6,7,1.8,180) if 0 else ("Workbench",70,26.6,9,3.2,2.4),("Workbench",-38,-46.2,10,3.2,2.6,180,6),("Desk",-34,-57.8,8,4.6,2.6,0,6)],
"Hydro Dam":[("Counter",-214,45,10,4,4,180,36),("Table",-200,33,8,3,4,0,36),("Desk",214,-28,10,4.6,3,180,36),("Workbench",208,-47.8,12,3.2,2.6,0,36),("Pump",-6,-67.4,7,5,3.4,0,36)],
"Airport":[("Counter",-100,-140,10,4,5),("Counter",20,-140,10,4,5),("Vending",22,-160,6.4,7.4,3),("Workbench",208,-156,14,6.5,3),("Workbench",168,-156,14,6.5,3),("Generator",222,-108,8,6,5,90),("Rack",-226,142.4,18,9,3,180),("Switchgear",-22,155.3,8,7.4,2.2,180)],
"Rocket Base":[("Workbench",-160,103,16,6.5,3,180),("Rack",-134,103,16,10,3,180),("Switchgear",-222.6,-79,2.6,7.6,8),("Pump",-122,-153.4,8,5,4),("Vending",230,96.6,6.4,7.4,2.6,180),("Bunk",196,92,9,6.4,4,90),("Bunk",203,92,9,6.4,4,90),("Table",214,84,8,3,4),("Kitchen",214,96.6,12,3.4,2.6,180)],
"Rail Yard":[("Vending",46,-152.6,6.4,7.4,2.6),("Workbench",-245,-42,2.8,6.5,12),("Rack",-245,-18,2.8,9,10),("Workbench",-224,142,14,6.5,2.8,180),("Rack",246.8,-60,3,10,26),("Rack",230,-60,4,10,14),("Desk",200.6,-105.2,5.6,4.6,2.4,0,17.4)],
"Cargo Ship":[("Kitchen",-166,-29.4,12,3.4,2.6),("Bunk",-178,-25,9,6.4,4,90),("Table",-168,-16,8,3,4),("Desk",-167.8,-9,3,4.6,9,0,13),("Desk",-167.8,9,3,4.6,9,0,13)],
"Frost Valley":[]}
CABINS=[(-168,96,34,26,11,20),(-104,132,30,24,11,-12),(-108,52,36,26,12,8),(-52,96,30,24,11,-30),(-196,24,28,24,11,80),(168,-96,34,26,11,200),(104,-134,30,24,11,168),(196,-24,28,24,11,260),(54,-92,30,24,11,150)]
def furnish(m):
    for f in FURNITURE[m.name]: k,x,z,w,h,d=f[:6]; m.add(put(k,x,z,w,h,d,*(f[6:]+(0,)*(8-len(f)))))
    if m.name=="Frost Valley":
        for i,(x,z,w,d,h,r) in enumerate(CABINS): r=r if x<0 else r-180; m.add(kit.at(x,z,r,0,[*put("Fireplace",w*.28,-d*.18,4.6,h,2.6,0),*put("Table",-w*.2,d*.2,7,3,3.6,0),*(put("Bunk",w*.5-3.8,d*.5-6.6,3.4,6.4,8) if i%3==1 else put("Kitchen",-w*.5+6.6,-d*.5+2.9,9,3.3,2.4))]))
    return m
MAPS=[(lambda f:(setattr(g:=(lambda:furnish(f())),"__name__",f.__name__),g)[1])(f) for f in MAPS]
