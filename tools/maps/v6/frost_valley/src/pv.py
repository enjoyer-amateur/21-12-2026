"""smooth preview of models: triangles split fine, interpolated normals"""
import sys; sys.path.insert(0,'/root/mp'); sys.path.insert(0,'/root/v6/frost_valley/src')
from see import *; import cv2
def fine(P,N,C,L):
    for _ in range(4):
        l=np.linalg.norm(P-np.roll(P,-1,1),axis=2).max(1); w=l>L
        if not w.any(): break
        o=[]
        for a in(P,N,C): b=a[w]; x,y,z=(b[:,0]+b[:,1])/2,(b[:,1]+b[:,2])/2,(b[:,2]+b[:,0])/2; o.append(np.concatenate([a[~w],np.stack([b[:,0],x,z],1),np.stack([x,b[:,1],y],1),np.stack([z,y,b[:,2]],1),np.stack([x,y,z],1)]))
        P,N,C=o
    return P,N,C
def tri(o,at=(0,0,0),r=0,L=.7,s=1,paint='#ffffff'):
    T=[];NN=[];CC=[]
    for z,(V,N,F,c) in o.items():
        c=c*H(paint) if z[0]=='P' else c; P,n,C=fine((V*s)[F].astype(float),N[F].astype(float),c[F].astype(float),L); T.append(P);NN.append(n.mean(1));CC.append(C.mean(1))
    R=Ry(r); n=np.concatenate(NN); n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9); return np.concatenate(T)@R.T+at,n@R.T,np.concatenate(CC)
def show(L,f,eye,to,fov=60,W=1400,Hh=800,snow=0,floor='#eef3fb',sky='#7fb2e6',hor='#e6f0fa',light=(-.5,.6,.5)):
    S=cat(L+([ground(260,floor,snow)] if floor else [])); pic(S,eye,to,fov,W,Hh,f,light=light,sky=sky,hor=hor)
