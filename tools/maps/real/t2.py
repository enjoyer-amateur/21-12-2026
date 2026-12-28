import sys; sys.path.insert(0,'/root/lod')
import real,numpy as np,cv2,cat_,importlib
from ml import *
PAINT={'c':(.23,.42,.66)}
def T(D,paint=(.62,.16,.14)):
    K={'G':2,'M':1,'V':1}; o=[[],[],[],[]]
    for z,(V,N,F,C) in D.items(): z=z[0]; o[0].append(V[F]);o[1].append(N[F]);o[2].append(C[F]*(np.array(paint) if z=='P' else 1));o[3].append(np.full(len(F),K.get(z,0)))
    return [np.ascontiguousarray(np.concatenate(a),np.float32) for a in o[:3]]+[np.ascontiguousarray(np.concatenate(o[3]),np.int32)]
def show(Ds,path,W=560,H=380,yaws=(40,215),**k):
    R=[]
    for D in Ds: t=T(D); R.append(np.concatenate([cat_.shot(t,W,H,y,14,.55,2,1.25,**k) for y in yaws],1)); print({z:len(v[2]) for z,v in D.items()},len(t[0]),[np.round(np.concatenate([v[0] for v in D.values()]).min(0),2),np.round(np.concatenate([v[0] for v in D.values()]).max(0),2)])
    cv2.imwrite(path,(np.clip(np.concatenate(R,0),0,1)**(1/1.2)*255).astype(np.uint8)[:,:,::-1])
if __name__=='__main__': show([real.ALL[k]() for k in sys.argv[2:]],sys.argv[1])
