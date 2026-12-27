"""Airport v6: whole layout new, same spawns / routes / hides / smokes / ladders. Models: build_air.py, build_bld.py -> models.pkl (some copied from rocket_base). Ground: Terrain."""
import sys, math, numpy as np; sys.path.insert(0,'/root/mp')
from maps2 import *; import maps2 as MM, props, props2 as P2, props3 as P3, kit as K, terra, natural, v6, core
from ml import Ry; tree=props.tree
nature=False
B_,C_=v6.box,v6.cyl
SOLID={'SoftBlast24':[B_(0,y,3.6*(1-(y+1.1)/11)**1.9-1.5,24,2.2,.7+1.5*(1-y/11)) for y in(0,2.2,4.4,6.6,8.8)]+[B_(x,0,-3.6,.5,3,4) for x in(-11,0,11)]}
FLOORS=[(-48,-146,150,34,.14),(186,-132,92,54,.1),(-224,130,44,30,.1),(-22,150,20,16,.17)]
def ob(n,x,z,r=0,y=0,c='white',s=1,hu=()):    # one model + its simple collision (in the model's own axes)
    s=s if isinstance(s,tuple) else (s,s,s); return hull(at(x,z,r,y,list(hu)))+[mod(n,x,z,r,y,c,*s)]
def walls(x,z,w,d,h,sides,dw=12): return hull(MM.props._hall(x,z,w,d,h,0,0,sides,'concrete','roof',dw))
CARS=['#c9ccd0','#2f4f7a','#8a2f2a','#3b3f45','#e6e4dc','#4f6f5a','#b98a3a']
def car(x,z,r,i): return ob(['SoftCarA','SoftCarB','SoftVan'][i%3],x,z,r,0,CARS[(i*5)%7],hu=[box(0,0,12.8,5.7,3.2,'metal',.4),box(-1,0,8.4,5,2.6 if i%3<2 else 3.2,'metal',3.4)])
UL=[box(0,0,7.6,6.4,7.3,'metal')]; TUG=[box(0,0,12.8,7,3.4,'yellow'),box(-1.1,0,6,6.2,3,'yellow',3.2)]
def airliner(x,z,r,c,stairs=(1,1),drop=None):
    """collision of kit.plane + new outside; both seat rows, tail and nose fit the new model"""
    P=[p for p in plane(0,0,0,c,0,stairs) if not(p['s']=='box' and (p['w']==84 or p['c']=='seat' or (p['y']==12 and p['d']==14) or (p['y']==19 and p['h']==16) or p['c']=='glass'))]
    for p in P:
        if p['s']=='mod' and p['m']=='Plane': p['m']='SoftAirliner'
    E=[box(0,0,84,7,2,'light',4.2),box(0,0,84,10,3.6,'light',6.1)]+[box(a-.1,s*3.65,2.6,2.4,3,'seat',10) for a in range(-22,18,9) for s in(-1,1)]+[box(-4,s*3.3,51,1.8,1.6,'light',15.6) for s in(-1,1)]+[box(-52.6,s*9.5,6.4,15,.9,'light',14.8) for s in(-1,1)]+[box(-50,0,15,1.2,8,'light',18.6),box(-54.5,0,9,1,11,'light',26.6),box(-52,0,14,6.4,7,'light',11.5),box(53,0,6,7,7,'light',6)]+[box(-7.6,s*50,5,1,4.6,'light',8.4) for s in(-1,1)]+[box(-39,s*3.4,2.4,3.2,7.6,'light',10) for s in(-1,1)]
    P+=hull(E); 
    if drop: P=[p for p in P if not drop(p)]
    return at(x,z,r,0,P)
def edit(m):
    props.THEME[0]='grey'; MM.CUR[0]=m.name; m.P=[]; m.hides=[]; W_=lambda *a,**k:box(*a,**k)
    m.add(box(37,0,2,2,1,'dark',-9,deco=True))
    # ---- terminal ---------------------------------------------------------------------------------
    m.add(walls(-48,-146,150,34,20,"XDOD",14),mod('SoftTerminal',-48,-146),kit.ladder_at(-48,-146,152,36,0,0,21,"E",-12)); OPEN=(1,3,5,7,8,10); G=[]
    for i in range(12):
        a=-123+12.5*i+6.25; near=-101<a<-67
        if i in OPEN: G+=[box(a,-129.7,12.5,1.2,10,'glassw',9.9)] if not near else []
        else: G+=[box(a,-129.7,12.5,1.2,19 if not near else 8.8,'glassw')]
    m.add(hull(G,[box(a,-129.7,1.4,1.8,20 if not -90<a<-78 else 9,'white') for a in [-123+12.5*i for i in range(13)]],box(-95.6,-129.7,11.6,1.2,10,'glassw',9.9),box(-73.8,-129.7,9.2,1.2,10,'glassw',9.9),[cyl(x,-146,2.4,12,'white') for x in(-96,-48,0)],[box(-48+x,-146,18,7,2.6,'white',21) for x in(-48,-10,28)],[box(-48+x,-146+z,6,5,3.4,'white',21) for x,z in((52,-6),(60,-6),(-66,6))]))
    m.add([light(x,17,-146,'#fff0d8',36,.8) for x in(-104,-64,-24,16)])
    m.add([box(x,-150,14,3,3,"seat") for x in(-108,-80,-30,8)],[box(x,-134.5,14,3,3,"seat") for x in(-54,8)],box(-60,-140,10,5,4,"wood"),box(-4,-140,10,5,4,"wood"),up(12,-154,0,-14,-154,10,7,"stairs",False),landing(-62,-160,-14,-148,10,[(-46,-148,-14,-148),(-62,-160,-14,-160)],[(-15.4,-149.2),(-38,-149.2)]),landing(-89,-160,-62,-148,10,[(-79,-148,-62,-148),(-89,-160,-62,-160),(-89,-160,-89,-148)],[(-64,-149.2)]),landing(-89,-148,-79,-128.4,10.14,[(-89,-148,-89,-128.4),(-79,-148,-79,-128.4)],[(-88,-138),(-80,-138)]))
    m.add(hull(at(-84,-108.3,0,0,[box(0,0,10.4,40.2,1.2,"light",9),box(0,0,10.8,40.4,1,"light",17.2),box(-4.9,0,.6,40,7,"light",10.2),*[box(4.9,(a+b)/2,.6,b-a,h,"light",y) for a,b in((-20,11),(18,20)) for h,y in((2.6,10.2),(1.8,15.4))],*[box(4.9,z,.6,1.2,2.6,"light",12.8) for z in(-11.6,-4,3.6,10.4,18.6)],box(0,19.7,9.2,.6,2.6,"light",10.2),box(0,19.7,9.2,.6,1.8,"light",15.4),box(7,14.5,3.8,8.4,1.2,"dark",9),box(7,14.5,3.8,8.8,.9,"dark",17.2),box(7,10.6,3.6,.6,7,"dark",10.2),box(7,18.4,3.6,.6,7,"dark",10.2),box(0,12,4,4,9,"dark"),box(0,-12,3,3,9,"dark")])),mod("JetBridge",-84,-108.3),light(-84,16,-109,"#fff0d0",26,.8))
    m.hide("spot",-84,-104,0,10.2,"In the passenger bridge",(-62,18,-98)); m.hide("vend",-30,-157.6,0,0,"Snack machines under the balcony")
    for f in MM.FURNITURE[m.name]:
        k,x,z,w,h,d=f[:6]; x=-233 if k=='Rack' else x; m.add(put(k,x,z,w,h,d,*(f[6:]+(0,)*(8-len(f)))))
    # ---- the two airliners, everything round them has its place -----------------------------------------
    m.add(airliner(-69.2,-67.8,90,'light',drop=lambda p:(p.get('m')=='AirStair' or p['s']=='ramp') and p['z']<0),airliner(34,2,-18,'light2'))
    m.hide("spot",26,-1,-18,10,"In the cabin of the big plane",(60,20,34)); m.hide("spot",-69.2,-52,0,10,"In the cabin at the gate",(-40,18,-36))
    BE=[box(-1,0,13,5.2,2.6,'yellow'),ramp(0,.7,3.2,18,7.2,'grate',2,-90)]
    m.add(ob('SoftBelt',-53,-86,180,hu=BE),mod('BagTrain',-24,-97,0),hull(at(-24,-97,0,0,[box(8,0,8,6,5,"cargo2"),*[box(-3-i*9,0,7,5,6.4,"wood") for i in range(4)]])),ob('SoftGpu',-54,-112,200,hu=[box(0,0,8,4.4,4.4,'white')]),[mod('SoftChocks',-69.2,z,90) for z in(-105.8,)],[mod('SoftCone',x,z,0) for x,z in((-120,-58),(-18.5,-58),(-69,-128),(-46,-66),(-92,-66),(-64,-6),(-74,-6))])
    L=lambda u,v:(34+K.turn(u,v,-18)[0],2+K.turn(u,v,-18)[1])
    m.add(ob('SoftBelt',*L(17,-15.6),-108,hu=BE),ob('SoftUld',*L(17,-31),72,hu=UL),ob('SoftUld',*L(8.5,-33),66,hu=UL),ob('SoftTug',*L(66,0),162,hu=TUG),ob('SoftGpu',*L(44,12),-30,hu=[box(0,0,8,4.4,4.4,'white')]),[mod('SoftCone',*L(u,v)) for u,v in((-10,52),(-10,-52),(8,24),(8,-24),(-62,3),(-62,-3))])
    m.add(fuel_truck(12,-74,90),mod("SpareEngine",-8,-50,30),hull(hc(-8,-50,9,5,"metal",0,30)),ob('SoftDock',-20,-46,30,hu=[box(0,0,8,5,.5,'yellow',8.6),*[box(a*3.7,b*2.2,.5,.5,8.6,'yellow') for a in(-1,1) for b in(-1,1)]])); m.hide("tarp",10,-52,90,0,"Tarp by the spare engine")
    m.add(crates(20,-44,15))
    # waiting dollies and tug between tower and gate, hut of the ground power, stair truck
    m.add(ob('SoftTug',-108,-14,-8,hu=TUG),ob('SoftUld',-119.5,-13,-8,hu=UL),ob('SoftUld',-128.5,-14,-8,hu=UL),ob('SoftUld',-137.5,-15.4,-8,hu=UL),crates(-104,4,0),ob('SoftEquipHut',-60,42,0,hu=[box(0,0,13,9,8.5,'concrete')]),ob('SoftUld',-128,30,90,hu=UL),ob('SoftUld',-128,39,90,hu=UL),ob('SoftBelt',-116,34,90,hu=BE),mod("StairTruck",100,40,0),hull(box(100,40,10,7,3,"yellow",1.4)),[dict(p,hull=True,c="stairs") for p in at(100,40,0,0,[ramp(-13,0,7,16,9.6,"yellow",0,-90)])],ob('SoftVan',62,42,8,0,'#e8b12c',hu=[box(0,0,12.8,5.7,6.4,'metal',.4)]),crates(120,14,0))
    # ---- control tower --------------------------------------------------------------------------------
    m.add(hull(cyl(-168,-52,16,40,"white"),cyl(-168,-52,30,2,"concrete2",24),cyl(-168,-52,26,1.4,"concrete2",40),cyl(-168,-52,22,9,"glass",41.4),cyl(-168,-52,27,1.4,"roof",50.4),cyl(-168,-52,23.4,9.3,'concrete')),mod("Tower",-168,-52),mod('SoftTowerHouse',-168,-52),up(-190,-20,0,-190,-60,13,8,"stairs",False),
          landing(-194,-76,-186,-60,13,[(-194,-76,-194,-60),(-194,-76,-186,-76),(-186,-68,-186,-60)],[(-192.6,-74.6),(-192.6,-61.4)]),up(-186,-72,13,-151,-72,13,8,"grate"),landing(-151,-76,-143,-65,13,[(-151,-76,-143,-76),(-143,-76,-143,-65)],[(-144.4,-74.6)]),
          up(-147,-65,13,-147,-39,26,8,"stairs",False),landing(-166,-39,-143,-30,25.94,[(-166,-30,-143,-30),(-143,-39,-143,-30),(-166,-36,-166,-30),(-160,-39,-151,-39)],[(-144.4,-31.4),(-158,-31.4)]))
    m.hide("spot",-179,-60,90,0,"Under the tower stairs",(-196,9,-82))
    # ---- hangar: small jet in repair ---------------------------------------------------------------------
    m.add(walls(186,-132,92,54,34,"XBOX"),mod('SoftHangar',186,-132),kit.ladder_at(186,-132,94,56,0,0,35,"W",12),hull([box(186+s*a,-105+o+.45,11,1.1,29.6,'metal') for s in(-1,1) for a,o in((38.8,.8),(32.6,2.4))],[box(192,-132+z,64,5.4,2.6,'metal',35) for z in(-14,2,18)],[box(186+x,-133,.9,50,5,'metal',28.6) for x in(-30.6,-15.3,0,15.3,30.6)],[box(186+x,-157.2,1.2,1.1,29,'metal') for x in(-30.6,-15.3,0,15.3,30.6)]))
    m.add([light(x,26,-130,'#fff0d8',46,.9) for x in(162,210)])
    m.add(hull(at(168,-131,0,0,[hc(0,0,34,8,"white",2.6),box(18.5,0,4,5,4.6,"glass",4),box(0,0,9,50,1,"white",9.4),box(-15,0,6,18,.8,"white",15),box(-16,0,7,1,7,"cargo",9),hc(5,12,7,3.4,"dark",6.6),hc(5,-12,7,3.4,"dark",6.6),box(3,5,1,1,3,"dark"),box(3,-5,1,1,3,"dark"),box(14,0,1,1,3,"dark")])),mod("Jet",168,-131,0,0,"#2f7fc8"),ob('SoftDock',156,-117,0,hu=[box(0,0,8,5,.5,'yellow',8.6),*[box(a*3.7,b*2.2,.5,.5,8.6,'yellow') for a in(-1,1) for b in(-1,1)]]))
    m.add(put("Rack",145,-128,5,10,20),crates(218,-146,0),hull(box(196,-142,14,8,1.4,"yellow",9),box(190,-142,1,7,9,"yellow"),box(202,-142,1,7,9,"yellow")),mod("WorkStand",196,-142),fuel_truck(150,-86,0,"cargo"),barrier(212,-90,0,3),ob('SoftTug',122,-92,90,hu=TUG))
    m.hide("crate",228,-120,-90,0,"Crate at the back of the hangar"); m.hide("spot",196,-142,0,0,"Under the work platform",(180,8,-116))
    # ---- cargo yard: containers in rows, fence with openings --------------------------------------------
    m.add(container(98,-56,90,"cargo"),container(107,-56,90,"cargo2"),container(107,-56,90,"yellow",9.1),kit.ladder_at(98,-56,23.4,8.4,90,0,9.1,"N",7),kit.ladder_at(107,-56,23.4,8.4,90,0,18.2,"S",-6),container(84,-24,10,"cargo2",.16,True),container(126,-58,90,'light'),ob('SoftUld',118,-34,0,hu=UL),ob('SoftUld',108,-34,0,hu=UL)); m.hide("spot",82,-24,-80,0,"In the open cargo container"); m.hide("crate",128,-28,100,0,"Hollow crate in the cargo row")
    for x,z,r in((98,-78,0),(118,-78,0),(140,-68,90),(140,-48,90)): m.add(ob('SoftFence20',x,z,r,hu=[box(0,0,20,.5,8.4,'dark')]))
    # ---- fire station -------------------------------------------------------------------------------------
    m.add(walls(-224,130,44,30,16,"OWXB"),mod('SoftFireStation',-224,130),kit.ladder_at(-224,130,46,32,0,0,17,"S",12),hull(box(-224,115.7,2,2,14,'concrete'),box(-224,115.7,44,1.6,3.4,'concrete',12.6),box(-240,138,7,7,13,'brick',17),box(-218,134,6,4.4,2.6,'white',17),box(-213.4,142.6,15.4,1.8,7,'cargo')),[light(x,14,130,'#fff0d8',30,.8) for x in(-234,-214)],ob('SoftPickup',-213,127,90,0,'#b8281c',hu=[box(0,0,17,6.6,3.4,'metal',.6),box(1.4,0,6.6,6.2,3,'metal',4)]))
    m.add([dict(p,m='SoftFireEngine') if p.get('m')=='Truck' else dict(p,c='metal') if p['s']=='ramp' else p for p in box_truck(-196,74,-60,"cargo")],ob('SoftPickup',-214,56,20,0,'#c9302a',hu=[box(0,0,17,6.6,3.4,'metal',.6),box(1.4,0,6.6,6.2,3,'metal',4)]),barrier(-186,110,90,1)); m.hide("spot",-196,75,-150,2.8,"In the fire engine")
    # ---- channel: wall in the north, grass bank in the south, two bridges ------------------------------
    m.add([mod('SoftChannel24',-132+24*i,62) for i in range(12)],hull([box(-132+24*i,59.8,24,4.6,9.2,'concrete',-9) for i in range(12)]))
    for x in(-70,48): m.add(ob('SoftCulvert',x,71,hu=[box(0,0,20,34,1.2,'concrete',-1.05)]+[box(s*9.4,0,1.2,34,3.4,'rail',.1) for s in(-1,1)]))
    m.hide("pipes",-20,66,0,-7,"Pipes in the channel"); m.hide("spot",48,69,90,-7,"Under the channel bridge",(26,-1,69))
    # ---- fuel farm ------------------------------------------------------------------------------------------
    m.add(tank(-112,146,24,18,"white",0,180),tank(-82,150,20,18,"white",0,180),tank(-140,152,18,14,"white",0,180),pipes_over(-70,150,-36,150,10,2),hall(-22,150,20,16,11,0,0,"DWXB","yellow","roof",9),kit.ladder_at(-22,150,22,18,0,0,12,"E",4),ob('SoftPumps',-48,136,180,hu=[box(0,0,17,9,.5,'concrete'),box(0,0,18,10,.6,'white',8.9),*[box(x,0,2.6,5.4,3.4,'metal') for x in(-5,0,5)],*[box(a*7.4,b*3.4,.6,.6,9,'dark') for a in(-1,1) for b in(-1,1)]]),fuel_truck(-20,131,0,'yellow'))
    for x,z,r in((-150,130,0),(-130,130,0),(-84,130,0),(-160,140,90),(-160,160,90),(-64,164,90)): m.add(ob('SoftBund20',x,z,r,hu=[box(0,0,20,1.4,2.7,'concrete')]))
    m.hide("barrels",-96,137.6,180,0,"Between the fuel tanks")
    # ---- road works on the taxiway, east end -----------------------------------------------------------------
    m.hide("barrels",163,116,-30,0,"Barrels at the road works"); m.add([mod('BarrierRed' if i%2 else 'BarrierWhite',x,z,r) for i,(x,z,r) in enumerate(((146,104,90),(146,111,90),(146,118,90),(152,99.6,0),(159,99.6,0),(180,108,90),(180,115,90)))],hull([box(x,z,6.2,1.9,3.4,'cargo',0,r) for x,z,r in((146,104,90),(146,111,90),(146,118,90),(152,99.6,0),(159,99.6,0),(180,108,90),(180,115,90))]),ob('SoftGpu',154,120,15,hu=[box(0,0,8,4.4,4.4,'white')]),ob('SoftPickup',172,100,4,0,'#e8b12c',hu=[box(0,0,17,6.6,3.4,'metal',.6),box(1.4,0,6.6,6.2,3,'metal',4)]),[mod('SoftCone',x,z) for x,z in((142,100),(142,124),(184,122),(168,104))])
    # ---- grass in the south: hut, mower, windsock, bushes ------------------------------------------------
    m.hide("bush",92,152,0,0,"Bush on the grass bank"); m.add(hull(box(120,142,1,1,18,"dark")),mod("Windsock",120,142,-20),ob('SoftMowShed',204,150,0,hu=[box(0,6.6,18,.8,9,'metal'),box(8.7,0,.8,14,9,'metal'),box(-8.7,0,.8,14,9,'metal'),ramp(0,3.7,20,7.6,3,'grate',8.8,0),ramp(0,-3.7,20,7.6,3,'grate',8.8,180),box(-3.6,4.7,6,2.2,3.6,'wood')]),ob('SoftMower',184,146,-60,hu=[box(0,0,8,4.8,3.4,'cargo')]))
    # ---- east side: truck with the hide, parked vehicles --------------------------------------------------
    m.add(box_truck(206,-20,100,"light"),ob('SoftTug',228,18,90,hu=TUG),ob('SoftUld',228,34,90,hu=UL),ob('SoftUld',228,43,90,hu=UL),ob('SoftVan',196,44,90,0,'#d9dcdd',hu=[box(0,0,12.8,5.7,6.4,'metal',.4)]),ob('SoftPickup',206,44,90,0,'#e8b12c',hu=[box(0,0,17,6.6,3.4,'metal',.6),box(1.4,0,6.6,6.2,3,'metal',4)]),barrier(172,34,90,2)); m.hide("spot",206,-22,-170,2.8,"In the white truck")
    # ---- staff car park in the north west ------------------------------------------------------------------
    m.add([car(-238+i*8.6,-150,90,i) for i in(0,1,3,4,6)],[car(-238+i*8.6,-112,-90,i+3) for i in(0,2,3,5,6)],ob('SoftShelter',-212,-130.5,0,hu=[box(0,-2,15,.4,7,'glassw',1),box(0,0,17,5.6,.5,'white',8),box(0,-1.2,12,1.4,1.9,'wood')]),ob('SoftGuardHouse',-150,-150,0,hu=[box(0,3.7,10,.8,3.6,'concrete'),box(4.7,0,.8,7.4,3.6,'concrete'),box(-4.7,0,.8,7.4,3.6,'concrete'),box(-3.4,-3.7,3.2,.8,3.6,'concrete'),box(3.4,-3.7,3.2,.8,3.6,'concrete'),box(0,0,12.6,10.6,1.2,'roof',7.6),box(7.2,2,1.6,1.6,4,'yellow')]+[box(a*4.6,b*3.6,.8,.8,4.4,'concrete',3.4) for a in(-1,1) for b in(-1,1)]))
    # ---- daily life on the open apron: buses, helicopter, second row of waiting things
    BUS=[box(0,0,27,8.4,8.8,'white',.4)]
    m.add(ob('SoftBus',-152,8,14,0,'#2b5f9e',hu=BUS),ob('SoftBus',-20,-116.4+13,0,0,'#2b5f9e',hu=BUS) if 0 else [],ob('SoftBus',-206,-30,90,0,'#2fa58c',hu=BUS),ob('SoftHelipad',172,2,hu=[cyl(0,0,34.8,1.9,'concrete',-1.4)]),heli(172,2,-60,.5),ob('SoftUld',150,-22,0,hu=UL),ob('SoftGpu',194,-8,80,hu=[box(0,0,8,4.4,4.4,'white')]) if 0 else [],crates(-90,30,20),ob('SoftPickup',-20,34,12,0,'#d9dcdd',hu=[box(0,0,17,6.6,3.4,'metal',.6),box(1.4,0,6.6,6.2,3,'metal',4)]),ob('SoftVan',26,-92,4,0,'#2f4f7a',hu=[box(0,0,12.8,5.7,6.4,'metal',.4)]),ob('SoftStep',62,-88,hu=[]) if 0 else [],[mod('SoftCone',x,z) for x,z in((-30,28),(-10,40),(152,22),(192,22),(152,-14))],P2.fx('sparks',164,9.6,-116.5,.8))
    # ---- light masts, signs, edge lights ---------------------------------------------------------------------
    m.add([ob('SoftMast44',x,z,0,hu=[cyl(0,0,2.2,43,'dark')]) for x,z in((-134,-92),(40,-108),(-8,49),(150,48),(-160,44),(238,-60))],[light(x,40,z,'#fff0d2',60,1.2,1) for x,z in((-134,-92),(40,-108),(-8,49),(150,48),(-160,44),(238,-60))],[ob('SoftTaxiSign' if i%2 else 'SoftStopSign',x,z,r,hu=[box(0,0,6.4,.7,3.8,'yellow')]) for i,(x,z,r) in enumerate(((172,86,90),(172,94,90),(218,88,90),(-58,92,90),(60,92,90),(-164,92,90)))],[mod('SoftEdgeLight',x,z) for x in range(-150,250,40) for z in(96.4,127.6) if not(140<x<186 and z<100)])
    m.add(hull([box(x,z,w,d,.6,'concrete',t-.6) for x,z,w,d,t in FLOORS]),ob('SoftEquipHut',108,150,20,hu=[box(0,0,13,9,8.5,'concrete')]))
    # skin of the apron and painted lines
    m.add(mod('SoftApron',0,0,0,.12),mod('SoftOutRoads',0,0,0,.12)); LN=lambda x,z,w,d,c,r=0:box(x,z,w,d,.58,c,-.3,r,deco=True)   # top .28
    m.add([LN(-172+22*i,112,14,.6,'yellow') for i in range(19)],LN(-69.2,-52,.6,136,'yellow'),LN(30,.7,132,.6,'yellow',-18),[LN(x,-116.5,8,.5,'white') for x in range(-190,120,18)],[LN(x,-123.6,300 if x<0 else 1,.5,'white') for x in(-48,)],[LN(-125+38*i,-109.4,30,.5,'white') for i in range(1,6)],[LN(-242.5+i*8.6,-150,.4,14,'white') for i in range(9)],[LN(-242.5+i*8.6,-112,.4,14,'white') for i in range(9)],[LN(196+5*i,51.5,2.6,.8,'white') for i in range(-3,5)])
    # ---- fence, gates, blast fence, outside ---------------------------------------------------------------
    m.add([ob('SoftBlast24',246.5,z,-90,hu=[box(0,-1.2,24,.8,11,'metal')]) for z in(92,116,140)],ob('SoftRoadGate',84,-167,0,hu=[box(0,0,24.8,1.6,8.4,'metal'),box(-12.4,0,2.2,2.2,10,'concrete'),box(12.4,0,2.2,2.2,10,'concrete')]))
    m.P+=signs(); 
    m.routes[2]=("Channel",[(-143,69,-5),(0,69,-7),(143,69,-5),(214,20,0)]); m.areas=[("Fire station",-206,104),("Tower",-190,-44),("Terminal",-48,-134),("Gate plane",-69,-20),("Big plane",34,16),("Cargo yard",112,-66),("Hangar",186,-116),("Channel",-104,69),("Taxiway",60,112),("Fuel farm",-110,128),("Staff car park",-206,-130)]
    m.text=("The plane in the middle is a shortcut with two doors: whoever is inside sees both sides, but a bullet through a window ends it. The channel is slow and hidden.","")+tuple(m.text[2:])
def signs():
    import chk; o=[]
    for q in chk.SIGNS['Airport']:
        if q['flat']: continue
        q=dict(q)
        if q['t']=='TERMINAL 2': q.update(z=-118.9,y=20.4,h=2.4)
        if q['t']=='HANGAR 4': q.update(z=-103.6,y=32.4,h=3)
        if q['t']=='FIRE STATION': q.update(x=-224,z=114.2,y=14.7,r=180,w=16,h=1.8)
        o.append(q)
    return o
def ground(m):
    g=terra.Ground(500,340,64,-.02,'grass'); X,Z=g.X,g.Z; S=terra.smooth
    apron=((Z>-172)&(Z<55)&(abs(X)<262))*1.; green=1-np.maximum.reduce([g.rect(0,-58,520,226,0,6),g.rect(40,112,420,36,0,8),g.rect(196,76,46,80,0,6),g.rect(-184,76,30,80,0,6),g.rect(-224,128,54,50,0,6)])
    n1=g.noise(38,5,3); g.add(.55*n1+.25,green)
    # south: bank up to the fence, mound in the south east; outside the runway
    bank=S((Z-138)/26)*(X>-60)*S((X+60)/30); g.add((3.2+1.6*g.noise(50,9,2))*bank); g.add(3.6,S(1-(np.hypot((X-236)/1.2,Z-166)-6)/30))
    for x,z,w,d in((204,150,24,20),(184,146,14,12),(120,142,6,6),(108,150,14,10),(-22,150,26,22),(-48,136,24,14)): h=float(g.at(x,z)); g.to(min(h,1.6) if x>100 else 0,g.rect(x,z,w,d,0,8))
    g.to(0,g.rect(-110,148,100,40,0,4))
    # earth wall round the hiding bush (92,152), open to the south and east
    a_=np.arctan2(Z-152,X-92); d_=np.hypot(X-92,Z-152); g.add(5.4,S(1-(abs(d_-13)-2)/8)*S((Z-129)/5)*((a_<-.6)|(a_>2.6))*1.); g.to(1.2,g.disc(92,152,4,4))
    # channel
    e=np.clip((166-abs(X))/32,0,1); fl=-7*S(e) ; pr=np.interp(Z,[56,58,58.1,62,74,78,82,86,90],[0,0,0,1,1,.66,.32,.04,0]); g.h=np.where((Z>58.5)&(Z<90),g.h*(1-pr)+fl*pr,g.h); g.h=np.where((Z<=58.5)&(Z>50)&(abs(X)<168),-.02,g.h)
    g.add(.3*g.noise(9,13,2),(Z>60)*(Z<76)*(e>.4)*1.)
    g.to(-.05,g.rect(-198,98,48,36,0,3))   # yard of the fire station: the ground came through the asphalt
    # materials
    dirt=g.noise(16,8,2); g.paint('leafygrass',(green>.5)*1.*(g.noise(26,15,2)>.15)); g.paint('ground',(green>.5)*1.*(dirt>.62))
    g.paint('concrete',apron); g.paint('pavement',apron*np.maximum(g.rect(-69,-60,34,130,0,0),g.rect(34,2,124,26,-18,0)))
    g.paint('asphalt',np.maximum.reduce([g.rect(-20,-116,440,13,0,0),g.rect(-219,-131,58,60,0,0),g.rect(238,-20,14,150,0,0),g.rect(-240,-20,12,190,0,0)]))
    g.paint('asphalt',np.maximum.reduce([g.rect(72,112,480,28,0,0),g.rect(196,76,38,60,0,0),g.rect(-184,76,22,60,0,0),g.rect(-206,98,60,30,0,0)])); g.paint('pavement',np.maximum(g.rect(72,96,480,4,0,0),g.rect(72,128,480,4,0,0))*(abs(X-196)>20)); g.paint('concrete',np.maximum.reduce([g.rect(-224,124,48,46,0,0),g.rect(-110,148,98,38,0,0),g.rect(-48,136,20,12,0,0)]))
    g.paint('mud',(Z>60)*(Z<76)*(e>.35)*1.); g.paint('ground',(Z>75)*(Z<84)*(e>.2)*(g.noise(10,19,2)>.1)*1.)
    done(m,g)
    for x,z,w,d,t in FLOORS: g.to(-.3,g.rect(x,z,w-3,d-3,0,3))
    g.meet(m.name,inner=8,outer=58)
    # outside: road and car park in the north, runway in the south
    N_=(Z<-174); g.to(0,g.rect(0,-196,520,44,0,10)*N_); g.paint('asphalt',g.rect(0,-186,640,14,0,0)); g.paint('asphalt',g.rect(-40,-210,190,26,0,0)); g.paint('asphalt',g.rect(84,-176,20,14,0,0))
    g.to(-.05,np.maximum(g.rect(84,-176,24,20,0,3),g.rect(0,-196,700,50,0,4)*N_))
    g.to(0,g.rect(0,206,640,34,0,14)*(Z>172)); g.paint('asphalt',g.rect(0,206,600,34,0,0)); return g
def done(m,g):
    for p in m.P:
        if p['s'] in('box','cyl','ramp') and -1<=p['y']<1 and not p.get('deco') and p['c'] not in('clear','water') and max(p['w'],p['d'])<60 and p['h']>.5 and not(p['z']>132 and p['x']>85): g.to(-.02,g.rect(p['x'],p['z'],p['w']+2,(p['d'] if p['s']!='cyl' else p['w'])+2,p['r'],5)*(g.h>-.9)*((g.Z<52)|(g.Z>88)))
def late(m):
    r=np.random.default_rng(17); g=m.G; y=lambda x,z:float(g.at(x,z)); o=[]
    for q in m.P:   # things on the grass follow the ground
        if q['s']=='mod' and q['m'] in('SoftMowShed','SoftMower','SoftEquipHut','Windsock','SoftEdgeLight','SoftTaxiSign','SoftStopSign','SoftCone'): q['y']=y(q['x'],q['z'])
        if q.get('hull') and q['z']>132 and q['x']>100 and q['y']<9: q['y']+=y(204,150) if q['x']>190 else y(q['x'],q['z'])
    # bushes: hide + some along bank and channel
    B=[h for h in m.hides if h['k']=='bush']; m.P=[q for q in m.P if not(q['s']=='tree' and q['k'] in('HideBush','Bush'))]
    for h in B: m.P+=[tree('HideBush',h['x']+a,h['z']+b,s,y(h['x']+a,h['z']+b)-.2,t) for a,b,s,t in((-2.6,.4,7,20),(3.0,.8,6.4,140),(.2,-3.0,7.4,250))]+[tree('Bush',h['x']+a,h['z']+b,s,y(h['x']+a,h['z']+b)-.2,t) for a,b,s,t in((9.5,2,6,60),(-9.5,3,6.6,200),(1,8,7,10))]
    P_=[(h['x'],h['z']) for h in m.hides]
    def scat(n,f,room,x0,x1,z0,z1,ok=lambda x,z:True):
        k=0
        for _ in range(n*60):
            if k>=n: break
            x,z=r.uniform(x0,x1),r.uniform(z0,z1)
            if g.mat(x,z) not in('grass','leafygrass','ground') or v6.stand(m,x,z,y(x,z))>y(x,z)+.1 or any((x-a)**2+(z-b)**2<room**2 for a,b in P_) or any(p['s']=='mod' and (p['x']-x)**2+(p['z']-z)**2<(room*.6+4)**2 for p in m.P) or not ok(x,z): continue
            m.P.append(f(x,z,y(x,z),float(r.uniform(0,360)))); P_.append((x,z)); k+=1
    scat(13,lambda x,z,h,t:tree('Bush',x,z,float(r.uniform(4.5,7)),h-.2,t),11,-50,244,134,166); scat(8,lambda x,z,h,t:tree('Bush',x,z,float(r.uniform(3.5,5.5)),h-.2,t),12,-150,150,84,93)
    scat(80,lambda x,z,h,t:tree('Tuft',x,z,float(r.uniform(1.2,2.2)),h-.05,t),4.5,-160,244,78,167); scat(26,lambda x,z,h,t:tree(('Flower1','Flower2','Flower4')[int(t)%3],x,z,float(r.uniform(1.3,2)),h,t),5,-60,244,130,167)
    # outside: cars, shelter, trees, runway marks
    def H(x,z): return y(x,z) if abs(x)<300 and abs(z)<222 else natural.height(m.name,x,z)
    for i in range(16):
        if i in(4,9): continue
        for k,z in enumerate((-202.6,-217)):
            if (i*3+k)%5: o.append(mod(['SoftCarA','SoftCarB','SoftVan'][(i+k)%3],-124+i*11,z,90 if k else -90,H(-124+i*11,z)+.05,CARS[(i*3+k)%7]))
    o+=[mod('SoftShelter',-10,-176.5,180,H(-10,-176.5)),mod('SoftHangar',-196,-226,180,H(-196,-226)-.3,sx=.8,sy=.7,sz=.7)]
    o+=[tree('Broad',x,z,float(r.uniform(17,24)),H(x,z)-.4,float(r.uniform(0,360))) for x,z in [(-140+i*26,-177 if i%2 else -178.5) for i in range(3)]+[(40+i*22,-232) for i in range(9)]+[(-150+i*24,-229) for i in range(4)]]
    m.P+=[box(-285+i*30,206,18,1.2,.56,'white',-.28,deco=True) for i in range(20)]+[box(s*280,206+q*4.6,24,2.4,.56,'white',-.28,deco=True) for s in(-1,1) for q in range(-3,4) if q]+[box(0,z,590,.9,.56,'white',-.28,deco=True) for z in(190.5,221.5)]
    P=[]; k=0
    for _ in range(1600):
        if k>=60: break
        x,z=natural.rim(m,r,r.uniform(62**.5,270**.5)**2)
        if natural.steep(m.name,x,z)>.6 or any((x-a)**2+(z-b)**2<240 for a,b in P) or (z>170 and abs(x)<420 and z<240) or(z<-170 and z>-236 and abs(x)<330): continue
        P.append((x,z)); o.append(tree('Broad' if r.random()<.6 else 'Fir',x,z,float(r.uniform(20,34)),natural.height(m.name,x,z)-.8,float(r.uniform(0,360)))); k+=1
    m.P+=o
    # fence follows the ground
    for x0,z0,x1,z1 in((-247,-167,-126,-167),(30,-167,71,-167),(97,-167,137,-167),(235,-167,247,-167),(247,-167,247,80),(247,152,247,167),(247,167,-247,167),(-247,167,-247,-167)):
        L_=math.hypot(x1-x0,z1-z0); n=max(1,round(L_/20)); t=math.degrees(math.atan2(-(z1-z0),x1-x0))
        for i in range(n):
            q=(i+.5)/n; x,z=x0+(x1-x0)*q,z0+(z1-z0)*q; h=min(y(x0+(x1-x0)*p,z0+(z1-z0)*p) for p in(i/n+.002,q,(i+1)/n-.002)); m.P+=ob('SoftFence20',x,z,t,h-.1,s=(L_/n/20,1,1),hu=[box(0,0,L_/n,.5,8.4,'dark')])
