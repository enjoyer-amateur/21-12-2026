"""Cargo Ship v6: feeder "Bullet Star" with loose cargo. Everything is placed new. Models: src/ship.py -> models.pkl, shape of the hull: src/form.py.
Deck 0, bow deck 6, crew house roof 13, hold -17: heights, routes, hides, smokes as before."""
import sys, math, numpy as np; sys.path.insert(0,'/root/v6/cargo_ship/src'); sys.path.insert(0,'/root/mp')
import form, kit as K, v6; from ml import Rx,Ry,Rz
nature=False
B=v6.box; C=v6.cyl; pm=(-1,1)
def bar(a,b,w):
    a,b=np.array(a,float),np.array(b,float); d=b-a; l=np.linalg.norm(d); d/=l; u=np.array([0,0,1.]) if abs(d[1])>.8 else np.array([0,1.,0]); e=np.cross(d,u); e/=np.linalg.norm(e); return (1,(a+b)/2,np.stack([e,d,np.cross(e,d)],1),np.array([w,l,w]))
def lie(x0,x1,r,y,z): return (2,np.array([(x0+x1)/2,y,z],float),np.array([[0,1,0],[-1,0,0],[0,0,1.]]),np.array([2*r,x1-x0,2*r],float))
SOLID=dict(CsRail=[B(0,0,0,12.2,3.3,.35)],CsRailRing=[B(0,0,0,12.2,3.3,.35)],CsBollard=[B(0,0,0,6.4,.5,2.8)]+[C(.4,3.1,1.1,s*1.8) for s in pm],CsChock=[B(0,0,0,5.6,3.2,1.5)],CsVent=[C(0,3.2,1.1),C(3.2,4.7,2)],CsHoseBox=[B(0,0,0,2.8,4.4,1.8)],CsLashBox=[B(0,0,0,7,2.8,2.6)],
 CsShield=[B(0,0,0,6.6,3.8,.6)],CsPanels=[B(0,0,0,13,3.9,2.9)],CsLifeboat=[B(0,2.8,0,13.5,4.6,5.2),B(-4.4,7,0,2.6,1.9,2.6)]+[B(x,0,0,1.1,2.8,5.8) for x in(-4.6,4.6)]+[B(x,.3,-3.3,.8,9.8,.8) for x in(-4.6,4.6)],
 CsMast=[C(0,31,1.25),C(0,.6,1.9),B(0,16,0,3.2,.4,6.4),B(0,24,0,3.2,.4,5)],CsWindlass=[B(0,0,0,8.4,.8,9.6),lie(-1.5,1.5,2.5,3.5,-2.4),B(0,1,1.9,4.6,5,3.8),B(0,1,-2.4,4.2,4.8,3.0),B(-3.2,.7,-2.4,2.3,2.4,3),B(-3.2,.7,2.4,1,3.7,1),B(6.4,0,-2.4,4.6,1.3,1.4),C(0,.8,1.9,11.4,-2.4)],
 CsCrane=[C(0,21.8,3.3),B(-2.2,21.8,0,8.8,7.5,7.2),B(3.8,22.2,4.4,4.2,5,3.2),B(-1,29.2,0,2.8,6.6,4.8),bar((2.4,25.6,0),(30,31.8,0),3.6),bar((30,32,0),(58,37.6,0),2.6),B(58.4,20,0,1.6,5.6,2.4)],
 CsFunnel=[B(0,0,s*10.4,13,12.6,7.6) for s in pm]+[B(0,12.4,0,13.6,1.6,29.6),B(0,14,0,12,10,18),C(24,44,5.6,-.9,0),B(-6.5,14,0,.4,3.2,29)]+[B(0,14,s*14.4,13,3.2,.4) for s in pm],
 CsBridge=[B(0,0,0,30,.8,44),B(-1,.7,0,25.2,8.4,37.2),B(1,9,0,28,.8,40),B(2,9.8,0,20,3,35),B(2.4,12.8,0,21,4,36.4),B(1.2,16.6,0,23,1.3,38)]+[B(4,9,s*31,14,.8,24) for s in pm]+[B(4,9.8,s*42.6,14,3.4,.4) for s in pm]+[B(x,9.8,s*31,.4,3.2,24) for s in pm for x in(-2.9,10.9)]+[bar((4+q*5,9,s*40),(4+q*5,2,s*19),1) for s in pm for q in pm]+[C(17.8,31,1.2),B(2,24.3,0,1,2.4,8.2)]+[C(17.8,22.4,1.9,-6,z) for z in(-13,13)]+[B(14.6,.7,0,.4,3.2,43),B(-9.6,17.8,0,.4,2.8,35)],
 CsPropeller=[*[bar((0,7.2,0),(0,7.2+a*4.5,b*4.5),3) for a in pm for b in pm],B(0,.0,0,4.2,1.6,14.4)],CsYacht=[B(0,0,s*3.4,18,.8,.9) for s in pm]+[B(x,0,0,1,3,8.4) for x in(-8.5,0,7)]+[B(-3,2.5,0,17,2.2,4.6),B(-3,4.7,0,18,2.5,7),B(8.4,3.8,0,5,4.0,3.6),B(-1.4,7,0,10,3.8,5.6),B(-1.9,10.8,0,4.6,1.2,3.6)],
 CsTipped=[(1,Ry(4)@Rx(17)@Rz(-3)@np.array([0,4.5,0.])+[0,.75,0],Ry(4)@Rx(17)@Rz(-3),np.array([23.4,9,8.4])),B(14.6,0,.4,4.6,2.1,6),B(0,0,4.4,16,.8,2)],CsWallPanel=[B(0,0,0,13,11,.8)],
 CsBreak=[B(.5,0,0,1.2,5.9,100)],CsCoaming=[],CsBulkhead=[B(e*0+0,-17,z,2,15,w) for e,z,w in((0,-36,16),(0,0,32),(0,36,16))]+[B(0,-7.1,s*22,2,5.1,12) for s in pm]+[B(0,-17,s*(22+q*6),2.6,10.4,.7) for s in pm for q in pm])
for n in('MeshCsHull','CsCoaming'): SOLID.pop(n,None)
SOLID['CsLocker']=[]; SOLID['CsHold']=[B(x,-3.3,s*35.2,.6,1.3,17) for x in(-104,-90,-76,-62,-48,-34,-20,20,34,48,62,76,90,104) for s in pm]+[B(x,-3.3,0,.6,1.3,52) for x in(-104,104,-7,7)]; HAND=set(SOLID)|{'CsCoaming'}   # their names in models.pkl start with SoftCs (Soft + list = exactly these shapes)
SOLID={'Soft'+k:v for k,v in SOLID.items()}
def edit(m):
    from props2 import mod,hull,fx,light,sign,up,landing,hall
    from props import container,crates
    from props3 import put
    m.P=[K.box(0,0,1,1,1,'dark',-28)] # the tools need one plain part, nobody sees it inside the hull
    m.hides.clear(); A=m.add; m.k['fall']=m.fall
    # --- hull, decks, hold --------------------------------------------------------------------------------------------------
    A(mod('MeshCsHull'),mod('SoftCsDeck'),mod('SoftCsBowDeck'),mod('CsBreak',158),mod('SoftCsHold'),mod('CsBulkhead'),mod('CsCoaming'))
    A(hull(K.slab(-218,-50,158,50,0,[(-96,-26,-12,26),(12,-26,96,26)],2,'deck2'),K.box(-219.5,0,3,97,2,'deck2',-2),K.box(-222.8,0,3.8,90,2,'deck2',-2),K.box(-225.2,0,1.2,78,2,'deck2',-2)))
    x=157.6
    while x<235: w=min(5,237-x); h=form.at(min(x+w,235.5),6); A(hull(K.box(x+w/2,0,w,2*max(h-.4,1.2),2,'deck2',4))); x+=w
    A(hull(K.slab(-110,-44,110,44,-17,(),2,'hold'),K.box(0,43.6,222,1.4,15,'hold',-17),K.box(0,-43.6,222,1.4,15,'hold',-17),K.box(109.6,0,1.4,88,15,'hold',-17),K.box(-109.6,0,1.4,88,15,'hold',-17)))
    A(hull([K.box(0,z,2,w,15,'hold',-17) for z,w in((-36,16),(0,32),(36,16))],[K.box(0,s*22,2,12,5,'hold',-7) for s in pm],K.box(158.5,0,1.2,100,5.9,'white')))
    def coam(x0,z0,x1,z1): A(hull(K.box((x0+x1)/2,(z0+z1)/2,max(abs(x1-x0),1),max(abs(z1-z0),1),1.35,'cargo',0)))
    for s in pm:
        for z in(-26.4,26.4): coam(s*96.8,z,s*11.2,z)
        coam(s*96.4,-26,s*96.4,s*21-4.6) if s*21-4.6>-26 else None; coam(s*96.4,s*21+4.6,s*96.4,26) if s*21+4.6<26 else None
        for a,b in((-26,-25.6),): pass
        q=sorted([(-s*21-4.6,-s*21+4.6),(s*6-1.6,s*6+1.6)]); c=[-26]+[v for g in q for v in g]+[26]; [coam(s*11.6,a,s*11.6,b) for a,b in zip(c[::2],c[1::2]) if b-a>.6]
    # --- railings all round, fairleads and bollards ----------------------------------------------------------------------------
    n=0
    for s in pm:
        xs=np.linspace(-216,148.5,31)
        for a,b in zip(xs,xs[1:]):
            n+=1; A(mod('CsRailRing' if n%8==3 else 'CsRail',(a+b)/2,s*49.6,0 if s<0 else 180,0,sx=(b-a)/12)); A(hull(K.box((a+b)/2,s*49.6,b-a+.1,.4,3.2,'rail')))
        P=[(148.5,49.6),(157,49.9)]; P2=[(-216,49.6),(-221.5,46.2),(-224.6,39.5)]
        for (x0,z0),(x1,z1) in list(zip(P,P[1:]))+list(zip(P2,P2[1:])): L=math.hypot(x1-x0,z1-z0); r=-math.degrees(math.atan2(s*(z1-z0),x1-x0)); A(mod('CsRail',(x0+x1)/2,s*(z0+z1)/2,r,0,sx=L/12),hull(K.box((x0+x1)/2,s*(z0+z1)/2,L,.4,3.2,'rail',0,r)))
    for z in(-33,-19.8,-6.6,6.6,19.8,33): A(mod('CsRail',-224.7,z,90,0,sx=1.1),hull(K.box(-224.7,z,.4,13.2,3.2,'rail')))
    for x,z,y in((-150,-46.4,0),(-150,46.6,0),(13,-46.6,0),(23,46.6,0),(153,-45.4,0),(-216,-30,0)): A(mod('CsBollard',x,z,90 if x==-216 else 0,y))
    for x in(-140,-2,): A([mod('CsVent',x,s*46.4) for s in pm])
    # --- stern: funnel on its casing, lifeboat, crew house, bridge ---------------------------------------------------------------
    A(mod('CsFunnel',-200,0),hull([K.box(-200,s*10.4,12.8,7.4,12.6,'white') for s in pm],K.box(-200,0,13.6,29.6,1.6,'white',12.4),K.box(-200,0,12,18,10,'white',14)),fx('chimney',-201.4,46,0,1.6),light(-200,11,0,'#ffe0a8',26,1.2))
    A(mod('CsLifeboat',-206,41,0),hull(K.box(-206,41,13,5,4.6,'cargo',2.8),K.box(-210.6,41,1,5.6,2.8,'dark'),K.box(-201.4,41,1,5.6,2.8,'dark')))
    H1=hall(-174,0,40,64,12,0,0,"WDWD","white","roof",12); H2=hall(-178,0,26,38,11,0,13,"DWDW","white","roof",9)
    for L in(H1,H2): [q.update(bare=1) for q in L if q['s']=='mod']
    A(H1,H2,mod('CsBridge',-178,0,0,25),hull(K.box(-179,0,25,37,9,'white',25),K.box(-176,0,20,35,8,'white',34)))
    A(up(-146,42,0,-172,42,13,7,"stairs",False),landing(-182,33,-172,46,13,[(-182,33,-182,46),(-182,46,-172,46)],[(-180.6,44.6),(-173.4,44.6)]),up(-202,-42,0,-176,-42,13,7,"stairs",False),landing(-176,-46,-166,-33,13,[(-166,-46,-166,-33),(-176,-46,-166,-46)],[(-167.4,-44.6),(-174.6,-44.6)]))
    # inside: corridor in the middle, mess north, cabins south
    for s in pm:
        for x in(-186,-162): A(mod('CsWallPanel',x,s*9,0),hull(K.box(x,s*9,13,.8,11,'white')))
    A(put('Kitchen',-166,-29.4,12,3.4,2.6),put('Table',-170,-19,8,3,4),put('Table',-184,-19,8,3,4),put('Vending',-190,-29.4,6.4,7.4,2.6),put('Bunk',-166,27,9,6.4,4),put('Bunk',-177,27,9,6.4,4),put('Table',-168,15,8,3,4),put('Desk',-167.8,-9,3,4.6,9,0,13),put('Desk',-167.8,9,3,4.6,9,0,13),put('Rack',-188.6,-6,2.8,9,10,0,13),mod('CsHoseBox',-152.4,-9.6,90),mod('CsHoseBox',-152.4,17,90),mod('CsVent',-160,-22,0,13),mod('CsVent',-160,-26.6,0,13,sy=.8))
    m.hide("loft",-188,22,180,0,"Under the loft bed in the crew room"); m.hide("vent",-163,24,-90,13,"Air vent on the balcony"); m.hide("barrels",-215,17,150,0,"Barrels at the stern")
    for x,z,y_ in((-157.2,23.4,13),(99.6,8.6,0)): A(mod('CsLocker',x,z,90,y_),hull(K.box(x,z,2.4,6.4,6.8,'metal',y_)))
    # --- catwalk ------------------------------------------------------------------------------------------------------------------
    A(up(-153,30,13,-153,40,13,8,"grate",False),up(-149,36,13,-70,36,13,8,"grate"),up(-70,36,13,4,36,13,8,"grate"),up(8,40,13,8,32,13,8,"grate",False),up(8,32,13,8,-32,13,8,"grate"),up(8,-32,13,8,-40,13,8,"grate",False),up(12,-36,13,104,-36,13,8,"grate"),up(104,-36,13,108,-36,13,8,"grate",False),up(140,-36,0,108,-36,13,8,"stairs",False))
    A([hull(K.box(x,z,1.6,1.6,11.6,"dark"))+[mod('Post',x,z)] for x,z in((-130,36),(-100,36),(-70,36),(-34,36),(8,36),(8,-36),(40,-36),(72,-36),(102,-36))])
    for x,z,r in((-122,38.9,0),(-84,33.1,180),(-44,38.9,0),(10.9,-16,90),(5.1,14,270),(36,-38.9,180),(66,-33.1,0),(92,-38.9,180)): A(mod('CsShield',x,z,r,13),hull(K.box(x,z,6.6,.6,3.8,'dark',13,r)))
    # --- cranes -------------------------------------------------------------------------------------------------------------------
    for x,z,r in((-124,0,14),(120,2,196)): A(mod('CsCrane',x,z,r),hull(K.cyl(x,z,6.6,21.8,'white'),K.at(x,z,r,0,[K.box(-2.2,0,8.8,7.2,7.5,'yellow',21.8)])))
    # --- containers on deck: port lane tidy stacks, starboard looser ----------------------------------------------------------------
    for x,z,r,c,y in((-132,-33,0,"cargo",0),(-132,-33,0,"cargo2",9.1),(-104,-42,0,"yellow",0),(-76,-42,0,"cargo2",0),(-76,-42,0,"cargo",9.1),(-44,-33,0,"light2",0),(-18,-42,0,"cargo",0),(-136,14,90,"cargo2",0),(-112,20,90,"cargo",0),(-46,44,0,"cargo2",0),(-20,44,0,"yellow",0),(40,44,0,"cargo",0),(40,44,0,"light2",9.1),(66,33,0,"cargo2",0),(94,44,0,"yellow",0),(122,33,0,"cargo",0),(122,33,0,"cargo2",9.1),(110,-18.6,90,"light2",0),(134,14,90,"cargo2",0),(30,-44.4,0,"cargo2",0),(135,-13,90,"yellow",0)): A(container(x,z,r,c,y))
    A(container(76,-44.4,0,"cargo",0,True),container(-106,-14,-90,"cargo2",0,True))
    m.hide("spot",74,-44.4,90,0,"In the open red container"); m.hide("spot",-106,-16,0,0,"In the open blue container"); m.hide("tarp",1,41.6,180,0,"Tarp at the rail"); m.hide("crate",1,-44,0,0,"Hollow crate at the rail"); m.hide("barrels",104,12,-90,0,"Barrels by the hatch"); m.hide("pipes",148,25.4,-90,0,"Pipe rack below the bow")
    # middle deck: spare propeller, hatch covers in racks
    A(mod('CsPropeller',-1.5,1,0),hull(K.box(-1.5,1,3,7,7,'yellow',3),K.box(-1.5,1,4.4,14.4,1.6,'wood')))
    for x,z in((-7.5,20.5),(4.5,-18.5)): A(mod('CsPanels',x,z,90),hull(K.box(x,z,2.9,13,3.9,'cargo')))
    A(crates(-146,-14,20),crates(146,-41.6,0),mod('CsLashBox',-86,45.6,0),mod('CsLashBox',-112,36.5,90),mod('CsLashBox',58,-30,4),mod('CsLashBox',128,-24,30),mod('CsHoseBox',-60,46.8,180),mod('CsHoseBox',52,-47,0),mod('CsHoseBox',109,46.8,180))
    A([K.at(x,z,r,0,hull(K.box(0,0,1.6,1.6,24,'dark'))+[mod('LampShip'),light(4.7,23.6,0,'#ffdca0',44,2.2,1)]) for x,z,r in((-142,-46,60),(12.6,47.0,-90),(9,-47.0,90),(141.4,46,-120))])
    A([K.ladder_at(*a) for a in((-132,-33,23.4,8.4,0,0,18.2,"S",4),(-76,-42,23.4,8.4,0,0,18.2,"S",0),(40,44,23.4,8.4,0,0,18.2,"N",0),(122,33,23.4,8.4,0,0,18.2,"N",-6),(-66,-36,23.4,8.4,0,-17,-7.9,"S",0),(66,36,23.4,8.4,0,-17,-7.9,"N",0))],K.ladder(-12.6,-6,-17,1.1,-90),K.ladder(12.6,6,-17,1.1,90))
    # --- hold ------------------------------------------------------------------------------------------------------------------------
    A(up(-58,-21,-17,-96,-21,0,8,"stairs",False),up(-46,21,-17,-12,21,0,8,"stairs",False),up(58,21,-17,96,21,0,8,"stairs",False),up(46,-21,-17,12,-21,0,8,"stairs",False))
    for a in((-86,18,0,"cargo"),(-86,30,0,"yellow"),(-40,-6,90,"cargo2"),(-66,-36,0,"light2"),(-25,-31.4,30,"cargo"),(-66,2,90,"yellow"),(86,-18,0,"cargo2"),(86,-30,0,"cargo"),(40,6,90,"yellow"),(66,36,0,"cargo")): A(container(*a,-17))
    A(container(-26,34,0,"cargo2",-17,True),container(28,-37,180,"cargo",-17,True),mod('CsYacht',68,-3,90,-17),hull(K.at(68,-3,90,-17,[K.box(-2,0,18,6.2,2.8,'white',4),K.box(-1.4,0,9.6,5.2,3.6,'white',7)])),mod('CsTipped',25,31.4,-30,-17),hull(K.box(25.6,32.4,21.6,6.6,6.4,'yellow',-16.2,-30)),crates(-96,-2,0,-17),crates(96,4,0,-17),mod('CsLashBox',-52,-39,0,-17),mod('CsLashBox',46,-39,0,-17),mod('CsHoseBox',-108.6,4,90,-17),mod('CsHoseBox',108.6,-6,270,-17))
    A([light(x,-5.4,z,"#ffcf8a",44,1.7) for x,z in((-90,-36),(-90,36),(-30,36),(-30,-36),(90,34),(90,-36),(30,-34),(30,38),(-54,0),(54,0))],[light(0,-8,s*22,'#ff8a5a',16,.8) for s in pm])
    m.hide("spot",-28,34,0,-17,"In the container below deck"); m.hide("spot",30,-37,180,-17,"In the red container below deck"); m.hide("barrels",-100,-36,60,-17,"Dark corner of the hold"); m.hide("crate",100,38,200,-17,"Crate in the hold"); m.hide("tarp",-52,37,180,-17,"Tarp in the hold")
    # --- bow --------------------------------------------------------------------------------------------------------------------------
    A(up(144,40,0,158,40,6,10,"stairs",False),up(144,-22,0,158,-22,6,10,"stairs",False),up(144,10,0,158,10,6,8,"stairs",False))
    A([mod('CsWindlass',211,s*10,0 if s>0 else 0,6) for s in pm],[hull(K.box(210.6,s*10,8,9,3,'metal',6)) for s in pm],mod('CsMast',188,0,90,6),hull(K.cyl(188,0,2.6,31,'white',6)),container(171.4,-35,0,'cargo',6))
    H3=hall(173,24,20,22,10,0,6,"WDWD","white","roof",9); A(H3,K.ladder_at(173,24,22,24,0,6,17,"N",7),crates(178,-17,20,6),put('Workbench',168,31,9,6.5,2.6,180,6))
    A(mod('CsPanels',190,24,90,6),hull(K.box(190,24,2.9,13,3.9,'cargo',6)),mod('CsPanels',199,-20,80,6),hull(K.box(199,-20,2.9,13,3.9,'cargo',6,-10)),[mod('CsBollard',203,s*31.5,-s*-28,6) for s in pm],[mod('CsVent',224,s*6.5,0,6) for s in pm],mod('CsLashBox',186,-42,0,6),mod('CsVent',164.5,3,0,6),mod('CsVent',164.5,-4,0,6))
    m.hide("rack",176.6,29,180,6,"Between the shelves in the bow store"); m.hide("tarp",189,-32.5,0,6,"Tarp at the anchor winch")
    A([mod('SoftCsFreighter',x,z,r,-31) for x,z,r in((760,-620,28),(-900,540,160))])
    A([sign('BULLET STAR',118,-7,s*51.25,0 if s>0 else 180,44,6.4,'#ffffff','') for s in pm],sign('BULLET STAR',-226.75,-8,0,270,30,4.4,'#ffffff',''),sign('CREW HOUSE',-153.0,11.2,0,90,14,1.4,'#ffffff','#1d3d66'))
    m.smokes=[(-104,-30,0),(8,0,13),(-6,-36,0),(0,22,-17),(132,40,0),(150,10,3)]
    m.areas=[("Stern",-212,-20),("Crew house",-174,0),("Balcony",-153,20),("Port lane",-60,-34),("Starboard lane",60,34),("Propeller",0,0),("Hold one",-54,8),("Yacht hold",54,-8),("Catwalk",-40,36),("Fore deck",138,-4),("Bow",194,0)]
    m.text=("The catwalk sees both lanes, its steel plates hide only a few steps. The hold is dark and full of corners.","")
    for q in m.P:
        if q['s']=='mod' and q['m'] in HAND: q['m']='Soft'+q['m']
