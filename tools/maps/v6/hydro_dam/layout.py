# runs inside edit(m); names of edit.py are known. x east, z south, y up
add=m.add; box,cyl,hc,ramp,up=K.box,K.cyl,K.hc,K.ramp,K.up
hb=lambda *a,**k:add(hull(box(*a,**k)))
M_=lambda n,*a,**k:add(mo(n if n.startswith(('Mesh','Soft')) else 'SoftHy'+n if n in HAND else 'Hy'+n,*a,**k))
flat=lambda *a,**k:m.flats.append(a)
def rails(x0,z0,x1,z1,y,skip=()):
    """steel handrail in pieces of about 13; skip = numbers of the pieces that stay open"""
    L_=math.hypot(x1-x0,z1-z0); n=max(1,round(L_/13)); r=math.degrees(math.atan2(-(z1-z0),x1-x0))
    for i in range(n):
        if i in skip: continue
        t=(i+.5)/n; x,z=x0+(x1-x0)*t,z0+(z1-z0)*t; M_('Rail13',x,z,r,y,sx=L_/n/13); add(hull(box(x,z,L_/n,.3,3.4,'rail',y,r)))
def ladder(*a,**k): add(K.ladder_at(*a,**k))
# --- rock between the levels ---------------------------------------------------------------------------------------
cliffs(m,-111,24,-111,79,90,0,18,1); cliffs(m,-111,94,-111,166,90,0,18,2,'BA'); cliffs(m,-160,20,-160,52,90,18,36,3); cliffs(m,-160,69,-160,166,90,18,36,4)
cliffs(m,115,89,115,24,-90,0,18,5); cliffs(m,115,168,115,104,-90,0,18,6,'BA'); cliffs(m,164,42,164,20,-90,18,36,7); cliffs(m,164,166,164,58,-90,18,36,8)
cliffs(m,-233,-70,-233,-19,90,34,52,11,'B'); cliffs(m,-233,20,-233,162,90,34,52,12,'BA'); cliffs(m,233,-19,233,-70,-90,34,52,13,'B'); cliffs(m,233,162,233,20,-90,34,52,14,'BA') # rim
cliffs(m,-160,-14,-160,-56,90,12,36,9,'D'); cliffs(m,164,-56,164,-14,-90,12,36,10,'D')
# --- the dam ---------------------------------------------------------------------------------------------------------
hb(0,0,326,24,40,'concrete',-4); hb(0,14.8,326,6,25,'concrete',-6); hb(0,14,326,4.6,7,'concrete',19); hb(0,13.2,326,3.2,6,'concrete',26)
M_('DamMid',0,0)
for i in range(5):
    for s in(-1,1): x=s*(18+14.5+29*i); M_('DamSec',x,0); hb(x,18.6,4.6,5,17,'concrete2',-3); hb(x,17.4,4.6,4.2,17,'concrete2',14)
for i in range(16): M_('RoadSec',-231+462*(i+.5)/16,0,0,36,sx=462/16/29)
for i in range(8): # low walls along the road, one piece each side is an open railing
    for s in(-1,1):
        x=s*(44+14.5*(i+.5))
        for z in(-11.4,11.4):
            if (i==4)==(z*s>0) and i in(4,): M_('Rail13',x,z,0,36,sx=14.5/13); hb(x,z,14.5,.3,3.4,'rail',36)
            else: M_('Parapet',x,z,0 if z>0 else 180,36); hb(x,z,14.5,1.2,3.4,'concrete2',36)
for x in(-17,17): M_('Parapet',x,11.4,0,36,sx=13.6/14.5); hb(x,11.4,13.6,1.2,3.4,'concrete2',36)
M_('Parapet',0,-11.4,180,36,sx=26/14.5); hb(0,-11.4,26,1.2,3.4,'concrete2',36)
for x in(-34,0,34):
    add(hull(K.at(x,0,0,36,[box(0,-9.6,16,3,16,'concrete2'),box(0,9.6,16,3,16,'concrete2'),box(0,0,18,22,5.4,'yellow',16),box(0,0,12,14,5,'metal',21.4)])),light(x,50,0,'#ffe2b0',22,1)); M_('GateTower',x,0,0,36)
for x,r in((-150,0),(150,180),(-52,0),(52,180)): add(P1.lamp(x,-9,22,r,36))
# road works
add(P1.box_truck(-96,-3,180,'light',36),P1.barrier(-126,3,90,2,36),P1.barrier(122,-3,90,2,36)); m.hide('spot',-94,-3,-90,38.8,'In the truck on the dam road')
M_('CraneTruck',92,3.6,0,36); hb(92,3.6,26,7.6,4,'cargo',36); hb(101,3.6,7,7.6,9,'cargo',36); hb(86,3.6,12,5,7,'cargo',36)
P1.hide  # barrels stay beside the lorry
m.hide('barrels',71,5,180,36,'Barrels by the crane lorry'); M_('GatePart',56,3.4,6,36); hb(56,3.4,10,3,5.4,'wood',36,6)
# inspection gallery half way up the wall
hb(0,22.8,236,14.6,1.6,'grate',16.4)
for i in range(9): M_('Gallery',-118+236*(i+.5)/9,22.8,0,18,sx=236/9/26)
rails(-118,29.8,-77,29.8,18); rails(-55,29.8,-15,29.8,18); rails(-15,29.8,15,29.8,18,(1,)) ; rails(15,29.8,118,29.8,18)
hb(-66,31.1,16,2.6,1.2,'grate',15.8); M_('Step16',-66,31.1,0,17)
for x,n in((-72,'Manifold'),(-40,'Manifold'),(44,'Manifold'),(84,'Manifold')): M_(n,x,18.2,0,18); hb(x,18.2,5,3.4,7,'metal',18)
for x in(-104,-14,74): M_('SteelDoor',x,15.9,0,18)
m.hide('vent',-84,24.4,-90,18,'Vent box on the gallery'); hb(-87.6,24.4,.8,5.6,6.2,'metal',18); m.hide('crate',106,24.9,-90,18,'Crate on the gallery')
for x in(-90,-30,30,90): add(light(x,24,17,'#ffe9c4',20,.9))
# spillway
add(hull(ramp(0,45,34,36,11,'concrete',-5,0),box(0,22.5,34,9,6,'concrete',0),box(-18.5,43,3,40,19,'concrete2',-6),box(18.5,43,3,40,19,'concrete2',-6))); M_('Spillway',0,43,0,0); M_('SoftFlow',0,43,0,0); add(P2.fx('spray',0,-2,66,1.6))
# --- lake platform ---------------------------------------------------------------------------------------------------
hb(0,-58,56,34,3,'concrete',33); add(hull([cyl(x,z,6,42,'concrete2',-8) for x in(-20,20) for z in(-49,-68)])); M_('IntakeDeck',0,-58,0,36)
for x in(-18,18): hb(x,-26.4,9,30.2,1.4,'grate',34.6); M_('Gangway',x,-26.4,0,36); [hb(x+s*4.3,-26.4,.3,30.2,3.4,'rail',36) for s in(-1,1)]
def house(n,x,z,w,d,h,y,sides,dw,r=0,c='wall'): add(hull(K.at(x,z,r,y,K.hall(0,0,w,d,h,0,0,sides,c,'roof',dw)))); M_(n,x,z,r,y)
house('IntakeHouse',0,-62,24,18,12,36,'WDWD',8); ladder(0,-62,26,20,0,36,49,'S',8); add(light(0,46,-62,'#ffdca8',24,1))
M_('RakeGantry',-21,-66,0,36); add(hull(K.at(-21,-66,0,36,[box(a*4.4,b*6,1,1,14,'yellow') for a in(-1,1) for b in(-1,1)]+[box(0,0,10,13,3,'yellow',13)])))
rails(-28,-74.8,28,-74.8,36,(2,)); rails(-28,-41.2,-22.6,-41.2,36); rails(-13.4,-41.2,13.4,-41.2,36); rails(22.6,-41.2,28,-41.2,36); rails(27.8,-41.2,27.8,-74.8,36); rails(-27.8,-41.2,-27.8,-57.6,36); rails(-27.8,-63.2,-27.8,-74.8,36)
ladder(0,-58,56,34,0,26.6,36,'W',-2.4); M_('Pier',-32,-60.4,0,26.6); hb(-32.6,-60.4,7,12,1,'wood',25.6)
m.hide('power',6,-65,-90,36,'Between the switch cabinets'); m.hide('tarp',23,-66,-90,36,'Tarp on the lake platform')
for i in range(15): x=-196+28*i; M_('LogBoom',x,-122+5*math.sin(i*.9),6*math.cos(i*.9),26)
# --- west hill: tunnel, visitors (blue) ---------------------------------------------------------------------------------
for s in(-1,1): M_('Tunnel',s*230,0,-90*s,36); add(hull(K.at(s*230,0,-90*s,36,[box(-13,-1.5,10,5,20,'stone',-1),box(13,-1.5,10,5,20,'stone',-1),box(0,-1.5,16,5,7,'stone',12),box(0,-9,18,1,14,'metal',-1),box(-8.6,-5,1,9,14,'stone',-1),box(8.6,-5,1,9,14,'stone',-1),box(0,-6,18,10,1,'stone',12)]))); hb(s*234,0,12,18,1,'road',35)
house('Lodge',-208,38,36,26,13,36,'DWWB',12); ladder(-208,38,38.6,28.6,0,36,50,'N',13); add([light(-208+a,45,38,'#ffd9a0',28,1) for a in(-9,9)])
add(P1.put('Counter',-214,45,10,4,4,180,36),P1.put('Table',-200,33,8,3,4,0,36)) if hasattr(P1,'put') else add(MM.put('Counter',-214,45,10,4,4,180,36),MM.put('Table',-200,33,8,3,4,0,36))
M_('Coach',-184,-22,90,36); hb(-184,-22,8.4,23.4,9.1,'cargo2',36); ladder(-184,-22,23.4,8.4,90,36,45.1,'W')
M_('Runner',-180,24,0,36); hb(-180,24,7,7,7,'metal',36); m.hide('bush',-222,-24,0,at0(-222,-24),'Bush behind the coach')
for x,z,r in((-214,-49,180),(-200,-52,180)): M_('Telescope',x,z,r,36)
M_('Infoboard',-194,-14,-60,36); M_('Bench',-206,-49.5,180,36); M_('Bench',-196,21.4,0,36); M_('Bench',-212,21.4,0,36)
P1.barrier; add(P1.barrier(-172,13,0,1,36))
# --- east hill: tunnel, workshop (red) -----------------------------------------------------------------------------------
house('Workshop',214,-38,34,26,13,36,'WWDB',12); ladder(214,-38,36,28,0,36,50,'W',-9); add([light(214+a,46,-38,'#ffd9a0',28,1) for a in(-8,8)],MM.put('Desk',214,-28,10,4.6,3,180,36),MM.put('Workbench',208,-47.8,12,3.2,2.6,0,36))
M_('SiteCabin',186,26,90,36); hb(186,26,8.4,23.4,9.1,'yellow',36); m.hide('rocks',222,58,180,at0(222,54)+.1,'Rocks at the edge of the forest')
M_('Boat',186,-34,80,36); hb(186,-34,5.6,16,4.6,'light',36,-10); M_('StopLogs',200,24,30,36); hb(200,24,9,6,4,'metal',36,30); M_('Drum',194,-14,0,36); hb(194,-14,2.2,2.2,3.2,'rust',36); add(P2.fx('barrel',194,39.2,-14,1)); add(P1.barrier(178,14,0,1,36))
# --- terraces ------------------------------------------------------------------------------------------------------------
for x,z,r in((139,112,14),(146,126,-20)): M_('PipeSeg',x,z,r,at0(x,z)); add(hull(K.at(x,z,r,at0(x,z),[box(s*4.1,0,.8,14,5,'metal',1.2) for s in(-1,1)]+[box(0,0,6,14,.8,'metal',7),box(0,0,6,14,.5,'metal',0)])))
M_('Pylon2',150,142,20,at0(150,142)); M_('Pylon2',-98,134,0,at0(-98,134)); [add(hull(K.at(x,z,r,at0(x,z),[box(a*6.2,b*6.2,1.4,1.4,9,'metal') for a in(-1,1) for b in(-1,1)]))) for x,z,r in((150,142,20),(-98,134,0))]
M_('Bench',-122,108,90,at0(-122,108)); M_('Infoboard',-121,118,100,at0(-121,118)); M_('PicnicTable',-130,113,20,at0(-130,113)); hb(-130,113,6,5,2.8,'wood',at0(-130,113),20)
# --- power house ------------------------------------------------------------------------------------------------------------
add(hull(K.at(-66,52,0,0,[box(0,-18.3,72,1.4,15,'brick')]+[box(x,18.3,2.4,1.4,15,'brick') for x in(-34.8,-23.2,-11.6,0,11.6,23.2,34.8)]+[box(0,18.3,72,1.4,3.4,'brick'),box(0,18.3,72,1.4,5,'brick',10)]+[box(s*35.3,z,1.4,w,15,'brick') for s in(-1,1) for z,w in((-16.5,5),(0,5),(16.5,5))]+[box(s*35.3,0,1.4,38,4,'brick',11) for s in(-1,1)]))); hb(-66,52,71,37,.5,'floor',-.4); hb(-66,52,74,40,1.2,'roof',15.8); M_('PowerHouse',-66,52)
for x in(-84,-58,-36): add(hull(cyl(x,48,13,2,'cargo2'),cyl(x,48,11.4,7.4,'cargo2'),cyl(x,48,5,11.5,'yellow'))); M_('Generator2',x,48,{-84:0,-58:40,-36:90}[x]); M_('Penstock',x,24,0,0); add(hull(hc(x,25.5,16,6,'metal',7,90)))
ladder(-66,52,74,40,0,0,17,'S',31); m.hide('power',-46,64,180,0,'Switch cabinets behind the last turbine'); m.hide('vent',-68,62,180,17,'Air vent on the power house')
M_('RoofUnit',-50,56,0,17); hb(-50,56,10,8,4,'metal',17); M_('RoofUnit',-86,60,90,17); hb(-86,60,8,10,4,'metal',17); add(MM.put('Desk',-66,64,8,4,4,180,0)); [M_('Skylight',x,44,0,17) or hb(x,44,12,5,1.8,'glass',17) for x in(-90,-66,-42)]
add([light(x,12,54,'#ffe2b0',34,1) for x in(-86,-60,-38)])
# --- switchyard --------------------------------------------------------------------------------------------------------------
for x,z in((44,50),(68,50),(44,78),(68,78)): M_('Transformer2',x,z,0 if z<60 else 180); add(hull(box(x,z,11,8,8,'metal'),box(x,z,13,3,6,'dark',1)))
M_('FireWall',56,64,0,0); hb(56,64,18,1.6,9,'concrete2')
for z in(38.6,90): M_('Portal',56,z); add(hull(box(33,z,2,2,24,'metal'),box(79,z,2,2,24,'metal')))
for x,z in((32.8,58),(32.8,70),(79.6,58),(79.6,70)): M_('Breaker',x,z); hb(x,z,3,3,8,'metal')
add(P1.fence(30,38,30,92),P1.fence(82,38,82,64),P1.fence(30,94,64,94)); m.hide('spot',56,78,0,0,'Between the transformers',(56,10,104)); m.hide('barrels',38,106,150,0,'Barrels at the yard fence'); add(P2.fx('sparks',79.6,8.4,70,.8))
M_('SoftWires',0,0)
# --- river valley -------------------------------------------------------------------------------------------------------------
hb(0,112,48,12,1.4,'wood',-1.2); [hb(0,112+s*5.8,48,.6,3.4,'rail',.2) for s in(-1,1)]; M_('TrussBridge',0,112,0,.2)
add(P1.box_truck(-72,104,20,'yellow',at0(-72,104))); m.hide('spot',-70,105,-70,2.8,'In the yellow truck'); m.hide('bush',-86,154,0,at0(-86,154),'Bush in the pines'); m.hide('rocks',54,126,200,at0(54,122)+.1,'Rock den by the river'); m.hide('bush',94,136,0,at0(94,136),'Bush on the east bank')
M_('GaugeHut',68,111.5); hb(68,111.5,23.4,8.4,9.1,'stone'); ladder(68,111.5,23.4,8.4,0,0,9.1,'S',4.6,.55)
M_('Camp',-38,128,0,at0(-38,128)); add(P2.fx('campfire',-38,at0(-38,128)+.1,128,1)); M_('Tent',-50,133,60,at0(-50,133)); hb(-50,133,8,9,4,'tarp',at0(-50,133),60); M_('Canoe',-24,131,70,at0(-24,131)); hb(-24,131,2.6,11,1.8,'wood',at0(-24,131),70); M_('LogPile',-92,104,80,at0(-92,104)); hb(-92,104,5.6,13.6,4.6,'wood',at0(-92,104),80)
# rocks
for n,x,z,r,s in(('A',-33,101,30,.8),('B',33,139,10,1),('C',-100,100,60,.8),('B',104,121,-40,.9),('A',-228,-46,40,1.1),('B',-222,-52,120,1),('A',228,42,-30,.9),('C',-216,112,20,1),('B',216,118,60,1.2),('A',-146,132,10,1),('B',128,132,80,1),('C',-60,146,140,.8),('B',26,86,200,.6),('B',-25,84,20,.6),('A',-172,-66,60,1),('B',206,-66,10,1.1),('A',174,-68,100,.9),('B',-208,-70,30,1.2),('C',100,146,0,.9),('A',108,90,15,.7),('A',-104,74,70,.7),('A',-46,143,30,.8),('A',-59,140,120,.9),('B',-63,152,100,.9)): M_('MeshBoulder'+n,x,z,r,at0(x,z)-.7*s,s=s); add(hull(cyl(x,z,dict(A=10,B=8,C=5.6)[n]*s,dict(A=5.6,B=4,C=7)[n]*s,'rock',at0(x,z)-.7*s)))
m.firs=[(-226,96,26),(-206,146,30),(-184,150,24),(-232,146,28),(-180,108,22),(186,84,24),(222,104,29),(214,146,26),(230,150,30),(182,150,22),(-150,150,22),(-126,146,20),(-144,122,24),(130,150,22),(130,106,20),(-226,66,22),(-176,74,20),(228,-62,20),(178,-58,20),(-74,122,21),(-69,142,24),(-78,148,22),(60,148,23),(80,138,20),(104,154,22),(32,124,18),(-30,94,18),(-88,122,22),(-96,150,24),(92,116,21),(28,148,20),(-198,86,24),(-222,122,28),(-190,132,26),(196,110,25),(188,128,27),(228,126,24),(210,88,22),(-140,96,18),(142,92,18)]
S_=P2.sign; add(S_('HYDRO ONE',-66,12.4,71.9,0,26,2.6,'#ffffff','#1d5fbf'),S_('DAM 1',0,53.8,11.8,0,9,2.4,'#2b2e3b','#f2c230'),S_('DANGER  HIGH VOLTAGE',56,5,94.4,0,12,2,'#2b2e3b','#f2c230'),S_('VISITORS',-208,47.4,51.8,0,12,1.8,'#ffffff','#3f6d58'))
add(box(0,0,24,6,2,'concrete',2)) # one plain part inside the dam: the tools need at least one

# wooden lookouts in the south forest, one per hill
for x,z,r in((-208,128,0),(206,130,0)):
    y=at0(x,z)-.1; M_('Lookout',x,z,r,y); add(hull([box(x+a*4.2,z+b*4.2,.8,.8,9,'wood',y-1) for a in(-1,1) for b in(-1,1)],box(x,z,10,10,.8,'wood',y+8.2),[box(x,z+s*4.8,10,.3,3,'rail',y+9) for s in(1,)],[box(x+s*4.8,z,.3,10,3,'rail',y+9) for s in(-1,1)])); ladder(x,z,10,10,0,y,y+9,'N',0)
