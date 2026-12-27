"""contact sheet: python3 look.py out.png cols "Name[:colour[:azimuth[:elevation[:dist]]]]" ... figure of 5.2 studs beside it"""
import sys,pickle,math,os; sys.path.insert(0,'/root/mp'); from see import *; from ml import *
P=pickle.load(open('/root/v6/shared/models.pkl','rb')); W,Hh=620,440; SUB=.8
def un(n): return n/np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9)
def geom(o,col):
    T=[];N=[];C=[]
    for z,(V,nn,F,c) in o.items(): k=c*H(col) if z[0]=='P' else c; T.append(V[F]);N.append(nn[F]);C.append(k[F])
    T,N,C=map(np.concatenate,(T,N,C))
    for _ in range(9): # cut long triangles so that colours and light run smoothly like in the game
        L=np.linalg.norm(T-np.roll(T,-1,1),axis=2); w=L.max(1)>SUB; 
        if not w.any(): break
        i=L[w].argmax(1); r=np.arange(len(i)); o=[]
        for X in(T,N,C): x=X[w]; a,b,c=x[r,i],x[r,(i+1)%3],x[r,(i+2)%3]; m=(a+b)/2; o.append(np.concatenate([X[~w],np.stack([a,m,c],1),np.stack([m,b,c],1)]))
        T,N,C=o
    return T,un(N.mean(1)),C.mean(1)
    return np.concatenate(T),np.concatenate(N),np.concatenate(C)
def one(q):
    f=q.split(':'); g=lambda i,d:type(d)(f[i]) if len(f)>i and f[i] else d; o=P[f[0]]; G=geom(o,g(1,'#ffffff')); lo,hi=G[0].min((0,1)),G[0].max((0,1)); mid=(lo+hi)/2; s=np.linalg.norm(hi-lo)
    fm=M(ao=False); fx=hi[0]+2.2; fm.box(fx,lo[1],hi[2]*.6,1.6,3.8,.9,'#e8a03c',.2); fm.box(fx,lo[1]+4,hi[2]*.6,1.1,1.2,1.1,'#ffd9a8',.3); fm.box(mid[0],lo[1]-1.05,mid[2],s*6,1,s*6,'#a39b90',.1)
    a,e=math.radians(g(2,35.)),math.radians(g(3,14.)); d=s*1.02*g(4,1.)+1.5; eye=mid+np.array([math.sin(a)*math.cos(e),math.sin(e),math.cos(a)*math.cos(e)])*d; eye[1]=max(eye[1],lo[1]+.8); mid=mid+[0,(hi-lo)[1]*g(5,0.),0]
    pic(cat([G,geom(fm.done(),'#ffffff')]),tuple(eye),tuple(mid),50,W,Hh,'/tmp/_lk.png',sky='#8ea2b4',hor='#d8dcda',light=(.4,.7,.5),R=max(60,s*1.2)); im=cv2.imread('/tmp/_lk.png')
    for t,cc in((3,(0,0,0)),(1,(255,255,255))): cv2.putText(im,f'{f[0]} {sum(len(a[2]) for a in o.values())}t',(6,20),0,.55,cc,t)
    return im
I=[one(q) for q in sys.argv[3:]]; c=int(sys.argv[2])
while len(I)%c: I.append(I[0]*0)
cv2.imwrite(sys.argv[1],np.vstack([np.hstack(I[i:i+c]) for i in range(0,len(I),c)]))
