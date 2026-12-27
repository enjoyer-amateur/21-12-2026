"""audit + void check that only stands where a player can really stand (not inside a model). aud.py <map>"""
import sys,os,pickle; key=sys.argv[1]; sys.path.insert(0,'/root/mp'); os.chdir(f'/root/v6/{key}/out'); sys.argv=sys.argv[:1]
import audit as AU, numpy as np, collections, core, natural, solids as SO
from audit import tr
import chk, maps2 as MM; chk.ready([f for f in MM.MAPS if f.__name__==key][0])
ms,S=pickle.load(open('sol.pkl','rb')); AU.SOL.clear(); AU.SOL.update(S); m=ms[0]
T,C,W,nm=AU.vis(m); SS,SW,sn=AU.solid(m); N0=core.Nav(m); D,_=N0.walk(N0.near(*m.blue)); no=list(D); E=np.array([[N0.xs[c],y,N0.zs[r]] for r,c,y in no])
u=np.random.default_rng(1).normal(size=(22,3)); u/=np.linalg.norm(u,axis=1,keepdims=True); n_=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); n_/=np.maximum(np.linalg.norm(n_,axis=1,keepdims=True),1e-12); cn=np.round(T.mean(1)*200).astype(np.int64); _,iv,ct=np.unique(cn,axis=0,return_inverse=True,return_counts=True); twin=ct[iv.reshape(-1)]>1
bad=np.zeros(len(E),int)
for h in(1.2,2.6,4.4):
    O=np.repeat(E+[0,h,0],22,0); d=np.tile(u,(len(E),1)); t,i=tr(T,O,d,1,60); b=(i[:,0]>=0)&((n_[i[:,0]]*d).sum(1)>.02)&~twin[i[:,0]]; bad=np.maximum(bad,b.reshape(-1,22).sum(1))
    # body really free: nothing solid closer than .6 beside
    a=np.arange(8)*np.pi/4; q=np.stack([np.cos(a),0*a,np.sin(a)],1); t,i=tr(SS,np.repeat(E+[0,h,0],8,0),np.tile(q,(len(E),1)),1,.7); bad+=9*((i[:,0]>=0).reshape(-1,8).sum(1)>=5)
good={k for k,b in zip(no,bad) if b<4}; print('places',len(no),'free',len(good))
class NV(core.Nav):
    def walk(s,a,**k): D,P=super().walk(a,**k); return ({x:v for x,v in D.items() if x in good},P) if 'goal' not in k and not k.get('back') else (D,P)
AU.core.Nav,old=NV,core.Nav
o=AU.audit(m,n=2600); core.Nav=old
for kind in('see-through','flicker','walk-through','invisible wall'):
    L=sorted(((v[0],k[1],v[1]) for k,v in o.items() if k[0]==kind and v[0]>(2 if kind!='flicker' else 0)),reverse=True); print(kind,sum(x[0] for x in L),[f'{b}:{a}@{c}' for a,b,c in L[:26]])
# void: nothing at all below the horizon
if m.name in AU.back.BACK:
    for z,v in natural.back(m.name).items(): T=np.r_[T,v[0][v[2]].astype(np.float32)]
for x,z,w,dd,y,dep in getattr(m,'water',[]): T=np.r_[T,np.array([[[x-w/2,y,z-dd/2],[x+w/2,y,z+dd/2],[x+w/2,y,z-dd/2]],[[x-w/2,y,z-dd/2],[x-w/2,y,z+dd/2],[x+w/2,y,z+dd/2]]],np.float32)]
G=E[[k in good for k in no]]; g=np.random.default_rng(4); G=G[g.choice(len(G),min(4000,len(G)),False)]; O=np.repeat(G+[0,4.4,0],200,0); d=g.normal(size=O.shape); d[:,1]*=.45; d/=np.linalg.norm(d,axis=1,keepdims=True); t,i=tr(T,O,d,1,2600); v=(i[:,0]<0)&(d[:,1]<-.03); print('void looks',int(v.sum()),'of',len(O)); 
if v.any(): print(collections.Counter(map(tuple,(O[v][:,[0,2]]//20*20).astype(int).tolist())).most_common(12), [ (O[k].round().tolist(),d[k].round(2).tolist()) for k in np.flatnonzero(v)[:5]])
if m.G is not None: # terrain edge: seen from inside?
    pass
