"""Machines, tanks, camp things and plants of the base"""
from lib import *; from build_halls import side,screen
CON='#b4aa98'; CON2='#978e80'; DK='#33363a'; ST='#7a828a'; STD='#434951'; YE='#e2a92e'; WHT='#e6e3da'; BL='#3d5f86'; OR='#c9602f'; RED='#b8432c'
def rot(P,T): return tuple(np.asarray(P,float)@np.asarray(T).T)
def sphere():
    m=M(); n=22; pr=[(14*math.sin(math.pi*i/n),21-14*math.cos(math.pi*i/n)) for i in range(n+1)]; m.lathe(pr,'#ffffff',44,zone='P')
    for a in range(12): t=np.linspace(.32,math.pi-.32,13); q=a*math.pi/6; m.tube([(14.02*math.sin(v)*math.cos(q),21-14.02*math.cos(v),14.02*math.sin(v)*math.sin(q)) for v in t],.07,'#c4c4bd',3,cap=False)
    m.lathe([(13.9,20.2),(14.7,20.2),(14.7,21.4),(13.9,21.4)],STD,44,zone='M'); m.lathe([(12.0,13.6),(12.16,13.4),(12.62,14.2),(12.5,14.5)],OR,44)
    for i in range(8):
        a=i*math.pi/4+.39; x,z=math.cos(a),math.sin(a); m.tube([(x*12.9,-1,z*12.9),(x*13.3,20.6,z*13.3)],.75,ST,12,'M'); m.cyl(x*12.9,-1,z*12.9,1.9,1.9,CON,12,zone='C',b=.2); b=a+math.pi/4
        for u,v in(((x,z),(math.cos(b),math.sin(b))),((math.cos(b),math.sin(b)),(x,z))): m.tube([(u[0]*13,2.4,u[1]*13),(v[0]*13.2,18.6,v[1]*13.2)],.17,STD,5,'M',cap=False)
    m.cyl(0,34.2,0,5.4,.8,STD,24,zone='Q')
    for i in range(12):
        if i in(2,3): continue
        q=[(math.cos(v)*5.1,35,math.sin(v)*5.1) for v in(i*math.pi/6,(i+1)*math.pi/6)]; m.tube([(p[0],37.6,p[2]) for p in q],.12,YE,6,'M',cap=False); m.tube([(p[0],36.4,p[2]) for p in q],.08,YE,5,'M',cap=False); m.tube([q[0],(q[0][0],37.6,q[0][2])],.1,YE,5,'M')
    m.box(0,34.4,9.8,3.2,.6,11.4,STD,.08,zone='Q'); [m.tube([(s*1.5,35,5),(s*1.5,37.6,5),(s*1.5,37.6,15.3),(s*1.5,35,15.3)],.11,YE,6,'M') for s in(-1,1)]; m.bar((0,30.5,8.6),(0,34.4,14.6),.5,STD,'M'); [m.bar((0,y,13.4),(0,y,15.4),.3,STD,'M') for y in(8,21)]
    m.lathe([(0,35),(1.1,35),(1.1,36.4),(.5,36.8),(.5,38.6),(.9,38.8),(.9,39.4),(0,39.6)],'#c9ccca',14,zone='M')
    # outlet with valve: down in the middle, along the ground to +x/+z
    m.tube([(0,7.6,0),(0,3.6,0),(.6,2.4,.4),(2.4,1.9,1.4),(9,1.9,6),(15.5,1.9,10.4)],.8,'#d8d6cf',12,'M'); [m.lathe([(.8,-.2),(1.3,-.2),(1.3,.2),(.8,.2)],STD,14,(0,y,0),zone='M') for y in(5.8,4.4)]; m.box(9,0,6,1.4,1.2,3,CON,.15,Ry(-34),'C'); m.box(6,1.0,3.9,2.4,2.4,2.4,OR,.2,Ry(-34),'M'); m.tube([(6,3.2,3.9),(6,4.6,3.9)],.2,ST,6,'M'); m.lathe([(.7,0),(.95,0),(.95,.2),(.7,.2)],RED,14,(6,4.6,3.9),zone='M')
    return bake(m,5.4,8,.55,0.,var=.02,scale=20,dirt=.1,dirth=2)
def dewar():
    """lying cryo tank, 26 long along x, d 9, axis at y 7.4"""
    m=M(); R=4.5; m.lathe([(0,-13.6),(1.8,-13.3),(3.2,-12.6),(4.1,-11.6),(R,-10.4),(R,10.4),(4.1,11.6),(3.2,12.6),(1.8,13.3),(0,13.6)],WHT,32,(0,7.4,0),'x')
    for x in(-10.4,-5,0,5,10.4): m.lathe([(R,-.25),(R+.16,-.2),(R+.16,.2),(R,.25)],'#c6c8c6',32,(x,7.4,0),'x')
    m.lathe([(R+.02,-3.6),(R+.1,-3.55),(R+.1,-2.5),(R+.02,-2.45)],BL,32,(2,7.4,0),'x')
    for x in(-8,8): # saddles
        m.ext([(-3.6,0),(3.6,0),(3.6,3),(4.1,5.2)]+[(4.6*math.cos(t),7.4+4.6*math.sin(t)) for t in np.linspace(-.5,-math.pi+.5,9)]+[(-4.1,5.2),(-3.6,3)],1.5,STD,'x',.08,(x,0,0),'M'); m.box(x,-1,0,3.2,1.5,9.4,CON,.15,zone='C')
    # end with cabinet, gauges, pipes with frost
    m.box(15.2,1.2,0,3,5.4,5.4,'#c9ccca',.15,zone='M'); m.box(16.75,2.2,0,.2,3.8,4.4,STD,.04,zone='M'); [m.lathe([(0,0),(.42,0),(.42,.16),(0,.2)],'#f3f3ee',12,(16.85,5,z),'x') for z in(-1.2,0,1.2)]; m.box(15,-1,0,4.4,2,7,CON,.15,zone='C')
    for z,c in((-1.4,'#eef2f3'),(1.4,'#eef2f3')): m.tube([(13.2,8,z*.6),(14.6,8.8,z*.8),(15.2,8.4,z),(15.2,6.4,z)],.34,c,9,'M')
    m.tube([(4,11.8,0),(4,14.6,0),(4.4,15.2,0)],.3,ST,8,'M'); m.box(-4,11.7,0,2,1.4,2,STD,.12,zone='M'); [m.tube([(x,12,2.6),(x,14,2.8)],.08,YE,5,'M') for x in(-9,-3,3,9)]; m.tube([(-9,14,2.8),(9,14,2.8)],.08,YE,5,'M')
    o=bake(m,4.4,7,.55,0.,var=.0,dirt=.12,dirth=2)
    return o
def vapor():
    """vaporiser: rows of standing aluminium fins with frost, on a skid with pump. 12 x 6, 9 high"""
    m=M(); m.box(0,-1,0,13,1.6,7,CON,.15,zone='C')
    for i in range(6):
        for j in range(3):
            x,z=-5+i*1.5,-2+j*2; m.cyl(x,.8,z,.14,8,'#cfd8dc',6,zone='M',b=.03); [m.box(x,1,z,1.15,7.4,.07,'#c9d6dc',.01,Ry(a),'M') for a in(0,60,120)]
    for z in(-2,0,2): m.tube([(-5,9,z),(2.5,9,z)],.16,'#e4ecef',6,'M')
    m.box(4.7,.6,0,3,.4,5.6,STD,.06,zone='M'); m.cyl(3.6,2.4,-1.2,1.1,2.6,BL,16,'x',zone='M'); m.cyl(5.6,2.4,1.4,1.1,2,OR,16,'x',zone='M') if 0 else m.lathe([(0,0),(1.2,0),(1.2,1.1),(.6,1.4),(.6,2.2),(0,2.2)],OR,14,(4.7,1,1.4),zone='M'); m.tube([(2.5,9,0),(3.4,8.6,0),(3.4,3.4,0)],.3,'#e4ecef',8,'M'); return bake(m,6,4,.55,0.,var=.02,dirt=.1)
def skid():
    """valve skid on the pad: pipes, wheel, panel. 14 x 6, 5.6 high: cover"""
    m=M(); m.box(0,0,0,14,.7,6,STD,.12,zone='M'); [m.box(x,.7,0,.6,4.6,5.4,YE,.06,zone='M') for x in(-6.4,6.4)]; m.box(0,5.0,2.4,13.4,.6,.6,YE,.06,zone='M'); m.box(0,5.0,-2.4,13.4,.6,.6,YE,.06,zone='M')
    m.lathe([(0,-4.4),(1.4,-4.1),(2,-3.4),(2,3.4),(1.4,4.1),(0,4.4)],WHT,20,(-1.2,2.9,-.6),'x'); [m.lathe([(2,-.2),(2.12,-.2),(2.12,.2),(2,.2)],STD,20,(x-1.2,2.9,-.6),'x',zone='M') for x in(-2.4,2.4)]
    m.box(4.8,.7,0,1.8,4,4.6,'#c9ccca',.12,zone='M'); m.box(4.8,2.6,2.35,1.3,1.4,.12,STD,.03); [m.box(4.4+i*.4,3,2.44,.2,.2,.1,c,.02,None,'G') for i,c in enumerate(('#7dffb0','#ffd36a','#ff6a4a'))]
    for y,c in((1.6,RED),(3.4,ST)): m.tube([(-6.8,y,2.1),(3.6,y,2.1)],.34,c,9,'M')
    for x in(-3.6,0.4): m.tube([(x,3.4,2.1),(x,5.2,2.3)],.13,ST,6,'M'); m.lathe([(.55,0),(.8,0),(.8,.18),(.55,.18)],RED,14,(x,5.2,2.3),zone='M'); m.box(x-.09,5.2,2.3,.14,.14,1.2,RED,.02,zone='M')
    return bake(m,6,4,.6,0.,var=.02,dirt=.08)
def pipebridge():
    """72 long along x like the old one: trestles at -24 0 24, pipes at y 16; -36: down to the tanks, +36: down to the pad (y 12)"""
    m=M()
    for x in(-24,0,24):
        m.box(x,15,0,1.5,1,11.4,STD,.1,zone='M'); m.box(x,8,0,1,.8,10,STD,.08,zone='M')
        for s in(-1,1): m.box(x,-1,s*5.1,1.4,16,1.4,STD,.1,zone='M'); m.box(x,-1,s*5.1,3,1.8,3,CON,.15,zone='C')
        m.bar((x,8.6,-4.6),(x,15,4.6),.4,STD,'M'); m.bar((x,8.6,4.6),(x,15,-4.6),.4,STD,'M')
    for z,c,r in((-3,'#d8d6cf',1.15),(0,YE,.85),(3,RED,.85)):
        m.tube([(-36.5,2,z),(-36.5,14.6,z),(-36.1,16.3,z),(-34.6,17.1,z),(34.4,17.1,z),(35.9,16.5,z),(36.4,15.2,z),(36.4,12.4,z)],r,c,12,'M')
        for x in(-29,-12,12,30): m.lathe([(r,-.3),(r+.35,-.3),(r+.35,.3),(r,.3)],H(c)*.72,14,(x,17.1,z),'x',zone='M')
    m.box(-36.5,-.6,0,4,2.8,10,STD,.15,zone='M'); m.box(36.4,12.02,0,3.4,.7,9.4,STD,.1,zone='M')
    m.box(0,15.9,5.6,71,.24,2.2,'#8d959c',.04,zone='Q'); [m.tube([(-35.4,15.9+q,6.6),(35.4,15.9+q,6.6)],.09,YE,5,'M',cap=False) for q in(1.6,3)]; [m.tube([(x,15.9,6.6),(x,18.9,6.6)],.09,YE,5,'M') for x in np.linspace(-35.2,35.2,12)]
    return bake(m,9,5,.5,0.,var=.02,dirt=.08)
def radarbase():
    """round concrete house under the dish, r 15, y 0..5 above the rock (foot -4)"""
    m=M(); m.lathe([(0,-4),(15.4,-4),(15.4,0),(15,.6),(14.6,4.2),(15.3,4.4),(15.3,5),(0,5)],CON,40,zone='C')
    for i in range(12): a=i*math.pi/6; T=Ry(-math.degrees(a)); m.box(math.cos(a)*14.9,0,math.sin(a)*14.9,1.0,4.3,1.6,CON2,.12,T,'C')
    for a in(105,75,255): t=math.radians(a); T=Ry(90-a); m.box(math.cos(t)*14.9,1.6,math.sin(t)*14.9,3.6,1.9,.5,'#43627a',.04,T); m.box(math.cos(t)*15,3.5,math.sin(t)*15,4.4,.4,1.2,CON2,.08,T,'C')
    m.lathe([(5,5),(5,5.3),(6,5.3),(6,5)],YE,32); 
    for i in range(20): 
        if i in(4,5,14): continue
        q=[(math.cos(v)*14.7,5,math.sin(v)*14.7) for v in(i*math.pi/10,(i+1)*math.pi/10)]; [m.tube([(p[0],5+h,p[2]) for p in q],.11,YE,5,'M',cap=False) for h in(1.6,3)]; m.tube([q[0],(q[0][0],8,q[0][2])],.11,YE,5,'M')
    return bake(m,6,5,.55,0.,var=.05,scale=16,dirt=.12)
def radardish():
    """dish r 16 on a yoke, foot y 0, looks to -x and up"""
    m=M(); m.lathe([(0,0),(4,0),(4,.8),(3,1.8),(2.6,8.4),(3.4,9.4),(3.4,10.2),(0,10.2)],WHT,28); m.box(0,10,0,6.4,3.4,8.4,'#c9ccca',.4,zone='M'); m.box(2.5,13,0,4,3,5,STD,.25,zone='M')
    for s in(-1,1): m.ext([(-2.6,0),(2.6,0),(1.5,8),(-1.5,8)],1.3,WHT,'z',.15,(0,12.4,s*4.6)); m.cyl(0,19,s*4.6-.9,1.4,1.8,STD,18,'z',zone='M')
    c0=A(-1,19,0); T=Rz(52); f=lambda r,a,o=0:(A(r*math.cos(a),r*r/40+2+o,r*math.sin(a))@T.T+c0); R_=np.linspace(0,16,9); An=np.linspace(0,2*np.pi,41); m.sheet(np.array([[f(r,a) for a in An] for r in R_]),'#f0eee6','R',True)
    m.lathe([(15.9,8.4),(16.4,8.4),(16.4,8.9),(15.9,8.9)],OR,40,c0,T=T); 
    for i in range(12): a=i*math.pi/6; m.tube([f(r,a,-.5) for r in(2,5,8,11,13.6,15.8)],.2,ST,5,'M',cap=False); m.tube([f(3,a,-3.4),f(9,a,-.8)],.16,ST,5,'M',cap=False)
    m.lathe([(8,.9),(8.3,.9),(8.3,1.3),(8,1.3)],ST,32,c0,T=T,zone='M'); m.lathe([(0,-1.6),(3.2,-1.6),(3.2,.4),(2,1.9),(0,1.9)],STD,20,c0,T=T,zone='M'); m.bar(tuple(A(-3.2,-1,0)@T.T+c0),tuple(A(3.2,-1,0)@T.T+c0),1.6,STD,'M')
    F_=A(0,14.6,0)@T.T+c0; [m.tube([f(11,a),F_],.17,ST,6,'M') for a in(.5,2.6,4.7)]; m.lathe([(0,-1.6),(.7,-1.5),(1.3,.4),(1.3,1.3),(0,1.5)],OR,16,F_,T=T); return bake(m,5.4,7,.5,0.,var=.0)
def watertower():
    m=M(); c=ST
    for a in(-1,1):
        for b in(-1,1): m.bar((a*8.3,-1,b*8.3),(a*7.2,41,b*7.2),1.2,c,'M'); m.box(a*8.3,-1,b*8.3,3.4,1.9,3.4,CON,.2,zone='C')
    for i in range(4):
        y,Y=1+i*10,1+(i+1)*10; p,q=8.2-.27*i,8.2-.27*(i+1)
        for s in(-1,1): m.bar((-q,Y,s*q),(q,Y,s*q),.6,c,'M'); m.bar((s*q,Y,-q),(s*q,Y,q),.6,c,'M'); m.tube([(-p,y,s*p),(q,Y,s*q)],.16,STD,5,'M',cap=False); m.tube([(p,y,s*p),(-q,Y,s*q)],.16,STD,5,'M',cap=False); m.tube([(s*p,y,-p),(s*q,Y,q)],.16,STD,5,'M',cap=False); m.tube([(s*p,y,p),(s*q,Y,-q)],.16,STD,5,'M',cap=False)
    pr=[(0,38),(3,38.2),(6.5,39.2),(9.6,41),(11.8,43.2),(13,46),(13.2,49),(13.2,55),(12.6,57.2),(11,59),(8.4,60.6),(5,61.7),(1.6,62.2),(1.6,63),(0,63.2)]; m.lathe(pr,WHT,44); m.lathe([(13.22,50),(13.32,50.05),(13.32,53.6),(13.22,53.65)],OR,44); m.lathe([(13.22,49),(13.3,49.05),(13.3,49.5),(13.22,49.55)],BL,44)
    for i in range(16): a=i*math.pi/8+.1; m.tube([(math.cos(a)*r*1.004,y,math.sin(a)*r*1.004) for r,y in pr[4:13]],.07,'#c4c4bd',3,cap=False)
    m.cyl(0,-.5,0,1.5,40,'#c9ccca',18,zone='M'); m.lathe([(12.2,43.4),(16.6,43.4),(16.6,44.2),(12.2,44.2)],STD,40,zone='Q'); [m.bar((math.cos(v)*8,38.6,math.sin(v)*8),(math.cos(v)*16,43.5,math.sin(v)*16),.5,STD,'M') for v in np.arange(8)*math.pi/4+.39]; [m.bar((0,y,8),(0,y,16.4),.35,STD,'M') for y in(12,26)]
    for i in range(20):
        if i in(4,5): continue
        a,b=i*math.pi/10,(i+1)*math.pi/10; [m.tube([(math.cos(a)*16.3,44.2+h,math.sin(a)*16.3),(math.cos(b)*16.3,44.2+h,math.sin(b)*16.3)],.11,YE,5,'M',cap=False) for h in(1.6,2.8)]; m.tube([(math.cos(a)*16.3,44,math.sin(a)*16.3),(math.cos(a)*16.3,47,math.sin(a)*16.3)],.1,YE,5,'M',cap=False)
    m.cyl(0,63,0,.4,.9,'#ff5a4a',10,zone='G'); m.box(5,-1,0,6,7,6,'#cfc4ad',.15,zone='L'); m.box(5,6,0,7,.7,7,CON2,.12,zone='C'); m.box(8.05,0,0,.2,5.6,2.8,BL,.04,zone='M'); m.box(5,2.6,3.05,2.4,1.8,.15,'#43627a',.03)
    return bake(m,6,7,.5,0.,var=.0,dirt=.08)
def crawler():
    """transporter: 4 double tracks, deck 44 x 32, top y 11, 6.4 free below, cabins at two corners"""
    m=M(); G_='#8d9184'
    m.box(0,7,0,44,3.4,32,G_,.3,zone='M'); m.box(0,10.2,0,43,.74,31,'#6f746c',.08,zone='Q'); [m.box(0,6.4,z,42,1.2,1.6,STD,.1,zone='M') for z in(-9,0,9)]; [m.box(x,6.2,0,1.6,1.2,30,STD,.1,zone='M') for x in(-10,10)]
    for sx in(-1,1):
        for sz in(-1,1):
            X,Z=sx*15.5,sz*12.6; m.lathe([(0,3.4),(2.8,3.4),(2.8,4),(2,4.6),(2,7),(0,7)],ST,18,(X,0,Z),zone='M')
            for q in(-2.4,2.4): # one track: plates round an oval
                L_,r=4.6,2.35; pts=[]; k=30; per=4*L_+2*math.pi*r
                for i in range(k):
                    s=per*i/k
                    if s<2*L_: x,y,a=-L_+s,2*r,0
                    elif s<2*L_+math.pi*r: t=(s-2*L_)/r; x,y,a=L_+r*math.sin(t),r+r*math.cos(t),-math.degrees(t)
                    elif s<4*L_+math.pi*r: x,y,a=L_-(s-2*L_-math.pi*r),0,180
                    else: t=(s-4*L_-math.pi*r)/r; x,y,a=-L_-r*math.sin(t),r-r*math.cos(t),180-math.degrees(t)
                    T=Rz(a); m.box(X+x,y-.02-.18,Z+q,per/k-.12,.36,3.2,'#4b4740' if i%2 else '#565149',.03,T,'M')
                m.box(X,1.0,Z+q,2*L_,2.6,2.4,STD,.15,zone='M'); [m.cyl(X+x,2.35,Z+q-1.35,1.7 if abs(x)>3 else 1.0,2.7,G_,14,'z',zone='M') for x in(-4.4,-1.5,1.5,4.4)]
            m.box(X,3.2,Z,5,1.6,6.6,YE,.2,zone='M')
    # side: louvres, lamps, stairs are ladders of the map, edge stripes, cabins, rails
    for s in(-1,1):
        for i in range(5): m.box(-16+i*8,7.7,s*16.05,5.4,2,.3,STD,.05,zone='M'); [m.box(-16+i*8,8.0+k*.55,s*16.25,5,.2,.14,ST,.02,zone='M') for k in range(3)]
        m.box(0,10.3,s*16.0,44.2,.55,.5,YE,.05); m.box(s*22.0,10.3,0,.5,.55,32,YE,.05); [m.box(s*22.1,8.4,z,.3,.8,1.4,'#ffe2a6',.06,None,'G') for z in(-10,10)]
    for sx,sz in((-1,-1),(1,1)):
        X,Z=sx*18.4,sz*18.6; m.box(X,7.2,Z,6,6,5,WHT,.3); m.box(X+sx*.4,10,Z+sz*.3,5.6,2.2,4.8,'#22384a',.15); m.box(X,13.2,Z,6.6,.4,5.6,STD,.12,zone='M'); m.box(X,6.6,Z,5.4,.7,4.4,STD,.1,zone='M')
    for x0,x1,z in((-21,-6,-15.6),(6,21,-15.6),(-21,-6,15.6),(6,14,15.6)): [m.tube([(x0,10.9+h,z),(x1,10.9+h,z)],.12,YE,6,'M') for h in(1.6,3)]; [m.tube([(x,10.9,z),(x,13.9,z)],.12,YE,6,'M') for x in np.linspace(x0,x1,4)]
    m.box(-12,10.9,4,9,4.6,6,'#c9ccca',.2,zone='M'); [m.box(-12,11.6+.6*i,7.05,7.6,.25,.12,STD,.02,zone='M') for i in range(5)]; m.lathe([(0,0),(1.5,0),(1.5,.4),(0,.5)],STD,16,(-13.6,15.5,4),zone='M'); m.tube([(-9.2,15.4,4),(-9.2,17.4,4),(-8.4,18,4)],.35,STD,8,'M')
    m.box(12,10.9,-4,5,3.2,8,YE,.2,zone='M'); m.lathe([(0,-2.4),(1.7,-2.4),(1.7,2.4),(0,2.4)],DK,18,(4,12.7,-9),'x',zone='M')
    return bake(m,6,6,.6,0.,var=.03,scale=18,dirt=.16,dirth=2)
def shed():
    """open steel roof 34 x 24, 13 high in the middle, shelves on the back side"""
    m=M()
    for x in(-16,0,16):
        for z in(-11.2,11.2): m.box(x,-1,z,1.1,13,1.1,STD,.08,zone='M'); m.box(x,-1,z,2.4,1.6,2.4,CON,.12,zone='C')
        m.bar((x,11.6,-11.8),(x,14.6,0),.8,STD,'M'); m.bar((x,14.6,0),(x,11.6,11.8),.8,STD,'M'); m.bar((x,11.8,-11),(x,11.8,11),.35,STD,'M'); m.bar((x,11.8,0),(x,14.4,0),.35,STD,'M')
    for s in(-1,1):
        T=Rx(s*math.degrees(math.atan2(3,11.8))); c=A(0,13.65,s*6.1); m.box(c[0],c[1]-.15,c[2],36,.3,12.7,'#c8c2b2',.05,T,'Y'); [m.box(-18+4*i,c[1]+.12,c[2],.22,.16,12.7,'#a39d8e',.02,T,'Y') for i in range(1,9)]; m.box(0,11.7,s*12.2,36.2,.5,.5,ST,.08,zone='M'); [m.box(0,14.0-(11-q*3.1)*.254,s*(11-q*3.1),33,.3,.3,ST,.04,zone='M') for q in range(3)]
        m.box(0,11.9,s*4.5,3.2,.3,.8,'#fff0cc',.05,None,'G')
    m.box(0,14.95,0,36.2,.3,1.1,ST,.08,zone='M'); return bake(m,7,6,.55,0.,var=.03,scale=14,dirt=.1)
def fairing():
    """half of a payload fairing on a trailer, 30 long along x"""
    m=M(); r=5.6; X=np.r_[np.linspace(-14,4,7),np.linspace(6,14.6,8)]; rad=lambda x:r if x<=4 else r*math.sqrt(max(0,1-((x-4)/10.9)**2))**1.15; An=np.linspace(-.06,math.pi+.06,19); P=np.array([[(x,4.6-rad(x)*math.sin(a)+r*0+3.4,rad(x)*math.cos(a)) for a in An] for x in X]); P[:,:,1]=np.maximum(P[:,:,1],2.4)
    m.sheet(P[::-1],WHT,'R'); Q=P.copy(); n=Q-np.stack([P[:,:,0],np.full(P.shape[:2],8.0),0*P[:,:,2]],-1); l=np.maximum(np.linalg.norm(n,axis=2,keepdims=True),1e-6); Q=Q-n/l*.4; m.sheet(Q,'#c99a5a','R')
    for s in(0,-1): p=P[:,s]; q=Q[:,s]; m.tube([(a+b)/2 for a,b in zip(p,q)],.26,'#c6c8c6',6,'M')
    for x in(-12,-7,-2,3): m.tube([Q[np.abs(X-x).argmin(),j] for j in range(0,19,2)],.2,'#b28449',5,cap=False)
    m.box(-1,1.7,0,30,.8,4.6,YE,.12,zone='M'); [m.box(x,1.8,0,1.2,1.8,7.6,STD,.1,zone='M') for x in(-10,0,8)]; [m.cyl(x,1.25,z-.55,1.25,1.1,'#26282b',16,'z',b=.15) for x in(-11.4,-8.6) for z in(-2.9,2.9)]; m.box(13,.0,0,.7,2,.7,STD,.05,zone='M'); m.box(13,-.1,0,2,.3,2,STD,.05,zone='M'); m.bar((14,2,0),(18.4,1.4,0),.6,STD,'M')
    return bake(m,5,5,.55,0.,var=.0)
def fence():
    """20 long along x, 8 high + three barbed wires leaning to -z (outside)"""
    m=M(ao=False); 
    for x in(-10,0): m.tube([(x,-1.5,0),(x,8.3,0),(x,9.6,-1.0)],.17,ST,5,'M',cap=False); m.box(x,-1.4,0,1.3,1.85,1.3,CON,.04,zone='C')
    for y in(.5,8.1): m.tube([(-10,y,0),(10,y,0)],.11,ST,5,'M',cap=False)
    for i in range(3): m.tube([(-10,8.6+i*.45,-.3-i*.32),(10,8.6+i*.45,-.3-i*.32)],.05,STD,3,'M',cap=False)
    k=0
    for d in(1,-1): # mesh: slanted wires, seen from both sides
        for i in range(-4,11):
            x0=-10+i*2; a,b=(x0,.5),(x0+7.6,8.1); t0,t1=max(0,(-10-x0)/7.6),min(1,(10-x0)/7.6)
            if t1<=t0: continue
            p,q=[(x0+7.6*t)*d for t in(t0,t1)],[.5+7.6*t for t in(t0,t1)]; m.tube([(p[0],q[0],0),(p[1],q[1],0)],.045,'#9aa2a8',3,'M',cap=False)
    return bake(m,99,2,.1,False,var=0,back=False)
def gate():
    """closed sliding gate over a road, 24 wide, 8 high, with posts and lamp"""
    m=M()
    for x in(-12.4,12.4): m.box(x,-1.5,0,2.2,11,2.2,CON,.2,zone='C'); m.box(x,9.5,0,2.7,.5,2.7,CON2,.12,zone='C'); m.box(x,10,0,.9,.9,.9,'#ffb04a',.2,None,'G')
    for y in(.5,4.2,7.8): m.box(0,y,0,22.8,.5,.5,BL,.08,zone='M')
    for x in(-11.2,-5.6,0,5.6,11.2): m.box(x,.5,0,.5,7.6,.5,BL,.08,zone='M')
    [m.box(-10.7+i*.95,.9,0,.16,7,.16,ST,.02,zone='M') for i in range(23)]; [m.cyl(x,.05,-.3,.5,.6,DK,12,'z',zone='M') for x in(-9,0,9)]
    for i in range(5): m.box(-4+i*2,4.0,.35,1.2,.9,.12,RED if i%2==0 else WHT,.03)
    return bake(m,8,3,.5,0.,var=0)
def guard():
    """guard house 10 x 8, window all round, open door side -z; light roof; boom 14 long to +x"""
    m=M(); m.box(0,-1.5,0,11,1.6,9,CON2,.12,zone='C'); m.box(0,.05,0,9.4,.1,7.4,'#77746b',.02)
    for x,z,w,d in((0,3.7,10,.6),(4.7,0,.6,7.4),(-4.7,0,.6,7.4)): m.box(x,.1,z,w,3.3,d,'#cfc4ad',.08,zone='L')
    for s in(-1,1): m.box(s*3.4,.1,-3.7,3.2,3.3,.6,'#cfc4ad',.08,zone='L')
    for x in(-4.6,4.6):
        for z in(-3.6,3.6): m.box(x,3.3,z,.8,4.6,.8,'#cfc4ad',.08,zone='L')
    for s in(-1,1): m.box(s*1.7,.1,-3.7,.4,7.6,.8,BL,.05,zone='M')
    for x,z,w,d in((0,3.7,10.4,1.0),(4.7,0,1.0,7),(-4.7,0,1.0,7)): m.box(x,3.3,z,w,.3,d,CON2,.06,zone='C')
    m.box(0,7.7,0,12.6,.8,10.6,CON2,.2,zone='C'); m.box(0,7.5,0,9.6,.2,7.6,'#e4e0d4',.03); m.box(0,7.35,0,3,.2,.7,'#fff0cc',.04,None,'G'); m.box(0,8.4,0,11,.3,9,'#c9c4b6',.1,zone='A'); m.box(2,8.6,1,3,1.6,2.6,'#c9ccca',.15,zone='M')
    m.box(0,3.4,2.6,8.6,.25,1.8,'#8a6840',.04,zone='W'); screen(m,-2,3.7,2.9,1.8,1.4,Ry(180),2,(0,0,0)) if 0 else m.box(-2,3.7,2.8,1.8,1.4,.4,STD,.08); m.box(2.2,3.65,2.6,1.2,.35,.9,RED,.06)
    m.box(7.2,-1.2,2,1.6,5,1.6,YE,.12,zone='M'); [m.box(8.4+i*2.6+1.3,3.2,2,2.56,.42,.42,WHT if i%2 else RED,.04) for i in range(5)]; m.box(6.0,2.8,2,1.4,1.2,1.2,STD,.1,zone='M'); return bake(m,7,5,.58,0.,var=.03,scale=12,dirt=.12)
def hutm():
    """equipment hut 12 x 8 x 8 with cable pipe and air condition"""
    m=M(); m.box(0,-1.5,0,13,1.7,9,CON2,.12,zone='C'); m.box(0,.2,0,12,7.6,8,'#cfc4ad',.12,zone='L'); m.box(0,7.8,0,13.2,.7,9.2,CON2,.15,zone='C'); m.box(-3,.2,4.05,3.4,6.6,.2,BL,.05,zone='M'); m.box(-3,6.8,4.4,4.4,.3,1.6,BL,.05,zone='M'); m.box(2.6,3,4.4,3.4,2.8,1.4,'#c9ccca',.12,zone='M'); [m.box(2.6,3.4+.4*i,5.15,3,.16,.1,STD,.02,zone='M') for i in range(5)]; [m.box(6.05,1.6+i*.6,0,.2,.3,5,STD,.03,zone='M') for i in range(7)]; m.box(-2,8.5,-1,3,1,3,'#c9ccca',.12,zone='M'); m.cyl(4,8.5,-2,.16,9,'#dfe2e4',7,zone='M'); m.box(-5,8.5,2,.7,.6,.7,'#ff8a4a',.12,None,'G'); return bake(m,6,5,.55,0.,var=.03,scale=12,dirt=.14)
def helipad():
    """round landing place r 17, top .5"""
    m=M(); m.lathe([(0,-1),(17.6,-1),(17.6,.2),(17.2,.5),(0,.5)],'#8f8c84',44,zone='C'); m.lathe([(15.4,.68),(14.4,.68)],WHT,44); [m.box(s*3.6,.5,0,1.4,.16,11,WHT,.03) for s in(-1,1)]; m.box(0,.5,0,5.8,.155,1.4,WHT,.03)
    for i in range(12): a=i*math.pi/6; m.lathe([(0,0),(.4,0),(.32,.3),(0,.36)],'#8dffa8',8,(math.cos(a)*16.6,.5,math.sin(a)*16.6),zone='G')
    return bake(m,4,3,.4,0.,var=.05,scale=12)
def pickup():
    """pick-up truck, 17 long along x (front +x), paint = colour of the piece"""
    m=M(); W_=6.4; GL='#1f2d38'; P=lambda *a,b=.2:m.box(*a,'#ffffff',b,None,'P')
    m.box(0,1.5,0,16,.9,5.4,DK,.1,zone='M'); P(6.0,2.0,0,4.4,2.2,W_,b=.35); P(1.4,2.0,0,5.6,2.4,W_,b=.2); P(-5.0,2.0,0,7.4,.5,W_)
    for s in(-1,1): P(-5.0,2.3,s*2.95,7.4,2.0,.5,b=.15)
    P(-8.5,2.3,0,.4,1.9,6.0,b=.12); m.box(-5,2.45,0,7.0,.14,5.4,'#4a4c4c',.03,zone='M'); [m.box(-5,2.55,q,7.0,.1,.3,'#5f6263',.02,zone='M') for q in(-2,-1,0,1,2)]
    m.ext([(-2.2,0),(3.6,0),(2.0,2.5),(-1.7,2.5)],5.9,GL,'z',.15,(1.0,4.35,0)); P(1.2,6.75,0,3.9,.35,5.7,b=.16)
    for x0,y0,x1,y1 in((-1.2,4.4,-.7,6.9),(1.7,4.4,1.6,6.9),(4.55,4.35,3.1,6.9)): [m.bar((x0,y0,s*2.98),(x1,y1,s*2.82),.34,'#ffffff','P') for s in(-1,1)]
    m.box(8.35,1.5,0,.6,1.0,6.6,DK,.15,zone='M'); m.box(-8.8,1.5,0,.5,.8,6.4,DK,.12,zone='M'); m.box(8.25,2.7,0,.16,1.1,3.6,'#23272b',.04); [m.box(8.27,2.75,s*2.45,.16,.9,1.0,'#fff2cf',.05,None,'G') for s in(-1,1)]; [m.box(-8.74,3.1,s*2.7,.12,1.0,.5,'#d8402c',.03,None,'G') for s in(-1,1)]; [m.box(8.33,2.85+i*.3,0,.1,.08,3.4,ST,.02,zone='M') for i in range(3)]
    for s in(-1,1): m.box(1.9,4.3,s*3.35,.4,.7,.7,DK,.1); m.box(.4,3.6,s*3.24,.8,.16,.1,DK,.03); m.box(1.7,2.3,s*3.21,.07,2,.04,DK,.01)
    for x in(5.2,-5.2):
        for s in(-1,1): m.lathe([(0,-.55),(1.0,-.5),(1.55,-.55),(1.75,-.3),(1.75,.3),(1.55,.55),(1.0,.5),(0,.55)],'#25272a',18,(x,1.75,s*2.75),'z'); m.lathe([(0,0),(.95,0),(.95,.12),(.4,.2),(0,.2)],'#b9bec1',14,(x,1.75,s*2.75+(.5 if s>0 else -.5)),'z',zone='M',T=None if s>0 else Ry(180)); m.lathe([(1.85,-.35),(2.2,-.35),(2.2,.35),(1.85,.35)],DK,16,(x,1.75,s*2.95),'z',a0=180,a1=360)
    m.box(-6.2,2.6,.6,2.4,1.7,2.2,'#a8743f',.12,Ry(12),'W'); m.lathe([(0,0),(.8,0),(.8,2.1),(0,2.1)],BL,12,(-3.4,2.6,-1.6),zone='M'); return bake(m,5,4,.6,0.,var=.0,dirt=.12,dirth=2)
def campset():
    """logs / crates round a fire place (fire = effect), folding chairs, cool box. r 7"""
    m=M(); 
    for i in range(9): a=i*2*math.pi/9; m.box(math.cos(a)*2.5,-.3,math.sin(a)*2.5,1.2,1.1,1.0,H('#8d7a66')*(.85+.25*((i*5)%3)/2),.28,Ry(-math.degrees(a)+20*i),'K')
    m.cyl(0,-.2,0,2.1,.32,'#2f2a26',14,zone='E'); 
    for a in(20,80,140): T=Ry(a); p=lambda x,y,z:rot((x,y,z),T); m.tube([p(-1.7,.3,0),p(1.7,.9,0)],.32,'#5b4028',8,'W')
    for a,c in((10,'#b8432c'),(75,BL),(200,'#5f7f4a'),(300,'#b8432c')):
        T=Ry(a); P=lambda x,y,z:rot((x,y,z),T); q=6.4
        for s in(-1,1): m.tube([P(s*1.1,0,q-1),P(s*1.1,3,q+1.1)],.1,ST,5,'M'); m.tube([P(s*1.1,0,q+1.1),P(s*1.1,2.3,q-1.1)],.1,ST,5,'M'); m.box(*P(s*1.25,2.35,q),.3,.16,2.3,ST,.04,T,'M')
        m.box(*P(0,1.45,q),2.1,.14,2,c,.04,T,'F'); m.box(*P(0,1.7,q+1.05),2.1,2.0,.14,c,.04,T@Rx(14),'F')
    m.box(5.4,0,-4.6,2.6,1.7,1.7,'#e9e6dc',.2,Ry(30)); m.box(5.4,1.7,-4.6,2.7,.4,1.8,BL,.12,Ry(30)); return bake(m,6,3,.6,0.,var=.04,scale=5)
def hoop():
    m=M(); m.box(0,0,-1,3.6,1,4,STD,.25,zone='M'); m.cyl(0,.6,0,.28,13,ST,10,zone='M'); m.bar((0,12.4,0),(0,13.4,2.6),.4,ST,'M'); m.box(0,11.6,2.8,6,4,.25,WHT,.08); m.box(0,12.3,2.97,2.2,.16,.08,RED,.02); [m.box(s*1.1,12.3,2.97,.16,1.7,.08,RED,.02) for s in(-1,1)]; m.box(0,14,2.97,2.3,.16,.08,RED,.02); m.lathe([(.78,0),(.95,0),(.95,.14),(.78,.14)],OR,18,(0,12.2,4.0),zone='M'); [m.tube([(math.cos(a)*.86,12.2,4+math.sin(a)*.86),(math.cos(a+.3)*.5,10.8,4+math.sin(a+.3)*.5)],.03,'#eeeeee',3,cap=False) for a in np.arange(10)*math.pi/5]; return bake(m,8,3,.5,0.,var=0)
# --- plants ------------------------------------------------------------------------------------------
def cactus(k):
    """saguaro with ribs; k 0 tall with 3 arms, 1 young, 2 two arms low"""
    m=M(); n=9; g=np.random.default_rng(k)
    def arm(P,r):
        P=np.array(P,float); q=[]; k_=4
        for a,b,c,d in zip(np.r_[P[:1]*2-P[1:2],P[:-2]],P[:-1],P[1:],np.r_[P[2:],P[-1:]*2-P[-2:-1]]):
            for t in np.linspace(0,1,k_,endpoint=False): q.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
        q=np.array(q+[P[-1]]); t=np.gradient(q,axis=0); t/=np.linalg.norm(t,axis=1,keepdims=True); R_=[]; col=[]; e=np.cross(t[0],[0,0,1.]) if abs(t[0][2])<.9 else np.cross(t[0],[1.,0,0])
        for i,(p,d) in enumerate(zip(q,t)):
            e=e-(e@d)*d; e/=np.linalg.norm(e); f=np.cross(d,e); u=i/(len(q)-1); s=r*(1 if u<.88 else math.sqrt(max(.0,1-((u-.88)/.12)**2)))*(1+.06*math.sin(i*1.7)); R_.append([p+s*(1 if j%2==0 else .80)*(math.cos(math.pi*j/n)*e+math.sin(math.pi*j/n)*f) for j in range(2*n+1)]); col.append([H('#86b06c')*(1.0 if j%2==0 else .62)*(.8+.28*u) for j in range(2*n+1)])
        m.sheet(np.array(R_)[:,::-1],np.clip(np.array(col),0,1)[:,::-1],'N')
    if k==0: arm([(0,-1,0),(.1,6,0),(-.1,13,.1),(.1,21,0)],1.45); arm([(.8,7.4,0),(3.4,7.6,.3),(4.5,9.4,.4),(4.6,15.4,.3)],1.0); arm([(-.8,10,.2),(-3.0,10.2,-.2),(-3.9,11.8,-.3),(-3.8,17,-.4)],.95); arm([(0,11.4,.9),(.3,11.8,2.6),(.4,13,3.3),(.4,16,3.2)],.8)
    if k==1: arm([(0,-1,0),(.1,3,0),(0,6.4,.1),(.1,9.6,0)],1.35); arm([(1,3.4,.2),(2.6,3.6,.3),(3.1,4.6,.3),(3.1,6.6,.3)],.8)
    if k==2: arm([(0,-1,0),(.2,4,0),(0,9,.1),(.2,15,.2)],1.5); arm([(-1,4.6,0),(-3.6,4.8,0),(-4.4,6.6,.1),(-4.3,11.4,0)],1.05); arm([(1,6.4,0),(3.1,6.7,-.2),(3.9,8.2,-.3),(3.9,11,-.2)],.95)
    for i in range(7): a=g.uniform(0,6.28); m.lathe([(0,0),(.3,.1),(.22,.45),(0,.5)],'#e98aa8',6,(math.cos(a)*.7,{0:20.6,1:9.2,2:14.6}[k],math.sin(a)*.7),zone='N')
    return bake(m,9,4,.5,0.,var=.05,scale=4,back=False)
def leaves(m,L,col,z='N'):
    """triangles seen from both sides. L = [(3 points, brightness)]"""
    T=np.array([t for t,_ in L],float); f=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); f/=np.maximum(np.linalg.norm(f,axis=1,keepdims=True),1e-9); n=f*.35+A(0,.8,0)+T.mean(1)*A(.12,0,.12); n/=np.linalg.norm(n,axis=1,keepdims=True); C=np.array([[H(col)*b*(.62 if j==0 else 1.05) for j in range(3)] for _,b in L]).clip(0,1); K=len(T)
    m.z.setdefault(z,[]).append((np.r_[T.reshape(-1,3),T.reshape(-1,3)],np.r_[np.repeat(n,3,0),np.repeat(n,3,0)],np.r_[np.arange(K*3).reshape(-1,3),(np.arange(K*3).reshape(-1,3)+K*3)[:,::-1]],np.r_[C.reshape(-1,3),C.reshape(-1,3)*.92]))
def plant(kind,seed=1):
    m=M(ao=False); g=np.random.default_rng(seed); L=[]
    if kind=='sage': # thick bush 8 wide, 6 high, a man can hide in it
        for i in range(250):
            a=g.uniform(0,6.283); e=math.asin(g.uniform(.02,1)); R=g.uniform(.62,1.0); c=A(math.cos(a)*math.cos(e)*4.1,math.sin(e)*5.4+.3,math.sin(a)*math.cos(e)*4.1)*R; d=c/np.linalg.norm(c)+g.normal(size=3)*.45; d/=np.linalg.norm(d); u=np.cross(d,g.normal(size=3)); u/=np.linalg.norm(u); s=g.uniform(.8,1.35); L.append(((c-d*s*.5,c+u*s*.42+d*s*.2,c-u*s*.42+d*s*.5),(.68+.5*c[1]/6)*g.uniform(.85,1.12)))
        for i in range(26): a=g.uniform(0,6.283); r=g.uniform(1.5,3.6); b=A(g.uniform(-.6,.6),0,g.uniform(-.6,.6)); t=A(math.cos(a)*r,g.uniform(2.5,5),math.sin(a)*r); w=np.cross(t-b,A(0,1,0)); w/=np.linalg.norm(w); L.append(((t,b+w*.14,b-w*.14),.45))
        leaves(m,L,'#93a06c')
    if kind=='dry': # tumble bush 3.6 wide
        for i in range(54): a,e=g.uniform(0,6.283),g.uniform(.2,1.4); l=g.uniform(1.6,2.9); D=A(math.cos(a)*math.cos(e),math.sin(e),math.sin(a)*math.cos(e)); u=np.cross(D,g.normal(size=3)); u/=np.linalg.norm(u); b=D*g.uniform(0,.7); L.append(((b,b+D*l+u*.16,b+D*l*.7-u*.22),g.uniform(.8,1.15)))
        leaves(m,L,'#b79c62')
    if kind=='agave':
        for i in range(26): k=i/26; a=i*2.4; e=.25+1.15*k; l=3.3-1.1*k; D=A(math.cos(a)*math.cos(e),math.sin(e),math.sin(a)*math.cos(e)); u=A(-math.sin(a),0,math.cos(a)); c=D*l*.42; L+=[((A(0,.1,0),c+u*.42+A(0,-.12,0),c-u*.42+A(0,-.12,0)),.8+.2*k),((D*l,c+u*.42,c-u*.42),1.0)]
        leaves(m,L,'#7f9a7a')
    if kind=='grass':
        for i in range(34): a=g.uniform(0,6.283); r=g.uniform(0,.9); b=A(math.cos(a)*r,-.1,math.sin(a)*r); t=b+A(math.cos(a)*g.uniform(.3,1.0),g.uniform(1.1,2.1),math.sin(a)*g.uniform(.3,1.0)); u=A(-math.sin(a),0,math.cos(a))*.13; L.append(((t,b+u,b-u),g.uniform(.85,1.15)))
        leaves(m,L,'#cbb273')
    return {z:tuple(np.concatenate([q[i]+(sum(len(p[0]) for p in l[:j]) if i==2 else 0) for j,q in enumerate(l)]) for i in range(4)) for z,l in m.z.items()}
def tracks():
    """marks of tyres in the sand, 30 long along x, flat (y .17)"""
    m=M(ao=False); [m.box(-14+i*1.5,.16,z,1.0,.02,1.3,'#b08e5f',.0,zone='E') for i in range(20) for z in(-2.6,2.6)]; return bake(m,99,2,0,False,var=0,back=False)
def firedrum():
    """old oil drum with holes, open top at y 4.6 (fire = effect), r 1.5"""
    m=M(); m.lathe([(0,0),(1.5,0),(1.5,1.4),(1.6,1.5),(1.5,1.6),(1.5,3.0),(1.6,3.1),(1.5,3.2),(1.5,4.6),(1.36,4.6),(1.36,3.6),(0,3.6)],'#7a4a33',18,zone='X'); [m.box(math.cos(a)*1.5,.7+(i%2)*1.5,math.sin(a)*1.5,.12,.5,.5,'#ffab4a',.0,Ry(-math.degrees(a)),'G') for i,a in enumerate(np.arange(8)*math.pi/4)]; [m.box(math.cos(a)*.6,3.4,math.sin(a)*.6,.4,1.5,.4,'#4b3323',.0,Ry(a*50)@Rx(20),'W') for a in(0,2.1,4.2)]
    return bake(m,6,3,.55,0.,var=.1,scale=2)
MAKE={'SoftFireDrum':firedrum,'SoftCryoSphere':sphere,'SoftCryoTank':dewar,'SoftVaporiser':vapor,'SoftValveSkid':skid,'SoftPipeBridge':pipebridge,'SoftRadarBase':radarbase,'SoftRadarDish':radardish,'SoftWaterTowerV6':watertower,'SoftCrawler':crawler,'SoftYardShed':shed,'SoftFairingTrailer':fairing,'SoftFence20':fence,'SoftRoadGate':gate,'SoftGuardHouse':guard,'SoftEquipHut':hutm,'SoftHelipad':helipad,'SoftPickup':pickup,'SoftCampSet':campset,'SoftBasketHoop':hoop,
 'CactusA':lambda:cactus(0),'CactusB':lambda:cactus(1),'CactusC':lambda:cactus(2),'SoftSage':lambda:plant('sage'),'SoftDry':lambda:plant('dry'),'SoftAgave':lambda:plant('agave'),'SoftGrass':lambda:plant('grass')}
if __name__=='__main__': save('/root/v6/rocket_base',MAKE,sys.argv[1:])
