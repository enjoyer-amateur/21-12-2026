"""Nature round and on the maps: which finished models (Blender, tools/maps/nature) replace the old ones, houses along the street, trees on the hills, small things on the ground."""
import os, pickle, math, numpy as np
from props import mod, tree, hull
import props as P1, props2 as P2
NEW=pickle.load(open('/root/nat/things.pkl','rb')); BACKS={}; BK={'Rocket Base':'BackRocketBase','Hydro Dam':'BackHydroDam','Airport':'BackAirport','Rail Yard':'BackRailYard','Frost Valley':'BackFrostValley'}
for n in('SnowBush','DryBush'): NEW['Hide'+n]=NEW[n]
for n in NEW:
    if n not in P2.REG: P2.REG[n]=lambda:P2.M().box(0,0,0,1,1,1)
def _b(name):
    if name not in BACKS:
        import v6; f=f'{v6.ROOT}/{v6.KEY[name]}/Back.pkl'; BACKS[name]=pickle.load(open(f if os.path.exists(f) else f'/root/nat/{BK[name]}.pkl','rb'))
    return BACKS[name]
def back(name):
    """cut into tiles of 160 studs. Near ones (number under 900) are solid in the game, a tile is small enough for an exact collision shape"""
    W,D={'Rocket Base':(500,360),'Hydro Dam':(480,320),'Airport':(500,340),'Rail Yard':(520,320),'Frost Valley':(480,360)}[name]; out={}; k=0; full={}
    for z,(V,N,F,C) in _b(name)[0].items():
        if z[0] in 'CAR': out[z[0]+'990']=(V,N,F,C); continue
        full.setdefault(z[0],[]).append((V,N,F,C))
    for z,L in full.items():
        o=0; Vs,Ns,Fs,Cs=[],[],[],[]
        for V,N,F,C in L: Vs.append(V);Ns.append(N);Fs.append(F+o);Cs.append(C);o+=len(V)
        V,N,F,C=map(np.concatenate,(Vs,Ns,Fs,Cs)); c=V[F].mean(1); d=np.maximum(np.abs(c[:,0])-W/2,np.abs(c[:,2])-D/2); t=((c[:,0]+960)//160*20+(c[:,2]+960)//160).astype(int); t[d>330]=-1
        for q in np.unique(t):
            f=F[t==q]
            if q<0:
                for p in range(math.ceil(len(f)/18000)): u,i=np.unique(f[p*18000:(p+1)*18000],return_inverse=True); out[f'{z}{900+p}']=(V[u],N[u],i.reshape(-1,3),C[u])
            else: k+=1; u,i=np.unique(f,return_inverse=True); out[f'{z}{k}']=(V[u],N[u],i.reshape(-1,3),C[u])
    return out
def height(name,x,z):
    h=_b(name)[1]; N=h.shape[0]; s=1800/(N-1); u,v=(x+900)/s,(z+900)/s; i,j=int(u),int(v); a,b=u-i,v-j; return float((h[j,i]*(1-a)+h[j,i+1]*a)*(1-b)+(h[j+1,i]*(1-a)+h[j+1,i+1]*a)*b)
def steep(name,x,z): return max(abs(height(name,x+5,z)-height(name,x-5,z)),abs(height(name,x,z+5)-height(name,x,z-5)))/10
def rim(m,r,q): # a point q studs outside of the edge
    w,d=m.size; t=r.uniform(0,2*(w+d)+2*math.pi*q); 
    for L,f in((w,lambda t:(t-w/2,-d/2-q)),(d,lambda t:(w/2+q,t-d/2)),(w,lambda t:(w/2-t,d/2+q)),(d,lambda t:(-w/2-q,d/2-t))):
        if t<L: return f(t)
        t-=L
    k=int(t//(math.pi*q/2))%4; a=(t%(math.pi*q/2))/q; sx,sz=((1,-1),(1,1),(-1,1),(-1,-1))[k]; return sx*(w/2+q*math.cos(a)),sz*(d/2+q*math.sin(a))
def busy(m):
    """everything that stands on the ground, as turned rectangles"""
    L=[]
    for p in m.P:
        if p['s'] in('box','cyl','hcyl','ramp','ball'): L.append((p['x'],p['z'],p['w']/2,p['d']/2,math.radians(p['r']),p['y'],p['y']+p['h']))
        elif p['s']=='mod': L.append((p['x'],p['z'],4,4,0,p['y'],p['y']+4))
    return np.array(L,float)
GR=[None]
def ground(L,x,z,room):
    """height of the ground here, None if something stands on it or the edge is near"""
    dx,dz=x-L[:,0],z-L[:,1]; c,s=np.cos(L[:,4]),np.sin(L[:,4]); u,v=dx*c-dz*s,dx*s+dz*c; near=(np.abs(u)<L[:,2]+room)&(np.abs(v)<L[:,3]+room); on=(np.abs(u)<L[:,2]-room)&(np.abs(v)<L[:,3]-room); t=L[near]; g=L[on]
    if GR[0] is not None:
        y=float(GR[0].at(x,z))
        if y==y and (not len(g) or g[:,6].max()<=y+.3): return None if len(t) and ((t[:,6]>y+.3)&(t[:,5]<y+3)).any() or abs(GR[0].at(x+3,z)-GR[0].at(x-3,z))+abs(GR[0].at(x,z+3)-GR[0].at(x,z-3))>4 else y-.05
    if not len(g): return None
    top=g[:,6].max(); return top if t[:,6].max()<=top+.05 else None
COL=['#e9ddc2','#d9c3a0','#c9d2cf','#e2d2bd','#cfd8df','#d8b79a','#eee8da','#b9c4b0']
def houses(m,r):
    o=[]; W,D=m.size; SZ={'HouseCottage':(27,20),'HouseVilla':(30,21),'HouseRow':(49,20),'HouseFlats':(43,24),'HouseChurch':(26,52),'HouseWorks':(56,34)}
    def side(q,face,kinds,gap,skip):
        for L,ox,oz,ux,uz,nx,nz in((W+1.2*q,0,-D/2-q,1,0,0,-1),(W+1.2*q,0,D/2+q,1,0,0,1),(D,W/2+q,0,0,1,1,0),(D,-W/2-q,0,0,1,-1,0)):
            t=-L/2+r.uniform(0,8)
            while t<L/2:
                k=kinds[r.integers(len(kinds))]; w,d=SZ[k]
                if t+w>L/2: break
                c=t+w/2; t+=w+r.uniform(*gap)
                if r.random()<skip: continue
                x,z=ox+ux*c,oz+uz*c; f=face; a=math.degrees(math.atan2(nx*f,nz*f)); y=min(height(m.name,x+i,z+j) for i in(-9,0,9) for j in(-9,0,9))+.9; o.append(mod(k,x,z,a,y,COL[r.integers(len(COL))]))
    side(37,1,['HouseCottage','HouseVilla','HouseRow','HouseVilla'],(7,16),.12); side(88,-1,['HouseRow','HouseVilla','HouseCottage','HouseFlats'],(8,18),.15); side(138,1,['HouseFlats','HouseRow','HouseWorks'],(24,60),.35)
    o.append(mod('HouseChurch',150,-D/2-150,0,height(m.name,150,-D/2-150)+.6)); return o
def more(m):
    r=np.random.default_rng(len(m.name)*7+3); o=[]; n=m.name; L=busy(m); W,D=m.size; GR[0]=getattr(m,'G',None)
    def scatter(count,make,room,q=None,keep=None):
        k=0
        for _ in range(count*14):
            if k>=count: break
            x,z=r.uniform(-W/2+3,W/2-3),r.uniform(-D/2+3,D/2-3)
            if keep and not keep(x,z): continue
            y=ground(L,x,z,room)
            if y is None or y<-6: continue
            o.append(make(x,z,y,r.uniform(0,360))); k+=1
    def hills(count,q0,q1,make,slope=.75,room=9):
        P=[]; k=0
        for _ in range(count*20):
            if k>=count: break
            x,z=rim(m,r,r.uniform(q0**.5,q1**.5)**2)
            if steep(n,x,z)>slope or any((x-a)**2+(z-b)**2<room*room for a,b in P): continue
            y=height(n,x,z)
            if y<-8: continue
            P.append((x,z)); o.append(make(x,z,y-.8,r.uniform(0,360))); k+=1
    big=lambda name,a,b:(lambda x,z,y,t:(lambda s:mod(name,x,z,t,y,sx=s,sy=s,sz=s))(float(r.uniform(a,b))))
    if n=='Rail Yard':
        o+=houses(m,r); H_=[(p['x'],p['z']) for p in o if p['s']=='mod']; T=[]
        for _ in range(900):
            if len(T)>=62: break
            q=r.choice([r.uniform(12,24),r.uniform(49,51),r.uniform(74,76),r.uniform(104,122),r.uniform(160,230)]); x,z=rim(m,r,q)
            if any((x-a)**2+(z-b)**2<(27 if q>52 or q<48 else 14)**2 for a,b in H_) and not(48<q<77) or any((x-a)**2+(z-b)**2<196 for a,b in T): continue
            T.append((x,z)); o.append(tree('Broad' if r.random()<.75 else 'Fir',x,z,float(r.uniform(15,26)),height(n,x,z)-.6,float(r.uniform(0,360))))
        edge=lambda x,z:abs(x)>W/2-14 or abs(z)>D/2-12
        scatter(46,lambda x,z,y,t:tree('Tuft',x,z,float(r.uniform(1.2,2.2)),y,t),.8,keep=edge); scatter(10,big('Pebblesgrey',.7,1.2),1.6,keep=edge)
    if n=='Hydro Dam':
        hills(80,14,230,lambda x,z,y,t:tree('Fir' if r.random()<.8 else 'Broad',x,z,float(r.uniform(22,40)),y,t),.9,11); hills(14,8,150,big('Rock0grey',1.3,3),1.1,16)
        green=lambda x,z:z>20 or abs(x)>160
        scatter(70,lambda x,z,y,t:tree('Tuft',x,z,float(r.uniform(1.3,2.4)),y,t),.8,keep=green); scatter(40,lambda x,z,y,t:tree(('Flower1','Flower2','Flower4')[int(t)%3],x,z,float(r.uniform(1.4,2.2)),y,t),.8,keep=green); scatter(18,big('Pebblesgrey',.7,1.4),1.8,keep=green)
    if n=='Airport': hills(56,46,260,lambda x,z,y,t:tree('Broad' if r.random()<.6 else 'Fir',x,z,float(r.uniform(20,34)),y,t),.6,13)
    if n=='Rocket Base':
        hills(18,10,150,big('Rock0sand',1.2,3.4),.7,26); hills(22,8,170,big('Cactus',.7,1.25),.6,16); hills(44,6,160,big('DryBush',.9,1.8),.6,8)
        scatter(26,big('Pebblessand',.7,1.5),2,keep=lambda x,z:abs(x)>70 or abs(z)>70); scatter(26,big('DryBush',.6,1.1),1.8,keep=lambda x,z:abs(x)>90 or abs(z)>100)
    if n=='Frost Valley':
        hills(64,12,210,big('SnowFir',.95,1.7),.8,12); hills(12,10,160,big('Rock0snow',1.3,2.8),1,18); scatter(22,big('Pebblessnow',.7,1.3),1.8)
    return o
