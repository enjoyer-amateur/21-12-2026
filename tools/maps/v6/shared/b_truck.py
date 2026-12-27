"""Box truck (hide in the back) and fuel truck: one cab. Same places as the old collision: box x -13..7, z +-4.05, y 2..10.9; cab x 7..13.7; window x 0, y 6.2, 2.6 wide on +z."""
from lib import *
BK='#1d2126'; GY='#59626b'; LT='#e8ebec'; GL='#22384a'; MT='#aeb6bb'
def wheel(p,x,z,r=1.7,w=1.15,front=False):  # stands on y 0
    s=1 if z>0 else -1; p.lathe([(r*.62,0),(r*.9,0),(r,.14),(r,w-.14),(r*.9,w),(r*.62,w)],'R',BK,16,(x,r,z-s*w/2),'z',T=I3 if s>0 else Ry(180),ang=50)
    q=[(r*.62,w-.03),(r*.56,w-.12),(r*.5,w-.4),(r*.22,w-.4 if not front else w-.2),(r*.2,w-.05),(0,w-.05)]; p.lathe(q,'M',[MT,'#8d969c','#c3cacd','#9aa3a8','#d5dadc'],14,(x,r,z-s*w/2),'z',T=I3 if s>0 else Ry(180),ang=30)
def cab(p,x0=7.7,y0=2.0):
    """front of the truck looks to +x. width 7.5"""
    n=10; xa,ra=x0+2.5,2.05; arch=[(xa+ra*math.cos(a),1.7+ra*math.sin(a)) for a in np.linspace(math.radians(9),math.radians(171),n)]
    pr=[(x0,y0+.02)]+arch[::-1]+[(x0+5.75,y0+.02),(x0+6.0,y0+.5),(x0+6.0,5.3),(x0+5.35,8.35),(x0+4.7,9.0),(x0,9.0)]
    p.slab(pr,-3.7,3.7,'P','#ffffff',b=.16,smooth=0)
    p.slab([(xa-ra-.1,1.75)]+[(xa+(ra+.02)*math.cos(a),1.7+(ra+.02)*math.sin(a)) for a in np.linspace(math.pi,0,8)]+[(xa+ra+.1,1.75)],-3.45,3.45,'R',BK,caps=(0,0)) if 0 else 0
    for z in(-1,1): # arches, windows, doors
        B=[A(xa+ra*1.0*math.cos(a),1.7+ra*math.sin(a),0) for a in np.linspace(math.radians(3),math.radians(177),9)]
        for a,b in zip(B,B[1:]): o=un((a+b)/2-A(xa,1.7,0)); p.quad(*[q+A(0,0,z*zz)+o*k for q,zz,k in((a,3.92,.0),(b,3.92,.0),(b,3.92,.28),(a,3.92,.28))],'R','#2a2f35',(0,0,z)); p.quad(*[q+A(0,0,z*zz)+o*.28 for q,zz in((a,3.6),(b,3.6),(b,3.92),(a,3.92))],'R','#2a2f35',o); p.quad(*[q+A(0,0,z*zz) for q,zz in((a,2.2),(b,2.2),(b,3.92),(a,3.92))],'R','#15181c',-o)
        T=Ry(0 if z>0 else 180); f=lambda pts:[(q[0] if z>0 else -q[0],q[1]) for q in pts]
        p.slab(f([(x0+1.15,5.35),(x0+5.2,5.35),(x0+4.75,8.0),(x0+1.15,8.0)]),0,.09,'R','#2a2f35',T,(0,0,z*3.7)); p.slab(f([(x0+1.35,5.55),(x0+4.95,5.55),(x0+4.58,7.8),(x0+1.35,7.8)]),.0,.17,'R',GL,T,(0,0,z*3.7)); p.slab(f([(x0+2.2,5.55),(x0+3.1,5.55),(x0+2.3,7.8),(x0+1.4,7.8)]),.1,.25,'R','#35536b',T,(0,0,z*3.7),sides=False,caps=(0,1))
        [p.box(x0+dx,y,z*3.7,w,h,.16,'P','#7a7a7a',skip='z' if z>0 else 'Z') for dx,y,w,h in((.95,3.9,.09,4.4),(5.05,3.6,.09,1.75),(3,8.2,4.1,.09))]; p.box(x0+1.55,4.75,z*3.8,.8,.18,.2,'R','#2a2f35'); p.box(x0+5.05,2.35,z*3.55,1.3,.25,.6,'M',GY); p.box(x0+5.05,3.2,z*3.6,1.2,.2,.4,'M',GY)
        p.tube([(x0+5.5,8.1,z*3.6),(x0+6.1,8.2,z*4.4),(x0+6.1,6.1,z*4.4),(x0+5.75,5.9,z*3.6)],.08,'R','#2a2f35',5); p.box(x0+6.05,6.35,z*4.45,.28,1.65,.75,'R','#2a2f35',.07); p.box(x0+5.88,6.5,z*4.45,.06,1.35,.58,'R','#8fb0c0',skip='X')
    # front: glass, visor, grille, bumper, lamps
    d=A(x0+5.35-(x0+6.0),8.35-5.3,0); L=np.linalg.norm(d); u=d/L; nn=A(u[1],-u[0],0); base=A(x0+6.0,5.3,0); F=lambda s,z,o:base+u*s+A(0,0,z)+nn*o
    for (s0,s1,w,o,c) in((.12,2.95,3.35,.07,'#23282d'),(.3,2.78,3.15,.17,GL)): p.quad(F(s0,-w,o),F(s0,w,o),F(s1,w-.12,o),F(s1,-w+.12,o),'R',c,nn)
    p.quad(F(.3,-2.0,.27),F(.3,-.9,.27),F(2.78,.4,.27),F(2.78,-.7,.27),'R','#35536b',nn); [p.bar(F(.25,z,.32),F(1.5,z+1.3,.32),.07,'R',BK) for z in(-2.2,.4)]
    p.box(x0+5.55,8.45,0,1.35,.14,6.9,'R','#2a2f35',T=Rz(-14)); p.box(x0+6.04,3.35,0,.2,1.75,4.7,'R','#262b30',.05); [p.box(x0+6.14,3.5+i*.36,0,.12,.14,4.4,'M',MT,skip='x') for i in range(5)]; p.box(x0+6.16,4.62,0,.12,.5,.9,'P','#ffffff'); 
    p.box(x0+6.02,2.0,0,.5,1.15,7.5,'R','#3a4147',.12); p.box(x0+6.3,2.35,0,.1,.5,1.7,'R','#e9ecec')
    for z in(-1,1): p.box(x0+6.06,3.35,z*2.98,.2,.95,1.25,'R','#2a2f35',.05); p.box(x0+6.16,3.45,z*2.95,.12,.72,.8,'G','#fff3cf'); p.box(x0+6.16,3.45,z*3.5,.12,.72,.18,'G','#ffa63c'); p.box(x0+6.28,2.4,z*2.7,.08,.4,.7,'R','#dfe7ea')
    [p.box(x0+4.6,9.0,z,.35,.22,.5,'G','#ffb04a') for z in(-2.6,0,2.6)]
def chassis(p,x0,x1,tail):
    for z in(-1,1): p.box((x0+x1)/2,1.75,z*1.5,x1-x0,.75,.45,'R','#30363c',skip='y')
    [p.box(x,1.85,0,.4,.5,2.6,'R','#30363c') for x in np.linspace(x0+1,x1-1,5)]; p.box(tail,1.55,0,.35,.55,7,'R','#3a4147',.05)
    for z in(-1,1): p.box(tail-.18,1.6,z*2.9,.12,.42,1.0,'G','#ff4a3a'); p.box(tail-.18,1.6,z*2.15,.12,.42,.4,'G','#ffa63c')
def truck():
    p=Part(); cab(p); chassis(p,-12.7,12,-12.8); [wheel(p,-9,z*3.15,1.34,1.6) for z in(-1,1)]; [wheel(p,10.2,z*3.3,1.7,1.15,True) for z in(-1,1)]
    X0,X1,Y0,Y1,Z=-13,7,2.8,10.4,4.05; p.box(-3,2.0,0,20,.82,8.1,'R','#4a535b',.05); p.box(-3,2.82,0,19.4,.1,7.3,'W','#96744f',g=9,skip='yxXzZ'); [p.box(-13+i*2,2.92,0,.06,.09,7.2,'W','#63492f',skip='yzZ') for i in range(1,10)]
    def wall(z,rs):
        for x0,x1,y0,y1 in rs:
            p.corr(x1-x0,y1-y0,'R',LT,Ry(0 if z>0 else 180),((x0+x1)/2,y0,z*(Z-.03)),2.2,.12,3,None,flat=.42,vary=.02); p.quad((x0,y0,z*(Z-.42)),(x1,y0,z*(Z-.42)),(x1,y1,z*(Z-.42)),(x0,y1,z*(Z-.42)),'R','#d5d9da',(0,0,-z),max(1,int((x1-x0)/6)),1,.7)
    wall(-1,[(X0,X1,Y0,Y1)]); wall(1,[(X0,-1.3,Y0,Y1),(1.3,X1,Y0,Y1),(-1.3,1.3,Y0,4.9),(-1.3,1.3,7.5,Y1)])
    for s in(-1,1): p.box(s*1.42,4.9,Z-.2,.3,2.6,.62,'R','#3a4147'); p.box(0,6.2+s*1.42-.15,Z-.2,3.14,.3,.68,'R','#3a4147')
    for z in(-1,1): # stripe in the colour of the piece, aluminium edges
        for x0,x1 in(((X0+4.1,X1-.4),) if z<0 else ((X0+4.1,X1-.4),)): p.box((x0+x1)/2,3.25,z*(Z+.02),x1-x0,.95,.14,'P','#ffffff',skip='z' if z>0 else 'Z')
        p.box(-3,Y1-.05,z*(Z-.14),20,.5,.4,'M',MT,.06); p.box(-3,2.72,z*(Z+.03),20,.24,.2,'M',MT); [p.box(x,2.9,z*(Z-.13),.4,Y1-2.9,.42,'M',MT,skip='yY') for x in(X0+.2,X1-.12)]
        p.box(X0+1.95,2.95,z*(Z+.17),3.6,7.3,.2,'R',LT,.04); [p.box(X0+1.95,y,z*(Z+.32),3.3,.22,.12,'R','#c5cbce',skip='z' if z>0 else 'Z') for y in(3.6,6.4,9.4)]; p.tube([(X0+3.4,3.0,z*(Z+.36)),(X0+3.4,10.2,z*(Z+.36))],.08,'M',MT,5); p.box(X0+3.4,6.0,z*(Z+.42),.2,.8,.2,'M',GY)
        [p.box(-1.8,y,z*3.85,10.5,.3,.14,'M',MT) for y in(1.05,1.75)]; [p.box(x,1.0,z*3.7,.2,1.3,.16,'M',GY) for x in(-6.6,3)]
        p.box(-11.2,.7,z*3.2,.1,1.5,1.5,'R',BK)
    p.quad((X1-.2,Y0,-Z+.1),(X1-.2,Y0,Z-.1),(X1-.2,Y1,Z-.1),(X1-.2,Y1,-Z+.1),'R','#d5d9da',(-1,0,0),1,1,.7); p.quad((X1+.02,Y0,-Z+.1),(X1+.02,Y0,Z-.1),(X1+.02,Y1,Z-.1),(X1+.02,Y1,-Z+.1),'R',LT,(1,0,0)); p.box(-3,Y1+.05,0,19.9,.45,7.7,'R',LT,g=9,skip='y'); p.quad((X0,Y1-.02,-3.7),(X1,Y1-.02,-3.7),(X1,Y1-.02,3.7),(X0,Y1-.02,3.7),'R','#ced3d5',(0,-1,0),3,1,.7)
    p.box(X0+.2,Y1-.35,0,.42,.6,7.4,'M',MT); p.box(-1,Y1-.2,0,3,.14,.6,'G','#fff3d6'); [p.box(-3,y,z*(Z-.5),19,.22,.1,'W','#a8845c',skip='zxX' if z<0 else 'ZxX') for y in(5.0,) for z in(-1,)]
    p.slab([(0,0),(2.6,0),(2.2,1.0),(0,1.9)],-3.3,3.3,'P','#ffffff',at=(8.1,9.0,0),b=.12); return p
def fueler():
    p=Part(); cab(p,7.1); chassis(p,-13,11,-12.95); [wheel(p,x,z*3.1,1.7,1.6) for z in(-1,1) for x in(-9.3,-5.3)]; [wheel(p,9.6,z*3.3,1.7,1.15,True) for z in(-1,1)]
    r=3.45; y=6.55; L0,L1=-12.4,6.2; E=lambda s:[(0,0),(1.6,.12),(2.75,.5),(3.25,1.0),(r,1.7)]
    prof=[(0,0),(1.7,.1),(2.8,.45),(3.25,.95),(r,1.7),(r,L1-L0-1.7),(3.25,L1-L0-.95),(2.8,L1-L0-.45),(1.7,L1-L0-.1),(0,L1-L0)]; p.lathe(prof,'P','#ffffff',24,(L0,y,0),'x',ang=60)
    for q in(2.2,6.6,11.8,16.4): p.lathe([(r-.03,q-.18),(r+.1,q-.18),(r+.1,q+.18),(r-.03,q+.18)],'M',MT,24,(L0,y,0),'x',ang=20)
    p.lathe([(r+.07,7.6),(r+.07,10.8)],'R','#eceeee',24,(L0,y,0),'x',a0=38,a1=142); p.lathe([(r+.07,7.6),(r+.07,10.8)],'R','#eceeee',24,(L0,y,0),'x',a0=218,a1=322); [p.slab([(0,1),(1,0),(0,-1),(-1,0)],r+.08,r+.2,'R','#e0682c',Ry(a),(L0+9.2,y,0)) for a in(0,180)]
    for x in(-9.6,-3,3.6): p.box(x,2.5,0,.7,1.5,5.4,'R','#3a4147'); 
    p.box(-3.1,y+r-.12,0,14,.22,1.8,'Q','#a9b1b5',.0); [p.tube([(-10,y+r+.05,z),(-10,y+r+1.1,z),(3.8,y+r+1.1,z),(3.8,y+r+.05,z)],.08,'M','#e2b02e',5) for z in(-.95,.95)]; [p.tube([(x,y+r,z),(x,y+r+1.1,z)],.07,'M','#e2b02e',5) for x in(-5.4,-.8) for z in(-.95,.95)]
    for x in(-7.5,-3,1.6): p.cyl(x,y+r,0,.72,.45,'M','#8d969c',12); p.cyl(x,y+r+.44,0,.5,.14,'M','#c3cacd',12); 
    for z in(-1,1): p.tube([(-12.55,3.0,z*.65),(-12.7,8,z*.65),(-11.3,10.1,z*.65)],.09,'M','#e2b02e',5)
    [p.box(-12.62,3.4+i*1.0,0,.12,.14,1.3,'M','#e2b02e') for i in range(5)]
    for z in(-1,1): # cabinet with valves on one side, tool box on the other, mud guards
        p.box(-.2,1.4,z*3.3,3.6,1.7,1.1,'R','#c9cfd2',.08); [p.box(-.2+a,1.6,z*3.86,1.5,1.3,.1,'R','#aab2b6',skip='z' if z>0 else 'Z') for a in(-.85,.85)]; [p.box(-.2+a,2.15,z*3.95,.4,.14,.14,'R','#2a2f35') for a in(-.85,.85)]
        p.slab([(-11.5,2.6),(-10.9,3.75),(-3.7,3.75),(-3.1,2.6),(-3.35,2.6),(-4.0,3.55),(-10.6,3.55),(-11.25,2.6)],z*2.3,z*3.95,'R','#3a4147')
    p.tube([(-12.5,2.7,2.2),(-13.2,2.7,2.2),(-13.2,2.2,2.2)],.3,'M','#c2452d',8); return p
if __name__=='__main__': save({'Truck':truck(),'Fueler':fueler()},back=False)
