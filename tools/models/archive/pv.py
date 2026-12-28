import sys; sys.path[:0]=['/root/ar','/root/mp']
import numpy as np, cv2, core
from sew import *
def mirror(D): # both sides of the pieces that exist once
    out=[]
    for (sl,z),(V,N,F,C) in D.items():
        A=np.array(AT[sl],float); out.append((V+A,N,F,C,z))
        if sl in('ArmU','ArmL'): R=np.array([-1,1,-1]); out.append(((V)*R+A*[-1,1,1],N*R,F,C,z))
        if sl in('LegU','LegL','Foot'): R=np.array([-1,1,1]); out.append(((V)*R+A*[-1,1,1],N*R,F[:,::-1],C,z))
    return out
def body(face=True):
    b=B(); b.on('Torso'); sk='d9a98c'
    b.box((0,3.9,0),(.7,.3,.7),sk,bev=.05)
    for g in(-1,1): b.box((g*1.45,1.82,0),(.92,.36,.92),sk,bev=.12)
    b.box((0,4.62,0),(1.16,1.16,1.12),sk,bev=.18)
    if face:
        for g in(-1,1): b.box((g*.2,4.62,.565),(.09,.17,.02),'17171c',bev=.01)
        b.box((0,4.36,.565),(.2,.03,.02),'5a3a30',bev=.005)
        b.box((0,5.02,0),(1.28,.55,1.26),'2a2326',bev=.16); b.box((0,4.75,-.33),(1.27,.9,.66),'2a2326',bev=.14)
    return b.P
RAS=ctypes.CDLL('/root/ar/ras.so'); KIND={'':0,'S':0,'M':1,'G':2,'C':3}
def tri(D,hair=True):
    T=[];N=[];C=[];M=[]
    P=mirror(D)
    if hair is not None:
        for o in body(hair).values(): V,n,c,F=(np.concatenate(o[i]) for i in(0,1,2,3)); P.append((V,n,F,c,''))
    for V,n,F,c,z in P: T.append(V[F]);N.append(n[F]);C.append(c[F]);M.append(np.full(len(F),KIND[z]))
    return [np.ascontiguousarray(np.concatenate(a),np.float32) for a in(T,N,C)]+[np.ascontiguousarray(np.concatenate(M),np.int32)]
def pic(D,yaw=0,W=420,H=560,to=(0,2.9,0),dist=17,fov=24,hair=True,pitch=5,bg=.16,ss=2,tr=None):
    a,p=math.radians(yaw),math.radians(pitch); to=np.array(to,float); e=to+dist*np.array([math.sin(a)*math.cos(p),math.sin(p),math.cos(a)*math.cos(p)]); T,N,C,M=tr or tri(D,hair)
    q=lambda v:np.ascontiguousarray(v,np.float32).ctypes.data_as(ctypes.c_void_p); V=core.look(e,to); S=core.look(np.array([math.sin(a-.65)*.75,.75,math.cos(a-.65)]),(0,0,0)); w,h=W*ss,H*ss; o=np.full((h,w,3),0,np.float32); o[:]=np.linspace(bg*1.12,bg*.8,h)[:,None,None]*np.array([.97,.98,1.04]); g=np.zeros((h,w,3),np.float32); f=ctypes.c_float; Sc=S.copy(); T0=T-np.array([0,3,0],np.float32); e0=e-[0,3,0]
    RAS.ras(q(T0),q(N),q(C),M.ctypes.data_as(ctypes.c_void_p),len(T),q(V),q(e0),f(h/2/math.tan(math.radians(fov/2))),w,h,q(S),f(1500/11.),1500,o.ctypes.data_as(ctypes.c_void_p),g.ctypes.data_as(ctypes.c_void_p))
    im=cv2.resize(o,(W,H),interpolation=cv2.INTER_AREA)
    if g.any(): g=cv2.resize(g,(W//2,H//2),interpolation=cv2.INTER_AREA); g=cv2.GaussianBlur(g,(0,0),H/75)*.55+cv2.GaussianBlur(g,(0,0),H/28)*.35; im=im+cv2.resize(g,(W,H))
    return im
def sheet(D,path,yaws=(0,35,180),**k):
    t=tri(D,k.get('hair',True)); im=np.concatenate([pic(D,y,tr=t,**k) for y in yaws],1); cv2.imwrite(path,(np.clip(im,0,1)**(1/1.25)*255).astype(np.uint8)[:,:,::-1])
