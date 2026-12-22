"""turns pieces into plain solid parts and checks each map by walking it"""
import math, heapq, numpy as np
from layouts import MAPS
V=2.6; T=2.0
def loc(p,lx,lz):
    a=math.radians(p.get("r",0)); return p["x"]+lx*math.cos(a)+lz*math.sin(a), p["z"]-lx*math.sin(a)+lz*math.cos(a)
def sub(p,lx,lz,w,d,h,y,c=None,s="box"):
    x,z=loc(p,lx,lz); return dict(s=s,x=round(x,3),z=round(z,3),y=round(y,3),w=round(w,3),d=round(d,3),h=round(h,3),r=round(p.get("r",0),3),c=c or p.get("c","wall"))
def vented(p,lx,lz,w,d,h,y,v,c=None):
    """solid with one square hole; v: a = direction the bullet flies, o = sideways offset, y = hole centre height"""
    o,cy=v["o"],v["y"]; lo,hi=cy-V/2,cy+V/2; out=[sub(p,lx,lz,w,d,lo,y,c),sub(p,lx,lz,w,d,h-hi,y+hi,c)]
    L=d if v["a"]=="x" else w; a=(o-V/2)+L/2; b=L/2-(o+V/2)
    for ln,ct in ((a,-L/2+a/2),(b,L/2-b/2)):
        out.append(sub(p,lx,lz+ct,w,ln,V,y+lo,c) if v["a"]=="x" else sub(p,lx+ct,lz,ln,d,V,y+lo,c))
    return out
HIDE={ # simple prototypes, every one leaves at least two openings for a bullet
 "crate":[(-3.6,0,.6,7,6.4,0),(3.6,0,.6,7,6.4,0),(0,-3.2,6.6,.6,2.4,0),(0,-3.2,6.6,.6,1.2,5.2),(0,0,7.8,7,.6,6.4)],
 "locker":[(-2.8,0,.5,4.4,8,0),(2.8,0,.5,4.4,8,0),(0,-2,5.2,.5,4,0),(0,-2,5.2,.5,2.4,5.6),(0,0,6.1,4.4,.5,8)],
 "cart":[(0,0,13,.8,1,5),(-6,0,.8,6,5.5,0),(6,0,.8,6,5.5,0),(0,0,13,7,.8,6),(0,-3,5,.6,3,0)],
 "hay":[(-5,0,3.6,8,5.6,0),(5,0,3.6,8,5.6,0),(0,-3.2,6.4,2,3.4,0),(0,-.6,13.6,6.8,1.6,5.8)],
 "barrels":[(-3.4,-1,3.2,3.2,5,0),(0,-2.6,3.2,3.2,5,0),(3.4,-1,3.2,3.2,5,0),(-4,3,3.2,3.2,5,0)],
 "vent":[(-3.4,0,.6,8,6.2,0),(3.4,0,.6,8,6.2,0),(0,0,7.4,8,.8,6.2),(0,-3.7,6.2,.5,2.2,0)],
 "tarp":[(-4.6,0,2.4,7,4,0),(4.6,0,2.4,7,4,0),(0,-2.8,6.8,1.2,3,0),(0,0,12,7.4,.4,6)],
 "pipes":[(0,-2.6,12,2.4,2.4,0),(0,-2.6,12,2.4,2,5.6),(-5.4,0,1.4,6,7.6,0),(5.4,0,1.4,6,7.6,0)],
 "bush":[],"snow":[(-5,0,3.4,8,4.6,0),(5,0,3.4,8,4.6,0),(0,-3.4,6.6,2.2,3.2,0),(0,-.4,12,6.6,1.6,5.8)]}
HC=dict(crate="wood",locker="metal",cart="wood",hay="hay",barrels="metal",vent="metal",tarp="tarp",pipes="metal",snow="snow")
def parts(m):
    out=[]
    for p in m["pieces"]:
        t=p["t"]
        if t=="box": out+=vented(p,0,0,p["w"],p["d"],p["h"],p["y"],p["v"]) if p.get("v") else [sub(p,0,0,p["w"],p["d"],p["h"],p["y"])]
        elif t=="cyl": out.append(sub(p,0,0,p["w"],p["w"],p["h"],p["y"],s="cyl"))
        elif t=="ramp": out.append(sub(p,0,0,p["w"],p["d"],p["h"],p["y"],s="ramp"))
        elif t=="tree":
            k=p["h"]; out+=[sub(p,0,0,2.6,2.6,k*.55,p["y"],"trunk","cyl"),sub(p,0,0,k*.7,k*.7,k*.3,p["y"]+k*.42,"leaf"),sub(p,0,0,k*.42,k*.42,k*.3,p["y"]+k*.72,"leaf")]
        elif t=="hide":
            for lx,lz,w,d,h,y in HIDE[p["k"]]: out.append(sub(p,lx,lz,w,d,h,p["y"]+y,HC[p["k"]],"cyl" if p["k"]=="barrels" else "box"))
            if p["k"]=="bush":
                for lx,lz,s in ((-3,0,6),(3,1,6.4),(0,-2.5,6.8),(0,2.6,5.6)): q=sub(p,lx,lz,s,s,6,p["y"],"leaf"); q["soft"]=True; out.append(q)
        elif t=="room":
            w,d,h,y=p["w"],p["d"],p["h"],p["y"]; DW,DH=8,9
            for side,lx,lz,L,ax in (("N",0,-d/2+T/2,w,"z"),("S",0,d/2-T/2,w,"z"),("W",-w/2+T/2,0,d-2*T,"x"),("E",w/2-T/2,0,d-2*T,"x")):
                S=lambda off,ln,hh,yy:(sub(p,lx+off,lz,ln,T,hh,yy) if ax=="z" else sub(p,lx,lz+off,T,ln,hh,yy))
                if side in p["doors"]:
                    k=(L-DW)/2; out+=[S(-(DW+k)/2,k,h,y),S((DW+k)/2,k,h,y),S(0,DW,h-min(DH,h-1.0),y+min(DH,h-1.0))]
                elif side in p["vents"]: out+=vented(p,lx,lz,w if ax=="z" else T,T if ax=="z" else L,h,y,dict(a=ax,o=0,y=4.6))
                else: out.append(S(0,L,h,y))
            if p["roof"]: q=sub(p,0,0,w+1.5,d+1.5,1,y+h,"roof"); q["roof"]=True; out.append(q)
    return [q for q in out if min(q["w"],q["d"],q["h"])>.05]
def local(q,x,z):
    a=math.radians(q["r"]); dx,dz=x-q["x"],z-q["z"]; return dx*math.cos(a)-dz*math.sin(a), dx*math.sin(a)+dz*math.cos(a)
def foot(q,x,z,g=.05):
    lx,lz=local(q,x,z)
    return lx**2+lz**2<(q["w"]/2+g)**2 if q["s"]=="cyl" else (abs(lx)<q["w"]/2+g)&(abs(lz)<q["d"]/2+g)
def top(q,x,z):
    if q["s"]!="ramp": return np.full(np.shape(x),q["y"]+q["h"],float)
    _,lz=local(q,x,z); return q["y"]+q["h"]*np.clip(.5-lz/q["d"],0,1)
def hits(q,a,b):
    """does segment a-b (x,y,z arrays) touch the part? sampled every ~1 stud by caller"""
    raise NotImplementedError
class Nav:
    C=2.0
    def __init__(s,m):
        s.m=m; s.P=parts(m); W,D=m["size"]; s.W,s.D=W+8,D+8
        s.xs=np.arange(-s.W/2+1,s.W/2,s.C); s.zs=np.arange(-s.D/2+1,s.D/2,s.C); X,Z=np.meshgrid(s.xs,s.zs); s.X,s.Z=X,Z
        poly=m["poly"]; s.inside=np.ones(X.shape,bool)
        if poly=="disc": s.inside=X**2+Z**2<156**2
        elif poly:
            s.inside[:]=False; n=len(poly)
            for i in range(n):
                (x1,z1),(x2,z2)=poly[i],poly[(i+1)%n]
                if z1!=z2: s.inside^=((z1>Z)!=(z2>Z))&(X<(x2-x1)*(Z-z1)/(z2-z1)+x1)
        solid=[q for q in s.P if not q.get("soft")]; s.solid=solid
        F=[foot(q,X,Z) for q in solid]; G=[foot(q,X,Z,1.1) for q in solid]; H=[top(q,X,Z) for q in solid]; s.levels={}
        for i,q in enumerate(solid):
            if q["c"]=="roof" and False: continue
            f=F[i]&s.inside
            if not f.any(): continue
            y=H[i]; ok=f.copy()
            for j,k in enumerate(solid):
                if j==i or k["y"]>q["y"]+q["h"]+5.3 or k["y"]+k["h"]<q["y"]: continue
                bad=G[j]&(k["y"]<y+5.2)&(H[j]>y+2.3); ok&=~bad
                ok&=~(F[j]&(H[j]>y+.05)&(H[j]<=y+2.3)&(k["y"]<=y+.1))
            for r,c in np.argwhere(ok): s.levels.setdefault((r,c),[]).append(float(y[r,c]))
        s.nodes={}; 
        for k,v in s.levels.items():
            v=sorted(set(round(a,2) for a in v)); s.nodes[k]=[a for i,a in enumerate(v) if i==0 or a-v[i-1]>.3]
    def near(s,x,z,y,rad=6):
        best=None
        for (r,c),v in s.nodes.items():
            dx,dz=s.xs[c]-x,s.zs[r]-z
            if abs(dx)<=rad and abs(dz)<=rad:
                for a in v:
                    if abs(a-y)<4:
                        e=dx*dx+dz*dz
                        if best is None or e<best[0]: best=(e,(r,c,a))
        return best and best[1]
    def walk(s,start,drop=30):
        D={start:0.0}; q=[(0.0,start)]; fallok=s.m.get("fall",-1e9)
        while q:
            d,n=heapq.heappop(q)
            if d>D[n]: continue
            r,c,y=n
            for dr,dc in ((1,0),(-1,0),(0,1),(0,-1),(1,1),(1,-1),(-1,1),(-1,-1)):
                for a in s.nodes.get((r+dr,c+dc),()):
                    if a-y>2.3 or y-a>drop: continue
                    if dr and dc and not(any(abs(b-y)<2.4 for b in s.nodes.get((r+dr,c),())) and any(abs(b-y)<2.4 for b in s.nodes.get((r,c+dc),()))): continue
                    k=(r+dr,c+dc,a); nd=d+s.C*math.hypot(dr,dc)
                    if nd<D.get(k,1e9): D[k]=nd; heapq.heappush(q,(nd,k))
        return D
    def pack(s):
        q=[]
        for p in s.P:
            if p["s"]!="ramp": q.append(p); continue
            for i in range(6): k=(i+.5)/6; g=sub(p,0,p["d"]*(.5-k),p["w"],p["d"]/6,max(p["h"]*(k-.08),.05),p["y"]); q.append(g)
        f=lambda k:np.array([float(p[k]) for p in q]); s.a=dict(x=f("x"),y=f("y"),z=f("z"),w=f("w")/2,d=f("d")/2,h=f("h"),c=np.cos(np.radians(f("r"))),s=np.sin(np.radians(f("r"))))
        s.soft=np.array([bool(p.get("soft")) for p in q])
    def clear(s,A,B,rad=0,soft=True):
        """A (n,3) to B (n,3): True where nothing is in the way (slab test on turned boxes)"""
        a=s.a; out=np.ones(len(A),bool)
        for i in range(0,len(A),400):
            p,q=A[i:i+400,None,:],B[i:i+400,None,:]
            def L(v): dx,dz=v[...,0]-a["x"],v[...,2]-a["z"]; return np.stack([dx*a["c"]-dz*a["s"],v[...,1]-a["y"]-a["h"]/2,dx*a["s"]+dz*a["c"]],-1)
            lp,lq=L(p),L(q); dv=lq-lp; dv=np.where(abs(dv)<1e-9,1e-9,dv); H=np.stack([a["w"],a["h"]/2,a["d"]],-1)+rad
            t1,t2=(-H-lp)/dv,(H-lp)/dv; lo=np.minimum(t1,t2).max(-1); hi=np.maximum(t1,t2).min(-1); hit=(lo<hi)&(hi>0)&(lo<1)
            if not soft: hit&=~s.soft
            out[i:i+400]=~hit.any(1)
        return out
def vents(m):
    out=[]
    for p in m["pieces"]:
        if p["t"]=="box" and p.get("v"):
            v=p["v"]; k=(p["w"] if v["a"]=="x" else p["d"])/2+3
            a,b=((loc(p,-k,v["o"]),loc(p,k,v["o"])) if v["a"]=="x" else (loc(p,v["o"],-k),loc(p,v["o"],k))); out.append((a,b,p["y"]+v["y"]))
        if p["t"]=="room":
            for s in p["vents"]:
                lx,lz=dict(N=(0,-1),S=(0,1),W=(-1,0),E=(1,0))[s]; f=lambda k:loc(p,lx*(p["w"]/2+k),lz*(p["d"]/2+k)); out.append((f(-5),f(3),p["y"]+4.6))
    return out
def check(m):
    N=Nav(m); N.pack(); e=[]; sx,sz,sy=m["spawn"]
    A=N.near(sx,sz,sy); B=N.near(-sx,-sz,sy)
    if not A or not B: return N,dict(err=["spawn blocked"])
    D=N.walk(A); E=N.walk(B); d=D.get(B)
    if d is None: e.append("teams cannot reach each other")
    R=[n for n in D if n in E]; hs=[p for p in m["pieces"] if p["t"]=="hide"]; sm=[p for p in m["pieces"] if p["t"]=="smoke"]
    for v in vents(m):
        a=np.array([[v[0][0],v[2],v[0][1]]]); b=np.array([[v[1][0],v[2],v[1][1]]])
        if not N.clear(a,b,.35)[0]: e.append(f"vent blocked at {v[0][0]:.0f},{v[0][1]:.0f} y{v[2]:.0f}")
    pts=np.array([[N.xs[c],y+4.5,N.zs[r]] for r,c,y in R]); rng=np.random.default_rng(3)
    I=rng.integers(len(pts),size=(6000,2)); ok=N.clear(pts[I[:,0]],pts[I[:,1]]); L=np.linalg.norm(pts[I[:,0]]-pts[I[:,1]],axis=1)
    sample=pts[rng.integers(len(pts),size=500)]
    def seen(p,ey):
        n=N.near(p["x"],p["z"],p.get("y",0),5); 
        if not n or n not in D: return None
        q=np.repeat([[p["x"],p.get("y",0)+ey,p["z"]]],len(sample),0); return N.clear(sample,q).mean()
    H=[(p,seen(p,2.5)) for p in hs]; S=[(p,seen(p,3)) for p in sm]
    e+=[f"hide unreachable {p['k']} {p['x']:.0f},{p['z']:.0f}" for p,v in H if v is None]+[f"smoke unreachable {p['x']:.0f},{p['z']:.0f}" for p,v in S if v is None]
    for p in hs: # a hiding place needs at least 3 of 48 straight ways in for a bullet
        c=np.array([p["x"],p.get("y",0)+2.8,p["z"]]); dirs=[(math.cos(a)*math.cos(e),math.sin(e),math.sin(a)*math.cos(e)) for a in np.linspace(0,2*math.pi,24,endpoint=False) for e in (.03,.35)]
        o=int(N.clear(c+np.array(dirs)*13,np.repeat(c[None],48,0),.35,soft=False).sum()); p["open"]=o
        if o<3: e.append(f"bullet can't get into {p['k']} {p['x']:.0f},{p['z']:.0f} ({o})")
    sp=np.array([[sx+a,sy+4.5,sz+b] for a in (-7,0,7) for b in (-7,0,7)]); op=sp*[-1,1,-1]
    see=N.clear(np.repeat(sp,9,0),np.tile(op,(9,1))).sum()
    if see: e.append(f"spawns see each other {see}")
    un=[n for v in N.nodes for a in N.nodes[v] for n in [(v[0],v[1],a)] if n not in D and a<14]
    hv=[v for _,v in H if v is not None]; sv=[v for _,v in S if v is not None]
    return N,dict(err=e,meet=(d or 0)/2/16,area=len({(r,c) for r,c,_ in R})*4,longest=L[ok].max(),p90=np.percentile(L[ok],90),see=ok.mean(),nh=len(H),ns=len(S),nv=len(vents(m)),hide=np.mean(hv),hidemax=max(hv),smoke=np.mean(sv),smokemin=min(sv),parts=len(N.P),cut=len(un),H=H,S=S,D=D)
if __name__=="__main__":
    for m in MAPS:
        N,i=check(m); print("\n",m["name"],{k:(round(float(v),2) if not isinstance(v,(int,list)) else v) for k,v in i.items() if k not in "HSD"})
        if "H" in i: print("  hide:"," ".join(f"{p['k']}{p['x']:.0f},{p['z']:.0f}={v:.2f}" for p,v in i["H"][:len(i['H'])//2] if v is not None)); print("  smoke:"," ".join(f"{p['x']:.0f},{p['z']:.0f}={v:.2f}" for p,v in i["S"][:len(i['S'])//2] if v is not None))
