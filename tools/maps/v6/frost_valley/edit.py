"""Frost Valley v6: mining village No. 7, cut off by an avalanche. Everything is placed new.
ground = src/land.py (terrain), landscape = src/back.py -> Back.pkl, models = src/models.py, wood.py, things.py, camp.py -> models.pkl"""
import sys, math, numpy as np; sys.path.insert(0,'/root/v6/frost_valley/src'); sys.path.insert(0,'/root/mp')
import land, kit as K, v6; from ml import Rz,Rx
from shape import *
nature=False
C_=v6.cyl; B_=v6.box
def fvn(n): return 'MeshFv'+n[4:] if n.startswith('Mesh') else 'SoftFv'+n[4:] if n.startswith('Soft') else 'MeshFvIceSlabs' if n=='IceSlabs' else 'SoftFv'+n   # names in models.pkl. Soft + SOLID list = exactly these shapes, nothing automatic
def bar(a,b,w):
    """slanted beam from a to b"""
    a,b=np.array(a,float),np.array(b,float); d=b-a; l=np.linalg.norm(d); d/=l; u=np.array([0,0,1.]) if abs(d[1])>.8 else np.array([0,1.,0]); e=np.cross(d,u); e/=np.linalg.norm(e); return (1,(a+b)/2,np.stack([e,d,np.cross(e,d)],1),np.array([w,l,w]))
pm=(-1,1)
# what you bump into, by hand: few and tight shapes
SOLID={'DeadTree':[C_(-1,11,.8)],'IceHole':[B_(3.4,0,0,1.4,1.5,1.4),C_(0,1.1,.7,2.6,2)],'LiftChair':[B_(0,-8.3,.2,4.6,2.3,2)],'Fence8':[B_(0,-.6,0,8.3,3.6,.6)],
 'MineTunnel':[B_(x,-.4,z*12.6,1.6,12.4,1.6) for x in(-47.6,-32,-16,0,16,32,47.6) for z in pm]+[B_(0,-1,z*15.2,98,15,2.4) for z in pm]+[B_(x,11.7,0,1.7,1.4,27) for x in(-47.6,-32,-16,0,16,32,47.6)]+[B_(0,13.1,0,97,1.2,28)],
 'Tent':[B_(s*6.3,-.2,0,.4,3.2,12.2) for s in pm]+[B_(s*4.86,4.2,0,4.4,.3,12.2,Rz(-s*45)) for s in pm]+[B_(s*1.66,7.1,0,4.3,.3,12.2,Rz(-s*39)) for s in pm]+[B_(0,0,-6,12,6,.4),B_(-3.6,0,-3,2.6,1.6,5.6),B_(3.6,0,-3.6,3,2.6,2.4)],
 'LiftHead':[bar((a*5,-1.4,b*4.4),(a*4.2,12.6,b*3.8),1.2) for a in pm for b in pm]+[B_(0,12.2,0,11.4,.8,10),B_(0,12.9,0,3,3,3),B_(0,16.1,0,10.6,.6,10.6),B_(0,19.6,0,14,.6,14.6,Rx(10)),B_(-3.4,12.9,2.6,2.2,3,2.4)],
 'FirePit':[C_(-.2,1.4,3.0),C_(1.4,6,.5)],'WoodStack':[B_(0,-.8,0,8.4,5.9,3.4),B_(0,5.1,0,9.2,.7,4.2,Rx(7))],'BoardStack':[B_(0,-.4,0,12.3,5,5.2)],
 'LogDeck':[B_(0,-.3,0,20.4,2.9,10.8),B_(0,2.6,0,20.4,2.3,8),B_(0,4.9,0,20.4,2.2,5.2)]+[bar((x,-1,s*5.6),(x,4.2,s*6.2),.8) for x in(-6.5,6.5) for s in pm],
 'SnowCat':[B_(0,-.1,s*3.7,14.8,3.7,2.9) for s in pm]+[B_(-.6,2.4,0,14.6,1.8,4.9),B_(-1.1,4,0,13.0,2.6,7.4),B_(1.6,6.3,0,5.8,4.0,6.6),B_(9.2,.8,0,1.3,3.4,12.8)],
 'Well':[C_(-.6,2.9,3.0),B_(-3,0,0,.7,7.4,.7),B_(3,0,0,.7,7.4,.7)]+[B_(0,7.5,s*1.55,8.4,.7,4.2,Rx(s*38)) for s in pm],
 'SawLine':[B_(0,1.9,0,34,1.2,4),B_(-9.3,2.9,.1,12.3,2.3,2.3),B_(9.5,2.9,.1,11.2,1.7,2.4),B_(0,.4,-.2,5.8,6.2,1.1),B_(1,0,-4.2,4.8,4.4,2.8)]+[B_(x,-.1,0,.7,2,4) for x in(-16,-8,8,16)]+[B_(0,0,2.8,4.6,1,3)],
 'Table8':[B_(0,0,0,8,3.1,3.6)]+[B_(0,0,q*2.9,7.6,1.8,1.2) for q in pm],'OreCart':[B_(0,.1,0,5.8,4.6,3.4)],'OreCartEmpty':[B_(0,.1,0,5.8,4.0,3.4)],
 'Boat':[B_(0,-.6,0,8,2.6,4.8),B_(5,.2,0,3,3,2.4),B_(-5,.2,0,3,3,2.4)],'CargoSled':[B_(-.2,0,0,9.6,2,3.8),B_(-2.8,1.9,0,3.1,3.1,3.3),B_(1.4,1.9,0,3.8,2,3.2)],
 'FishHut':[B_(s*3.85,0,0,.5,7.4,7) for s in pm]+[B_(s*2.8,.3,3.4,1.9,7.4,.4) for s in pm]+[B_(0,.3,-3.4,7.6,7.6,.4),B_(0,7.1,3.4,4,.9,.4),B_(0,0,0,7.6,.55,6.9),B_(0,8,0,9.6,.7,9,Rx(9)),B_(-2.6,.5,-1.6,1.8,1.7,3),B_(2.3,.5,-2,1.6,2.2,1.6)],
 'LanternPost':[B_(0,-1.4,0,.8,12.2,.8),B_(1.6,9.8,0,3.2,.6,.6),C_(7.3,9.3,.65,2.7,0)],'SignPost':[B_(0,-1.2,0,.7,9,.7)],'Pew':[B_(0,0,0,6.6,1.8,1.7),B_(0,1.8,-.75,6.6,2.2,.4)],'Altar':[B_(0,0,0,8,.5,5),B_(0,.5,0,5.4,3.3,2.7)],
 'Hearth':[B_(s*1.75,0,0,1.2,3.9,2.7) for s in pm]+[B_(0,0,-1.1,4.6,3.9,.4),B_(0,3.9,0,5,1.5,3),B_(0,5.3,-.1,4,5.7,2.2),B_(0,-.1,.5,5.2,.5,4)],
 'Stove':[B_(-1.8,0,0,4,3.5,2.6),B_(2.2,0,0,4.2,3.3,2.5),B_(-.6,3.4,-.6,.7,5.4,.7),B_(2.2,6.2,-.7,4,1,1)],
 'Snowman2':[C_(-.3,3.1,1.7),C_(3.1,6.8,1.15)],'SeatLog':[B_(0,-.2,0,6.8,2,1.8)],'FireDrum':[C_(0,3.4,1.3)],'BufferStop':[B_(.8,-.5,0,2.6,4,5.4)],'FallenTree':[bar((-10,1,0),(9,.7,0),1.8)],
 'LiftMast':[B_(0,-1.6,0,4.2,2.7,4.2),C_(1,34.5,.95),B_(0,33.6,0,1.2,1.1,13)],
 'Headframe':[bar((a*6,-1.6,b*5),(a*2.6,27,b*2.8),1.4) for a in pm for b in pm]+[bar((a*2.6,25,2.6),(a*4.4,-1.4,17),1.4) for a in pm]+[B_(0,26.6,0,8.4,.8,9.4),B_(0,28,0,.7,6.6,6.6),B_(0,-1,-2.6,5.8,2.9,5.2),C_(2.6,5,1.6,0,-2.6)]+[B_(0,y,a*z,2*x,.8,.8) for y,x,z in((6,5.3,4.5),(13,4.5,4),(20,3.6,3.5)) for a in pm]
  +[B_(0,0,19.8,10.8,8.4,1.2),B_(0,-1.5,16,11,1.8,8.4),B_(0,8.3,16,13,1,11.4,Rx(17)),B_(0,.3,16.6,4,3.6,2.6),B_(3.4,.3,17,1.8,2.6,2.4)]+[B_(s*5.2,0,16,1.2,8.4,8.4) for s in pm]+[B_(s*3.8,0,12.2,3.2,8,1.2) for s in pm]}
def cab(w,d,h):
    """log ends at the corners, roof, chimney; walls and floor are boxes of the layout"""
    g=d*.36; run,ri=d/2+2.3,g+.9; an=math.degrees(math.atan2(ri,run)); L=math.hypot(run,ri); top=h+.5+g+.45; o=[B_(a*(w/2-.4),0,b*(d/2-.4),3.6,h,3.6) for a in pm for b in pm]
    return o+[(1,np.array([0,top-ri/2+.35,s*run/2]),Rx(s*an),np.array([w+3.8,1.9,L+.3])) for s in pm]+[B_(w*.28,h,-d*.18,3.8,g+5.6,3.8)]
SOLID.update({f'Cabin{w}x{d}x{h}{k}':cab(w,d,h) for w,d,h,k in((34,26,11,'DWDW'),(30,24,11,'WDWD'),(36,26,12,'DBDW'),(30,24,11,'WDBD'),(28,24,11,'DWDB'),(28,24,11,'DBDW'))})
_t=math.hypot(14,15.17); SOLID.update(Chapel=[(1,np.array([0,24.5-15.17/2,s*7]),Rx(s*47.3),np.array([33,1.7,_t])) for s in pm]+[B_(-10,19,0,8.6,19.5,8.6),B_(-10,38,0,10,5,10),B_(-10,43,0,4,11,4)]+[B_(s*15.9,-.6,0,3.6,.85,11.4) for s in pm],
 Lookout=[bar((a*8.6,-1.2,b*8.6),(a*7,26.6,b*7),1.5) for a in pm for b in pm]+[B_(0,26,0,20,1.5,20),B_(0,27.5,0,14,2.4,14),B_(0,29.9,0,8,2.6,8)],
 LogBridge=[B_(s*19.2,-10,0,4,8.6,10.8) for s in pm]+[B_(0,-2.4,0,41,1.8,9)],
 ArchBridge=[B_(s*17.6,-10,0,6.4,8.8,15) for s in pm]+[bar((s*14.4,-6.2,0),(s*8.5,-2.3,0),2) for s in ()]+[(1,np.array([s*11.4,-3.6,0]),Rz(-s*38),np.array([8,1.4,16.2])) for s in pm]+[B_(0,-1.9,0,17,.7,16.2)],
 IceFall=[B_(0,-9,-.5,29,29,6),B_(0,20,-.5,23,11.5,5),B_(0,-9,5.5,26,2.4,6)])
SOLID['LiftChair']=[B_(0,-8.3,.2,4.6,2.3,2)]
SOLID={fvn(k):v for k,v in SOLID.items()}
G=None
def edit(m):
    global G
    from props2 import cabin,mod,hull,fx,sign,light,hall,hide,REG
    from props3 import put
    G=land.ground(); y=lambda x,z,d=0:float(G.at(x,z))+d
    m.P=[K.box(0,0,1,1,1,'rock',-14)]; m.water=[]; m.hides.clear(); A=m.add
    level=[] # places that are made flat: x,z,w,d,r,height
    FL=dict(FirePit=(14,14),Well=(8,8),WoodStack=(10,5),LogDeck=(21,13),BoardStack=(13,6),SnowCat=(20,12),Tent=(18,16),CargoSled=(12,5),FireDrum=(4,4))
    def on(n,x,z,r=0,s=1,d=0,**k):
        if n in FL: level.append((x,z,*FL[n],r,y(x,z)))
        return mod(n,x,z,r,y(x,z,d),sx=s,sy=s,sz=s,**k)
    def hd(k,x,z,r,yy,note): # hiding place; yy None = on the ground there
        if yy is None: yy=y(x,z); level.append((x,z,11,9,r,yy))
        m.hide(k,x,z,r,round(yy,2),note)
    # --- rock and ice -----------------------------------------------------------------------------------------------
    for s in(-1,1):
        cuts=[-186,-141 if s<0 else -130,-96,-74 if s>0 else -58,-26,0,26,58 if s>0 else 74,100,142 if s>0 else 134,176]
        for i,(a,b) in enumerate(zip(cuts,cuts[1:])): A(mod(f'MeshBank{"W" if s<0 else "E"}{i}',0,(a+b)/2))
    A([mod(f'MeshCrag{i}',*HILL) for i in range(4)],[mod(f'MeshFallCliff{i}',0,-190) for i in range(4)],mod('IceFall',0,-196.5),mod('IceSlabs',float(cx(177)),178,0,-8.1))
    A([mod(n,*MINE) for n in('MeshMineSW','MeshMineNW','MeshMineN1','MeshMineE0','MeshMineE1','MeshMineRoof','MineTunnel')],mod('MeshPortalW',72,79),mod('MeshPortalE',168,79),mod('MeshRockfall',96,75.6,0),mod('MeshRockfall',143,82.4,180))
    A(hull(K.box(120,79,95,37,3.7,'rock',13.6),[K.box(*q,'rock') for q in((96,69,9,7,11),(96,75.4,11.5,4,5),(143,89,9,7,11),(143,82.6,11.5,4,5))],[K.box(120,79+s*14.6,96,1.4,13.4,'rock') for s in(-1,1)]))
    # --- bridges --------------------------------------------------------------------------------------------------------
    A(hull(K.box(0,0,41,14,1.4,'rock',-1.4),[K.box(0,s*7.2,41,1.7,3.4,'rock') for s in(-1,1)]),mod('ArchBridge',0,0))
    for z in(-52,52): A(hull(K.box(0,z,40.6,9.4,.6,'wood',-.62),[K.box(0,z+s*4.5,39,.6,3.1,'wood') for s in(-1,1)]),mod('LogBridge',0,z,0 if z<0 else 180))
    # --- cabins ----------------------------------------------------------------------------------------------------------
    S_=['DWDW','WDWD','DBDW','WDBD','DWDB','DWDW','WDWD','DBDW','WDWD']
    for i,((x,z,w,d,r),sd) in enumerate(zip(land.CABINS,S_)):
        L=cabin(x,z,w,d,12 if w==36 else 11,r,0,sd)
        if i==8: # chapel: same walls, own look
            L=[q for q in L if q['s'] not in('fx','light') and not(q.get('hull') and q['h']<6 and q['y']>=11 and q['w']<4)]
            for q in L:
                if q['s']=='mod': q['m']='Chapel'
            A(L,K.at(x,z,r,0,[mod('Altar',12-1.2,0,-90) if 0 else mod('Altar',0,-7.6,0),*[mod('Pew',s*6.4,z_,180) for s in(-1,1) for z_ in(1.2,5.2)],light(0,9,0,'#ffc988',30,1.3)])); continue
        q=r if x<0 else r-180; hh=12 if w==36 else 11
        A(L,K.at(x,z,q,0,[mod('Hearth',w*.28,-d*.18),fx('fireplace',w*.28,.7,-d*.18+.2),mod('Table8',-w*.2,d*.2,0),*(put("Bunk",w*.5-3.8,d*.5-6.6,3.4,6.4,8) if i%3==1 else [mod('Stove',-w*.5+6.8,-d*.5+3.0)])]))
    hd("loft",-174,88,20,0,"Under the loft bed in the west cabin"); hd("crate",-62,121,150,None,"Crate behind the mill cabin"); hd("barrels",-132,68,-60,None,"Barrels at the long cabin"); hd("loft",174,-88,200,0,"Under the loft bed in the east cabin"); hd("barrels",62,-117,-30,None,"Barrels behind the chapel")
    # --- west hill: look-out, lift station -----------------------------------------------------------------------------
    h=y(-126,-68); A(K.at(-126,-68,0,h,hull([K.box(a*8,b*8,1.4,1.4,26,'wood') for a in(-1,1) for b in(-1,1)],K.box(0,0,17,17,1,'wood',15),K.box(0,-7.6,16,1,3.4,'wood',16),K.box(0,7.6,16,1,3.4,'wood',16),K.box(7.6,0,1,14,3.4,'wood',16),K.box(-7.6,-5,1,5,3.4,'wood',16),K.box(-7.6,5,1,5,3.4,'wood',16),K.box(0,0,17,17,3,'wood',27))+[mod('Lookout'),light(0,23.6,0,'#ffbf73',26,1.2)]),K.ladder(-134.5,-68,h,h+16,-90))
    a=np.array(land.LIFT[0]); b=np.array(land.LIFT[1]); u=(b-a)/np.linalg.norm(b-a); r0=-math.degrees(math.atan2(u[1],u[0])); import camp_line as CL
    A(mod('LiftHead',*a,r0,y(*a)),mod('LiftHead',*b,r0+180,y(*b)),[on('LiftMast',px,pz,r0,d=-y(px,pz)) for px,pz in land.MASTS],mod('SoftLiftCable'))
    for i,t in enumerate((.20,.30,.42,.52,.60,.72,.80)): s=1 if i%2 else -1; p=a+(b-a)*t+np.array([-u[1],u[0]])*5.3*s; A(mod('LiftChair',*p,math.degrees(math.atan2(u[0],u[1]))+(0 if s>0 else 180),CL.cable_y(t,y(*a)+16.4,y(*b)+16.4)))
    hd("rocks",-82.6,-62,90,None,"Rock den on the west hill"); hd("bush",-150,-40,0,None,"Bush on the west hill")
    # --- mine hill -------------------------------------------------------------------------------------------------------
    A(mod('Headframe',124,48.5,90,y(124,48.5)),[mod('SoftRails',x,79,0,.0) for x in(64,176,190)],mod('BufferStop',56.6,79,180,y(57,79)),mod('OreCart',118,79,0,.55),mod('OreCartEmpty',62,79,0,.55),mod('OreCart',182,79,0,.55),mod('OreCartEmpty',196,72,38,y(196,72,.1)),[light(x,9.4,81.5,'#ffc27a',28,1.6) for x in(88,120,152)],[sign('MINE No. 7',x,17.7,79,q,10,2,'#3a2413','') for x,q in((68.42,270),(171.58,90))])
    hd("crate",110,70,0,0,"Crate in the mine"); hd("rocks",96,108,180,None,"Rock den on the mine hill"); hd("tarp",146,104,-90,None,"Tarp on the mine hill")
    # --- west village square: fire, well -------------------------------------------------------------------------------
    A(on('FirePit',-82,24),fx('campfire',-82,y(-82,24,.35),24),light(-82,y(-82,24,3),24,'#ff9a4a',30,2.2),[on('SeatLog',-82+6.6*math.cos(q),24+6.6*math.sin(q),90-math.degrees(q)) for q in(.5,2.4,4.4)],on('Well',-104,95,20),on('Snowman2',-88,104,40),on('Snowman2',-152,136,-60),on('Snowman2',90,-74,-140),on('SignPost',-52,18,20),on('SignPost',58,-6,200))
    A([on('WoodStack',*q) for q in((-138,144,-20),(-68,60,60),(-60,-90,30),(38,62,20),(214,-44,80))],[on('LogDeck',*q) for q in((-150,-124,-30),(67,-47,92),(143,-54,80))],[on('BoardStack',*q) for q in((139,-22,86),(128,-14,10),(178,-164,8))])
    # --- saw mill ----------------------------------------------------------------------------------------------------------
    A(hall(104,-46,46,28,13,0,0,"ODOB","wood","roof",12),K.ladder_at(104,-46,48,30,0,0,14,"W",9),mod('SawLine',101,-47)); hd("crate",121,-38.4,180,0,"Crate in the sawmill")
    # --- camps -------------------------------------------------------------------------------------------------------------
    A(on('SnowCat',-181,136,-52),on('Tent',-222,128,62),on('CargoSled',-204,170,8),on('Fence8',-226,152,90),on('Fence8',-226,160.4,90),on('FireDrum',-206,132),fx('barrel',-206,y(-206,132,3.3),132))
    A(on('SnowCat',181,-137,128),on('Tent',222,-122,-116),on('CargoSled',204,-170,188),on('Fence8',226,-152,90),on('Fence8',226,-160.4,90),on('FireDrum',206,-131),fx('barrel',206,y(206,-131,3.3),-131))
    # --- river -------------------------------------------------------------------------------------------------------------
    A(mod('FishHut',5,104,-28,-8.05),mod('IceHole',-4,113,30,-8),mod('Boat',-5,-104,72,-8.1),mod('MeshRockB',9,-122,30,-8.3,sx=.8,sy=.8,sz=.8),mod('MeshRockC',-9,150,80,-8.3),mod('MeshRockA',10,34,100,-8.3,sx=.7,sy=.7,sz=.7))
    hd("rocks",-5,20,90,-8,"Ice rocks under the bridge"); hd("crate",6,-34,-90,-8,"Crate on the ice")
    # --- lanterns ----------------------------------------------------------------------------------------------------------
    for x,z,r in((-130,112,70),(-72,44,200),(-186,62,-20),(-30,14,60),(126,-108,250),(80,-22,20),(186,-62,160),(30,-14,240)): h=y(x,z); c,s=math.cos(math.radians(r)),math.sin(math.radians(r)); A(mod('LanternPost',x,z,r,h),light(x+2.7*c,h+7.8,z-2.7*s,'#ffca82',28,1.5))
    # --- trees: groups, not rows ---------------------------------------------------------------------------------------------
    T=[(-210,-40,24),(-198,-72,28),(-214,-104,25),(-186,-118,27),(-204,-150,24),(-160,-152,26),(-122,-164,28),(-78,-152,24),(-66,-164,26),(-176,-14,22),(-72,-112,25),(-54,-134,22),(-228,62,24),(-224,-8,26),(-142,170,26),(-84,166,24),(-26,118,22),(-160,60,22),(-134,98,21),(-60,148,25),(-36,34,20),
     (212,40,24),(206,104,28),(222,112,25),(196,160,27),(66,154,24),(150,164,26),(92,168,28),(44,160,24),(188,20,22),(228,-62,24),(142,-168,26),(82,-166,24),(28,-118,22),(222,-96,24),(38,-52,20),(32,24,21),(150,34,20),(94,26,23),(160,112,18),(84,104,17),(104,112,20),
     (-216,-88,20),(-190,-134,21),(-146,-164,23),(-108,-150,21),(-222,-126,23),(-228,-60,21),(-232,92,20),(-120,172,22),(234,20,22),(232,84,24),(170,170,22),(120,172,24),(236,-30,20),(160,-160,22),(-30,-160,22),(30,166,21),(60,-158,23)]
    for i,(x,z,h_) in enumerate(T): n='FirABC'[3+i%3]; s=h_/24; A(mod('SoftFir'+'ABC'[i%3],x,z,(x*37+z*11)%360,y(x,z,-.2),sx=s,sy=s,sz=s))
    A(hull([K.cyl(x,z,2.2,18,'trunk',y(x,z,-.5)) for x,z,_ in T]))
    A([on('SoftFirYoung',x,z,x*7%360,s,-.2) for x,z,s in((-200,-56,.9),(-170,-140,1.1),(-84,-154,1),(-150,58,.8),(-70,158,1),(-32,126,.8),(52,150,1),(80,160,.9),(204,54,1),(214,-104,.9),(150,-172,1),(34,-128,.8),(160,40,.9),(100,34,.8),(-212,-28,1),(218,120,1),(-146,162,.9),(76,-158,1),(170,40,1),(-186,-164,1.2))])
    A([on('DeadTree',x,z,r) for x,z,r in((-128,-138,10),(-106,-120,120),(-160,-108,60),(-84,-126,200),(-176,-100,20))],[on('FallenTree',x,z,r) for x,z,r in((-118,-128,35),(-92,-112,-20),(-140,-146,80),(-190,-92,60),(172,150,20))])
    # loose rocks
    A([on(n,x,z,r,s,-.3) for n,x,z,r,s in(('MeshRockA',-40,-98,20,1),('MeshRockB',-204,-128,60,1),('MeshRockA',42,-156,30,1),('MeshRockB',46,88,50,1.05),('MeshRockC',208,128,10,1),('MeshRockB',-178,-62,120,1.1),('MeshRockC',-166,-34,40,1),('MeshRockA',180,54,200,1),('MeshRockC',72,30,70,1),('MeshRockB',176,34,0,.9),('MeshRockA',-74,-86,250,.9),('MeshRockB',108,60,20,.9),('MeshRockC',150,54,160,.8),('MeshRockA',228,154,90,1.2),('MeshRockB',-230,20,10,1),('MeshRockC',-232,-150,60,1.2),('MeshRockA',236,-90,140,1.1))])
    A([on('MeshStones',x,z,x*13%360,1,-.1) for x,z in((-24,-34),(-36,-6),(34,8),(66,60),(62,96),(-164,-10),(-90,-20),(-58,-32),(120,12),(150,10),(-120,150),(130,-140),(-190,84),(200,-10),(84,128),(-24,92),(26,-96),(110,-90))])
    # fences by the houses
    for x,z,r,n in((-128,38,8,3),(-84,130,-12,2),(-176,118,20,2),(-212,38,80,2),(182,-116,20,2),(92,-114,-12,2),(214,-12,80,2),(34,-104,-30,2)):
        for i in range(n): c,s=math.cos(math.radians(r)),-math.sin(math.radians(r)); A(on('Fence8',x+c*8.3*i,z+s*8.3*i,r))
    hd("bush",-104,-150,0,None,"Bush in the woods"); hd("tarp",-52,-110,-40,None,"Tarp in the woods"); hd("bush",-50,170,0,None,"Bush by the south fence"); hd("bush",66,140,0,None,"Bush by the east ramp"); hd("bush",222,0,0,None,"Bush at the east cabin")
    # hiding things stand on the new ground, in the new look
    for q in m.P:
        if q['s']=='mod' and q['m']=='Rock1snow': q['m']='MeshRockDen'
        if q['s']=='mod' and q['m'] in('HideSnowBush','SnowBush'): q['m']='SoftBush'
    den=[h for h in m.hides if h['k']=='rocks']
    m.P=[q for q in m.P if not(q.get('hull') and q['c']=='rock' and any(abs(q['x']-h['x'])<8 and abs(q['z']-h['z'])<8 and abs(q['y']-h['y'])<8 for h in den) and q['w']<14 and q['h']<8)]
    for h in den: m.add(hull(K.at(h['x'],h['z'],h['r'],h['y'],[K.box(-6.3,0,4.6,6.6,7,'rock'),K.box(6.3,0,4.6,6.6,6.6,'rock'),K.box(0,-4.8,7,2.4,2.8,'rock'),K.box(0,-.8,12.4,4.8,1.5,'rock',6.6)])))
    # big things: also plain boxes, so that the sight checks know them
    for q in list(m.P):
        if q['s']=='mod' and q['m'] in('SnowCat','LogDeck','WoodStack','BoardStack','FishHut'): w,h_,d,yy=dict(SnowCat=(13,6.6,7.2,0),LogDeck=(20,6.8,5.2,0),WoodStack=(8.2,5,3.2,0),BoardStack=(12,4.4,5,0),FishHut=(7.8,7,.5,.3))[q['m']]; m.add(hull(K.at(q['x'],q['z'],q['r'],q['y'],[K.box(0,-3.4 if q['m']=='FishHut' else 0,w,d,h_,'wood',yy)])))
    # rocks that cover the hiding places against long looks (x,z,turn, F wall or A boulder)
    for n,x,z,r in(('F',-67.5,-60.5,-90),('F',-138,-35.5,-110),('A',-146.5,-26.5,20),('F',-92,-145.5,-110),('F',-41,161,-45),('F',59.5,128.5,30),('F',210.7,7,60)):
        w,h_,d=(19,7.4,5) if n=='F' else (10.5,7.4,7.5); yy=y(x,z,-.3); m.add(mod(f'MeshRock{n}snow',x,z,r,yy),hull(K.box(x,z,w,d,h_,'rock',yy,r)))
    outside(m,mod)
    for q in m.P:
        if q['s']=='mod' and fvn(q['m']) in v6.NAMES: q['m']=fvn(q['m'])
    for x,z,w,d,r,h_ in level: G.to(h_-.05,G.rect(x,z,w,d,r,5)*(G.h>-6))
    m.smokes=[(0,0,0),(0,-52,0),(0,52,0),(-104,18,0),(104,-20,0),(80,79,0)]
    m.areas=[("Rescue camp",-206,150),("West village",-108,92),("Fire place",-82,24),("Look-out hill",-120,-56),("Avalanche woods",-140,-140),("Stone bridge",0,0),("North bridge",0,-52),("South bridge",0,52),("Frozen river",0,110),("Frozen fall",0,-150),("Sawmill",104,-46),("Mine No. 7",120,79),("Mine hill",120,112),("Chapel",54,-92),("East village",130,-116),("Miners' camp",206,-150)]
    m.routes=[("Stone bridge",[(-140,110,0),(-82,34,0),(-20,0,0),(20,0,0),(82,-24,0),(150,-70,0)]),("North woods",[(-216,70,0),(-160,-10,0),(-60,-68,0),(-18,-52,0),(18,-52,0),(80,-70,0),(140,-116,0)]),("Mine and river",[(-120,160,0),(-42,74,0),(-9,64,-8),(0,30,-8),(8,-62,-8),(42,-74,0),(80,-116,0),(140,-150,0)])]
    m.text=("Three bridges and the ice below them. The hills see far, the cabins are warm and full of windows.","")
def outside(m,mod):
    """trees and rocks on the slopes round the map"""
    import natural; r=np.random.default_rng(9); P=[]
    def spot(q0,q1,room,sl):
        for _ in range(60):
            x,z=natural.rim(m,r,r.uniform(q0,q1)); 
            if abs(x-float(cx(z)))<34 and z>150 or abs(x)<30 and z<0: continue
            if natural.steep(m.name,x,z)>sl or any((x-a)**2+(z-b)**2<room**2 for a,b in P): continue
            P.append((x,z)); e=float(G.at(x,z)) if abs(x)<322 and abs(z)<262 else natural.height(m.name,x,z); return x,z,e
    for i in range(46):
        s=spot(5,40,11,.8)
        if s: k=float(r.uniform(.85,1.25)); m.add(mod('SoftFir'+('ABC'[i%3] if i%2 else 'Far'),s[0],s[1],float(r.uniform(0,360)),s[2]-.6,sx=k,sy=k,sz=k))
    for i in range(80):
        s=spot(44,210,15,.95)
        if s: k=float(r.uniform(.95,1.6)); m.add(mod('SoftFirFar',s[0],s[1],float(r.uniform(0,360)),s[2]-1,sx=k,sy=k,sz=k))
    for i in range(12):
        s=spot(8,80,18,1.1)
        if s: k=float(r.uniform(1.0,1.7)); m.add(mod(('MeshRockA','MeshRockB','MeshRockC')[i%3],s[0],s[1],float(r.uniform(0,360)),s[2]-.9,sx=k,sy=k,sz=k))
def ground(m): return G
def late(m): # hiding places, their boxes too, on the real height
    pass
