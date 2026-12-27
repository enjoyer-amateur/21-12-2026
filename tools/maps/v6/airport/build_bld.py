"""Buildings and fixed things of the airport"""
import sys; sys.path.insert(0,'/root/v6/rocket_base')
from lib import *; from build_halls import side,screen
from build_air import loft
CON='#bdbbb2'; CON2='#96958e'; DK='#30353b'; ST='#7f8890'; STD='#454c55'; YE='#e8b12c'; WH='#eceeec'; GLS='#7fb3cc'; BL='#1f4f86'; RED='#b5322a'; WD='#b98a55'
def terminal():
    """150 x 34 x 20. south side: glass bays and open gates by turns, gates at bays 1 3 5 7 8 10 (12.5 wide each)"""
    w,d,h=150,34,20; m=M(); N_,E,S_,W=[side(m,w,d,k) for k in 'NESW']; bay=12.5
    for i in range(12):
        for j in range(3): m.box(-75+bay*(i+.5),-.1,-17+11.33*(j+.5),bay-.08,.24,11.25,H('#c9c5bb')*(.95+.08*((i*3+j*5)%4)/3),.0,zone='C')
    m.box(0,.12,7,148,.08,2.2,'#4f7da6',.0); m.box(0,-1.6,0,w+2,1.0,d+2,CON2,.08,zone='C')
    def glass(B,a,L,y0,y1,nv,nh): # curtain wall
        B(a,y0,-.75,L,y1-y0,.2,GLS,.0,'V'); [B(a-L/2+L*i/nv,y0,-.95,.34,y1-y0,.6,WH,.0,'M') for i in range(nv+1)]; [B(a,y0+(y1-y0)*i/nh-.12,-.9,L,.26,.5,WH,.0,'M') for i in range(nh+1)]
    # north: low wall, glass band, all closed; land side doors
    B=N_; B(0,-.5,-1.4,150,2.2,1.4,CON,.08,'C')
    for i in range(12): a=-75+bay*(i+.5); glass(B,a,bay,1.7,19.2,3,4)
    for i in range(13): a=min(max(-75+bay*i,-74.3),74.3); B(a,-1,-.6,1.4,21,1.6,WH,.12,'M')
    for a in(-31,31): B(a,0,.2,11,9.6,2.6,STD,.12,'M'); B(a,.2,2.8,9.6,8,.12,GLS,.0,'V1'); B(a,9.6,.2,14,.7,6.5,WH,.15,'M'); [B(a+s*2.4,.2,2.9,.25,8,.2,ST,.0,'M') for s in(-1,0,1)]
    # east and west: door 14 wide in the middle
    for B in(E,W):
        for s in(-1,1): glass(B,s*11.35,8.6,1.4,19.2,2,4); B(s*11.35,-.5,-1.4,8.6,1.9,1.4,CON,.08,'C'); B(s*7.2,0,-1.6,.7,10,2.0,STD,.08,'M'); B(s*15.8,-1,-1.5,1.6,21,1.9,WH,.12,'M')
        glass(B,0,14,10.6,19.2,3,2); B(0,10,-1.6,15.2,.7,2.2,STD,.08,'M'); B(0,10.4,.4,17,.4,4.5,WH,.12,'M'); B(0,10.1,.6,12,.2,.7,'#fff1d2',.0,'G')
    # south: columns, glass bays, gate frames; everything over y 10 free where the bridge goes in (x -41.5 .. -30.5)
    B=S_; OPEN=(1,3,5,7,8,10); br=lambda a0,a1:a1>-41.6 and a0<-30.4
    for i in range(12):
        a0=-75+bay*i; a=a0+bay/2; op=i in OPEN; y0=10.6 if op else 1.0
        if not op: B(a,-.5,-1.3,bay,1.5,1.2,CON,.06,'C')
        parts=[(a0,a0+bay)] if not br(a0,a0+bay) else [q for q in((a0,min(a0+bay,-41.8)),(max(a0,-30.2),a0+bay)) if q[1]-q[0]>.6]
        if not op and br(a0,a0+bay): glass(B,a,bay,1.0,8.8,3,2); y0=8.8
        if y0<19:
            for u,v in parts: glass(B,(u+v)/2,v-u,y0,19.0,max(1,round((v-u)/4.2)),2 if y0>8 else 4)
        if op: B(a,9.9,-1.5,bay,.8,1.7,STD,.08,'M'); [B(a+s*(bay/2-.5),0,-1.4,.5,10,1.6,STD,.06,'M') for s in(-1,1)]; B(a,9.6,-1.2,bay-3,.2,.7,'#fff1d2',.0,'G'); B(a-4.4,7.4,.3,2.4,1.8,.3,YE,.05); 
    for i in range(13):
        a=min(max(-75+bay*i,-74.3),74.3); top=9.0 if -41.6<a<-30.4 else 20; B(a,-1,-1.5,1.3,top+1,1.8,WH,.12,'M')
    # roof: flat walk area in the middle, white rounded edge all round, long roof wing to the south
    m.box(0,20,0,w+1.6,.96,d+1.6,'#a9aaa5',.05,zone='A'); [m.box(-75+12.5*i,20.93,0,.25,.13,d,'#8d8e89',.0,zone='A') for i in range(1,12)]
    prof=[(1.2,19.2),(5.5,20.0),(9.5,21.0),(9.8,21.5),(9.4,21.8),(5,21.7),(1.2,21.6),(.6,21.2),(.6,19.4)]
    loft(m,[[(x,y,17+o) for o,y in prof] for x in(-77.5,77.5)],WH,'M'); [m.box(-68.75+12.5*i,19.0,20.4,.5,1.1,6.4,WH,.06,Rx(-12),'M') for i in range(12)]
    loft(m,[[(x,y,-17-o*.35) for o,y in prof] for x in(-77.5,77.5)],WH,'M')
    for s in(-1,1): m.box(s*76.4,19.4,0,2.4,2.3,34.6,WH,.3,zone='M') if s<0 else [m.box(76.4,19.4,z,2.4,2.3,l,WH,.3,zone='M') for z,l in((-15.4,4.4),(4.0,26.4))]
    for x in(-48,-10,28): m.box(x,20.9,0,18,1.0,7,WH,.12,zone='M'); m.ext([(-3.3,0),(3.3,0),(0,1.7)],17.4,'#9fc6da','x',.05,(x,21.9,0),'V1'); [m.ext([(-3.45,0),(3.45,0),(0,1.85)],.3,WH,'x',.0,(x-8.7+i*4.35,21.9,0),'M') for i in range(5)]
    for x,z in((52,-6),(60,-6),(-66,6)): m.box(x,20.9,z,6,3,5,'#c3c8ca',.2,zone='M'); m.lathe([(0,0),(1.7,0),(1.7,.4),(0,.5)],STD,16,(x,23.9,z),zone='M'); [m.box(x,21.5+i*.5,z+2.55,5,.2,.1,STD,.0,zone='M') for i in range(5)]
    # inside: tree columns, ceiling of white slats with lights
    for x in(-48,0,48):
        m.lathe([(0,0),(1.9,0),(1.5,.6),(.95,1.4),(.85,12)],WH,18,(x,.1,0),zone='M'); [m.tube([(x,11.6,0),(x+q*3.2,16.6,r*2.6),(x+q*7.4,19.4,r*6)],.42,WH,8,'M') for q in(-1,1) for r in(-1,1)]
    m.box(0,19.86,0,147,.1,32,'#d9d8d2',.0,zone='R1'); [m.box(-73+i*3.1,19.2,0,.35,.62,31,WD,.0,zone='W') for i in range(48)]; [m.box(x,19.1,z,20,.14,.9,'#fff3d8',.0,None,'G') for x in(-60,-36,-12,12,36,60) for z in(-9,9)]
    # north wall board: departures
    for x in(-6,42): m.box(x,11.2,-14.6,13,5.4,.5,DK,.1); [m.box(x-1.5+(i%3)*.4,15.6-.62*i,-14.3,8.6-(i%3)*.8,.3,.06,'#ffd25a' if i%4 else '#9fe0ff',.0,None,'G') for i in range(7)]; [m.box(x+5.2,15.6-.62*i,-14.3,1.2,.3,.06,'#8dffa8' if i%3 else '#ff7a5a',.0,None,'G') for i in range(7)]; [m.bar((x+s*5,16.6,-14.6),(x+s*5,19.4,-14.6),.25,ST,'M') for s in(-1,1)]
    return bake(m,8,7,.5,-1.2,var=.0,dirt=.06,dirth=1.5)
def hangar():
    """92 x 54 x 34, open to the south between two stacks of door leaves"""
    w,d,h=92,54,34; m=M(); N_,E,S_,W=[side(m,w,d,k) for k in 'NESW']; LO='#56708a'; UP='#d5d9d9'
    m.box(0,-1.6,0,w+1.4,1.0,d+1.4,CON2,.08,zone='C'); [m.box(-46+15.33*(i+.5),-.1,-27+13.5*(j+.5),15.25,.2,13.4,H('#a7b0b0')*(.95+.07*((i*5+j*3)%4)/3),.0,zone='C') for i in range(6) for j in range(4)]
    for s in(-1,1): m.box(s*17,.1,0,.5,.07,50,YE,.0); m.box(0,.1,s*20+2,34.5,.07,.5,YE,.0)
    for B,L in((N_,92),(E,51.2),(W,51.2)):
        hole=B is E
        B(0,-.5,-1.35,L,3.8,1.25,CON,.05,'C')
        if hole: [B(s*(1.3+12.15),3.3,-1.35,24.3,2.6,1.25,LO,.0,'Y') for s in(-1,1)]; [B(0,y,-1.5,3.6,.5,1.9,STD,.05,'M') for y in(2.8,5.9)]; [B(s*1.55,2.8,-1.5,.5,3.6,1.9,STD,.05,'M') for s in(-1,1)]; B(0,5.9,-1.35,L,6.1,1.25,LO,.0,'Y')
        else: B(0,3.3,-1.35,L,8.7,1.25,LO,.0,'Y')
        B(0,12,-1.35,L,22,1.25,UP,.0,'Y'); B(0,11.7,-1.3,L,.7,1.6,WH,.06,'M'); B(0,0,0,L+.6,.9,.4,CON2,.06,'C'); B(0,32.6,-.1,L+1,1.3,.5,STD,.08,'M')
        n=round(L/15.3); 
        for i in range(n+1):
            a=min(max(-L/2+L*i/n,-L/2+.6),L/2-.6)
            if hole and abs(a)<3: continue
            B(a,-1,-.05,1.1,34.6,.6,STD,.08,'M')
        for i in range(n): a=-L/2+L*(i+.5)/n; B(a,24,-.02,L/n-3.6,3.4,.3,STD,.05,'M'); B(a,24.3,.2,L/n-4.2,2.8,.12,'#9cc0d2',.0,'R'); [B(a+q*(L/n-4.2)/4,24.3,.25,.16,2.8,.14,WH,.0,'M') for q in(-1,0,1)]
    # south: posts, header, rail, leaves
    for s in(-1,1): S_(s*45,-1,-1.6,2.4,35,2.0,STD,.12,'M')
    S_(0,30.6,-1.6,88,3.4,1.9,UP,.08,'Y'); S_(0,29.8,-1.9,92,.9,6.4,STD,.12,'M'); S_(0,32.9,.35,92.6,1.0,.5,WH,.08,'M')
    for s in(-1,1):
        for q,(a,o) in enumerate(((38.8,.8),(32.6,2.4))):
            a*=s; S_(a,.4,o,10.8,29.4,.9,UP,.0,'Y'); S_(a,.4,o-.1,11,8.6,1.1,LO,.0,'Y'); [S_(a,y,o-.14,11,.6,1.2,STD,.05,'M') for y in(.4,9,19.6,29)]; [S_(a+t*5.3,.4,o-.14,.6,29.4,1.2,STD,.05,'M') for t in(-1,1)]; S_(a,20.6,o+.9,8.6,5.4,.1,'#9cc0d2',.0,'R'); [S_(a+t*2.15,20.6,o+.95,.2,5.4,.12,WH,.0,'M') for t in(-1,0,1)]
            if q: [S_(a-s*5.2,1+i*1.1,o-.2,.7,.55,1.4,YE if i%2 else DK,.0,'R') for i in range(8)]
        S_(s*34,0,2.0,24,.34,4,STD,.0,'M')
    # roof
    m.box(0,34,0,w+2,.96,d+2,'#9b9c98',.06,zone='A'); [m.box(-46+11.5*i,34.93,0,.3,.13,d,'#80817d',.0,zone='A') for i in range(1,8)]
    for s in(-1,1): m.box(0,34.5,s*(d/2+.8),w+2.4,1.8,.6,STD,.1,zone='M')
    m.box(w/2+.9,34.5,0,.6,1.8,d+2,STD,.1,zone='M'); [m.box(-w/2-.9,34.5,z,.6,1.8,l,STD,.1,zone='M') for z,l in((-10.6,34.4),(21.0,12.6))]
    for z in(-14,2,18): m.box(6,35,z,64,1.2,5.4,STD,.08,zone='M'); m.ext([(-2.5,0),(2.5,0),(0,1.4)],63,'#a9cbd9','x',.04,(6,36.2,z),'R1'); [m.ext([(-2.65,0),(2.65,0),(0,1.55)],.3,WH,'x',.0,(6-31+i*7.75,36.2,z),'M') for i in range(9)]
    for x,z in((-36,-18),(-36,-8)): m.lathe([(0,0),(2.2,0),(2.2,1.8),(2.7,2),(2.7,2.6),(0,3.2)],ALU2,16,(x,35,z),zone='M')
    # inside: steel frames, lamps
    for x in(-30.6,-15.3,0,15.3,30.6):
        m.box(x,33.0,0,.9,.9,51,WH,.05,zone='M'); m.box(x,28.6,-1,.8,.7,49,WH,.05,zone='M'); k=8; [m.bar((x,28.9 if i%2 else 33.2,-25.5+49*i/k),(x,33.2 if i%2 else 28.9,-25.5+49*(i+1)/k),.35,WH,'M') for i in range(k)]; m.box(x,0,-25.2,1.2,33,1.1,WH,.08,zone='M'); [m.lathe([(.3,1.6),(.9,.4),(1.0,0),(0,.1)],STD,12,(x,26.8,z),zone='M') for z in(-13,9)]; [m.lathe([(.85,.06),(0,.02)],'#fff3d8',12,(x,26.75,z),zone='G') for z in(-13,9)]
    m.box(0,33.9,0,89,.1,51.5,'#c9cbc8',.0,zone='Y'); return bake(m,9,8,.52,-1.2,var=.0,dirt=.1,dirth=3)
ALU2='#aab2b8'
def firestation():
    """44 x 30 x 16, two bays open to the north (-z), windows east, bullet hole west"""
    w,d,h=44,30,16; m=M(); N_,E,S_,W=[side(m,w,d,k) for k in 'NESW']; BR='#a9493a'; 
    m.box(0,-1.6,0,w+1.4,1.0,d+1.4,CON2,.08,zone='C'); [m.box(-22+11*(i+.5),-.1,-15+10*(j+.5),10.9,.2,9.9,H('#a9adab')*(.95+.07*((i+j*2)%3)/2),.0,zone='C') for i in range(4) for j in range(3)]
    def wall(B,a,L,y0,y1): B(a,y0,-1.35,L,y1-y0,1.3,BR,.0,'B')
    wall(S_,0,44,0,16); wall(E,0,27.2,0,3.4); wall(E,0,27.2,8,16); [wall(E,a,1.2,3.4,8) for a in(-13,0,13)]
    [wall(W,s*(1.3+6.15),12.3,3.3,5.9) for s in(-1,1)]; wall(W,0,27.2,0,3.3); wall(W,0,27.2,5.9,16); [W(0,y,-1.5,3.6,.5,1.9,CON,.06,'C') for y in(2.8,5.9)]; [W(s*1.55,2.8,-1.5,.5,3.6,1.9,CON,.06,'C') for s in(-1,1)]
    for B,L in((S_,44),(E,30),(W,30)): B(0,-.5,-.02,L+.4,1.7,.3,CON,.06,'C'); B(0,11.6,-.02,L+.4,.6,.35,CON,.06,'C'); [B(s*(L/2-.6),0,-.05,1.3,16,.4,CON,.08,'C') for s in(-1,1)]
    for a in(-6.5,6.5): E(a,3.2,-1.5,12,.4,2.0,CON,.06,'C'); E(a,7.8,-1.5,12,.5,2.0,CON,.06,'C'); [E(a+q*4,3.5,-1.0,.25,4.4,.5,WH,.0,'M') for q in(-1.35,1.35)]
    for a in(-12,0,12): S_(a,12.6,-.02,6,2.2,.2,'#5b7f95',.0); S_(a,12.3,0,6.6,.3,.5,CON,.0,'C'); [S_(a+q,12.6,.05,.2,2.2,.2,WH,.0,'M') for q in(-3,-1,1,3)]
    # north: three piers, rolled up doors, number plates 1 2
    for a in(-21,0,21): N_(a,-1,-1.6,2.2 if a else 2.0,17,2.0,CON,.12,'C')
    N_(0,13.4,-1.5,42,2.6,1.6,BR,.0,'B'); N_(0,12.8,-1.6,44,.7,2.0,CON,.08,'C')
    for a in(-10.5,10.5): m.lathe([(1.1,-9.2),(1.25,-9.2),(1.25,9.2),(1.1,9.2),(0,9.2)],'#c9ccca',16,N_.P(a,12.3,-2.4),'x',zone='M'); N_(a,10.6,-1.4,18.8,2.2,.3,'#d8dad8',.0,'M'); [N_(a,10.7+i*.5,-1.1,18.8,.1,.1,ST,.0,'M') for i in range(4)]; N_(a,13.9,.15,3,1.6,.2,YE,.05); [N_(a+s*9.4,0,-1.5,.35,12.6,1.8,YE,.0,'M') for s in(-1,1)]
    m.lathe([(0,0),(.6,0),(1.0,.9),(.5,1.1),(.5,1.5),(0,1.5)],'#ff5a3a',12,(0,17,-14.4),zone='G')
    # roof, tower for hoses with siren
    m.box(0,16,0,w+2,.96,d+2,'#9b9c98',.06,zone='A'); [m.box(s*(w/2+.8),16.4,0,.6,1.4,d+2.2,CON,.08,zone='C') for s in(-1,1)]; m.box(0,16.4,-(d/2+.8),w+2.2,1.4,.6,CON,.08,zone='C'); [m.box(x,16.4,d/2+.8,l,1.4,.6,CON,.08,zone='C') for x,l in((-7.2,31),(18.7,9))]
    m.box(-16,16.9,8,7,13,7,BR,.05,zone='B'); m.box(-16,29.9,8,8,.8,8,CON,.12,zone='C'); [m.box(-16+3.55*sx,24.6,8+3.55*sz,.2 if sx else 4.6,4,.2 if sz else 4.6,'#59626a',.0) for sx,sz in((1,0),(-1,0),(0,1),(0,-1))]; [m.box(-16,25+i*.7,8+s*3.7,4.4,.18,.12,ST,.0,zone='M') for i in range(5) for s in(-1,1)]; [m.lathe([(0,0),(.4,0),(1.2,1.6),(1.0,1.6),(.2,.3)],RED,12,(-16,31.4,8),T=Ry(a)@Rx(90),zone='M') for a in(0,90,180,270)]
    m.box(6,16.9,4,6,2.6,4.4,'#c3c8ca',.15,zone='M'); [m.box(6,17.4+i*.45,6.25,5,.18,.1,STD,.0,zone='M') for i in range(4)]
    # inside: ceiling, lamps, lockers along the south, hose rail
    m.box(0,15.86,0,41,.1,27,'#d5d6d1',.0); [m.box(x,15.5,z,10,.3,1,'#fff3d8',.0,None,'G') for x in(-10,10) for z in(-6,5)]; [m.box(4+i*2.2,.1,12.6,2.1,7,1.6,[RED,'#c44a36'][i%2],.05,zone='M') for i in range(7)]; [m.box(4+i*2.2,5+q*.4,11.75,1.2,.14,.08,DK,.0) for i in range(7) for q in range(3)]
    return bake(m,7,6,.55,-1.2,var=.0,dirt=.12,dirth=2)
def towerhouse():
    """house round the foot of the control tower: ring r 13, 9 high, open gate to +x side is solid; shaft r 8 stays free. Built for (-168,-52)"""
    m=M(); 
    for i in range(12):
        a=i*math.pi/6; T=Ry(-math.degrees(a)); p=lambda x,y,z:tuple(np.array([x,y,z],float)@T.T); m.box(*p(9.6,-1,0),3.6,9.6,5.6,CON,.12,T,'C'); m.box(*p(11.45,3,0),.2,3.6,4.2,'#54788e',.0,T); m.box(*p(11.5,2.6,0),.5,.4,4.8,WH,.05,T,'M'); m.box(*p(11.5,6.6,0),.5,.4,4.8,WH,.05,T,'M'); m.box(*p(9.6,8.6,0),4.8,.7,6.4,CON2,.12,T,'C'); (m.box(*p(11.7,0,0),.4,7.2,3.8,BL,.05,T,'M'),m.box(*p(12.4,7.4,0),2.6,.35,5.4,WH,.08,T,'M')) if i==3 else None
    return bake(m,6,5,.55,0.,var=0,dirt=.1)
def cab():
    """glass room of the tower: ring, r 10.4 -> 12.6, y 41.4..50; put over the old one"""
    m=M(); n=16
    for i in range(n): a0,a1=i*2*math.pi/n,(i+1)*2*math.pi/n; P=[(math.cos(a)*r,y,math.sin(a)*r) for a,r,y in((a0,10.9,42.6),(a1,10.9,42.6),(a1,12.75,49.6),(a0,12.75,49.6))]; c=np.mean(P,0); nn=c*A(1,0,1)/np.linalg.norm(c*A(1,0,1)); m.add(P,[nn]*4,[(0,1,2),(0,2,3)],'#a9d3e2','V'); m.bar(tuple(A(*P[0])*1.005),tuple(A(*P[3])*1.005),.5,WH,'M')
    return bake(m,9,3,.3,False,var=0,back=False)
def channelwall():
    """north wall of the channel, 24 long along x, y -9..0, looks to +z"""
    m=M(); m.box(0,-9,-2.3,24,8.9,4.2,CON,.05,zone='C'); m.box(0,-.5,-2.2,24.02,.72,5.0,CON2,.1,zone='C'); [m.box(-12+8*i+4,-9,-.05,.35,8.6,.24,H(CON)*.6,.0,zone='C') for i in range(3)]; [m.box(-8+8*i,-9,.1,1.2,8.4,.7,CON,.1,zone='C') for i in range(3)]
    m.lathe([(.75,0),(1.1,0),(1.1,.9),(.75,.9),(.75,-.4),(0,-.4)],H(CON2)*.8,16,(4,-4.4,-.2),'z',zone='C'); m.box(-4,-8.4,-.1,3.4,.5,.3,ST,.0,zone='M'); o=bake(m,4.5,5,.6,False,var=.05,scale=9); V,N,F,C=o['C']; g=np.clip((-5.4-V[:,1]+1.4*n3(V,4,3,2))/2.2,0,1)[:,None]*.55; st=np.clip(n3(V*A(1.6,.1,1),3,5,2),0,1)[:,None]*.3; C[:]=(C*(1-st))*(1-g)+H('#5c6a44')*g; return o
def culvert():
    """bridge over the channel for a taxiway: 20 wide (x), 34 long (z), top y .0, 6 free below"""
    m=M(); m.box(0,-1.05,0,20,1.2,34,CON,.08,zone='C')
    for s in(-1,1): m.box(s*9.4,.1,0,1.2,1.0,34,CON2,.12,zone='C'); [m.box(s*9.4,1.0,-16+i*4,.35,2.4,.35,YE,.0,zone='M') for i in range(9)]; [m.tube([(s*9.4,1+q,-16.4),(s*9.4,1+q,16.4)],.13,YE,6,'M') for q in(1.2,2.4)]; m.box(s*9.9,-2.2,0,.6,1.5,34,H(CON)*.85,.08,zone='C')
    [m.box(0,-1.9,z,18,.9,1.2,CON2,.08,zone='C') for z in(-9,-3,3,9)]; return bake(m,6,5,.6,False,var=.04,scale=12)
def blast():
    """jet blast fence, 24 long along x, 11 high, blows up; front +z"""
    m=M(); n=7; pr=[(3.6*(1-t)**1.9-1.6,11*t) for t in np.linspace(0,1,n+1)]
    for (z0,y0),(z1,y1) in zip(pr,pr[1:]): d_=A(0,z0-z1,y1-y0); d_/=np.linalg.norm(d_); c=A(0,(y0+y1)/2,(z0+z1)/2); T=Rx(-math.degrees(math.atan2(z0-z1,y1-y0))); L=math.hypot(z1-z0,y1-y0); m.box(0,c[1]-L*.52,c[2],24,L*.985,.18,'#c0c7cb',.0,T,'Y')
    for x in np.linspace(-11.6,11.6,7): [m.bar((x,y0,z0-.25),(x,y1,z1-.25),.3,STD,'M',.5) for (z0,y0),(z1,y1) in zip(pr,pr[1:])]; m.bar((x,0,-5.4),(x,9.6,pr[-1][0]-.3),.32,STD,'M'); m.bar((x,0,-5.4),(x,4.4,pr[3][0]-.3),.25,STD,'M'); m.box(x,-1,-5.4,1.6,1.4,1.6,CON2,.0,zone='C')
    m.box(0,-1,1.6,24,1.3,1.4,CON2,.08,zone='C'); [m.box(-10.5+3*i,9.0,pr[-1][0]+.35,1.5,1.1,.12,RED if i%2 else WH,.0,Rx(-6)) for i in range(8)]; return bake(m,8,4,.55,0.,var=0)
def bund():
    """low wall round the tanks, 20 long along x, 2.6 high"""
    m=M(); m.box(0,-1.5,0,20,4,1.1,CON,.08,zone='C'); m.box(0,2.4,0,20.05,.35,1.5,CON2,.08,zone='C'); [m.box(-10+5*i,-1,0,.6,3.4,1.5,CON2,.06,zone='C') for i in range(1,4)]; [m.box(-9.5+i*1.0,1.2,.57,.55,.7,.06,YE if i%2 else DK,.0,Rz(0)) for i in range(20)]*0; return bake(m,6,4,.55,0.,var=.03,dirt=.15)
def pump():
    """fuel pumps under a small roof, 16 x 8"""
    m=M(); m.box(0,-1,0,17,1.5,9,CON,.1,zone='C'); [m.box(a*7.4,.5,b*3.4,.5,8.5,.5,STD,.05,zone='M') for a in(-1,1) for b in(-1,1)]; m.box(0,9,0,18,.5,10,WH,.12,zone='M'); m.box(0,8.8,0,14,.16,.8,'#fff3d8',.0,None,'G')
    for x in(-5,0,5): m.lathe([(0,-1.6),(1,-1.5),(1.1,-.8),(1.1,1.0),(.7,1.6),(0,1.6)],[RED,YE,RED][int(x/5)+1],16,(x,1.9,1),'z',zone='M'); m.lathe([(0,0),(1.3,.1),(1.3,1.1),(0,1.2)],STD,16,(x,1.9,-1.8),'z',zone='M'); m.tube([(x,2.4,-1.4),(x,5,-1.4),(x,5.6,-2),(x,5.6,-5)],.42,'#d9dbd8',10,'M'); m.lathe([(.7,0),(.95,0),(.95,.2),(.7,.2)],RED,14,(x,5.2,-.7),'z',zone='M'); m.box(x,.5,-.2,2.6,.5,5,STD,.05,zone='M')
    m.box(6.8,.5,2,1.2,4.4,2.4,'#c9ccca',.1,zone='M'); return bake(m,6,5,.58,0.,var=0,dirt=.12)
def mast(h=44):
    m=M(); m.cyl(0,-1,0,2.2,2.2,CON,14,zone='C',b=.2); m.lathe([(1.0,1),(.55,h)],ST,12,zone='M'); m.lathe([(2.6,h-1.4),(2.8,h-1.4),(2.8,h-1),(2.6,h-1)],STD,18,zone='M'); [m.bar((0,h-1.2,0),(math.cos(a)*2.7,h-1.2,math.sin(a)*2.7),.2,STD,'M') for a in(0,2.1,4.2)]
    for i in range(6): a=i*math.pi/3; T=Ry(-math.degrees(a))@Rz(-28); p=(math.cos(a)*3.3,h-1.2,math.sin(a)*3.3); m.box(p[0],p[1]-.6,p[2],.8,1.7,2.2,STD,.05,T,'M'); q=A(*p)+A(.45,-.0,0)@T.T; m.box(q[0],q[1]-.5,q[2],.12,1.4,1.9,'#fff6dc',.0,T,'G')
    m.box(.95,3,0,.6,1.8,1.1,STD,.05,zone='M'); return bake(m,12,4,.45,0.,var=0)
def sign(kind):
    """taxi sign on short legs, looks to both sides. kind 0 yellow with arrow, 1 red stop board"""
    m=M(); c=['#f2c21c','#b8261e'][kind]; m.box(0,1,0,6.4,2.8,.7,DK,.08); [m.box(0,1.25,s*.33,6.0,2.3,.1,c,.0,None,'G') for s in(-1,1)]; [m.box(x,-.5,0,.3,1.6,.3,YE,.0,zone='M') for x in(-2.2,2.2)]
    for s in(-1,1):
        T=Ry(0 if s>0 else 180)
        if kind==0: text(m,'A',0,2.4,0,1.9,'#1a1a1a',0 if s>0 else 180,.06) if 0 else m.ext([(-1.6,-.25),(.4,-.25),(.4,-.7),(1.7,0),(.4,.7),(.4,.25),(-1.6,.25)],.08,'#16181b','z',.0,tuple(np.array([0,2.4,.42])@T.T),'R',T)
        else: m.box(*(np.array([0,2.1,.42])@T.T),4.2,.6,.08,WH,.0,T)
    return bake(m,8,2,.3,0.,var=0,back=False)
def edgelight(): m=M(); m.cyl(0,0,0,.45,.3,YE,10,zone='M',b=.03); m.cyl(0,.3,0,.2,.6,ST,8,zone='M',b=.02); m.lathe([(0,0),(.36,0),(.36,.5),(.2,.7),(0,.72)],'#4f8dff',10,(0,.9,0),zone='G'); return bake(m,9,1,.3,0.,var=0,back=False)
def shelter():
    """bus stop outside 16 x 5"""
    m=M(); [m.box(x,0,z,.35,8,.35,STD,.0,zone='M') for x in(-7.6,0,7.6) for z in(-2,2)]; m.box(0,8,0,17,.4,5.6,WH,.1,zone='M'); m.box(0,1,-2,15,6,.12,GLS,.0,zone='V'); m.box(0,1.6,-1.2,12,.3,1.4,WD,.05,zone='W'); return bake(m,8,4,.5,0.,var=0)
def shed():
    """mower shed 18 x 14, 10 high, open to the north (-z)"""
    m=M(); N_,E,S_,W=[side(m,18,14,k) for k in 'NESW']; c='#6f8a6a'; m.box(0,-1.5,0,19,1.6,15,CON2,.1,zone='C')
    for B,L in((S_,18),(E,14),(W,14)): B(0,0,-.6,L,9,.5,c,.0,'Y'); [B(a,0,-.7,.7,9.2,.9,WH,.05,'W') for a in(-L/2+.4,L/2-.4)]
    N_(0,8,-.6,18,1.2,.7,WH,.05,'W'); [N_(a,0,-.7,.7,9,.9,WH,.05,'W') for a in(-8.6,8.6)]
    for s in(-1,1): T=Rx(s*22); m.box(0,10.2,s*3.7,20,.35,8.6,'#8a5145',.05,T,'Y')
    [m.slab if 0 else m.ext([(-7,0),(7,0),(0,2.8)],.4,c,'x',.0,(s*8.7,9,0),'Y') for s in(-1,1)]; m.box(0,11.5,0,20.2,.3,1,'#70413a',.05,zone='Y'); [m.box(-5+q*3,.1,4.6,2.6,3.4,2,WD,.05,zone='W') for q in range(2)]; return bake(m,6,5,.55,0.,var=0,dirt=.12)
def mower():
    m=M(); from build_air import wheel; m.box(1,1.2,0,6,2,2.6,RED,.3); m.box(-2.4,1.2,0,3,1,4.4,RED,.2); m.box(-2,2.2,0,1.8,.6,1.8,DK,.15); m.box(-2.9,2.6,0,.5,1.8,1.8,DK,.12); m.box(4.05,1.5,0,.12,1.4,2,DK,.0); [wheel(m,3,.9,s*1.8,.9,.7) for s in(-1,1)]; [wheel(m,-2.6,1.5,s*2.3,1.5,1.2) for s in(-1,1)]; m.box(.3,.4,0,3,.6,6.4,'#e0561f',.12); m.tube([(.2,3,0),(-.6,3.9,0)],.08,DK,5); m.lathe([(.55,0),(.7,0),(.7,.12),(.55,.12)],DK,12,(-.6,3.9,0),T=Rz(40)); return bake(m,5,3,.55,0.,var=0,dirt=.12)
CC,AA,PP=1,2,3
SURF=[(0,-58,500,224,CC),(-224,125,48,48,CC),(-110,148,98,38,CC),(-48,136,20,12,CC),(-20,-116,440,13,AA),(-219,-131,58,60,AA),(238,-20,14,150,AA),(-240,-20,12,190,AA),(41,96,418,4,PP),(41,128,418,4,PP),(41,112,418,28,AA),(196,75,38,42,AA),(-184,75,22,42,AA),(-196,98,40,30,AA)]
HOLES=[(-48,-146,151,35),(186,-132,93,55),(-224,130,45,31)]
def surf(x,z):
    k=0
    for a,b,w,d,c in SURF:
        if abs(x-a)<w/2 and abs(z-b)<d/2: k=c
    return 0 if any(abs(x-a)<w/2 and abs(z-b)<d/2 for a,b,w,d in HOLES) else k
SPOT=[(-69,-104,5,.5),(-64,-65,6,.5),(-74,-65,6,.5),(-49,-56,7,.55),(-89,-56,7,.55),(72,-11,5,.5),(30,8,6,.5),(34,-3,6,.5),(52,17,7,.55),(39,-22,7,.5),(-8,-50,10,.6),(10,-74,9,.4),(150,-86,9,.45),(206,-20,9,.4),(102,-40,8,.35),(-113,-14,9,.35),(168,8,12,.25),(-196,74,10,.35),(-20,131,8,.4),(-48,130,9,.45),(120,14,6,.3),(-150,10,10,.3),(190,-60,12,.3)]
ROLL=[((-69,50),(-69,-110),5.2),((-69,50),(-69,-110),0),((-30,20),(100,-23),5),((100,-23),(170,-40),5),((-69,48),(-30,20),6),((-69,45),(60,46),6),((60,46),(196,48),6),((196,48),(196,110),5),((196,110),(-168,112),4),((-184,48),(-184,110),4),((-240,40),(-160,44),4),((-225,115),(-200,90),4),((168,-100),(168,-50),4)]
def apron():
    """skin of all sealed ground (top y 0): concrete slabs with joints, worn asphalt, oil, tyre marks. Lies .12 over the terrain"""
    def cuts(lo,hi,edges,tile,k):
        e=set(round(v,2) for v in edges if lo<=v<=hi); j=set()
        for t in np.arange(math.ceil(lo/tile)*tile,hi,tile): j.add(round(t,2)); j.add(round(t+.36,2))
        v=sorted(e|j|{lo,hi}); o=[]
        for a,b_ in zip(v,v[1:]):
            n=max(1,round((b_-a)/k)) if b_-a>.4 else 1; o+=[a+(b_-a)*i/n for i in range(n)]
        o=[q for i,q in enumerate(o+[hi]) if i==0 or q-o[i-1]>.05]; return np.array(o)
    xs=cuts(-250,250,[a+s*w/2 for a,b,w,d,c in SURF+[(*h,0) for h in HOLES] for s in(-1,1)],25,5); zs=cuts(-170,167,[b+s*d/2 for a,b,w,d,c in SURF+[(*h,0) for h in HOLES] for s in(-1,1)],25,5)
    m=M(ao=False); BC=H('#b1b3ae'); BA=H('#5f6469'); BP_=H('#a19e95'); g=np.random.default_rng(4); T_=g.uniform(.93,1.06,(60,60)); Pt=[]; Ct=[]; Za=[]
    def shade_(x,z,k):
        f=1+.05*n3(np.array([x,0,z]),34,3,2); 
        for a,b,r,q in SPOT: d=((x-a)**2+(z-b)**2)/(r*r); f*=1-q*.62*math.exp(-d*1.5)
        for (a,b),(c,d),o in ROLL:
            L2=(c-a)**2+(d-b)**2; t=((x-a)*(c-a)+(z-b)*(d-b))/L2
            if -.02<t<1.02: e=abs((x-a)*(d-b)-(z-b)*(c-a))/math.sqrt(L2); f*=1-(.17 if k!=AA else .10)*math.exp(-((e-o)/2.6)**2)
        return f
    memo={}
    for i in range(len(xs)-1):
        for j in range(len(zs)-1):
            x0,x1,z0,z1=xs[i],xs[i+1],zs[j],zs[j+1]; k=surf((x0+x1)/2,(z0+z1)/2)
            if not k: continue
            joint=(x1-x0<.4 or z1-z0<.4); col=[]
            ti=T_[int((x0+260)//25),int((z0+180)//25)]
            for x,z in((x0,z0),(x1,z0),(x1,z1),(x0,z1)):
                if (i,j) and (x,z) not in memo: memo[x,z]=shade_(x,z,k)
                col.append((BC*ti if k==CC else BA if k==AA else BP_)*memo[x,z]*((.55 if k==CC else .9) if joint else 1))
            Pt.append([(x0,0,z0),(x1,0,z0),(x1,0,z1),(x0,0,z1)]); Ct.append(col); Za.append('A' if k==AA else 'C')
    Pt,Ct,Za=np.array(Pt),np.clip(np.array(Ct),0,1),np.array(Za); o={}
    for z in 'CA':
        w=np.flatnonzero(Za==z); P=Pt[w]; C=Ct[w]; n=len(w); i=np.arange(n)[:,None]*4; F=np.concatenate([i+[0,2,1],i+[0,3,2]]); V,C=P.reshape(-1,3),C.reshape(-1,3); u=weld(V[F],np.tile([0,1.,0],(len(F),3,1)),C[F])
        half=len(u[2])
        o[z]=tuple(u)
    return o
def outside():
    """road, car park (north) and runway (south) outside the fence: plain asphalt with worn colour"""
    o=[]; 
    for x0,x1,z0,z1 in((-300,300,-193,-179),(-135,55,-223,-197),(74,94,-179,-168),(-300,300,189,223)):
        nx,nz=max(1,round((x1-x0)/12)),max(2,round((z1-z0)/6)); X,Z=np.linspace(x0,x1,nx+1),np.linspace(z0,z1,nz+1)
        for i in range(nx):
            for j in range(nz): P=A((X[i],0,Z[j]),(X[i+1],0,Z[j]),(X[i+1],0,Z[j+1]),(X[i],0,Z[j+1])); q=np.array([.94+.10*n3(p,30,5,2)-.12*math.exp(-((p[2]-206)/6)**2) for p in P]); o.append((P,H('#5d6267')*q[:,None]))
    P=np.concatenate([a for a,_ in o]); C=np.concatenate([c for _,c in o]).clip(0,1); i=np.arange(len(o))[:,None]*4; F=np.concatenate([i+[0,2,1],i+[0,3,2]]); return {'A':tuple(weld(P[F],np.tile([0,1.,0],(len(F),3,1)),C[F]))}
MAKE={'SoftApron':apron,'SoftOutRoads':outside,'SoftTerminal':terminal,'SoftHangar':hangar,'SoftFireStation':firestation,'SoftTowerHouse':towerhouse,'SoftTowerCab':cab,'SoftChannel24':channelwall,'SoftCulvert':culvert,'SoftBlast24':blast,'SoftBund20':bund,'SoftPumps':pump,'SoftMast44':mast,'SoftTaxiSign':lambda:sign(0),'SoftStopSign':lambda:sign(1),'SoftEdgeLight':edgelight,'SoftShelter':shelter,'SoftMowShed':shed,'SoftMower':mower}
if __name__=='__main__': save('/root/v6/airport',MAKE,sys.argv[1:])
