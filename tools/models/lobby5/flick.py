"""Finds surfaces that lie almost in the same plane (they flicker): two faces looking the same way, less than GAP apart, one over the other, different colour."""
import sys; sys.path[:0]=["/root/ax","/root/lo","/root/mp","/root/lb"]
import pickle,sys,numpy as np
from forge import tr
GAP=.07; g=np.random.default_rng(1)
for n in sys.argv[1:]:
    D=pickle.load(open(f'/root/ax/out/{n}.pkl','rb')); D=D[0]; T=[];C=[];Z=[]
    for z,(V,N,F,c) in D.items(): T.append(V[F]); C.append(c[F].mean(1)); Z+= [z]*len(F)
    T=np.concatenate(T); C=np.concatenate(C); Z=np.array(Z); nr=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); ar=np.linalg.norm(nr,axis=1)/2; nr=nr/np.maximum(2*ar[:,None],1e-9)
    k=np.repeat(np.arange(len(T)),np.clip((ar*3).astype(int),0,60)); w=g.dirichlet((1,1,1),len(k)); P=(T[k]*w[:,:,None]).sum(1); hits=[]
    if len(k)==0: continue
    d=nr[k]; W=g.normal(size=(24,3)); W/=np.linalg.norm(W,axis=1,keepdims=True); q0=P+d*(GAP+.03); dd=np.repeat(W[None],len(k),0); dd=dd*np.sign((dd*d[:,None]).sum(2,keepdims=True)); hh,ii=tr(T,np.repeat(q0,24,0),dd.reshape(-1,3),1,6); see=((ii[:,0]<0)|(hh[:,0]>3)).reshape(-1,24).any(1); open_=dict(enumerate(see)); open_=see
    t,i=tr(T,P+d*.0008-d*0,d,3,GAP)
    bad=np.zeros(len(k),bool); where={}
    for q in range(t.shape[1]):
        j=i[:,q]; ok=(j>=0)&(t[:,q]<GAP)&(j!=k); jj=np.where(ok,j,0); same=(nr[jj]*d).sum(1)>.995; dif=(np.abs(C[jj]-C[k]).max(1)>.08)|(Z[jj]!=Z[k]); m=ok&same&dif; m=m&open_; bad|=m
        for a in np.nonzero(m)[0]: where.setdefault((Z[k[a]],Z[j[a]],(*(int(round(u/4)*4) for u in P[a][[0,2]]),round(float(P[a][1]),1),'xyz'[int(np.abs(d[a]).argmax())])),[]).append(t[a,q])
    print(n,'points',len(k),'flicker',int(bad.sum())); 
    for key,v in sorted(where.items(),key=lambda x:-len(x[1]))[:7]: print('   ',*key,len(v),'gap %.3f'%np.mean(v))
