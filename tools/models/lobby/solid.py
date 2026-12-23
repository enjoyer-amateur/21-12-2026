"""What you bump into in the lobby: the hand made blocks of every building plus small boxes for everything that was still open."""
import sys; sys.path.insert(0,'/root/mp'); sys.path.insert(0,'/root/lo'); import residual as R, numpy as np, pickle, math
from ml import Ry
def more(n,D,B,top=60,cells=(.7,1.0,1.4,2.0),cap=270):
    T=np.concatenate([v[0][v[2]] for v in D.values()]); P,W=R.pts(T); k=(P[:,1]>.95)&(P[:,1]<top); P,W=P[k],W[k]
    S=[(1,np.array([x,y,z],float),np.eye(3) if t is None else np.asarray(t),np.array([w,h,d],float)) for x,y,z,w,h,d,t in B]; o=~R.near(P,S,.45)
    if o.sum()<4: return []
    for c in cells:
        b=R.boxes(P[o],W[o],c,.35)
        if len(b)<=cap: break
    print(n,'open %.2f'%(W[o].sum()/W.sum()),len(B),'+',len(b),'cell',c,flush=True); return [(*q[1],*q[3],None) for q in b]
