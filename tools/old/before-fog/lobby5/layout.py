"""Where everything in THE ARCHIVE stands. x right, z towards the arrival, origin = middle of the start platform. Same numbers as LobbyConfig.luau"""
import math, numpy as np
from shapely.geometry import Polygon, Point, box, LineString
from shapely.ops import unary_union
from shapely import affinity
R_SEC=124; ANG=dict(Armory=260,Lab=293,Studio=327,Range=0,Ranks=33,Daily=67,Bank=100)
PLAZA=66; PROM=(99,117); PEND=119; BRW=13; SPAWN=176; TERR=(0,182,25)
AUR=(-77,99); OFF=(77,99); PLR=34
BAYS=[(s*23,z) for z in(148.5,130.5,112.5) for s in(-1,1)]; SIDE=(31.5,102.5,158.5)
def ring(a,r): t=math.radians(a); return math.sin(t)*r,-math.cos(t)*r
def loc(n,x,z): # point of a building (front +Z) seen from the middle
    a=math.radians(ANG[n]); cx,cz=ring(ANG[n],R_SEC); # +Z looks to the middle
    fz=np.array([-math.sin(a),math.cos(a)]); fx=np.array([math.cos(a),math.sin(a)])*1.0; fx=np.array([fz[1],-fz[0]]); return cx+fx[0]*x+fz[0]*z, cz+fx[1]*x+fz[1]*z
def yaw(n): a=math.radians(ANG[n]); return math.degrees(math.atan2(-math.sin(a),math.cos(a))) # turn about y so that +Z looks to the middle
def rect(p,q,w): return LineString([p,q]).buffer(w/2,cap_style=2)
circ=lambda x,z,r,n=24:Point(x,z).buffer(r,quad_segs=n)
def sector(r0,r1,a0,a1,n=72): t=np.linspace(a0,a1,n); return Polygon([ring(a,r1) for a in t]+[ring(a,r0) for a in t[::-1]])
def deck():
    L=[circ(0,0,PLAZA,32),sector(*PROM,-PEND,PEND)]
    for n,a in ANG.items():
        L.append(rect(ring(a,PLAZA-3),ring(a,PROM[0]+3),18 if n=='Range' else 14)); w=43 if n=='Range' else 32.5; L.append(Polygon([loc(n,x,z) for x,z in((-w,20),(w,20),(w,-28 if n!='Range' else -24),(-w,-28 if n!='Range' else -24))]))
    L+=[box(-BRW,PLAZA-4,BRW,TERR[1]),circ(*TERR,24),circ(*AUR,PLR),circ(*OFF,PLR)]
    X,z0,z1=SIDE; L+=[Polygon([(s*8,z0),(s*(X-6),z0),(s*X,z0+6),(s*X,z1-6),(s*(X-6),z1),(s*8,z1)]) for s in(-1,1)]
    for s in(-1,1):
        c=(s*AUR[1]*0+s*77,99); d=np.array(c)/math.hypot(*c); L.append(rect(tuple(d*(PLAZA-3)),tuple(d*(math.hypot(*c)-PLR+3)),13)); L.append(rect((s*10,92),(s*50,95),11)); e=ring(s*113 if s>0 else -113,108); L.append(rect(e,c,13))
    u=unary_union(L).buffer(.01); return u.simplify(.05)
def solids():
    """what you walk on: boxes x,y,z,w,h,d,turn and discs x,z,r"""
    B=[];D=[(0,0,PLAZA),(TERR[0],TERR[1],TERR[2]),(*AUR,PLR),(*OFF,PLR)]
    def rb(p,q,w): B.append(((p[0]+q[0])/2,(p[1]+q[1])/2,w,math.hypot(q[0]-p[0],q[1]-p[1]),math.degrees(math.atan2(q[0]-p[0],q[1]-p[1]))))
    n=20; t=np.linspace(-PEND,PEND,n+1)
    for a,b in zip(t[:-1],t[1:]): m=(a+b)/2; w=2*PROM[1]*math.tan(math.radians((b-a)/2))+.2; x,z=ring(m,sum(PROM)/2); B.append((x,z,w,PROM[1]-PROM[0],-m))
    for k,a in ANG.items():
        rb(ring(a,PLAZA-3),ring(a,PROM[0]+3),18 if k=='Range' else 14); w=43 if k=='Range' else 32.5; b=-24 if k=='Range' else -28; x,z=loc(k,0,(20+b)/2); B.append((x,z,2*w,20-b,yaw(k)))
    rb((0,PLAZA-4),(0,TERR[1]),2*BRW)
    X,z0,z1=SIDE
    for s in(-1,1): rb((s*(X+8)/2,z0+3),(s*(X+8)/2,z1-3),X-8); rb((s*(X+2)/2,z0),(s*(X+2)/2,z1),X-14)
    for s in(-1,1): c=(s*77,99); d=np.array(c)/math.hypot(*c); rb(tuple(d*(PLAZA-3)),tuple(d*(math.hypot(*c)-PLR+3)),13); rb((s*10,92),(s*50,95),11); rb(ring(s*113,108),c,13)
    return [(x,z,w+1.1,d+1.1,t) for x,z,w,d,t in B],[(x,z,r+.3) for x,z,r in D]
