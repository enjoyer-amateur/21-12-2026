"""back faces of models seen from outside: bf.py <map> [names]"""
import sys,pickle; sys.path.insert(0,'/root/mp'); import numpy as np
from audit import tr
D=pickle.load(open(f'/root/v6/{sys.argv[1]}/models.pkl','rb')); g=np.random.default_rng(1)
for n,o in D.items():
    if len(sys.argv)>2 and not any(n.startswith(a) for a in sys.argv[2:]): continue
    T=np.concatenate([v[0][v[2]] for v in o.values()]).astype(np.float32); Z=np.concatenate([[z]*len(v[2]) for z,v in o.items()]); lo,hi=T.min((0,1)),T.max((0,1)); lo[1]=max(lo[1],-.2) if hi[1]>1 else lo[1]; c=(lo+hi)/2; r=np.linalg.norm(hi-lo)/2
    N=5000; u=g.normal(size=(N,3)); u[:,1]=np.abs(u[:,1])*.55-.05; u/=np.linalg.norm(u,axis=1,keepdims=True); O=c+u*r*1.6; O[:,1]=np.maximum(O[:,1],1.2); q=g.uniform(lo,hi,(N,3)); d=q-O; d/=np.linalg.norm(d,axis=1,keepdims=True); t,i=tr(T,O,d,1,r*6); k=i[:,0]>=0; f=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); b=k&((f[i[:,0]]*d).sum(1)>1e-6); s=b.sum()/max(k.sum(),1)
    if s>.012: P=O[b]+d[b]*t[b]; print(f'{n:22s}{s:.3f}',{z:int((Z[i[b,0]]==z).sum()) for z in np.unique(Z[i[b,0]])},P[:3].round(1).tolist())
