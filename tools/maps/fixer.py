"""Automatic repairs for every model.
apart(): two surfaces of different colour in the same plane flicker -> the smaller one comes .06 forward.
backs(): surfaces whose back can be seen get a second side (Roblox doesn't draw backs)."""
import numpy as np, ctypes, math
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
L=ctypes.CDLL('/root/mp/ao.so'); fp=lambda a:a.ctypes.data_as(ctypes.c_void_p)
def tr(T,O,D,K=1,mx=1e4):
    T=np.ascontiguousarray(T.reshape(-1),np.float32); O,D=[np.ascontiguousarray(a,np.float32) for a in(O,D)]; t=np.zeros((len(O),K),np.float32); i=np.zeros((len(O),K),np.int32); L.trace(fp(T),len(T)//9,fp(O),fp(D),len(O),K,ctypes.c_float(mx),fp(t),fp(i)); return t,i
def split(V,N,F,c):
    """a loaded mesh -> its connected parts (points at the same place belong together)"""
    k=np.round(V*500).astype(np.int64); _,u=np.unique(k,axis=0,return_inverse=True); u=u.reshape(-1); n=u.max()+1; e=u[F]; _,l=connected_components(coo_matrix((np.ones(len(F)*2),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,2]])),shape=(n,n)),False); lf=l[e[:,0]]; out=[]
    o=np.argsort(lf,kind='stable'); b=np.flatnonzero(np.diff(lf[o],prepend=-1)); 
    for i in np.split(o,b[1:]): f=F[i]; v,r=np.unique(f,return_inverse=True); out.append((V[v],N[v],r.reshape(-1,3),c[v]))
    return out
def planes(V,F):
    t=V[F]; n=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]); a=np.linalg.norm(n,axis=1); ok=a>1e-7; n=n/np.maximum(a,1e-12)[:,None]; d=(n*t[:,0]).sum(1); k=np.c_[np.round(n*60),np.round(d*40)].astype(int); out=[]
    ks,inv=np.unique(k[ok],axis=0,return_inverse=True); inv=inv.reshape(-1); I=np.flatnonzero(ok)
    for j in range(len(ks)):
        f=I[inv==j]; A=a[f].sum()/2
        if A>.02: m=n[f[0]]; out.append((A,m,float((V[F[f]].reshape(-1,3)@m).mean()),np.unique(F[f])))
    return out
GAP=float(__import__("os").environ.get("GAP",".12"))
def apart(z,gap=None):
    gap=gap or GAP; G=[]
    for zn,l in z.items():
        for i,(V,N,F,c) in enumerate(l):
            if len(F)>4000: continue
            V=V.copy(); l[i]=(V,N,F,c); q=np.asarray(c).reshape(-1,3).mean(0)
            used=np.zeros(len(V),bool)
            for A,n,d,v in sorted(planes(V,F),key=lambda g:-g[0]):
                if used[v].any(): continue # a bevel: goes along with its face
                used[v]=True
                if n[1]<-.95 and d>-.3: continue
                G.append([A,n,d,v,V,q,zn,(zn,i)])
    G.sort(key=lambda g:-g[0]); done={}; moved=0
    for g in G:
        A,n,d,v,V,q,zn,me=g; key=tuple(np.round(n*20).astype(int)); u=np.cross(n,[0,1,0] if abs(n[1])<.9 else [1,0,0]); u/=np.linalg.norm(u); w=np.cross(n,u); P=V[v]; bb=np.array([(P@u).min(),(P@w).min(),(P@u).max(),(P@w).max()]); L_=done.setdefault(key,[]); d0=d
        for _ in range(12):
            hit=[e for e in L_ if e[4]!=me and abs(e[0]-d)<gap*.75 and (e[1][0]<bb[2]-.03 and e[1][2]>bb[0]+.03 and e[1][1]<bb[3]-.03 and e[1][3]>bb[1]+.03) and (abs(e[2]-q).sum()>.04 or e[3]!=zn)]
            if not hit: break
            d=max(e[0] for e in hit)+gap
        if d!=d0: V[v]+=n*(d-d0); moved+=1
        L_.append((d,bb,q,zn,me))
    return moved
def more(name,out):
    """backs that the map check has seen: (zone, triangle)"""
    import pickle,os
    if name in('SnowBush','HillE','HillW','Snowman','SnowBank','SnowFir','WoodPile','Logs','LiftCable') or name.startswith('Cabin'): # people stand right in or at them: everything gets two sides
        T=np.concatenate([o[0][o[2]] for o in out.values()]).mean(1); _,iv,ct=np.unique(np.round(T*200).astype(np.int64),axis=0,return_inverse=True,return_counts=True); two=ct[iv.reshape(-1)]>1; at=0
        for z in out:
            V,N,F,C=out[z]; f=np.flatnonzero(~two[at:at+len(F)]); at+=len(F)
            if len(f): q,r=np.unique(F[f],return_inverse=True); out[z]=[np.concatenate([V,V[q]]),np.concatenate([N,-N[q]]),np.concatenate([F,r.reshape(-1,3)[:,::-1]+len(V)]),np.concatenate([C,C[q]*.9])]
        return out
    if not os.path.exists('/root/mp/seen.pkl'): return out
    S=pickle.load(open('/root/mp/seen.pkl','rb')).get(name,())
    for z in out:
        f=np.array(sorted(i for a,i in S if a==z),int); V,N,F,C=out[z]; f=f[f<len(F)]
        if len(f): q,r=np.unique(F[f],return_inverse=True); out[z]=[np.concatenate([V,V[q]]),np.concatenate([N,-N[q]]),np.concatenate([F,r.reshape(-1,3)[:,::-1]+len(V)]),np.concatenate([C,C[q]*.9])]
    return out
def fan(n,seed=3): g=np.random.default_rng(seed); d=g.normal(size=(n,3)); return d/np.linalg.norm(d,axis=1,keepdims=True)
def backs(out,rays=60000,far=False):
    zs=[z for z in out]; T=np.concatenate([out[z][0][out[z][2]] for z in zs]); W=np.concatenate([np.full(len(out[z][2]),i) for i,z in enumerate(zs)]); J=np.concatenate([np.arange(len(out[z][2])) for z in zs]); n=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); lo,hi=T.min((0,1)),T.max((0,1)); g=np.random.default_rng(1); R=np.linalg.norm(hi-lo)/2+3; seen=np.zeros(len(T),int)
    aim=T[g.integers(0,len(T),rays)].mean(1); d=fan(rays); O=aim-d*R*2.2
    if far: O=np.c_[g.uniform(-240,240,rays),g.uniform(5,60,rays),g.uniform(-170,170,rays)]; d=aim-O; d/=np.linalg.norm(d,axis=1,keepdims=True) # landscapes are only seen from the map
    a=T.mean(1); O=np.concatenate([O,O[:0]]); t,i=tr(T,O,d); ok=i[:,0]>=0; b=ok&((n[i[:,0]]*d).sum(1)>1e-6); np.add.at(seen,i[b,0],1)
    if far: rays=0
    # from the inside: places where you mostly look at fronts
    m=500 if not far else 1; P=lo+(hi-lo)*g.random((m,3)); D=fan(60,5); O=np.repeat(P,60,0); d=np.tile(D,(m,1)); t,i=tr(T,O,d); h=i[:,0]>=0; bk=h&((n[i[:,0]]*d).sum(1)>1e-6); r=bk.reshape(m,60).sum(1)/60; ok=np.repeat(r<.22,60); np.add.at(seen,i[bk&ok,0],1)
    P=P[r<.22]; 
    if len(P): O=np.repeat(P,80,0); d=fan(len(O),9); t,i=tr(T,O,d); b=(i[:,0]>=0)&((n[i[:,0]]*d).sum(1)>1e-6); np.add.at(seen,i[b,0],1)
    c=0
    for k,z in enumerate(zs):
        V,N,F,C=out[z]; f=J[(W==k)&(seen>0)]
        if len(f): q,r=np.unique(F[f],return_inverse=True); out[z]=[np.concatenate([V,V[q]]),np.concatenate([N,-N[q]]),np.concatenate([F,r.reshape(-1,3)[:,::-1]+len(V)]),np.concatenate([C,C[q]*.9])]; c+=len(f)
    return c
