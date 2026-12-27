"""after check.py solid: which triangles of my models are seen from behind -> seen.pkl (build.py gives them a second side)"""
import sys, pickle, numpy as np; sys.path.insert(0,'/root/mp'); import audit, natural, chk, maps2 as MM; D='/root/v6/rail_yard/'
chk.ready(MM.rail_yard); mine=set(pickle.load(open(D+'models.pkl','rb'))); ms,S=pickle.load(open(D+'out/sol.pkl','rb')); audit.SOL.update(S); import os
old=pickle.load(open(D+'seen.pkl','rb')) if os.path.exists(D+'seen.pkl') else {}
for seed in range(3): audit.audit(ms[0],seed=seed+5,n=2600,rays=150)
for n,s in audit.SEEN.items():
    if n not in mine: continue
    n0=n; n='Soft'+n[5:] if n.startswith('SoftX') else n[4:] if n.startswith(('Mesh','Soft')) else n
    q=set(old.get(n,()))
    for z,i in s: V,N,F,C=natural.NEW[n0][z]; q.add(('',tuple(np.round(V[F[i]].mean(0)*10).astype(int))))
    old[n]=q; print(n,len(q),end='; ')
pickle.dump(old,open(D+'seen.pkl','wb'))
