import sys; sys.path.insert(0,'/root/mp')
from ml import *; from core import shot; import natural; import cv2
_D={}
def geo(name,tint,REG):
    if name not in _D: _D[name]=natural.NEW[name] if name in natural.NEW else REG[name]().done()
    T=[];N=[];C=[]
    for z,(V,n,F,c) in _D[name].items():
        k=c*H(tint) if z=='P' else c; t=V[F]; f=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]); l=np.linalg.norm(f,axis=1); ok=l>1e-10; nn=n[F].mean(1); nn/=np.maximum(np.linalg.norm(nn,axis=1,keepdims=True),1e-9); T.append(t[ok]);N.append(nn[ok]);C.append(k[F].mean(1)[ok])
    return np.concatenate(T),np.concatenate(N),np.concatenate(C)
def place(g,x,y,z,r=0,s=(1,1,1)): T,N,C=g; R=Ry(r); return (T*np.array(s))@R.T+[x,y,z],N@R.T,C
def cat(L): return tuple(np.ascontiguousarray(np.concatenate(x),np.float32) for x in zip(*L))
def ground(R,c,y=0): t=np.array([[[-R,y,-R],[R,y,-R],[R,y,R]],[[-R,y,-R],[R,y,R],[-R,y,R]]],float); return t,np.array([[0,1.,0]]*2),np.repeat(H(c)[None],2,0)
def pic(S,eye,to,fov,W,Hh,f,**k):
    k.setdefault('fog',.0002); im,_,_=shot(S,eye,to,fov,W,Hh,**k); cv2.imwrite(f,(np.clip(im,0,1)[:,:,::-1]*255).astype(np.uint8))
