"""Version 7 of the maps (28 Dec 2026, after Kyrylo's pictures): the last step after everything else (called by chk.ready).
1 cliffs and river banks are real ground (Terrain) instead of thin shells, 2 new rocks that are stuck in the ground, 3 rooms, 4 nothing hangs in the air."""
import sys, pickle, re, math, numpy as np
import natural, props2 as P2, v6, terra, kit as K
from terra import smooth
S=lambda a,lo,hi:smooth((np.asarray(a,float)-lo)/(hi-lo))
RK=pickle.load(open('/root/v7/rocks.pkl','rb'))
def register(D):
    for n,z in D.items(): natural.NEW[n]=z; v6.NAMES.add(n); P2.REG[n]=lambda:P2.M().box(0,0,0,1,1,1)
register(RK)
NAME={'Hydro Dam':{'MeshBoulderA':'MeshHyRockA','MeshBoulderB':'MeshHyRockB','MeshBoulderC':'MeshHyRockC','MeshDen':'MeshHyDen','MeshStones':'MeshHyStones'},
 'Rocket Base':{'MeshCragA':'MeshRbCragA','MeshCragB':'MeshRbCragB','MeshCragC':'MeshRbCragC','MeshBoulder':'MeshRbRockA','MeshBoulderB':'MeshRbRockB','MeshSpire':'MeshRbSpire','Rock1sand':'MeshRbDen'}}
SHELL=re.compile(r'^Mesh(FvBank[EW]\d|FvCrag\d|FvFallCliff\d|FvMine(SW|NW|N1|E0|E1|Roof)|Cliff[ABCD])$')
def pts(n): return np.concatenate([v[0] for v in natural.NEW[n].values()])
_F={}
def foot(n):
    """outline of a rock near the ground: 24 directions, how far it reaches at the height of the ground"""
    if n not in _F:
        P=pts(n); P=P[(P[:,1]<1.2)&(P[:,1]>-3)]; a=np.arctan2(P[:,2],P[:,0]); r=np.hypot(P[:,0],P[:,2]); _F[n]=[(t,r[np.abs((a-t+np.pi)%(2*np.pi)-np.pi)<.2].max(initial=0)) for t in np.linspace(-np.pi,np.pi,24,endpoint=False)]
    return _F[n]
def plant(m,q,deep=None):
    """puts a rock so deep that the ground closes all round it"""
    s=q['sx']; a=math.radians(q['r']); root=1. if 'Stones' in q['m'] else 3.; deep=deep if deep is not None else (.25 if 'Stones' in q['m'] else .5); h=[]
    for t,r in foot(q['m']): x,z=math.cos(t)*r*s,math.sin(t)*r*s; h.append(float(np.nan_to_num(m.G.at(q['x']+x*math.cos(a)+z*math.sin(a),q['z']-x*math.sin(a)+z*math.cos(a)),nan=-99)))
    h=[v for v in h if v>-90]; 
    if not h: return
    lo,mid=min(h),float(np.nan_to_num(m.G.at(q['x'],q['z']))); q['y']=max(min(mid-deep*s,lo+.6*root*s),lo-.2) # never deeper than needed, never above the lowest side
    P=pts(q['m'])*[q['sx'],q['sy'],q['sz']]; P=P[P[:,1]<P[:,1].min()+.3]; g=np.nan_to_num(m.G.at(q['x']+P[:,0]*math.cos(a)+P[:,2]*math.sin(a),q['z']-P[:,0]*math.sin(a)+P[:,2]*math.cos(a)),nan=-99); d=(P[:,1]+q['y']-g)[g>-90]
    if len(d): q['y']-=max(0.,min(2.4,float(d.max())+.75)) # the lower edge is in the ground everywhere
def rocks(m):
    N=NAME.get(m.name,{}); gone=[q for q in m.X if q['s']=='mod' and SHELL.match(q['m'])]; m.X=[q for q in m.X if not(q['s']=='mod' and SHELL.match(q['m']))]
    for q in m.X:
        if q['s']=='mod' and q['m'] in N: q['m']=N[q['m']]
    for q in m.X:
        if q['s']=='mod' and q['m'] in RK and m.G is not None and q['y']>-20: plant(m,q)
    return gone
NAT=re.compile(r'^(SoftFvFir|SoftFvBush|SoftFvDead|SnowFir|SnowBush|DryBush|Cactus|SoftGrass|SoftDry|SoftSage|SoftAgave|SoftHyGrass|SoftHyFern|SoftHyTree|SoftHyPine|SoftHyBush|HideSnowBush|HideDryBush)')
def reseat(m):
    """trees and bushes stand on the ground as it is now"""
    n=0; out=[]
    for q in m.X:
        if q['s'] not in('mod','tree') or (q['s']=='mod' and not NAT.match(q['m'])): out.append(q); continue
        g=float(np.nan_to_num(m.G.at(q['x'],q['z']),nan=-99)); sl=max(abs(float(np.nan_to_num(m.G.at(q['x']+a,q['z']+b),nan=g))-g) for a,b in((2,0),(-2,0),(0,2),(0,-2)))
        if g<-90 or abs(q['y']-g)>20 or any(abs(q['y']-(p['y']+p['h']))<.6 and abs(q['x']-p['x'])<p['w']/2 and abs(q['z']-p['z'])<p['d']/2 and p['y']+p['h']>g+.8 for p in m.P if p['s']=='box'): out.append(q); continue
        if q['y']-g>.12 or g-q['y']>1.6:
            n+=1; 
            if q['y']-g>.12: q['y']=g-.15-min(sl*.35,.8)
            else: q['y']=g-.3
        out.append(q)
    print(m.name,'set on the ground',n); m.X=out
def standing(m,room=5.,soft=7.,trees=False):
    """1 where something stands on or near the ground (houses, stairs, ladders, hiding places): there the ground stays as it is"""
    g=m.G; K_=np.zeros_like(g.h); H0=np.nan_to_num(g.h,nan=-60)
    def rect(x,z,w,d,r,y0,y1):
        a=math.radians(r); dx,dz=g.X-x,g.Z-z; u=np.maximum(abs(dx*math.cos(a)-dz*math.sin(a))-w/2,0); v=np.maximum(abs(dx*math.sin(a)+dz*math.cos(a))-d/2,0); k=1-S(np.hypot(u,v),room,room+soft); q=(H0>y0-9)&(H0<y1+3); np.maximum(K_,k*q,out=K_)
    for p in m.P:
        if p.get('nav') or p['c'] in('clear','water','riverw') or p['w']*p['d']>30000: continue
        rect(p['x'],p['z'],p['w'],p['d'] if p['s'] not in('cyl','ball') else p['w'],p.get('r',0),p['y'],p['y']+p['h'])
    import solids as SO
    for q in m.X:
        if q['s']!='mod' or q['m'].startswith(('Back','Mesh','SoftWires','SnowFir','SnowBush','DryBush')) or q['m'] in RK: continue
        V=SO.geo(q['m'])[1].reshape(-1,3)*[q['sx'],q['sy'],q['sz']]; lo,hi=V.min(0),V.max(0)
        if (hi-lo)[[0,2]].max()>70: continue
        c=(lo+hi)/2; a=math.radians(q['r']); rect(q['x']+c[0]*math.cos(a)+c[2]*math.sin(a),q['z']-c[0]*math.sin(a)+c[2]*math.cos(a),hi[0]-lo[0],hi[2]-lo[2],q['r'],q['y']+lo[1],q['y']+hi[1])
    for h in m.hides: rect(h['x'],h['z'],8,8,0,h['y'],h['y']+4)
    for l in m.L: rect(l['x'],l['z'],6,6,0,l['y'],l['y']+l['h'])
    return K_
def crags(g,limit=1.0,amp=1.5,seed=5,mat='rock',keep=None,ledge=None,led=6.5):
    """steep ground becomes a cliff: ledges, noses and cracks instead of a smooth slope"""
    sl=g.slope(); w=S(sl,limit,limit+.6); w=np.maximum(w,.55*S(sl,limit*.7,limit)); near=w.copy()
    if keep is not None: w=w*(1-keep)
    n=g.noise(11,seed,2); n2=g.noise(38,seed+3); n3=g.noise(19,seed+5); sh=3.4*n2+1.2*n3; q=(g.h+sh)/led; f=q-np.floor(q); step=(np.floor(q)+S(f,.30,.70))*led-sh; h=g.h*(1-.7*w)+step*.7*w+amp*n*w; g.h=np.where(np.isnan(g.h),g.h,h)
    s2=g.slope(); g.paint(mat,(s2>limit*.9)*1.)
    if ledge: g.paint(ledge,((s2<limit*.62)&(near>.5)&(g.noise(16,seed+8)>-.35))*1.)
    return g
def outcrops(m,names,count,seed,gap=13.,lo=.55,hi=1.05,limit=1.1,keep=None,ymin=-99.):
    """rocks at the foot and on the edge of the cliffs, half in the slope, so that the ground doesn't look like one smooth surface"""
    g=m.G; r=np.random.default_rng(seed); sl=np.nan_to_num(g.slope(),nan=0); H0=g.h; keep=standing(m,3.5,3.) if keep is None else keep; P=list(AVOID.get(m.name,[])); base=len(P)
    gx,gz=np.gradient(np.nan_to_num(H0),4.); steep=sl>limit
    near=np.zeros_like(steep)
    for a in(-1,0,1):
        for b in(-1,0,1): near|=np.roll(np.roll(steep,a,0),b,1)
    c=np.argwhere(near&~steep&(keep<.25)&~np.isnan(H0)&(np.nan_to_num(H0,nan=-99)>ymin)&(abs(g.X)<g.W/2-6)&(abs(g.Z)<g.D/2-6)); r.shuffle(c); R0=[(q['x'],q['z']) for q in m.X if q['s']=='mod' and q['m'] in RK]; ways=[np.array([(p[0],p[1]) for p in rt[1]],float) for rt in m.routes if len(rt)>1 and len(rt[1])>1 and np.ndim(rt[1][0])] if m.routes else []
    for i,j in c:
        if len(P)-base>=count: break
        x,z=g.X[i,j]+r.uniform(-1,1),g.Z[i,j]+r.uniform(-1,1); d=np.array([gx[i,j],gz[i,j]]); d=d/(np.linalg.norm(d)+1e-6); x+=d[0]*1.5; z+=d[1]*1.5
        if any(math.hypot(x-a,z-b)<gap for a,b in P+R0): continue
        if any(np.hypot(*(w_-[x,z]).T).min()<7 for w_ in ways): continue
        s=r.uniform(lo,hi); nm=names[r.integers(len(names))]; nm=names[0] if 'Stones' in nm and sl[i,j]>.4 else nm; q=dict(s='mod',m=nm,x=float(x),y=0.,z=float(z),r=float(r.uniform(0,360)),c='white',sx=float(s),sy=float(s*r.uniform(.85,1.1)),sz=float(s)); plant(m,q,.9); m.X.append(q); P.append((x,z))
    return len(P)-base
def faces(m,names,count,seed,gap=17.,limit=1.25,least=5.5,keep=None):
    """broken rock in front of every steep face: closed bodies, the ground behind them stays solid"""
    g=m.G; r=np.random.default_rng(seed); H0=np.nan_to_num(g.h,nan=-60); gx,gz=np.gradient(H0,4.); sl=np.hypot(gx,gz); keep=standing(m,4.,3.) if keep is None else keep; at=lambda x,z:float(np.nan_to_num(g.at(x,z),nan=-60)); P=[]
    c=np.argwhere((sl>limit)&(keep<.2)&~np.isnan(g.h)&(abs(g.X)<g.W/2+2)&(abs(g.Z)<g.D/2+8)); c=c[np.argsort(-sl[c[:,0],c[:,1]]+r.uniform(0,.8,len(c)))]; size={n:(pts(n).max(0),pts(n).min(0)) for n in names}
    for i,j in c:
        if len(P)>=count: break
        x,z=g.X[i,j],g.Z[i,j]
        if any(math.hypot(x-a,z-b)<gap for a,b in P): continue
        u=np.array([gx[i,j],gz[i,j]])/sl[i,j]; t=np.arange(-24,24.1,1.); h=np.array([at(x+u[0]*q,z+u[1]*q) for q in t]); st=np.gradient(h); a=b=24
        while a>0 and st[a]>.45: a-=1
        while b<len(t)-1 and st[b]>.45: b+=1
        low,H=h[a],h[b]-h[a]
        if H<least or a==0: continue
        n=names[0] if H>12 or r.random()<.45 else names[-1]; hi,lo=size[n]; sx=float(np.clip(.62+H/40+r.uniform(-.08,.12),.7,1.3)); f=t[a]+hi[2]*sx*.72 # its foot is the foot of the slope, its back is inside
        back_=at(x+u[0]*(f-lo[2]*sx*.7),z+u[1]*(f-lo[2]*sx*.7)); sy=float(np.clip((back_-low+.5)/hi[1],.4,2.0))
        q=dict(s='mod',m=n,x=float(x+u[0]*f),y=float(low-.4),z=float(z+u[1]*f),r=float(math.degrees(math.atan2(-u[0],-u[1]))+r.uniform(-9,9)),c='white',sx=sx,sy=sy,sz=sx)
        if float(np.nan_to_num(keep[tuple(np.clip([int((q['x']-g.x0)//4),int((q['z']-g.z0)//4)],0,[g.nx-1,g.nz-1]))]))>.2: continue
        if any(math.hypot(q['x']-a1,q['z']-b1)<16.5*max(1,sx) for a1,b1 in WAY.get(m.name,[])): continue # narrow ways stay as wide as they are
        a_=math.radians(q['r']); V=pts(n)*[sx,sy,sx]; V=V[V[:,1]<V[:,1].min()+.3]; d=V[:,1]+q['y']-np.nan_to_num(g.at(q['x']+V[:,0]*math.cos(a_)+V[:,2]*math.sin(a_),q['z']-V[:,0]*math.sin(a_)+V[:,2]*math.cos(a_)),nan=-60)
        if d.max()>2.2: continue
        q['y']-=max(0.,float(d.max())+.75); m.X.append(q); P.append((x,z))
    return len(P)
WAY={'Hydro Dam':[(-103,49),(-104,64),(-101,72),(212,-126),(-235,145),(-108,139),(161,147),(-231,61),(-155,152),(-108,130),(232,126),(110,158),(159,133),(-231,91),(233,156),(209,125)]}
FACE={'Frost Valley':(['MeshFvCliffA','MeshFvCliffB'],46,81),'Hydro Dam':(['MeshHyCliffA','MeshHyCliffB'],52,82)}
def frost(m):
    g=m.G; wet=(g.m==terra.MATS.index('ice')); tun=((abs(g.Z-79)<19)&(abs(g.X-120)<54))*1.; k=np.maximum(standing(m),tun); crags(g,.95,1.5,7,'rock',keep=k,ledge='snow',led=6.); g.m[wet&(g.slope()<.8)]=terra.MATS.index('ice')
    m.P=[q for q in m.P if not(q.get('hull') and q['c']=='rock' and q['s']=='box' and ((abs(q['w']-19)<.1 and abs(q['h']-7.4)<.1) or (abs(q['w']-10.5)<.1 and abs(q['h']-7.4)<.1)))]
    m.fills=[(120,16.8,79,94,1.6,36,0,'snow')] # one layer of voxels: Roblox draws it from 16.4 to 19.6; m.P.append(K.box(120,79,95,29.6,.5,'wood',12.75))
def hydro(m):
    g=m.G; m.P=[q for q in m.P if not(q.get('hull') and q['c']=='rock' and q['s']=='box' and (abs(q['d']-5.5)<.01 or abs(q['d']-4.5)<.01))]; crags(g,.95,1.7,9,'rock',keep=standing(m),ledge='grass',led=7.5)
def rocket(m): crags(m.G,.85,1.1,4,'sandstone',keep=standing(m))
OUT={'Frost Valley':(['MeshFvRockA','MeshFvRockB','MeshFvRockC','MeshRockAsnow','MeshFvStones'],34,71),'Hydro Dam':(['MeshHyRockA','MeshHyRockB','MeshHyRockC','MeshHyStones'],38,72),'Rocket Base':(['MeshRbRockA','MeshRbRockB','MeshRbStones'],8,73)}
AVOID={'Hydro Dam':[(97,108),(-111,117)]}
RESIZE={'Hydro Dam':[('MeshHyRockB',216,118,.7)],'Rocket Base':[('MeshRbCragB',-236,-62,.78)]}
DO={'Frost Valley':frost,'Hydro Dam':hydro,'Rocket Base':rocket}
def run(m):
    m.fills=[]; 
    if m.name in DO: DO[m.name](m)
    for n,x,z,k in RESIZE.get(m.name,[]):
        for q in m.X:
            if q['s']=='mod' and math.hypot(q['x']-x,q['z']-z)<3 and q['m'] in(n,'MeshBoulderB','MeshCragB'): q['sx']*=k; q['sy']*=k; q['sz']*=k; print('resized',q['m'])
    rocks(m)
    import rooms7; rooms7.run(m)
    if m.name in DO:
        reseat(m)
        for q in m.X:
            if q['s']=='mod' and q['m']=='SoftFvFallenTree': q['y']-=.7
    if m.name in FACE: n,c,sd=FACE[m.name]; k=standing(m,4.,3.); k=np.maximum(k,((abs(m.G.Z-79)<20)&(abs(m.G.X-120)<58))*1.) if m.name=='Frost Valley' else k; print(m.name,'faces',faces(m,n,c,sd,keep=k))
    if m.name in OUT: n,c,sd=OUT[m.name]; print(m.name,'outcrops',outcrops(m,n,c,sd,keep=np.maximum(standing(m,3.5,3.),((abs(m.G.Z-79)<26)&(abs(m.G.X-120)<60))*(m.name=='Frost Valley'))))
