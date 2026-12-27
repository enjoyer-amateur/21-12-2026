"""Checks a map by walking it, and renders it."""
import math, heapq, ctypes, numpy as np
def loc(q,x,z):
    a=math.radians(q["r"]); dx,dz=x-q["x"],z-q["z"]; return dx*math.cos(a)-dz*math.sin(a),dx*math.sin(a)+dz*math.cos(a)
def foot(q,x,z,g=.05):
    lx,lz=loc(q,x,z)
    return lx**2+lz**2<(q["w"]/2+g)**2 if q["s"] in("cyl","ball") else (abs(lx)<q["w"]/2+g)&(abs(lz)<q["d"]/2+g)
def top(q,x,z):
    if q["s"]=="ramp": _,lz=loc(q,x,z); return q["y"]+q["h"]*np.clip(.5-lz/q["d"],0,1)
    return np.full(np.shape(x),q["y"]+q["h"],float)
def rad(q): return q["w"]/2 if q["s"] in("cyl","ball") else math.hypot(q["w"],q["d"])/2
def G_slope(G,X,Z): return np.hypot(np.nan_to_num(G.at(X+2,Z)-G.at(X-2,Z)),np.nan_to_num(G.at(X,Z+2)-G.at(X,Z-2)))/4
class Nav:
    C=2.0
    def __init__(s,m):
        W,D=m.size; s.m=m; s.x0,s.z0=-W/2-9,-D/2-9; s.nx,s.nz=int((W+18)/2),int((D+18)/2); s.xs=s.x0+s.C*np.arange(s.nx); s.zs=s.z0+s.C*np.arange(s.nz)
        S=[q for q in m.P if not q.get("soft") and not q.get("deco")]; s.S=S; s.nodes={}
        for i,q in enumerate(S):
            if q["s"] in("hcyl","ball") or q["c"]=="water" or q["c"]=="tree": continue
            R=rad(q)+1; c0,c1=max(0,int((q["x"]-R-s.x0)//2)),min(s.nx,int((q["x"]+R-s.x0)//2)+2); r0,r1=max(0,int((q["z"]-R-s.z0)//2)),min(s.nz,int((q["z"]+R-s.z0)//2)+2)
            if c0>=c1 or r0>=r1: continue
            X,Z=np.meshgrid(s.xs[c0:c1],s.zs[r0:r1]); ok=foot(q,X,Z); y=top(q,X,Z)
            if not ok.any(): continue
            for j,k in enumerate(S):
                if j==i or k["y"]>q["y"]+q["h"]+5.3 or k["y"]+k["h"]<q["y"]: continue
                if math.hypot(k["x"]-q["x"],k["z"]-q["z"])>R+rad(k)+2: continue
                h=top(k,X,Z); ok&=~(foot(k,X,Z,1.1)&(k["y"]<y+5.2)&(h>y+2.3)); ok&=~(foot(k,X,Z)&(h>y+.05)&(h<=y+2.3)&(k["y"]<=y+.1))
                if not ok.any(): break
            for r,c in np.argwhere(ok): s.nodes.setdefault((r+r0,c+c0),[]).append(float(y[r,c]))
        G=getattr(m,'G',None) # Terrain ground (terra.py)
        if G is not None:
            X,Z=np.meshgrid(s.xs,s.zs); y=G.at(X,Z); ok=~np.isnan(y)&(G_slope(G,X,Z)<1.7); yy=np.nan_to_num(y,nan=-999.)
            for k in S:
                if k['c']=='water': continue
                R=rad(k)+2; c0,c1=max(0,int((k['x']-R-s.x0)//2)),min(s.nx,int((k['x']+R-s.x0)//2)+2); r0,r1=max(0,int((k['z']-R-s.z0)//2)),min(s.nz,int((k['z']+R-s.z0)//2)+2)
                if c0>=c1 or r0>=r1: continue
                x_,z_,y_=X[r0:r1,c0:c1],Z[r0:r1,c0:c1],yy[r0:r1,c0:c1]; h=top(k,x_,z_); ok[r0:r1,c0:c1]&=~(foot(k,x_,z_,1.1)&(k['y']<y_+5.2)&(h>y_+2.3)); ok[r0:r1,c0:c1]&=~(foot(k,x_,z_)&(h>y_+.05)&(h<=y_+2.3)&(k['y']<=y_+.1))
            for r,c in np.argwhere(ok): s.nodes.setdefault((r,c),[]).append(float(yy[r,c]))
        for k,v in s.nodes.items(): v=sorted(set(round(a,2) for a in v)); s.nodes[k]=[a for i,a in enumerate(v) if i==0 or a-v[i-1]>.3]
        q=[]
        for p in m.P:
            if p.get("deco") or p["c"]=="water": continue
            if p["s"]=="ramp":
                for i in range(6): t=(i+.5)/6; a=math.radians(p["r"]); lz=p["d"]*(.5-t); q.append(dict(p,s="box",x=p["x"]+lz*math.sin(a),z=p["z"]+lz*math.cos(a),d=p["d"]/6,h=max(p["h"]*(t-.08),.05)))
            else: q.append(p)
        f=lambda k:np.array([float(p[k]) for p in q]); s.a=dict(x=f("x"),y=f("y"),z=f("z"),w=f("w")/2,d=f("d")/2,h=f("h"),c=np.cos(np.radians(f("r"))),s=np.sin(np.radians(f("r")))); s.soft=np.array([bool(p.get("soft")) for p in q])
        if G is not None: # for lines of sight: columns of 8 studs
            for i in range(0,G.nx-1,2):
                for k in range(0,G.nz-1,2):
                    h=np.nanmin(G.h[i:i+2,k:k+2]) if not np.isnan(G.h[i:i+2,k:k+2]).all() else None
                    if h is not None: q.append(dict(s='box',x=G.x0+i*4+4,z=G.z0+k*4+4,y=h-14,w=8,h=14,d=8,r=0,c='ground'))
            for k_ in('x','y','z'): s.a[k_]=f(k_)
            s.a.update(w=f("w")/2,d=f("d")/2,h=f("h"),c=np.cos(np.radians(f("r"))),s=np.sin(np.radians(f("r")))); s.soft=np.array([bool(p.get("soft")) for p in q])
        # round things are smaller than their box
        for i,p in enumerate(q):
            if p["s"] in("cyl","ball"): s.a["w"][i]*=.86; s.a["d"][i]*=.86
    def cell(s,x,z): return round((z-s.z0)/2),round((x-s.x0)/2)
    def near(s,x,z,y,rad=6):
        r,c=s.cell(x,z); k=int(rad//2)+1; best=None
        for a in range(r-k,r+k+1):
            for b in range(c-k,c+k+1):
                for h in s.nodes.get((a,b),()):
                    if abs(h-y)<3:
                        e=(s.xs[b]-x)**2+(s.zs[a]-z)**2+(h-y)**2
                        if e<=rad*rad and (best is None or e<best[0]): best=(e,(a,b,h))
        return best and best[1]
    def walk(s,start,back=False,goal=None):
        D={start:0.}; Pv={}; q=[(0.,start)]
        if not hasattr(s,'lad'):
            s.lad={}; s.badlad=[]
            for l in getattr(s.m,'L',[]):
                a=math.radians(l['r']); ux,uz=math.sin(a),math.cos(a); A=s.near(l['x']+ux*2.8,l['z']+uz*2.8,l['y'],4.6); B=s.near(l['x']-ux*3.4,l['z']-uz*3.4,l['y']+l['h'],3.6)
                if not A or not B: s.badlad.append((round(l['x']),round(l['z']),round(l['y']),bool(A),bool(B))); continue
                s.lad.setdefault(A,[]).append((B,l['h']*2)); s.lad.setdefault(B,[]).append((A,l['h']*2))
        while q:
            d,n=heapq.heappop(q)
            if n==goal: break
            if d>D[n]: continue
            r,c,y=n
            for k,w in s.lad.get(n,()):
                if d+w<D.get(k,1e9): D[k]=d+w; Pv[k]=n; heapq.heappush(q,(d+w,k))
            for dr,dc in((1,0),(-1,0),(0,1),(0,-1),(1,1),(1,-1),(-1,1),(-1,-1)):
                for a in s.nodes.get((r+dr,c+dc),()):
                    if abs(a-y)>2.3: continue
                    if dr and dc and not(any(abs(b-y)<2.4 for b in s.nodes.get((r+dr,c),())) and any(abs(b-y)<2.4 for b in s.nodes.get((r,c+dc),()))): continue
                    k=(r+dr,c+dc,a); nd=d+2*math.hypot(dr,dc)
                    if nd<D.get(k,1e9): D[k]=nd; Pv[k]=n; heapq.heappush(q,(nd,k))
        return D,Pv
    def path(s,pts):
        tot=0; L=[]
        for a,b in zip(pts,pts[1:]):
            A,B=s.near(*a),s.near(*b)
            if not A or not B: return None,f"no floor at {a if not A else b}"
            D,Pv=s.walk(A,goal=B)
            if B not in D: return None,f"no way {a} -> {b}"
            seg=[B]
            while seg[-1]!=A: seg.append(Pv[seg[-1]])
            L+=seg[::-1]; tot+=D[B]
        return tot,[(s.xs[c],y,s.zs[r]) for r,c,y in L]
    def clear(s,A,B,rad=0,soft=True):
        a=s.a; out=np.ones(len(A),bool); H=np.stack([a["w"],a["h"]/2,a["d"]],-1)+rad
        for i in range(0,len(A),300):
            p,q=A[i:i+300,None,:],B[i:i+300,None,:]
            def L(v): dx,dz=v[...,0]-a["x"],v[...,2]-a["z"]; return np.stack([dx*a["c"]-dz*a["s"],v[...,1]-a["y"]-a["h"]/2,dx*a["s"]+dz*a["c"]],-1)
            lp,lq=L(p),L(q); dv=lq-lp; dv=np.where(abs(dv)<1e-9,1e-9,dv); t1,t2=(-H-lp)/dv,(H-lp)/dv
            lo=np.minimum(t1,t2).max(-1); hi=np.maximum(t1,t2).min(-1); hit=(lo<hi)&(hi>0)&(lo<1)
            if not soft: hit&=~s.soft
            out[i:i+300]=~hit.any(1)
        return out
def check(m):
    N=Nav(m); e=[]; A,B=N.near(*m.blue),N.near(*m.red)
    if not A or not B: return N,dict(err=[f"spawn blocked {A} {B}"])
    D,_=N.walk(A); E,_=N.walk(B)
    if B not in D: e.append("teams cannot reach each other")
    m.paths=[]
    for n,pts in m.routes:
        t,p=N.path([m.blue]+pts+[m.red])
        if t is None: e.append(f"route {n}: {p}")
        else: m.paths.append((n,t/16,p))
    R=[n for n in D if n in E] or list(D); pts=np.array([[N.xs[c],y+4.5,N.zs[r]] for r,c,y in R]); g=np.random.default_rng(2); sam=pts[g.integers(len(pts),size=600)]
    I=g.integers(len(pts),size=(5000,2)); ok=N.clear(pts[I[:,0]],pts[I[:,1]]); L=np.linalg.norm(pts[I[:,0]]-pts[I[:,1]],axis=1)
    ex=[N.clear(sam,np.repeat(p[None],600,0)).mean() for p in pts[g.integers(len(pts),size=150)]]
    hs=[]
    for i,h in enumerate(m.hides,1):
        n=N.near(h["x"],h["z"],h["y"],5)
        if not n or n not in D: e.append(f"hide {i} {h['k']} {h['x']:.0f},{h['z']:.0f},{h['y']:.0f} unreachable"); continue
        c=np.array([h["x"],h["y"]+2.8,h["z"]]); d=np.array([(math.cos(a)*math.cos(b),math.sin(b),math.sin(a)*math.cos(b)) for a in np.linspace(0,2*math.pi,24,endpoint=False) for b in(.03,.35,.8)])
        o=int(N.clear(c+d*12,np.repeat(c[None],72,0),.35,soft=False).sum())
        if o<3: e.append(f"hide {i} {h['k']} {h['x']:.0f},{h['z']:.0f}: no way in for a bullet ({o})")
        v=N.clear(sam,np.repeat(np.array([[h["x"],h["y"]+4,h["z"]]]),600,0)).mean(); hs.append(v)
        if v>.2: e.append(f"hide {i} {h['k']} {h['x']:.0f},{h['z']:.0f} seen from {v:.2f}")
    sm=[]
    for x,z,y in m.smokes:
        n=N.near(x,z,y,5)
        if not n or n not in D: e.append(f"smoke {x},{z} unreachable"); continue
        sm.append(N.clear(sam,np.repeat(np.array([[x,y+4.5,z]]),600,0)).mean())
    j=lambda p:np.array([[p[0]+a,p[2]+4.5,p[1]+b] for a in(-8,0,8) for b in(-8,0,8)]); see=N.clear(np.repeat(j(m.blue),9,0),np.tile(j(m.red),(9,1))).sum()
    if see: e.append(f"spawns see each other {see}")
    out=sum(1 for r,c,y in R if N.clear(np.array([[N.xs[c],y+5,N.zs[r]]]),np.array([[N.xs[c],y+120,N.zs[r]]]))[0]) if 0 else None
    k=g.integers(len(pts),size=500); sky=N.clear(pts[k],pts[k]+[0,150,0]).mean()
    return N,dict(err=e,times=[round(t) for _,t,_ in m.paths],parts=len(m.P),area=len({(r,c) for r,c,_ in R})*4,long=round(float(L[ok].max())),avg=round(float(ok.mean()),2),most=round(float(max(ex)),2),hide=round(float(np.mean(hs)),2) if hs else 0,smoke=[round(float(v),2) for v in sm],sky=round(float(sky),2),D=D)
# --- drawing -------------------------------------------------------------------
lib=ctypes.CDLL("/root/v3/raster.so"); F=np.float32
def rgb(h): return [int(h[i:i+2],16)/255 for i in(1,3,5)]
_u=np.array([(x,y,z) for x in(-.5,.5) for y in(0,1) for z in(-.5,.5)],float)
_box=[(0,1,3),(0,3,2),(4,6,7),(4,7,5),(0,4,5),(0,5,1),(2,3,7),(2,7,6),(0,2,6),(0,6,4),(1,5,7),(1,7,3)]
_w=np.array([(-.5,0,.5),(.5,0,.5),(-.5,0,-.5),(.5,0,-.5),(-.5,1,-.5),(.5,1,-.5)]); _wt=[(0,1,3),(0,3,2),(2,3,5),(2,5,4),(0,4,5),(0,5,1),(0,2,4),(1,5,3)]
def _cy(n=20):
    a=np.linspace(0,2*math.pi,n,endpoint=False); v=[(math.cos(t)/2,y,math.sin(t)/2) for y in(0,1) for t in a]+[(0,0,0),(0,1,0)]; t=[]
    for i in range(n): j=(i+1)%n; t+=[(i,j,n+j),(i,n+j,n+i),(2*n,i,j),(2*n+1,n+i,n+j)]
    return np.array(v),t
def _ba(n=30,m=20):
    v=[(math.cos(2*math.pi*i/n)*math.sin(math.pi*j/m)/2,.5-math.cos(math.pi*j/m)/2,math.sin(2*math.pi*i/n)*math.sin(math.pi*j/m)/2) for j in range(m+1) for i in range(n)]; t=[]
    for j in range(m):
        for i in range(n): a,b=j*n+i,j*n+(i+1)%n; t+=[(a,b,b+n),(a,b+n,a+n)]
    return np.array(v),t
SH=dict(box=(_u,_box),ramp=(_w,_wt),cyl=_cy(),hcyl=_cy(),ball=_ba())
def mesh(P,pal):
    T,C=[],[]
    for q in P:
        v,t=SH[q["s"]]; v=np.array(v,float)
        if q["s"]=="hcyl": v=np.stack([(v[:,1]-.5),v[:,0]+.5,v[:,2]],1)
        v=v*[q["w"],q["h"],q["d"]]+[0,q["y"],0]; a=math.radians(q["r"]); x=q["x"]+v[:,0]*math.cos(a)+v[:,2]*math.sin(a); z=q["z"]-v[:,0]*math.sin(a)+v[:,2]*math.cos(a); v=np.stack([x,v[:,1],z],1)
        T.append(v[np.array(t)]); C.append(np.repeat([rgb(pal(q["c"]))],len(t),0))
    T=np.concatenate(T); C=np.concatenate(C); n=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); l=np.linalg.norm(n,axis=1); k=l>1e-7; T,C,n,l=T[k],C[k],n[k],l[k]
    # outward normals do not matter: the renderer turns them to the camera
    return T.astype(F),(n/l[:,None]).astype(F),C.astype(F)
def look(eye,to):
    f=np.subtract(to,eye).astype(float); f/=np.linalg.norm(f); r=np.cross(f,[0,1,0]); r/=np.linalg.norm(r); return np.array([r,np.cross(r,f),f])
def shot(M,eye,to,fov,W,H,sky="#8ec5ee",hor="#dcecf7",fog=.0004,light=(.5,.9,.38),center=(0,0,0),R=330,ss=2):
    import cv2
    T,N,C=M; V=look(eye,to); l=np.array(light,float); l/=np.linalg.norm(l); S=look(l,(0,0,0)); w,h=W*ss,H*ss; fl=w/2/math.tan(math.radians(fov/2)); SW=6000
    out=np.zeros((h,w,3),F); dep=np.zeros((h,w),F); p=lambda a:np.ascontiguousarray(a,F).ctypes.data_as(ctypes.c_void_p); c=lambda v:ctypes.c_float(v)
    A=[np.ascontiguousarray(a,F) for a in(T.reshape(-1),N.reshape(-1),C.reshape(-1),V.reshape(-1),np.array(eye),S.reshape(-1),np.array(center),l,np.array(rgb(sky)),np.array(rgb(hor)))]; g=[a.ctypes.data_as(ctypes.c_void_p) for a in A]
    lib.render(g[0],g[1],g[2],len(T),g[3],g[4],c(fl),w,h,g[5],g[6],c(SW/2/R),SW,g[7],g[8],g[9],c(fog),out.ctypes.data_as(ctypes.c_void_p),dep.ctypes.data_as(ctypes.c_void_p))
    im=cv2.resize(out,(W,H),interpolation=cv2.INTER_AREA)
    def proj(x,y,z): d=V@(np.array([x,y,z],float)-eye); return (W/2+d[0]*fl/ss/d[2],H/2-d[1]*fl/ss/d[2],d[2]) if d[2]>.5 else None
    return np.clip(im,0,1),proj,cv2.resize(dep,(W,H),interpolation=cv2.INTER_NEAREST)
