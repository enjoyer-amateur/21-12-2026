"""Hydro Dam v6: whole new layout on real terrain. Three levels as before (valley 0, terraces 18, road and hills 36), same spawns, routes, hides, smokes.
Models: src/*.py -> models.pkl. Landscape: Back.pkl (old Alps without the part under the terrain)."""
import math, numpy as np, terra, natural, v6
import kit as K, props as P1, props2 as P2, maps2 as MM
from props import mod, light, hull, tree
from terra import smooth
nature=False
HAS=lambda n:n in natural.NEW or n in P1.REG
def mo(n,x,z,r=0,y=0,c='white',s=1,sy=None,sz=None,sx=None): return [mod(n,x,z,r,y,c,sx or s,sy or s,sz or s)] if HAS(n) else []
# Collision by hand: these models get the name 'Soft'+name (= no automatic boxes, they would be thousands); solid are the hull pieces in layout.py and the boxes here
_b,_c=v6.box,v6.cyl
def _ring(r,th,l,n,y,at=0): # boxes round a lying pipe along z
    o=[]
    for i in range(n): a=2*math.pi*(i+.5)/n; c,s=math.cos(a),math.sin(a); R=np.array([[c,-s,0],[s,c,0],[0,0,1.]]); o.append((1,np.array([c*r,y+s*r,at]),R,np.array([th,2*r*math.tan(math.pi/n)*1.02,l])))
    return o
def _bar(a,b,w):
    a,b=np.array(a,float),np.array(b,float); d=b-a; l=np.linalg.norm(d); d/=l; e=np.cross([0,1.,0],d); e/=np.linalg.norm(e); return (1,(a+b)/2,np.stack([e,np.cross(d,e),d],1),np.array([w,w,l]))
def _house(w,d,dw,code,over): # door leaves beside the openings, roof edge
    o=[]
    for (px,pz,r,ln),q in zip(((0,-d/2+.7,180,w),(w/2-.7,0,90,d-2.8),(0,d/2-.7,0,w),(-w/2+.7,0,-90,d-2.8)),code):
        e=min(dw*.8,ln/2-dw/2-.3)
        if q=='D' and e>2.4: a=math.radians(r); c,s=math.cos(a),math.sin(a); u=dw/2+e/2+.1; o.append((1,np.array([px+c*u+s*1.0,5,pz-s*u+c*1.0]),np.array([[c,0,s],[0,1,0],[-s,0,c]]),np.array([e,9.6,.5])))
    return o
HAND=dict(Lodge=_house(36,26,12,'DWWB',1.3)+[_b(a*18.1,0,b*13.1,1.4,13,1.4) for a in(-1,1) for b in(-1,1)]+[_b(0,12.3,s*14.3,39,2,.6) for s in(-1,1)]+[_b(8,0,-5,5,4.2,3)]+[_b(-11+i*7,14,-6.4,6,1.8,3) for i in range(3)],Workshop=_house(34,26,12,'WWDB',1)+[_b(11,0,2,6,3.8,4),_b(9,13,6,5,1.7,3),_b(-2,13,6,5,1.7,3),_b(-5,13,-6,5,3.4,4),_c(13,16.5,1.2,13,-9)],IntakeHouse=_house(24,18,8,'WDWD',1)+[_b(-6,13,3,4,1.8,3),_b(5,13,0,4,.8,3),_c(13,15.2,1,-7,-5)],Generator2=[_c(0,1.05,6.6)],
 RoadSec=[_b(0,-.1,0,29,.26,14.6)]+[_b(0,-.1,s*9.1,29,.5,3.6) for s in(-1,1)],LogBoom=[_b(0,-.8,0,28.6,1.8,1.9)],DamSec=[_b(0,30,16.6,5.4,2.6,4.6),_b(0,33,12.6,29,3,2.2)],DamMid=[_b(0,12.6,17,18.8,2.4,7.6),_b(0,33,12.6,36,3,2.2),_b(-8.3,0,17,2.4,14,7.4),_b(8.3,0,17,2.4,14,7.4)],Gallery=[_b(x,-6,-3.5,1.2,4.6,7) for x in(-9.75,-3.25,3.25,9.75)],Step16=[],Lookout=[_b(0,16,0,12,1,12),_b(-2.5,9,2.9,4.4,1.5,1.2)]+[_bar((s*4.2,.6,-3.8*k),(s*4.2,7.8,3.8*k),.5) for s in(-1,1) for k in(-1,1)],SteelDoor=[_b(0,0,0,6.2,9.2,2.2)],Manifold=[],
 Spillway=[_b(s*20.2,-6,z,.8,h,1.4) for s in(-1,1) for z,h in((-14,18),(-5,17),(4,14.6),(13,12))]+[_b(0,-7,25,37,3.4,3)]+[_b(-13.6+i*5.45,-5,18.8,2.4,3.1,3.2) for i in range(6)]+[_b(s*18.5,13,-13,3.7,.8,13) for s in(-1,1)],
 GateTower=[_b(s*2.0*3+0*s,12,0,2,3.6,16) for s in ()]+[_b(0,12.6,s*6.6,16,3,3) for s in(-1,1)]+[_b(0,21,0,19,1.6,24.8),_b(0,22.4,0,19,1.6,13),_b(-4,23,3,1.6,4.6,1.6)],IntakeDeck=[_b(x,-5.4,0,3,2.6,22) for x in(-20,20)],Gangway=[_b(0,-1.4,0,8.8,1.2,30.2)],Pier=[],Tunnel=[_b(s*18.6,-2,4,2,13,10) for s in(-1,1)]+[_b(0,18,-7,38,3.4,14)],
 PowerHouse=[_b(0,0,-19.1,72,13,1)]+[_b(x,0,19.2,2.6,14,1.2) for x in(-34.8,-23.2,-11.6,0,11.6,23.2,34.8)]+[_b(s*36.9,15,0,1,2,40) for s in(-1,1)]+[_b(0,15,s*20,74.6,1.8,1) for s in(-1,1)]+[_b(0,11.9,s*16.4,69,1.2,.8) for s in(-1,1)]+[_b(27,0,10.5,.4,8,7)]+[_b(s*36.3,0,u,.4,8.8,2.8) for s in(-1,1) for u in(-12.6,-3.9,3.9,12.6)],
 Penstock=[_b(s*3.2,0,4,1,7,1.6) for s in(-1,1)]+[_b(0,6,-7.2,7.6,8.2,2)],RoofUnit=[],Skylight=[],Transformer2=[_b(0,.7,0,9,7.3,10.8),_b(5.3,.7,.3,2.1,5.4,3.3),_b(0,-.3,0,14.4,.9,10.4),_b(0,9,-2.7,6.8,2.4,2.4)]+[_c(8,12,.7,x,-.6) for x in(-2.8,0,2.8)],FireWall=[_b(x,-.5,0,1.5,9.6,2) for x in(-8.4,0,8.4)],
 Portal=[_b(0,22.2,0,48,1.7,1.7)]+[_b(s*23,-.6,0,3.4,1.3,3.4) for s in(-1,1)],Breaker=[_b(0,0,0,3.2,3,3.2),_b(0,6,0,3.4,2,1.2)],Pylon2=[_b(a*5.6,9,b*5.6,1.2,9,1.2) for a in(-1,1) for b in(-1,1)]+[_b(a*6.5,-1,b*6.5,2.6,2,2.6) for a in(-1,1) for b in(-1,1)]+[_b(a*4.6,16,b*4.6,1,9,1) for a in(-1,1) for b in(-1,1)]+[_b(0,30,0,4,28,4)],TrussBridge=[_b(0,3.8,s*5.75,36,1,.7) for s in(-1,1)]+[_b(s*22.4,-6.5,0,3.4,4.9,13.4) for s in(-1,1)]+[_b(s*22.4,-2,q*6.4,4,5.6,1.7) for s in(-1,1) for q in(-1,1)],
 RakeGantry=[_b(0,13.8,-1.6,6.4,3,8),_b(5.2,5,4.4,2.2,4,2.6),_b(0,.2,-8.2,5,3,1)],CraneTruck=[_b(-8,11.4,5,14,1.4,3),_b(-3,9,1,3,6,2)],GatePart=[],Coach=[],SiteCabin=[],GaugeHut=[],Boat=[_b(0,2.2,0,15,2.2,6),_b(-1,4.4,0,4.6,2.6,3.6)],PipeSeg=_ring(4.3,.5,14,12,3.9),StopLogs=[],Drum=[],Runner=[_c(0,1,3.8),_c(1,6,3.0)],Telescope=[_c(0,3.3,.5),_b(0,3.2,0,1.2,1,1.8)],Infoboard=[_b(0,2,0,4.8,3.4,.6)]+[_b(s*2.2,0,0,.5,5,.5) for s in(-1,1)],Bench=[_b(0,0,-.1,5.6,1.8,1.7),_b(0,1.8,-1,5.6,1.7,.5)],PicnicTable=[],
 Camp=[(1,np.array([4.6*math.cos(a),.75,4.6*math.sin(a)]),np.array([[math.cos(a),0,-math.sin(a)],[0,1,0],[math.sin(a),0,math.cos(a)]]),np.array([1.4,1.4,l])) for a,l in((.3,5),(2.3,4.4),(4.2,5))]+[_b(0,-.1,0,3.6,.6,3.6)],Tent=[],Canoe=[],LogPile=[])
SOLID={}; SOLID.update({'SoftHy'+n:b for n,b in HAND.items()})
def alias():
    for n in HAND:
        if 'Hy'+n in natural.NEW: k='SoftHy'+n; natural.NEW[k]=natural.NEW['Hy'+n]; v6.NAMES.add(k); P2.REG[k]=lambda:P2.M().box(0,0,0,1,1,1)
W,D=480,320
# --- ground --------------------------------------------------------------------------------------------------------
RIVER=[(0,40),(0,92),(-3,112),(5,150),(20,185),(75,205),(200,210)]
def track(g,pts,w,soft=5,mat='ground',cut=.62):
    """path with its own height: pts (x,z,y)"""
    best=np.full(g.h.shape,1e9); yy=np.zeros(g.h.shape)
    for a,b in zip(pts,pts[1:]):
        d=np.array(b[:2],float)-a[:2]; t=np.clip(((g.X-a[0])*d[0]+(g.Z-a[1])*d[1])/(d@d),0,1); e=np.hypot(g.X-a[0]-t*d[0],g.Z-a[1]-t*d[1]); k=e<best; best=np.where(k,e,best); yy=np.where(k,a[2]+(b[2]-a[2])*t,yy)
    m=smooth(1-(best-w/2)/soft); g.h=g.h*(1-m)+yy*m
    if mat: g.paint(mat,(best<w/2-.5).astype(float))
def ground(m):
    g=terra.Ground(W,D,96,0,'grass'); X,Z=g.X,g.Z; ax=abs(X); S=lambda a,lo,hi:smooth((a-lo)/(hi-lo)); n1,n2,n3=g.noise(46,5),g.noise(17,9),g.noise(90,21)
    H_=natural._b('Hydro Dam')[1]; N=H_.shape[0]; q=1800/(N-1); u,v=np.clip((X+900)/q,0,N-1.01),np.clip((Z+900)/q,0,N-1.01); i,j=u.astype(int),v.astype(int); a,b=u-i,v-j; L=(H_[j,i]*(1-a)+H_[j,i+1]*a)*(1-b)+(H_[j+1,i]*(1-a)+H_[j+1,i+1]*a)*b
    wob=1.2*g.noise(24,31)*S(Z,30,50)
    # the three levels
    val=.5*n1+.35*n2; ter=18+.5*n1+.3*n2; hil=36+.6*n1+.35*n2
    west=X<0; t1=np.where(west,S(-X+wob,111,118.5),S(X+wob,115,122.5)); t2=np.where(west,S(-X+wob,159.5,167.5),S(X+wob,163.5,171.5))
    h=val*(1-t1)+ter*t1; h=h*(1-t2)+hil*t2
    # hills: a knoll in the northwest, forest floor rises to the south
    h+=5*smooth(1-np.hypot(X+232,Z+46)/20)+t2*(6*S(Z,95,155)*(.6+.5*n3)); h+=t2*3*smooth(1-np.hypot(X-226,Z-70)/26)
    # south: down to the valley, wooded
    so=S(Z,166,236); low=.8+2.5*S(Z,160,215)+1.2*n1; h=np.where(t2>0,h*(1-so*t2)+low*so*t2,h); h=np.where(t2<1,h*(1-S(Z,166,205)*t1*(1-t2))+low*S(Z,166,205)*t1*(1-t2),h)
    h=np.where(t1<=0,h*(1-S(Z,150,175))+low*S(Z,150,175),h)
    kn=np.hypot((X+22)/1.25,Z-228); h+=17*smooth(1-(kn-6)/42)*S(X,-400,-60)
    # rim in the west and east: rock wall that hides the landscape behind
    rim=S(ax+1.4*n2,233,241.5); h+=rim*(13+5*n3+3*n1)*S(Z,-78,-50)*(1-.35*so)
    # lake: bed, shores
    sh_z=-61+3*n1; hz=S(sh_z-Z,0,27); bed=11+1.6*n1; side=S(ax+9*n3+5*n1,204,232); shore=np.where(t2>.5,1,0)
    lakeside=np.where(ax>150,hil*0+36,0); edge=np.where(west,S(-X,157,167),S(X,161,171))
    hn=bed*(1-edge)+h*edge; hn=hn*(1-hz)+(bed*(1-side)+(33+10*n3+3*n1)*side)*hz; h=np.where(Z<-11,hn,h)
    # beach landings where one can leave the water
    for x in(-188,190): m_=smooth(1-(abs(X-x)-13)/9)*S(-Z,58,64)*S(Z,-104,-92); yl=np.interp(-Z,[58,72,84,104],[36,28,25,20]); h=h*(1-m_)+yl*m_
    # under the dam
    h=np.where((abs(Z)<11)&(ax<158),6.,h)
    # river
    e=np.full(h.shape,1e9)
    for p0,p1 in zip(RIVER,RIVER[1:]): d=np.array(p1,float)-p0; t=np.clip(((X-p0[0])*d[0]+(Z-p0[1])*d[1])/(d@d),0,1); e=np.minimum(e,np.hypot(X-p0[0]-t*d[0],Z-p0[1]-t*d[1]))
    e=e+1.6*n2*S(Z,66,80); ch=np.interp(e,[0,8,13,17.5,23.5,28],[-6.2,-5.6,-4.4,-2.3,-.2,.2]); rv=(Z>26)*smooth(1-(e-24)/9); h=np.where(rv>0,h*(1-rv)+(ch+.25*n2)*rv,h)
    # outside: meet the landscape
    o=np.maximum(S(ax,262,326),np.maximum(S(Z,226,250),0)); h=h*(1-o)+(L-.6)*o; far=S(-Z,190,250)*(1-side); h=h*(1-far)+14.6*far; g.h=h
    # colours
    g.paint('leafygrass',(n3+.5*n1>.25).astype(float)); g.paint('leafygrass',((Z>88)&(t2>.5)|(Z>172)).astype(float)); g.paint('ground',((n2+.6*n1>.62)&(Z>88)&(t1>.5)).astype(float))
    g.paint('sand',((rv>.5)&(e>12.5)&(e<20.5)).astype(float)); g.paint('ground',((rv>.5)&(e<=12.5)).astype(float)); g.paint('ground',((Z<-60)&(h<27.6)).astype(float)); g.paint('sand',((Z<-60)&(h<26.8)&(h>22)).astype(float))
    g.steep('rock',1.0)
    # tracks between the levels and paths on them
    track(g,[(-58,90,0),(-70,86.5,0),(-92,86,9),(-113,86,18),(-122,80,18.2),(-127,68,18),(-122,60,18)],12,5)
    track(g,[(-120,60,18),(-160,60,36),(-172,60,36.3),(-180,20,36)],12,5); track(g,[(58,98,0),(76,96,0),(96,96,9),(116,96,18),(125,88,18.2),(132,64,18),(126,50,18)],12,5); track(g,[(124,50,18),(164,50,36),(176,48,36.2),(182,20,36)],12,5)
    track(g,[(-58,90,0),(-40,110,.2),(-24,112,0)],8,4); track(g,[(58,98,0),(42,113,.2),(24,112,0)],8,4)
    for p in([(-172,60,36.3),(-186,92,37.5),(-206,118,40.5)],[(176,48,36.2),(188,90,37.5),(206,120,40.5)]): track(g,p,5,5)
    track(g,[(-200,-20,36),(-190,-52,36),(-188,-70,29)],7,4,'ground'); track(g,[(196,-12,36),(190,-52,36),(190,-70,29)],7,4,'ground')
    # flat places: road, yards, floors
    def flat(x,z,w,d,y,mat=None,soft=6,r=0):
        g.to(y,g.rect(x,z,w+2,d+2,r,soft))
        if mat: g.paint(mat,g.rect(x,z,w,d,r,0))
    flat(-198,0,72,20,35.85,'asphalt'); flat(198,0,72,20,35.85,'asphalt'); flat(-208,38,40,30,35.85,'pavement'); flat(-184,-22,12,28,35.9,'asphalt'); flat(214,-38,38,30,35.85,'concrete'); flat(192,-30,22,44,35.9,'ground'); flat(186,26,14,28,35.9,'ground')
    flat(-66,52,78,44,-.15,'pavement'); flat(-66,25,100,14,-.15,'pavement'); flat(57,64,62,62,-.12,'slate'); flat(68,111.5,26,11,-.1); flat(-117,30,16,20,17.85,'pavement'); flat(119,30,16,20,17.85,'pavement'); flat(57,27,86,14,-.12,'pavement')
    for f in getattr(m,'flats',[]): flat(*f)
    # room for the two tunnels
    for s in(-1,1): g.hole(g.rect(s*239.5,0,13,17,0,0))
    return g
# --- helpers ---------------------------------------------------------------------------------------------------------
def at(m,x,z,d=0): return float(m.G.at(x,z))+d
import random
def cliffs(m,x0,z0,x1,z1,out,y0,y1,seed=1,set_='AB'):
    """row of cliff faces along the upper edge (x0,z0)-(x1,z1), looking to angle out (0 = +z, 90 = +x), foot y0, top y1"""
    r=random.Random(seed); size={'A':36,'B':26,'C':18,'D':44}; hh={'A':20,'B':20,'C':14,'D':30}; L_=math.hypot(x1-x0,z1-z0); ux,uz=(x1-x0)/L_,(z1-z0)/L_; t=0; o=[]; k=0; fx,fz=math.sin(math.radians(out)),math.cos(math.radians(out))
    n=0; seq=[]
    while n<L_-6: c=set_[k%len(set_)] if L_-n>28 else 'C'; seq.append(c); n+=size[c]; k+=1
    f=L_/n
    for i,c in enumerate(seq):
        w=size[c]*f; t+=w/2; q=r.uniform(-.8,1.0); x,z=x0+ux*t+fx*q,z0+uz*t+fz*q; t+=w/2; flip=0; o+=mo('MeshCliff'+c,x,z,out+r.uniform(-5,5),y0-.4,sx=f*1.04,s=1,sy=(y1-y0+.6)/hh[c]*r.uniform(.97,1.06),sz=r.uniform(.85,1.05)); H=y1-y0; o+=hull(K.at(x,z,out,y0,[K.box(0,1.2,w*f*.96,5.5,H*.5,'rock',-1),K.box(0,-1.6,w*f*.96,4.5,H*.45,'rock',H*.5-1)]))
    m.add(o)
# --- layout ------------------------------------------------------------------------------------------------------------
def edit(m):
    alias(); m.P.clear(); H_=list(m.hides); m.hides.clear(); m.flats=[]
    g0=ground(m); at0=lambda x,z:float(g0.at(x,z))
    m.water=[(0,-372,1400,720,26,12),(75,150,300,230,-2.6,5)]
    exec(compile(open(__file__.replace('edit.py','layout.py')).read(),'layout.py','exec'),dict(globals(),m=m,H_=H_,at0=at0))
    for q in m.P:
        if q['s']=='mod' and q['m']=='Rock1grey' and HAS('MeshDen'): q['m']='MeshDen'
def late(m):
    r=np.random.default_rng(12); G=m.G; L=natural.busy(m); natural.GR[0]=G; o=[]; T=[]
    old=[tuple(p) for p in getattr(m,'firs',[])]
    def free(x,z,room):
        y=natural.ground(L,x,z,room); return y
    for x,z,h in old: T.append((x,z)); m.add(hull(K.cyl(x,z,2.2,h*.5,'trunk',at(m,x,z,-.4)))+[tree('Fir' if (x*3+z)%5>1.6 else 'Broad',x,z,h*1.25,at(m,x,z,-.4),(x*37+z*11)%360)])
    river=lambda x,z:min(abs(x-np.interp(z,[p[1] for p in RIVER],[p[0] for p in RIVER])),99) if z>24 else 99
    # forest outside of the border, down to the landscape
    k=0
    for _ in range(9000):
        if k>=150: break
        x,z=r.uniform(-318,318),r.uniform(-240,246); ox,oz=abs(x)-W/2,abs(z)-D/2
        if ox<3 and z<164 : continue
        y=at(m,x,z)
        if y!=y or y<(27.5 if z<0 else -1.5) or terra.Ground.slope(G)[int((x-G.x0)//4),int((z-G.z0)//4)]>1.15 or river(x,z)<21: continue
        d=11 if z>150 else 13
        if any((x-a)**2+(z-b)**2<d*d for a,b in T): continue
        T.append((x,z)); k+=1; m.add([tree('Fir' if r.random()<.86 else 'Broad',x,z,float(r.uniform(24,42)),y-.7,float(r.uniform(0,360)))])
    P=natural.height; k=0
    for _ in range(4000): # on the landscape behind
        if k>=60: break
        x,z=natural.rim(m,r,r.uniform(100,230)); y=P('Hydro Dam',x,z)
        if y<-3 or natural.steep('Hydro Dam',x,z)>.9 or any((x-a)**2+(z-b)**2<140 for a,b in T): continue
        T.append((x,z)); k+=1; m.add([tree('Fir',x,z,float(r.uniform(24,40)),y-.8,float(r.uniform(0,360)))])
    # small growth and stones on the ground
    def scatter(n,make,room,keep):
        k=0
        for _ in range(n*16):
            if k>=n: break
            x,z=r.uniform(-W/2+3,W/2-3),r.uniform(-D/2+3,D/2-3)
            if not keep(x,z): continue
            mt=G.mat(x,z)
            if mt not in('grass','leafygrass','ground') or not(river(x,z)>20): continue
            y=free(x,z,room)
            if y is None or z<-58 or abs(at(m,x,z)-y)>.4: continue
            o.append(make(x,z,y,float(r.uniform(0,360)))); k+=1
    green=lambda x,z:z>20 or abs(x)>166
    scatter(90,lambda x,z,y,t:tree('Tuft',x,z,float(r.uniform(1.3,2.6)),y,t),.8,green); scatter(46,lambda x,z,y,t:tree(('Flower1','Flower2','Flower4')[int(t)%3],x,z,float(r.uniform(1.4,2.2)),y,t),.8,green)
    if HAS('MeshStones'): scatter(16,lambda x,z,y,t:mod('MeshStones',x,z,t,y,sx=.7+t/700,sy=.7+t/700,sz=.7+t/700),2,lambda x,z:green(x,z) and all((x-a)**2+(z-b)**2>30 for a,b,_ in m.firs))
    m.add(o)
