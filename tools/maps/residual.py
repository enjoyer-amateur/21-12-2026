"""What can you still walk or fly through? Compares every model with everything solid around it and closes the rest with small boxes.
SOLIDMESH: models that collide with their own shape in the game."""
import sys; sys.path.insert(0,'/root/mp'); import re, numpy as np, math, pickle, collections
from scipy.spatial import cKDTree
import solids as SO, natural
from ml import Ry
SOLIDMESH=('Rock','Cliff','Bank','SnowBank','HillW','HillR','Cactus','House','Pebbles','Mesh')
SOFT=('Back','LiftCable','Track','Fence','Hide','Nook','Stair','Landing','Walk','SnowFir','SnowBush','DryBush','Soft')
def tris(n):
    if n in natural.NEW: D=natural.NEW[n]; return np.concatenate([v[0][v[2]] for v in D.values()])
    return SO.geo(n)[1]
def pts(T,step=.35,seed=0):
    e1,e2=T[:,1]-T[:,0],T[:,2]-T[:,0]; A=np.linalg.norm(np.cross(e1,e2),axis=1)/2; n=np.maximum(1,np.ceil(A/step**2)).astype(int); i=np.repeat(np.arange(len(T)),n); g=np.random.default_rng(seed); u=np.sqrt(g.random(len(i))); v=g.random(len(i)); return T[i,0]*(1-u)[:,None]+T[i,1]*(u*(1-v))[:,None]+T[i,2]*(u*v)[:,None],(A/n)[i]
def boxes(P,W,cell,least=.5):
    """points -> few boxes"""
    lo=P.min(0)-1e-3; I=np.floor((P-lo)/cell).astype(int); key,inv=np.unique(I,axis=0,return_inverse=True); inv=inv.reshape(-1); S={tuple(k):j for j,k in enumerate(key)}; left=set(S); out=[]
    order=sorted(S)
    for k in order:
        if k not in left: continue
        best=None
        for perm in((0,1,2),(1,0,2),(2,0,1),(1,2,0)):
            a=list(k); b=list(k)
            for ax in perm:
                while True:
                    b2=b[ax]+1; r=[range(a[q],b[q]+1) if q!=ax else (b2,) for q in range(3)]
                    if all((x,y,z) in left for x in r[0] for y in r[1] for z in r[2]): b[ax]=b2
                    else: break
            v=(b[0]-a[0]+1)*(b[1]-a[1]+1)*(b[2]-a[2]+1)
            if best is None or v>best[0]: best=(v,tuple(a),tuple(b))
        _,a,b=best; ids=[]
        for x in range(a[0],b[0]+1):
            for y in range(a[1],b[1]+1):
                for z in range(a[2],b[2]+1): left.discard((x,y,z)); ids.append(S[(x,y,z)])
        out.append(np.array(ids))
    by=collections.defaultdict(list); o=np.argsort(inv,kind='stable'); st=np.searchsorted(inv[o],np.arange(len(key)+1)); res=[]
    for ids in out:
        j=np.concatenate([o[st[i]:st[i+1]] for i in ids]); q=P[j]; l,h=q.min(0),q.max(0); s=np.maximum(h-l,.16); e=np.sort(s)
        if W[j].sum()<least or e[2]<.7 or (e[1]<.22 and e[2]<6): continue
        res.append((1,(l+h)/2,np.eye(3),s))
    return res
def near(P,L,g=.5):
    cov=np.zeros(len(P),bool); lo,hi=P.min(0),P.max(0)
    for o in L:
        r=np.linalg.norm(o[3])/2+g+.5
        if (o[1]+r<lo).any() or (o[1]-r>hi).any(): continue
        i=np.flatnonzero(~cov); 
        if not len(i): break
        q=i[(np.abs(P[i]-o[1])<r).all(1)]; cov[q]|=SO.inside(P[q],o,g)
    return cov
def ok(n,P):
    """places inside a model that must stay open"""
    if n.startswith('Cabin'): w,d,h=map(int,re.match(r'Cabin(\d+)x(\d+)x(\d+)',n).groups()); return ~((np.abs(P[:,0])<w/2-1.5)&(np.abs(P[:,2])<d/2-1.5))&(P[:,1]>.5)&(P[:,1]<h-.6)
    if n=='Plane': return ~((P[:,1]>9.2)&(P[:,1]<18.8)&(np.abs(P[:,2])<6.5)&(np.abs(P[:,0])<48))
    if n=='HillE': return ~((np.abs(P[:,2])<14.4)&(P[:,1]<13.4))&(P[:,1]<17.8)
    return P[:,1]>-1e9
def run(ms,SOL,verbose=True):
    open_=collections.defaultdict(list); own=collections.defaultdict(list); cnt=collections.Counter()
    for m in ms:
        B=[SO.obb(q) for q in m.P if not q.get('nav') and not q.get('deco') and not q.get('soft') and q['c'] not in('clear','water','riverw')]+[o[:4] for o in SO.world(m,SOL)]
        for q in m.X:
            if q['s']!='mod' or q['m'].startswith(SOFT+SOLIDMESH): continue
            n=q['m']; cnt[n]+=1
            if cnt[n]>5: continue
            P,W=pts(tris(n)); keep=ok(n,P); P,W=P[keep],W[keep]; sc=np.array([q['sx'],q['sy'],q['sz']]); w=(P*sc)@Ry(q['r']).T+[q['x'],q['y'],q['z']]; open_[n].append((P,W,~near(w,B)))
    add={}; rep=[]
    for n,L in open_.items():
        P,W=L[0][0],L[0][1]
        if len(P)<9: continue
        o=np.any([l[2] for l in L],0); big=np.ptp(P,axis=0).max(); f=W[o].sum()/W.sum()
        if o.sum()<4: continue
        for cell in((.6,.9,1.3,2.0) if big<40 else (.9,1.3,2.0,3.0,5.0,8.0)):
            b=boxes(P[o],W[o],cell); 
            if len(b)<=(240 if n=='HillE' else 70 if big<40 else 110): break
        if b: add[n]=b; rep.append((round(f,2),n,len(b),cell))
    if verbose: print('open',len(rep),sum(r[2] for r in rep)); [print('  ',*r) for r in sorted(rep,reverse=True)[:60]]
    return add
if __name__=='__main__':
    import chk,maps2 as MM; _,SOL=pickle.load(open('sol.pkl','rb')); old=_; [chk.ready(F) for F in MM.MAPS]; ms=old; add=run(ms,SOL); pickle.dump(add,open('add.pkl','wb')); S2={k:list(v) for k,v in SOL.items()}
    for n,b in add.items(): S2[n]=S2.get(n,[])+b
    [SO.walk(m,S2) for m in ms]
