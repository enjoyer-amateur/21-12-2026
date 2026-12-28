"""Special models of the single maps, and the finishing pass that turns the last plain boxes into things."""
from props import *
def on(n,f): REG[n]=f
def m_(f): # helper: f(m) fills a model
    def g(): m=M(); f(m); return m
    return g
# --- oil rig ----------------------------------------------------------------------------------------------
def derrick(m):
    c='#d2532f'; lattice(m,26,9,78,c,9,1.5); m.box(0,78,0,12,1.2,12,'#4b5563',.2); rail(m,(-6,-6),(6,-6),79.2,2.6); rail(m,(-6,6),(6,6),79.2,2.6); rail(m,(-6,-6),(-6,6),79.2,2.6); rail(m,(6,-6),(6,6),79.2,2.6)
    m.lathe([(0,0),(4.5,0),(4.5,1.2),(3.6,2),(3.6,3.4),(2.6,4),(0,4)],YEL,28); m.cyl(0,4,0,.55,62,'#9aa6b3',12); m.box(0,40,0,3.4,5,2.4,YEL,.5); [m.tube([(a,45,0),(a,78,0)],.1,'#2a2f38',5) for a in(-1,-.4,.4,1)]; m.lathe([(0,0),(1.6,0),(1.8,1.4),(1.2,3),(0,3)],'#59626e',18,(0,36,0))
    m.box(6.4,46,0,5,.5,9,'#4b5563',.12); rail(m,(4,-4.4),(8.8,-4.4),46.5,2.4); rail(m,(4,4.4),(8.8,4.4),46.5,2.4); [m.cyl(7.6,2+0,-3+i*.9,.22,48,'#8f9aa6',6,b=.02) for i in range(7)]
    m.box(-6,0,8,7,4.4,4.6,'#2f6fae',.3); m.cyl(-8.6,2.2,8,1.7,5.2,'#59626e',18,'x'); [m.box(x*12.4,.4,z*12.4,3.6,.7,3.6,'#59626e',.15) for x in(-1,1) for z in(-1,1)]
on('Derrick',m_(derrick))
def vessel(L_,d,leg=2.4):
    def f(m):
        r=d/2; m.lathe([(0,0),(r*.55,.15*r),(r*.85,.42*r),(r,.8*r),(r,L_-.8*r),(r*.85,L_-.42*r),(r*.55,L_-.15*r),(0,L_)],'#ffffff',26,(-L_/2,leg+r-.4,0),'x','P')
        for x in(-L_*.27,L_*.27): m.box(x,0,0,2,leg+r*.5,d,'#59626e',.2); m.box(x,0,0,3,.5,d+1,CON,.12)
        for q in(-.38,-.12,.14,.38): m.lathe([(r-.05,0),(r+.12,0),(r+.12,.3),(r-.05,.3)],'#6e7986',26,(L_*q,leg+r-.4,0),'x')
        for x,h in((-L_*.2,1.4),(L_*.08,2.2)): m.cyl(x,leg+d-.6,0,.5,h,MET,12); flange(m,x,leg+d-.6+h,0,.5,'y','#59626e')
        m.lathe([(.35,0),(.95,0),(.95,.2),(.35,.2)],'#d9502e',16,(-L_*.2,leg+d+1.4,0)); m.cyl(L_*.3,leg+r-.4,r-.1,.55,.3,LGT,14,'z'); m.tube([(L_*.08,leg+d+1.6,0),(L_*.2,leg+d+2.4,0),(L_*.42,leg+d+1.9,0),(L_*.45,leg+d*.5,r*.9),(L_*.45,.6,r+.6)],.3,YEL,10)
    return f
for a,b in((30,8),(26,9),(20,7),(16,5),(26,8),(22,9),(18,6)): on(f'Vessel{a}x{b}',m_(vessel(a,b)))
def lifeboat(m):
    sec=lambda w,h,y:[(w*math.copysign(abs(math.cos(a))**.7,math.cos(a)),y+h*(math.sin(a) if math.sin(a)<0 else math.sin(a)*1.1)) for a in np.linspace(0,2*np.pi,21)]
    X=[-6.6,-6,-4,0,4,6,6.9]; W=[.3,1.6,2.6,3,2.6,1.5,.2]; Hh=[.4,1.9,2.7,3,2.8,2,.5]; P=np.array([[(x,b,a) for a,b in sec(w,h,4.4)] for x,w,h in zip(X,W,Hh)]); m.sheet(P,'#e8622c'); m.box(1.4,6.6,0,4,1.8,2.8,'#e8622c',.6); m.box(1.5,7.1,0,4.12,.9,2.9,GLS,.3); m.tube([(-5.6,4.6,0)]+[(x,4.5,w+.05) for x,w in zip(X[1:-1],W[1:-1])]+[(6.7,4.5,0)],.16,'#f4f1e6',6); m.tube([(-5.6,4.6,0)]+[(x,4.5,-w-.05) for x,w in zip(X[1:-1],W[1:-1])]+[(6.7,4.5,0)],.16,'#f4f1e6',6)
    for x in(-4,4): m.box(x,0,0,.8,1.9,4.4,'#4b5563',.1); m.box(x,0,0,.8,.4,6.4,'#4b5563',.1); m.tube([(x,0,3),(x,8,3.2),(x,9.6,1.6),(x,9.6,0)],.3,YEL,8); m.tube([(x,9.6,0),(x,7.2,0)],.08,'#2a2f38',5)
on('Lifeboat',m_(lifeboat))
def flare(m):
    lattice(m,12,3.4,96,'#b9c1ca',11,.95); m.cyl(0,0,0,1.3,98,'#8d4a34',14); m.lathe([(1.3,0),(2.2,1),(2.6,4),(2.2,4.4),(1.6,4)],'#4b5563',20,(0,97,0)); m.box(0,90,0,6,.4,6,'#4b5563',.1); [rail(m,(-3*a,-3*b),(3*b,-3*a) if 0 else (3*a,-3*b),90.4,2.4) for a,b in((1,1),(1,-1))]; m.box(0,0,0,3.6,1.6,3.6,'#59626e',.3)
on('Flare',m_(flare))
def deckframe(W,D,h=44):
    """beams and braces under a deck, middle on top of it"""
    def f(m):
        for s in(-1,1): m.box(0,-3.4,s*(D/2+.25),W+1.1,3.2,.6,'#4b5563',.15); m.box(s*(W/2+.25),-3.4,0,.6,3.2,D+1.1,'#4b5563',.15); m.box(0,-.55,s*(D/2+.32),W+1.2,.55,.62,YEL,.1); m.box(s*(W/2+.32),-.55,0,.62,.55,D+1.2,YEL,.1)
        for i in range(1,int(W//14)): m.box(-W/2+W*i/int(W//14),-5,0,1,2.6,D-1,'#59626e',.15)
        a,b=W/2-9,D/2-9
        for s in(-1,1):
            for y0,y1 in((-6,-24),(-24,-40)): m.tube([(-a,y0,s*b),(a,y1,s*b)],.9,'#b98a35',10); m.tube([(a,y0,s*b),(-a,y1,s*b)],.9,'#b98a35',10); m.tube([(s*a,y0,-b),(s*a,y1,b)],.9,'#b98a35',10); m.tube([(s*a,y0,b),(s*a,y1,-b)],.9,'#b98a35',10)
            m.tube([(-a,-24,s*b),(a,-24,s*b)],.8,'#b98a35',10); m.tube([(s*a,-24,-b),(s*a,-24,b)],.8,'#b98a35',10)
        for x in(-a,a):
            for z in(-b,b): m.cyl(x,-7,z,5.6,4,'#4b5563',18,b=.4); m.cyl(x,-26,z,5.2,3,'#b98a35',18,b=.3)
    return f
def helideck(m):
    m.lathe([(40,-7),(46.6,-2.6),(46.6,.1),(45.8,.1)],'#4b5563',48); gaps=((138,158),(222,244)) # the two bridges come in here
    for a0,a1 in((158,222),(244,498)): m.lathe([(46.6,-.6),(51,.5),(51,.9),(46.6,-.2)],YEL,round((a1-a0)/7.5),a0=a0,a1=a1)
    for i in range(24): a=i*math.pi/12; any(g<i*15<h for g,h in gaps) or m.bar((math.cos(a)*46.4,-2,math.sin(a)*46.4),(math.cos(a)*51,.6,math.sin(a)*51),.3,'#4b5563'); m.cyl(math.cos(a)*45.6,0,math.sin(a)*45.6,.35,.35,'#8dffb0' if i%2 else '#ffe28a',10,zone='G')
    for i in range(8): a=i*math.pi/4; m.bar((math.cos(a)*10,-26,math.sin(a)*10),(math.cos(a)*40,-3.5,math.sin(a)*40),1.6,'#b98a35')
on('Helideck',m_(helideck))
def dome(m): m.cyl(0,0,0,1,1.6,'#59626e',12); V,F=ico(3); m.add(V*2.3+[0,3.6,0],V,F,'#f1f4f7')
on('Dome',m_(dome))
# --- dam ----------------------------------------------------------------------------------------------------
def gatehouse(m):
    c='#c3c8cb'
    for s in(-1,1): m.box(0,0,s*9.6,16.6,16,3.4,c,.4); m.box(0,0,s*9.6,17.4,1.4,4,shade(c,.8),.3); m.box(0,14.4,s*9.6,17.6,1.6,4.2,shade(c,.85),.3); [m.box(x,2,s*11.35,1.2,12,.4,shade(c,.8),.12) for x in(-6.4,-2.2,2.2,6.4)]
    m.box(0,16,0,19,5,23,'#d8a32c',.5); m.box(0,17.6,0,19.3,2,20,GLS,.2); [m.box(s*9.66,17.4,z,.3,2.4,.5,'#f4f1e6',.06) for s in(-1,1) for z in(-9,-4.5,0,4.5,9)]; m.box(0,20.6,0,20.4,.8,24.2,'#4d5a68',.25)
    m.box(0,21.2,-6,10,5,6,'#8b97a5',.4); m.cyl(-4,23.6,-6,2,8,'#59626e',18,'x'); [m.tube([(x,21.4,-8.8),(x,16,-12.6),(x,2,-12.6)],.22,'#2a2f38',6) for x in(-3,3)]; m.box(0,15.4,0,3,.5,3,'#fff0cc',.1,None,'G'); m.cyl(7,21.4,8,.16,7,'#dfe4ea',6); m.cyl(7,28.4,8,.35,.5,'#ff5a4a',10,zone='G')
on('GateHouse',m_(gatehouse))
def turbine(m):
    m.lathe([(0,0),(6.5,0),(6.5,1.2),(6,1.6),(6,4.4),(5.4,5),(4,5.2),(4,7.6),(3.4,8.4),(3.4,9),(1.4,9.4),(0,9.4)],'#ffffff',32,zone='P'); m.lathe([(6.02,2),(6.15,2),(6.15,3.8),(6.02,3.8)],YEL,32)
    for i in range(16): a=i*math.pi/8; m.cyl(math.cos(a)*5.9,1.3,math.sin(a)*5.9,.2,.5,'#59626e',6)
    for i in range(8): a=i*math.pi/4; m.box(math.cos(a)*3.95,5.3,math.sin(a)*3.95,.3,2.2,1.4,'#4b5563',.05,Ry(-i*45))
    m.cyl(0,9.3,0,.8,1.4,'#59626e',14); m.cyl(0,10.6,0,.5,.4,'#ffd36a',12,zone='G')
on('Turbine',m_(turbine))
def transformer(m):
    c='#8fa0ad'; m.box(0,0,0,13.6,.7,9.4,CON,.15); m.box(0,.6,0,8.4,7,6.6,c,.35); m.box(0,7.5,0,9,.6,7.2,shade(c,.85),.2)
    for s in(-1,1): [m.box(-3.4+i*.98,1.2,s*3.9,.34,5.4,1.6,shade(c,.92),.1) for i in range(8)]; m.box(s*5.4,.7,0,2.2,5.6,3,'#4b5563',.25)
    for a in(-3,0,3):
        for i in range(5): m.lathe([(.3,0),(.85,.12),(.3,.5)],'#b5482c',14,(a,8.1+i*.62,0))
        m.cyl(a,11.1,0,.28,1,'#dfe4ea',10); m.tube([(a,12,0),(a*1.1,13.2,1.6),(a*1.1,13.6,4)],.08,'#2a2f38',5)
    m.lathe([(0,0),(1.1,0),(1.3,.4),(1.3,6),(1.1,6.4),(0,6.4)],c,16,(-3.2,9.3,-2.2),'x')
    m.ext([(0,.9),(-.8,-.6),(.8,-.6)],.08,'#f0c020','z',.02,(5.4,4.2,1.56))
on('Transformer',m_(transformer))
def pylon(m,h=58):
    lattice(m,14,3,h,'#9aa6b3',8.6,.8); lattice(m,3,2.4,22,'#9aa6b3',5,.5,h)
    for y,L_ in((h+3,20),(h+12,15)):
        for s in(-1,1): m.bar((0,y,.9),(s*L_,y+.6,0),.45,'#9aa6b3'); m.bar((0,y,-.9),(s*L_,y+.6,0),.45,'#9aa6b3'); m.bar((0,y+4,0),(s*L_,y+.8,0),.35,'#9aa6b3'); [m.lathe([(.12,0),(.5,.1),(.12,.45)],'#b5482c',10,(s*(L_-.6),y-2.4+i*.55,0)) for i in range(5)]
    m.cyl(0,h+22,0,.4,.6,'#ff5a4a',10,zone='G')
on('Pylon',m_(pylon))
# --- airport ------------------------------------------------------------------------------------------------
def atc(m):
    c='#e6eaee'; m.lathe([(0,0),(10,0),(10,1),(8.2,2),(7.4,8),(7,24),(7.2,34),(9,38.4),(12.8,40),(12.8,41.4),(0,41.4)],c,40); [m.box(math.cos(a)*7.4,3,math.sin(a)*7.4,.5,33,1,shade(c,.84),.12,Ry(-math.degrees(a))) for a in np.arange(8)*math.pi/4]
    m.lathe([(7,24),(14.6,24.4),(15,25),(15,26),(7,26)],'#aab4be',40); 
    for i in range(20):
        a,b=i*math.pi/10,(i+1)*math.pi/10; p=lambda q,r,y:(math.cos(q)*r,y,math.sin(q)*r)
        if i not in(3,4): m.tube([p(a,14.6,29),p(b,14.6,29)],.14,YEL,6,cap=False)
        if i!=4: m.tube([p(a,14.6,26),p(a,14.6,29)],.1,YEL,6,cap=False)
        m.tube([p(a,12.4,44.2),p(b,12.4,44.2)],.12,'#59626e',6,cap=False)
    m.lathe([(10.4,41.4),(12.6,50.2)],GLS,16); [m.bar((math.cos(a)*10.5,41.4,math.sin(a)*10.5),(math.cos(a)*12.8,50.4,math.sin(a)*12.8),.45,'#f4f6f8') for a in np.arange(16)*math.pi/8]
    m.lathe([(10,50),(13.8,50),(14.2,50.6),(14.2,51.4),(12,52.2),(0,53)],'#4d5a68',40); m.cyl(0,53,0,2.4,2,'#59626e',18); m.box(0,55,0,9,2.6,1.2,'#f4f6f8',.4,Rz(6)); m.cyl(4,52.6,3,.2,13,'#dfe4ea',8); m.cyl(4,65.6,3,.45,.7,'#ff5a4a',10,zone='G'); [m.cyl(-5+i*2,52.6,-5,.1,5,'#dfe4ea',6) for i in range(4)]
on('Tower',m_(atc))
def jetbridge(m): # 40 long (z -20..20, terminal at -20), floor top 10.2, the door to the plane is on the +x side at z 11..18
    c='#dfe5ea'; m.box(0,9,0,10.4,1.2,40.2,'#59626e',.2); m.box(0,17.2,0,10.8,1,40.4,c,.35); m.box(-4.9,10.2,0,.6,7,40,c,.12); m.box(-5.22,12.6,0,.16,2.4,37,GLS,.05)
    for z0,z1 in((-20,11),(18,20)): z,l=(z0+z1)/2,z1-z0; m.box(4.9,10.2,z,.6,2.6,l,c,.1); m.box(4.9,15.4,z,.6,1.8,l,c,.1)
    [m.box(4.9,12.8,z,.6,2.6,1.2,c,.1) for z in(-19.4,-11.6,-4,3.6,10.4,18.6)]
    m.box(0,10.2,19.7,9.2,2.6,.6,c,.1); m.box(0,15.4,19.7,9.2,1.8,.6,c,.1); [m.box(x,12.8,19.7,1.2,2.6,.6,c,.1) for x in(-4,4)]
    # the cab that turns to the plane
    m.box(7,9,14.5,3.8,1.2,8.4,'#4b5563',.15); m.box(7,17.2,14.5,3.8,.9,8.8,'#4b5563',.2); [m.box(7,10.2,z,3.6,7,.6,'#4b5563',.12) for z in(10.6,18.4)]; [m.tube([(8.6,10.2,10.4),(8.6,17.6,10.4),(8.6,17.6,18.6),(8.6,10.2,18.6)],.36,'#2b303a',8)]
    [m.tube([(-5.6,9.6,z),(-5.6,18.4,z),(5.6,18.4,z),(5.6,9.6,z)],.4,'#4b5563',8) for z in(-19.4,0)]
    m.box(0,6.4,12,8,2.7,5,'#4b5563',.3); m.cyl(0,2,12,1.3,5,'#8b97a5',16); m.box(0,1.4,12,7,1.4,2,'#4b5563',.2); [m.cyl(s*3.4-.6,1.7,12,1.7,1.2,'#1c1d21',20,'x',b=.3) for s in(-1,1)]; m.cyl(0,0,-12,1.4,9.1,'#aab4be',16); m.box(0,16.9,0,1.2,.3,30,'#fff0cc',.08,None,'G')
on('JetBridge',m_(jetbridge))
def bagtrain(m):
    c='#e0a62a'; m.box(8,1,0,8,2.6,5.6,'#2f6fae',.4); m.box(6.6,3.4,0,4.4,.8,5,'#3b434e',.2); m.box(9.6,3.4,0,1.6,1.6,4.6,'#2f6fae',.3); [m.cyl(6.4+sx*3,6.8*0,0,.1,.1,DARK,4) for sx in()]
    [m.cyl(x,1.1,z-.5,1.1,1,'#1c1d21',16,'z',b=.2) for x in(5.4,10.6) for z in(-2.7,2.7)]
    for i in range(4):
        x=-3-i*9; m.box(x,1.2,0,7.4,.8,5.2,'#59626e',.12); [m.cyl(x+a,.8,z-.35,.8,.7,'#1c1d21',14,'z',b=.15) for a in(-2.4,2.4) for z in(-2.2,2.2)]; m.tube([(x+3.6,1.5,0),(x+5.6,1.4,0)],.16,DARK,6)
        for a in(-3.5,3.5): [m.cyl(x+a,2,b,.12,4.3,'#aab4be',6) for b in(-2.4,2.4)]
        m.box(x,6.2,0,7.8,.3,5.6,c,.12); r=np.random.default_rng(i)
        for k in range(7): w,h,d=r.uniform(1.6,2.8),r.uniform(1,1.7),r.uniform(1.1,1.9); m.box(x-2.3+(k%3)*2.2,2+1.6*(k//3),r.uniform(-1.3,1.3),w,h,d,['#8a3b2e','#2d4f7a','#3f7a5a','#5a4632','#7a4a86','#b8863a'][r.integers(6)],.25,Ry(r.uniform(-14,14)))
on('BagTrain',m_(bagtrain))
def stairtruck(m): m.box(0,1.4,0,10,1,7,'#3b434e',.2); m.box(3.4,2.2,0,3.4,2.4,6.6,YEL,.4); [m.cyl(x,1.1,z-.5,1.1,1,'#1c1d21',16,'z',b=.2) for x in(-3.4,3.2) for z in(-3.1,3.1)]; m.merge(stair_mesh(7,16,9.6,'y',False),(-13+0,0,0),-90)
on('StairTruck',m_(stairtruck))
def spare(m): m.load('maps_plane.glb','Plane',(-6,-1.2,20),only=('Engine','Fan')) if 0 else None; m.lathe([(1.7,-4.6),(2.1,-4.3),(2.5,-1),(2.5,2.6),(2.3,4.2),(2.0,4.6),(1.8,4.2),(1.8,-4.6)],'#aab4be',26,(0,3.4,0),'x'); m.cyl(3,3.4,0,1.85,.4,'#2b303a',24,'x'); m.lathe([(.8,0),(.1,1.6),(0,1.6)],'#dfe4ea',16,(3.4,3.4,0),'x'); m.cyl(-6,3.4,0,1.1,8,'#6e7986',18,'x'); [m.box(3.3,3.4-.12,0,.2,1.9,.32,'#59626e',.03,Rx(i*22.5)) for i in range(16)]; [m.box(x,0,0,1,1.4,5,YEL,.15) for x in(-3,3)]; [m.box(0,.2,z,8,.5,.8,YEL,.1) for z in(-2,2)]
on('SpareEngine',m_(spare))
def windsock(m):
    m.cyl(0,0,0,.3,17,'#f4f6f8',10); m.lathe([(0,0),(1.2,0),(1.2,.6),(0,.9)],CON,14)
    for i in range(5): m.lathe([(1.2-.16*i,0),(1.2-.16*(i+1),1.7)],'#e8622c' if i%2==0 else '#f4f6f8',14,(.3+i*1.7,16.4-.1*i*i*.4,0),'x')
on('Windsock',m_(windsock))
# --- rocket base --------------------------------------------------------------------------------------------
def rocket(m):
    w='#f1f3f5'; k='#23272f'; r=8.5
    m.lathe([(0,5.4),(7.4,5.4),(8.4,6.4),(r,8),(r,24)],w,40); m.lathe([(r,24),(r+.12,24.2),(r+.12,27.8),(r,28)],k,40); m.lathe([(r,28),(r,48)],w,40); m.lathe([(r,48),(r+.12,48.1),(r+.12,50.9),(r,51)],'#d9502e',40); m.lathe([(r,51),(r,68),(7,71)],w,40); m.lathe([(7,71),(6.5,73),(6.5,80)],k,40); m.lathe([(6.5,80),(6.4,83),(5.6,87),(4.2,91),(2.6,93.4),(1.4,94.2)],w,40); m.lathe([(1.4,94),(.9,97),(.9,101),(0,104)],'#d9502e',20)
    for i in range(8): a0=i*45; m.lathe([(r+.05,29),(r+.05,38)],k if i%2 else w,5,a0=a0,a1=a0+45); m.lathe([(r+.05,38),(r+.05,47)],w if i%2 else k,5,a0=a0,a1=a0+45)
    for y in(15,60): m.lathe([(r,y),(r+.18,y),(r+.18,y+.5),(r,y+.5)],'#aab4be',40)
    for i in range(5): a=i*2*math.pi/4 if i<4 else 0; q=0 if i==4 else 4.4; m.lathe([(1.0,5.6),(1.2,4),(2.4,.4),(2.2,.4),(1,4)],'#59626e',22,(math.cos(a+.785)*q,0,math.sin(a+.785)*q))
    for s in(-1,1):
        m.lathe([(0,2.6),(3.2,2.6),(3.5,3.4),(3.5,46),(3.3,50),(2.2,54.4),(.8,57),(0,57.4)],'#dd5a30',28,(s*12.1,0,0)); m.lathe([(1.2,2.8),(2.6,0),(2.4,0),(1,2.6)],'#59626e',20,(s*12.1,0,0)); [m.lathe([(3.5,y),(3.65,y),(3.65,y+.7),(3.5,y+.7)],'#f1f3f5',28,(s*12.1,0,0)) for y in(6,18,30,42)]
        [m.bar((s*8,y,0),(s*9.4,y,0),1.2,'#59626e') for y in(10,44)]
    for i in range(4): a=45+i*90; m.ext([(0,0),(5.6,-3.4),(5.6,.6),(0,9)],.5,'#dd5a30','z',.12,(math.cos(math.radians(a))*8,9,-math.sin(math.radians(a))*8),T=Ry(a))
    for a in(-1,1):
        for b in(-1,1): m.bar((a*8.4,-0,b*8.4),(a*6,7,b*6),1.5,'#4b5563'); m.box(a*8.8,0,b*8.8,4,.8,4,'#59626e',.2)
on('Rocket',m_(rocket))
def ltower(m):
    c='#c9502c'; lattice(m,20,20,104,c,12.4,1.5); m.box(0,0,0,6,103,6,'#4b5563',.3)
    for i in range(1,8): y=i*13; m.box(0,y,0,18.6,.5,18.6,'#5d6875',.1); [rail(m,(-9.4,s*9.4),(9.4,s*9.4),y+.5,2.6) for s in(-1,1)]; m.box(3.3,y+4,0,.3,.5,2,'#fff0cc',.05,None,'G')
    for y in(32,62): m.box(-14,y,10,12,4.6,4.4,'#e3a72c',.4); [m.bar((-20+i*4,y,12.3),(-16+i*4,y+4.6,12.3),.35,'#4b5563') for i in range(3)]; m.box(-20.6,y-.4,10,1.6,5.4,5.4,'#4b5563',.4); m.tube([(-10,y+4.6,10),(-15,y+7,10),(-20,y+5,10)],.5,'#2a2f38',8)
    m.box(0,104,0,24,1.2,24,'#4b5563',.2); m.bar((0,105,0),(-16,112,6),1.1,YEL); m.bar((0,105,0),(0,118,0),1,YEL); m.tube([(0,118,0),(-16,112,6)],.14,'#2a2f38',5); m.cyl(8,105,8,.25,22,'#dfe4ea',8); m.cyl(8,127,8,.6,1,'#ff5a4a',12,zone='G')
on('LaunchTower',m_(ltower))
def sphere(m):
    V,F=ico(4); m.add(V*14+[0,21,0],V,F,'#ffffff','P'); m.lathe([(14.02,-.7),(14.25,-.7),(14.25,.7),(14.02,.7)],'#59626e',44,(0,21,0))
    for i in range(8): a=i*math.pi/4+.39; x,z=math.cos(a),math.sin(a); m.tube([(x*12.8,0,z*12.8),(x*13.2,21,z*13.2)],.8,'#6e7986',10); m.box(x*12.8,0,z*12.8,2.6,.7,2.6,CON,.15); b=a+math.pi/4; m.tube([(x*12.9,3,z*12.9),(math.cos(b)*13.1,15,math.sin(b)*13.1)],.22,'#6e7986',6)
    m.cyl(0,34.2,0,5.4,.8,'#59626e',24)
    for i in range(12):
        if i in(2,3): continue # the catwalk from the ladder (local +z)
        q=[(math.cos(v)*5.1,35,math.sin(v)*5.1) for v in(i*math.pi/6,(i+1)*math.pi/6)]; m.tube([(p[0],37.6,p[2]) for p in q],.11,YEL,6,cap=False); [m.tube([p,(p[0],37.6,p[2])],.1,YEL,5) for p in q]
    m.box(0,34.4,9.8,3.2,.6,11.4,'#59626e',.1); [m.tube([(s_*1.5,35,5),(s_*1.5,37.6,5),(s_*1.5,37.6,15.3),(s_*1.5,35,15.3)],.11,YEL,6) for s_ in(-1,1)]; m.bar((0,30.5,8.6),(0,34.4,14.6),.5,'#59626e'); [m.bar((0,y,14),(0,y,15.4),.3,'#59626e') for y in(8,21)]
    m.cyl(0,2,0,.9,6,'#d9502e',14); m.tube([(0,3,0),(6,3,0),(12,3,6),(15,1,9)],.7,'#d9502e',12)
on('Sphere',m_(sphere))
def radar(m):
    m.lathe([(0,0),(3.6,0),(3.6,.8),(2.7,1.6),(2.3,12),(3,14),(0,14)],'#dfe4ea',24); m.box(0,13,0,5,4.6,6,'#4b5563',.6); [m.box(0,14,s*3.6,3.4,9,1.4,'#dfe4ea',.4) for s in(-1,1)]
    T=Rz(50); R=np.linspace(0,14,9); A=np.linspace(0,2*np.pi,37); P=np.array([[(r*math.cos(a),r*r/44,r*math.sin(a)) for a in A] for r in R])@T.T+[-1.5,20,0]; m.sheet(P,'#f1f4f7',double=True); m.lathe([(13.8,4.2),(14.3,4.3),(14.3,4.8),(13.8,4.7)],'#d9502e',36,(-1.5,20,0),T=T)
    for i in range(12): a=i*math.pi/6; q=[np.array([r*math.cos(a),r*r/44-.35,r*math.sin(a)])@T.T+[-1.5,20,0] for r in(2,8,13.6)]; m.tube(q,.22,'#8b97a5',6)
    f=np.array([0,12,0])@T.T+[-1.5,20,0]; [m.tube([np.array([9*math.cos(a),2,9*math.sin(a)])@T.T+[-1.5,20,0],f],.18,'#8b97a5',6) for a in(0,2.1,4.2)]; m.lathe([(0,-1),(1.1,-.6),(1.1,.6),(0,1)],'#d9502e',14,f,T=T)
on('Radar',m_(radar))
def watertower(m):
    lattice(m,17,14,40,'#aab4be',10,1.1); m.lathe([(0,38),(5,38.6),(11,41.4),(13,45),(13,55),(12,57.6),(6,61),(1.4,62.4),(0,62.6)],'#eef1f4',40); m.lathe([(13.02,48),(13.12,48),(13.12,52),(13.02,52)],'#2f6fae',40); m.cyl(0,0,0,1.4,39,'#aab4be',14); m.lathe([(12.4,43.6),(16.6,43.6),(16.6,44.2),(12.4,44.2)],'#59626e',40)
    [m.bar((math.cos(v)*7.2,39,math.sin(v)*7.2),(math.cos(v)*16,43.7,math.sin(v)*16),.5,'#59626e') for v in np.arange(8)*math.pi/4]; [m.bar((0,y,8),(0,y,16.4),.35,'#59626e') for y in(12,26)]
    for i in range(20):
        if i in(4,5): continue # ladder (local +z)
        a,b=i*math.pi/10,(i+1)*math.pi/10; m.tube([(math.cos(a)*16.3,46.8,math.sin(a)*16.3),(math.cos(b)*16.3,46.8,math.sin(b)*16.3)],.12,YEL,6,cap=False); m.tube([(math.cos(a)*16.3,44,math.sin(a)*16.3),(math.cos(a)*16.3,46.8,math.sin(a)*16.3)],.09,YEL,5,cap=False)
    m.cyl(0,62.4,0,.4,.8,'#ff5a4a',10,zone='G')
on('WaterTower',m_(watertower))
def stage(m):
    m.lathe([(0,1),(3,0),(5.6,.4),(6.5,2),(6.5,36),(6,38),(5,38.6),(0,38.6)],'#eef1f4',36,(-22,13.5,0),'x'); [m.lathe([(6.5,q),(6.7,q),(6.7,q+1.4),(6.5,q+1.4)],c,36,(-22,13.5,0),'x') for q,c in((6,'#23272f'),(18,'#d9502e'),(30,'#23272f'))]
    for a in range(4): q=a*math.pi/2+.78; m.lathe([(.8,38.4),(1,39.8),(2.2,43),(2,43),(.8,40)],'#59626e',18,(-22,13.5+math.sin(q)*3.2,math.cos(q)*3.2),'x')
    for x in(-16,16): m.box(x,0,0,3,1,14,'#59626e',.2); [m.bar((x,.6,s*6),(x,8,s*3.4),1.4,YEL) for s in(-1,1)]; m.box(x,6.4,0,3,1.6,10,YEL,.3); [m.ext([(-2,0),(2,0),(2,3.6),(0,1.2)],2.6,YEL,'x',.15,(x,8,s*4.6),T=Ry(0 if s>0 else 180)) for s in(-1,1)]
on('Stage',m_(stage))
def bridgecrane(m): # over the assembly hall: rails on two columns
    for s in(-1,1): m.box(s*28,0,0,4.6,34,4.6,'#d8a32c',.3); m.box(s*28,0,0,6,1,6,'#59626e',.2); [m.box(s*28,8+i*8,2.4,4.8,.5,.2,'#23272f',.05) for i in range(3)]
    for z in(-1.7,1.7): m.box(0,34,z,62,3.6,1,'#d8a32c',.15)
    m.box(-8,37.4,0,7,2.4,6,'#4b5563',.3); [m.tube([(-8+a,37,0),(-8+a,20,0)],.12,'#23272f',5) for a in(-.6,.6)]; m.box(-8,17.6,0,3,2.6,1.6,'#d8a32c',.35); m.tube([(-8,17.8,0),(-8,16.2,0),(-7.1,15.4,0),(-6.4,16.2,0)],.3,'#23272f',8)
on('BridgeCrane',m_(bridgecrane))
# --- rail yard ----------------------------------------------------------------------------------------------
def track(m,L_=43):
    m.ext([(-4.9,-.02),(4.9,-.02),(3.6,.28),(-3.6,.28)],L_,'#93897c','z',.02); r=np.random.default_rng(4)
    n=round(L_/2.39)
    for i in range(n): z=-L_/2+L_*(i+.5)/n; m.box(0,.2,z,8,.34,1.1,shade('#6d5642',r.uniform(.85,1.12)),.07,Ry(r.uniform(-1.5,1.5)))
    for s in(-1,1): m.box(s*2.6,.52,0,.7,.14,L_,'#6f4a36',.03); m.box(s*2.6,.62,0,.2,.34,L_,'#6f4a36',.03); m.box(s*2.6,.92,0,.42,.2,L_,'#b9c0c7',.05)
on('Track',m_(track)); on('TrackHalf',m_(lambda m:track(m,21.5)))
def buffer(m): # end of a track, bumper looks to +z
    for s in(-1,1): m.bar((s*2.6,.2,-3.4),(s*2.6,4,.2),.7,'#b5482c'); m.bar((s*2.6,0,.4),(s*2.6,5,.4),.7,'#b5482c'); m.cyl(s*2.6,3.9,.7,.8,.7,'#3b434e',16,'z')
    m.box(0,3.2,.4,8.4,1.5,1,'#b5482c',.15); [m.box(-3+i*2,3.3,.93,1,1.3,.08,'#f4f1e6',.02) for i in range(4)]; m.box(0,0,-3.4,7,.7,1.2,'#59626e',.1)
on('Buffer',m_(buffer))
def footbridge(m,L_=186):
    m.box(0,-1.7,0,11,.6,L_,'#4b5563',.1); [m.box(0,-1.1,-L_/2+1+i*2,10.4,.35 if 0 else .3,1.8,shade('#8b97a5',.94+.1*(i%2)),.06) for i in range(int(L_/2))]
    for s in(-1,1):
        x=s*5.2; m.box(x,-1.8,0,.7,1.6,L_,'#b5482c',.12); m.box(x,3,0,.5,.5,L_,'#b5482c',.1); n=round(L_/6)
        for i in range(n+1): z=-L_/2+.4+(L_-.8)*i/n; m.box(x,-.2,z,.45,3.4,.45,'#b5482c',.08)
        for i in range(n): z=-L_/2+.4+(L_-.8)*i/n; w=(L_-.8)/n; m.bar((x,-.1 if i%2 else 3.1,z),(x,3.1 if i%2 else -.1,z+w),.28,'#b5482c')
        for z in(-84,-36,12,60,88): m.box(s*4,-18,z,1.8,16.4,1.8,'#5d6875',.2); m.box(s*4,-18,z,3.4,.8,3.4,CON,.15); m.bar((s*4,-6,z),(s*4,-1.8,z+5),.6,'#5d6875'); m.bar((s*4,-6,z),(s*4,-1.8,z-5),.6,'#5d6875')
    for z in(-84,-36,12,60,88): m.bar((-4,-4,z),(4,-1.8 if 0 else -4,z),.7,'#5d6875'); m.bar((-4,-14,z),(4,-5,z),.35,'#5d6875'); m.bar((4,-14,z),(-4,-5,z),.35,'#5d6875')
    for z in range(-80,90,32): m.tube([(5.2,3.3,z),(5.2,8,z),(3.6,8.8,z)],.16,'#3b434e',7); m.box(3.2,8.4,z,1.6,.35,.8,'#fff0c4',.1,None,'G')
on('Footbridge',m_(footbridge))
def station(m): # platform roof 150 x 16, middle on the platform top
    for x in(-68,-34,0,34,68): m.lathe([(0,0),(1.2,0),(1.2,.6),(.7,1.2),(.6,10)],'#3f6d58',14,(x,0,0)); [m.tube([(x,8.4,0),(x,11.4,s*2.2),(x,12.6,s*6.6)],.4,'#3f6d58',10) for s in(-1,1)]; m.bar((x,12.8,-7.6),(x,12.8,7.6),.7,'#3f6d58')
    n=50; m.box(0,13.4,0,150.6,.35,16.4,'#7fa8a0',.08); [m.box(-75+150*(i+.5)/n,13.7,0,.35,.3,16.2,'#6c948c',.06) for i in range(n)]; [m.box(0,12.7,s*8.2,151,1.2,.5,'#f1ead8',.12) for s in(-1,1)]; [m.box(-74+i*3.02,11.9,s*8.2,1.2,.9,.36,'#f1ead8',.1) for i in range(50) for s in(-1,1)]
    m.box(-17,8.6,0,.6,.5,.5,DARK,.1); m.tube([(-17,13.2,0),(-17,11,0)],.12,DARK,6); m.lathe([(0,-.5),(1.5,-.5),(1.6,-.3),(1.6,.3),(1.5,.5),(0,.5)],'#f4f1e6',24,(-17,9.6,0),'z'); [m.box(-17,9.6,s*.52,.14,1.1,.05,DARK,.01) for s in(-1,1)]; [m.box(x,12.5,0,6,.3,.8,'#fff0cc',.08,None,'G') for x in(-51,-17+34*1-0,51)]
on('Station',m_(station))
def turntable(m):
    m.lathe([(17,-.05),(22.6,-.05),(22.6,.7),(22,.9),(21,.9),(20.4,.42),(17,.42)],CON,48); m.lathe([(0,.14),(20.4,.14)],'#6d6860',48); m.lathe([(18.4,.3),(18.8,.3),(18.8,.6),(18.4,.6)],'#8b97a5',48)
    m.box(0,.5,0,43,1.4,9.4,'#4b5563',.2); [m.box(0,1.8,s*2.6,43,.3,.45,'#b9c0c7',.06) for s in(-1,1)]; [m.box(-20.6+i*1.72,1.62,0,.9,.25,8.4,'#6d5642',.06) for i in range(25)]; [rail(m,(-21,s*4.6),(21,s*4.6),1.7,3) for s in(-1,1)]; m.box(19,1.7,-6.4,3.4,6,3.4,YEL,.3); m.box(19,4.4,-6.4,3.5,2.2,3.5,GLS,.2)
on('Turntable',m_(turntable))
def portal(m): # legs at +-38, +-20, height 44
    c='#d8a32c'
    for x in(-38,38):
        for z in(-20,20): m.box(x,0,z,4.2,44,4.2,c,.35); m.box(x,0,z,6,2.4,8,'#4b5563',.4); [m.cyl(x-.6,1.2,z+q,1.2,1.2,'#23272f',16,'x',b=.2) for q in(-2.4,2.4)]
        m.box(x,18,0,2,2.4,40,c,.25); m.bar((x,19,-19),(x,43,0),1.2,c); m.bar((x,19,19),(x,43,0),1.2,c); m.box(x,44,0,5,4.4,44,c,.35)
    for z in(-20,20): m.box(0,44,z,86,5,4.2,c,.35); [m.box(-40+i*8,45,z+s*2.15,.5,3,.2,shade(c,.75),.05) for i in range(11) for s in(-1,1)]; rail(m,(-42,z),(42,z),49,2.6,'#f4f1e6',9)
    m.box(-12,49,0,8.4,4,46,'#4b5563',.4); m.box(-12,53,0,6.6,3,9,'#8b97a5',.4); m.box(-12,40,8,5.6,5,5.6,'#2f6fae',.5); m.box(-12,41.4,8,5.8,2.8,5.8,GLS,.3); [m.tube([(-12+a,49,b),(-12+a*2.4,25.4,b*1.1)],.12,'#23272f',5) for a in(-3,3) for b in(-3,3)]; m.box(-12,24.2,0,18,1.2,7,c,.25)
on('Portal',m_(portal))
def signalbase(m): m.box(0,15.4,0,34.4,2,32.4,'#4d5a68',.3); [m.bar((sx*7,6,sz*7),(sx*15.5,15.4,sz*14.5),1.1,'#5d6875') for sx in(-1,1) for sz in(-1,1)]; [rail(m,(-16.9,s*15.9),(16.9,s*15.9),17.4,3) for s in(1,)]; rail(m,(16.9,-15.9),(16.9,15.9),17.4,3)
on('SignalBase',m_(signalbase))
def signal(m): m.cyl(0,0,0,.35,14,'#3b434e',10); m.box(0,0,0,2,1,2,CON,.15); m.box(.9,9.4,0,1.3,5,1.6,'#23272f',.25); [m.cyl(1.5,10.4+i*1.5,0,.45,.2,c,14,'x',zone='G') for i,c in enumerate(('#3dff8a','#5a4a20','#5a2020'))]; [m.lathe([(.5,0),(.62,.8)],'#23272f',12,(1.5,10.4+i*1.5,0),'x',a0=-20,a1=200) for i in range(3)]; m.tube([(-.5,0,0),(-.5,13,0)],.08,'#8b97a5',5); [m.tube([(-.9,1+i,-.5),(-.9,1+i,.5)],.06,'#8b97a5',5) for i in range(12)]
on('Signal',m_(signal))
# --- snow village ------------------------------------------------------------------------------------------------
SNOW='#eef4fa'; LOG='#8a5c38'
def logwall(m,at,w,h,t,T,c=LOG):
    n=max(1,round(h/1.15)); r=h/n/2
    for i in range(n): p=np.array([-w/2,r+i*2*r,0])@T.T+at; m.lathe([(0,0),(r*1.04,0),(r*1.04,w),(0,w)],shade(c,.88+.16*((i*7)%3)/2),8,p,'x',T=T)
def cabin_mesh(w,d,h,sides,parts,seed=1):
    m=M(); g=d*.36
    for q in parts:
        if q.get('roof'): continue
        T=Ry(q['r']); at=np.array([q['x'],q['y'],q['z']])
        if q['w']>1.6: logwall(m,at,q['w'],q['h'],q['d'],T)
        else: m.box(*at,q['w']+.1,q['h'],q['d'],shade(LOG,.7),.1,T)
    for a in(-1,1):
        for b in(-1,1): m.box(a*(w/2-.6),0,b*(d/2-.6),1.9,h+.2,1.9,shade(LOG,.66),.2); m.box(a*(w/2-.6),0,b*(d/2-.6),2.6,.8,2.6,'#8b97a8',.2)
    for i,(k,(px,pz,ln)) in enumerate(zip(sides,((0,-d/2+.7,w),(w/2-.7,0,d-2.8),(0,d/2-.7,w),(-w/2+.7,0,d-2.8)))):
        T=Ry({0:0,1:-90,2:180,3:90}[i]); B=lambda x,y,z,W,Hh,D,c_,b=.1,zone='R':m.box(*(np.array([x,y,z],float)@T.T+(px,0,pz)),W,Hh,D,c_,b,T,zone)
        if k=='D': [B(s*5.4,0,0,.9,10,2,'#5f7f6a',.12) for s in(-1,1)]; B(0,min(10,h-1),0,11.8,.9,2,'#5f7f6a',.12); B(0,0,-1.6,10,.3,2.6,'#8b97a8',.1); B(0,min(11.1,h-.6),-1.2,.9,1.1,.9,'#ffcf7a',.2,'G')
        if k=='W': B(0,3.2,0,ln,.4,2.1,'#5f7f6a',.1); B(0,3.5,-1,ln,.35,.7,SNOW,.15); B(0,7.8,0,ln,.4,2,'#5f7f6a',.1)
        if k=='B': [B(s*1.55,2.9,0,.45,3.4,2,'#5f7f6a',.1) for s in(-1,1)]; B(0,2.9,0,3.5,.45,2,'#5f7f6a',.1); B(0,5.9,0,3.5,.45,2,'#5f7f6a',.1)
    m.box(0,h,0,w+.6,.6,d+.6,shade(LOG,.75),.1); m.box(0,h-.4,0,w*.4,.3,1,'#ffe0a8',.08,None,'G')
    for s in(-1,1): # gables and roof with thick snow
        for i in range(int(g/1.1)): q=1-(i*1.1+.5)/g; m.box(s*(w/2-.8),h+.6+i*1.1,0,1.1,1.06,(d-.6)*q,shade(LOG,.9+.12*(i%2)),.2)
        l=math.hypot(d/2+2.2,g+.9); an=math.degrees(math.atan2(g+.9,d/2+2.2)); T=Rx(s*an); c=np.array([0,h+.5+g/2,s*(d/4+.9)]); m.box(c[0],c[1]-.3,c[2],w+3.4,.6,l,shade(LOG,.55),.1,T); o=np.array([0,.75,0])@T.T
        U=np.linspace(-1,1,15); V=np.linspace(-1,1,7); u,v=np.meshgrid(U,V); r=np.random.default_rng(seed+s); thick=1.15*(1-np.maximum(abs(u),0)**12)*(1-np.maximum(abs(v),0)**10)+.12*np.sin(u*5+seed)*np.sin(v*4); P=np.stack([u*(w/2+1.8),thick,v*l/2],-1)@T.T+c+o*.3; m.sheet(P,SNOW)
        for k in range(9): x=-w/2+w*(k+.5)/9+r.uniform(-1,1); e=np.array([x,0,s*l/2])@T.T+c; m.lathe([(0,-r.uniform(.8,2.2)),(.16,0)],'#cfe6f5',6,e)
    m.box(w*.28,h,-d*.18,3,g+3.4,3,'#8d8f96',.2); m.box(w*.28,h+g+3.2,-d*.18,3.6,.7,3.6,'#70737b',.15); m.box(w*.28,h+g+3.8,-d*.18,3.7,.5,3.7,SNOW,.22); m.box(0,-.02,0,w-1.4,.12,d-1.4,'#7a5636',.03); return m
_H=K.hall
def fx(k,x,y,z,s=1): return dict(s='fx',k=k,x=x,y=y,z=z,r=0,sc=s)
def chim(w,d,sides): # the chimney stands over the fireplace, at the wall marked H
    i=sides.find('H'); return (w*.28,-d*.18) if i<0 else ((0,-d/2+2.5),(w/2-2.5,0),(0,d/2-2.5),(-w/2+2.5,0))[i]
def cabin(x,z,w,d,h=11,r=0,y=0,sides="DWDW"):
    cx_,cz_=chim(w,d,sides)
    P=_H(0,0,w,d,h,0,0,sides,'wood','roof',10,1.4); n=reg(f'Cabin{w}x{d}x{h}{sides}',lambda:cabin_mesh(w,d,h,sides,P,w)); g=d*.36
    return K.at(x,z,r,y,hull(P,K.ramp(0,d/4+.5,w+2,d/2+1,g,'roof',h+1),K.ramp(0,-d/4-.5,w+2,d/2+1,g,'roof',h+1,180),K.box(cx_,cz_,3,3,g+3,'rock',h))+[mod(n),light(0,h-2,0,'#ffbf73',30,1.3),fx('chimney',cx_,h+g+4.4,cz_)])
def snowbank(m):
    u,v=np.meshgrid(np.linspace(-1,1,21),np.linspace(-1,1,11)); y=3.7*np.clip(1-abs(u)**5,0,1)*np.clip(1-abs(v)**2.6,0,1)**.8*(1+.12*np.sin(u*7)+.1*np.sin(v*5+u*3)); m.sheet(np.stack([u*9.6,y-.1,v*3.4],-1),SNOW)
on('SnowBank',m_(snowbank))
def bank(x,z,r=0,y=0,s=1): return hull(K.at(x,z,r,y,[K.box(0,0,16*s,3,3.3,'snow'),K.box(0,0,17*s,4.6,1.6,'snow')]))+[mod('SnowBank',x,z,r,y,sx=s)]
def woodpile(m):
    r=np.random.default_rng(2)
    for row in range(4):
        for i in range(8-row%2): x=-6.3+i*1.8+(row%2)*.9; q=.84+r.uniform(-.06,.06); m.cyl(x,.9+row*1.5,-2.1,q,4.2,shade('#7a5233',r.uniform(.85,1.15)),10,'z',b=.05); [m.lathe([(0,0),(q*.86,0)],shade('#d9b07c',r.uniform(.9,1.05)),10,(x,.9+row*1.5,s*2.19 if s>0 else -2.19),'z') for s in(-1,1)]
    [m.cyl(s*7.4,0,z,.3,7,'#5c3f28',8) for s in(-1,1) for z in(-1.2,1.2)]; u,v=np.meshgrid(np.linspace(-1,1,13),np.linspace(-1,1,5)); m.sheet(np.stack([u*7.6,6.6+.7*(1-u**8)*(1-v**4)+.1*np.sin(u*6),v*2.4],-1),SNOW)
on('WoodPile',m_(woodpile))
def pile(x,z,r=0,y=0): return hull(K.at(x,z,r,y,[K.box(0,0,15,4.4,7,'wood')]))+[mod('WoodPile',x,z,r,y)]
def logs(m):
    r=np.random.default_rng(5)
    for x,y in((-3.4,1.7),(0,1.7),(3.4,1.7),(-1.7,4.6),(1.7,4.6),(0,7.5)): m.lathe([(0,-13),(1.7,-13),(1.62,0),(1.5,13),(0,13)],shade('#7a5233',r.uniform(.85,1.15)),14,(x,y,0),'z'); [m.lathe([(0,0),(1.45,0)],'#d9b07c',14,(x,y,s*13.09),'z') for s in(-1,1)]
    [m.box(s*5.4,0,z,.7,5,.7,'#5c3f28',.1) for s in(-1,1) for z in(-7,7)]
on('Logs',m_(logs))
def logpile(x,z,r=0,y=0): return hull(K.at(x,z,r,y,[K.box(0,0,10.4,26,3.2,'wood'),K.box(0,0,7,26,3,'wood',3.2),K.box(0,0,3.4,26,3,'wood',6.2)]))+[mod('Logs',x,z,r,y)]
def snowman(m):
    for y,r in((1.5,1.6),(3.9,1.15),(5.9,1)): m.solid(2,(0,y,0),np.eye(3),(2*r,2*r*.95,2*r))
    for y,r in((1.5,1.7),(3.9,1.25),(5.7,.9)): V,F=ico(3); m.add(V*r+[0,y,0],V,F,SNOW)
    m.lathe([(.16,0),(0,1.1)],'#e8762c',8,(0,5.7,.85),'z'); [m.cyl(s*.33,5.95,.78,.1,.12,DARK,6,'z') for s in(-1,1)]; m.lathe([(.85,0),(1.05,-.1),(1.05,.35),(.8,.4)],'#c2352d',14,(0,4.85,0)); m.box(.6,3.6,1.05,.5,1.6,.3,'#c2352d',.1); m.cyl(0,6.35,0,1.1,.18,DARK,16); m.cyl(0,6.5,0,.72,1.1,DARK,16); [m.tube([(s*1.1,4.1,0),(s*2.2,4.9,.2),(s*2.7,5.6,.3)],.09,'#5c3f28',5) for s in(-1,1)]
on('Snowman',m_(snowman))
def sled(m):
    for s in(-1,1): m.tube([(-4,.35,s*1.6),(3.4,.35,s*1.6),(4.8,1.2,s*1.6),(4.6,2.4,s*1.6)],.2,'#b5362b',8); [m.cyl(x,.4,s*1.6,.14,1.2,'#b5362b',6) for x in(-3,0,3)]
    [m.box(0,1.6,-1.6+i*.8,8,.25,.66,'#b98552',.06) for i in range(5)]
on('Sled',m_(sled))
def watch(m): # wooden tower: floor at 16, 16 x 16
    for a in(-1,1):
        for b in(-1,1): m.bar((a*8.4,0,b*8.4),(a*6.6,27,b*6.6),1.3,shade(LOG,.8))
    for s in(-1,1): [m.bar((-8*k,1,s*8.2),(7.4*k,15,s*7.4),.7,LOG) for k in(-1,1)]; [m.bar((s*8.2,1,-8*k),(s*7.4,15,7.4*k),.7,LOG) for k in(-1,1)]
    [m.box(0,15.2,-7.3+i*1.62,17,.8,1.5,shade(LOG,1+.08*(i%2)),.08) for i in range(10)]
    for s in(-1,1): logwall(m,np.array([0,16,s*7.6]),16,3.4,1,Ry(0)); 
    logwall(m,np.array([7.6,16,0]),14.6,3.4,1,Ry(90)); logwall(m,np.array([-7.6,16,-5]),5,3.4,1,Ry(90)); logwall(m,np.array([-7.6,16,5]),5,3.4,1,Ry(90))
    m.lathe([(13,26.4),(12.4,27.4),(0,35)],SNOW,4,a0=45,a1=405,ang=10); m.lathe([(12.6,26.2),(0,26.6)],shade(LOG,.5),4,a0=45,a1=405,ang=10); m.box(0,25.4,0,1,1,1,'#ffcf7a',.2,None,'G')
on('Watch',m_(watch))
def liftpole(m): m.cyl(0,0,0,1,34,'#6e7f90',14,r2=.7); m.box(0,0,0,4,1.6,4,CON,.3); m.box(0,33.4,0,1.4,1.2,16,'#6e7f90',.2); [m.box(x,34.4,s*7,2.4,.5,.6,'#3b434e',.1) for s in(-1,1) for x in(-1.6,1.6)]; [m.lathe([(0,-.2),(.7,-.2),(.7,.2),(0,.2)],'#c2352d',14,(x,34.6,s*7),'z') for s in(-1,1) for x in(-2,0,2)]
on('LiftPole',m_(liftpole))
def chair(m): m.tube([(0,0,0),(0,-5,0)],.16,'#3b434e',6); m.tube([(-2,-5,0),(2,-5,0)],.16,'#3b434e',6); [m.tube([(s*2,-5,0),(s*2,-8,.2),(s*2,-8,1.8)],.14,'#3b434e',6) for s in(-1,1)]; m.box(0,-8.2,1,4,.3,1.8,'#c2352d',.12); m.box(0,-7.9,.1,4,1.8,.3,'#c2352d',.12)
on('Chair',m_(chair))
def saw(m): m.box(0,0,0,20,2.6,5,LOG,.2); m.box(0,2.6,-1.4,20,.4,.5,'#8b97a5',.05); m.lathe([(0,-.08),(3,-.08),(3,.08),(0,.08)],'#c3ccd5',30,(2,3.4,0),'z'); m.lathe([(0,-13),(1.2,-13),(1.2,-1),(0,-1)],'#7a5233',12,(3.4,4,.9),'x') ; m.box(-6,.2,3.6,3.4,3.4,2.6,'#c2352d',.3)
on('Saw',m_(saw))
def icebridge(m,L_=34,w=16): # stone bridge
    for s in(-1,1):
        x=s*(w/2-.8); r=np.random.default_rng(3+s)
        for i in range(12): z=-L_/2+L_*(i+.5)/12; m.box(x,0,z,1.7,3.2+r.uniform(-.1,.25),L_/12-.1,shade('#8b97a8',r.uniform(.88,1.1)),.2); m.box(x,3.3,z,2,.5,L_/12-.05,SNOW,.2)
        a=np.linspace(0,np.pi,12); pts=[(s*(w/2+.02),-8.2+6.6*math.sin(q),-math.cos(q)*13) for q in a]; [m.bar(p,q,.7,'#76828f',h=1.3) for p,q in zip(pts,pts[1:])]
    m.box(0,-1.5,0,w,1.5,L_,'#8b97a8',.15); [m.box(0,-8,s*15.4,w+.6,6.8,4,'#7f8b99',.3) for s in(-1,1)]
on('StoneBridge',m_(icebridge))
def snowfir(m): # 25 high at scale 1
    m.cyl(0,0,0,.75,8,'#5c3f28',10,r2=.5); r=np.random.default_rng(3)
    for i,(y,w,h) in enumerate(((3.2,6.4,8.2),(7.4,5.4,7.4),(11.4,4.4,6.6),(15.2,3.3,6),(18.8,2.2,6.2))):
        a=np.linspace(0,2*np.pi,25); k=9-i; w1=w*(1+.13*np.cos(a*k+i)); dy=-.55*np.cos(a*k+i); P=[];C=[]
        for t,col_ in((0,'#2c5c43'),(.0,'#f4f8fc'),(.16,'#e6eff6'),(.34,'#43805a'),(.68,'#3a7050'),(1,'#f4f8fc')): P.append(np.stack([np.cos(a)*w1*(1-t),y+dy*(1-t)+h*t**.9,np.sin(a)*w1*(1-t)],1)); C.append(np.repeat(H(col_)[None],25,0)*np.clip(.92+.1*np.cos(a*k+i+1.5),0,1)[:,None])
        m.sheet(np.array(P[1:])[::-1],np.array(C[1:])[::-1]); m.sheet(np.array([P[0],np.stack([np.cos(a)*w*.25,0*a+y+1.4,np.sin(a)*w*.25],1)]),'#2a5740')
on('SnowFir',m_(snowfir))
def snowbush(m): m.rock(0,0,0,6.6,5.2,6.4,'#3f7a55',5,3,.5,.3,snow='#eef4fa'); m.rock(1.6,0,1.4,4,3.4,4,'#47855d',8,2,.5,.3,snow='#eef4fa')
on('SnowBush',m_(snowbush))
def hillw(m):
    a=np.linspace(0,2*np.pi,61); prof=[(46.5,0,0),(46.2,3,0),(45.9,6,.4),(45.2,7.03,1),(31.5,7.05,1),(29.6,7.2,1),(29.2,10,0),(28.9,13,.4),(28.2,14.03,1),(0,14.05,1)]; r=np.random.default_rng(1); P=[];C=[]
    for q,y,s in prof: n=(np.sin(a*7+y)*.5+np.sin(a*13+y*2)*.35+np.sin(a*3)*.4)*(.6 if y not in(7.05,14.05) and q else 0); P.append(np.stack([np.cos(a)*(q+n),0*a+y,np.sin(a)*(q+n)],1)); C.append(np.repeat((H('#8b97a8')*(1-s)+H(SNOW)*s)[None],61,0)*(.95+.05*np.sin(a*9+y))[:,None])
    m.sheet(np.array(P)[::-1],np.array(C)[::-1])
on('HillW',m_(hillw))
def hille(m): # 96 x 80 block (z -40..40), top 18, tunnel along x: z -14..14, 13 high
    r=np.random.default_rng(4); n=lambda a,b:1.1*np.sin(a*.31+b*.5)+.8*np.sin(a*.77+1+b*.9)+.5*np.sin(a*1.7+b)
    def wall(p,q,out,y0,y1,k):
        t=np.linspace(0,1,k); yy=np.linspace(y0,y1,8); G=[];C=[]
        for y in yy: e=1.2*np.clip((18-y)/18,0,1); o=(n(t*np.hypot(q[0]-p[0],q[1]-p[1]),y)*.3+.25+e*.35)*(0 if y==y1 and y1==18 else 1); G.append(np.stack([p[0]+(q[0]-p[0])*t+out[0]*o,0*t+y,p[1]+(q[1]-p[1])*t+out[1]*o],1)); C.append(np.repeat((H('#8290a1')*(.85+.02*y) if y<16.5 else H(SNOW))[None],k,0)*(1+.06*np.sin(t*40+y*2))[:,None])
        G,C=np.array(G),np.array(C); f=np.cross(G[1,1]-G[0,1],G[0,2]-G[0,1]) if 0 else None; m.sheet(G if (out[0]+out[1])*(1 if out[1]==0 else -1)>0 else G[::-1],C if (out[0]+out[1])*(1 if out[1]==0 else -1)>0 else C[::-1])
    wall((-48,-40),(48,-40),(0,-1),0,18,40); wall((-48,40),(48,40),(0,1),0,18,40)
    for s in(-1,1):
        for z0,z1 in((-40,-14),(14,40)): wall((s*48,z0),(s*48,z1),(s,0),0,18,12)
        wall((s*48,-14),(s*48,14),(s,0),13,18,12)
        for z in(-1,1): m.box(s*48.6,0,z*12.6,2.2,13,2.2,LOG,.2)
        m.box(s*48.6,12.4,0,2.4,1.8,29,LOG,.2); m.box(s*49.8,14.4,0,.6,2.6,10,'#b98552',.1); m.box(s*49.8,10.6,0,1,1,1,'#ffcf7a',.2,None,'G')
    u,v=np.meshgrid(np.linspace(-48,48,33),np.linspace(-40,40,25)); m.sheet(np.stack([u,18.05+.0*u,v],-1),SNOW)
    for s in(-1,1):
        u,y=np.meshgrid(np.linspace(-48,48,30),np.linspace(0,13,6)); m.sheet((lambda P:P if s<0 else P[::-1])(np.stack([u,y,s*(13.9-.35-.3*np.sin(u*.6+y)-.25*np.sin(u*1.7+y*2))],-1)),'#6d7887')
    u,v=np.meshgrid(np.linspace(-48,48,30),np.linspace(-14,14,8)); m.sheet(np.stack([u,12.9-.3*np.sin(u*.7+v),v],-1)[::-1],'#5f6a79')
    for x in(-32,-16,0,16,32): [m.box(x,0,z*12.6,1.4,12.4,1.4,LOG,.15) for z in(-1,1)]; m.box(x,11.4,0,1.5,1.3,26.4,LOG,.15)
    for z in(-1.8,1.8): m.box(0,.12,z,98,.2,.3,'#8b97a5',.05)
    [m.box(-47+i*3.2,.02,0,.8,.16,5.4,'#5c3f28',.05) for i in range(30)]
on('HillE',m_(hille))
def fire(m):
    for i in range(9): a=i*.698; m.rock(math.cos(a)*2.3,0,math.sin(a)*2.3,1.4,1,1.3,'#7f8b99',i,1)
    for i in range(5): a=i*1.257; m.bar((math.cos(a)*1.7,.3,math.sin(a)*1.7),(-math.cos(a)*.3,1.7,-math.sin(a)*.3),.5,'#5c3f28')
    for i in range(3): a=i*2.1+.5; x,z=math.cos(a)*6.5,math.sin(a)*6.5; T=Ry(-math.degrees(a)); m.lathe([(0,-2.6),(.9,-2.6),(.9,2.6),(0,2.6)],LOG,12,(x,.9,z),'z',T=T)
on('Fire',m_(fire))
def liftcable(m):
    def y(t): return 35.2-3.6*(1-(2*t-1)**2)
    for s in(-1,1):
        o=np.array([-.45,.9])*s*5.2
        a,b=np.array([-66,-34])+o,np.array([66,30])+o; m.tube([(a[0]+(b[0]-a[0])*t,y(t),a[1]+(b[1]-a[1])*t) for t in np.linspace(0,1,13)],.12,'#2a2f38',5); m.tube([(a[0],35.2,a[1]),(a[0]-150,16,a[1]-86)],.12,'#2a2f38',5); m.tube([(b[0],35.2,b[1]),(b[0]+160,40,b[1]+90)],.12,'#2a2f38',5)
REG['LiftCable']=lambda:(lambda m:(liftcable(m),m)[1])(M(ground=False,ao=False))
# --- ship ---------------------------------------------------------------------------------------------------------------
def shiphull(m): # from -226 to 238, waterline -31
    X=np.array([-226,-222,-205,-160,-100,0,100,150,175,195,212,226,238.]); top=np.array([50,51,51.4,51.4,51.4,51.4,51.4,51.4,49,42,31,17,1.5]); wl=np.array([34,42,49,51,51,51,51,49,42,31,18,6,.3]); yt=np.array([0,0,0,0,0,0,0,0,3,6,6.4,7.4,9.])
    Y=np.linspace(0,1,7)
    for s in(-1,1):
        P=np.array([[(x,yt[i]*(1-q)-44*q,s*(top[i]*(1-q**1.6)+wl[i]*q**1.6)) for q in Y] for i,x in enumerate(X)]); C=np.zeros(P.shape); C[:]=H('#2c4a6b'); C[P[...,1]<-24]=H('#a63a2c'); C[:,0]=H('#e8ecef'); m.sheet(P if s>0 else P[::-1],C)
        m.tube([(x,yt[i]+.1,s*(top[i]+.1)) for i,x in enumerate(X)],.7,'#e8ecef',8)
    hw=lambda x:np.interp(x,X,top)-.05
    for s in(-1,1): xs=np.linspace(-224,158,9); m.sheet(np.array([[(x,-.12,s*z) for x in xs] for z in(49.2,51.2)])[::s],'#4f7468')
    xs=np.linspace(183,237.5,20); m.sheet(np.array([[(x,5.86,u*hw(x)) for x in xs] for u in np.linspace(-1,1,5)]),'#4f7468')
    for a,b in zip(range(184,236,4),range(188,240,4)): m.solid(1,((a+b)/2,5.3,0),np.eye(3),(4,1,2*hw((a+b)/2)))
    m.box(-225,-1.6,0,2.4,1.5,100.6,'#e8ecef',.1); P=np.array([[(X[0],-44*q,(top[0]*(1-q)+wl[0]*q)*u) for u in np.linspace(-1,1,7)] for q in Y]); m.sheet(P,'#2c4a6b')
on('ShipHull',m_(shiphull))
def bridgehouse(m): # upper decks, starts at y 0 = roof of the second floor, 30 x 46
    w='#eef1f3'; m.box(0,0,0,30,9,46,w,.5); m.box(0,4.4,0,30.3,2.2,42,GLS,.2); [m.box(s*15.1,4.2,-20+i*5,.4,2.8,.6,w,.08) for s in(-1,1) for i in range(9)]; m.box(2,9,0,26,1,84,w,.4); m.box(6,10,0,16,8.6,38,w,.6); m.box(6.3,12.6,0,16.2,3.4,36,GLS,.25); [m.box(14.3,12.4,-18+i*4,.5,4,.5,w,.08) for i in range(10)]
    for s in(-1,1): rail(m,(14.6,s*41.5),(-10.6,s*41.5),10,3,'#f4f6f8'); rail(m,(14.6,s*41.5),(14.6,s*19.5),10,3,'#f4f6f8'); m.box(2,9,s*41,8,4,2,w,.4)
    m.box(6,18.6,0,18,.9,40,'#4d5a68',.3); m.cyl(4,19.4,0,.6,16,'#dfe4ea',10); m.box(4,30,0,1,.8,12,'#dfe4ea',.1); m.box(4,33.6,0,.9,1.2,8,'#f4f6f8',.2); [m.cyl(4,26,s*5,.1,9,'#dfe4ea',6) for s in(-1,1)]; V,F=ico(3); [m.add(V*2+[0,21.6,s*13],V,F,'#f4f6f8') for s in(-1,1)]
    m.box(-22,-12,0,13,30,17,'#d9502e',1.2); m.box(-22,10,0,13.3,4,17.3,'#f4f6f8',.3); m.box(-22,18,0,11,1.4,15,DARK,.3); [m.cyl(-22+a,18.6,b,1.1,3.4,'#3b434e',14) for a in(-3,3) for b in(-4,0,4)]
on('BridgeHouse',m_(bridgehouse))
def windlass(m):
    for s in(-1,1): m.box(0,0,s*9,9,.8,9,'#4b5563',.2); m.lathe([(0,-3.4),(2.6,-3.4),(2.6,-2.8),(1.4,-2.6),(1.4,2.6),(2.6,2.8),(2.6,3.4),(0,3.4)],'#3f7f6c',20,(0,3.4,s*9),'z'); [m.box(0,.6,s*9+q,2,3,.7,'#3f7f6c',.12) for q in(-4,4)]; m.lathe([(1.35,-2.4),(1.75,-2.2),(1.75,2.2),(1.35,2.4)],'#59626e',18,(0,3.4,s*9),'z'); [m.box(2+i*1.2,3.2-.02*i,s*9,1,.4,.7 if i%2 else .35,'#3b434e',.1) for i in range(9)]
on('Windlass',m_(windlass))
def bollard(m): m.box(0,0,0,6,.5,2.6,'#3b434e',.12); [m.lathe([(0,0),(.8,0),(.7,2),(1.05,2.3),(1.05,2.7),(0,2.8)],'#3b434e',16,(s*1.7,.4,0)) for s in(-1,1)]
on('Bollard',m_(bollard))
def foremast(m): m.cyl(0,0,0,1.2,34,'#eef1f3',14,r2=.7); m.box(0,24,0,3,.4,6,'#eef1f3',.1); m.box(0,28,0,1,.8,9,'#eef1f3',.1); m.cyl(0,34,0,.5,1,'#fff4d0',10,zone='G'); [m.tube([(0,30,0),(s*0-14,0,s*12)],.1,'#3b434e',5) for s in(-1,1)]; [m.tube([(1.1,y,-.5),(1.1,y,.5)],.07,'#8b97a5',5) for y in range(1,24)]
on('Foremast',m_(foremast))
def coaming(w,d):
    def f(m):
        for s in(-1,1): m.box(0,0,s*(d/2+.5),w+2,1.1,1,'#c2452d',.15); m.box(s*(w/2+.5),0,0,1,1.1,d,'#c2452d',.15); m.box(0,-2.7,s*(d/2+.16),w+.6,2.6,.5,'#59626e',.1); m.box(s*(w/2+.16),-2.7,0,.5,2.6,d,'#59626e',.1)
    return f
on('Hatch',m_(coaming(84,52)))
def holdwalls(m): # -110..110, +-44, floor 0, 15 high
    for s in(-1,1):
        for i in range(23): m.box(-110+i*10,0,s*43.2,1,15,1.6,'#a85d3f',.15)
        m.box(0,7,s*43.4,220,1,1.4,'#a85d3f',.15); m.box(0,0,s*43.6,220,1.4,1.2,'#7d4530',.15)
        for i in range(9): m.box(s*109.2,0,-40+i*10,1.6,15,1,'#a85d3f',.15)
on('Hold',m_(holdwalls))
# --- landings of stairs: a frame with planks, posts below, railings only where nobody walks -----------------------
def landing(x0,z0,x1,z1,y,rails=(),legs=(),low=0,c='#7c8896'):
    """rails: (xa,za,xb,zb) lines on the edge, legs: (x,z) posts down to low"""
    cx,cz,w,d=(x0+x1)/2,(z0+z1)/2,x1-x0,z1-z0; R=tuple((a-cx,b-cz,e-cx,f-cz) for a,b,e,f in rails); G=tuple((a-cx,b-cz) for a,b in legs)
    def f(m):
        [m.box(s*(w/2-.3),-1.5,0,.6,1.5,d,'#4b5563',.12) for s in(-1,1)]; [m.box(0,-1.5,s*(d/2-.3),w-1.2,1.5,.6,'#4b5563',.12) for s in(-1,1)]; n=max(2,round(d/5)); [m.box(0,-1.2,-d/2+d*i/n,w-1.2,.8,.5,'#4b5563',.08) for i in range(1,n)]
        k=int((d-1.2)/1.1); [m.box(0,-.34,-d/2+.6+(d-1.2)*(i+.5)/k,w-1.2,.34,(d-1.2)/k-.22,shade(c,.94+.09*(i%2)),.06) for i in range(k)]
        for a,b,e,g in R: q=lambda v,h:v-math.copysign(.3,v) if abs(abs(v)-h/2)<.05 else v; rail(m,(q(a,w),q(b,d)),(q(e,w),q(g,d)),0)
        for a,b in G: m.cyl(a,low-y,b,.6,y-low-1.4,'#4b5563',14); m.box(a,low-y,b,2.4,.5,2.4,CON,.1); [m.bar((a,-5,b),(a+(3 if a<0 else -3)*u,-1.4,b+(3 if b<0 else -3)*(1-u)),.4,'#4b5563') for u in(0,1)]
    n=reg('Landing%gx%g_%s'%(w,d,__import__('zlib').crc32(repr((R,G,round(y-low,2))).encode())%99991),m_(f)); P=[K.box(cx,cz,w,d,1.4,'grate',y-1.4)]+[K.box(a,b,1.2,1.2,y-low-1.4,'dark',low) for a,b in legs]
    for a,b,e,g in rails: P.append(K.box((a+e)/2,(b+g)/2,max(abs(e-a),.4),max(abs(g-b),.4),3,'rail',y))
    return hull(P)+[mod(n,cx,cz,0,y)]
# --- plain boxes that are left ----------------------------------------------------------------------------------
def bench(w,h,d):
    def f(m):
        L_,s=max(w,d),min(w,d); T=Ry(0 if w>=d else 90); B=lambda x,y,z,a,b,c,cc,bv=.1:m.box(*(np.array([x,y,z],float)@T.T),a,b,c,cc,bv,T); n=max(1,round(L_/2.6))
        if h>5: B(0,0,0,L_,h,s*.94,'#5d7f9e'); [B(-L_/2+L_*(i+.5)/n,.3,s*.47,L_/n-.2,h-.5,.2,'#6e90b0',.06) for i in range(n)]; return
        for q in(-L_/2+1,L_/2-1): B(q,0,0,.5,h*.42,s*.8,'#4b5563')
        for i in range(n): x=-L_/2+L_*(i+.5)/n; B(x,h*.4,.1,L_/n-.14,.6,s*.86,'#3f6fb0',.22); B(x,h*.55,-s*.38,L_/n-.14,h*.62,.55,'#3f6fb0',.22)
    return m_(f)
def unit(w,h,d):
    def f(m):
        c='#a3aeb9'; m.box(0,0,0,w-.1,.4,d-.1,'#59626e',.06); m.box(0,.35,0,w,h-.35,d,c,.18); n=max(2,int(h/.6))
        for s in(-1,1):
            for i in range(1,n-1): m.box(0,.4+(h-.8)*i/n,s*(d/2+.02),w*.72,.18,.1,shade(c,.55),.02)
            m.box(s*(w/2+.02),h*.3,0,.1,h*.45,d*.4,shade(c,.8),.04)
        r=min(w,d)*.36; m.lathe([(0,0),(r,0),(r,.35),(r*.86,.5),(0,.5)],'#3b434e',22,(0,h-.02,0)); [m.box(0,h+.44,0,r*1.6,.08,.3,'#6e7986',.02,Ry(45*i)) for i in range(4)]
    return m_(f)
def block(w,h,d,c):
    def f(m): m.box(0,0,0,w,h,d,c,.3); m.box(0,0,0,w+.24,min(.8,h*.25),d+.24,shade(c,.8),.12)
    return m_(f)
def wbox(w,h,d): return m_(lambda m:woodbox(m,0,0,0,w,h,d))
MAP=['']
USE={('Oil Rig','wood',9,3,4):'Table',('Oil Rig','seat',4,6.4,9):'Bunk',('Oil Rig','metal',8,6,8):'Generator',('Hydro Dam','metal',3,8,4):'Switchgear',('Hydro Dam','metal',3,6,4):'Switchgear',('Hydro Dam','metal',8,4,4):'Desk',('Airport','wood',10,4,5):'Counter',('Rocket Base','metal',8,6,6):'Generator',('Rocket Base','metal',10,6,8):'Generator',('Rocket Base','wood',14,5,3):'Workbench',('Rocket Base','dark',12,3.4,4):'Desk',('Rail Yard','wood',10,4,5):'Counter',('Rail Yard','metal',8,5,4):'Vending',('Cargo Ship','wood',8,3,4):'Table',('Cargo Ship','seat',4,6.4,10):'Bunk'}
def finish(P):
    """last pass over all pieces of a map"""
    out=[]
    for p in P:
        if p['s'] in('mod','light','tree','sign','fx','ladder') or p.get('hull') or p.get('deco') or p.get('soft'):
            out.append(p)
            if p.get('hull') and p['s']=='ramp' and p['c'] in('dark','wood','yellow') : L_=p['d']; n=reg(f"Plank{p['w']}x{L_}x{p['h']}{p['c'][0]}",lambda p=p:stair_mesh(p['w'],p['d'],p['h'],p['c'],True)); out.append(mod(n,p['x'],p['z'],p['r'],p['y']))
            continue
        s,c,w,h,d=p['s'],p['c'],p['w'],p['h'],p['d']; big=max(w,d); n=None
        if s=='box' and big<=16 and min(w,d)>=2 and h<=9.5:
            import props3 as P3; k=P3.KIND
            if (MAP[0],c,w,h,d) in USE: n=k[USE[MAP[0],c,w,h,d]](w,h,d)
            elif c=='wood': n=k['Goods'](w,h,d)
            elif c=='seat': n=reg(f'Bench{w}x{h}x{d}',bench(w,h,d))
            elif c in('metal','dark') : n=k['Chiller' if c=='metal' else 'Switchgear'](w,h,d)
            elif c in('yellow','cargo','cargo2','concrete','concrete2','white','light') and big<=12: n=reg(f'Block{w}x{h}x{d}{c}',block(w,h,d,col(c)))
        if n: out+=hull(p)+[mod(n,p['x'],p['z'],p['r'],p['y'])]
        elif s=='box' and c=='rail' and min(w,h,d)<.9:
            if h>1: out.append(dict(p,s='cyl',w=.35,d=.35))
            else: out.append(dict(p,s='hcyl',w=max(w,d),h=.34,d=.34,r=p['r'] if w>=d else p['r']+90,y=p['y']+.1))
        else: out.append(p)
    return out
