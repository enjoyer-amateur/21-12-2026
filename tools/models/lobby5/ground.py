"""Floor of THE ARCHIVE: polished tiles, glowing lines, edges with balustrades and arcades. Writes Floor parts and the list of rails."""
from ax import *; from layout import *; import shapely, shapely.ops as so
from shapely.geometry import MultiPolygon
DK=deck()
DEAD=[]; DRNG=np.random.default_rng(5) # lines without light
LX=[] # glowing lines: points, width, colour, closed
W_,V_,P_='#efe6ff','#9a55ff','#c79bff'
def cir(cx,cz,r,w,c,a0=0,a1=360,n=None):
    n=n or max(24,int(r*1.3*(a1-a0)/360)+4); t=np.radians(np.linspace(a0,a1,n+1)); full=a1-a0>=360; t=t[:-1] if full else t; LX.append((np.c_[cx+r*np.sin(t),cz-r*np.cos(t)],w,c,full)); DEAD.append(DRNG.random()<.22 and r<50)
def ln(P,w,c,closed=False): LX.append((np.array(P,float),w,c,closed)); DEAD.append(DRNG.random()<.34)
STARS=[] # x,z,r,turn,colour,kind
def lines():
    # round the platform
    cir(0,0,34.6,.34,V_); cir(0,0,46,.3,V_); cir(0,0,47.4,.12,P_); cir(0,0,57.5,.4,W_); cir(0,0,63.2,.16,V_)
    for i in range(24):
        a=i*15+7.5; k=i%3==0; ln([ring(a,35.4 if k else 48),ring(a,45.4 if k else 56.6)],.16,V_)
    for i in range(8):
        a=i*45+22.5; x,z=ring(a,52); cir(x,z,3.6,.14,P_,n=22); STARS.append((x,z,3.1,a,P_,0))
    for i in range(12): a0=i*30+4; cir(0,0,52,.12,V_,a0,a0+9,8)
    # ways to the buildings
    for n,a in ANG.items():
        h=7.4 if n=='Range' else 5.4
        for s in(-1,1):
            d=np.radians(a); u=np.array([math.cos(d),math.sin(d)])*s*h; ln([np.array(ring(a,66))+u,np.array(ring(a,99.5))+u],.3,W_ if n!='Range' else '#ffb0bb')
        ln([ring(a,70),ring(a,79)],.22,V_ if n!='Range' else '#ff4a62'); ln([ring(a,86),ring(a,95)],.22,V_ if n!='Range' else '#ff4a62'); x,z=ring(a,82.5); STARS.append((x,z,2.2,a,W_,1))
    for r,w,c in((101.2,.28,W_),(114.6,.2,V_)): cir(0,0,r,w,c,-PEND+3,PEND-3,110)
    COL=dict(Armory='#4f8cff',Lab='#ff9a2a',Studio='#b06bff',Ranks='#ffc04a',Daily='#d970ff',Bank='#35e08c',Range='#ff3a55')
    for n,c in COL.items(): # colour of the house in front of its door
        x,z=loc(n,0,16.6); ln([loc(n,-17,17.6),loc(n,17,17.6)],.36,c); [ln([loc(n,s*17,17.6),loc(n,s*20,14.8)],.36,c) for s in(-1,1)]
    # bridge
    for s in(-1,1): ln([(s*9.6,65),(s*9.6,161)],.42,W_); ln([(s*11.2,65),(s*11.2,104)],.12,V_)
    for z in range(70,160,14):
        if abs(z-140)>6: ln([(0,z),(0,z+7.4)],.3,W_)
    STARS.append((0,95,4.2,0,W_,1)); 
    for i in range(5): x=(i-2)*4.6; cir(x,146.4,1.95,.09,W_,n=26); STARS.append((x,146.4,1.5,0,W_,10+i))
    # arrival
    x,z,r=TERR; cir(x,z,r-5.6,.32,W_); cir(x,z,r-8,.12,V_); cir(x,z,8,.2,V_); STARS.append((x,z,7.2,0,W_,0))
    for i in range(8): a=i*45+22.5; d=np.array(ring(a,1)); ln([np.array([x,z])+d*9,np.array([x,z])+d*16.6],.14,V_)
    # front places
    for (x,z),q in((AUR,0),(OFF,1)):
        cir(x,z,PLR-3.6,.34,W_); cir(x,z,PLR-5.2,.12,V_); cir(x,z,15.2 if q==0 else 12,.26,V_); cir(x,z,13.4 if q==0 else 9.6,.1,P_)
        if q==0:
            for i in range(8): d=np.array(ring(i*45,1)); ln([np.array([x,z])+d*15.2,np.array([x,z])+d*17.4],.2,V_)
        else: STARS.append((x,z,9,0,W_,0))
    for x,z in BAYS: cir(x,z,6.7,.24,V_)
lines()
def starpoly(k,r):
    if k==0: return [star4(r,.12,.5)]
    if k==1: return [star4(r,.16,.38)]
    if k==10: return [star4(r,.2,.45,4)]
    if k==11: a=np.radians(np.linspace(50,310,22)); o=[(r*.95*math.cos(t),r*.95*math.sin(t)) for t in a]; b=np.radians(np.linspace(292,68,18)); return [o+[(r*.42+r*.78*math.cos(t),r*.78*math.sin(t)) for t in b]]
    if k==12: return [star4(r*1.15,.09,.5)]
    if k==13: # lotus
        P=[]
        for a in(-58,-30,0,30,58): q=Rz(a)[:2,:2]; h=r*(1.35-abs(a)/110); P.append([tuple(q@np.array(p)+[0,-r*.55]) for p in((0,0),(r*.26,h*.45),(0,h),(-r*.26,h*.45))])
        return P
    if k==14: # target
        P=[star4(r*1.1,.1,.3)]; return P
def tri_poly(poly):
    out=[]
    for g in(poly.geoms if hasattr(poly,'geoms') else [poly]):
        if g.geom_type!='Polygon' or g.area<1e-4: continue
        for t in shapely.constrained_delaunay_triangles(g).geoms: out.append(np.array(t.exterior.coords)[:3])
    return out
def up(T): # triangles x,z looking up
    T=np.asarray(T,float); a=(T[:,1,0]-T[:,0,0])*(T[:,2,1]-T[:,0,1])-(T[:,1,1]-T[:,0,1])*(T[:,2,0]-T[:,0,0]); T[a>0]=T[a>0][:,::-1]; return T
def glowmesh():
    T=[];C=[];Yh=[]
    for (P,w,c,cl),dead in zip(LX,DEAD):
        c0=H(c); c=None; n=len(P); br=np.interp(np.arange(n),np.linspace(0,n-1,max(2,n//5+2)),np.clip(DRNG.uniform(.25,1.15,max(2,n//5+2)),.12,1)) if n>8 else np.full(n,DRNG.uniform(.6,1)); br=np.full(n,.1) if dead else br; e=np.roll(P,-1,0)-P
        if not cl: e[-1]=e[-2]
        e/=np.linalg.norm(e,axis=1,keepdims=True); no=np.c_[-e[:,1],e[:,0]]; pr=np.roll(no,1,0)
        if not cl: pr[0]=no[0]
        m=no+pr; m/=np.linalg.norm(m,axis=1,keepdims=True); m/=np.maximum((m*no).sum(1,keepdims=True),.4); a,b=P+m*w/2,P-m*w/2
        for i in range(n if cl else n-1): j=(i+1)%n; T+=[[a[i],b[i],b[j]],[a[i],b[j],a[j]]]; C+=[c0*br[i]]*2; Yh+=[.2 if w>.25 else .16]*2
    for x,z,r,t,c,k in STARS:
        for q in starpoly(k,r):
            R=Rz(t)[:2,:2]; Q=Polygon([tuple(R@np.array([u,-v])+[x,z]) for u,v in q]).buffer(0)
            for g in tri_poly(Q): T.append(g); C.append(H(c)); Yh.append(.24)
    T=up(np.array(T)); global GY; GY=np.array(Yh); return T,np.array(C)
def tiles():
    """list of (polygon, middle)"""
    done=[]; out=[]
    def take(shape): 
        s=shape.intersection(DK).difference(so.unary_union(done)) if done else shape.intersection(DK); done.append(shape); return s
    def polar(shape,cx,cz,r0,r1,band,arc,a0=0,a1=360,first=0):
        s=take(shape); r=r0; k=first
        while r<r1-.01:
            q=min(r+band,r1); n=max(6,round((r+q)/2*math.radians(a1-a0)/arc)); st=(a1-a0)/n; off=st/2 if k%2 and a1-a0>=360 else 0
            for i in range(n):
                b0,b1=a0+off+i*st,a0+off+(i+1)*st; t=np.linspace(b0,b1,3 if q>12 else 4); f=lambda R,a:(cx+math.sin(math.radians(a))*R,cz-math.cos(math.radians(a))*R); P=Polygon([f(q,a) for a in t]+[f(r,a) for a in t[::-1]]); clip(P,s,[(f(r,a),f(q,a)) for a in(t[len(t)//2],)] ,f((r+q)/2,(b0+b1)/2))
            r=q; k+=1
    def clip(P,s,cuts,mid):
        g=P.buffer(-.13,join_style=2).intersection(s)
        if g.area>.25: out.append((g,mid,cuts))
    def grid(shape,cx,cz,turn,sx,sz,x0,x1,z0,z1,brick=True):
        s=take(shape); a=math.radians(turn); f=lambda u,v:(cx+u*math.cos(a)+v*math.sin(a),cz-u*math.sin(a)+v*math.cos(a)); nz=round((z1-z0)/sz); nx=round((x1-x0)/sx)
        for j in range(nz):
            for i in range(-1 if brick and j%2 else 0,nx):
                u0=x0+(x1-x0)*(i+(.5 if brick and j%2 else 0))/nx; u1=u0+(x1-x0)/nx; v0=z0+(z1-z0)*j/nz; v1=v0+(z1-z0)/nz; P=Polygon([f(u0,v0),f(u1,v0),f(u1,v1),f(u0,v1)]); m=(u0+u1)/2; clip(P,s,[(f(m,v0),f(m,v1))],f(m,(v0+v1)/2))
    polar(circ(0,0,PLAZA,32),0,0,24,PLAZA,7,8); polar(circ(*AUR,PLR),*AUR,2,PLR,6.4,7.6); polar(circ(*OFF,PLR),*OFF,2,PLR,6.4,7.6); polar(circ(*TERR),TERR[0],TERR[1],2,TERR[2],6,7)
    grid(box(-BRW,PLAZA-4,BRW,TERR[1]),0,0,0,6.5,7,-BRW,BRW,60,184)
    polar(sector(*PROM,-PEND,PEND),0,0,PROM[0],PROM[1],6,8,-PEND,PEND)
    for n,a in ANG.items():
        t=yaw(n); w=43 if n=='Range' else 32.5; x,z=ring(a,R_SEC); b=-24 if n=='Range' else -28; grid(Polygon([loc(n,u,v) for u,v in((-w,20),(w,20),(w,b),(-w,b))]),x,z,t,8,8,-w,w,b,20); h=9 if n=='Range' else 7; grid(rect(ring(a,PLAZA-3),ring(a,PROM[0]+3),2*h),x,z,t,7,7,-h,h,20,64)
    for x,z in BAYS: grid(circ(x,z,12),x,z,0,7,7,-12,12,-12,12)
    grid(box(-160,-160,160,220),0,0,0,7,7,-140,140,-140,210); return out
SPILL=[(*loc(n,0,15),c,24) for n,c in(('Armory','#3f7dff'),('Lab','#ff8f1f'),('Studio','#a45cff'),('Range','#ff2f4a'),('Ranks','#ffb33a'),('Daily','#c45cff'),('Bank','#2fe08a'))]+[(*loc(n,0,-6),c,26) for n,c in(('Armory','#3f7dff'),('Lab','#ff8f1f'),('Studio','#a45cff'),('Range','#ff2f4a'),('Ranks','#ffb33a'),('Daily','#c45cff'))]+[(*AUR,'#a45cff',26)]
def build():
    G,GC=glowmesh(); rng=np.random.default_rng(2); T=[];C=[]
    base=H('#454159')
    for g,mid,cuts in tiles():
        if rng.random()<.045 and math.hypot(*mid)>36: continue # a hole in the floor, the dark stone under it shows
        k=rng.uniform(.74,1.1); tint=base*k*np.array([1,1,1+rng.uniform(-.02,.05)])
        pieces=[g]
        for a,b in cuts:
            l=LineString([a,b]); l=affinity.scale(l,1.2,1.2)
            try: pieces=[q for p in pieces for q in so.split(p,l).geoms] if g.geom_type=='Polygon' else pieces
            except Exception: pass
        for q in pieces:
            for t in tri_poly(q): T.append(t); C.append([tint]*3)
    T=up(np.array(T)); C=np.array(C)
    # soft shine of the lines on the polished floor
    P=T.reshape(-1,2); m=G.mean(1); from scipy.spatial import cKDTree
    S=[];SC=[]
    for t,c in zip(G,GC):
        L=max(np.linalg.norm(t[0]-t[1]),np.linalg.norm(t[1]-t[2]),np.linalg.norm(t[2]-t[0])); n=max(1,int(L/1.5)); ab=t[np.argmax([np.linalg.norm(t[1]-t[2]),np.linalg.norm(t[2]-t[0]),np.linalg.norm(t[0]-t[1])])]; a,b=[q for q in t if not np.allclose(q,ab)][:2] if len([q for q in t if not np.allclose(q,ab)])>=2 else (t[0],t[1])
        for u in np.linspace(0,1,n+1): S.append(a+(b-a)*u); SC.append(c)
    d,i=cKDTree(np.array(S)).query(P,k=3); w=np.exp(-d/1.9)*.12; add=(np.array(SC)[i]*w[:,:,None]).sum(1); Cc=C.reshape(-1,3)+add
    for x,z,c,r in SPILL: q=np.clip(1-np.hypot(P[:,0]-x,P[:,1]-z)/r,0,1)**2; Cc+=q[:,None]*H(c)*.2
    C=np.clip(Cc,0,1).reshape(-1,3,3)
    B=up(np.array([t for t in tri_poly(DK)])); 
    return T,C,B,G,GC
def weld(T,C,y):
    P=np.c_[T.reshape(-1,2)[:,0],np.full(len(T)*3,y) if np.ndim(y)==0 else np.repeat(y,3),T.reshape(-1,2)[:,1]]; C=np.broadcast_to(np.asarray(C),(len(T),3,3)).reshape(-1,3) if np.ndim(C)==3 else np.repeat(C,3,0); key=np.c_[np.round(P*200),np.round(C*160)].astype(np.int64); _,a,b=np.unique(key,axis=0,return_index=True,return_inverse=True); F=b.reshape(-1,3); return P[a],np.tile([0.,1,0],(len(a),1)),F,C[a]
def rails(step=10.0,skip=()):
    """pieces along every edge: x,z,turn,stretch, open(False: behind a house, no balustrade)"""
    out=[]
    for r in [DK.exterior]+list(DK.interiors):
        P=np.array(r.coords)[:-1]; inner=r is not DK.exterior
        # corners
        e=np.roll(P,-1,0)-P; L=np.linalg.norm(e,axis=1); k=L>.02; P=P[k]; e=np.roll(P,-1,0)-P; L=np.linalg.norm(e,axis=1); an=np.degrees(np.arctan2(e[:,1],e[:,0])); tu=(an-np.roll(an,1)+180)%360-180; cor=np.flatnonzero(abs(tu)>24)
        if len(cor)==0: cor=np.array([0])
        for i,c in enumerate(cor):
            d=cor[(i+1)%len(cor)]; idx=[c]; j=c
            while True:
                j=(j+1)%len(P); idx.append(j)
                if j==d: break
            Q=P[idx]; l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(Q,axis=0),axis=1))]; tot=l[-1]
            if tot<.5: continue
            n=max(1,round(tot/step)); s=np.linspace(0,tot,n+1); X=np.c_[np.interp(s,l,Q[:,0]),np.interp(s,l,Q[:,1])]
            for a,b in zip(X[:-1],X[1:]):
                m=(a+b)/2; v=b-a; w=np.linalg.norm(v); no=np.array([-v[1],v[0]])/w # outside: away from the deck
                if DK.contains(Point(*(m+no*.6))): no=-no
                back=False
                for h in ANG:
                    c0=np.array(loc(h,0,0)); fx=np.array(loc(h,1,0))-c0; fz=np.array(loc(h,0,1))-c0; u=(m-c0)@fx; q=(m-c0)@fz; w_=43 if h=='Range' else 32.5; b_=-24 if h=='Range' else -28
                    if q<b_+.7 or (abs(u)>w_-.7 and q<5 and abs(u)<w_+.7): back=True if (abs(u)<w_+1 and q>b_-1) else back
                out.append((float(m[0]),float(m[1]),math.degrees(math.atan2(no[0],no[1])),float(w/step),not back))
    return out
if __name__=='__main__':
    T,C,B,G,GC=build(); print('tiles',len(T),'base',len(B),'glow',len(G)); m=T.mean(1); D={}
    # three pieces (less than 20000 triangles each): front, left+middle, right
    cut=[("",m[:,1]>-1e9)]
    for n,k in cut: D['Floor'+n]=weld(T[k],C[k],0.)
    D['Base']=weld(B,np.repeat(H('#1a1826')[None],len(B),0),-.16); D['Glow']=weld(G,GC,GY)
    R=rails(); pickle.dump((D,R),open('/root/ax/out/ground.pkl','wb')); print({k:(len(v[0]),len(v[2])) for k,v in D.items()},'rails',len(R),sum(r[4] for r in R))
