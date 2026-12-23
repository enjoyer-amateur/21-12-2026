"""opposite question: where do you bump into something that isn't there?"""
import sys; sys.path.insert(0,'/root/lo'); sys.path.insert(0,'/root/mp'); import residual as R, numpy as np, pickle, re, math, itertools
from scipy.spatial import cKDTree
from ml import Ry
def surf(b): # points on the outside of a box/cylinder
    k,c,Q,s=b; n=[max(2,int(v/.8)+1) for v in s]; P=[]
    for a in range(3):
        u,v=[x for x in range(3) if x!=a]; g=np.stack(np.meshgrid(np.linspace(-.5,.5,n[u]),np.linspace(-.5,.5,n[v])),-1).reshape(-1,2)
        for t in(-.5,.5): p=np.zeros((len(g),3)); p[:,a]=t; p[:,u]=g[:,0]; p[:,v]=g[:,1]; P.append(p*s)
    return np.concatenate(P)@np.asarray(Q).T+c
def check(n,T,B,far=1.6):
    P,_=R.pts(T,.5); K=cKDTree(P); L=[]
    for i,b in enumerate(B):
        q=surf(b); q=q[(q[:,1]>.8)&(q[:,1]<12)]
        if len(q)<4: continue
        inn=np.zeros(len(q),bool)
        for j,c in enumerate(B):
            if j!=i: inn|=R.SO.inside(q,c,-.02)
        d=K.query(q)[0]; f=((d>far)&~inn).mean()
        if f>.2: L.append((round(f,2),round(float(d.max()),1),np.round(b[1],1).tolist(),np.round(b[3],1).tolist()))
    print(n,len(B),'ghosts',len(L),sorted(L,reverse=True)[:6])
S=open('/mnt/user-data/outputs/gm/LobbyData.luau').read()
F=dict(HouseArmory='armory',HouseLab='lab',HouseStudio='studio',HouseRange='practice',HouseRanks='ranks',HouseDaily='daily',HouseBank='bank')
for n,f in F.items():
    blk=S[S.index('\t\t'+n+' = {'):]; blk=blk[:blk.index('\n\t\t},')]; B=[(1,np.array(v[:3]),Ry(math.degrees(v[6])),np.array(v[3:6])) for v in [list(map(float,x.split(','))) for x in re.findall(r'\{ ([-\d., e]+) \}',blk)]]
    D,_=pickle.load(open(f'/root/lo/b_{f}.pkl','rb')); check(n,np.concatenate([v[0][v[2]] for v in D.values()]),B)
