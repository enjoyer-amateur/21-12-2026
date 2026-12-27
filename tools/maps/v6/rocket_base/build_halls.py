"""Buildings of the base: assembly hall, blast bunker, crew camp. Origin = middle of the floor, inside sizes like kit.hall"""
from lib import *
CON='#b4aa98'; CON2='#978e80'; DK='#3b3a3a'; ST='#737a82'; STD='#434951'; YE='#e2a92e'; WHT='#d9d5ca'; BL='#3d5f86'; OR='#c9602f'
def side(m,w,d,k):
    """box on a wall: B(along, y, out, width, height, thick, colour, bevel, zone). k: N E S W, out = away from the building, measured from the outer face"""
    T=Ry({'N':180,'E':90,'S':0,'W':270}[k]); D={'N':d/2,'S':d/2,'E':w/2,'W':w/2}[k]
    P=lambda a,y,o:tuple(np.array([a,y,D+o],float)@T.T)
    def B(a,y,o,W,Hh,t,c,b=.1,zone='R'): m.box(*P(a,y,o+t/2),W,Hh,t,c,b,T,zone)
    B.P=P; B.T=T; return B
def screen(m,x,y,z,w,h,T=np.eye(3),kind=0,at=(0,0,0)):
    """monitor picture: dark blue glass with glowing curves, looks to +z of T"""
    g=np.random.default_rng(kind); P=lambda a,b,c:tuple(np.array([x+a,y+b,z+c],float)@T.T+np.asarray(at)); m.box(*P(0,0,0),w,h,.12,'#0f2536',.02,T,'G')
    c=['#5fd0ff','#7dffb0','#ffd36a','#ff7a5a'][kind%4]
    if kind%3==0: pts=[P(-w*.42+w*.84*i/9,h*(.2+.55*(i/9)**.6)+h*.04*g.uniform(-1,1),.1) for i in range(10)]; m.tube(pts,h*.018,c,4,'G',cap=False); [m.box(*P(-w*.42+w*.84*i/6,h*.12,.07),w*.01,h*.72,.03,'#1f4a66',.004,T,'G') for i in range(7)]
    elif kind%3==1: [m.box(*P(-w*.4+w*.8*(i+.5)/8,h*.12,.07),w*.06,h*g.uniform(.1,.7),.04,c if i%3 else '#ffd36a',.004,T,'G') for i in range(8)]
    else: [m.box(*P(-w*.4+w*.4*g.uniform(.3,1),h*(.14+.72*i/6),.07),w*g.uniform(.3,.75)*.8,h*.05,.04,c if i%2 else '#cfe6f2',.004,T,'G') for i in range(6)]
def assembly():
    w,d,h=86,58,50; m=M(); N_,E,S_,W=[side(m,w,d,k) for k in 'NESW']; bay=14.333
    # floor
    m.box(0,-1.5,0,w+1,.9,d+1,CON2,.05,zone='C')
    for i in range(6):
        for j in range(4): q=H('#8f938f')*(.96+.07*((i*3+j*5)%4)/3); m.box(-43+bay*(i+.5),-.1,-29+14.5*(j+.5),bay-.1,.14,14.4,q,.02,zone='C')
    for s in(-1,1): m.box(s*15,.05,-4,.5,.08,48,YE,.02,zone='R')
    # walls: base, cladding in fields, frame outside
    def field(B,a,L,y0,y1,z='Y',c=WHT): B(a,y0,-1.35,L,y1-y0,1.25,c,.05,z)
    for B,L,k in((E,55.2,'E'),(W,55.2,'W'),(S_,86,'S')):
        n=6 if k=='S' else 4; b=L/n
        if k=='W': field(B,0,L,0,3.4,'C',CON); field(B,0,L,3.4,50)
        if k=='S': field(B,0,L,0,3.4,'C',CON); field(B,0,L,8,50); [B(-L/2+.7+i*(L-1.4)/6,3.4,-1.3,1.3,4.6,1.2,ST,.1,'M') for i in range(7)]; B(0,3.3,-1.5,L,.4,1.9,ST,.08,'M'); B(0,7.8,-1.5,L,.4,2.2,ST,.08,'M'); B(0,8.4,.0,L,.25,2.2,ST,.05,'M')
        if k=='E': field(B,0,L,0,3.3,'C',CON); field(B,0,L,5.9,50); [B(s*(1.3+13.15),3.3,-1.35,26.3,2.6,1.25,WHT,.05,'Y') for s in(-1,1)]; [B(0,y,-1.5,3.6,.5,1.9,STD,.08,'M') for y in(2.8,5.9)]; [B(s*1.55,2.8,-1.5,.5,3.6,1.9,STD,.08,'M') for s in(-1,1)]
        B(0,0,0,L+1,1.2,.6,CON2,.15,'C')
        for y in(16.5,32.5): B(0,y,0,L,.9,.5,ST,.1,'M')
        B(0,24.6,.02,L,4.6,.22,BL,.05,'R'); B(0,23.7,.02,L,.5,.22,OR,.04,'R')
        for i in range(n+1):
            a=min(max(-L/2+b*i,-L/2+.6),L/2-.6)
            if k=='E' and i==n//2: B(a,8,0,1.3,41,.75,ST,.12,'M'); continue
            B(a,0,0,1.3,49,.75,ST,.12,'M'); B(a,0,.1,2.2,1.6,1.4,CON,.15,'C')
        if k!='E': [B(-L/2+b*(i+.5),36.5,-.02,b-3.4,4,.4,STD,.08,'M') for i in range(n)]; [[B(-L/2+b*(i+.5)+q*(b-4.4)/4,36.7,.12,.18,3.6,.36,ST,.03,'M') for q in(-1,0,1)] for i in range(n)]; [B(-L/2+b*(i+.5),36.8,.2,b-3.9,3.4,.1,'#7fa3b8',.02,'R') for i in range(n)]
    # rain pipes
    for B,a in((E,25.2),(W,-25.2),(S_,28),(S_,-28)): m.tube([B.P(a,48.6,.9),B.P(a,1.6,.9),B.P(a,.6,1.8)],.32,ST,8,'M')
    # front: portal, rail, two stacked door leaves on each side
    for s in(-1,1): N_(s*42,0,-1.6,2.4,50,2.0,ST,.15,'M')
    N_(0,46.6,-1.6,82,3.4,2.0,WHT,.12,'Y'); N_(0,45.7,-1.9,86,.9,5.6,STD,.15,'M'); N_(0,49.2,.3,87,1.0,.6,ST,.1,'M')
    for s in(-1,1):
        for q,(a,o) in enumerate(((35.6,.7),(27.4,2.2))):
            a*=s; N_(a,.5,o,10.6,45.2,.9,WHT if q==0 else H(WHT)*.96,.08,'Y')
            for y in(.4,11.6,23,34.4,44.8): N_(a,y,o-.12,10.8,.8,1.14,ST,.08,'M')
            for t in(-1,1): N_(a+t*5.1,.4,o-.14,.7,45.2,1.18,ST,.08,'M')
            [N_(a+t*3.6,0,o+.1,1.6,.8,.7,DK,.15,'M') for t in(-1,1)]; N_(a,26.5,o+.88,8.4,5.6,.12,'#7fa3b8',.03,'R'); [N_(a+t*2.1,26.5,o+.9,.25,5.6,.2,ST,.03,'M') for t in(-1,0,1)]
            if q==1:
                for i in range(9): N_(a-s*4.95,1.2+i*1.15,o-.2,.85,.56,1.3,YE if i%2 else DK,.03,'R')
        N_(s*29.5,0,1.8,24,.16,3.4,STD,.03,'M')
    [N_(x,43.4,1.2,2.2,1.2,1.6,STD,.15,'M') or N_(x,43.2,1.3,1.7,.24,1.2,'#ffe2a6',.04,'G') for x in(-14,14)]
    # roof: inside trusses, outside bitumen with seams, kerb, roof lights, fans
    m.box(0,50,0,w+2,.96,d+2,'#8b8b86',.1,zone='A')
    for i in range(1,8): m.box(-44+11*i,50.93,0,.35,.14,d-.6,'#74746f',.03,zone='A')
    for s in(-1,1): m.box(0,50.6,s*(d/2+.7),w+2.6,1.7,.7,ST,.12,zone='M'); m.box(s*(w/2+.95),50.6,0,.7,1.7,d+2 if s>0 else d+2,ST,.12,zone='M') if s>0 else [m.box(-w/2-.95,50.6,z,.7,1.7,l,ST,.12,zone='M') for z,l in((-7.4,45.6),(25.4,9.2))]
    for z in(-17,0,17): m.box(4,51,z,62,1.3,5,ST,.12,zone='M'); m.ext([(-2.2,0),(2.2,0),(0,1.5)],61,'#a9c6d2','x',.05,(4,52.2,z),'R'); [m.ext([(-2.35,0),(2.35,0),(0,1.65)],.3,ST,'x',.03,(4-30.5+i*7.6,52.2,z),'M') for i in range(9)]
    for x,z in((-36,-8),(-36,8)): m.lathe([(0,0),(2.1,0),(2.1,1.8),(2.6,2),(2.6,2.6),(0,3.2)],'#a7adb2',18,(x,51,z),zone='M')
    for z in(-24,-12,0,12,24): # trusses
        m.box(0,49.0,z,83,.8,.9,ST,.08,zone='M'); m.box(0,44.6,z,83,.7,.8,ST,.08,zone='M'); k=12
        for i in range(k): m.bar((-41.5+83*i/k,44.9 if i%2 else 49.2,z),(-41.5+83*(i+1)/k,49.2 if i%2 else 44.9,z),.4,ST,'M')
        [m.box(x,44.2,z,5,.4,1,'#fff0cc',.06,None,'G') for x in(-24,0,24)] if z in(-12,12) else None
        for s in(-1,1): m.box(s*41.0,0,z,1.2,49,1.3,ST,.1,zone='M')
    m.box(0,49.86,0,83,.1,55,'#b9bbb8',.02,zone='Y')
    # stair tower and office on the east side
    m.box(47,0,20,9,55,12,CON,.25,zone='C'); m.box(47,55,20,10,1,13,CON2,.2,zone='C'); [m.box(51.55,6+i*12,20,.3,7,2.4,'#7fa3b8',.04) for i in range(4)]; [m.box(51.6,5.4+i*12,20,.5,.5,3.4,CON2,.08,zone='C') for i in range(4)]; m.box(47,0,13.85,3.6,7.6,.4,OR,.1,zone='M'); m.box(47,7.6,13.2,5,.4,2.2,CON2,.1,zone='C')
    m.box(50,0,-18,14,1,18,CON2,.12,zone='C'); m.box(50,1,-18,13.6,10.6,17.6,'#cfc4ad',.15,zone='L'); m.box(50,11.6,-18,15,.9,19,CON2,.15,zone='C'); m.box(48,12.4,-22,4,2.4,4,'#a7adb2',.2,zone='M'); m.box(52,12.4,-15,3,2,3.6,'#a7adb2',.2,zone='M')
    for z in(-23,-18): m.box(56.85,4,z,.25,4,3.4,'#43627a',.04); m.box(57,3.6,z,.5,.4,4.1,CON2,.06,zone='C'); m.box(57.4,8.2,z,1.5,.3,4.4,BL,.05,zone='M')
    m.box(56.9,1,-12.6,.3,7.2,3.6,BL,.06,zone='M'); m.box(57.6,0,-12.6,2.4,1,5,CON2,.1,zone='C'); m.box(57.8,8.6,-12.6,2.4,.3,5,BL,.05,zone='M')
    o=bake(m,11,8,.55,0.,var=.04,scale=30,dirt=.16,dirth=3); return o
def bunker():
    w,d,h=40,28,10; m=M(); N_,E,S_,W=[side(m,w,d,k) for k in 'NESW']; c=CON
    m.box(0,-1.6,0,w+3,1.0,d+3,CON2,.1,zone='C'); m.box(0,-.1,0,w-2.6,.18,d-2.6,'#6f7a80',.02,zone='R')
    [m.box(-18.7+i*4.16+2.08,.06,0,.1,.05,d-3,'#59636a',.01) for i in range(9)]
    B=N_; B(0,-1,-1.4,w,h+1,1.4,c,.05,'C')
    B=W; [B(s*7.5,-1,-1.4,12.4,h+1,1.4,c,.05,'C') for s in(-1,1)]; B(0,-1,-1.4,2.7,4.3,1.4,c,.03,'C'); B(0,5.9,-1.4,2.7,4.1,1.4,c,.03,'C'); [B(s*1.6,2.9,-1.6,.6,3.4,2.2,CON2,.1,'C') for s in(-1,1)]; B(0,5.9,-1.6,3.8,.6,2.6,CON2,.1,'C'); B(0,2.7,-1.6,3.8,.6,2.4,CON2,.1,'C')
    B=E; B(0,-1,-1.4,25.2,4.4,1.4,c,.05,'C'); B(0,8,-1.4,25.2,2,1.4,c,.05,'C'); [B(a,3.4,-1.4,1.2,4.6,1.4,c,.05,'C') for a in(-12,0,12)]
    B=S_; [B(s*13,-1,-1.4,14,h+1,1.4,c,.05,'C') for s in(-1,1)]; B(0,9,-1.4,12,1,1.4,c,.05,'C')
    # sloped blast piers outside, hoods, shutters
    def pier(B,a,wd,t,top=10): m.ext([(0,-1),(t,-1),(t,.6),(.7,top),(0,top)],wd,H(c)*1.02,'z',.12,B.P(a,0,-.05),'C',B.T@Ry(-90))
    for B,L in((E,(-12.8,0,12.8)),(S_,(-18.6,-7.4,7.4,18.6)),(W,(-12.8,12.8)),(W,(-4.2,)),(W,(4.2,))): [pier(B,a,2.0 if abs(a)!=0 else 1.6,3.0) for a in L]
    for a in(-6.4,6.4): E(a,8.3,-.2,10.6,.7,3.6,CON2,.15,'C'); E(a,3.1,-1.5,10.9,.4,2.2,STD,.08,'M')
    for a in(-6.4,6.4): # raised steel shutters
        T=E.T@Rx(-62); p=E.P(a,9.4,2.2); m.box(p[0],p[1],p[2],10,3.8,.4,'#6d5b45',.08,T,'M')
    S_(0,8.9,-.1,16,.9,4.4,CON2,.18,'C'); [S_(s*6.3,0,-1.5,.6,9,1.8,STD,.08,'M') for s in(-1,1)]; S_(0,8.6,-1.5,12.6,.5,1.8,STD,.08,'M')
    p=S_.P(-10.4,.3,1.2); m.box(p[0],.3,p[2],7,8.2,.9,'#6d5b45',.12,S_.T,'M'); [m.box(p[0]+q,1.2+i*3.1,p[2]+.55,5.8 if q==0 else .5,.4 if q==0 else 6.4,.3,STD,.06,zone='M') for q,i in((0,0),(0,2),(-2.6,0),(2.6,0))]; m.lathe([(.9,0),(1.15,0),(1.15,.2),(.9,.2)],YE,18,(p[0],4.6,p[2]+.6),'z',zone='M')
    S_(0,-1.0,-.4,13,1.05,4,CON2,.12,'C')
    # roof slab, rounded, with hatch, periscopes, fans, masts
    m.box(0,10,0,w+2.4,.96,d+2.4,CON2,.3,zone='C'); [m.box(-14+i*14,10.92,0,.2,.12,d+1.6,H(CON2)*.7,.02,zone='C') for i in range(3)]
    for x,z in((-12,-7),(6,-8)): m.lathe([(0,0),(1.5,0),(1.5,.5),(.9,.8),(.9,2.2),(1.7,2.4),(1.6,3),(0,3.5)],'#a7a195',16,(x,10.9,z),zone='M')
    for x in(13,16.4): m.cyl(x,10.9,-9,.5,3.6,STD,12,zone='M'); m.box(x,14.3,-8.8,1.3,1.5,1.7,STD,.2,zone='M'); m.box(x,14.6,-7.9,.9,.9,.1,'#7fb4cc',.03)
    m.box(-4,10.9,6,4.4,.9,4.4,STD,.15,zone='M'); m.lathe([(.7,0),(.95,0),(.95,.2),(.7,.2)],YE,16,(-4,11.9,6),zone='M')
    m.box(17,10.9,9,2,.6,2,CON,.1,zone='C'); m.cyl(17,11.4,9,.22,17,'#d9dbdb',8,zone='M'); [m.bar((17-q,y,9),(17+q,y,9),.16,'#d9dbdb','M') for q,y in((2.2,20),(1.7,22.4),(1.2,24.8))]; m.cyl(17,28.4,9,.35,.7,'#ff5a4a',8,zone='G')
    m.lathe([(0,.0),(1.6,.35),(2.6,1.1),(2.7,1.0),(1.6,.2),(0,-.12)],'#e6e4de',20,(11,12.6,8),'y',zone='M',T=Rx(50)); m.cyl(11,10.9,8,.3,2,STD,8,zone='M')
    # inside: screen wall in the north, cable trays, lamps, clock
    T=np.eye(3); m.box(0,2.2,-12.4,30,7,.5,STD,.1,zone='M')
    for i in range(6):
        for j in range(2): screen(m,-12.3+i*4.92,2.6+j*3.25,-12.0,4.6,3.0,T,i*2+j)
    m.box(0,9.2,-11.9,6,.7,.4,'#1b1f24',.08); [m.box(-1.6+i*1.05,9.28,-11.66,.62,.5,.08,'#ff5a3c',.03,None,'G') for i in range(4)]
    for x in(-9,9): m.box(x,9.45,0,1.4,.35,20,'#dfe3e4',.08); m.box(x,9.3,0,1.0,.2,19,'#fff3d4',.04,None,'G')
    m.box(0,9.82,0,w-2.8,.16,d-2.8,'#d8d5ca',.0); m.box(0,9.0,3,.9,.4,18,ST,.05,zone='M'); [m.tube([(-.25+i*.25,9.45,-6),(-.25+i*.25,9.45,12)],.1,['#2f3338','#b8583a','#3d5f86'][i],5) for i in range(3)]
    return bake(m,6,6,.6,-1.2,var=.05,scale=16,dirt=.12,dirth=1.4)
def console(n):
    """row of desks for the controllers, front (chairs) at +z; n places of 4.4"""
    m=M(); w=n*4.4; m.ext([(-1.6,0),(1.3,0),(1.5,2.6),(1.9,3.0),(-.2,3.5),(-.6,5.2),(-1.6,5.2)],w,'#8c9aa3','x',.08,(0,0,0),'M') if 0 else None
    m.box(0,0,-.5,w,2.7,2.2,'#87949c',.1,zone='M'); T=Rx(12); m.box(0,2.65,.35,w,.24,2.7,'#c9c7bd',.06,T); m.box(0,2.7,-1.2,w,2.3,.8,'#6f7b83',.12,zone='M')
    for i in range(n):
        x=-w/2+4.4*(i+.5); [screen(m,q,3.05,-.72,1.7,1.35,np.eye(3),i*3+k+1,(x+(-.95 if k==0 else .95),0,0)) for k,q in enumerate((0,0))]; m.box(x,2.86,.55,2.6,.16,.9,'#2f363c',.03,T); [m.box(x-1.8+k*.32,2.98,.1,.18,.12,.18,['#ff6a4a','#ffd36a','#7dffb0'][k%3],.03,T,'G') for k in range(3)]; m.box(x+2.15,0,-.45,.12,2.6,2.3,'#6f7b83',.03,zone='M')
        m.cyl(x,0,2.9,.95,.18,DK,10,zone='M'); m.cyl(x,.1,2.9,.15,1.5,ST,8,zone='M'); m.box(x,1.6,2.9,1.7,.35,1.6,'#33475c',.12,zone='F'); m.box(x,2.1,3.65,1.6,1.9,.3,'#33475c',.12,Rx(8),'F')
    return bake(m,8,4,.6,0.,var=.03,scale=9)
def crew():
    w,d,h=44,30,13; m=M(); N_,E,S_,W=[side(m,w,d,k) for k in 'NESW']; c='#dcd6c6'; TL='#3f7f86'; WD='#a9773f'
    m.box(0,-.1,0,w-2.6,.2,d-2.6,'#9a7a52',.02,zone='W'); m.box(0,-1.6,0,w+.6,1.0,d+.6,CON2,.1,zone='C')
    def pan(B,a,L,y0,y1): n=max(1,round(L/3.7)); [B(a-L/2+L*(i+.5)/n,y0,-1.4,L/n-.06,y1-y0,1.36,H(c)*(.97+.05*((i*3)%4)/3),.05,'P1') for i in range(n)]
    for s in(-1,1): pan(N_,s*14,16,0,13)
    pan(N_,0,12,10,13); pan(S_,0,44,0,13)
    for B in(E,W): pan(B,0,27.2,0,3.4); pan(B,0,27.2,8,13); [B(a,3.4,-1.4,1.2,4.6,1.36,c,.06,'P1') for a in(-13,0,13)]
    for B,L in((N_,44),(S_,44),(E,30),(W,30)): B(0,0,-.05,L+.3,.9,.22,STD,.05,'M'); B(0,12.2,-.05,L+.4,.8,.3,TL,.06,'R')
    for B in(E,W):
        for a in(-6.5,6.5): # window frame, sill, shutter folded up
            [B(a,y,-1.5,12,.35,1.8,TL,.06,'R') for y in(3.3,7.8)]; [B(a+s*5.9,3.3,-1.5,.35,4.8,1.8,TL,.06,'R') for s in(-1,1)]; B(a,3.0,.0,12.4,.3,.9,CON2,.06,'C')
            T=B.T@Rx(-24); p=B.P(a,8.3,1.5); m.box(p[0],p[1],p[2],11.6,.25,3.2,H(TL)*.9,.05,T,'M')
        [B(s*14.2,0,.0,1.2,13,.35,c,.08,'P1') for s in(-1,1)]
    for x in(-7.4,7.4): S_(x,0,-.05,1.0,12.4,.35,STD,.08,'M')
    for x in(-15,15): S_(x,3.6,.02,5,3.6,.18,'#4d6f84',.04); S_(x,3.2,0,5.8,.35,.6,TL,.06); S_(x,7.2,0,5.8,.35,.6,TL,.06); S_(x+4.6,.6,.1,2.6,3,1.6,'#b9bec1',.12,'M'); [S_(x+4.6,1+.4*i,1.7,2.1,.16,.12,STD,.02,'M') for i in range(6)]
    # door frame, door leaf open
    [N_(s*6.2,0,-1.6,.6,10,1.9,TL,.08) for s in(-1,1)]; N_(0,9.8,-1.6,13,.5,1.9,TL,.08)
    for x,s in((14,1),(-14,-1)): N_(x,3.8,.02,5,3.8,.18,'#4d6f84',.04); N_(x,3.4,0,5.8,.35,.6,TL,.06); N_(x,7.6,0,5.8,.35,.6,TL,.06); N_(x,3.8,.1,.2,3.8,.2,c,.03)
    # roof: light sheet with seams, kerb, plant
    m.box(0,13,0,w+2,.94,d+2,'#b9b7ae',.12,zone='A'); [m.box(-22+5.5*i,13.9,0,.25,.14,d+.8,'#9c9a92',.03,zone='A') for i in range(1,8)]
    for s in(-1,1): m.box(0,13.4,-(d/2+.9),w+2.2,1.0,.4,TL,.06) if s<0 else [m.box(x,13.4,d/2+.9,l,1.0,.4,TL,.06) for x,l in((-6.6,33),(18.9,8.4))]; m.box(s*(w/2+.9),13.4,0,.4,1.0,d+2,TL,.06)
    for x,z in((-14,-5),(2,4)): m.box(x,13.9,z,5,.4,3.6,STD,.06,zone='M'); m.box(x,14.3,z,4.6,2.8,3.2,'#c9ccca',.2,zone='M'); m.lathe([(0,0),(1.2,0),(1.2,.25),(0,.3)],STD,16,(x,17.05,z),zone='M'); [m.box(x,14.8+.4*i,z+1.62,3.6,.16,.1,STD,.02,zone='M') for i in range(5)]
    for i in range(3): T=Rx(24); m.box(-14+i*7.4,15.2,9.4,7,.25,4.6,'#22344d',.04,T); [m.box(-14+i*7.4+q,15.32,9.4,.08,.2,4.6,'#7f97ad',.01,T) for q in(-1.75,0,1.75)]; [m.bar((-14+i*7.4+q,13.9,7.6),(-14+i*7.4+q,16.1,7.6),.2,ST,'M') for q in(-3,3)]
    m.lathe([(0,0),(2.4,0),(2.4,4.6),(1.6,5.4),(0,5.6)],'#8fb0b6',20,(16,13.9,-8),zone='R'); m.lathe([(0,0),(1.4,.3),(2.2,1),(2.3,.9),(1.4,.15),(0,-.12)],'#e6e4de',18,(8,16.2,-11),zone='M',T=Rx(-40)); m.cyl(8,13.9,-11,.2,2.3,ST,7,zone='M')
    # ceiling inside
    m.box(0,12.86,0,w-2.8,.1,d-2.8,'#d9d6cc',.02); [m.box(-22+7.35*i,12.2,0,.5,.66,d-2.8,'#b9b4a4',.05) for i in range(1,6)]; [m.box(x,12.1,z,4,.3,.9,'#fff0cc',.05,None,'G') for x in(-11,11) for z in(-5,6)]
    # porch in the north: boards, posts, beams, slats
    m.box(0,-1,-(d/2+5.2),w,1.1,10,H(WD)*.8,.06,zone='W'); [m.box(-22+2.0*(i+.5),.1,-(d/2+5.2),1.9,.5,10,H(WD)*(.93+.1*((i*7)%5)/4),.05,zone='W') for i in range(22)]; m.box(0,0,-(d/2+11.2),14,.32,2.2,H(WD)*.9,.06,zone='W')
    for x in(-21,-7.4,7.4,21): m.box(x,.6,-(d/2+9.6),.8,10.4,.8,'#6f5233',.08,zone='W'); m.bar((x,8.6,-(d/2+9.6)),(x+(2.2 if x<0 else -2.2),10.6,-(d/2+9.6)),.45,'#6f5233','W')
    m.box(0,10.8,-(d/2+9.6),w+1,.9,.6,'#6f5233',.06,zone='W'); m.box(0,10.8,-(d/2+.3),w+1,.9,.5,'#6f5233',.06,zone='W'); [m.box(-21.6+i*1.8,11.6,-(d/2+5),.5,.5,11,'#8a6840',.05,zone='W') for i in range(25)]
    o=bake(m,7,6,.58,-1.,var=.04,scale=16,dirt=.14,dirth=1.6); o['L']=o.pop('P1'); return o
MAKE={'SoftAssemblyHall':assembly,'SoftBlastBunker':bunker,'SoftConsole4':lambda:console(4),'SoftCrewHouse':crew}
if __name__=='__main__': save('/root/v6/rocket_base',MAKE,sys.argv[1:])
