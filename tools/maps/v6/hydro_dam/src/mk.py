"""My modelling helpers on top of /root/mp/ml.py (also used by oil_rig). K = M + finer faces for soft shadows + weathering colours.
save(folder,{name:zones}) adds models to <folder>/models.pkl."""
import sys, os, pickle, math; sys.path.insert(0,'/root/mp'); sys.dont_write_bytecode=True
import numpy as np, ml, fixer, props as P1
from ml import M, H, Rx, Ry, Rz
A=lambda *v:np.array(v,float)
def shade(c,f): return np.clip(H(c)*f,0,1)
_r=np.random.default_rng(77); _T=_r.uniform(-1,1,(64,64,64))
def n3(P,s,seed=0):
    """smooth 3d noise -1..1, s = size of the bumps"""
    q=np.asarray(P,float)/s+31.7+seed*7.31; i=np.floor(q).astype(int); f=q-i; f=f*f*(3-2*f); o=0
    for a in(0,1):
        for b in(0,1):
            for c in(0,1): o=o+_T[(i[...,0]+a)&63,(i[...,1]+b)&63,(i[...,2]+c)&63]*(f[...,0] if a else 1-f[...,0])*(f[...,1] if b else 1-f[...,1])*(f[...,2] if c else 1-f[...,2])
    return o
def fb(P,s,o=3,seed=0): return sum(n3(P,s/2**i,seed+i)*.5**i for i in range(o))/1.5
def cut(V,N,F,C,L):
    """splits triangles until no edge is longer than L"""
    P,Q,D=V[F],N[F],C[F]
    for _ in range(7):
        l=np.linalg.norm(P-np.roll(P,-1,1),axis=2); ar=np.linalg.norm(np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]),axis=1); w=(l>L*1.05)&(ar/np.maximum(l.max(1),1e-9)>.45)[:,None]
        if not w.any(): break
        k=l.argmax(1); m=w.any(1); keep=~m; o=[[],[],[]]; idx=np.arange(len(P))
        for a,b in zip((P,Q,D),o):
            b.append(a[keep]); i=k[m]; r=idx[m]; j=(i+1)%3; h=(i+2)%3; x=(a[r,i]+a[r,j])/2; b+=[np.stack([a[r,i],x,a[r,h]],1),np.stack([x,a[r,j],a[r,h]],1)]
        P,Q,D=[np.concatenate(b) for b in o]
    return P.reshape(-1,3),Q.reshape(-1,3),np.arange(len(P)*3).reshape(-1,3),D.reshape(-1,3)
class K(M):
    L=0; plain=False
    def add(s,V,N,F,c,z='R',T=None,at=None):
        M.add(s,V,N,F,c,z,T,at)
        k=z if z in s.z and len(s.z[z]) and s.z[z][-1][2].shape==np.asarray(F).shape else None
        if s.L:
            for zz,l in s.z.items():
                if l and id(l[-1]) not in s._d:
                    V,N,F,C=l[-1]
                    if np.ptp(V,axis=0).max()>s.L: l[-1]=(lambda q:q)(cut(np.asarray(V,float),np.asarray(N,float),np.asarray(F),np.array(np.broadcast_to(C,np.shape(V)),float),s.L))
                    s._d.add(id(l[-1])); s._k.append(l[-1])
        return s
    def __init__(s,ground=True,ao=True): M.__init__(s,ground,ao); s._d=set(); s._k=[]
    def flatbox(s,mid,R,w,h,d,c,zone):
        S_=np.array([(-1,-1),(1,-1),(1,1),(-1,1)],float); V=[];N=[];F=[]
        for a in range(3):
            for g in(-1,1):
                v=np.zeros((4,3)); v[:,a]=g; v[:,(a+1)%3]=S_[:,0]; v[:,(a+2)%3]=S_[:,1]; n=np.zeros((4,3)); n[:,a]=g; k=len(V)*4; V.append(v*[w/2,h/2,d/2]); N.append(n); F+=[(k,k+1,k+2),(k,k+2,k+3)]
        return s.add(np.concatenate(V),np.concatenate(N),np.array(F),c,zone,R,mid)
    def box(s,x,y,z,w,h,d,c='#ffffff',b=.12,T=None,zone='R'):
        if b>0 and min(w,h,d)>=.36: return M.box(s,x,y,z,w,h,d,c,b,T,zone)
        s.solid(1,(x,y+h/2,z),np.eye(3) if T is None else T,(w,h,d)); return s.flatbox((x,y+h/2,z),T,w,h,d,c,zone)
    def bar(s,a,b,w,c,zone='R',h=None,bev=.06):
        if min(w,h or w)>=.36 and not s.plain: return M.bar(s,a,b,w,c,zone,h,bev)
        a,b=np.array(a,float),np.array(b,float); d=b-a; l=np.linalg.norm(d); d/=l; u=np.array([0,1.,0]) if abs(d[1])<.95 else np.array([1.,0,0]); e=np.cross(u,d); e/=np.linalg.norm(e); f=np.cross(d,e); s.beam(a,b,w,h or w); return s.flatbox((a+b)/2,np.stack([e,f,d],1),w,h or w,l,c,zone)
    def sheet(s,P,c,zone='R',double=False):
        M.sheet(s,P,c,zone)
        if double:
            du=np.gradient(P,axis=1); dv=np.gradient(P,axis=0); n=np.cross(dv,du); n/=np.maximum(np.linalg.norm(n,axis=2,keepdims=True),1e-9); M.sheet(s,(P-n*.14)[::-1],c[::-1] if isinstance(c,np.ndarray) and c.ndim==3 else c,zone)
        return s
    def b(s,x,y,z,w,h,d,c,zone='R',bev=.08,T=None): return s.box(x,y,z,w,h,d,c,bev,T,zone)
    def cylm(s,a,b,r,c,n=12,zone='R'):
        """round bar between two points"""
        return s.tube([a,b],r,c,n,zone)
    def rail(s,a,b,y=0,h=3.4,c='#e8b62c',step=6,kick=True,bars=(1,.55)):
        """handrail from a to b (x,z)"""
        L_=math.dist(a,b); n=max(1,round(L_/step)); f=lambda t:(a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t)
        for q in bars: s.tube([(a[0],y+h*q,a[1]),(b[0],y+h*q,b[1])],.15 if q==1 else .1,c,6)
        for i in range(n+1): x,z=f(i/n); s.lathe([(.14,0),(.14,h)],c,6,(x,y,z))
        if kick: s.bar((a[0],y+.3,a[1]),(b[0],y+.3,b[1]),.1,shade(c,.9),h=.5)
    def lattice(s,p0,p1,s0,s1,n,t,c,u=None,zone='M'):
        """square truss from p0 to p1, side s0 -> s1, n bays"""
        p0,p1=A(*p0),A(*p1); d=p1-p0; d/=np.linalg.norm(d); u=A(0,1,0) if u is None and abs(d[1])<.9 else A(1,0,0) if u is None else A(*u); e=np.cross(u,d); e/=np.linalg.norm(e); g=np.cross(d,e)
        P=lambda i,k:(lambda t_,q:p0+(p1-p0)*t_+(e*(1,1,-1,-1)[k]+g*(1,-1,-1,1)[k])*q/2)(i/n,s0+(s1-s0)*i/n)
        for k in range(4):
            s.bar(P(0,k),P(n,k),t,c,zone)
            for i in range(n):
                a,b=(P(i,k),P(i+1,(k+1)%4)) if (i+k)%2 else (P(i,(k+1)%4),P(i+1,k)); s.bar(a,b,t*.55,c,zone)
                if i: s.bar(P(i,k),P(i,(k+1)%4),t*.55,c,zone)
    def orient(s):
        """turns open sheets that look to the wrong side (into the thing or into the ground)"""
        P=[(z,i,p) for z,l in s.z.items() for i,p in enumerate(l)]; T=np.concatenate([p[0][p[2]] for _,_,p in P]); lo=T[:,:,1].min(); g=np.random.default_rng(2)
        if s.ground: T=np.concatenate([T,np.array([[[-900,lo-.05,-900],[900,lo-.05,-900],[900,lo-.05,900]],[[-900,lo-.05,-900],[900,lo-.05,900],[-900,lo-.05,900]]],float)])
        for z,i,(V,N,F,C) in P:
            if len(F)<16: continue
            t=V[F]; f=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]); a=np.linalg.norm(f,axis=1); j=g.choice(len(F),40,p=a/a.sum()); n=f[j]/np.maximum(a[j],1e-9)[:,None]; m=t[j].mean(1); d=g.normal(size=(40,8,3)); d/=np.linalg.norm(d,axis=2,keepdims=True); r=[]
            for q in(1,-1):
                w=d*np.sign((d*n[:,None]*q).sum(2,keepdims=True)); o=np.repeat((m+n*q*.03)[:,None],8,1); k,h=fixer.tr(T,o.reshape(-1,3),w.reshape(-1,3),1,60); r.append((h[:,0]<0).mean())
            if r[1]>r[0]+.2: s.z[z][i]=(V,-N,F[:,::-1],C)
    def out(s,dist=6,k=.62,rays=64,wear=.07,streak=0,dirt=.12,dy=3,seed=0,warm=True):
        """finished zones. wear = blotches, streak = dark runs on walls, dirt = darker towards the foot over dy studs"""
        s.orient(); Z=s.done(dist,k,rays); lo=min(o[0][:,1].min() for o in Z.values())
        for z,o in Z.items():
            if z=='G': continue
            V,N,F,C=o; q=1+wear*fb(V,7,3,seed)+wear*.5*n3(V,1.3,seed+9)
            if streak: w=1-np.abs(N[:,1:2])[:,0]; q=q-streak*w*np.clip(n3(V*[1,.07,1],1.7,seed+4)*1.3+.5*n3(V*[1,.05,1],.8,seed+5)-.1,0,1)
            if dirt and s.ground: q=q-dirt*np.clip(1-(V[:,1]-lo)/dy,0,1)
            C=C*q[:,None]; Z[z]=[V,N,F,np.clip(C,0,1)]
        return {z:tuple(o) for z,o in Z.items()}
def tris(Z): return sum(len(o[2]) for o in Z.values())
def join(*L):
    """zones of several finished meshes with offset: (zones,(x,y,z),turn,scale)"""
    out={}
    for Z,at,r,sc in L:
        R=Ry(r); sc=np.array(sc if np.ndim(sc) else (sc,)*3,float)
        for z,(V,N,F,C) in Z.items(): n=N/sc; n=n/np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9); out.setdefault(z,[]).append((V*sc@R.T+at,n@R.T,F,C))
    o={}
    for z,l in out.items():
        k=0; F=[]
        for v,_,f,_ in l: F.append(f+k); k+=len(v)
        o[z]=(np.concatenate([a[0] for a in l]),np.concatenate([a[1] for a in l]),np.concatenate(F),np.concatenate([a[3] for a in l]))
    return o
def save(folder,D):
    f=f'/root/v6/{folder}/models.pkl'; A_=pickle.load(open(f,'rb')) if os.path.exists(f) else {}; A_.update(D); pickle.dump(A_,open(f+'.tmp','wb')); os.replace(f+'.tmp',f)
    for n,Z in D.items():
        assert all(len(o[2])<20000 for o in Z.values()),n; V=np.concatenate([o[0] for o in Z.values()]); print(n,tris(Z),{z:len(o[2]) for z,o in Z.items()},'size',V.min(0).round(1).tolist(),V.max(0).round(1).tolist())
def show(L,f,eyes,W=700,Hh=460,sky='#7fb4e6',hor='#dfeaf0',light=(.5,.8,.45),fov=50,ground='#7da35c'):
    """picture of finished models. L = [(zones,(x,y,z),turn,scale)], eyes = [(eye,to)]"""
    from see import pic; import cv2
    T=[];N=[];C=[]
    Z=join(*[(a+((0,0,0),0,1)[len(a)-1:]) if len(a)<4 else a for a in L])
    for z,(V,n,F,c) in Z.items():
        t=V[F]; nn=n[F].mean(1); l=np.linalg.norm(nn,axis=1,keepdims=True); f_=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]); ok=np.linalg.norm(f_,axis=1)>1e-9; T.append(t[ok]);N.append((nn/np.maximum(l,1e-9))[ok]);C.append(c[F].mean(1)[ok])
    if ground: R=400; T.append(np.array([[[-R,0,-R],[R,0,-R],[R,0,R]],[[-R,0,-R],[R,0,R],[-R,0,R]]],float)); N.append(np.array([[0,1.,0]]*2)); C.append(np.repeat(H(ground)[None],2,0))
    S=tuple(np.ascontiguousarray(np.concatenate(x),np.float32) for x in(T,N,C)); I=[]
    for i,(e,t) in enumerate(eyes): pic(S,e,t,fov,W,Hh,f'/tmp/_mk{os.getpid()}.png',sky=sky,hor=hor,light=light,R=200); I.append(cv2.imread(f'/tmp/_mk{os.getpid()}.png'))
    if len(I)%2: I.append(I[0]*0)
    cv2.imwrite(f,np.vstack([np.hstack(I[i:i+2]) for i in range(0,len(I),2)]) if len(I)>1 else I[0])
