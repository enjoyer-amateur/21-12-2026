"""player's eyes: n places spread over the walkable ground, looking where there is most to see"""
import sys,pickle; sys.path[:0]=['/root/v7']
from gv import *
k=sys.argv[1]; n=int(sys.argv[2]); W=pickle.load(open('/root/v7/walk.pkl','rb'))[k]; P=np.asarray(W,float); r=np.random.default_rng(int(sys.argv[3]) if len(sys.argv)>3 else 1); S=Scene(k)
if len(P)>6000: P=P[r.permutation(len(P))[:6000]]
c=[int(r.integers(len(P)))]; d=np.full(len(P),1e9)
for _ in range(n-1): d=np.minimum(d,np.hypot(P[:,0]-P[c[-1],0],P[:,2]-P[c[-1],2])+2*abs(P[:,1]-P[c[-1],1])); c.append(int(d.argmax()))
I=[];N=[]
for i in c:
    e=P[i]+[0,4.6,0]; best=None
    for a in range(0,360,45):
        t=e+[60*math.cos(math.radians(a)),-3,60*math.sin(math.radians(a))]; q_=S.pic(e,t,75,96,54,1); v=float(np.std(q_.reshape(-1,3),axis=0).sum())
        g=cv2.Laplacian((np.clip(q_,0,1)*255).astype(np.uint8),cv2.CV_32F); v+=float(np.abs(g).mean())/60
        if best is None or v>best[0]: best=(v,a)
    a=best[1]; I.append(S.pic(e,e+[60*math.cos(math.radians(a)),-4,60*math.sin(math.radians(a))],75,800,450,2)); N.append(f'{e[0]:.0f},{e[1]:.0f},{e[2]:.0f} a{a}')
save(I,f'/root/v7/eye_{k}.jpg',3,N)
