"""Rocket Base v6: whole layout new, same spawns / routes / hides / smokes. Models: build_*.py -> models.pkl. Ground: Terrain."""
import sys, math, numpy as np; sys.path.insert(0,'/root/mp')
from maps2 import *; import maps2 as MM, props, props2 as P2, props3 as P3, kit as K, terra, natural, v6, core
nature=False
B_,C_=v6.box,v6.cyl
from ml import Ry as terra_ry
def tilt(d): from_=math.radians(d); c,s=math.cos(from_),math.sin(from_); return np.array([[c,-s,0],[s,c,0],[0,0,1.]])
def dish(c0=(-1,19,0),a=52,k=40.,R=16.,off=2.):   # shell of a radar dish out of tilted boards
    T=tilt(a); o=[]
    for r0,r1,n in((0,6,1),(5,11.2,8),(10.8,R,12)):
        for i in range(n):
            if n==1: o.append((1,T@np.array([0,off+.2,0])+c0,T,np.array([11,.6,11.]))); continue
            t=2*math.pi*(i+.5)/n; rm=(r0+r1)/2; sl=math.atan(2*rm/k); u=np.array([math.cos(t),0,math.sin(t)]); e=u*math.cos(sl)+np.array([0,math.sin(sl),0]); w=np.array([-math.sin(t),0,math.cos(t)]); R_=np.stack([e,np.cross(w,e),w],1); o.append((1,T@(u*rm+[0,rm*rm/k+off,0])+c0,T@R_,np.array([(r1-r0)/math.cos(sl),.6,2*math.pi*r1/n])))
    return o
SOLID={'SoftRocketV6':[C_(0,5.6,2.0,4.4*math.cos(a),4.4*math.sin(a)) for a in [math.pi/4+i*math.pi/2 for i in range(4)]]+[C_(0,2.6,2.0,s*12.1,0) for s in(-1,1)],
 'SoftRadarDish':dish()+[C_(0,10,3),B_(0,10,0,6.4,9.6,9.6)],
 'SoftFlameDeflector':[B_(0,0,1.7,18,1.4,3.4),B_(0,1.4,1.1,18,1.5,2.2),B_(0,2.9,.7,18,1.6,1.4),B_(0,4.5,.4,18,3,.9)],
 'SoftFairingTrailer':[B_(-1,1.7,0,30,1.0,4.6),B_(-10,0,0,4.6,2.4,6.6),B_(-4,2.5,0,20,1.4,8)]+[B_(-3.4,3.4,s*4.9,21.5,5,1.2) for s in(-1,1)]+[B_(10,3.4,0,7,4.4,7)],
 'SoftCampSet':[B_(6.4*math.sin(math.radians(a)),0,6.4*math.cos(math.radians(a)),2.2,2.6,2.2) for a in(10,75,200,300)]+[B_(5.4,0,-4.6,2.4,2,2)],
 'SoftBasketHoop':[B_(0,0,-1,3.6,1,4),C_(1,12.6,.3),B_(0,11.6,2.8,6,4,.4),B_(0,12.1,4,1.9,.3,1.9)],
 'SoftCryoSphere':[C_(2.4,8,.9),B_(6,0,4,9,2.8,2.2,terra_ry(-34)),B_(12.6,.6,8.4,7,2.4,1.8,terra_ry(-34))],
 'SoftYardShed':[]}
N=lambda n:n in v6.NAMES                      # is the model built already?
def H_(*L): return hull(*L)
def ob(n,x,z,r=0,y=0,c='white',s=1,hu=()):    # one model + its simple collision (given in the model's own axes)
    s=s if isinstance(s,tuple) else (s,s,s); return hull(at(x,z,r,y,list(hu)))+([mod(n,x,z,r,y,c,*s)] if N(n) else [])
def nav(q): return dict(q,hull=True)
def rail13(x0,z0,x1,z1,y,skip=()):            # handrail of 13 stud pieces along a line, skip = pieces that are left out (gaps to jump down)
    L=math.hypot(x1-x0,z1-z0); n=max(1,round(L/13)); r=math.degrees(math.atan2(-(z1-z0),x1-x0)); o=[]
    for i in range(n):
        if i in skip: continue
        t=(i+.5)/n; x,z=x0+(x1-x0)*t,z0+(z1-z0)*t; w=L/n; o+=hull(at(x,z,r,y,[box(0,0,w,.4,3,'rail')]))+[mod('SoftRail13',x,z,r,y,sx=w/13)]
    return o
def pad():
    o=hull(box(-37,0,54,104,16,'concrete',-4),box(37,0,54,104,16,'concrete',-4),box(0,-33.5,20.2,37,2,'concrete2',10),box(0,27.5,20.2,49,2,'concrete2',10),box(-9.6,-6,1.2,18,2,'concrete2',10),box(9.6,-6,1.2,18,2,'concrete2',10))
    o+=hull([box(s*37,z*52.45,54,.9,15,'concrete',-4) for s in(-1,1) for z in(-1,1)],[box(s*64.45,0,.9,104,15,'concrete',-4) for s in(-1,1)])
    o+=[mod('SoftPadDeck',0,0)]+hull([box(0,z,18,.5,.7,'metal',11.3) for z in range(-13,3,2)])+[mod('SoftPadGrate',0,-6,0,12)]
    for x,z,r in((-37,52,0),(37,52,0),(-37,-52,180),(37,-52,180)): o.append(mod('SoftPadWall54',x,z,r))
    o+=[mod('SoftPadWall104',64,0,90),mod('SoftPadWall104',-64,0,-90)]
    for (x,z,w,d,r),n in(((-86,0,26,44,-90),'W'),((84,26,20,40,90),'E'),((36,-72,18,40,180),'N'),((-40,72,18,40,0),'N')): o+=hull(ramp(x,z,w,d,12,'road',0,r),ramp(x,z,w,d,1,'concrete',-1,r),at(x,z,r,0,[ramp(a*(w/2-.5),0,1,d,12,'road',.9) for a in(-1,1)]))+[mod('SoftPadRamp'+n,x,z,r)]
    for x,z,r in((-10,-26,90),(-10,26,90),(10,26,-90),(10,-26,-90)): o.append(mod('SoftTrenchSide',x,z,r))
    o.append(mod('SoftTrenchTop',0,0,0,10))
    for x,r in((-9.7,90),(9.7,-90)): o+=ob('SoftFlameDeflector',x,-6,r,-1.1)
    for x,z,n,r in((10.9,52,'A',0),(-10.9,52,'B',0),(-10.9,-52,'A',180),(10.9,-52,'B',180)):
        s=1 if n=='A' else -1; a=17*s; q=[]
        for i in range(4): t=3.5+7*i; h=11-8.6*(t-3.5)/28; q.append(box(math.sin(math.radians(a))*t,math.cos(math.radians(a))*t,1.9,7.1,h+4,'concrete',-4,a))
        o+=hull(at(x,z,r,0,q))+[mod('SoftTrenchWing'+n,x,z,r)]
    # rails: gaps at the ramps and some places to jump down
    o+=rail13(-63.6,-51.6,27,-51.6,12,(2,4,))+rail13(45,-51.6,63.6,-51.6,12)+rail13(-63.6,51.6,-49,51.6,12)+rail13(-31,51.6,63.6,51.6,12,(1,2,5))+rail13(-63.6,-51.6,-63.6,-13.4,12,(1,))+rail13(-63.6,13.4,-63.6,51.6,12,(1,))+rail13(63.6,-51.6,63.6,15.6,12,(2,))+rail13(63.6,36.4,63.6,51.6,12)
    return o
def rocket_():
    L=[cyl(4,-6,17,64,"white",18),cyl(4,-6,13.4,10,"white",82),cyl(4,-6,8.5,8,"white",94),cyl(4,-6,4,6,"cargo",104)]
    for a in(-12.1,12.1): L+=[cyl(4+a,-6,7,49,"white",14.4),cyl(4+a,-6,3,6,"white",62)]
    L+=[box(4+a*7,-6+b*7,3.4,3.4,5.4,"dark",12,45) for a in(-1,1) for b in(-1,1)]
    t=[box(34+a*9.6,-24+b*9.6,1.8,1.8,52,'cargo',12) for a in(-1,1) for b in(-1,1)]+[box(30,-27,5,5,103,'dark',12)]+[box(34-3.4,-24,12,18,.4,'grate',12+12*i) for i in range(2,9)]+[box(42,-24,2.4,18,.4,'grate',12+12*i) for i in range(2,9)]+[box(34,-24,21.6,21.6,1,'dark',114.4)]
    al=math.degrees(math.atan2(-18,-30)); t+=at(34,-24,al,0,[box(17,0,15,4,h,'metal',12+y) for y,h in((40,4.4),(66,4.4),(86,6.6))])
    o=hull(L,t)+[mod('SoftRocketV6',4,-6,0,12),mod('SoftLaunchTable',4,-6,0,12),mod('SoftTowerV6',34,-24,0,12)]
    o+=up(52,-46,12,52,-22,24,7,"stairs",False)+landing(46.5,-22,55.5,-6,24,[(55.5,-22,55.5,-6),(46.5,-6,55.5,-6),(46.5,-22,46.5,-13)],[(54.2,-7.4)],12)+landing(32,-13,46.5,-6,24,[(32,-13,32,-6),(32,-6,46.5,-6),(32,-13,46.5,-13)],[(33.4,-7.4),(44,-7.4)],12)
    return o+[P2.fx('vapour',-8,12.2,-18,1),P2.fx('vapour',14,12.2,8,1),P2.fx('vent',9.5,62,-13,1),P2.fx('steam',0,1,-6,1.4)]
def edit(m):
    props.THEME[0]='sand'; MM.CUR[0]=m.name; hides=m.hides; m.P=[]; m.hides=[]
    m.add(box(37,0,2,2,1,'dark',-6,deco=True))   # inside the pad: tools need one plain part
    m.add(pad(),rocket_())
    # ---- on the pad
    m.hide("spot",0,8,180,0,"In the flame trench under the pad",(0,7,-72)); m.hide("barrels",6,38,-90,0,"Dark side of the trench")
    m.add(crates(-52,-14,20,12),lamp(-60,-48,26,-30,12),lamp(60,48,26,150,12),hull(hc(-26,20,16,5,"metal",14,40),box(-26,20,10,4,2,"dark",12,40)),mod("Vessel16x5",-26,20,40,12,"#e0a93a"),ob("SoftValveSkid",-34,34,0,12,hu=[box(0,0,14,6,5.6,"metal")]),ob("SoftValveSkid",-46,-30,90,12,hu=[box(0,0,14,6,5.6,"metal")]),box(22,40,8,6,6,"metal",12),ob("SoftEquipHut",46,30,60,12,hu=[box(0,0,13,9,8.5,"concrete")]))
    m.hide("tarp",-54,42,150,12,"Tarp on the pad"); m.hide("vent",12,-46,0,12,"Vent by the launch tower"); m.hide("crate",-12,46,180,12,"Crate at the pad edge")
    rest(m); m.P+=chk_signs()
    s=sys.modules.get('v6_shared')
    if s and hasattr(s,'edit'): s.edit(m)      # the shared models replace old ones by name
def chk_signs():
    import chk; o=[]
    for q in chk.SIGNS['Rocket Base']:
        q=dict(q)
        if q['t']=='ASSEMBLY HALL': q.update(y=51,z=47.5,w=38,h=3.2)
        if q['t']=='CONTROL': q.update(x=-206,y=9.35,z=-65.3,r=0,w=10,h=1.1)
        if q['t']=='PAD 39': q.update(x=-66.2,y=5.4,z=27,r=270,w=14,h=3.4)
        if q['t']=='CREW': q.update(y=10.6,z=68.2,w=8,h=1.2)
        o.append(q)
    return o
def walls(x,z,w,d,h,sides,dw=12,roof=True):
    """invisible collision of a house: walls with openings like kit.hall"""
    return hull(MM.props._hall(x,z,w,d,h,0,0,sides,'concrete','roof' if roof else None,dw))
def rest(m):
    for f in MM.FURNITURE[m.name]:
        k,x,z,w,h,d=f[:6]; m.add(put(k,x,z,w,h,d,*(f[6:]+(0,)*(8-len(f)))))
    m.add(hull([box(x,z,w,d,.6,'concrete',t-.6) for x,z,w,d,t in((-150,78,86,58,.04),(-206,-84,40,28,.08),(214,84,44,30,.1),(-120,-148,24,18,.17))]))
    # ---- assembly hall: doors half open towards the crawler way
    m.add(walls(-150,78,86,58,50,"OBWX"),mod('SoftAssemblyHall',-150,78),kit.ladder_at(-150,78,88,60,0,0,51,"W",18),hull([box(-150+s*x,49-o-.45,10.6,.9,45.6,'metal') for s in(-1,1) for x,o in((35.6,.7),(27.4,2.2))],box(-103,98,9,12,55,'concrete'),box(-100,60,14,18,12.4,'concrete'),[box(-146,78+z,61,4.6,2.6,'metal',51) for z in(-17,0,17)],[box(-150,z,88,.5,1.6,'metal',51) for z in(48.2,107.8)],box(-106,78,.5,60,1.6,'metal',51),box(-194,70.6,.5,45,1.6,'metal',51)))
    m.add(hull([box(-150-43+86*i/6*.985+.6,107.9,2,1.6,49,'metal') for i in range(7)],[box(-150+q*43.8,49.7+56.5*i/4,1.5,2,49,'metal') for q in(-1,1) for i in range(5) if not(q==1 and i==2)]))
    m.add([light(x,43,z,'#ffe9c4',40,1.0) for x,z in((-172,66),(-128,66),(-150,92))],hull([box(-150,78+z,83,.9,5,'metal',44.6) for z in(-24,-12,0,12,24)],[box(-150+s*41,78+z,1.2,1.3,44,'metal') for s in(-1,1) for z in(-24,-12,0,12,24)]))
    m.add(hull([box(x,92,5,5,34,"yellow") for x in(-178,-122)],box(-150,92,60,5,5,"yellow",34),hc(-152,82,44,13,"white",7),box(-168,82,3,14,8,"dark"),box(-136,82,3,14,8,"dark")),mod("BridgeCrane",-150,92),mod("Stage",-152,82),crates(-182,64,0),box(-116,64,10,8,6,"metal"),up(-186,100,0,-186,74,12,7,"stairs",False),landing(-190.6,62,-172.5,74,12,[(-172.5,62,-172.5,74),(-190.6,62,-172.5,62)],[(-173.4,63),(-173.4,73)]),box(-160,68,14,3,5,"wood"))
    m.hide("spot",-152,84,0,0,"Under the spare rocket",(-150,9,58)); m.hide("rack",-113,99.6,180,0,"Between the shelves in the assembly hall")
    # crawler transporter in front of the hall: cover, a deck to look from, dry under it
    X,Z=-146,18; m.add(hull(box(X,Z,44,32,3.94,'metal',7),[box(X+sx*15.5,Z+sz*(12.6+q),13.4,3.2,4.8,'dark') for sx in(-1,1) for sz in(-1,1) for q in(-2.4,2.4)],[box(X+sx*15.5,Z+sz*12.6,5,3,7,'dark') for sx in(-1,1) for sz in(-1,1)],[box(X+s*18.4,Z+s*18.6,6,5,6.4,'white',7.2) for s in(-1,1)],box(X-12,Z+4,9,6,4.6,'white',10.9),box(X+12,Z-4,5,8,3.2,'yellow',10.9),hc(X+12,Z-9,4.8,3.4,'dark',11),[box(X+a,Z+b,l,.4,3,'rail',10.94) for a,b,l in((-13.5,-15.6,15),(13.5,-15.6,15),(-13.5,15.6,15),(10,15.6,8))]),mod('SoftCrawler',X,Z),kit.ladder(X,Z+16.3,0,10.94,0),kit.ladder(X,Z-16.3,0,10.94,180))
    # ---- control bunker, sand banked up in the north
    m.add(walls(-206,-84,40,28,10,"XWDB"),mod('SoftBlastBunker',-206,-84),hull([box(-184.6,-84+a,2.4,2,9.6,'concrete') for a in(-12.8,0,12.8)],[box(-206+a,-68.6,2,2.4,9.6,'concrete') for a in(-18.6,-7.4,7.4,18.6)],[box(-227.4,-84+a,2.4,2,9.6,'concrete') for a in(-12.8,-4.2,4.2,12.8)],box(-216.4,-68.4,7,1,8.4,'metal',.2)),kit.ladder_at(-206,-84,42.4,30.4,0,0,10.96,"W",9),[light(x,8.4,-84,'#ffe9c4',26,.9) for x in(-215,-197)],ob('SoftConsole4',-210,-89.4,180,hu=[box(0,-.4,17.8,3,5,'metal')]),ob('SoftConsole4',-210,-80.4,180,hu=[box(0,-.4,17.8,3,5,'metal')]),hull([box(x,z,1.4,1.4,5,'dark',11) for x,z in((-193,-93),(-189.6,-93))],box(-210,-78,4.4,4.4,.9,'dark',10.9)))
    m.hide("power",-192,-90,-90,0,"Between the server cabinets")
    m.add(fuel_truck(-186,-14,-24),crates(-200,46,10),ob('SoftEquipHut',-176,-52,30,hu=[box(0,0,13,9,8.5,'concrete')]))
    # ---- fuel farm: two spheres, two lying tanks, vaporiser, bridge to the pad
    for x,z,r in((-96,-116,200),(-58,-128,0)): m.add(hull(ball(x,z,28,'white',7),[box(x+12.9*math.cos(a),z+12.9*math.sin(a),1.6,1.6,17,'dark') for a in [i*math.pi/4+.39-math.radians(r) for i in range(8)]]),mod('SoftCryoSphere',x,z,r),kit.ladder_at(x,z,30.6,30.6,r,0,35,'S'),hull([cyl(x,z,10.8,.8,'white',34.2)],at(x,z,r,0,[box(0,9.8,3.2,11.4,.6,'dark',34.4)])))
    for x,z in((-103,-74),(-83,-74)): m.add(ob('SoftCryoTank',x,z,90,hu=[hc(0,0,26,9,'white',2.9),box(8,0,1.6,7.6,3.4,'dark'),box(-8,0,1.6,7.6,3.4,'dark'),box(15.2,0,3.2,5.6,6.6,'white')]))
    m.add(ob('SoftVaporiser',-122,-84,90,hu=[box(-1.6,0,9.4,6,9,'metal'),box(4.7,0,3,5.6,3.6,'metal')]),hull(at(-34,-83.5,-72.3,0,[hc(0,q,72,2.2,'metal',16) for q in(-3,0,3)]+[box(x,0,1.5,11.4,1,'dark',15) for x in(-24,0,24)]+[box(x,s*5.1,1.4,1.4,15,'dark') for x in(-24,0,24) for s in(-1,1)]+[box(-36.5,0,3,8.6,17,'metal')]+[box(36.4,0,2.6,8.4,4.6,'metal',12.02)])),mod('SoftPipeBridge',-34,-83.5,-72.3))
    m.add(ob('SoftValveSkid',-26,-40,0,12,hu=[box(0,0,14,6,5.6,'metal')]),hall(-120,-148,24,18,11,0,0,"XWDB","yellow","roof",9),kit.ladder_at(-120,-148,26,20,0,0,12,"W",-5),hull(hc(-84,-154,26,8,"rust",2,0),box(-84,-154,16,6,2,"dark")),mod("Vessel26x8",-84,-154,0,0,"#b5673f"),crates(-66,-98,30),box_truck(18,-120,60,"cargo2"))
    m.hide("spot",-96,-116,45,0,"Under the fuel sphere",(-116,8,-94)); m.hide("pipes",-14,-104,20,0,"Pipe stack at the fuel farm"); m.hide("spot",16.5,-117,150,2.8,"In the blue truck")
    # ---- radar rock
    m.add(hull(cyl(154,-114,30.4,9,"concrete2",10),cyl(154,-114,6,10,"metal",19),box(154,-114,6.4,9.6,3.4,"white",29)),mod('SoftRadarBase',154,-114,0,14),mod('SoftRadarDish',154,-114,-35,19),kit.ladder(154+15.4*math.sin(math.radians(195)),-114+15.4*math.cos(math.radians(195)),13.6,19,195))
    m.hide("rocks",110.6,-114,-90,7,"Rock den on radar hill"); m.hide("bush",128,-76,0,7,"Bush on the slope")
    # cold vapour at the tanks, a fire drum at the camp and at the west gate
    m.add([P2.fx('vapour',x,.3,z,s) for x,z,s in((-93,-82,1),(-122,-84,.8),(-60,-112,1),(-96,-101,.9))],P2.fx('vent',-58,39.6,-128,1),P2.fx('vent',-103,15,-78,.7),[(ob('SoftFireDrum',x,z,0,hu=[cyl(0,0,3,4.6,'dark')]),P2.fx('barrel',x,4.6,z,1)) for x,z in((187,58),(-214,144))])
    # ---- crew camp
    m.add(walls(214,84,44,30,13,"DWXW"),mod('SoftCrewHouse',214,84),kit.ladder_at(214,84,46,32,0,0,14,"S",12),hull(box(214,63.8,44,10,.6,'wood'),box(214,57.8,14,2.2,.32,'wood'),[box(214+x,59.4,.8,.8,11,'wood',.5) for x in(-21,-7.4,7.4,21)],box(214,64,45,11,.5,'wood',11.6),[box(214+x,84+z,4.8,3.4,3.2,'white',13.9) for x,z in((-14,-5),(2,4))],cyl(230,76,4.8,5.6,'white',13.9)),[light(x,11,84,'#ffe2b0',28,.9) for x in(203,225)],light(214,10.4,63,'#ffd9a0',22,.8),crates(210,-42,30))
    m.add(ob('SoftCampSet',236,54,0),P2.fx('campfire',236,.4,54,.9),ob('SoftBasketHoop',240,20,-90),box_truck(202,-10,80,'light2') if 0 else [])
    m.add(ob('SoftHelipad',206,-8,hu=[cyl(0,0,34.8,1.9,'concrete',-1.4)]),heli(206,-8,-60,.5),[ob('SoftPickup',x,z,r,0,c,hu=[box(0,0,17,6.6,3.4,'metal',.6),box(1.4,0,6.6,6.2,3,'metal',4)]) for x,z,r,c in((178,30,80,'#d9d3c4'),(-232,18,96,'#c9602f'),(170,104,6,'#4f7f86'))])
    # ---- supply yard
    m.add(container(120,64,20,"cargo",0,True),container(123.1,72.5,20,"cargo2"),container(121.6,68.3,20,"light2",9.1),kit.ladder_at(123.1,72.5,23.4,8.4,20,0,18.2,"S",5,0),box_truck(92,104,-10,"yellow"),ob('SoftYardShed',88,68,0,hu=[box(a*16,b*11.2,1.1,1.1,12,'dark') for a in(-1,0,1) for b in(-1,1)]+[ramp(0,s*6.1,36,12.2,3,'grate',11.9,0 if s>0 else 180) for s in(-1,1)]),ob('SoftFairingTrailer',46,84,96,hu=[box(-1,0,30,5,2.6,'white')]),hull(hc(98,-34,22,9,"white",2,70),box(98,-34,14,7,2,"dark",0,70)),mod("Vessel22x9",98,-34,70,0,"#eef1f4"))
    m.add([mod('GoodBoxes',x,z,r) for x,z,r in()],put('Goods',80,72,10,4.6,5),put('Goods',94,72,10,4.6,5),put('Workbench',88,60,12,4.8,3))
    # ---- water tower
    m.add(hull(K.tower_legs(70,146,16,40,"metal",0,13,1.4),cyl(70,146,26,19,"white",40),cyl(70,146,3,40,"white",0),box(75,146,6.4,6.4,6.6,'concrete')),mod("SoftWaterTowerV6",70,146),kit.ladder(70,146+16.7,0,44.2,0),hull([box(70+14.5*math.cos(a),146+14.5*math.sin(a),4.4,4.2,.6,"white",43.6,-math.degrees(a)) for a in [i*math.pi/10 for i in range(20)]]))
    m.hide("spot",118,65,110,0,"In the open container"); m.hide("spot",89.5,104.5,-100,2.8,"In the yellow truck"); m.hide("rocks",-42,152,200,0,"Rock den by the south road"); m.hide("bush",176,150,0,0,"Bush in the corner"); m.hide("tarp",184,84,-90,0,"Tarp at the crew building")
    # ---- gates of the south road, guard houses with fire in a drum
    for s in(-1,1): m.add(ob('SoftRoadGate',s*246,120,90*s,hu=[box(0,0,24.8,1.6,8.4,'metal'),box(-12.4,0,2.2,2.2,10,'concrete'),box(12.4,0,2.2,2.2,10,'concrete')]),ob('SoftGuardHouse',s*228,120+s*17,0 if s<0 else 180,hu=[box(0,3.7,10,.8,3.6,'concrete'),box(4.7,0,.8,7.4,3.6,'concrete'),box(-4.7,0,.8,7.4,3.6,'concrete'),box(-3.4,-3.7,3.2,.8,3.6,'concrete'),box(3.4,-3.7,3.2,.8,3.6,'concrete'),box(0,0,12.6,10.6,1.2,'roof',7.6),box(7.2,2,1.6,1.6,4,'yellow')]+[box(a*4.6,b*3.6,.8,.8,4.4,'concrete',3.4) for a in(-1,1) for b in(-1,1)]),barrier(s*206,112,90,1),barrier(s*214,128,90,1))
    # ---- lamps along the roads
    m.add([lamp(x,z,24,r) for x,z,r in((-60,109,90),(24,131,-90),(118,109,90),(140,-6,0),(-196,-52,-90),(-120,-34,90),(180,52,-90))])
FLAT=[(0,0,150,124,0,14),(-86,0,60,34,0,10),(84,26,50,26,0,8),(36,-76,24,50,0,8),(-40,76,24,50,0,8),(-150,72,96,80,0,10),(-206,-76,50,36,0,8),(-82,-106,112,112,0,12),(214,80,60,46,0,10),(121,68,40,30,20,8),(-224,-30,30,30,0,12),(224,40,30,30,0,12),(70,146,30,34,0,8),(92,104,40,14,-10,6),(18,-119,30,12,60,6),(206,-8,34,34,0,8)]
FLOORS=[(-150,78,85,57),(-206,-84,39,27),(214,84,43,29),(-120,-148,23,17)]
def ground(m):
    g=terra.Ground(500,360,64,0,'sand'); X,Z=g.X,g.Z; e=np.minimum(250-abs(X),180-abs(Z)); S=terra.smooth; flat=np.zeros_like(X)
    for x,z,w,d,r,s in FLAT: flat=np.maximum(flat,g.rect(x,z,w,d,r,s))
    road=np.maximum(g.line([(-330,120),(330,120)],16,10),g.line([(150,118),(150,-34)],14,8)); crawl=g.line([(-150,44),(-148,22),(-138,6),(-118,0),(-60,0)],28,8); free=1-np.maximum(np.maximum(flat,road),crawl)
    bank=g.rect(-206,-108,44,14,0,14); g.h=np.maximum(g.h,9.4*np.clip((Z+136)/26,0,1)*S((Z*-1-98.0)/1.0)*S(1-(abs(X+206)-20)/16))
    dune=1.3*g.noise(76,3)+.55*g.noise(26,11,2); g.add(dune+.2,free)
    g.add(5.5*S(1-(e+6)/44)*(.55+.75*(g.noise(60,21,2)+.3)).clip(0,1.3),1-np.maximum(road,flat*.85))                 # sand hills along the fence
    wash=g.line([(66,-250),(74,-168),(58,-132),(76,-100),(118,-44),(178,-34),(262,-30)],13,13); g.add(-2.2,wash*(1-road)*(1-flat))   # dry river bed
    # radar rock: shoulder 7, plateau 14, uneven outline, 3 ways up
    a=np.arctan2(Z+110,X-151); w=1+.10*np.sin(3*a+1)+.07*np.sin(5*a+2.2)+.05*np.sin(8*a); d1=np.hypot((X-150)/1.06,(Z+108)/.96)/w; d2=np.hypot(X-155,(Z+114)*1.02)/w; h1=7*S(1-(d1-41)/9); h2=7*S(1-(d2-26)/8); hill=h1+h2+.5*g.noise(18,31,2)*S(1-(d1-30)/18); g.h=np.maximum(g.h,g.h*(1-S(h1/3))+hill)
    ways=[[(92,-48,.1),(100,-58,1.6),(112,-70,5.2),(120,-78,7)],[(152,-34,.1),(152,-50,3.2),(151,-64,6.6),(152,-72,9),(153,-86,14)],[(232,-102,.2),(214,-104,2.8),(197,-107,6.8),(188,-108,9),(177,-110,14)]]
    for pts in ways:
        for p,q in zip(pts,pts[1:]):
            dx,dz=q[0]-p[0],q[1]-p[1]; L2=dx*dx+dz*dz; t=((X-p[0])*dx+(Z-p[1])*dz)/L2; k=np.hypot(X-p[0]-np.clip(t,0,1)*dx,Z-p[1]-np.clip(t,0,1)*dz); g.to(p[2]+(q[2]-p[2])*np.clip(t,0,1),S(1-(k-5.5)/5.5))
    g.to(12.5,g.disc(154,-114,13,3))
    # trench: 1.2 deep, runs out to both sides
    tr=g.rect(0,0,20,106,0,2); g.h=np.where(abs(X)<14,np.where(abs(Z)<56,-1.2,g.h),g.h)
    for s in(-1,1): t=np.clip((abs(Z)-54)/44,0,1); g.to(-1.2+1.2*t,(Z*s>54)*(Z*s<100)*S(1-(abs(X)-(10+9*t))/5))
    # colours
    g.paint('sandstone',(hill>1.5)*1.,.5); g.steep('sandstone',.62); g.paint('ground',wash*(1-road),.55); g.paint('ground',np.maximum.reduce([g.rect(-78,-108,104,96,0,6),g.rect(121,72,54,48,10,6),g.rect(214,60,56,20,0,6)])+.25*g.noise(14,5,2),.55)
    for pts in ways: g.paint('ground',g.line(pts,8,3),.5)
    g.paint('concrete',g.rect(-150,28,88,38,0,3),.5); g.paint('pavement',crawl*(Z<20),.75); g.paint('ground',g.line([(-150,30),(-138,6),(-118,0),(-60,0)],8,2)*(Z<9),.6)
    g.paint('asphalt',road+.10*g.noise(12,41,2),.62); g.paint('concrete',(abs(X)<16)*(abs(Z)<100)*1.*(abs(X)<10+9*np.clip((abs(Z)-54)/44,0,1)),.5); g.paint('basalt',(abs(X)<13)*(abs(Z+6)<30+5*g.noise(9,8,2))*1.,.5)
    done(m,g)
    for x,z,w,d in FLOORS: g.to(-.25,g.rect(x,z,w-3,d-3,0,3))
    g.meet(m.name); return g
def done(m,g):
    """levels the ground under what stands on it"""
    for p in m.P:
        if p['s'] in('box','cyl','ramp') and -1<=p['y']<1 and not p.get('deco') and p['c'] not in('clear','water') and max(p['w'],p['d'])<60 and p['h']>.5: g.to(min(p['y'],0)-.12,g.rect(p['x'],p['z'],p['w']+2,(p['d'] if p['s']!='cyl' else p['w'])+2,p['r'],5)*(g.h>-1.05))
def late(m):
    r=np.random.default_rng(39); g=m.G; L=natural.busy(m); o=[]
    def y(x,z): return float(g.at(x,z))
    BX={'MeshCragA':(17.5,9.6,6.4),'MeshCragB':(11.5,13,5.4),'MeshCragC':(25,5.4,7),'MeshBoulder':(5.6,5.4,4.2),'MeshBoulderB':(4,3.5,3),'MeshSpire':(4.6,21,4.4)}
    def cr(n,x,z,t=0,s=1,dy=0): w,h,d=BX[n]; o.append(mod(n,x,z,t,y(x,z)+dy,sx=s,sy=s,sz=s)); o.extend(hull(box(x,z,w*s,d*s,h*s,'rock',y(x,z)+dy,t)))
    # cliffs of the radar rock: N and E side, some in the south west
    for n,x,z,t,s,dy in(('MeshCragA',150,-152,184,1.05,-1),('MeshCragB',124,-146,150,.95,-1),('MeshCragC',176,-146,205,1,-1),('MeshCragB',196,-128,240,.9,-1.5),('MeshCragA',196,-88,300,.8,-1.5),('MeshBoulder',178,-68,20,1.2,-1),('MeshCragC',105,-100,75,.8,-1.2),('MeshBoulder',104,-128,110,1.2,-1),('MeshCragA',133,-65,8,.95,-1.6),
        ('MeshCragC',168,-140,190,.8,-2),('MeshBoulder',134,-136,60,1.1,-1.5),('MeshBoulderB',180,-126,40,1.2,-1),('MeshBoulder',186,-90,10,.8,-1),('MeshBoulderB',138,-92,200,1,-.8)): cr(n,x,z,t,s,dy)
    # rocks and plants in the open: dry river, fence corners, south
    for n,x,z,t,s_,dy in (('MeshCragA',92,-160,20,1,-1.4),('MeshCragC',64,-150,-60,.9,-1.6),('MeshSpire',108,-148,30,.9,-2),('MeshBoulder',80,-128,80,1.2,-1),('MeshBoulderB',58,-104,10,1.2,-.7),('MeshBoulder',44,-164,200,1.1,-1),('MeshBoulderB',70,-88,120,1,-.7),('MeshCragB',-226,-158,30,1,-1.4),('MeshBoulder',-206,-160,140,1.2,-1),('MeshBoulderB',-240,-134,0,1.2,-.7),
        ('MeshCragA',222,-160,-40,1,-1.4),('MeshBoulder',204,-146,60,1.1,-1),('MeshBoulderB',240,-138,10,1.2,-.7),('MeshCragB',-236,-62,200,.8,-1.4),('MeshBoulder',-236,-48,20,.9,-1),('MeshCragA',-226,154,10,1,-1.4),('MeshBoulder',-206,160,100,1.1,-1),('MeshBoulderB',-110,158,0,1.2,-.7),('MeshCragC',-76,162,12,.9,-1.4),('MeshBoulder',-22,152,60,1,-1),('MeshCragB',116,160,60,.8,-1.4),('MeshBoulderB',134,154,30,1.2,-.7),('MeshCragC',204,164,-8,.9,-1.4),('MeshBoulder',188,158,200,1,-1),
        ('MeshBoulder',238,-20,30,1.2,-1),('MeshBoulderB',184,-24,80,1.1,-.7),('MeshBoulderB',118,-30,0,1,-.7),('MeshBoulderB',-138,-66,60,1.2,-.7),('MeshBoulder',-242,-6,100,1,-1),('MeshBoulderB',-206,8,15,1.1,-.7)):
        cr(n,x,z,t,s_,dy)
    m.add(o); L=natural.busy(m); G=g
    keep=lambda x,z:G.mat(x,z) in('sand','ground','sandstone') and v6.stand(m,x,z,y(x,z))<=y(x,z)+.1 and all((x-h['x'])**2+(z-h['z'])**2>90 for h in m.hides)
    P_=[]
    def scat(n,names,a,b,room,far=0,q=(0,0)):
        k=0
        for _ in range(n*40):
            if k>=n: break
            if far: x,z=natural.rim(m,r,r.uniform(*q))
            else: x,z=r.uniform(-244,244),r.uniform(-174,174)
            if not far and (not keep(x,z) or natural.ground(L,x,z,room) is None and np.any((abs(x-L[:,0])<L[:,2]+room+3)&(abs(z-L[:,1])<L[:,3]+room+3))): continue
            if any((x-c)**2+(z-e)**2<room*room*4 for c,e in P_): continue
            h=y(x,z) if abs(x)<290 and abs(z)<220 else natural.height(m.name,x,z)
            s=float(r.uniform(a,b)); m.P.append(mod(str(r.choice(names)),x,z,float(r.uniform(0,360)),h-.15*s,sx=s,sy=s,sz=s)); P_.append((x,z)); k+=1
    scat(26,['SoftDry'],.8,1.3,2); scat(22,['SoftGrass'],.9,1.5,1.6); scat(12,['SoftAgave'],.8,1.3,2.4); scat(7,['CactusA','CactusB','CactusC'],.75,1.05,5)
    scat(16,['CactusA','CactusC','CactusB'],.9,1.3,8,1,(10,110)); scat(34,['SoftDry','SoftSage','SoftGrass'],1.2,2.0,6,1,(6,70)); scat(16,['MeshCragA','MeshCragB','MeshBoulder','MeshCragC','MeshSpire'],1.1,2.0,16,1,(14,130))
    # fence all round, it follows the ground
    for x0,z0,x1,z1 in((-247,-177,247,-177),(247,-177,247,106),(247,134,247,177),(247,177,-247,177),(-247,177,-247,134),(-247,106,-247,-177)):
        L_=math.hypot(x1-x0,z1-z0); n=max(1,round(L_/20)); t=math.degrees(math.atan2(-(z1-z0),x1-x0))
        for i in range(n):
            q=(i+.5)/n; x,z=x0+(x1-x0)*q,z0+(z1-z0)*q; h=min(y(x0+(x1-x0)*p,z0+(z1-z0)*p) for p in(i/n+.002,q,(i+1)/n-.002)); m.P+=ob('SoftFence20',x,z,t,h-.1,s=(L_/n/20,1,1),hu=[box(0,0,L_/n,.5,8.4,'dark')])
    for h in m.hides: h['y']=v6.stand(m,h['x'],h['z'],h['y'],5)
    for q in m.P:   # hide rocks and bushes follow the ground
        if q['s']=='mod' and q['m']=='Rock1sand': q['y']=y(q['x'],q['z'])-.3
    m.P=[q for q in m.P if not(q['s']=='mod' and q['m']=='HideDryBush')]+[mod('SoftSage',h['x'],h['z'],20,y(h['x'],h['z'])-.2,sx=1.1,sy=1.05,sz=1.1) for h in m.hides if h['k']=='bush']+[mod('SoftSage',h['x']+a,h['z']+b,c,y(h['x']+a,h['z']+b)-.2,sx=.75,sy=.7,sz=.75) for h in m.hides if h['k']=='bush' for a,b,c in((5,3,90),(-5,2,200))]
