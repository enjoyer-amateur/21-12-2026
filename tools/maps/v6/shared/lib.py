"""Small exact modelling kit for the shared models (numpy only, soft shadows baked by forge.finish).
x right, y up, z to the viewer. Every shape gets a zone letter (material, see /root/mp/v6.py) and a colour."""
import sys, math, pickle, os; sys.path.insert(0,'/root/lo'); sys.path.insert(0,'/root/mp')
import numpy as np, forge
forge.LIT=tuple('KSDNOBTHWCAXMFLQYIEUPR')
from forge import fine,tr
from ml import tri2,BP,BN,BF,BM
D='/root/v6/shared/'
A=lambda *p:np.array(p,float)
def H(h): return np.array([int(h.lstrip('#')[i:i+2],16)/255 for i in(0,2,4)]) if isinstance(h,str) else np.array(h,float)
def Ry(d): a=math.radians(d); c,s=math.cos(a),math.sin(a); return np.array([[c,0,s],[0,1,0],[-s,0,c]])
def Rx(d): a=math.radians(d); c,s=math.cos(a),math.sin(a); return np.array([[1,0,0],[0,c,-s],[0,s,c]])
def Rz(d): a=math.radians(d); c,s=math.cos(a),math.sin(a); return np.array([[c,-s,0],[s,c,0],[0,0,1]])
AX={'y':np.eye(3),'x':np.array([[0,1,0],[-1,0,0],[0,0,1.]]),'z':np.array([[1,0,0],[0,0,-1],[0,1,0.]])}  # the height of a turned shape runs along this axis
I3=np.eye(3)
def sh(c,f): return np.clip(H(c)*f,0,1)
def un(v): return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9)
class Part:
    def __init__(s): s.L=[]
    def raw(s,z,P,N,C):
        P=np.asarray(P,float).reshape(-1,3,3); N=np.array(np.broadcast_to(np.asarray(N,float),P.shape)); C=np.array(np.broadcast_to(np.asarray(C,float),P.shape)); f=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]); a=np.linalg.norm(f,axis=1)>1e-7; w=(f*N.sum(1)).sum(1)<0
        P=P.copy(); P[w]=P[w][:,::-1]; N[w]=N[w][:,::-1]; C[w]=C[w][:,::-1]; s.L.append((z,P[a],N[a],C[a])); return s
    def quad(s,a,b,c,d,z,col,out,nu=1,nv=1,rim=0):
        """a-b-c-d round the edge, cut in nu x nv; out = side it looks to; rim = narrow cells at the border (soft shadows stay there)"""
        a,b,c,d=[np.asarray(q,float) for q in(a,b,c,d)]; n=np.cross(b-a,d-a); n=n if np.linalg.norm(n)>1e-9 else np.cross(c-b,d-b); n=un(n); n=n if n@np.asarray(out,float)>=0 else -n
        u=np.linspace(0,1,nu+1); v=np.linspace(0,1,nv+1); lu,lv=np.linalg.norm(b-a),np.linalg.norm(d-a)
        if rim: u,v=[np.array([0,rim/l,*[x for x in k if rim*1.6/l<x<1-rim*1.6/l],1-rim/l,1]) if l>rim*2.6 else k for k,l in((u,lu),(v,lv))]; nu,nv=len(u)-1,len(v)-1
        G=np.array([[(a*(1-i)+b*i)*(1-j)+(d*(1-i)+c*i)*j for i in u] for j in v]); T=[]
        for j in range(nv):
            for i in range(nu): T+=[(G[j,i],G[j,i+1],G[j+1,i+1]),(G[j,i],G[j+1,i+1],G[j+1,i])]
        return s.raw(z,np.array(T),n,H(col))
    def box(s,x,y,z,w,h,d,zn,col,b=0,T=None,g=None,skip='',edge=1.16):
        """x,z middle, y bottom. b = bevel (44 triangles, lighter edges), else 12. g = cut faces into cells of g studs. skip: faces left out, of 'xXyYzZ' (small = minus side)"""
        T=I3 if T is None else np.asarray(T); at=A(x,y+h/2,z); hh=A(w,h,d)/2; col=H(col)
        if b:
            b=min(b,*(hh*.8)); V=BP*(hh-b*BM); P=V[BF]; N=BN[BF]; k=np.abs(np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0])); k=k.max(1)/np.maximum(k.sum(1),1e-12)<.99; C=np.broadcast_to(col,P.shape).copy(); C[k]=np.clip(C[k]*edge+.015,0,1); keep=np.ones(len(P),bool)
            for c in skip: a='xyz'.index(c.lower()); keep&=~(P[:,:,a]*(1 if c.isupper() else -1)>hh[a]-1e-6).all(1)
            return s.raw(zn,(P@T.T+at)[keep],(N@T.T)[keep],C[keep])
        for a in range(3):
            for sg in(-1,1):
                if 'xyz'[a] in skip and sg<0 or 'XYZ'[a] in skip and sg>0: continue
                u,v=(a+1)%3,(a+2)%3; q=[]
                for i,j in((-1,-1),(1,-1),(1,1),(-1,1)): e=A(0,0,0); e[a]=sg*hh[a]; e[u]=i*hh[u]; e[v]=j*hh[v]; q.append(T@e+at)
                n=A(0,0,0); n[a]=sg; nu,nv=(1,1) if not g else (max(1,round(2*hh[u]/g)),max(1,round(2*hh[v]/g))); s.quad(*q,zn,col,T@n,nu,nv,.8 if g else 0)
        return s
    def lathe(s,prof,zn,col,n=16,at=(0,0,0),ax='y',T=None,ang=35,a0=0,a1=360,zones=None):
        """prof [(radius,height)...] turned round ax, from bottom to top outside"""
        p=np.array(prof,float); a=np.radians(np.linspace(a0,a1,n+1)); R=(I3 if T is None else np.asarray(T))@AX[ax]; at=np.asarray(at,float); d=np.diff(p,axis=0); nn=un(np.stack([d[:,1],-d[:,0]],1)); col=col if isinstance(col,list) else [col]*len(d); co=math.cos(math.radians(ang))
        for i in range(len(d)):
            if np.linalg.norm(d[i])<1e-6: continue
            n0=un(nn[i]+nn[i-1]) if i and nn[i]@nn[i-1]>co else nn[i]; n1=un(nn[i]+nn[i+1]) if i+1<len(d) and nn[i]@nn[i+1]>co else nn[i]
            f=lambda r,h,t:np.stack([r*np.cos(t),0*t+h,r*np.sin(t)],-1); P0,P1=f(*p[i],a),f(*p[i+1],a); N0=np.stack([n0[0]*np.cos(a),0*a+n0[1],n0[0]*np.sin(a)],1); N1=np.stack([n1[0]*np.cos(a),0*a+n1[1],n1[0]*np.sin(a)],1)
            P=np.concatenate([np.stack([P0[:-1],P0[1:],P1[1:]],1),np.stack([P0[:-1],P1[1:],P1[:-1]],1)]); N=np.concatenate([np.stack([N0[:-1],N0[1:],N1[1:]],1),np.stack([N0[:-1],N1[1:],N1[:-1]],1)]); s.raw(zones[i] if zones else zn,P@R.T+at,N@R.T,H(col[i]))
        return s
    def cyl(s,x,y,z,r,h,zn,col,n=12,ax='y',r2=None,cap=(1,1),b=0,T=None,capcol=None):
        """starts at (x,y,z) and goes h along ax"""
        r2=r if r2 is None else r2; p=[(0,0)]*bool(cap[0])+([(r-b,0),(r,b)] if b and cap[0] else [(r,0)])+([(r2,h-b),(r2-b,h)] if b and cap[1] else [(r2,h)])+[(0,h)]*bool(cap[1]); c=[capcol or col if (i==0 and cap[0]) or (i==len(p)-2 and cap[1]) else col for i in range(len(p)-1)]
        return s.lathe(p,zn,c,n,(x,y,z),ax,T)
    def tube(s,pts,r,zn,col,n=6,cap=True):
        p=np.array(pts,float); t=[]; m=len(p)
        for i in range(m): t.append(un((un(p[i+1]-p[i]) if i<m-1 else 0)+(un(p[i]-p[i-1]) if i else 0)))
        a=np.linspace(0,2*np.pi,n+1); V=[];N=[];e=None
        for q,d in zip(p,t): u=(A(0,1,0) if abs(d[1])<.9 else A(1,0,0)) if e is None else e; e=un(u-(u@d)*d) if e is None else (lambda k:un(k-(k@d)*d))(e-(pd_+d)*((e@d)/max(1+pd_@d,1e-6))); pd_=d; f=np.cross(d,e); w=np.cos(a)[:,None]*e+np.sin(a)[:,None]*f; V.append(q+w*r); N.append(w)
        for i in range(m-1): F=lambda G:np.concatenate([np.stack([G[i][:-1],G[i][1:],G[i+1][1:]],1),np.stack([G[i][:-1],G[i+1][1:],G[i+1][:-1]],1)]); s.raw(zn,F(V),F(N),H(col))
        if cap:
            for k,sg in((0,-1),(-1,1)): s.raw(zn,np.stack([np.repeat(p[k][None],n,0),V[k][:-1],V[k][1:]],1),t[k]*sg,H(col))
        return s
    def bar(s,a,b,w,zn,col,h=None,bev=0,skip=''):
        """square beam from a to b"""
        a,b=np.asarray(a,float),np.asarray(b,float); d=b-a; l=np.linalg.norm(d); d/=l; u=A(0,1,0) if abs(d[1])<.95 else A(1,0,0); e=un(np.cross(u,d)); f=np.cross(d,e); h=h or w; m=(a+b)/2; return s.box(m[0],m[1]-h/2,m[2],w,h,l,zn,col,bev,np.stack([e,f,d],1),skip=skip)
    def slab(s,poly,t0,t1,zn,col,T=I3,at=(0,0,0),b=0,sides=True,caps=(1,1),scol=None,smooth=0):
        """outline (x,y) pushed from z=t0 to t1. b = bevel of both edges. smooth = angle under which neighbour sides melt"""
        T=np.asarray(T,float); at=np.asarray(at,float); p=np.array(poly,float); ar=np.sum(p[:,0]*np.roll(p[:,1],-1)-np.roll(p[:,0],-1)*p[:,1]); p=p if ar>0 else p[::-1]; n=len(p); d=un(np.roll(p,-1,0)-p); no=np.stack([d[:,1],-d[:,0]],1); W=lambda q,z:np.c_[q,np.full(len(q),z)]@T.T+at; q=p
        if b: m=no+np.roll(no,1,0); m/=np.maximum((m*no).sum(1,keepdims=True),.35); q=p-m*b
        tr=tri2(q); t0,t1=min(t0,t1),max(t0,t1)
        for k,z,sg in((0,t0,-1),(1,t1,1)):
            if caps[k]: s.raw(zn,W(q,z)[tr],T@A(0,0,sg),H(col))
        if not sides: return s
        sc=H(scol if scol is not None else col); N0=no.copy(); N1=no.copy()
        if smooth:
            c=math.cos(math.radians(smooth))
            for i in range(n):
                if no[i]@no[i-1]>c: N0[i]=un(no[i]+no[i-1])
                if no[i]@no[(i+1)%n]>c: N1[i]=un(no[i]+no[(i+1)%n])
        a_,b_=W(p,t0+b),W(p,t1-b); nx=np.roll(np.arange(n),-1); n0,n1=np.c_[N0,0*no[:,0]]@T.T,np.c_[N1,0*no[:,0]]@T.T
        s.raw(zn,np.concatenate([np.stack([a_,a_[nx],b_[nx]],1),np.stack([a_,b_[nx],b_],1)]),np.concatenate([np.stack([n0,n1,n1],1),np.stack([n0,n1,n0],1)]),sc)
        if b:
            for z,e,sg,k in((t0,a_,-1,0),(t1,b_,1,1)):
                if caps[k]: i_=W(q,z); nn=un(np.c_[no,np.full(n,sg)])@T.T; s.raw(zn,np.concatenate([np.stack([e,e[nx],i_[nx]],1),np.stack([e,i_[nx],i_],1)]),np.repeat(np.concatenate([nn,nn])[:,None],3,1),np.clip(sc*1.16+.015,0,1))
        return s
    def corr(s,w,h,zn,col,T=I3,at=(0,0,0),pitch=1.5,dep=.3,rows=3,lo=None,two=False,vary=.05,seed=1,flat=.38,edge=.9):
        """trapezoid sheet: x -w/2..w/2, y 0..h, looks to +z, crest at z=0, valley at -dep. rows 3 = cut near both ends, so that soft shadows stay at the edge.
        lo=(zone,colour,height min,max): wavy lower part of another zone (rust)"""
        T=np.asarray(T,float); at=np.asarray(at,float); n=max(1,round(w/pitch)); q=w/n; g=np.random.default_rng(seed); k=(1-2*flat)/2; X=[-w/2]; Z=[0.]; f=1
        for i in range(n):
            for u,z in((flat/2,0),(flat/2+k,-dep),(flat*1.5+k,-dep),(flat*1.5+2*k,0)): X.append(-w/2+i*q+q*u); Z.append(z)
        X.append(w/2); Z.append(0.); m=max(3,int(w/2.2)); hn=g.uniform(0,1,m+1)**1.7; rh=lambda x:(lo[2]+(lo[3]-lo[2])*float(np.interp((x/w+.5)*m,range(m+1),hn))) if lo else 0
        ys=[0,h] if rows==1 or h<2.4 else [0,edge,h-edge,h] if rows==3 else list(np.linspace(0,h,rows+1))
        for i in range(len(X)-1):
            e=A(X[i+1]-X[i],Z[i+1]-Z[i]); nn=A(-e[1],0,e[0]); nn/=np.linalg.norm(nn); f=1+vary*g.uniform(-1,1) if i%4==0 else f; ra,rb=rh(X[i]),rh(X[i+1]); a_=[y for y in ys if y>max(ra,rb)+.15 or y==h]; L=[(y,y) for y in ys if not lo]+([(0,0),(ra,rb)]+[(y,y) for y in a_] if lo else [])
            for j,((p0,p1),(q0,q1)) in enumerate(zip(L,L[1:])):
                P=[T@A(X[i],p0,Z[i])+at,T@A(X[i+1],p1,Z[i+1])+at,T@A(X[i+1],q1,Z[i+1])+at,T@A(X[i],q0,Z[i])+at]; low=lo and j==0; c=H(lo[1])*g.uniform(.92,1.06) if low else H(col)*f*(.93 if Z[i]<0 and Z[i+1]<0 else 1); s.quad(*P,lo[0] if low else zn,np.clip(c,0,1),T@nn)
                if two: s.quad(*[p-T@nn*.12 for p in P],zn,np.clip(H(col)*f*.92,0,1),-(T@nn))
        return s
    def add(s,o,at=(0,0,0),r=0,T=None,sc=1,zmap=None):
        T=(Ry(r) if T is None else np.asarray(T))
        for z,P,N,C in o.L: s.L.append(((zmap or {}).get(z,z),P*sc@T.T+np.asarray(at,float),N@T.T,C))
        return s
    def tris(s): return sum(len(q[1]) for q in s.L)
def finish(part,ao=.5,rays=48,far=2.4,floor=True,off=.13,back=True):
    """zones -> (points, normals, triangles, colours). Hidden triangles go away, soft shadows are baked. off: rays start a bit in front, thin seams and strips throw no blots"""
    Z={}
    for z,P,N,C in part.L: Z.setdefault(z,[]).append((P,N,C))
    Z={z:[np.concatenate(x) for x in zip(*l)] for z,l in Z.items()}; T=np.concatenate([v[0] for v in Z.values()]); g=np.random.default_rng(5); W=un(g.normal(size=(40,3)))
    for z in list(Z): # triangles nobody can ever see
        P,N,C=Z[z]; n=un(N.mean(1)); see=np.zeros(len(P),bool)
        for w in((1/3,1/3,1/3),(.9,.05,.05),(.05,.9,.05),(.05,.05,.9),(.48,.48,.04),(.04,.48,.48),(.48,.04,.48),(.7,.15,.15),(.15,.7,.15),(.15,.15,.7)):
            o=P[:,0]*w[0]+P[:,1]*w[1]+P[:,2]*w[2]+n*.01; d=np.repeat(W[None],len(P),0); d=d*np.sign((d*n[:,None]).sum(2,keepdims=True)); t,i=tr(T,np.repeat(o,40,0),d.reshape(-1,3),1,9); see|=((i[:,0]<0)|(t[:,0]>.5)).reshape(-1,40).any(1)
        Z[z]=[P[see],N[see],C[see]]
    T=np.concatenate([v[0] for v in Z.values()]); q=300.; G=A([[-q,-.02,-q],[-q,-.02,q],[q,-.02,q]],[[-q,-.02,-q],[q,-.02,q],[q,-.02,-q]]); T=np.concatenate([T,G]) if floor else T; out={}; g=np.random.default_rng(3); D_=un(g.normal(size=(rays,3)))
    for z,(P,N,C) in Z.items():
        if not len(P): continue
        key=np.c_[np.round(P.reshape(-1,3)*400),np.round(N.reshape(-1,3)*50),np.round(C.reshape(-1,3)*100)].astype(np.int64); _,a,b=np.unique(key,axis=0,return_index=True,return_inverse=True); V,n,c=P.reshape(-1,3)[a],un(N.reshape(-1,3)[a]),C.reshape(-1,3)[a].copy(); F=b.reshape(-1,3); F=F[(F[:,0]!=F[:,1])&(F[:,1]!=F[:,2])&(F[:,0]!=F[:,2])]
        if z[0] not in 'VG': d=un(np.repeat(D_[None],len(V),0)+n[:,None]*1.02); t,i=tr(T,np.repeat(V+n*off,rays,0),d.reshape(-1,3),1,far); h=(i[:,0]>=0)&(t[:,0]<far); s=np.where(h,1-t[:,0]/far,0).reshape(-1,rays).mean(1); c*=np.clip(1-ao*s*1.25,.25,1)[:,None]
        out[z]=(V.astype(np.float32),n.astype(np.float32),F.astype(np.int32),np.clip(c,0,1).astype(np.float32))
    return backs(out) if back else out
def backs(out,n=1400,k=70,seed=4):
    """surfaces that can be seen from behind (glass, sheets, open bodies) get a second side. Eyes: all round and in the free room inside"""
    zs=list(out); T=np.concatenate([out[z][0][out[z][2]] for z in zs]).astype(float); W=np.concatenate([np.full(len(out[z][2]),i) for i,z in enumerate(zs)]); J=np.concatenate([np.arange(len(out[z][2])) for z in zs]); f=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); a=np.linalg.norm(f,axis=1); f=un(f); lo,hi=T.min((0,1)),T.max((0,1)); g=np.random.default_rng(seed)
    E=np.concatenate([lo-A(9,0,9)+g.random((n//2,3))*(hi-lo+A(18,10,18)),lo+g.random((n,3))*(hi-lo)]); E[:,1]=np.maximum(E[:,1],.4); d=un(g.normal(size=(16,3))); t,i=tr(T,np.repeat(E,16,0),np.tile(d,(len(E),1)),1,900); b=((i[:,0]>=0)&((f[i[:,0]]*np.tile(d,(len(E),1))).sum(1)>.05)).reshape(-1,16).mean(1); E=E[b<.3]
    if not len(E): return out
    q=g.choice(len(T),len(E)*k,p=.4*a/a.sum()+.6/len(T)); w=g.dirichlet((1,1,1),len(q)); aim=(T[q]*w[...,None]).sum(1); O=np.repeat(E,k,0); d=un(aim-O); t,i=tr(T,O,d,1,2000); s=(i[:,0]>=0)&((f[i[:,0]]*d).sum(1)>.04); c=np.bincount(i[s,0],minlength=len(T)); c[np.isin(W,[j for j,z in enumerate(zs) if z[0]=='V'])&(c>0)]+=9
    for j,z in enumerate(zs):
        F=J[(W==j)&(c>4)]
        if len(F): V,N,I,C=out[z]; u,r=np.unique(I[F],return_inverse=True); out[z]=(np.concatenate([V,V[u]-N[u]*.012]),np.concatenate([N,-N[u]]),np.concatenate([I,(r.reshape(-1,3)[:,::-1]+len(V)).astype(np.int32)]),np.concatenate([C,C[u]*.86]))
    return out
def both(p,zones):
    """second side for thin sheets of these zones"""
    p.L+=[(z,P[:,::-1]-N[:,::-1]*.02,-N[:,::-1],C[:,::-1]*.92) for z,P,N,C in list(p.L) if z in zones]; return p
def save(new,**k):
    f=D+'models.pkl'; O=pickle.load(open(f,'rb')) if os.path.exists(f) else {}
    for n,p in new.items(): O[n]=finish(p,ao=k.get('ao',.5),far=k.get('far',2.4),floor=k.get('floor',True),rays=k.get('rays',48),off=k.get('off',.13),back=k.get('back',True)) if hasattr(p,'L') else p; print(n,sum(len(v[2]) for v in O[n].values()),{z:len(v[2]) for z,v in O[n].items()},flush=True)
    pickle.dump(O,open(f+'.tmp','wb')); os.replace(f+'.tmp',f); return O
