"""Machines and props of the dam."""
from mk import *
from dam import CON,CON2,CON3,ST,ST2,YE,ZN
from bld import WO,WO2,WO3,vent
G1='#3f86a0'; G2='#2f6a82'; TY='#26282b'
def wheel(m,x,y,z,r,w,ax='z',rim='#b9c1c6'):
    at=(x-w/2 if ax=='x' else x,y,z-w/2 if ax=='z' else z); m.lathe([(0,0),(r*.86,0),(r,w*.18),(r,w*.82),(r*.86,w),(0,w)],TY,18,at,ax); 
    for s in(-.02,w-.04): m.lathe([(0,0),(r*.56,0),(r*.56,.06),(0,.06)],rim,12,(at[0]+(s if ax=='x' else 0),y,at[2]+(s if ax=='z' else 0)),ax,'M')
def generator():
    """vertical generator, 13 wide base, 11.5 high: stator, cover with windows, exciter, railing"""
    m=K(); m.L=4; m.lathe([(0,0),(6.6,0),(6.6,.9),(6.3,1.0),(0,1.0)],CON2,36,zone='C'); m.lathe([(5.6,1),(5.75,1.1),(5.75,1.8),(5.4,1.9),(5.4,6.3),(5.75,6.4),(5.75,7.0),(5.5,7.2),(4.4,8.1),(4.4,8.5),(2.6,8.7)],G1,36); m.L=0
    for i in range(12):
        a=i*math.pi/6+.13; T=Ry(-math.degrees(a)+90); m.box(math.cos(a)*5.45,2.3,math.sin(a)*5.45,2.1,3.4,.45,G2,.06,T); [m.box(math.cos(a)*5.66,2.6+j*.42,math.sin(a)*5.66,1.7,.18,.14,'#9fb3bd',.0,T) for j in range(7)]
    for i in range(12): a=i*math.pi/6; m.box(math.cos(a)*5.62,1.8,math.sin(a)*5.62,.34,4.6,.5,shade(G1,.86),.0,Ry(-math.degrees(a)+90))
    m.lathe([(2.5,8.5),(2.5,9.2),(1.9,9.4),(1.9,10.6),(1.5,11),(.7,11.1),(.7,11.6),(0,11.6)],YE,24); m.lathe([(2.0,9.7),(2.02,10.2)],'#b5482c',24); [m.b(math.cos(a)*1.95,9.45,math.sin(a)*1.95,.3,1.0,.3,ST2,'M',0) for a in np.arange(6)*math.pi/3]
    R_=6.1; P=[(R_*math.cos(a),R_*math.sin(a)) for a in np.linspace(.35,2*math.pi-.35,17)]
    for h in(1.7,3.0): m.tube([(x,1+h,z) for x,z in P],.09,YE,6)
    [m.tube([(x,1,z),(x,4,z)],.09,YE,6,cap=False) for x,z in P[::2]]; m.b(6.6,0,0,1.6,.5,3,ST,'Q',.04); m.b(-3.6,8.1,3.2,1.2,1.4,.7,'#d5d9d6','R',.06,Ry(-40)); return m.out(5,.55,wear=.03,dirt=.1)
def penstock():
    """steel pipe from the dam wall (z -7) to the hall (z 9.6), middle y 10.2, 5.8 thick; origin = map z 24"""
    m=K(ground=False); m.L=5; m.lathe([(2.9,-8),(2.9,10.2)],'#4d8ca3',24,(0,10.2,0),'z'); m.L=0
    for z in(-6.6,-1,4,8.6): m.lathe([(2.9,-.3),(3.35,-.3),(3.35,.3),(2.9,.3)],'#3a7087',24,(0,10.2,z),'z'); [m.lathe([(0,0),(.16,0),(.16,.16),(0,.16)],'#c9d2d6',6,(3.1*math.cos(a),10.2+3.1*math.sin(a),z+.3),'z') for a in np.arange(12)*math.pi/6]
    m.b(0,6.2,-7.2,7.6,8,1.6,CON2,'C',.2); [m.b(s*3.2,0,4,.8,9,1.2,ST2,'M',.06) for s in(-1,1)]; m.b(0,6.6,4,7.2,.7,1.4,ST2,'M',.06); [m.b(s*3.2,-.1,4,1.6,.5,2,CON2,'C',.06) for s in(-1,1)]; m.lathe([(0,0),(.9,0),(.9,.5),(0,.5)],ST,12,(0,13.0,1.5)); return m.out(5,.6,wear=.06,streak=.12,dirt=0)
def roofunit():
    """10x8x4 cooling unit"""
    m=K(); m.b(0,0,0,9.6,.4,7.6,ST2,'M',.05); m.L=4; m.b(0,.4,0,9.4,3.1,7.4,'#c3c9c6','R',.12); m.L=0; [m.b(0,.8+i*.36,s*3.74,8.4,.14,.12,'#7f8a90','M',0) for i in range(7) for s in(-1,1)]; [m.b(s*4.74,.8+i*.36,0,.12,.14,6.2,'#7f8a90','M',0) for i in range(7) for s in(-1,1)]
    for x in(-2.4,2.4): m.lathe([(2.05,3.4),(2.05,3.9),(1.85,3.9),(1.85,3.5)],ST2,20,(x,0,0),'y','M'); m.lathe([(0,3.52),(1.85,3.52)],'#2b3036',20,(x,0,0)); [m.b(x,3.62,0,3.5,.05,.4,'#59656d','M',0,Ry(a)) for a in(0,60,120)]; [m.lathe([(r,3.86),(r+.07,3.86)],'#dfe4e6',20,(x,0,0)) for r in(.5,1,1.5)]
    return m.out(3,.5,wear=.05,streak=.15)
def skylight(): # 12 x 1.8 x 5
    m=K(); m.b(0,0,0,12,.7,5,CON2,'C',.06)
    for s in(-1,1): m.ext([(s*2.3,.65),(0,1.8),(0,1.68),(s*2.2,.6)],11.4,'#9cc3d2','x',0,zone='V')
    [m.ext([(-2.4,.6),(2.4,.6),(0,1.9)],.18,ST2,'x',0,at=(-5.7+i*1.9,0,0),zone='M') for i in range(7)]; m.b(0,1.72,0,11.6,.16,.3,ST2,'M',0); return m.out(2,.4)
def insul(m,x,y,z,n,r=.62,c='#8c3f28',T=None): m.lathe([p for i in range(n) for p in((r*.45,i*.5),(r,i*.5+.12),(r*.45,i*.5+.42))]+[(r*.45,n*.5+.1),(0,n*.5+.1)],c,10,(x,y,z),'y','R',80,T)
def transformer():
    """13 x 9.4, about 12 high; front +z"""
    m=K(); c='#8ba09c'; m.b(0,-.3,0,14.4,.9,10.4,CON2,'C',.1); m.L=4; m.b(0,.7,0,8.4,6.9,6,c,'R',.25); m.b(0,7.5,0,9,.5,6.6,shade(c,.86),'R',.1); m.L=0
    for s in(-1,1):
        for i in range(9): m.b(-3.5+i*.88,1.4,s*4.05,.26,5.2,1.7,shade(c,.95),'R',0)
        m.tube([(-3.7,6.4,s*4),(3.7,6.4,s*4)],.28,c,8); m.tube([(-3.7,1.6,s*4),(3.7,1.6,s*4)],.28,c,8); [m.lathe([(0,0),(1.15,0),(1.15,.25),(0,.25)],ST2,14,(x,3.9,s*4.95-(0 if s>0 else .25)),'z') for x in(-2.2,2.2)]
    for i in range(3): x=-2.8+2.8*i; insul(m,x,8,-.6,6,.8); m.lathe([(.2,0),(.2,.9),(.34,.9),(.34,1.1),(0,1.1)],'#cfd6da',8,(x,11.1,-.6)); insul(m,x,8,2,3,.45)
    m.lathe([(0,-3.3),(1.0,-3.2),(1.15,-2.9),(1.15,2.9),(1.0,3.2),(0,3.3)],c,16,(0,10.2,-2.7),'x'); [m.b(x,8,-2.7,.4,1.4,1.4,ST2,'M',.04) for x in(-2,2)]; m.b(5.3,.7,.3,2,5.4,3.2,'#dfe2dd','R',.1); m.b(5.3,1.2,1.94,1.6,4.4,.1,'#cfd4d0','R',.02); m.b(6,3.2,2.04,.14,.8,.14,ST2,'M',0); m.ext([(0,.7),(-.62,-.5),(.62,-.5)],.08,'#f0c020','z',0,(5.3,4.6,2.02)); m.b(-5,.7,.6,1.6,3.4,3.4,shade(c,.9),'R',.1); [m.b(s*3.6,.6,s2*2.4,1,.5,.9,ST2,'M',.04) for s in(-1,1) for s2 in(-1,1)]
    m.b(0,.64,0,14,.06,10,'#5d5a52','E',0) if 0 else None; return m.out(4,.6,wear=.05,streak=.12)
def firewall(): m=K(); m.L=3; m.b(0,-.5,0,18,9.2,1.2,CON,'C',.08); m.b(0,8.6,0,18.6,.5,1.9,CON2,'C',.1); [m.b(x,-.5,0,1.4,9.1,1.9,CON2,'C',.1) for x in(-8.4,0,8.4)]; m.L=0; m.b(-4.2,3.4,.7,2,2,.1,'#e9e4d6','R',0); m.ext([(0,.7),(-.65,-.5),(.65,-.5)],.08,'#f0c020','z',0,(-4.2,4.3,.8)); m.b(4.2,2.4,.9,2.2,3,.7,'#b5362b','R',.08); return m.out(4,.6,streak=.2)
def portal():
    """steel gantry over the yard: legs at x +-23, 24 high, strings of insulators, bus bars"""
    m=K(); [m.lattice((s*23,.6,0),(s*23,24,0),2.0,1.2,6,.24,'#a3adb4') for s in(-1,1)]; [m.b(s*23,-.6,0,3.4,1.3,3.4,CON2,'C',.1) for s in(-1,1)]; m.lattice((-24.4,23,0),(24.4,23,0),1.6,1.6,14,.22,'#a3adb4',(0,1,0)); [m.lattice((s*23,24,0),(s*23,30,0),1.0,.2,3,.16,'#a3adb4') for s in(-1,1)]
    for x in(-12,-9,-6,6,9,12): m.lathe([p for i in range(7) for p in((.14,-i*.5),(.5,-i*.5-.12),(.14,-i*.5-.42))]+[(0,-3.6)],'#8c3f28',8,(x,22,0),'y','R',80); m.lathe([(0,-.2),(.2,-.2),(.2,.2),(0,.2)],'#cfd6da',6,(x,18.2,0),'z')
    return m.out(3,.3,wear=.04,dirt=.05)
def breaker(): m=K(); m.b(0,-.3,0,3.2,.8,3.2,CON2,'C',.08); [m.b(a*.9,.5,b*.9,.3,2.2,.3,ST,'M',0) for a in(-1,1) for b in(-1,1)]; m.b(0,2.6,0,2.6,.4,2.6,ST,'M',.05); m.b(1.2,.9,1.3,1.2,1.7,.8,'#cfd4d0','R',.05); insul(m,0,3,0,6,.75); m.lathe([(0,-1.6),(.5,-1.5),(.5,1.5),(0,1.6)],'#cfd6da',12,(0,6.6,0),'x'); insul(m,-1.2,7,0,2,.4); insul(m,1.2,7,0,2,.4); return m.out(3,.5,wear=.04)
def wires():
    """all cables of the switchyard and power lines in map coordinates"""
    m=K(ground=False,ao=False); 
    def cab(a,b,sag,r=.1,n=10): t=np.linspace(0,1,n); P=[tuple(A(*a)*(1-q)+A(*b)*q-A(0,4*sag*q*(1-q),0)) for q in t]; m.tube(P,r,'#2c3034',5,cap=False)
    for k,dx in enumerate((-12,-9,-6)): 
        for z0 in(38.6,90): pass
    for i,dx in enumerate((-12,-9,-6,6,9,12)):
        cab((56+dx,18.2,38.6),(56+dx,18.2,90),1.6); tx=44 if dx<0 else 68; j=i%3
        cab((56+dx,17.2,50),(tx-2.8+2.8*j,12.1,49.4),.3,.08,5); cab((56+dx,17.4,78),(tx+2.8-2.8*j,12.1,78.6),.3,.08,5)
    for x in(32.8,79.6): cab((x-1.2,8.2,58),(x-1.2,8.2,70),.6,.09,6); cab((x+1.2,8.2,58),(x+1.2,8.2,70),.6,.09,6); cab((x,8.2,58),(56-12*(1 if x<50 else -1),17.6,60),.5,.08,6)
    # power lines: gantry -> pylons -> away over the hills. pylon arms: heights 45, 53 over the foot
    E1=(150,18.0,142,20); E2=(-98,.2,134,0); arm=lambda p,s,k:(lambda r,o:(p[0]+o*math.cos(r),p[1]+(44.4,51.4)[k],p[2]-o*math.sin(r)))(math.radians(p[3]),s*(11,8)[k])
    for s in(-1,1):
        for k in(0,1): cab((56+s*(9+3*k),22.6,90),arm(E1,s,k),5,.12,12); cab(arm(E1,s,k),(330+s*8,120+8*k,205+s*9),9,.13,12); cab((-34+s*3,34,-11) if 0 else (-45+s*3+k*2,17.6,68),arm(E2,s,k),4,.12,10); cab(arm(E2,s,k),(-330+s*7,112+8*k,215+s*9),12,.13,14)
    for i in range(4): x=-49+i*2.6; insul(m,x,17,68,3,.42)
    return m.out(2,0,wear=0,dirt=0)
def pylon():
    """slim lattice pylon, foot 13, 62 high"""
    m=K(); c='#a9b3b9'; m.lattice((0,.4,0),(0,34,0),13,4,6,.55,c); m.lattice((0,34,0),(0,58,0),4,1.6,6,.4,c); m.lattice((0,58,0),(0,63,0),1.6,.1,2,.2,c); [m.b(a*6.5,-1,b*6.5,2.6,2,2.6,CON2,'C',.15) for a in(-1,1) for b in(-1,1)]
    for y,L_ in((47,11),(54,8)):
        for s in(-1,1): [m.bar((0,y,q),(s*L_,y+.4,0),.26,c,'M') for q in(-1.1,1.1)]; m.bar((0,y+3.2,0),(s*L_,y+.6,0),.24,c,'M'); [m.bar((s*L_*f,y+.1,-1.1*(1-f)),(s*L_*f,y+3.2-2.7*f,0),.16,c,'M') for f in(.35,.7)]; m.lathe([p for i in range(5) for p in((.12,-i*.46),(.44,-i*.46-.12),(.12,-i*.46-.4))]+[(0,-2.5)],'#8c3f28',8,(s*L_,y+.3,0),'y','R',80)
    m.b(0,5,5.7,2.2,1.6,.12,'#f0c020','R',0); [m.bar((5.6-i*.12,2+i*1.1,5.6-i*.12),(5.0-i*.12,2+i*1.1,5.6-i*.12),.12,ST2,'M') for i in range(20)]; return m.out(4,.3,wear=.05)
def trussbridge():
    """48 long along x, 12 wide, deck top 0, timber deck, steel trusses 5 high, stone ends"""
    m=K(ground=False); c='#4f7a68'
    for i in range(48): m.b(-23.5+i,-.45,0,.92,.45,11.4,shade('#b08a5c',.86+.28*(((i*7)%5)/5)),'W',0)
    for z in(-4,0,4): m.b(0,-1.7,z,48,1.2,.6,ST2,'M',.05)
    for s in(-1,1):
        z=s*5.75; m.b(0,-.9,z,47,.9,.6,c,'R',.08); m.b(0,4.2,z,35,.6,.6,c,'R',.08); N=[-23.4+5.85*i for i in range(9)]
        for i,x in enumerate(N[1:-1]): m.b(x,0,z,.42,4.2,.42,c,'R',.04)
        for i in range(8): a,b=N[i],N[i+1]; up=i%2==0; m.bar((a,.0 if up else 4.3,z),(b,4.3 if up else 0,z),.4,c,'R')
        [m.b(0,y,z-s*.35,46,.22,.16,'#d8c9a4','W',0) for y in(1.5,3.0)]
    for s in(-1,1): m.b(s*22.4,-6.5,0,3.4,5,13.4,'#948e82','K',.15); [m.b(s*22.4+.0,-1.8,q*6.4,3.8,3.2+1.6,1.4,'#a39d90','K',.15) for q in(-1,1)]; [m.b(s*22.4,3,q*6.4,4.2,.6,1.9,'#b8b3a7','C',.1) for q in(-1,1)]
    return m.out(5,.55,wear=.06,dirt=0)
def rakegantry():
    m=K(); [m.b(a*4.4,.2,b*6,.9,12.6,.9,YE,'R',.08) for a in(-1,1) for b in(-1,1)]; [m.b(a*4.4,-.0,0,1.3,1.0,14,YE,'R',.1) for a in(-1,1)]; [m.b(a*4.4,12.4,0,1,1.4,14.4,YE,'R',.1) for a in(-1,1)]; [m.b(0,12.4,b*6,9.4,1.4,1,YE,'R',.1) for b in(-1,1)]; [m.bar((a*4.4,8.6,b*6),(a*4.4,12.4,b*2.6),.4,YE) for a in(-1,1) for b in(-1,1)]; [wheel(m,a*4.4,.55,b*5.2,.55,.5,'x') for a in(-1,1) for b in(-1,1)]
    m.b(0,13.8,-1,6.4,.4,8,ST2,'M',.05); m.b(0,14.2,-1.6,4.4,2.6,4.4,'#dfe2dd','R',.12); m.b(0,14.6,.62,3.4,1.5,.1,'#3f5a6c','R',0); m.lathe([(0,-1.8),(.8,-1.8),(.8,1.8),(0,1.8)],ST,14,(0,14.9,2.3),'x','M'); m.rail((-3.1,-4.9),(3.1,-4.9),14.2,2.6,YE,3); m.b(5.2,5,4.4,2.2,4,2.6,'#dfe2dd','R',.1); m.b(5.2,6.6,5.74,1.8,1.9,.1,'#3f5a6c','R',0); m.b(6.34,6.6,4.4,.1,1.9,2,'#3f5a6c','R',0)
    for x in(-1.6,1.6): m.cylm((x,14,-7.4),(x,3,-8.2),.08,'#2c2f33',5)
    m.b(0,13.2,-7.6,4,.9,2.6,YE,'R',.08); m.b(0,1.6,-8.2,5,1.6,.9,'#8a5a3c','X',.08); [m.b(-2.2+i*.55,.2,-8.2,.2,1.7,.9,'#8a5a3c','X',0) for i in range(9)]; return m.out(4,.5,wear=.05)
def cab(m,x,c,zw=7.6,win='#33485a'):
    """lorry cab 6.4 long with its front at x+3.2"""
    m.ext([(x-3.2,2.2),(x+3.2,2.2),(x+3.3,5.2),(x+2.6,9.0),(x+1.9,9.5),(x-3.2,9.5)],zw,c,'z',.25); m.ext([(x+3.32,5.7),(x+2.72,8.7),(x+2.62,8.7),(x+3.2,5.7)],zw-1.1,win,'z',0); m.b(x+3.3,2.9,0,.16,2.2,zw-1.6,'#23272b','R',0); [m.b(x+3.42,3.1+i*.5,0,.1,.18,zw-2,'#9aa5ad','M',0) for i in range(4)]; m.b(x+3.3,1.5,0,.7,1.1,zw+.2,'#3a4046','R',.12)
    for s in(-1,1): m.b(x+.3,5.7,s*(zw/2+.02),2.9,2.6,.1,win,'R',0); m.b(x+.3,2.6,s*(zw/2+.03),3.6,6.2,.08,shade(c,.93),'R',0); m.b(x+.3,5.7,s*(zw/2+.07),2.9,2.6,.06,win,'R',0); m.b(x-.9,4.8,s*(zw/2+.12),.8,.2,.12,'#23272b','R',0); m.b(x+3.45,2.0,s*(zw/2-1.1),.2,.7,1.4,'#fff2cf','G',.03); m.b(x+2.6,6,s*(zw/2+.8),.3,1.9,.9,'#23272b','R',.06); m.bar((x+2.4,7.6,s*zw/2),(x+2.6,7.7,s*(zw/2+.7)),.14,'#23272b'); m.b(x+.4,1.2,s*(zw/2-.1),2.2,.9,.5,'#3a4046','Q',.05)
def cranetruck():
    """lorry crane 26 x 7.6: cab at +x, crane folded out over the load"""
    m=K(); m.b(0,1.9,0,25.4,.9,3,ST2,'M',.06); cab(m,9.4,'#d9772d'); [wheel(m,x,1.65,s*3.0,1.65,1.2) for x in(9.6,-4.4,-8.4) for s in(-1,1)]; m.b(-4.2,2.8,0,17.4,.6,7.4,'#8a6a48','W',.05); [m.b(-4.2,3.4,s*3.6,17.4,1.5,.25,'#d9772d','R',.04) for s in(-1,1)]; m.b(-12.8,3.4,0,.25,1.5,7.4,'#d9772d','R',.04)
    m.b(4.2,2.8,0,2.6,3.2,5,YE,'R',.15); m.lathe([(0,0),(1.2,0),(1.2,1),(.9,1.2),(.9,2.2),(0,2.2)],YE,16,(4.2,6,0)); m.bar((4.2,8.2,0),(1.2,15.2,1.6),1.1,YE); m.bar((1.2,15.2,1.6),(-10.4,12.2,6.2),.9,YE); m.bar((-10.4,12.2,6.2),(-16,10.9,8.4),.6,'#d5d9d6'); m.bar((3.9,9.6,0),(2.2,12.6,1.0),.5,ST); m.lathe([(0,-.8),(.9,-.8),(.9,.8),(0,.8)],ST2,12,(1.2,15.2,1.6),'z'); m.cylm((-15.8,10.9,8.3),(-15.8,7.2,8.3),.08,'#2c2f33',5); m.b(-15.8,6.2,8.3,.7,1,.5,'#b5362b','R',.08)
    [m.b(4.2,.2,s*4.6,1.6,.4,1.6,ST2,'M',.05) or m.b(4.2,.5,s*4.6,.6,3,.6,YE,'R',.05) for s in(-1,1)]; m.b(4.2,3,0,.8,.7,10,YE,'R',.05)
    for i in range(5): m.lathe([(0,-5),(.55,-5),(.55,5),(0,5)],shade('#7f8b92',.9+.05*i),10,(-5.5,3.9,-2.4+i*1.15),'x','M')
    m.b(8.6,9.5,0,2.2,.5,4,'#ffb43c','G',.1); return m.out(4,.55,wear=.05,dirt=.2)
def gatepart(): m=K(); m.b(0,0,0,10,.5,2.4,'#8a6a48','W',.05); m.b(0,.6,0,9.4,4.4,.7,'#33617f','R',.08); [m.b(0,.8+i*1.0,.6,9.4,.4,.6,'#28506a','R',.04) for i in range(5)]; [m.b(x,.6,.55,.4,4.4,.5,'#28506a','R',.04) for x in(-4.5,-1.5,1.5,4.5)]; m.b(0,.6,-.5,9.6,4.5,.3,'#7f8b92','M',.02); [m.bar((x,.5,-1),(x,3.6,-.6),.35,'#8a6a48','W') for x in(-3.4,3.4)]; [m.b(x,5.0,0,.7,.7,.3,YE,'R',.04) for x in(-3,3)]; return m.out(3,.5,wear=.06,streak=.2)
def coach():
    """tour coach 23.4 x 8.4 x 9.1, front +x"""
    m=K(); W_='#eef0ea'; c='#2f7d8c'; m.L=5; m.ext([(-11.6,1.5),(11.2,1.5),(11.65,3.4),(11.3,8.0),(10.7,8.9),(-11.3,8.9),(-11.65,8.2)],8.2,W_,'z',.35); m.L=0; m.b(0,1.4,0,23,.8,8.3,'#3a4046','R',.08); 
    for s in(-1,1):
        m.b(-.4,4.6,s*4.12,21.4,2.9,.1,'#2c3b48','R',0); [m.b(-11+3.05*i,4.6,s*4.18,.16,2.9,.08,'#1b242c','R',0) for i in range(8)]; m.ext([(-11.5,2.4),(4,2.4),(9.4,4.3),(-11.5,4.3)],.1,c,'z',0,(0,0,s*4.12)); m.ext([(5.4,2.4),(7,2.4),(11.2,4.0),(10.6,4.3)],.1,'#e2aa2b','z',0,(0,0,s*4.13)); [m.b(-6.6+i*3.6,2.1,s*4.2,3.4,1.9,.05,shade(c,.93),'R',0) for i in range(3)]
        [wheel(m,x,1.65,s*3.5,1.6,1.1) for x in(7,-6.4)]; [m.lathe([(1.75,-.1),(2.0,-.1),(2.0,.1),(1.75,.1)],'#23272b',18,(x,1.65,s*4.1),'z') for x in(7,-6.4)]; m.b(11.5,2.3,s*3,.3,.8,1.6,'#fff2cf','G',.05); m.b(-11.62,2.6,s*3.3,.16,1.6,.8,'#c2352d','G',.03); m.bar((11.2,8.2,s*3.6),(12.2,7.6,s*4.4),.16,'#23272b'); m.b(12.2,5.9,s*4.4,.4,1.9,.8,'#23272b','R',.06)
    m.b(8.6,1.6,4.16,2.6,6.4,.12,'#2c3b48','R',0); m.b(8.6,1.6,4.22,.12,6.4,.1,W_,'R',0); m.ext([(11.75,4.2),(11.42,8.1),(11.3,8.1),(11.6,4.2)],7.4,'#2c3b48','z',0); m.b(-11.7,4.8,0,.12,2.7,6.4,'#2c3b48','R',0); m.b(-2,8.9,0,9,.5,5.4,'#d5d9d6','R',.12); [m.b(-2,9.42,-1.8+i*.9,8,.05,.3,'#9aa5ad','M',0) for i in range(5)]; m.b(11.5,8.1,0,.3,.6,3.6,'#ffcf6a','G',.03); return m.out(4,.5,wear=.03,dirt=.2)
def boat():
    """work boat on a trailer, along x (18 long, 6 wide)"""
    m=K(); S_=[(-7,2.5,3.9,2.4),(-3,2.6,3.8,2.1),(2,2.5,4.0,2.0),(6,1.5,4.5,2.3),(8.6,.12,5.2,3.4)]; rg=[]
    for x,w,t,b in S_: rg.append([(x,t,-w),(x,(t+b)/2,-w*.93),(x,b,-w*.35),(x,b-.12,0),(x,b,w*.35),(x,(t+b)/2,w*.93),(x,t,w)])
    P=np.array(rg,float); m.sheet(P,H('#c4472f')*np.ones((5,7,1)),'R',True); P2=P.copy(); P2[:,:,1]=np.maximum(P2[:,:,1],2.9)+.0; Q_=P[:,[0,6]]; m.sheet(np.stack([Q_[:,0]-[0,.9,0],Q_[:,1]-[0,.9,0]],1),H('#d9d3c4')*np.ones((5,2,1)),'R',True)
    for s in(0,6): m.tube([tuple(p) for p in P[:,s]],.2,'#ece8dc',6)
    m.b(-7,2.4,0,.4,1.6,5,'#c4472f','R',.05); m.b(-1,3.0,0,4.4,3.6,3.4,'#ece8dc','R',.2); [m.b(-1,4.8,s*1.74,3.6,1.3,.08,'#33485a','R',0) for s in(-1,1)]; m.b(1.24,4.8,0,.08,1.3,2.8,'#33485a','R',0); m.b(-1,6.6,0,5,.3,4,'#c4472f','R',.08); m.cylm((-1,6.9,0),(-1,9.4,0),.1,ST,6); m.b(-7.8,2.2,0,1.2,2.6,1.4,'#23272b','R',.2); m.tube([(-7.6,2.2,0),(-7.9,.9,0)],.25,'#23272b',8)
    m.b(0,1.1,0,17,.4,.5,ST,'M',.05); m.b(-3,1.1,0,.6,.4,6.4,ST,'M',.05); [wheel(m,-3,1.0,s*3.2,1.0,.7) for s in(-1,1)]; [m.b(x,1.4,s*1.4,.5,.8,.5,ST,'M',.03) for x in(-5,3) for s in(-1,1)]; m.b(8.6,0,0,.4,1.2,.4,ST,'M',.03); return m.out(3,.5,wear=.05)
def pipeseg():
    """spare piece of penstock, 14 long along z, 8 wide inside, walk through"""
    m=K(); m.L=4; m.lathe([(4.1,-7),(4.45,-7),(4.45,7),(4.1,7),(4.1,-7)],'#8f5b41',28,(0,3.9,0),'z','X'); m.L=0; [m.lathe([(4.45,-.35),(5.0,-.35),(5.0,.35),(4.45,.35)],'#7c4c36',28,(0,3.9,z),'z','X') for z in(-6.6,0,6.6)]; [m.b(s*3.4,-.6,z,2.4,2.4,1.6,WO3,'W',.08) for s in(-1,1) for z in(-4,4)]; [m.b(0,-.6,z,9.4,.9,1.8,WO2,'W',.08) for z in(-4,4)]; return m.out(5,.55,wear=.12,streak=.15)
def stoplogs(): m=K(); [m.b(0,.0+i*1.0,(i%2)*.3-.15,9,.92,4.6-.2*(i%2),('#c98a2d','#b97f2a','#d09434','#c08428')[i],'R',.06) for i in range(4)]; [m.b(x,.2+i,z,.7,.5,.2,ST2,'M',0) for i in range(4) for x in(-3,3) for z in(2.4,)]; [m.b(x,-.3,0,.8,.4,5.4,WO3,'W',.05) for x in(-3,3)]; return m.out(3,.55,wear=.1,streak=.2)
def drum(): m=K(); m.lathe([(0,.12),(1.0,.12),(1.1,0),(1.1,1.0),(1.18,1.08),(1.1,1.16),(1.1,2.1),(1.18,2.18),(1.1,2.26),(1.1,3.2),(1.0,3.2),(1.0,2.5),(0,2.4)],'#7a4a34',16,zone='X'); [m.lathe([(0,0),(.2,0),(.2,.05),(0,.05)],'#2a1c14',8,(1.1*math.cos(a),.6,1.1*math.sin(a)),'y') for a in()]; r=np.random.default_rng(2); [m.box(r.uniform(-.4,.4),2.5,r.uniform(-.4,.4),.3,1.4,.3,WO3,0,Rx(r.uniform(-25,25))@Rz(r.uniform(-25,25)),'W') for _ in range(5)]; return m.out(2,.6)
def runner():
    """old Francis wheel as a monument, 7 wide, on a stone plinth"""
    m=K(); m.lathe([(0,-.4),(3.9,-.4),(3.9,.7),(3.6,1.0),(0,1.0)],'#a39d90',24,zone='C'); m.lathe([(2.5,1.0),(3.3,1.0),(3.3,1.8),(2.9,2.0),(2.6,2.0)],'#9a7a45',28,zone='M'); m.lathe([(0,6.0),(1.5,6.0),(3.1,5.4),(3.35,5.0),(3.35,4.6),(2.0,4.9),(.9,5.2),(.7,3.2),(0,2.6)],'#a8854b',28,zone='M')
    for i in range(13):
        a=i*2*math.pi/13; P=[]
        for t in np.linspace(0,1,5): b=a+.75*t; P.append([(r_*math.cos(b+.12*q),2.0+3.0*(1-t)*1.0+.0,r_*math.sin(b+.12*q)) for q,r_ in((0,1.6+1.1*t),(1,2.4+.75*t),(2,3.25-.05*t))])
        m.sheet(np.array(P),H('#b89558')*np.ones((5,3,1)),'M',True)
    m.ext([(-1.3,0),(1.3,0),(1.1,.9),(-1.1,.9)],.2,'#46515c','z',.04,(0,.2,4.0),T=None); return m.out(3,.6,wear=.08)
def telescope(): m=K(); m.lathe([(0,0),(.8,0),(.8,.2),(.3,.35),(.22,3.0),(.4,3.2),(0,3.3)],ST2,12); m.b(0,3.2,0,1.0,.9,1.5,'#3f7a94','R',.15); [m.lathe([(0,0),(.26,0),(.32,1.2),(0,1.2)],'#33485a',10,(s*.3,3.7,.5),'z') for s in(-1,1)]; [m.lathe([(0,-.4),(.16,-.4),(.2,0),(0,0)],'#23272b',8,(s*.3,3.7,-.7),'z') for s in(-1,1)]; m.b(0,2.0,.5,.6,.7,.4,YE,'R',.05); return m.out(2,.5)
def infoboard(): m=K(); [m.b(s*2.2,0,0,.4,5.4,.4,WO3,'W',.05) for s in(-1,1)]; m.b(0,2.2,.1,4.6,2.9,.2,'#ece8dc','R',.03); m.b(0,2.5,.24,4.0,1.5,.06,'#5b8a9e','R',0); m.ext([(-2,2.5),(-.7,3.5),(0,2.9),(1.0,3.8),(2,2.5)],.05,'#6d8f5a','z',0,(0,0,.3)); [m.b(-.6,4.3+i*.26,.24,2.6-.5*i,.12,.06,'#59656d','R',0) for i in range(2)]; [m.ext([(s*.0,5.9),(s*3,4.9),(s*3,5.1),(0,6.15)],1.4,WO,'z',.03,zone='W') for s in(-1,1)]; return m.out(2,.5)
def bench(): m=K(); [m.b(s*2,0,0,.5,1.5,1.5,CON2,'C',.06) for s in(-1,1)]; [m.b(0,1.5,-.6+i*.52,5.6,.22,.46,shade(WO,.95+.05*(i%2)),'W',0) for i in range(3)]; [m.box(0,2.3+i*.65,-1.0-.1*i,5.6,.5,.2,shade(WO,1-.05*i),0,Rx(-10),'W') for i in range(2)]; [m.box(s*2,1.5,-.95,.24,2.2,.24,ST2,0,Rx(-10),'M') for s in(-1,1)]; return m.out(2,.5)
def picnic(): m=K(); [m.b(0,2.5,-1.0+i*.68,6,.25,.62,shade(WO,.92+.06*(i%3)),'W',0) for i in range(4)]; [m.b(0,1.45,s*2.3+q*.28,6,.22,.54,shade(WO,.95),'W',0) for s in(-1,1) for q in(-1,1)]; [m.bar((x,0,s*2.1),(x,2.5,s*.7),.36,WO3,'W') for x in(-2.1,2.1) for s in(-1,1)]; [m.b(x,1.2,0,.3,.36,5.4,WO3,'W',0) for x in(-2.1,2.1)]; return m.out(2,.55)
def camp():
    """fire place: ring of stones, burnt logs, seats of logs, pan"""
    m=K(); r=np.random.default_rng(3)
    for i in range(11): a=i*2*math.pi/11; q=r.uniform(.8,1.15); m.rock(1.75*math.cos(a),-.12,1.75*math.sin(a),1.05*q,.75*q,.8*q,shade('#8a857b',r.uniform(.8,1.05)),i,1,zone='K')
    m.lathe([(0,.10),(1.5,.06),(1.6,0)],'#2b2724',16,zone='E'); [m.cylm((1.05*math.cos(a),.2,1.05*math.sin(a)),(-.35*math.cos(a),.95,-.35*math.sin(a)),.22,shade('#4a3626',.7+.3*(i%2)),7,'W') for i,a in enumerate(np.arange(5)*1.256)]
    for a,l in((.3,5),(2.3,4.4),(4.2,5)): x,z=4.6*math.cos(a),4.6*math.sin(a); u=A(-math.sin(a),0,math.cos(a)); p=A(x,.75,z); m.cylm(p-u*l/2,p+u*l/2,.78,'#7d5b3c',10,'W'); [m.lathe([(0,0),(.7,0),(.7,.06),(0,.06)],'#d2aa74',10,p+s*u*(l/2),'y','W',40,np.stack([np.cross(u*s,A(0,1,0)) ,u*s,A(0,1,0)],1)) for s in(-1,1)]
    m.lathe([(0,0),(.5,0),(.62,.7),(.55,.7),(.45,.1),(0,.1)],'#3a4046',12,(2.7,.1,2.6)); return m.out(2.5,.6)
def tent():
    """8 wide, 9 deep, 4.6 high, open to +z"""
    m=K(); c,c2='#c9803a','#dba35e'
    for s in(-1,1): P=np.array([[(s*(.02+(3.9-.0)*t+.25*math.sin(t*3.1)*(1)),4.7*(1-t)**.92+.05,z+(.35 if z>0 else -.35)*t) for t in np.linspace(0,1,6)] for z in(-4.2,0,4.2)]); m.sheet(P,H(c)*np.ones((3,6,1)),'F',True); m.tube([(0,4.75,s*4.2),(s*.0,4.75,s*4.2)],.1,ST) if 0 else None
    m.ext([(-3.8,.05),(3.8,.05),(0,4.65)],.08,c2,'z',0,(0,0,-4.2),zone='F'); [m.ext([(s*3.8,.05),(s*1.7,.05),(s*.2,4.5),(0,4.65)],.08,c2,'z',0,(0,0,4.25),zone='F') for s in(-1,1)]; m.b(0,0,0,7.4,.12,8.2,'#5d5148','F',0); m.b(-1.4,.1,-.4,2.2,.5,6.4,'#3f6f8a','F',.2); m.b(-1.4,.5,-3,1.8,.5,1.2,'#dfe2dd','F',.2); m.lathe([(0,0),(.4,0),(.4,.9),(.2,1.0),(0,1)],'#4d8298',10,(1.6,.1,2)); [m.tube([(s*4.1,.1,z),(s*5.1,0,z*1.12)],.04,'#e9e4d6',4) for s in(-1,1) for z in(-4,4)]; return m.out(3,.5)
def canoe():
    m=K(); P=[]
    for t in np.linspace(-1,1,13): w=1.5*(1-abs(t)**2.6); h=1.35+.75*abs(t)**3; P.append([(-w,h,t*6),(-w*.95,h*.45,t*6),(-w*.45,.1+.5*abs(t)**6,t*6),(0,.05+.6*abs(t)**6,t*6),(w*.45,.1+.5*abs(t)**6,t*6),(w*.95,h*.45,t*6),(w,h,t*6)])
    P=np.array(P); m.sheet(P,H('#2f7d62')*np.ones((13,7,1)),'R',True); [m.tube([tuple(p) for p in P[:,i]],.09,WO,5,'W') for i in(0,6)]; [m.b(0,1.0,z,2.5,.14,.8,WO,'W',0) for z in(-2.6,2.4)]; m.bar((-.6,1.4,-3.4),(.5,1.5,2.4),.12,WO,'W'); m.b(.55,1.42,3,.5,.08,1.4,WO,'W',0); return m.out(2,.5)
def logpile():
    """14 long along z, 6 wide, 5.4 high"""
    m=K(); r=np.random.default_rng(5); y=.95; n=4
    for row,k in enumerate((4,3,2)):
        for i in range(k): x=(i-(k-1)/2)*1.72; R_=r.uniform(.78,.9); c=shade('#7a5a3e',r.uniform(.85,1.15)); o=r.uniform(-.4,.4); m.lathe([(R_,-6.8+o),(R_*.93,6.8+o)],c,10,(x,.9+row*1.5,0),'z','W'); [m.lathe([(0,0),(R_*(1 if s<0 else .93),0)],shade('#d8b27c',r.uniform(.9,1.05)),10,(x,.9+row*1.5,s*6.8+o),'z','W') for s in(-1,1)]
    [m.b(s*3.4,-.8,z,.4,4.4,.4,WO3,'W',0) for s in(-1,1) for z in(-4,4)]; return m.out(3,.6,wear=.1)
def lookout():
    """platform 10 x 10 at 9, railing on three sides, shingle roof, ladder side = -z"""
    m=K(); [m.b(a*4.2,-1,b*4.2,.8,17.6,.8,WO3,'W',.08) for a in(-1,1) for b in(-1,1)]; [m.b(-4.5+i,8.6,0,.94,.4,10,shade(WO,.88+.2*((i*3)%4)/4),'W',0) for i in range(10)]; [m.b(0,8.0,s*4.2,10.4,.6,.6,WO2,'W',.06) for s in(-1,1)]
    for a,b,c,d in((-4.8,4.8,4.8,4.8),(-4.8,-4.8,-4.8,4.8),(4.8,-4.8,4.8,4.8)):
        [m.bar((a,9+y,b),(c,9+y,d),.36,WO2,'W') for y in(1.5,3)]; [m.bar((a+(c-a)*t,9,b+(d-b)*t),(a+(c-a)*t,12,b+(d-b)*t),.2,WO,'W') for t in np.linspace(0,1,9)]
    for s in(-1,1): [m.bar((s*4.2,.6,-3.8*k),(s*4.2,7.8,3.8*k),.36,WO2,'W') for k in(-1,1)]; m.ext([(s*6.4,15.4),(s*6.4,15.9),(0,19.2),(0,18.6)],12.4,'#7d6a55','x',.04,zone='H'); [m.ext([(s*6.4,15.95),(s*6.4,16.15),(0,19.45),(0,19.2)],.3,'#6b5a48','x',0,(-6+i*1.5,0,0),zone='H') for i in range(9)]
    m.b(-2.5,9,2.9,4.4,1.5,1.2,WO,'W',.05); return m.out(4,.5,wear=.07)
if __name__=='__main__':
    F=dict(Lookout=lookout,Generator2=generator,Penstock=penstock,RoofUnit=roofunit,Skylight=skylight,Transformer2=transformer,FireWall=firewall,Portal=portal,Breaker=breaker,SoftWires=wires,Pylon2=pylon,TrussBridge=trussbridge,RakeGantry=rakegantry,CraneTruck=cranetruck,GatePart=gatepart,Coach=coach,Boat=boat,PipeSeg=pipeseg,StopLogs=stoplogs,Drum=drum,Runner=runner,Telescope=telescope,Infoboard=infoboard,Bench=bench,PicnicTable=picnic,Camp=camp,Tent=tent,Canoe=canoe,LogPile=logpile)
    want=[a for a in sys.argv[1:]] or list(F); save('hydro_dam',{(n if n.startswith('Soft') else 'Hy'+n):F[n]() for n in want})
