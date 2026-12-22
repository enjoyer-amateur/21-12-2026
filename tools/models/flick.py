from lib import *; from audit import tr
def flicker(T,W,C,O,d,label,far=220):
    t,i=tr(T,O,d,3,far); n=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-12); out=collections.defaultdict(lambda:[0,None,9])
    a,b=i[:,0],i[:,1]; ok=(a>=0)&(b>=0); a0,b0=np.where(ok,a,0),np.where(ok,b,0); f=abs((n[a0]*d).sum(1)); gap=(t[:,1]-t[:,0])*f; par=abs((n[a0]*n[b0]).sum(1))>.98; dist=t[:,0]
    need=np.maximum(.012,dist*.0006)   # what the depth buffer can tell apart at this distance
    hit=ok&par&(gap<need)&(abs(C[a0]-C[b0]).sum(1)>.05)&(W[a0]!=W[b0])
    for r in np.flatnonzero(hit): k=tuple(sorted((label(W[a[r]]),label(W[b[r]])))); q=out[k]; q[0]+=1; q[1]=q[1] or tuple(np.round(O[r]+d[r]*t[r,0]).astype(int)); q[2]=min(q[2],round(float(gap[r]),4))
    return out,len(O)
if __name__=='__main__':
    T,W,C,nm=scene(); print(len(T),'tris',len(nm)); g=np.random.default_rng(0); m=6000; R=np.sqrt(g.uniform(0,165**2,m)); a=g.uniform(0,6.28,m); E=np.stack([R*np.sin(a),np.full(m,5.),-R*np.cos(a)],1); O=np.repeat(E,200,0); O[:,1]+=g.uniform(-1,9,len(O)); d=g.normal(size=(len(O),3)); d[:,1]*=.45; d/=np.linalg.norm(d,axis=1,keepdims=True)
    o,_=flicker(T,W,C,O,d,lambda w:nm[w][1]+'<'+nm[w][2])
    for k,v in sorted(o.items(),key=lambda x:-x[1][0])[:60]: print(v[0],' / '.join(k),v[1],'gap',v[2])
