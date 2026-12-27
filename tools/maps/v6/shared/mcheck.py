"""python3 mcheck.py Name...: looks at single models from outside and inside: backs that can be seen, surfaces nearly in one plane (flicker) with other colour. Prints place + colour."""
import sys,pickle,collections; sys.path.insert(0,'/root/mp'); import numpy as np
from fixer import tr
P=pickle.load(open('/root/v6/shared/models.pkl','rb')); names=[n for n in P if any(n==a or a.endswith('*') and n.startswith(a[:-1]) for a in sys.argv[1:])]
for n in names:
    o=P[n]; T=np.concatenate([v[0][v[2]] for v in o.values()]); C=np.concatenate([v[3][v[2]].mean(1) for v in o.values()]); Z=np.concatenate([[z]*len(v[2]) for z,v in o.items()]); N=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); N/=np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-9); lo,hi=T.min((0,1)),T.max((0,1)); g=np.random.default_rng(2)
    A=np.linalg.norm(np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]),axis=1); i=g.choice(len(T),90000,p=.5*A/A.sum()+.5/len(T)); w=g.dirichlet((1,1,1),len(i)); aim=(T[i]*w[...,None]).sum(1); R=np.linalg.norm(hi-lo); e=lo-8+g.random((len(i),3))*(hi-lo+16); e[:,1]=np.maximum(g.random(len(i))*(hi[1]+12)+lo[1]*0+.3,.3); q=g.random(len(i))<.35; e[q]=lo+g.random((q.sum(),3))*(hi-lo); d=aim-e; l=np.linalg.norm(d,axis=1,keepdims=True); d/=l
    t,j=tr(T,e,d,2,1000); ok=j[:,0]>=0; f=(N[j[:,0]]*d).sum(1); q=((e>lo+.05)&(e<hi-.05)).all(1)
    # eye inside a closed thing: ignore those that see only backs (odd): nearest hit a back and a front comes close behind it
    b=ok&(f>.03)&~q; B=collections.Counter((str(Z[k]),tuple(int(v) for v in np.round(T[k].mean(0)))) for k in j[b,0]); bi=ok&(f>.03)&q
    two=ok&(j[:,1]>=0)&(f<-.05); f2=(N[j[:,1]]*d).sum(1); par=abs((N[j[:,0]]*N[j[:,1]]).sum(1))>.995; gap=(t[:,1]-t[:,0])*abs(f); c=abs(C[j[:,0]]-C[j[:,1]]).sum(1)>.05; fl=two&(f2<-.05)&par&(gap<.05)&c; F=collections.Counter((str(Z[j[k,0]]+Z[j[k,1]]),tuple(int(v) for v in np.round(e[k]+d[k]*t[k,0])),round(float(gap[k]),3)) for k in np.flatnonzero(fl))
    print('##',n,'backs outside',int(b.sum()),B.most_common(6),'inside',int(bi.sum()),'| flicker',int(fl.sum()),F.most_common(8))
