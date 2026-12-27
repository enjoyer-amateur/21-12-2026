"""Looks at a map from thousands of places where a player can stand and finds: flicker (two surfaces in the same plane), see-through (you look at the back of a surface),
walk-through (you see something solid but nothing stops you), invisible walls."""
import os, sys; sys.path.insert(0,'/root/mp')
from see import *; import fixer, natural; from scipy.spatial import cKDTree; import solids as SO, pickle, chk, maps2 as MM, props2 as P2, core, pal, back, ctypes, collections
from ml import L as LIB, fp
TR=LIB.trace
def vis(m):
    """triangles, colours, owner. winding = outside"""
    T=[];C=[];W=[];names=[]; ZI.clear()
    def add(t,c,n): T.append(t);C.append(np.broadcast_to(c,(len(t),3)));W.append(np.full(len(t),len(names)));names.append(n)
    for q in m.P:
        if q.get('hull') or q['c']=='clear': continue
        t,_,c=core.mesh([q],pal.pal); t=t.astype(float); o=t.reshape(-1,3).mean(0); n=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]); f=((t.mean(1)-o)*n).sum(1)<0; t[f]=t[f][:,::-1]; add(t,c,'part:'+q['c']); ZI.append(('','',len(t)))
    for q in m.X:
        if q['s']!='mod': continue
        n=q['m']
        if n not in see_D: see_D[n]=natural.NEW[n] if n in natural.NEW else fixer.more(n,P2.REG[n]().done())
        for z,(V,N,F,c) in see_D[n].items():
            t=V[F]*[q['sx'],q['sy'],q['sz']]@Ry(q['r']).T+[q['x'],q['y'],q['z']]; k=c*H(pal.BASE.get(q['c'],q['c'])) if z=='P' and q['c']!='white' else c; add(t,k[F].mean(1),n); ZI.append((n,z,len(t)))
    if getattr(m,'G',None) is not None: t,_,c=m.G.tris(); add(t,c,'terrain'); ZI.append(('','',len(t)))
    return np.concatenate(T).astype(np.float32),np.concatenate(C),np.concatenate(W),names
FAR=float(os.environ.get("FAR","0")); see_D={}; ZI=[]; SEEN=collections.defaultdict(set)
def boxmesh(k,a,R,s):
    if k==2:
        n=14; t=np.linspace(0,2*np.pi,n+1); V=[]; c=np.stack([np.cos(t)/2,0*t,np.sin(t)/2],1); lo,hi=c-[0,.5,0],c+[0,.5,0]; T=np.concatenate([np.stack([lo[:-1],lo[1:],hi[1:]],1),np.stack([lo[:-1],hi[1:],hi[:-1]],1),np.stack([hi[:-1],hi[1:],0*hi[1:]+[0,.5,0]],1),np.stack([lo[:-1],lo[1:],0*lo[1:]-[0,.5,0]],1)])
    else: v=core._u-[0,.5,0]; T=v[np.array(core._box)]
    return (T*s)@R.T+a
SOL={}
def solid(m):
    T=[];W=[];names=[]
    for k,a,R,s,n in SO.world(m,SOL): t=boxmesh(k,a,R,s); T.append(t);W.append(np.full(len(t),len(names)));names.append(dict(c='own '+n,w=round(s[0],1),h=round(s[1],1),d=round(s[2],1)))
    for q in m.X:
        if q['s']=='mod' and SO.ROCKS(q['m']): t=SO.geo(q['m'])[1]*[q['sx'],q['sy'],q['sz']]@Ry(q['r']).T+[q['x'],q['y'],q['z']]; T.append(t);W.append(np.full(len(t),len(names)));names.append(dict(c='rockmesh',w=0,h=0,d=0))
    for q in m.P:
        if SO.isopen(q) and not q.get('nav'): _,a,R,s=SO.obb(q); t=boxmesh(1,a,R,s); T.append(t);W.append(np.full(len(t),len(names)));names.append(q); continue
        if q.get('nav') or q.get('deco') or q.get('soft') or q['c'] in('water','riverw'): continue
        t,_,_=core.mesh([q],pal.pal); T.append(t);W.append(np.full(len(t),len(names)));names.append(q)
    for q in m.X:
        if q['s']=='mod' and q['m'].startswith('Mesh'): t=SO.geo(q['m'])[1]*[q['sx'],q['sy'],q['sz']]@Ry(q['r']).T+[q['x'],q['y'],q['z']]; T.append(t);W.append(np.full(len(t),len(names)));names.append(dict(c='rockmesh',w=0,h=0,d=0))
    if getattr(m,'G',None) is not None: t=m.G.tris()[0]; T.append(t);W.append(np.full(len(t),len(names)));names.append(dict(c='terrain',w=0,h=0,d=0))
    return np.concatenate(T).astype(np.float32),np.concatenate(W),names
def tr(T,O,D,K,mx):
    T=np.ascontiguousarray(T.reshape(-1),np.float32); O,D=[np.ascontiguousarray(a,np.float32) for a in(O,D)]; t=np.zeros((len(O),K),np.float32); i=np.zeros((len(O),K),np.int32); TR(fp(T),len(T)//9,fp(O),fp(D),len(O),K,ctypes.c_float(mx),fp(t),fp(i)); return t,i
def audit(m,n=2600,rays=150,seed=1,quiet=False):
    N=core.Nav(m); A=N.near(*m.blue); D,_=N.walk(A); no=list(D); g=np.random.default_rng(seed); no=[no[i] for i in g.choice(len(no),min(n,len(no)),False)]
    E=np.array([[N.xs[c],y,N.zs[r]] for r,c,y in no]); O=np.repeat(E,rays,0); O[:,1]+=np.tile(g.choice([1.2,2.6,4.6],rays),len(E)); d=g.normal(size=(len(O),3)); d[:,1]*=.55; d/=np.linalg.norm(d,axis=1,keepdims=True)
    T,C,W,nm=vis(m); cn=np.round(T.mean(1)*200).astype(np.int64); _,iv,ct=np.unique(cn,axis=0,return_inverse=True,return_counts=True); twin=ct[iv.reshape(-1)]>1; S,SW,sn=solid(m); t,i=tr(T,O,d,3,400); ts,js=tr(S,O,d,1,400); n_=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); n_/=np.maximum(np.linalg.norm(n_,axis=1,keepdims=True),1e-12)
    ok=i[:,0]>=0; fr=np.where(ok,(n_[i[:,0]]*d).sum(1),0); out=collections.defaultdict(lambda:[0,None]); 
    def rec(kind,mask,who):
        for r in np.flatnonzero(mask): k=(kind,who(r)); out[k][0]+=1; out[k][1]=out[k][1] or tuple(int(v) for v in np.round(O[r]+d[r]*min(t[r,0],ts[r,0])))
    who=lambda r:nm[W[i[r,0]]]
    rec('see-through',ok&(fr>0.02)&~twin[i[:,0]]&(t[:,0]<120),who)
    sb=ok&(fr>0.02)&~twin[i[:,0]]&(t[:,0]<160); B0=np.cumsum([0]+[a[2] for a in ZI])
    for j in np.unique(i[sb,0]):
        w=W[j]; 
        if ZI[w][0]: SEEN[ZI[w][0]].add((ZI[w][1],int(j-B0[w])))
    two=ok&(i[:,1]>=0)&(t[:,1]-t[:,0]<np.maximum(.035,t[:,0]*FAR*1.1)/np.maximum(abs(fr),.05))&(t[:,0]<160); j=np.where(two,i[:,1],0); fr2=(n_[j]*d).sum(1); par=abs((n_[i[:,0]]*n_[j]).sum(1))>.995; gap=(t[:,1]-t[:,0])*abs(fr)
    rec('flicker',two&(fr<-.02)&(fr2<-.02)&par&(gap<np.maximum(.03,t[:,0]*FAR))&(abs(C[i[:,0]]-C[j]).sum(1)>.05),lambda r:' / '.join(sorted((nm[W[i[r,0]]],nm[W[i[r,1]]]))))
    body=ok&(t[:,0]<40)&(O[:,1]+d[:,1]*t[:,0]-np.repeat(E[:,1],rays)<6)
    wt=np.flatnonzero(body&(ts[:,0]>t[:,0]+1.2)&(t[:,0]<30)); PT=O[wt]+d[wt]*t[wt,:1]; near=np.zeros(len(wt),bool)
    ob=[(1 if k==1 else k,a,R,s) for k,a,R,s,_ in SO.world(m,SOL)]+[SO.obb(q) for q in m.P if not q.get('nav') and not q.get('deco') and not q.get('soft') and q['c'] not in('water','riverw','clear')]; KP=cKDTree(PT) if len(PT) else None
    for o in ob:
        if KP is None: break
        c=KP.query_ball_point(o[1],np.linalg.norm(o[3])/2+1.3); c=np.array(c,int)
        if len(c): near[c]|=SO.inside(PT[c],o,.75)
    rk=[samp for q in m.X if q['s']=='mod' and (SO.ROCKS(q['m']) or q['m'].startswith('Mesh')) for samp in [SO.geo(q['m'])[1].reshape(-1,3)*[q['sx'],q['sy'],q['sz']]@Ry(q['r']).T+[q['x'],q['y'],q['z']]]]
    if rk and len(PT): near|=cKDTree(np.concatenate(rk)).query(PT)[0]<1.5
    mask=np.zeros(len(t),bool); mask[wt[~near]]=True; rec('walk-through',mask,who)
    iw=np.flatnonzero((ts[:,0]<40)&(ts[:,0]<t[:,0]-1.2)&(js[:,0]>=0)&np.array([sn[SW[k]]['c'] not in('clear','trunk') if k>=0 else False for k in js[:,0]]))
    if len(iw): PT=O[iw]+d[iw]*ts[iw,:1]; g2,_=cKDTree(SO.samples(T.astype(float),.9)).query(PT); mask=np.zeros(len(t),bool); mask[iw[g2>1.3]]=True; rec('invisible wall',mask,lambda r:'%s %gx%gx%g'%tuple(sn[SW[js[r,0]]][k] for k in('c','w','h','d')))
    return out
if __name__=='__main__':
    SEED=int(os.environ.get('SEED','1')); MS,SOL=pickle.load(open('sol.pkl','rb'))
    for F in MM.MAPS:
        if len(sys.argv)>1 and sys.argv[1][0]!='-' and F.__name__ not in sys.argv[1:]: continue
        m=[m for m in MS if m.name==chk.ready(F).name][0]; o=audit(m,seed=SEED); print('##',m.name)
        for kind in('see-through','flicker','walk-through','invisible wall'):
            L_=sorted(((v[0],k[1],v[1]) for k,v in o.items() if k[0]==kind and v[0]>(2 if kind!='flicker' else 0)),reverse=True); print(kind,sum(x[0] for x in L_),[f'{b}:{a}@{c}' for a,b,c in L_[:26]])
    if '--seen' in sys.argv or 1:
        import os; old=pickle.load(open('seen.pkl','rb')) if os.path.exists('seen.pkl') else {}
        for k,v in SEEN.items(): old[k]=set(old.get(k,()))|v
        pickle.dump(old,open('seen.pkl','wb'))
