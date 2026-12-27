"""python3 inside.py <map> [names]: which parts of my models show their back (inside out or open)? rays from outside, first hit"""
from mk import *; from audit import tr
from fixer import split
D=pickle.load(open(f'/root/v6/{sys.argv[1]}/models.pkl','rb')); g=np.random.default_rng(1)
for n in sys.argv[2:] or D:
    T=[];O=[];B=[]
    for z,(V,N,F,C) in D[n].items():
        for v,_,f,c in split(V,N,F,C): T.append(v[f]); O+= [len(B)]*len(f); B.append((z,v.min(0).round(1).tolist(),v.max(0).round(1).tolist(),len(f)))
    T=np.concatenate(T); O=np.array(O); lo,hi=T.min((0,1)),T.max((0,1)); K_=16000; w=g.normal(size=(K_,3)); w/=np.linalg.norm(w,axis=1,keepdims=True); w[:,1]=np.abs(w[:,1])*np.where(g.random(K_)<.8,1,-1); p=lo+(hi-lo)*g.random((K_,3)); d=-w; o=p+w*np.linalg.norm(hi-lo); t,i=tr(T,o,d,1,9999); i=i[:,0]; nn=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); cn=np.round(T.mean(1)*100).astype(np.int64); _,iv,ct=np.unique(cn,axis=0,return_inverse=True,return_counts=True); tw=ct[iv.reshape(-1)]>1; ok=i>=0; bad=ok&~tw[np.maximum(i,0)]&((nn[np.maximum(i,0)]*d).sum(1)>1e-9)
    if bad.sum()>8:
        import collections; c=collections.Counter(O[i[bad]]); print(n,int(bad.sum()),'of',int(ok.sum())); [print('    ',k,B[j]) for j,k in c.most_common(5) if k>4]
