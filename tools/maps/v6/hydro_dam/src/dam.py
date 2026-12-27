"""Dam body, road, parapet, gallery, gate towers, spillway, lake platform."""
from mk import *
CON,CON2,CON3='#cbc6b9','#b8b3a7','#9c988d'; ST,ST2='#5f6c78','#46515c'; YE='#e2aa2b'; ASP='#676a6f'; ZN='#8a969d'
def zf(y): return float(np.interp(y,[-6,19,31.5,33.2,36],[19.2,16.6,13.4,12.2,12.2]))   # how far the wall stands out at a height
JO=[-1,5,11,17,23,29]
def rows(y0,y1):
    R=[]; ys=sorted({y0,y1,*[y for j in JO for y in(j-.22,j-.12,j+.12,j+.22) if y0<y<y1],*[v for v in(31.5,33.2) if y0<v<y1],*np.arange(math.ceil(y0/6)*6,y1,6)})
    out=[]; [out.append(y) for y in ys if not out or y-out[-1]>.09]
    for y in out: g=min(abs(y-j) for j in JO)<.13; R.append((y,zf(y)-(.2 if g else 0),g))
    return R
def wallsheet(m,x0,x1,y0,y1,stain=(),seed=0,c=CON):
    R=rows(y0,y1); xs=[x0,x0+.18,x0+.36,x1-.36,x1-.18,x1]; [xs.extend((s-.9,s,s+.9)) for s in stain]; xs+=list(np.arange(x0+3.5,x1-1.5,4.4)); xs=sorted(xs); X=[xs[0]]; [X.append(v) for v in xs[1:] if v-X[-1]>.15]; X[-1]=x1
    P=np.array([[(x,y,z-(.2 if i in(0,len(X)-1) else 0)) for i,x in enumerate(X)] for y,z,g in R]); C=np.tile(H(c),(*P.shape[:2],1)); q=1+.09*fb(P,9,3,seed)+.05*n3(P,2.4,seed+2)-.16*np.clip(n3(P*[1,.05,1],1.9,seed+4)*1.5,0,1)*np.clip((34-P[...,1])/14,0,1)-.10*np.clip((4-P[...,1])/6,0,1)
    for s in stain: d=np.clip(1-abs(P[...,0]-s)/1.0,0,1); q=q-.42*d*(P[...,1]<11.5)*np.clip((P[...,1]+7)/18,.25,1)
    g=np.array([[ (.72 if r[2] or i in(0,len(X)-1) else 1) for i in range(len(X))] for r in R]); q=q*g; w=np.clip(fb(P,6,2,seed+8)*1.3-.2,0,1)[...,None]*.35
    C=C*(1-w)+H('#98927f')*w; C=np.clip(C*q[...,None],0,1); m.sheet(P,C,'C')
    for s in stain: m.lathe([(.5,-.25),(.5,.35),(.34,.35),(.34,-.2)],CON3,10,(s,11.7,zf(11.7)),'z','C'); m.lathe([(0,.0),(.34,.0)],'#26282a',10,(s,11.7,zf(11.7)+.06),'z','R')
def damsec():
    m=K(ground=False); wallsheet(m,-14.5,14.5,-6,36,(-9,9),3); m.L=4
    # pier in the middle: sloping foot, cap
    pr=[(zf(-6)-1,-6),(21.8,-6),(20.6,8),(18.8,26),(17.4,30.4),(15.4,31.6),(12.8,31.6),(12.8,-6)]; m.ext([(z,y) for z,y in pr],4.6,CON2,'x',.14,zone='C'); m.L=0; m.b(0,31.5,15.6,5.4,1,6,CON,'C',.12); m.b(0,30.2,18.1,5.2,.5,.9,CON2,'C',.06)
    m.L=8; m.b(0,34.4,12.4,29,1.6,1.9,CON,'C',.15); [m.b(x,33.2,12.6,1.1,1.3,1.6,CON2,'C',.08) for x in(-12.1,-7.2,7.2,12.1)]
    # lake side: smooth wall with waterline
    ys=[2,10,20,25,26.4,27.6,30,33,36]; xs=np.linspace(-14.5,14.5,9); P=np.array([[(x,y,-12.05-(.0 if y>27 else .1)) for x in xs] for y in ys]); C=np.array([[H(CON)*(.62 if y<26.5 else .74 if y<28 else .98)*(1+.05*math.sin(x*1.7+y)) for x in xs] for y in ys]); m.sheet(P[::-1],C[::-1],'C')
    m.b(0,35.1,-12.2,29,.9,1.1,CON2,'C',.1); return m.out(9,.6,wear=.03,dirt=0)
def dammid():
    """36 wide: outlet with gate (14 wide, y 1..12), frame, stairs of concrete above"""
    m=K(ground=False); wallsheet(m,-18,-9.2,-6,36,(),5); wallsheet(m,9.2,18,-6,36,(),6)
    # wall above and below the opening
    for y0,y1 in((-6,.2),(12.8,36)):
        R=[r for r in rows(y0,y1)]; xs=np.linspace(-9.2,9.2,7); P=np.array([[(x,y,z) for x in xs] for y,z,g in R]); C=np.array([[H(CON)*(.74 if g else 1)*(1+.05*math.sin(x+y*.7)) for x in xs] for y,z,g in R]); m.sheet(P,C,'C')
    m.L=3.5
    for s in(-1,1): m.b(s*8.3,-6,16.4,2.2,20.2,7.6,CON2,'C',.2); m.b(s*7.05,.2,14,.5,12.6,7,CON3,'C',.03)
    m.b(0,12.6,16.4,18.8,2.4,7.8,CON2,'C',.2); m.b(0,-6,14.5,14.4,6.2,9,CON3,'C',.1); m.L=0
    # radial gate, half open, deep inside
    a=np.radians(np.linspace(-32,34,8)); P=np.array([[(x,8.6+7.2*math.sin(t),9.2+6.0*math.cos(t)-1.4) for x in np.linspace(-6.9,6.9,7)] for t in a]); m.sheet(P,H('#33617f')*np.ones((8,7,1)),'R')
    for i in range(1,7): t=a[i]; m.b(0,8.6+7.3*math.sin(t)-.2,9.2+6.05*math.cos(t)-1.2,13.6,.4,.5,'#28506a','R',.05)
    for x in(-5,0,5): m.bar((x,4.6,14),(x,13,14.2),.6,'#28506a','R')
    m.b(0,.2,8,14.2,13,.6,'#1d2226','R',.02); m.b(0,.3,12.6,14,3.2,1.2,'#dfeef2','R',.4)
    m.b(0,34.4,12.4,36,1.6,1.9,CON,'C',.15); P=np.array([[(x,y,-12.05) for x in np.linspace(-18,18,9)] for y in(2,26,27.6,31,36)]); C=np.array([[H(CON)*(.62 if y<26.5 else .8 if y<28 else .98) for x in range(9)] for y in(2,26,27.6,31,36)]); m.sheet(P[::-1],C[::-1],'C'); m.b(0,35.1,-12.2,36,.9,1.1,CON2,'C',.1)
    return m.out(9,.6,wear=.04,dirt=0)
def roadsec():
    """29 long: asphalt with lines, kerbs, pavements left and right. y 0 = top of the dam"""
    m=K(); 
    xs=np.linspace(-14.5,14.5,11); zs=[-7.3,-6.7,-6.3,-4,-1.9,-.2,.2,1.9,4,6.3,6.7,7.3]; P=np.array([[(x,.14+.05*(1-(z/7.3)**2),z) for x in xs] for z in zs]); C=np.tile(H(ASP),(*P.shape[:2],1))*(1+.10*fb(P,8,3,2)+.06*n3(P,1.6,4)-.06*np.exp(-((abs(P[...,2])-2.8)/1.1)**2))[...,None]; m.sheet(P[::-1],np.clip(C,0,1)[::-1],'A')
    for z in(-6.3,6.3): m.b(0,.17,z,29,.1,.4,'#dcd8cc','A',.02)
    for x in(-10.9,3.6): m.b(x+3.6,.2,0,6.4,.1,.42,'#dcd8cc','A',.02)
    m.L=4
    for s in(-1,1): m.b(0,-.2,s*7.55,29,.72,.6,'#c4c0b5','C',.08); [m.b(-14.5+7.25*(i+.5),-.2,s*9.35,7.13,.6,2.9,shade(CON2,1+.05*((i*3)%4-1.5)),'C',.05) for i in range(4)]; m.b(6,.38,s*8.2,1.9,.06,.9,'#4a4d50','M',.01); [m.b(6-.7+.28*i,.42,s*8.2,.1,.06,.8,'#2c2e31','M',.01) for i in range(6)]
    m.L=0; m.b(14.38,.1,0,.24,.14,14.6,'#2e3033','R',.02); m.lathe([(0,0),(1.05,0),(1.05,.07),(.9,.09),(0,.09)],'#5a5d60',16,(-6,.17,3.4),'y','M'); return m.out(3,.5,wear=.05,dirt=0)
def parapet():
    """14.5 long, 1.2 thick, 3.4 high, front = the dry side (+z)"""
    m=K(); m.L=7; m.b(0,0,0,14.5,2.9,1,CON,'C',.06); m.b(0,2.86,0,14.5,.54,1.5,CON2,'C',.12); m.b(0,0,0,14.5,.5,1.3,CON2,'C',.1)
    for x in(-7,0,7): m.b(x,0,0,1.1 if x==0 else .5,2.9,1.24,CON2,'C',.07)
    m.L=0; [m.b(x,.9,s*.5,4.4,1.5,.16,shade(CON,.86),'C',.05) for x in(-3.6,3.6) for s in(-1,1)]; [m.lathe([(0,-.68),(.3,-.68),(.3,.68),(0,.68)],'#2c2e30',8,(x,.35,0),'z') for x in(-5.4,5.4)]; return m.out(3,.55,wear=.06,streak=.10)
def rail13():
    m=K(ground=False); m.rail((-6.5,0),(6.5,0),0,3.4,YE,4.33); [m.b(x,0,0,.7,.12,.6,'#7f8890','R',.03) for x in(-6.4,-2.17,2.17,6.4)]; return m.out(2,.3,wear=.03,dirt=0)
def gatetower():
    """concrete legs over the road, machine room with windows, zinc roof. y 0 = road"""
    m=K(); m.L=4
    for s in(-1,1):
        m.ext([(s*8.1,0),(s*11.1,0),(s*11.1,13),(s*11.6,15.6),(s*4.6,15.6),(s*7.4,12.6),(s*8.1,9)],16,CON,'x',.2,zone='C'); m.b(0,0,s*9.6,16.6,1.1,3.7,CON2,'C',.2)
        m.L=0; [m.b(x,1.6,s*11.15,2.2,10.4,.3,shade(CON,.82),'C',.08) for x in(-5.4,-1.8,1.8,5.4)]; [m.b(x*8.1,2,s*9.6,.3,9,1.6,shade(CON,.8),'C',.06) for x in(-1,1)]; m.L=4
    m.b(0,15.4,0,18.6,1.1,23.4,CON2,'C',.2); m.b(0,16.4,0,17.6,5,22.2,'#d9d3c4','L',.12); m.L=0
    # windows all round, pilasters
    for s in(-1,1):
        for x in(-6.2,-2.1,2.1,6.2): m.b(x,17.6,s*11.12,2.9,2.8,.14,'#6f98b0','V',.02); m.b(x,17.4,s*11.18,3.2,.22,.34,ST2,'M',.03); m.b(x,20.35,s*11.18,3.2,.22,.34,ST2,'M',.03); [m.b(x+a,17.4,s*11.18,.18,3.1,.3,ST2,'M',.03) for a in(-1.5,0,1.5)]
        for z in(-8.8,-4.4,0,4.4,8.8): m.b(s*8.82,17.6,z,.14,2.8,3.1,'#6f98b0','V',.02); [m.b(s*8.88,17.4,z+a,.3,3.1,.18,ST2,'M',.03) for a in(-1.6,0,1.6)]; [m.b(s*8.88,yy,z,.34,.22,3.4,ST2,'M',.03) for yy in(17.4,20.35)]
        [m.b(s*8.85,16.4,z,.5,5,.7,'#c6bfae','L',.08) for z in(-11,-6.6,-2.2,2.2,6.6,11)]
    m.L=5
    for s in(-1,1): m.ext([(s*12.4,21.2),(s*12.4,21.7),(0,24.8),(0,24.1)],19.6,ZN,'x',.06,zone='M')
    m.L=0; [m.ext([(s*12.3,21.75),(s*12.3,21.95),(0,25.05),(0,24.8)],.16,shade(ZN,.86),'x',.02,at=(-9.6+i*1.6,0,0),zone='M') for i in range(13) for s in(-1,1)]; m.b(0,24.7,0,19.8,.5,1.2,shade(ZN,.8),'M',.1)
    for s in(-1,1): m.ext([(-11,21.3),(11,21.3),(0,24.3)],.5,'#d9d3c4','x',.03,at=(s*8.8,0,0),zone='L'); m.lathe([(0,0),(1.1,0),(1.1,.16),(.8,.2),(0,.2)],ST2,16,(s*9.0,22.4,0),'x' ,'M') if s>0 else None; m.tube([(-9.8,21.4,s*12.5),(9.8,21.4,s*12.5)],.28,ST,8,'M'); m.tube([(8.9*s,21.3,s*12.4),(8.9*s,15.6,s*11.5),(8.9*s,.4,s*11.4)],.2,ST,6,'M')
    m.cyl(-4,24,3,.7,2.6,ST,12); m.lathe([(0,0),(1.1,0),(.2,.8),(0,.8)],ST2,12,(-4,26.8,3)); m.cylm((5,24.2,-2),(5,31,-2),.09,'#dfe4e8',6); m.b(5,31,-2,.3,.5,.3,'#ff5a4a','G',.08)
    # hoist: cable drum under the machine room, lamp under the bridge
    m.b(0,14.7,0,3,.7,1.2,'#fff1cf','G',.08); m.b(0,15,0,3.4,.5,1.6,ST2,'M',.08); [m.b(s*6,13.2,0,1,2.2,8,ST,'M',.1) for s in(-1,1)]; return m.out(8,.45,wear=.05,streak=.12,dirt=.04)
def gallery():
    """26 long, z -7.3..7 (wall at -7.3), top y 0: concrete brackets, steel frame, grating with a solid strip"""
    m=K(ground=False); 
    for x in(-9.75,-3.25,3.25,9.75): m.L=3; m.ext([(-7.6,-1.5),(6.8,-1.5),(6.8,-2.3),(-4.6,-6.4),(-7.6,-7.4)],1.1,CON2,'x',.1,at=(x,0,0),zone='C'); m.L=0
    for z in(-7,0,6.75): m.b(0,-1.55,z,26,1.4,.5,ST2,'M',.05)
    [m.b(x,-1.3,0,.35,.9,13.4,ST2,'M',.04) for x in(-13+.2,-6.5,0,6.5)]
    m.L=4; [m.b(-13+3.25*(i+.5),-.3,-3.9,3.17,.3,5.8,shade('#8f9aa2',1+.05*((i*5)%3-1)),'Q',.04) for i in range(8)]; m.L=0
    k=30; [m.b(-13+26*(i+.5)/k,-.26,2.95,.26,.26,7.1,shade('#a3adb4',.93+.1*(i%2)),'M',.03) for i in range(k)]; m.L=6; m.b(0,-.62,2.95,26,.2,7.1,'#3a4046','M',.02); m.L=0; m.b(0,-.3,-.85,26,.42,.25,YE,'R',.03)
    m.tube([(-13,-2.4,-6.6),(13,-2.4,-6.6)],.42,'#3f7a94',8); [m.tube([(-13,-2.2+a*.4,-5.6),(13,-2.2+a*.4,-5.6)],.13,('#2b2f34','#b5482c')[a],6) for a in(0,1)]
    return m.out(6,.6,wear=.05,dirt=0)
def step16(): m=K(ground=False); m.b(0,-1.2,0,16,1.2,2.6,CON2,'C',.1); m.b(0,-.02,-1.1,16,.1,.24,YE,'R',.02); return m.out(3,.4)
def steeldoor():
    m=K(); m.L=3; m.b(0,0,-.2,6.2,9.2,1.6,CON2,'C',.15); m.L=0; m.b(0,.2,.62,4.4,8,.3,'#3f6f58','R',.08); m.b(0,.2,.7,.16,8,.32,'#2c5040','R',.02); [m.b(s*1.05,1+a*3.5,.8,1.6,2.9,.12,'#4a7f66','R',.04) for s in(-1,1) for a in(0,1)]; m.b(.5,3.8,.95,.18,1.1,.2,'#d5dade','M',.04); m.b(0,9.3,.8,1.5,.7,.9,ST2,'M',.1); m.b(0,9.2,.95,1.1,.2,.5,'#fff1cf','G',.04); m.ext([(0,.62),(-.55,-.42),(.55,-.42)],.08,'#f0c020','z',.02,(-1.05,6.2,.98)); return m.out(3,.55,streak=.15)
def manifold():
    """valves and pipes, 5 wide, 3.4 deep, 7 high, wall behind"""
    m=K(); B_='#3f7a94'; m.b(0,0,0,5,.4,3.2,CON3,'C',.06)
    for x in(-1.5,1.5): m.tube([(x,.4,.3),(x,4.8,.3),(x,5.7,-.1),(x,6,-1.7)],.62,B_,12); [m.lathe([(0,-.16),(.95,-.16),(.95,.16),(0,.16)],ST,14,(x,y,.3)) for y in(1.1,3.1)]; m.lathe([(.62,0),(.95,.3),(.95,1.2),(.62,1.5)],'#b5482c' if x<0 else '#d9a42c',14,(x,1.4,.3)); m.cylm((x,2.2,.3),(x,2.2,1.7),.16,ST,8); m.lathe([(.55,-.08),(.75,-.08),(.75,.08),(.55,.08)],'#b5362b',16,(x,2.2,1.75),'z'); [m.bar((x-.6*math.cos(a),2.2-.6*math.sin(a),1.75),(x+.6*math.cos(a),2.2+.6*math.sin(a),1.75),.12,'#b5362b') for a in(0,1.05,2.1)]
    m.tube([(-1.5,3.8,.3),(1.5,3.8,.3)],.45,B_,10); m.b(0,4.4,-.2,1.5,1.9,.8,'#c9cfd4','R',.08); m.b(0,5.3,.22,.9,.6,.08,'#9fe8c0','G',.02); return m.out(3,.6,wear=.05)
def spillway():
    """origin x 0, z 43 (map), y 0: chute from z -25 (y 6) to z 21 (y -5), side walls, teeth, end sill"""
    m=K(ground=False); zs=[-25,-16,-12,-8,-4,2,8,14,19,24]; ys=[6,5.9,5.2,4,2.6,.7,-1.2,-3.1,-4.6,-5]; xs=np.linspace(-17,17,9); P=np.array([[(x,y,z) for x in xs] for y,z in zip(ys,zs)]); C=np.array([[H(CON)*(.86-.18*np.clip(1-abs(x)/9,0,1))*(1+.06*math.sin(x*2+z)) for x in xs] for z in zs]); m.sheet(P[::-1],C[::-1],'C')
    m.L=4
    for s in(-1,1):
        m.ext([(-20,-7),(20,-7),(20,4),(17,6),(-8,13),(-20,13)],3,CON,'x',.18,at=(s*18.5,0,0),zone='C'); m.ext([(20.2,4.0),(17.1,6.1),(-8,13.1),(-20,13.1),(-20,13.8),(-7.9,13.8),(17.4,6.8),(20.4,4.7)],3.7,CON2,'x',.1,at=(s*18.5,0,0),zone='C'); [m.b(s*20.2,-6,z,.8,yh,1.4,CON2,'C',.1) for z,yh in((-14,18),(-5,17),(4,14.6),(13,12))]
    m.L=0
    for i in range(6): m.ext([(17,-4.6),(20.4,-4.6),(20.4,-1.9),(19,-1.9)],2.4,CON2,'x',.12,at=(-13.6+i*5.45,0,0),zone='C')
    m.L=4; m.ext([(23.6,-7),(27,-7),(25.6,-3.6),(24.4,-3.6)],37,CON2,'x',.15,zone='C'); m.L=0; m.rail((17.4,-19.6),(17.4,-8.5),13.8,3.2,YE,5.5); m.rail((-17.4,-19.6),(-17.4,-8.5),13.8,3.2,YE,5.5); return m.out(9,.6,wear=.05,streak=.06,dirt=0)
def softflow():
    """thin sheet of water on the chute, white where it hits the basin"""
    m=K(ground=False,ao=False); zs=np.r_[np.linspace(-29,18,24),19.5,21,23,25]; Y=lambda z:float(np.interp(z,[-29,-25,-16,-12,-8,-4,2,8,14,19,24],[6.6,6.5,6.2,5.5,4.3,2.9,1.0,-.9,-2.6,-2.6,-2.5])); xs=np.linspace(-6.6,6.6,23); P=np.array([[(x*(1+max(0,z+18)*.019),Y(z)+.12*n3(np.array([x*2.2,0,z*.35]),1,3)-.14*(abs(x)>6.4)+(.35*abs(n3(np.array([x,0,z]),1.1,5)) if z>12 else 0),z) for x in xs] for z in zs]); w=np.clip(.45+.8*n3(P*[2.6,0,.18],1,6)+.5*n3(P*[1.1,0,.3],1,8),0,1)*np.interp(P[...,2],[-29,-10,8,16],[.45,.6,.85,1]); C=H('#5fa3b8')*(1-w[...,None])+H('#f4fbfc')*w[...,None]; m.sheet(P[::-1],C[::-1],'R')
    r=np.random.default_rng(4)
    for i in range(20): x,z=r.uniform(-15,15),r.normal(23,2.6); a=r.uniform(.6,1.6); V,F=ml.ico(1); m.add(V*[a,a*.32,a*.8]+[x,-2.5,z],V,F,shade('#f4fbfc',r.uniform(.9,1)),'R')
    return m.out(3,0,wear=0,dirt=0)
def intakedeck():
    m=K(ground=False); m.L=5; m.b(0,-3,0,56,1.2,34,CON2,'C',.2); [m.b(-28+8*(i+.5),-1.8,-17+8.5*(j+.5),7.9,1.8,8.4,shade(CON,1+.05*(((i*3+j*5)%4)-1.5)),'C',.06) for i in range(7) for j in range(4)]
    for s in(-1,1): m.b(0,-3.4,s*16.9,56.6,3.5,.8,CON,'C',.12)
    for s in(-1,1): m.b(s*27.9,-3.4,0,.8,3.5,34,CON,'C',.12)
    for x in(-20,20):
        for z in(9,-10): m.lathe([(3.2,-28),(3.2,-7),(4.4,-4.4),(4.6,-3)],CON2,18,(x,0,z),'y','C'); m.lathe([(3.28,-12),(3.28,-9)],shade(CON3,.6),18,(x,0,z),'y','C')
        m.b(x,-5.4,0,3,2.6,22,CON3,'C',.15)
    m.L=0; [m.b(x,.02,-15,5.4,.14,2.4,'#7d8890','Q',.03) for x in(-14,0,14)]; [m.b(-21+s*4.4,.04,0,.5,.22,32,ST2,'M',.04) for s in(-1,1)]; return m.out(8,.4,wear=.05,dirt=0)
def gangway():
    """9 wide, 30.2 long along z: truss girders with handrail, grating"""
    m=K(ground=False); 
    for s in(-1,1):
        x=s*4.35; m.b(x,-1.5,0,.4,.5,30.2,ST2,'M',.05); m.b(x,3.2,0,.3,.3,30.2,YE,'R',.08); m.b(x,-.1,0,.3,.4,30.2,ST2,'M',.05)
        for i in range(8): z=-15.1+30.2*i/7; m.b(x,-1.4,min(max(z,-14.9),14.9),.26,4.7,.26,ST2,'M',.04); (i<7) and m.bar((x,-.1,z+.2),(x,3.2,z+4.1) if i%2 else (x,3.2,z+.2),.16,ST2,'M') if i%2 else (i<7 and m.bar((x,3.2,z+.2),(x,-.1,z+4.1),.16,ST2,'M'))
    [m.b(0,-1.3,-15.1+30.2*(i+.5)/7,8.6,.7,.35,ST2,'M',.04) for i in range(7)]; m.L=5; m.b(0,-.55,0,8.5,.15,30.2,'#383e44','M',.02); m.L=0; k=38; [m.b(0,-.26,-15.1+30.2*(i+.5)/k,8.5,.26,.5,shade('#9aa5ad',.93+.1*(i%2)),'M',.03) for i in range(k)]; [m.b(s*3,-.02,0,.3,.08,30.2,YE,'R',.02) for s in(-1,1)]; return m.out(4,.5,wear=.04,dirt=0)
def pier():
    m=K(ground=False); [m.b(0,-.4,-5.5+1.0*i,7,.36,.9,shade('#9a7a55',.9+.2*((i*7)%5)/5),'W',.04) for i in range(12)]; [m.b(s*2.9,-1.1,0,.5,.7,12,'#6d5338','W',.05) for s in(-1,1)]; [m.lathe([(0,-2),(1.1,-2),(1.1,-.5),(0,-.5)],'#3f7a94',10,(s*2.4,-.3,z)) for s in(-1,1) for z in(-4.6,4.6)]; [m.cyl(s*3.3,-.1,z,.2,1.2,ST,8) for s in(-1,) for z in(-5,5)]; return m.out(3,.5,dirt=0)
def logboom():
    m=K(ground=False); m.lathe([(0,-13),(.8,-12.6),(.95,-6),(.9,6),(.8,12.6),(0,13)],'#8a6a48',10,(0,.1,0),'x','W'); [m.lathe([(0,-.9),(.9,-.8),(1.25,0),(.9,.8),(0,.9)],'#e8702a',12,(x,.35,0),'x') for x in(-12.6,0,12.6)]; m.tube([(-14.5,.1,0),(-13.2,.3,0)],.12,ST,6); m.tube([(14.5,.1,0),(13.2,.3,0)],.12,ST,6); return m.out(3,.4,dirt=0)
if __name__=='__main__':
    F=dict(DamSec=damsec,DamMid=dammid,RoadSec=roadsec,Parapet=parapet,Rail13=rail13,GateTower=gatetower,Gallery=gallery,Step16=step16,SteelDoor=steeldoor,Manifold=manifold,Spillway=spillway,SoftFlow=softflow,IntakeDeck=intakedeck,Gangway=gangway,Pier=pier,LogBoom=logboom)
    want=[a for a in sys.argv[1:]] or list(F); save('hydro_dam',{(n if n.startswith('Soft') else 'Hy'+n):F[n]() for n in want})
