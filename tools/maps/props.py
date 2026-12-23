"""All map models. REG[name] = function that builds it. mod(...) puts one into a map, hull(...) = invisible collision under it."""
from ml import *; from pal import BASE
import kit as K, math
REG={}; DARK='#363d49'; MET='#8b97a5'; LGT='#e9edf2'; YEL='#efb92e'; WOOD='#a8743f'; RUST='#9a5533'; GLS='#24405a'; CON='#b4b9bf'
def col(c): return BASE.get(c,c)
def shade(c,f): return np.clip(H(col(c) if isinstance(c,str) else c)*f,0,1)
def mod(n,x=0,z=0,r=0,y=0,c='white',sx=1,sy=1,sz=1): return dict(s='mod',m=n,x=x,y=y,z=z,r=r,c=c,sx=sx,sy=sy,sz=sz)
def light(x,y,z,c='#ffd9a0',rng=26,b=1.4,k=0,r=0): return dict(s='light',x=x,y=y,z=z,r=r,c=c,rng=rng,b=b,k=k)      # k 0 all round, 1 lamp that shines down
def tree(kind,x,z,h,y=0,r=0): return dict(s='tree',k=kind,x=x,y=y,z=z,h=h,r=r)
def sign(t,x,y,z,r,w,h,c='#ffffff',bg='#1d5fbf',flat=False): return dict(s='sign',t=t,x=x,y=y,z=z,r=r,w=w,h=h,c=c,bg=bg,flat=flat)
def hull(*L):
    o=[]
    for l in L:
        for p in (l if isinstance(l,list) else [l]):
            if isinstance(p,list): o+=hull(p)
            else:
                if p['s'] not in('mod','light','tree','sign','fx','ladder'): p=dict(p,hull=True)
                o.append(p)
    return o
def reg(n,f):
    if n not in REG: REG[n]=f
    return n
# --- vehicles from Sculta ------------------------------------------------------------------------
for n,(f,q) in dict(Wagon=('maps_test','Wagon'),Loco=('maps_b','Loco'),Tanker=('maps_b','Tanker'),Container=('maps_a','Container'),OpenBox=('maps_a','OpenBox'),Hopper=('maps_c','Hopper'),Flat=('maps_c','Flat'),Truck=('maps_c','Truck'),Fueler=('maps_c','Fueler')).items():
    REG[n]=lambda f=f,q=q:M().load(f+'.glb',q)
REG['Plane']=lambda:M().load('maps_plane.glb','Plane',only=('Light','Paint','Wing','Engine','Fan','Seat','Floor','Gear')).load('maps_jet.glb','Plane')
REG['Heli']=lambda:M().load('maps_heli.glb','Heli',only=('Paint','Stripe','Dark')).load('maps_jet.glb','Heli')
REG['Jet']=lambda:M().load('maps_jet.glb','Jet',(0,0,-90))
# --- small helpers -------------------------------------------------------------------------------
def rail(m,a,b,y,h=3,c=YEL,step=7):
    """round handrail with posts from a to b (x,z)"""
    L_=math.dist(a,b); n=max(1,round(L_/step)); f=lambda t:(a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t)
    for q in(h,h*.52): m.tube([(a[0],y+q,a[1]),(b[0],y+q,b[1])],.16 if q==h else .11,c,8)
    for i in range(n+1): x,z=f(i/n); m.cyl(x,y,z,.13,h,c,8,b=.02)
def bolts(m,pts,r,h,c=MET,n=6):
    for p in pts: m.cyl(*p,r,h,c,n,b=.02)
def panel(m,x,y,z,w,h,t,c,r=0,pitch=2.2,dep=.16,T=None):
    """ribbed sheet wall, both sides. x,z middle, y bottom, along local x"""
    n=max(1,round(w/pitch)); T=Ry(r); X=[];Z=[]
    for i in range(n):
        a=-w/2+w*i/n; q=w/n
        for f,d in((.0,0),(.3,0),(.38,1),(.92,1),(1,0)): X.append(a+q*f); Z.append(d)
    X=np.array(X); Z=np.array(Z); at=(x,y,z)
    for s in(-1,1):
        zz=s*(t/2-dep+Z*dep); V=[];N=[];F=[]
        for i in range(len(X)-1):
            if X[i+1]-X[i]<1e-6: continue
            d=np.array([X[i+1]-X[i],zz[i+1]-zz[i]]); nn=np.array([-d[1],0,d[0]])*s; nn/=np.linalg.norm(nn); k=len(V); V+=[(X[i],0,zz[i]),(X[i+1],0,zz[i+1]),(X[i+1],h,zz[i+1]),(X[i],h,zz[i])]; N+=[nn]*4; F+=[(k,k+1,k+2),(k,k+2,k+3)]
        m.add(V,N,F,H(col(c)),'R',T,at)
    for e in(-1,1): m.box(*(np.array([e*(w/2-.06),0,0])@T.T+at),.14,h,t,shade(c,.9),.04,T)
    m.box(x,y+h-.18,z,w,.2,t+.06,shade(c,.86),.05,T); return m
def flange(m,x,y,z,r,ax,c): m.cyl(x,y,z,r*1.22,.35,c,18,ax,b=.05)
# --- buildings --------------------------------------------------------------------------------------
STY=dict(brick='mat',concrete='mat',concrete2='mat',glassw='glass')
def hall_mesh(w,d,h,sides,c,roof,dw,t,parts):
    m=M(); sty=STY.get(c,'rib'); tr=dict(rib='#f1f3f5' if c in('cargo','cargo2','metal','yellow') else '#54606e',mat='#e6e2da' if c=='brick' else '#7d868f',glass='#f4f6f8')[sty]; dk='#3b434e'
    for q in parts:
        if q.get('roof'): continue
        a=q['r']; W,Hh,D=q['w'],q['h'],q['d']; T=Ry(a); at=(q['x'],q['y'],q['z'])
        if sty=='rib':
            if Hh>2.2 and W>1.6: panel(m,*at,W,Hh,D,c,a)
            elif W<1.9: m.box(*at,W,Hh,D+.12,tr,.1,T)
            else: m.box(*at,W,Hh,D,col(c),.1,T)
        elif sty=='glass':
            if Hh>2.2 and W>1.6:
                m.box(*at,W,Hh,D*.45,'#4d86a6',.05,T); n=max(1,round(W/5)); k=max(1,round(Hh/4))
                for i in range(n+1): m.box(*(np.array([-W/2+.2+(W-.4)*i/n,0,0])@T.T+at),.4,Hh,D,tr,.08,T)
                for i in range(k+1): m.box(*(np.array([0,min(i*Hh/k,Hh-.4),0])@T.T+at),W,.4,D,tr,.08,T)
            else: m.box(*at,W,Hh,D,tr,.08,T)
    for i,(k,(px,pz,ln,rr)) in enumerate(zip(sides,((0,-d/2+t/2,w,0),(w/2-t/2,0,d-2*t,270),(0,d/2-t/2,w,180),(-w/2+t/2,0,d-2*t,90)))):
        T=Ry(rr if i!=1 else -90); T=Ry({0:0,1:-90,2:180,3:90}[i]); P=lambda x,y,z:tuple(np.array([x,y,z],float)@T.T+(px,0,pz)) # local -z = outside
        B=lambda x,y,z,W,Hh,D,c_,b=.1,zone='R':m.box(*P(x,y,z),W,Hh,D,c_,b,T,zone)
        B(0,0,-t/2-.1,ln,.9,.35,shade(tr,.72) if sty!='glass' else '#9aa4ae') if k not in 'OD' else [B(s*(ln/2-(ln-dw)/4),0,-t/2-.1,(ln-dw)/2,.9,.35,shade(tr,.72)) for s in(-1,1)] if k=='D' else None
        B(0,h-.9,-t/2-.12,ln+.2,.7,.3,tr)
        if k=='D':
            for s in(-1,1): B(s*(dw/2+.3),0,0,.7,10,t+.5,tr,.12)
            B(0,min(10,h-1.3),0,dw+1.3,.8,t+.5,tr,.12); B(0,min(11.2,h-1),-t/2-.9,3.2,.3,1.6,dk); B(0,min(10.95,h-1.2),-t/2-.9,2.6,.28,1.1,'#ffe9b8',.08,'G')
        if k=='O': B(0,h-2.5,0,ln-1.6,.55,t+.6,YEL,.1); [B(s*(ln/2-1),0,0,2.1,3.2,t+.3,YEL,.15) for s in(-1,1)]; B(0,h-1.7,-t/2-.5,ln*.7,1.5,1.1,'#6e7986',.3)
        if k=='W': B(0,3.3,0,ln,.35,t+.6,tr,.1); B(0,7.75,0,ln,.35,t+.4,tr,.1)
        if k=='B': [B(s*1.5,3.0,0,.4,3.2,t+.4,tr,.1) for s in(-1,1)]; B(0,3.0,0,3.4,.4,t+.4,tr,.1); B(0,5.8,0,3.4,.4,t+.4,tr,.1)
        if k in 'XB' and ln>16:
            for s in(-1,1): x=s*(ln/2-3.2); m.tube([P(x,h-.6,-t/2-.35),P(x,1.1,-t/2-.35),P(x,.5,-t/2-.8)],.2,'#6e7986',8)
            B(ln*.22 if k=='B' else 0,h*.62,-t/2-.12,3.4,1.9,.3,'#6e7986',.06); [B((ln*.22 if k=='B' else 0),h*.62+.35+q*.42,-t/2-.24,2.9,.16,.2,dk,.03) for q in range(3)]
    for a in(-1,1):
        for b in(-1,1): m.box(a*(w/2-t/2),0,b*(d/2-t/2),t+.5,h,t+.5,tr,.18)
    if roof:
        rc={'roof':'#4d5a68','metal':'#6f7c89','concrete2':'#8d959d'}.get(roof,'#4d5a68'); m.box(0,h,0,w+2,1,d+2,rc,.2); [m.box(0,h+.82,s*(d/2+.75),w+2.1,.3,.6,tr,.1) for s in(-1,1)]; [m.box(s*(w/2+.75),h+.82,0,.6,.3,d+2.1,tr,.1) for s in(-1,1)]
        n=max(2,round(w/9)); [m.box(-w/2+w*(i+.5)/n,h+.95,0,.3,.12,d-.4,shade(rc,1.18),.04) for i in range(n)]
        for x in((-w*.25,w*.25) if w>24 else (0,)):
            m.box(x,h-.5,0,5,.3,1,'#fff0cc',.08,None,'G'); m.box(x,h-.3,0,5.4,.3,1.4,dk,.06)
    m.box(0,-.05,0,w-t,.22,d-t,{'brick':'#8b7c6c','white':'#a4adb6','glassw':'#c9ced3'}.get(c,'#7d8791'),.03); return m
_hall=K.hall
def hall(x,z,w,d,h,r=0,y=0,sides="DWDW",c="wall",roof="roof",dw=12,t=1.4):
    P=_hall(0,0,w,d,h,0,0,sides,c,roof,dw,t); n=reg(f'Hall{w}x{d}x{h}{sides}{c}{dw}{"" if roof else "n"}',lambda:hall_mesh(w,d,h,sides,c,roof,dw,t,P)); keep=STY.get(c)=='mat'
    L=[p if keep and not p.get('roof') else hull(p)[0] for p in P]+[mod(n)]+([light(s*w*.25,h-2,0,rng=min(34,w*.7),b=.9) for s in((-1,1) if w>24 else (0,))] if roof else [])
    return K.at(x,z,r,y,L)
# --- stairs, bridges ------------------------------------------------------------------------------------
def stair_mesh(w,d,h,c,plank):
    m=M(ground=False)
    if plank:
        L_=math.hypot(d,h); T=Rx(math.degrees(math.atan2(h,d))); n=max(4,round(L_/1.5)); cc=WOOD if c=='wood' else '#59626e' if c!='yellow' else YEL
        for i in range(n): p=np.array([0,-.16,-L_/2+L_*(i+.5)/n])@T.T; m.box(p[0],p[1]+h/2-.14,p[2],w-.3,.28,L_/n-.08,shade(cc,.92+.08*(i%2)),.06,T)
        for s in(-1,1): p=np.array([s*(w/2-.15),-.2,0])@T.T; m.box(p[0],p[1]+h/2-.35,p[2],.35,.7,L_,DARK,.08,T)
        return m
    n=max(3,round(h/.95))
    if c=='snowp':
        for i in range(n): z=d/2-d*(i+.5)/n; y=h*(i+1)/n; m.box(0,y-1.1,z,w,1.1,d/n+.1,shade('#8a5c38',.85+.1*(i%2)),.15); m.box(0,y-.12,z-.1,w-.6,.2,d/n-.3,'#eef4fa',.09)
        for s in(-1,1): m.bar((s*(w/2+.2),-.3,d/2),(s*(w/2+.2),h-.3,-d/2),.8,'#6d4629',h=1.4); [m.cyl(s*(w/2+.2),h*k/3-.2,d/2-d*k/3,.3,3.4,'#6d4629',8) for k in range(4)]; m.tube([(s*(w/2+.2),3,d/2),(s*(w/2+.2),h+3,-d/2)],.2,'#6d4629',8)
        return m
    for i in range(n): z=d/2-d*(i+.5)/n; e=.09 if i==n-1 else .03; m.box(0,h*(i+1)/n-.3-e,z,w-.5,.3,d/n+.1,'#a9b3bd',.06); m.box(0,h*(i+1)/n-.38-e,z+d/n/2+.03,w-.62,.44,.2,YEL,.04)
    for s in(-1,1):
        m.bar((s*(w/2-.2),-.1,d/2),(s*(w/2-.2),h-.4,-d/2),.4,'#4b5563',h=1.1); a=np.array([s*(w/2-.2),3,d/2-.4]); b=np.array([s*(w/2-.2),h+3,-d/2+.2]); m.tube([a-(0,2.8,0),a,b,b-(0,2.8,0)],.16,YEL,8); k=max(1,round(d/6))
        for i in range(1,k): q=a+(b-a)*i/k; m.cyl(q[0],q[1]-3,q[2],.12,3,YEL,8,b=.02)
    return m
def walk_mesh(w,L_,rail_=True,c='#7c8896'):
    m=M(ground=False); [m.box(s*(w/2-.3),-1.5,0,.6,1.5,L_,'#4b5563',.12) for s in(-1,1)]; n=max(2,round(L_/6))
    for i in range(n): m.box(0,-1.15,-L_/2+L_*(i+.5)/n,w-1,.7,.5,'#4b5563',.08)
    for i in range(int(L_/1.1)): m.box(0,-.32,-L_/2+.55+i*1.1,w-1.1,.32,.8,shade(c,.94+.09*(i%2)),.06)
    if rail_: [rail(m,(s*(w/2-.3),-L_/2+.3),(s*(w/2-.3),L_/2-.3),0) for s in(-1,1)]
    return m
_up=K.up
def up(x0,z0,y0,x1,z1,y1,w,c="path",rail=True):
    if y1<y0: return up(x1,z1,y1,x0,z0,y0,w,c,rail)
    P=_up(x0,z0,y0,x1,z1,y1,w,c,rail)
    if c=='path': return P
    L_=math.hypot(x1-x0,z1-z0); r=math.degrees(math.atan2(-(x1-x0),-(z1-z0))); at=((x0+x1)/2,(z0+z1)/2)
    if y1-y0<.01: n=reg(f'Walk{w:g}x{L_:.1f}{"r" if rail else ""}',lambda:walk_mesh(w,L_,rail)); return hull(P)+[mod(n,*at,r,y0)]
    h=y1-y0; n=reg(f'Stair{w:g}x{L_:.1f}x{h:g}{c[0]}',lambda:stair_mesh(w,L_,h,c,False)); return hull(P)+[mod(n,*at,r,y0)]
# --- masts, cranes, tanks, pipes --------------------------------------------------------------------------
def lattice(m,s0,s1,h,c,step,t,y0=0,cx=0,cz=0):
    n=max(1,round(h/step)); f=lambda i:(s0+(s1-s0)*i/n)/2
    for a in(-1,1):
        for b in(-1,1): m.bar((cx+a*s0/2,y0,cz+b*s0/2),(cx+a*s1/2,y0+h,cz+b*s1/2),t,c); m.box(cx+a*s0/2,y0,cz+b*s0/2,t*2,.5,t*2,'#59626e',.1)
    for i in range(n):
        p,q=f(i),f(i+1); y,Y=y0+h*i/n,y0+h*(i+1)/n
        for s in(-1,1):
            m.bar((cx-q,Y,cz+s*q),(cx+q,Y,cz+s*q),t*.6,c); m.bar((cx+s*q,Y,cz-q),(cx+s*q,Y,cz+q),t*.6,c)
            m.bar((cx-p*(1 if i%2 else -1),y,cz+s*p),(cx+q*(1 if i%2 else -1),Y,cz+s*q),t*.42,c); m.bar((cx+s*p,y,cz-p*(1 if i%2 else -1)),(cx+s*q,Y,cz+q*(1 if i%2 else -1)),t*.42,c)
_tl=K.tower_legs
def tower_legs(x,z,s,h,c="metal",y=0,step=14,t=1.8,top=None):
    n=reg(f'Mast{s}x{h}{c}',lambda:(lambda m:(lattice(m,s,s,h,col(c),step*.9,t*.85),m)[1])(M())); return hull(_tl(x,z,s,h,c,y,step,t))+[mod(n,x,z,0,y)]
def crane_mesh(h,boom):
    m=M(); lattice(m,5.4,5.4,h,YEL,6.5,.75); m.cyl(0,h-.6,0,3.6,1.1,DARK,20)
    y0=h+.5; L0,L1=-14,boom; n=round((L1-L0)/6); X=lambda i:L0+(L1-L0)*i/n
    for a in(-1.4,1.4): m.bar((L0,y0,a),(L1,y0,a),.5,YEL)
    m.bar((L0+4,y0+3,0),(L1-3,y0+3,0),.5,YEL)
    for i in range(n):
        for a in(-1.4,1.4): m.bar((X(i),y0,a),((X(i)+X(i+1))/2,y0+3,0),.24,YEL); m.bar(((X(i)+X(i+1))/2,y0+3,0),(X(i+1),y0,a),.24,YEL)
        m.bar((X(i),y0,-1.4),(X(i+1),y0,1.4),.22,YEL)
    m.bar((0,h,0),(0,h+11,0),1,YEL); [m.tube([(0,h+10.8,0),(q,y0+3,0)],.13,DARK,6) for q in(boom*.45,boom*.85,L0+4)]
    m.box(-10,h-3,0,6.6,5,5.6,'#4b5563',.4); [m.box(-13.4,h-2.4+i*1.1,0,.2,.6,4.4,'#6e7986',.05) for i in range(4)]
    m.box(3.6,h-5,3,3.8,4.8,3.8,YEL,.4); m.box(4.2,h-3.4,3,3.3,2.6,3.9,GLS,.25); m.box(boom-6,h-.3,0,3.4,.9,3.4,DARK,.2)
    for a in(-.5,.5): m.tube([(boom-6+a,h,0),(boom-6+a,h*.55,0)],.08,'#2a2f38',6)
    m.box(boom-6,h*.55-1.6,0,2.4,2,1.4,YEL,.3); m.tube([(boom-6,h*.55-1.4,0),(boom-6,h*.55-2.6,0),(boom-5.2,h*.55-3.2,0),(boom-4.7,h*.55-2.5,0)],.22,DARK,8); return m
_cr=K.crane
def crane(x,z,h,boom,r=0,y=0,c="yellow"): n=reg(f'Crane{h}x{boom}',lambda:crane_mesh(h,boom)); return hull(_cr(x,z,h,boom,r,y,c))+[mod(n,x,z,r,y)]
def tank_mesh(d,h):
    r=d/2; m=M(); m.lathe([(0,0),(r+.5,0),(r+.5,.7),(r,.9),(r,h-.6),(r-.25,h-.1),(r*.55,h+r*.1),(0,h+r*.14)],'#ffffff',36,zone='P')
    for y in(h*.3,h*.62): m.lathe([(r-.1,y),(r+.18,y),(r+.18,y+.5),(r-.1,y+.5)],'#59626e',36)
    m.lathe([(r-.02,h*.72),(r+.05,h*.72),(r+.05,h*.72+1.3),(r-.02,h*.72+1.3)],'#d9502e',36)
    for q in range(20):
        if q in(4,5): continue # here the ladder arrives (local +z)
        a=q*18; b=a+18; pa=[(math.cos(math.radians(v))*(r-.3),h-.4+0,math.sin(math.radians(v))*(r-.3)) for v in(a,b)]; m.tube([(p[0],p[1]+3,p[2]) for p in pa],.12,YEL,6,cap=False); [m.tube([p,(p[0],p[1]+3,p[2])],.1,YEL,6,cap=False) for p in(pa if q==3 else pa[:1])]
    m.hcyl(r+1,1.4,0,.7,3,'#59626e',14); m.cyl(r+2,2.6,0,.18,1,'#d9502e',8); m.lathe([(.3,0),(.8,0),(.8,.16),(.3,.16)],'#d9502e',16,(r+2,3.6,0)); m.cyl(0,h+.1,0,1.4,r*.14+.9,'#59626e',16); return m
_tk=K.tank
def tank(x,z,d,h,c="light",y=0,face=0): n=reg(f'Tank{d}x{h}',lambda:tank_mesh(d,h)); return hull(_tk(x,z,d,h,c,y))+[mod(n,x,z,face,y,c),K.ladder_at(x,z,d,d,face,y,y+h,'S',0,.3)]
def pipes_mesh(L_,y,n):
    m=M(); C=(MET,YEL,RUST)
    for i in range(n):
        z=(i-(n-1)/2)*3; cc=C[i%3]; m.hcyl(0,y+1,z,1.08,L_,cc,16)
        for k in range(1,int(L_//11)+1): q=-L_/2+k*L_/(int(L_//11)+1); flange(m,q-.4,y+2.08,z,1.08,'x',shade(cc,.8)); flange(m,q+.1,y+2.08,z,1.08,'x',shade(cc,.8))
    k=max(2,int(L_//26)+1)
    for i in range(k):
        x=-L_/2+L_*(i+.5)/k; m.box(x,y,0,1.5,1,n*3+2,'#4b5563',.12)
        for s in(-1,1): m.box(x,0,s*(n*1.5+.6),1.5,y,1.5,'#4b5563',.15); m.box(x,0,s*(n*1.5+.6),2.4,.5,2.4,CON,.12); m.bar((x,y*.55,s*(n*1.5+.4)),(x,y,s*(n*.8)),.5,'#4b5563')
    if n>1: m.cyl(L_*.2,y+2.8,-(n-1)/2*3,.16,1.4,'#59626e',8); m.lathe([(.4,0),(1.1,0),(1.1,.2),(.4,.2)],'#d9502e',18,(L_*.2,y+4.1,-(n-1)/2*3))
    return m
_po=K.pipes_over
def pipes_over(x0,z0,x1,z1,y,n=3,c="metal"):
    L_=math.hypot(x1-x0,z1-z0); r=math.degrees(math.atan2(-(z1-z0),x1-x0)); q=reg(f'Pipes{L_:.0f}x{y}x{n}',lambda:pipes_mesh(L_,y,n)); return hull(_po(x0,z0,x1,z1,y,n,c))+[mod(q,(x0+x1)/2,(z0+z1)/2,r)]
# --- street things ------------------------------------------------------------------------------------------
def barrier_mesh():
    m=M(); m.ext([(-1.05,0),(1.05,0),(1.05,.7),(.5,1.5),(.36,3.4),(-.36,3.4),(-.5,1.5),(-1.05,.7)],6.6,'#c3c8cd','x',.12)
    for i in range(3): [m.ext([(-.7,-.42),(.1,-.42),(.7,.42),(-.1,.42)],.06,'#e0632f','z',.01,((i-1)*2.1,2.6,s*.462),T=Ry(0 if s>0 else 180)@Rx(-4.2)) for s in(-1,1)]
    return m
REG['Barrier']=barrier_mesh
_ba=K.barrier
def barrier(x,z,r=0,n=3,y=0): return hull(_ba(x,z,r,n,y))+K.at(x,z,r,y,[mod('Barrier',(i-(n-1)/2)*7,0,0) for i in range(n)])
def woodbox(m,x,y,z,w,h,d,r=0,c=WOOD):
    T=Ry(r); P=lambda a,b,e:tuple(np.array([a,b,e],float)@T.T+(x,y,z)); B=lambda a,b,e,W,Hh,D,cc,bv=.07:m.box(*P(a,b,e),W,Hh,D,cc,bv,T); f=.55; B(0,.12,0,w-.36,h-.24,d-.36,shade(c,.86))
    k=max(2,round(h/1.15))
    for i in range(1,k): [B(0,h*i/k-.03,s*(d/2-.18),w-.5,.06,.03,shade(c,.5),.01) for s in(-1,1)]; [B(s*(w/2-.18),h*i/k-.03,0,.03,.06,d-.5,shade(c,.5),.01) for s in(-1,1)]
    for a in(-1,1):
        for b in(-1,1): B(a*(w/2-f/2),0,b*(d/2-f/2),f,h,f,c); B(0,(h-f) if b>0 else 0,a*(d/2-f/2),w,f,f,shade(c,1.06)); B(a*(w/2-f/2),(h-f) if b>0 else 0,0,f,f,d,shade(c,1.06))
    ang=math.degrees(math.atan2(h-1,w-1)); l=math.hypot(h-1,w-1)
    for s in(-1,1): m.box(*P(0,h/2-f/2,s*(d/2-.12)),l-.3,f,.22,shade(c,1.02),.05,T@Rz(ang))
def crates_mesh(): m=M(); woodbox(m,-3,0,0,5.6,5.6,5.6); woodbox(m,3.2,0,.6,5,5,5,12,'#9c6b3b'); woodbox(m,-2.4,5.6,.2,4.4,4.4,4.4,8,'#b58049'); return m
REG['Crates']=crates_mesh
_c=K.crates
def crates(x,z,r=0,y=0): return hull(_c(x,z,r,y))+[mod('Crates',x,z,r,y)]
def lamp_mesh(h):
    m=M(); m.lathe([(0,0),(1,0),(1,.5),(.62,1),(.42,1.8),(.3,h-1),(.3,h)],'#3b434e',12); m.tube([(0,h-.4,0),(.5,h+.5,0),(1.8,h+.9,0),(4.4,h+.75,0)],.2,'#3b434e',8); m.box(4.7,h+.4,0,3,.45,1.5,'#3b434e',.16); m.box(4.7,h+.22,0,2.4,.22,1.1,'#fff0c4',.06,None,'G'); m.box(0,3,.55,.8,1.4,.4,'#59626e',.08); return m
_la=K.lamp
def lamp(x,z,h=22,r=0,y=0): n=reg(f'Lamp{h}',lambda:lamp_mesh(h)); return K.at(x,z,r,y,hull(_la(0,0,h))+[mod(n),light(4.7,h-.3,0,'#ffdca0',44,2.2,1)])
def fence_mesh(L_,h):
    m=M(ao=False); n=max(1,round(L_/10))
    for i in range(n+1): m.cyl(-L_/2+L_*i/n,0,0,.22,h+.4,'#59626e',8); m.lathe([(0,0),(.3,.0),(0,.4)],'#59626e',8,(-L_/2+L_*i/n,h+.4,0))
    for y in(.5,h): m.tube([(-L_/2,y,0),(L_/2,y,0)],.12,'#59626e',6)
    k=int(L_/1.6)
    for i in range(k):
        x=-L_/2+i*1.6; e=min(L_/2,x+h-.5); m.tube([(x,.5,0),(e,.5+e-x,0)],.045,'#8b97a5',3,cap=False); x=L_/2-i*1.6; e=max(-L_/2,x-h+.5); m.tube([(x,.5,0),(e,.5+x-e,0)],.045,'#8b97a5',3,cap=False)
    return m
_f=K.fence
def fence(x0,z0,x1,z1,y=0,h=8): L_=math.hypot(x1-x0,z1-z0); r=math.degrees(math.atan2(-(z1-z0),x1-x0)); n=reg(f'Fence{L_:.0f}x{h}',lambda:fence_mesh(L_,h)); return hull(_f(x0,z0,x1,z1,y,h))+[mod(n,(x0+x1)/2,(z0+z1)/2,r,y)]
ROCK={'grey':'#8d939b','sand':'#c79a68','snow':'#8b97a8'}; THEME=['grey']
def rock_mesh(k,th):
    m=M(); c=ROCK[th]; s='#f2f7fc' if th=='snow' else None
    if k==0: m.rock(0,0,0,13,9.4,9,c,3,2,snow=s); m.rock(3.4,0,3.6,10,5.8,9,c,8,2,snow=s); m.rock(-4.4,0,-1,8,7.6,12,c,5,2,snow=s); m.rock(6.4,0,-3,3.4,2,3,c,9,1,snow=s); m.rock(-6,0,6,2.6,1.6,3,c,11,1,snow=s)
    if k==1: # den: two walls, a back and a big flat stone on top
        m.rock(-5.6,0,0,6.4,7.4,9.4,c,21,2,snow=s); m.rock(5.6,0,0,6.4,6.8,9.4,c,24,2,snow=s); m.rock(0,0,-4,8.4,3.6,3.6,c,22,2,snow=s); m.rock(0,6,-.6,15,2.4,8,c,23,2,.15,.5,snow=s); m.rock(8,0,5,3,1.8,3,c,9,1,snow=s)
    return m
for th in ROCK:
    for k in(0,1): REG[f'Rock{k}{th}']=lambda k=k,th=th:rock_mesh(k,th)
_r=K.rock
def rock(x,z,s=1,r=0,y=0): return hull(_r(x,z,s,r,y))+[mod(f'Rock0{THEME[0]}',x,z,r,y,sx=s,sy=s,sz=s)]
def trees(x,z,h=20,y=0):
    if THEME[0]=='snow': return hull(K.cyl(x,z,2.4,h*.5,'trunk',y))+[mod('SnowFir',x,z,(x*37+z*11)%360,y,sx=h/20,sy=h/19,sz=h/20)]
    if THEME[0]=='sand': return hull(K.cyl(x,z,3,h*.5,'trunk',y))+[mod('Cactus',x,z,(x*37+z*11)%360,y,sx=h/22,sy=h/22,sz=h/22)]
    return hull(K.cyl(x,z,2.4,h*.5,'trunk',y))+[tree('Fir' if (x*3+z)%5>1.6 else 'Broad',x,z,h*1.25,y,(x*37+z*11)%360)]
def bush(x,z,y=0):
    if THEME[0]=='snow': return [mod('SnowBush',x-2.2,z,20,y),mod('SnowBush',x+2.4,z+1,140,y,sx=.9,sy=.92,sz=.9),mod('SnowBush',x,z-2.4,250,y,sx=1.05,sy=1.05,sz=1.05)]
    if THEME[0]=='sand': return [mod('DryBush',x-2.2,z,20,y,sx=1.5,sy=1.6,sz=1.5),mod('DryBush',x+2.4,z+1,140,y,sx=1.4,sy=1.4,sz=1.4),mod('DryBush',x,z-2.4,250,y,sx=1.7,sy=1.7,sz=1.7)]
    return [tree('Bush',x-2.4,z,7,y,20),tree('Bush',x+2.6,z+1,6.4,y,140),tree('Bush',x,z-2.6,7.4,y,250)]
# --- hiding things ----------------------------------------------------------------------------------------
def h_crate():
    m=M(); c=WOOD
    for s in(-1,1): woodbox_wall(m,s*3.6,0,0,.7,6.4,7,c)
    m.box(0,0,-3.2,6.6,2.4,.6,shade(c,.95),.06); m.box(0,5.2,-3.2,6.6,1.2,.6,shade(c,.95),.06)
    for i in range(5): m.box(0,6.4,-2.8+i*1.4,8,.55,1.32,shade(c,1+.05*(i%2)),.07)
    m.box(0,.1,0,6.6,.18,6.6,shade(c,.6),.03); return m
def woodbox_wall(m,x,y,z,w,h,d,c):
    k=round(h/1.28)
    for i in range(k): m.box(x,y+h*i/k+.02,z,w*.7,h/k-.05,d,shade(c,.9+.07*(i%2)),.06)
    for s in(-1,1): m.box(x,y,z+s*(d/2-.35),w+.12,h,.6,shade(c,1.08),.07)
def h_locker():
    m=M(); c='#5d7f9e'
    for s in(-1,1): m.box(s*2.8,0,0,.5,8,4.4,c,.08); m.box(s*3.0,.1,3.6,.3,7.7,2.7,shade(c,1.1),.08); [m.box(s*3.0,6.2+i*.35,3.6,.36,.14,1.7,shade(c,.55),.03) for i in range(4)]
    m.box(0,0,-2,5.2,4,.5,c,.06); m.box(0,5.6,-2,5.2,2.4,.5,c,.06); m.box(0,8,0,6.3,.5,4.6,shade(c,.85),.12); m.box(0,.02,0,5.2,.14,4,shade(c,.6),.04); m.tube([(-2.5,7.3,0),(2.5,7.3,0)],.1,LGT,8); return m
def h_tarp():
    m=M(); c=H('#3f8f74'); woodbox(m,-4.6,0,0,2.3,4,6.8); woodbox(m,4.6,0,0,2.3,4,6.8); m.box(0,0,-2.8,6.8,3,1.1,shade(WOOD,.8),.1)
    u=np.linspace(-1,1,31); v=np.linspace(-1,1,17); U,V=np.meshgrid(u,v); X=U*6.3; Z=V*4.0; Y=5.95+.42*np.cos(U*3.1)*np.cos(V*2.2)-.9*np.maximum(abs(U)-.86,0)*7*(1+.3*np.sin(Z*2.1))-.5*np.maximum(abs(V)-.88,0)*6+.09*np.sin(X*1.9+Z*1.3); C=c[None,None]*(1+.10*np.sin(X*1.9+Z*1.3)+.06*np.cos(U*3.1))[...,None]; m.sheet(np.stack([X,Y+.12,Z],-1),np.clip(C,0,1))
    for a in(-1,1):
        for b in(-1,1): m.tube([(a*5.8,5,b*3.7),(a*6.7,0,b*4.6)],.07,'#e8e2cf',6); m.cyl(a*5.3,0,b*3.6,.16,5.8,'#7d868f',8)
    return m
def h_pipes():
    m=M(); [m.box(s*5.4,0,0,1.4,7.6,6,'#4b5563',.18) for s in(-1,1)]
    for y,z,r,c in((0,-2.6,1.2,RUST),(5.4,-2.6,1.2,YEL),(7.6,-1.2,1,MET),(7.5,1.1,1,MET)): m.lathe([(r*.78,0),(r,0),(r,13),(r*.78,13)],c,18,(-6.5,y+r,z),'x'); m.lathe([(r*.78,13),(r*.78,0)],shade(c,.4),18,(-6.5,y+r,z),'x'); [flange(m,q,y+r,z,r*.95,'x',shade(c,.8)) for q in(-4,3.7)]
    return m
def barrel(m,x,y,z,c,r=1.6,h=5,n=20):
    m.lathe([(0,.0),(r-.1,0),(r,.12),(r,h*.31),(r+.1,h*.33),(r+.1,h*.36),(r,h*.38),(r,h*.63),(r+.1,h*.65),(r+.1,h*.68),(r,h*.7),(r,h-.12),(r-.1,h),(r-.2,h-.14),(0,h-.14)],c,n,(x,y,z)); m.cyl(x+.7,y+h-.14,z,.24,.14,DARK,8)
def h_barrels(): m=M(); [barrel(m,x,0,z,c) for x,z,c in((-3.4,-1,'#c2452d'),(0,-2.6,'#2f6fae'),(3.4,-1,'#c2452d'),(-4,3,'#dba32c'))]; return m
def h_vent():
    m=M(); c='#9aa6b3'; [m.box(s*3.4,0,0,.6,6.4,8,c,.08) for s in(-1,1)]; m.box(0,6.4,0,7.8,.8,8.2,shade(c,.9),.15); m.box(0,0,-3.7,6.2,2.2,.5,c,.06)
    for s in(-1,1): [m.box(s*3.74,1.2+i*.75,0,.14,.4,6.4,shade(c,.6),.04) for i in range(6)]
    m.lathe([(0,0),(2.4,0),(2.4,.5),(2,.7),(0,.7)],DARK,24,(0,7.2,0)); [m.box(0,7.75,0,4,.12,.5,'#59626e',.03,Ry(i*45)) for i in range(4)]; return m
REG.update(HideCrate=h_crate,HideLocker=h_locker,HideTarp=h_tarp,HidePipes=h_pipes,HideBarrels=h_barrels,HideVent=h_vent)
HM=dict(crate='HideCrate',locker='HideLocker',tarp='HideTarp',pipes='HidePipes',barrels='HideBarrels',vent='HideVent')
_h=K.hide
def hide(k,x,z,r=0,y=0,note="",cam=None):
    o,h=_h(k,x,z,r,y,note,cam)
    if k=='bush': return [dict(q,**({'m':'Hide'+q['m']} if q['s']=='mod' else {'k':'HideBush'})) for q in bush(x,z,y)],h
    if k=='rocks': return hull(o)+[mod(f'Rock1{THEME[0]}',x,z,r,y)],h
    return hull(o)+([mod(HM[k],x,z,r,y)] if k in HM else []),h
# --- vehicles: collision + model ------------------------------------------------------------------------------
def veh(f,n):
    def g(x,z,r=0,c=None,y=0,**k): L=[p for p in (f(0,0,0,c or 'white') if f is not K.heli and f is not K.flat else f(0,0))]; return K.at(x,z,r,y,hull(L)+[mod(n,c=c or 'white')])
    return g
_cont=K.container
def container(x,z,r=0,c="cargo",y=0,open_=False): return hull(_cont(x,z,r,c,y,open_))+[mod('OpenBox' if open_ else 'Container',x,z,r,y,c)]
def wrap(n,f):
    def g(x,z,r=0,c='cargo',y=0): return hull(f(x,z,r,c,y))+[mod(n,x,z,r,y,c)]
    return g
wagon0,loco0,tanker0,hopper0=wrap('Wagon',K.wagon),wrap('Loco',K.loco),wrap('Tanker',K.tanker),wrap('Hopper',K.hopper)
def wagon(x,z,r=0,c="train",y=0): return wagon0(x,z,r,c,y)+K.at(x,z,r,y,[light(0,9.6,0,'#fff0d0',22,.7)])
def loco(x,z,r=0,c="cargo",y=0): return loco0(x,z,r,c,y)
def tanker(x,z,r=0,c="light",y=0): return tanker0(x,z,r,c,y)
def hopper(x,z,r=0,c="rust",y=0): return hopper0(x,z,r,c,y)
def flat(x,z,r=0,y=0): return hull(K.flat(x,z,r,y))+[mod('Flat',x,z,r,y)]
def fuel_truck(x,z,r=0,c="light",y=0): return hull(K.fuel_truck(x,z,r,c,y))+[mod('Fueler',x,z,r,y,{'light':'#2f7fc8'}.get(c,c))]
def box_truck(x,z,r=0,c="light",y=0): return hull(K.box_truck(x,z,r,c,y))+[mod('Truck',x,z,r,y,{'light':'#2f7fc8'}.get(c,c))]
def heli(x,z,r=0,y=0): return hull(K.at(x,z,r,y,K.heli(0,0)))+[mod('Heli',x,z,r,y,'#e4572e')]
def plane(x,z,r=0,c="light",y=0,stairs=(1,1),L=92):
    q=[p for p in K.plane(0,0,0,c,0,stairs,92) if not(p['w'] in(17,9) and p['h'] in(1.4,1.2,1))]+[K.box(0,0,84,10,5,'light',4.6)]
    for s in(-1,1): q+=[K.box(-2,s*13,16.5,16,1.4,c,6.6),K.box(-3.6,s*27,13,12,1.4,c,6.6),K.box(-6,s*38,10.5,10,1.4,c,6.6),K.box(-7.6,s*46,8,6,1.4,c,6.6),K.box(-46,s*10,8,14,1,c,12)]
    st=[p for p in q if p['s']=='ramp']; q=hull(q)+[mod('Plane',c={'light':'#2d6fd0','light2':'#2fa58c'}.get(c,c))]+[light(a,17,0,'#fff2d8',24,.7) for a in(-24,20)]
    for p in st: q.append(mod('AirStair',p['x'],p['z'],p['r'],0))
    return K.at(x,z,r,y,q)
def airstair():
    m=stair_mesh(6,22,10,'stairs',False)
    for s in(-1,1): m.bar((s*2.4,1.6,8),(s*2.4,8.6,-10.4),.5,'#dfe4ea'); m.bar((s*2.4,1.4,-9.5),(s*2.4,9,-9.5),.6,'#dfe4ea')
    m.box(0,1,0,5,.8,20,'#2d6fd0',.15)
    for s in(-1,1): [m.cyl(s*2.9-.35,1,z,1,.7,'#1c1d21',16,'x') for z in(-8,7)]
    m.box(0,9.4,-11.6,6,.5,3,'#dfe4ea',.1); return m
REG['AirStair']=airstair
