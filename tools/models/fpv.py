from guns import *; import core,cv2
SIZE=.36
def A(ax,ay,az):
    cx,sx,cy,sy,cz,sz=math.cos(ax),math.sin(ax),math.cos(ay),math.sin(ay),math.cos(az),math.sin(az); X=np.array([[1,0,0],[0,cx,-sx],[0,sx,cx]]); Y=np.array([[cy,0,sy],[0,1,0],[-sy,0,cy]]); Z=np.array([[cz,-sz,0],[sz,cz,0],[0,0,1]]); return X@Y@Z
GRIP=np.array([-1.85,-.75,0]); HIP=np.array([.6,-.64,-1.38]); RH=A(math.radians(1.5),math.radians(3),0)@A(0,math.pi/2,0)
def hip(P): return ((P-GRIP)*SIZE)@RH.T+HIP
def fl(T,c): n=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); l=np.linalg.norm(n,axis=1); k=l>1e-12; return T[k].astype(np.float32),(n[k]/l[k,None]).astype(np.float32),np.broadcast_to(c,(k.sum(),3)).astype(np.float32) if np.ndim(c)==1 else c[k].astype(np.float32)
def pic(S,eye,to,fov,W,H,n,light=(.3,.9,.6)):
    M=tuple(np.concatenate(x) for x in zip(*S)); im,_,_=core.shot(M,eye,to,fov,W,H,sky='#9cc7ea',hor='#cfe3ee',fog=0,R=40,light=light); cv2.imwrite(n,(im[:,:,::-1]*255).astype(np.uint8))
def rifle(id,f=lambda P:P): T,W,C=tris(parts(id)); return fl(f(T),C)
if __name__=='__main__':
    pic([rifle('classic')],(1.5,-.3,-14),(1.5,-.1,0),58,1500,420,'side.png'); pic([rifle('classic')],(-1.6,-.5,-5),(-1.6,-.5,0),58,900,500,'grip.png')
    f=2*math.degrees(math.atan(math.tan(math.radians(35))*16/9)); pic([rifle('classic',hip)],(0,0,0),(0,0,-1),f,1280,720,'fp0.png')
