"""Small things of the yard: mail dock, station things, workers' things, gardens, vehicles of the crane yard."""
from kr import *
BR='#a4604a'; ST='#cfc4ae'; CRE='#e9dfc6'; GRN='#3b5a50'; DK='#33393e'; WD='#8a6340'; ye='#d9a92e'
def bx(s,x,y,z,w,h,d,c,zone='W',b=.1,r=0,hull=None): s.box(x,y,z,w,h,d,c,b,Ry(r),zone); hull and s.hp(x,y,z,w,h,d,r,hull); return s
def tyre(s,x,z,r,w,y=None,hub='#c9ced0'): y=r if y is None else y; g=1 if z>0 else -1; p=[(r*.55,w/2),(r*.9,w/2),(r,w/2-.2),(r,-w/2+.2),(r*.9,-w/2)]; p=[(a,b*g) for a,b in p]; p=p[::-1] if g>0 else p; s.lathe(p,'#23252a',12,(x,y,z),'z',zone='F'); q=[(0,w/2-.1),(r*.55,w/2)]; s.lathe([(a,b*g) for a,b in q] if g<0 else [(a,b*g) for a,b in q[::-1]],hub,10,(x,y,z),'z',zone='M')
def maildock():
    """loading dock 34 x 12, floor 3, roof on posts; ramp at -x"""
    s=B(); s.floor(-17,-6,17,6,3,'#a59d8d','C',4,cell=(4,3),noise=.06); [s.face((-17,-1,g*6),(1,0,0),(0,1,0),34,4,BR,'B',4,n=(0,0,g),dirt=.3,noise=.1) for g in(-1,1)]; [s.b(0,2.6,g*6,34.2,.5,.5,'#8f897b','C') for g in(-1,1)]; s.face((17,-1,-6),(0,0,1),(0,1,0),12,4,BR,'B',4,n=(1,0,0),dirt=.3); [s.b(x,1.0,6.3,.8,1.6,.5,'#23252a','F') for x in range(-14,16,4)]
    s.hp(0,-1,0,34,4,12,c='concrete'); s.quad([(-28,0,-3.2),(-28,0,3.2),(-17,3,3.2),(-17,3,-3.2)],'#a59d8d','C',n=(-.3,1,0)); [s.quad([(-28,-.6,g*3.2),(-17,-1,g*3.2),(-17,3,g*3.2),(-28,0,g*3.2)],BR,'B',n=(0,0,g)) for g in(-1,1)]; s.face((-17,-1,-6),(0,0,1),(0,1,0),12,4,BR,'B',4,n=(-1,0,0),dirt=.3); s.P.append(K.ramp(-22.5,0,6.4,11,3,'path',0,-90))
    for x in(-15.6,-5.2,5.2,15.6):
        for z in(-5,): s.b(x,3,z,.7,9.6,.7,GRN,'M',skip='bt'); s.hp(x,3,z,.7,9.6,.7,c='dark')
        s.b(x,12.2,.6,.5,.7,13,GRN,'M'); s.beam4((x,9.4,-4.9),(x,12.4,-.6),.35,.4,GRN,'M'); s.beam4((x,9.4,-5.1),(x,12.4,-7.6+2),.35,.4,GRN,'M')
    a=A(-17.6,12.7,-6.4); s.face(a,(1,0,0),A(0,1.3,14)/math.hypot(1.3,14),35.2,math.hypot(1.3,14),'#7f9a92','Y',6,n=(0,1,-.1),noise=.09); s.face(a+[0,-.18,0],(1,0,0),A(0,1.3,14)/math.hypot(1.3,14),35.2,math.hypot(1.3,14),'#c9bfa8','W',12,n=(0,-1,.1)); s.b(0,13.4,7.6,35.6,1.2,.25,CRE,'W'); s.b(0,12.2,-6.4,35.6,.7,.25,CRE,'W'); [s.beam4((g*17.7,12.6,-6.4),(g*17.7,13.9,7.6),.25,.8,CRE,'W') for g in(-1,1)]; s.hp(0,12.8,.6,35,1.1,14,c='roof')
    s.wall(4,-5.6,180,22,8.4,.4,[],'#8b7355','W',y=3,dirt=.1,cell=(1.4,8.4),top=False,ends=True); [s.b(x,11.4,0,3,.2,.7,'#fff0cc','G') for x in(-9,9)]; return s
def cage(full=True):
    s=B(); c='#8f9aa2'; [s.b(a*2,.4,b*1.4,.2,5.4,.2,c,'M',skip='b') for a in(-1,1) for b in(-1,1)]; s.b(0,.5,0,4.2,.3,3,c,'M'); [s.b(0,y,g*1.4,4,.14,.12,c,'M') for y in(2,3.6,5.6) for g in(-1,1)]; [s.b(g*2,y,0,.12,.14,2.8,c,'M') for y in(2,3.6,5.6) for g in(-1,1)]; [s.b(a*1.6,0,b*1.1,.3,.5,.5,'#23252a','F') for a in(-1,1) for b in(-1,1)]; r=rng(3)
    if full: [s.b(-1+i%2*2,.8+(i//2)*1.45,0,r.uniform(1.5,1.85),1.35,r.uniform(1.8,2.5),('#b98a57','#c79a66','#e0d8c4','#a87c4c','#5b7f9a','#b98a57')[i],'P',r=r.uniform(-6,6)) for i in range(6)]
    s.hp(0,0,0,4.2,5.9,3,c='metal'); return s
def handtruck():
    s=B(); s.b(0,1.9,0,8.4,.4,4.4,WD,'W'); [s.b(0,1.5,g*1.8,8,.4,.4,GRN,'M') for g in(-1,1)]; [tyre(s,a*2.8,b*2.1,1,.4,None,'#a8402c') for a in(-1,1) for b in(-1,1)]; s.rod([(4.2,1.8,0),(6.6,3.6,0)],.12,DK,5,'M'); [s.b(-4,2.3,g*1.7,.3,2.4,.3,WD,'W') for g in(-1,1)]; s.b(-4,4.4,0,.3,.4,4,WD,'W')
    for x,z,w,h,d,c,y in((-2.2,-.2,2.8,2.1,3.4,'#7a4a30',2.3),(1.0,-.6,2.6,1.7,2.4,'#5b6f7f',2.3),(1.2,1.4,2.2,1.4,1.2,'#8a3a30',2.3),(-2,-.2,2.2,1.4,2.8,'#c9a878',4.4)): s.box(x,y,z,w,h,d,c,.14,zone='F'); [s.b(x+q*w*.3,y-.02,z,.22,h+.06,d+.08,'#3a2a20','F') for q in(-1,1)]
    s.hp(0,.6,0,8.6,3.4,4.6,c='wood'); return s
def bench():
    s=B(); [s.b(0,1.7,-.2+i*.55,7,.18,.45,WD,'W') for i in range(4)]; [s.b(0,2.3+i*.6,-.65-i*.12,7,.42,.16,WD,'W') for i in range(3)]; 
    for x in(-2.8,2.8): s.beam4((x,0,1.4),(x,1.7,1.2),.3,.35,GRN,'M'); s.beam4((x,0,-1),(x,4.2,-1.1),.3,.35,GRN,'M'); s.b(x,1.5,.3,.3,.25,2.4,GRN,'M'); s.b(x,2.9,.6,.35,.25,2.2,GRN,'M')
    s.hp(0,0,.3,7,1.9,2.6,c='seat'); s.hp(0,1.9,-.9,7,2.3,.6,c='seat'); return s
def kiosk():
    s=B(); s.b(0,-.2,0,10,.5,7,'#8f897b','C'); s.wall(0,-2.9,180,9,9,.5,[],GRN,'W',y=.3,ci='#c9b48c',cell=(1.1,9),top=False); s.wall(0,2.9,0,9,9,.5,[(-3.6,3.6,3.4,7.4)],GRN,'W',y=.3,ci='#c9b48c',cell=(1.1,1.8),top=False); [s.wall(g*4.25,0,g*90,5.3,9,.5,[],GRN,'W',y=.3,ci='#c9b48c',cell=(1.1,9),top=False) for g in(-1,1)]; s.b(0,3.5,3.4,8,.3,1.9,WD,'W'); s.b(0,8,4.6,8.6,.25,3.4,'#b8402c','F',Rx(18)); [s.quad([(-4.2+i*1.2,8.03-.0,3.05),(-3.6+i*1.2,8.03,3.05),(-3.6+i*1.2,7.4,6.2),(-4.2+i*1.2,7.4,6.2)],'#f1ece0','F',two=True) for i in range(0)]
    s.hip(0,0,9.3,9,6.2,2.6,1.2,.3,'#565e6c','H',CRE,3); r=rng(5)
    for j in range(3): s.b(0,3.9+j*1.6,-2.3,7.6,.15,1,WD,'W'); [s.b(-3.3+i*.95,4.05+j*1.6,-2.2,.7,r.uniform(.7,1.2),.6,('#c9552f','#2f6f8f','#d9b03a','#3f7a5a','#8a4a6a','#e9e2d0')[r.integers(6)],'P') for i in range(8)]
    for i in range(5): s.b(-3+i*1.5,3.8,3.6,1.2,.35,1,('#c9552f','#e9e2d0','#2f6f8f','#d9b03a','#3f7a5a')[i],'P')
    s.hp(0,.3,0,9,3.1,6.2,c='wood'); s.hp(0,.3,0,9,9,6.2,c='wood'); s.b(0,8.4,3.3,6.4,1.1,.2,CRE,'W'); return s
def lever():
    s=B(); s.b(0,-.2,0,3.4,.6,1.6,'#5d4a38','W'); s.b(0,.4,0,.9,1.2,.8,DK,'M'); s.b(.7,1.4,0,.3,3.2,.35,'#c9ced0','M',Rz(-24)); s.b(-.9,.9,0,1.4,1,1,'#b8402c','M'); s.b(-.9,1.2,.52,.8,.4,.1,'#f1ece0','M'); s.hp(0,0,0,3.2,3,1.6,c='metal'); return s
def dwarf():
    s=B(); s.b(0,-.4,0,1.6,.8,1.6,'#8f897b','C',skip='b'); s.box(0,.4,0,1.3,2.3,1.1,'#23272b',.12,zone='M'); [s.lathe([(0,0),(.32,0)],c,10,(0,y,.58),'z',zone='G') for y,c in((.95,'#ff5a4a'),(1.95,'#5a5f50'))]; s.b(0,2.7,.5,1.5,.15,1.4,'#23272b','M'); s.hp(0,0,0,1.6,2.8,1.4,c='dark'); return s
def mast():
    """signal on a lattice mast, 17 high, arm towards +x"""
    s=B(); c='#cfd2cf'; s.b(0,-.6,0,2.8,1.4,2.8,'#8f897b','C',skip='b'); [s.b(a*.55,.8,b*.55,.22,16,.22,c,'M',skip='b') for a in(-1,1) for b in(-1,1)]
    for i in range(10): y=1+i*1.6; g=1 if i%2 else -1; [s.beam4((-.55*g,y,b*.55),(.55*g,y+1.5,b*.55),.12,.16,c,'M') for b in(-1,1)]; [s.beam4((a*.55,y,-.55*g),(a*.55,y+1.5,.55*g),.12,.16,c,'M') for a in(-1,1)]
    s.box(0,11.6,1.0,1.9,4.8,1.2,'#23272b',.15,zone='M'); s.b(0,11.2,.95,2.7,5.6,.2,'#1c1f22','M'); [s.lathe([(0,0),(.52,0)],q,12,(0,12.3+i*1.45,1.64),'z',zone='G') for i,q in enumerate(('#46e08a','#6a5a24','#5a2420'))]; [s.b(0,12.95+i*1.45,2.0,1.5,.14,1.0,'#1c1f22','M') for i in range(3)]; s.b(0,17,0,1.7,.3,1.7,c,'M'); s.b(0,10.4,-1,2.6,.2,2.4,'#7d868a','Q'); s.rod([(-1.2,10.6,-2.1),(-1.2,13,-2.1),(1.2,13,-2.1),(1.2,10.6,-2.1)],.1,ye,5,'M'); [s.b(0,1.4+i*1.0,-.75,1.2,.12,.12,ye,'M') for i in range(9)]; s.b(0,4,.8,1.7,2,.2,'#f1ece0','M'); s.hp(0,0,0,1.5,17,1.5,c='dark'); return s
def sleepers():
    s=B(); r=rng(6)
    for j in range(5):
        for i in range(5): c=sh('#6a5543',r.uniform(.8,1.15)); s.b(*((0,j*.95,-2.8+i*1.4) if j%2==0 else (-2.8+i*1.4,j*.95,0)),*((8.2,.85,1.15) if j%2==0 else (1.15,.85,8.2)),c,'W',r=r.uniform(-1.5,1.5))
    s.hp(0,0,0,8.2,4.7,8.2,c='wood'); return s
def rails():
    s=B(); [s.b(x,0,0,.8,.7,7,'#5d4a38','W',skip='b') for x in(-9,0,9)]
    for j in range(3): [s.b(((j*3+i)%3-1)*.7,.7+j*.72,-2.6+i*1.05+j*.4,27,.26,.75,('#7a5241','#6a4738','#8a5f4a')[(i+j)%3],'X') or s.b(((j*3+i)%3-1)*.7,.9+j*.72,-2.6+i*1.05+j*.4,27,.5,.3,('#6a4738','#7a5241','#6a4738')[(i+j)%3],'X') for i in range(5-j)]
    s.hp(0,0,-.5,27,1.5,5,c='metal'); s.hp(0,1.5,-.4,26.6,1.2,3,c='metal'); return s
def bunker():
    """coal and sand boxes of old sleepers: two bays, 24 x 11"""
    s=B(); c='#6a5543'
    for x in(-12,0,12): [s.b(x,j*1.05,-.4,1.0,1.0,11,sh(c,.9+.08*((j*3+int(x))%3)),'W') for j in range(5)]; s.hp(x,0,-.4,1,5.3,11,c='wood')
    [s.b(x,j*1.05,-5.6,11.2,1.0,.9,sh(c,.9+.08*((j*2+1)%3)),'W') for x in(-6,6) for j in range(5)]; [s.hp(x,0,-5.6,11.2,5.3,.9,c='wood') for x in(-6,6)]
    for x,cc,q in((-6,'#2b2b2d',4),(6,'#c9a566',5)):
        r=rng(q); n,m=9,7; u,v=np.meshgrid(np.linspace(0,1,n),np.linspace(0,1,m)); h=4.6*np.sin(np.pi*np.clip(u*.8+.1,0,1))**.5*(1-v)**1.1*(1+.1*np.sin(u*13+v*7)); h=np.where(v>.99,-.5,h); P=np.stack([x-5.4+10.8*u,h,-5.1+10.6*v],-1); C=H(cc)*(1+r.uniform(-.2,.25,h.shape)[...,None]); s.sheet(P,C,'K' if x<0 else 'D'); [s.hp(x,-.3,-4.2+i*2.6,10.6,(4,2.7,1.4)[i]+.3,2.6,c='gravel') for i in range(3)]
    return s
def watercrane():
    s=B(); c='#3b5a50'; s.lathe([(0,0),(1.6,0),(1.6,.6),(1.1,1),(.9,1.4),(.8,9),(1.1,9.3),(1.1,10.2),(.6,10.8),(0,11)],c,12,zone='M'); s.rod([(0,9.8,0),(6.4,9.8,0),(7,9.5,0),(7.2,8.8,0)],.5,c,8,'M'); s.lathe([(.62,0),(.5,.0),(.42,-3)][::-1],'#4a4038',8,(7.2,8.8,0),zone='F'); s.rod([(0,11,0),(3.4,11.4,0),(6.6,10.2,0)],.1,DK,5,'M'); s.lathe([(.2,-.1),(.95,-.1),(.95,.1),(.2,.1)],'#b8402c',12,(0,4,1.3),'z',zone='M'); s.cyl(0,4,.6,.15,.8,DK,6,'z',zone='M'); s.b(3,-.4,0,9,.5,4,'#8f897b','C',skip='b'); s.hp(0,0,0,2.2,11,2.2,c='dark'); return s
def bund():
    """low brick wall round the two tanks 46 x 34 with steps over it"""
    s=B(); w,d=50,34; h=1.5
    for x,z,L,r in((0,d/2,w,0),(0,-d/2,w,180),(w/2,0,d-1.4,90),(-w/2,0,d-1.4,-90)): s.wall(x,z,r,L,h+.6,1.4,[],BR,'B',y=-.6,dirt=.3,noise=.1,top=False,hull=False,ends=r in(0,180)); T=Ry(r); s.b(x,h,z,L+.5,.35,1.9,'#b5ab97','C',T); s.hp(x,-.6,z,L if r in(0,180) else 1.4,h+.95,1.4 if r in(0,180) else L,c='concrete')
    s.b(8,0,d/2+1.5,5,1.1,1.8,'#a59d8d','C',skip='b'); s.b(8,0,d/2-1.5,5,1.1,1.8,'#a59d8d','C',skip='b'); [s.hp(8,-.2,d/2+q,5,1.3,1.8,c='concrete') for q in(1.5,-1.5)]; s.b(w/2+1.5,0,2,1.8,1.1,5,'#a59d8d','C',skip='b'); s.b(w/2-1.5,0,2,1.8,1.1,5,'#a59d8d','C',skip='b'); [s.hp(w/2+q,-.2,2,1.8,1.3,5,c='concrete') for q in(1.5,-1.5)]; return s
def pump():
    s=B(); s.b(0,-.2,0,8,.8,4.4,'#8f897b','C',skip='b'); s.cyl(-2.6,2.2,0,1.2,3,'#3f78a0',12,'x',zone='M'); [s.lathe([(1.2,0),(1.34,0),(1.34,.15),(1.2,.15)],'#2f5f80',12,(-2.4+i*.5,2.2,0),'x',zone='M') for i in range(5)]; s.cyl(.4,2.2,0,.35,1,DK,8,'x',zone='M'); s.lathe([(0,0),(1.4,0),(1.6,.4),(1.6,1.4),(1.3,1.8),(0,1.8)],'#a8402c',14,(1.4,2.2,0),'x',zone='M'); s.rod([(2.3,2.2,0),(4.6,2.2,0),(5.4,2,0),(5.6,.2,0)],.42,ye,8,'M'); s.rod([(2.3,3.4,0),(2.3,5.2,0),(1.4,6,0),(-3,6,0)],.42,ye,8,'M'); s.b(-3.4,.6,-1.6,1,3.6,.8,'#8f9aa2','M'); s.lathe([(.15,0),(.8,0),(.8,.14),(.15,.14)],'#b8402c',10,(2.3,4.4,.5),'z',zone='M'); s.hp(0,0,0,8,4,4,c='metal'); return s
def stacker():
    """reach stacker, front to +x"""
    s=B(); c='#c8502c'; [tyre(s,x,g*4,2.5 if x>0 else 2.1,2 if x>0 else 1.5) for x in(5,-6.5) for g in(-1,1)]; s.prof([(-10,2.2),(8,2.2),(8,4.6),(3,5),(-4.4,5),(-5,7),(-10,7)],-2.9,2.9,c,'M',cc=[DK,DK,sh(c,1),c,c,c,sh(c,.95)]); s.b(-9.9,3.2,0,.5,2.6,5,'#23272b','M'); [s.b(-9.2+q*.9,4.6,g*2.95,.6,1.8,.12,'#23272b','M') for q in range(4) for g in(-1,1)]
    s.box(-1.4,5,-1.4,4.6,.5,3.2,c,.1,zone='M'); [s.b(-1.4+a*2.1,5.4,-1.4+b*1.45,.3,4,.3,'#23272b','M') for a in(-1,1) for b in(-1,1)]; s.box(-1.4,9.3,-1.4,5,.5,3.6,'#e9e2d0',.12,zone='M'); [s.b(-1.4,5.6,-1.4+b*1.4,3.9,3.6,.1,'#7fa3ad','V') for b in(-1,1)]; [s.b(-1.4+a*2.05,5.6,-1.4,.1,3.6,2.5,'#7fa3ad','V') for a in(-1,1)]; s.b(-2,5.5,-1.4,1.4,1.6,1.4,'#2b3036','F')
    s.b(-7.6,7,1.4,1.6,1.6,1.6,DK,'M'); a,b=A(-7.4,8,1.2),A(8.4,15.4,1.2); s.beam4(a,b,1.6,1.9,c,'M',True); s.beam4(a+(b-a)*.6+[0,.1,0],b+(b-a)*.22,1.2,1.4,sh(c,1.15),'M',True); [s.beam4((1.4,5,1.2+q),(3.4,12.2,1.2+q),.5,.5,'#b9c0c4','M') for q in(-1.3,1.3)]; e=b+(b-a)*.22; s.b(e[0],e[1]-3.2,0,2,2.6,4,DK,'M'); s.b(e[0],e[1]-3.9,0,2.2,.9,21,c,'M'); [s.b(e[0],e[1]-4.6,g*10,6.6,.8,1,c,'M') for g in(-1,1)]; s.b(e[0],e[1]-1.2,1.2,1.2,1.6,1.4,DK,'M'); [s.b(8.1,2.6,g*2.2,.3,.7,.9,'#fff4cc','G') for g in(-1,1)]; s.cyl(-1.4,9.8,-1.4,.4,.7,'#ff9a3a',8,zone='G')
    s.hp(-1,1,0,18,4,6,c='yellow'); [s.hp(x,0,g*4,4.6,4.6,1.8,c='yellow') for x in(5,-6.5) for g in(-1,1)]; s.hp(-7.5,5,0,5,2.2,6,c='yellow'); s.hp(-1.4,5,-1.4,4.6,4.8,3.2,c='yellow'); return s
def forklift():
    s=B(); c=ye; [tyre(s,x,g*1.9,.95,.8) for x in(1.8,-2) for g in(-1,1)]; s.prof([(-3.4,1),(2.6,1),(2.6,2.4),(1.4,2.6),(-.8,2.6),(-1.2,4.2),(-3.4,4.2),(-3.7,2)],-1.5,1.5,c,'M'); s.b(-3.3,1,0,.8,3,3,DK,'M'); [s.b(a,3.8,b*1.3,.22,4,.22,DK,'M') for a in(-2.4,1.2) for b in(-1,1)]; s.b(-.6,7.7,0,4.2,.2,3,DK,'M'); s.b(-1.4,4.2,0,1.6,.5,1.6,'#23272b','F'); s.b(-2.0,4.6,0,.4,1.7,1.6,'#23272b','F'); s.rod([(1.2,2.6,0),(.5,4.4,0)],.09,DK,5,'M'); s.lathe([(.4,-.05),(.55,-.05),(.55,.05),(.4,.05)],'#23272b',10,(.45,4.5,0),T=Rz(20),zone='M'); [s.b(3.1,.3,g*1.1,.4,8,.35,DK,'M') for g in(-1,1)]; [s.b(3.1,y,0,.4,.3,2.4,DK,'M') for y in(3,8)]; [s.b(5.2,.5,g*.9,4,.18,.5,'#5a6066','M') for g in(-1,1)]; s.b(3.4,.5,0,.3,1.8,2.6,'#5a6066','M'); s.hp(0,0,0,7,4.2,4.2,c='yellow'); s.hp(-.4,4.2,0,4,3.6,3,c='yellow'); return s
def camp():
    """rest place of the track workers: bench of sleepers, tool chest, barrow (the fire is an effect)"""
    s=B(); s.lathe([(1.25,0),(1.3,.1),(1.25,1.6),(1.3,1.7),(1.25,3.6)],'#7a4a34',14,zone='X'); s.lathe([(1.25,3.6),(1.1,3.6),(1.1,2.6),(0,2.6)],'#241a14',14,zone='X'); [s.b(math.cos(a)*1.28,1,math.sin(a)*1.28,.3,.8,.3,'#ffb050','G',Ry(-math.degrees(a))) for a in np.arange(8)*math.pi/4]
    for x,z,r in((-5,1,70),(1.6,-5,4)): T=Ry(r); s.b(x,1.3,z,7,.7,1.3,'#6a5543','W',T); [s.b(*(T@A(q,0,0)+A(x,0,z)),1.1,1.3,1.3,'#7a6550','W',T) for q in(-2.4,2.4)]; s.hp(x,0,z,7,2,1.4,r,c='wood')
    s.box(5.2,0,2.4,3.4,2.2,2,'#3f78a0',.12,zone='M'); s.b(5.2,2.2,2.4,3.5,.2,2.1,'#2f5f80','M'); s.hp(5.2,0,2.4,3.4,2.4,2,c='metal'); s.prof([(-1.4,1.4),(1.6,1.1),(2.2,2.6),(-1.8,2.6)],-1.1,1.1,'#5f7a5a','M',at=(5.6,0,-2.8)); tyre(s,7.6,-2.8,.8,.5); [s.rod([(7.6,.9,-2.8+q*.7),(3.6,1.6,-2.8+q*1.0),(1.8,2.3,-2.8+q*1.0)],.1,'#8a6340',5,'W') for q in(-1,1)]; s.hp(5.6,0,-2.8,4.4,2.6,2.2,c='metal'); [s.b(4.4+i*.5,2.4,2.4,.16,.16,2.8,'#8a6340','W',r=20*i-20) for i in range(3)]; s.hp(0,0,0,2.4,3.6,2.4,c='rust'); return s
def relayhut():
    s=B(); s.wall(0,3.6,0,10,9,.8,[(-3.4,.2,0,7.4,.4)],BR,'B',inner=False,top=False,ends=True,hull=False); s.wall(0,-3.6,180,10,9,.8,[],BR,'B',inner=False,top=False,ends=True,hull=False); [s.wall(g*4.6,0,g*90,6.4,9,.8,[(-1.4,1.4,3.6,7,.5)],BR,'B',inner=False,top=False,hull=False) for g in(-1,1)]; s.archring(0,3.6,0,(-3.4,.2,0,7.4,.4),.8,ST,wd=.6,n=7); s.b(-1.6,0,3.4,3.6,7.4,.3,GRN,'W',skip='b'); [s.b(g*4.45,3.6,0,.1,3.4,2.8,'#33464f','P') for g in(-1,1)]; [s.b(0,-.6,g*4,10.4,1.4,.4,'#8f887b','C') if g<0 else (s.b(2.7,-.6,4,5,1.4,.4,'#8f887b','C'),s.b(-4.3,-.6,4,1.8,1.4,.4,'#8f887b','C')) for g in(-1,1)]; s.gable(0,0,9,10,8,3,1.1,.4,'#565e6c','H',wallc=BR,rows=4,end=.8); s.cyl(3.4,10,-1.6,.35,3.6,DK,8,zone='M'); s.b(2.8,2.6,4.1,2,2.8,.5,'#8f9aa2','M'); s.hp(0,0,0,10,9,8); s.hp(0,9,0,11,3,5,c='roof'); return s
def gardenshed():
    s=B(); c='#7f8f6a'; s.wall(0,3.4,0,9,7.4,.4,[(-3.4,-.2,0,6.4),(1,3.4,3,5.6)],c,'W',cell=(1,7.4),noise=.08,ci=WD,top=False,seed=2); s.wall(0,-3.4,180,9,7.4,.4,[],c,'W',cell=(1,7.4),noise=.08,ci=WD,top=False); s.wall(4.3,0,90,6.4,7.4,.4,[],c,'W',cell=(1,7.4),noise=.08,ci=WD,top=False); s.wall(-4.3,0,-90,6.4,7.4,.4,[(-1.6,1.6,3,5.6)],c,'W',cell=(1,7.4),noise=.08,ci=WD,top=False); s.window(0,3.4,0,(1,3.4,3,5.6),.4,c=CRE,nu=2,nv=2,glass=None,sill=False)
    s.gable(0,0,7.4,9,7.2,2.6,1,.3,'#8a4a3a','T',wallc=c,wz='W',t=.3,rows=4,end=.7); s.floor(-4.3,-3.2,4.3,3.4,.15,WD,'W',4,cell=(1,7)); s.b(-4.6,.1,4.8,.25,6.2,3,GRN,'W',Ry(0)); s.hp(0,7.4,0,10,2.6,6,c='roof'); s.b(2.6,.2,-2.2,3,2.6,1.4,WD,'W'); s.hp(2.6,0,-2.2,3,2.8,1.4,c='wood'); s.b(5.2,0,2,1.4,2.4,1.4,'#5a7f9a','M'); return s
def bed(k=0):
    """vegetable bed 12 x 5"""
    s=B(); r=rng(k+2); [s.b(0,-.3,g*2.5,12.4,1.1,.3,'#7d6148','W',skip='b') for g in(-1,1)]; [s.b(g*6.1,-.3,0,.3,1.1,5,'#7d6148','W',skip='b') for g in(-1,1)]; s.floor(-6,-2.4,6,2.4,.55,'#5a4636','E',2,noise=.15)
    base=s; s=base.soften()
    for j in range(3):
        for i in range(8):
            x,z=-5.2+i*1.48+r.uniform(-.15,.15),-1.6+j*1.6; 
            if k==0: V,F=ico(0); q=r.uniform(.45,.65); s.add(V*[q,q*.8,q]+[x,.85,z],V,F,sh('#6f9a4a',r.uniform(.8,1.2)),'O')
            elif k==1: h=r.uniform(1.6,2.6); [s.quad([(x+math.cos(a)*.1-math.sin(a)*.3,.5,z+math.sin(a)*.1+math.cos(a)*.3),(x+math.cos(a)*.1+math.sin(a)*.3,.5,z+math.sin(a)*.1-math.cos(a)*.3),(x+math.cos(a)*.7,.5+h*.8,z+math.sin(a)*.7),(x+math.cos(a)*.3,.5+h,z+math.sin(a)*.3)],sh('#5f8a40',r.uniform(.8,1.2)),'O',two=True) for a in r.uniform(0,6.28)+np.arange(3)*2.09]
            else: s.b(x,.5,z,.07,1.2,.07,'#5f8a40','O',skip='bt'); V,F=ico(0); s.add(V*.36+[x,1.9,z],V,F,('#d9553a','#e9c23a','#d98ab0','#f1ece0')[(i+j)%4],'O')
    if k==1: [s.b(x,.5,z,.14,4.4,.14,'#a88a5a','W',skip='b') for x in(-5.6,0,5.6) for z in(-1.6,0,1.6)]; [s.b(0,4.4,z,11.6,.1,.1,'#a88a5a','W') for z in(-1.6,0,1.6)]
    s=base; s.hp(0,-.3,0,12.4,1.1,5.2,c='wood'); return s
def greenhouse():
    s=B(); c='#dfe5e0'; w,d,h=12,8,6
    s.b(0,-.4,d/2,w,1.8,.5,BR,'B',skip='b'); s.b(0,-.4,-d/2,w,1.8,.5,BR,'B',skip='b'); [s.b(g*w/2,-.4,0,.5,1.8,d,BR,'B',skip='b') for g in(-1,)]; [s.b(w/2,-.4,g*2.9,.5,1.8,2.2,BR,'B',skip='b') for g in(-1,1)]
    for g in(-1,1): s.quad([(-w/2,1.4,g*d/2),(w/2,1.4,g*d/2),(w/2,h,g*d/2),(-w/2,h,g*d/2)],'#bcd6d2','V',two=True); s.quad([(-w/2,h,g*d/2),(w/2,h,g*d/2),(w/2,h+2.8,0),(-w/2,h+2.8,0)],'#bcd6d2','V',two=True); [s.beam4((-w/2+w*i/5,1.4,g*d/2),(-w/2+w*i/5,h,g*d/2),.18,.18,c,'M') for i in range(6)]; [s.beam4((-w/2+w*i/5,h,g*d/2),(-w/2+w*i/5,h+2.8,0),.18,.18,c,'M') for i in range(6)]; s.b(0,h-.1,g*d/2,w,.25,.3,c,'M'); s.b(0,1.4,g*d/2,w,.2,.6,c,'M'); s.hp(0,0,g*d/2,w,h,.5,c='glass')
    s.quad([(-w/2,1.4,-d/2),(-w/2,1.4,d/2),(-w/2,h,d/2),(-w/2,h,-d/2)],'#bcd6d2','V',two=True); s.hp(-w/2,0,0,.5,h,d,c='glass'); [s.hp(w/2,0,g*2.9,.5,h,2.2,c='glass') for g in(-1,1)]; s.b(0,h+2.7,0,w+.2,.25,.4,c,'M'); [s.quad([(w/2,1.4,g*1.8),(w/2,1.4,g*d/2),(w/2,h,g*d/2),(w/2,h,g*1.8)],'#bcd6d2','V',two=True) for g in(-1,1)]; [s.beam4((w/2,-.2,g*1.8),(w/2,h+1.4,g*1.8),.25,.25,c,'M') for g in(-1,1)]; s.b(-1,2.2,-2.6,9.4,.2,2,WD,'W'); [s.b(x,0,-2.6,.2,2.2,1.8,WD,'W') for x in(-5,3)]; r=rng(2)
    for i in range(7): s.lathe([(0,0),(.32,0),(.42,.7),(0,.65)],'#b5674a',7,(-5+i*1.3,2.4,-2.6),zone='T'); V,F=ico(1); s.add(V*[.55,.7,.55]+[-5+i*1.3,3.5,-2.6],V,F,sh('#6f9a4a',r.uniform(.8,1.2)),'O')
    s.hp(-1,0,-2.6,9.4,2.6,2,c='wood'); s.hp(0,h,0,w,2.4,3,c='glass'); return s
def hedge(L=20,h=5.4,w=3.6):
    s=B(); r=rng(int(L)); n=round(L/1.7); m=9; T=np.linspace(-.12,1.12,m); P=np.zeros((n+1,m,3)); prof_=[(-.5,-.1),(-.52,.3),(-.5,.62),(-.42,.88),(0,1.0),(.42,.88),(.5,.62),(.52,.3),(.5,-.1)]
    for i in range(n+1):
        for j,(a,b) in enumerate(prof_): q=r.uniform(-.28,.28,3); P[i,j]=(-L/2+L*i/n+(q[0] if 0<i<n else 0),b*h+(q[1] if 0<j<m-1 else 0),a*w+q[2])
    P=P[::-1]; C=np.array([[H('#4f7a3a')*(.62+.5*b)*r.uniform(.82,1.18) for _,b in prof_] for _ in range(n+1)]); s.sheet(P,np.clip(C,0,1),'O'); 
    for g,i in((-1,n),(1,0)): V=P[i]; c=V.mean(0); s.add(np.r_[V,[c]],np.tile([g,0,0],(m+1,1)),[(j,(j+1)%m,m) for j in range(m)],'#456b34','O')
    s.hp(0,0,0,L,h,w,c='leaf'); return s
def picket(L=12):
    s=B(); [s.b(0,y,0,L,.35,.2,CRE,'W') for y in(1,2.8)]; n=round(L/1.1); [s.prof([(-L/2+L*(i+.5)/n-.3,.2),(-L/2+L*(i+.5)/n+.3,.2),(-L/2+L*(i+.5)/n+.3,3.4),(-L/2+L*(i+.5)/n,3.9),(-L/2+L*(i+.5)/n-.3,3.4)],.1,.24,sh(CRE,.92+.06*(i%3)),'W') for i in range(n)]; [s.b(x,-.4,-.2,.4,4,.4,CRE,'W') for x in(-L/2+.2,L/2-.2)]; s.hp(0,0,0,L,3.4,.4,c='rail'); return s
def postbox():
    s=B(); s.lathe([(0,0),(1.05,0),(1.05,.5),(.9,.6),(.9,4.4),(1.1,4.6),(1.1,5),(.5,5.5),(0,5.6)],'#b8402c',14,zone='M'); s.b(0,3.7,.86,1,.18,.12,'#1c1f22','M'); s.b(0,2.2,.86,.8,1,.1,'#f1ece0','M'); s.hp(0,0,0,1.9,5.5,1.9,c='cargo'); return s
def bikes():
    s=B(); [s.rod([(x,0,-.9),(x,2.2,-.9),(x,2.2,.9),(x,0,.9)],.1,'#8f9aa2',5,'M') for x in(-4.5,-1.5,1.5,4.5)]
    for x,c in((-3.2,'#b8402c'),(-.2,'#2f6f8f'),(3.2,'#3b5a50')):
        [s.lathe([(1.05,-.07),(1.2,-.07),(1.2,.07),(1.05,.07)],'#23252a',12,(x,1.2,g*1.9),'x',zone='F') for g in(-1,1)]; [s.lathe([(1.05,.07),(1.05,-.07)],'#3a3d42',12,(x,1.2,g*1.9),'x',zone='F') for g in(-1,1)]; [s.beam4(a,b,.14,.16,c,'M') for a,b in(((x,1.2,-1.9),(x,1.3,-.2)),((x,1.2,-1.9),(x,3,-.7)),((x,1.3,-.2),(x,3.2,-.7)),((x,1.3,-.2),(x,3.1,1.3)),((x,2.9,-.65),(x,3.1,1.3)),((x,1.2,1.9),(x,3.6,1.2)))]; s.b(x,3.2,-.7,.5,.2,1,'#3a281b','F'); s.b(x,3.6,1.2,1.6,.12,.12,DK,'M')
    s.hp(0,0,0,10,3,3,c='metal'); return s
def spool():
    s=B(); [s.lathe([(0,g*1.1),(2.5,g*1.1),(2.5,g*1.45),(0,g*1.45)] if g>0 else [(0,-1.45),(2.5,-1.45),(2.5,-1.1),(0,-1.1)],WD,16,(0,2.5,0),'z',zone='W') for g in(-1,1)]; s.lathe([(1.9,-1.1),(1.95,-.4),(1.85,0),(1.95,.4),(1.9,1.1)],'#2b2f34',16,(0,2.5,0),'z',zone='F'); [s.prof([(q*2.2-.8,0),(q*2.2+.8,0),(q*2.2+q*.7,.9)],-1.5,1.5,'#6a5543','W') for q in(-1,1)]; s.hp(0,0,0,4.6,4.8,3,c='wood'); return s
def cratestack():
    """loading gauge arch over a siding: timber posts and curved bar"""
    s=B(); [s.b(g*8,-.6,0,.9,17,.9,CRE,'W',skip='b') for g in(-1,1)]; s.b(0,15.6,0,17,.9,.7,CRE,'W'); [s.beam4((g*8,12.4,0),(g*5,15.6,0),.5,.5,CRE,'W') for g in(-1,1)]; s.rod([(-6,11.6,0),(-5.4,13.4,0),(-3.4,14.4,0),(0,14.8,0),(3.4,14.4,0),(5.4,13.4,0),(6,11.6,0)],.16,'#b8402c',6,'M'); [s.rod([(x,14.5,0),(x,15.7,0)],.06,DK,4,'M') for x in(-3.4,0,3.4)]; [s.hp(g*8,0,0,.9,16.5,.9,c='wood') for g in(-1,1)]; return s
def bunting(): pass
MODELS={'MailDock':maildock,'ParcelCage':cage,'LuggageCart':handtruck,'StationBench':bench,'Kiosk':kiosk,'PointLever':lever,'DwarfSignal':dwarf,'SignalMast':mast,'SleeperStack':sleepers,'RailStack':rails,'CoalBunker':bunker,'WaterCrane':watercrane,'BundWall':bund,'OilPump':pump,'ReachStacker':stacker,'Forklift':forklift,'WorkCamp':camp,'RelayHut':relayhut,'GardenShed':gardenshed,'VegBed':bed,'BeanBed':lambda:bed(1),'FlowerBed':lambda:bed(2),'GreenHouse':greenhouse,'Hedge':hedge,'Picket':picket,'PostBox':postbox,'BikeRack':bikes,'CableSpool':spool,'LoadGauge':cratestack}
