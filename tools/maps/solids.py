"""Collision that fits the models. run(maps): marks loose invisible boxes (q['nav']: only for the walk check, not exported) and gives every model
its own list of tight shapes for everything that no box covers yet: SOL[name] = [(kind 1 box / 2 cylinder, middle, R, size)]"""
import sys; sys.path.insert(0,'/root/mp')
import numpy as np, math, pickle, collections, props2 as P2, chk, maps2 as MM, core, pal
from scipy.spatial import cKDTree
from ml import Ry
OPEN=('stairs','grate','yellow','snowp')          # ramps under open stairs: a thin slab, not a wedge
SKIP=('Back','SnowFir','SnowBush','SnowBank','Rock','Track','LiftCable','Fence','HideSnowBush','HideDryBush','House','HillR','Cactus','DryBush','Pebbles','Cliff','Bank','Mesh','Soft')
ROCKS=lambda n:n.startswith('Rock')
_G={}
import fixer, natural, v6
DONE=lambda n:dict(dist=5 if n.startswith('Hall') else 4.2)
def geo(n):
    if n not in _G and n in v6.NAMES: m=P2.REG[n](); m.S=[]; m.loaded=False; _G[n]=(m,np.concatenate([a[0][a[2]] for a in natural.NEW[n].values()]))
    if n not in _G: m=P2.REG[n](); o=fixer.more(n,m.done(**DONE(n))); _G[n]=(m,np.concatenate([a[0][a[2]] for a in o.values()]))
    return _G[n]
def samples(T,step):
    e1,e2=T[:,1]-T[:,0],T[:,2]-T[:,0]; A=np.linalg.norm(np.cross(e1,e2),axis=1)/2; n=np.maximum(1,np.ceil(A/step**2)).astype(int); i=np.repeat(np.arange(len(T)),n); g=np.random.default_rng(0); u=np.sqrt(g.random(len(i))); v=g.random(len(i)); return np.concatenate([T[:,0],T.mean(1),T[i,0]*(1-u)[:,None]+T[i,1]*(u*(1-v))[:,None]+T[i,2]*(u*v)[:,None]])
def slab(q): # tilted board whose top is the line of the ramp
    a=math.atan2(q['h'],q['d']); l=math.hypot(q['h'],q['d']); R=Ry(q['r'])@np.array([[1,0,0],[0,math.cos(a),-math.sin(a)],[0,math.sin(a),math.cos(a)]]); R=Ry(q['r'])@np.array([[1,0,0],[0,math.cos(a),math.sin(a)],[0,-math.sin(a),math.cos(a)]]) if 0 else R; return np.array([q['x'],q['y']+q['h']/2,q['z']])-R@np.array([0,.5,0]),R,np.array([q['w'],1.,l])
def isopen(q): return q['s']=='ramp' and q.get('hull') and q['c'] in OPEN
def obb(q):
    """(kind, middle, R, size) of a collision piece; kind 3 wedge"""
    if isopen(q): return (1,)+slab(q)
    c=np.array([q['x'],q['y']+q['h']/2,q['z']]); R=Ry(q['r'])
    if q['s']=='cyl': return 2,c,R,np.array([q['w'],q['h'],q['w']])
    if q['s']=='hcyl': return 2,c,R@np.array([[0,1,0],[-1,0,0],[0,0,1.]]),np.array([q['h'],q['w'],q['h']])
    if q['s']=='ball': return 4,c,R,np.array([q['w']]*3)
    return (3 if q['s']=='ramp' else 1),c,R,np.array([q['w'],q['h'],q['d']],float)
def inside(P,o,g):
    k,c,R,s=o; L=(P-c)@R; h=s/2+g
    if k==1: return (abs(L)<h).all(1)
    if k==2: return (abs(L[:,1])<h[1])&(L[:,0]**2+L[:,2]**2<h[0]**2)
    if k==4: return (L**2).sum(1)<h[0]**2
    return (abs(L)<h).all(1)&(L[:,1]<s[1]*(-L[:,2]/s[2])+g)
U=np.array([(x,y,z) for x in(-.45,0,.45) for y in(-.45,0,.45) for z in(-.45,0,.45)])
def grid(s):
    n=[max(2,min(9,int(v/1.6)+1)) for v in s]; a=[np.linspace(-.46,.46,k)*v for k,v in zip(n,s)]; return np.stack(np.meshgrid(*a,indexing='ij'),-1).reshape(-1,3)
def comps(m,hollow=False):
    """boxes round the parts of a loaded model"""
    out=[]; rest=[]
    for z,l in m.z.items():
        for V,N,F,c in l:
            if len(F)<4: continue
            lo,hi=V.min(0),V.max(0)
            if (hi-lo).max()<1: continue
            t=V[F]; n=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]); A=np.linalg.norm(n,axis=1)/2; vol=abs(((t[:,0]-V.mean(0))*n).sum()/6); best=None
            C=[np.eye(3)]; u=n/np.maximum(2*A,1e-9)[:,None]
            for i in np.argsort(-A)[:6]:
                a=u[i]; b=np.cross(a,[0,1,0] if abs(a[1])<.9 else [1,0,0]); b/=np.linalg.norm(b); C.append(np.stack([b,a,np.cross(b,a)],1))
            w,E=np.linalg.eigh(np.cov(V.T)); C.append(E*np.linalg.det(E))
            for R in C: q=V@R; s=q.max(0)-q.min(0); v=np.prod(np.maximum(s,.05)); best=(v,R,(q.max(0)+q.min(0))/2,s) if best is None or v<best[0]*.98 else best
            v,R,c0,s=best; f=vol/v; e=np.sort(s)
            i_=int(np.argmax(s)); o_=[x for x in range(3) if x!=i_]
            if .68<f<.86 and e[0]>.8 and abs(s[o_[0]]-s[o_[1]])<.12*e[2] and e[2]>e[1]*1.1: Z=R[:,[o_[0],i_,o_[1]]]; out.append((2,R@c0,Z*[1,1,np.linalg.det(Z)],s[[o_[0],i_,o_[1]]]))
            elif e[0]<.25 or f>.7 or (e[1]<1.2): out.append((1,R@c0,R*[1,1,np.linalg.det(R)],np.maximum(s,.12)))
            elif not hollow and (e[2]>100 or e[2]<60 and (e[1]<9 or e[0]<6)): # the long one is the plane's body: only nose and tail
                P=samples(t,.35); a=int(np.argmax(hi-lo)); b=[x for x in range(3) if x!=a]; k=max(1,int((hi-lo)[a]/(1.6 if e[2]<20 else 3))); E=np.linspace(lo[a],hi[a],k+1)
                for i in range(k):
                    q=P[(P[:,a]>=E[i]-.2)&(P[:,a]<=E[i+1]+.2)]
                    if len(q)<3 or (e[2]>100 and abs(E[i]+E[i+1])/2<46): continue
                    l_,h_=q.min(0),q.max(0); l_[a],h_[a]=E[i],E[i+1]
                    if e[2]>100: out.append((2,(l_+h_)/2,np.array([[0,1,0],[-1,0,0],[0,0,1.]]),np.array([(h_-l_)[1:].mean(),h_[0]-l_[0],(h_-l_)[1:].mean()]))); continue
                    out.append((1,(l_+h_)/2,np.eye(3),np.maximum(h_-l_,.12)))
            else: rest.append((round(f,2),tuple(np.round(s,1)),len(F)))
    return out,rest
HOLLOW=('OpenBox','Truck','Wagon','Hopper','Container','Heli','Flat','Tanker','Loco')
NOT={'Flat':lambda k,a,R,s:s.min()>3,'Plane':lambda k,a,R,s:a[1]>9.6 and a[1]<18.4 and abs(a[2])<6 and abs(a[0])<46}
def shapes(n):
    m,_=geo(n); L=[(k,a,R*[1,1,np.sign(np.linalg.det(R))],s) for k,a,R,s in m.S if k!=3]
    if getattr(m,'loaded',False): L=L+comps(m,n in HOLLOW)[0]
    out=[]
    for k,a,R,s in L:
        e=np.sort(s)
        if e[2]<1 or e[1]<.2 or (e[2]<1.7 and e[1]<.5): continue
        if e[2]>1900 or (n in NOT and NOT[n](k,a,R,s)): continue
        out.append((k,a,R,s))
    return sorted(out,key=lambda o:-np.prod(o[3]))
def run(ms,verbose=True):
    need=collections.defaultdict(dict); L_=collections.defaultdict(list); loose=collections.Counter()
    for m in ms:
        V=[]; 
        for q in m.P:
            if q.get('hull') or q['c']=='clear': continue
            V.append(core.mesh([q],pal.pal)[0].astype(float))
        W={}
        for i,q in enumerate(m.X):
            if q['s']!='mod': continue
            T=geo(q['m'])[1]*[q['sx'],q['sy'],q['sz']]@Ry(q['r']).T+[q['x'],q['y'],q['z']]; V.append(T); W[i]=(T.min((0,1)),T.max((0,1)))
        K=cKDTree(samples(np.concatenate(V),1.1)); rk=[(W[i],) for i,q in enumerate(m.X) if i in W and ROCKS(q['m'])]
        WN=[(m.X[i]['m'],w) for i,w in W.items() if not m.X[i]['m'].startswith(('Back','Deck','Hold','ShipHull'))]
        for q in m.P:
            q.pop('nav',None)
            if not q.get('hull') or q['c'] in('trunk','clear','water') or q['s']=='ball': continue
            if q['c']=='rock' and q['s']=='box' and any((np.array([q['x'],q['y']+q['h']/2,q['z']])>a[0]-.5).all() and (np.array([q['x'],q['y']+q['h']/2,q['z']])<a[1]+.5).all() for (a,) in rk): q['nav']=1; continue
            o=obb(q); s=o[3]
            if o[0]==3 or isopen(q) or s.max()>60: continue
            n=[max(2,min(14,int(v/1.5)+1)) for v in s]; P=[]
            if o[0]==1:
                for a in range(3):
                    b,c=(a+1)%3,(a+2)%3; g=np.stack(np.meshgrid(np.linspace(-.5,.5,n[b]),np.linspace(-.5,.5,n[c])),-1).reshape(-1,2)
                    for t in(-.5,.5):
                        if a==1 and t<0 and abs(o[2][1,1])>.9: continue
                        p=np.zeros((len(g),3)); p[:,a]=t; p[:,b]=g[:,0]; p[:,c]=g[:,1]; P.append(p*s)
            else:
                a=np.linspace(0,2*np.pi,14)[:-1]; P=[np.stack([np.cos(a)*s[0]/2,0*a+y,np.sin(a)*s[0]/2],1) for y in np.linspace(-.5,.5,n[1])*s[1]]
            P=np.concatenate(P)@o[2].T+o[1]; d,_=K.query(P); f=(d>1.35).mean()
            own=[(np.prod(b-a),n_) for n_,(a,b) in WN if (o[1]>a-.3).all() and (o[1]<b+.3).all()]; lim=.27 if not own or getattr(geo(min(own)[1])[0],'loaded',0) else .1
            if own and min(own)[1].startswith(SKIP): continue
            if f>lim: q['nav']=1; loose[f"{m.name} {q['c']} {q['w']:g}x{q['h']:g}x{q['d']:g} {f:.2f}"]+=1
        B=[(obb(q),q) for q in m.P if not q.get('nav') and not q.get('deco') and not q.get('soft') and q['c'] not in('clear','water','riverw')]; C=np.array([o[1] for o,_ in B]); D=np.array([np.linalg.norm(o[3])/2 for o,_ in B])
        seen=collections.Counter()
        for i,q in enumerate(m.X):
            if i not in W or q['m'].startswith(SKIP): continue
            n=q['m']; seen[n]+=1
            if seen[n]>6: continue
            lo,hi=W[i]; c=(lo+hi)/2; r=np.linalg.norm(hi-lo)/2; near=[B[j][0] for j in np.flatnonzero(np.linalg.norm(C-c,axis=1)<D+r+1)]
            sc=np.array([q['sx'],q['sy'],q['sz']]); Rq=Ry(q['r'])
            for j,(k,a,R,s) in enumerate(shapes(n)):
                if j in need[n]: continue
                P=((grid(s)@R.T+a)*sc)@Rq.T+[q['x'],q['y'],q['z']]; cov=np.zeros(len(P),bool); w=((a*sc)@Rq.T+[q['x'],q['y'],q['z']]); h=np.linalg.norm(s*sc)/2
                for o in near:
                    if np.linalg.norm(o[1]-w)<np.linalg.norm(o[3])/2+h+1: cov|=inside(P,o,.3)
                    if cov.all(): break
                if (~cov).mean()>.2: need[n][j]=1
    SOL={}
    for n,js in need.items():
        S=shapes(n); keep=[]
        for j in sorted(js):
            k,a,R,s=S[j]; P=grid(s)@R.T+a; cov=np.zeros(len(P),bool)
            for o in keep:
                if np.linalg.norm(o[1]-a)<np.linalg.norm(o[3])/2+np.linalg.norm(s)/2+1: cov|=inside(P,o,.3)
            if cov.mean()<.72: keep.append((k,a,R,s))
        SOL[n]=keep
    if verbose:
        print('loose',len(loose),sum(loose.values()),list(loose.items())[:70]); print('shapes',sum(map(len,SOL.values())),sorted(((len(v),k) for k,v in SOL.items()),reverse=True)[:45])
        for m in ms: print(m.name,'parts',len(m.P),'nav only',sum(1 for q in m.P if q.get('nav')),'own shapes',sum(len(SOL.get(q['m'],())) for q in m.X if q['s']=='mod'))
        for n in SOL:
            r=comps(geo(n)[0],n in HOLLOW)[1] if getattr(geo(n)[0],'loaded',0) else 0
            if r: print('  hollow parts without box',n,r[:6])
    return SOL
def world(m,SOL):
    """every own shape of a map in the world"""
    out=[]
    for q in m.X:
        if q['s']=='mod' and q['m'] in SOL:
            sc=np.array([q['sx'],q['sy'],q['sz']]); Rq=Ry(q['r']); out+=[(k,(a*sc)@Rq.T+[q['x'],q['y'],q['z']],Rq@R,s*(abs(R.T)@sc if tuple(sc)!=(1,1,1) else 1),q['m']) for k,a,R,s in SOL[q['m']]]
    return out
def walk(m,SOL):
    """does everything stay reachable with the new shapes?"""
    N=core.Nav(m); A=N.near(*m.blue); D0,_=N.walk(A); no=np.array([(r,c,y) for r,c,y in D0]); P=np.stack([N.xs[no[:,1].astype(int)],no[:,2],N.zs[no[:,0].astype(int)]],1); K=cKDTree(P); by=collections.Counter(); bad=set()
    for k,a,R,s,n in world(m,SOL):
        for i in K.query_ball_point(a-[0,3,0],np.linalg.norm(s)/2+4):
            if i in bad: continue
            q=np.array([P[i]+[x,h,z] for h in(2.4,3.4,4.4) for x,z in((0,0),(.7,0),(-.7,0),(0,.7),(0,-.7))])
            if inside(q,(k,a,R,s),.1).any(): bad.add(i); by[n]+=1
    for i in bad:
        r,c,y=no[i]; k=(int(r),int(c)); N.nodes[k]=[v for v in N.nodes[k] if abs(v-y)>.01]
    e=[]; B=N.near(*m.red); A=N.near(*m.blue); D,_=N.walk(A)
    if B not in D: e.append('teams cut off')
    for n,pts in m.routes:
        t,p=N.path([m.blue]+pts+[m.red]); 
        if t is None: e.append((n,p))
    for h in m.hides:
        q=N.near(h['x'],h['z'],h['y'],5)
        if not q or q not in D: e.append(('hide',h['k'],h['x'],h['z'],h['y']))
    for s in m.smokes:
        q=N.near(*s,5)
        if not q or q not in D: e.append(('smoke',s))
    if '-v' in sys.argv: print([(n,np.round(a,1).tolist(),np.round(s,1).tolist()) for k,a,R,s,n in world(m,SOL) if abs(a[0]-150)<9 and -10<a[1]<12][:60] if m.name=='Cargo Ship' else '')
    print(m.name,'walkable',len(D0),'->',len(D),'errors',e,by.most_common(14))
if __name__=='__main__':
    ms=[chk.ready(F) for F in MM.MAPS]; SOL=run(ms); pickle.dump((ms,SOL),open('sol.pkl','wb')); [walk(m,SOL) for m in ms]
