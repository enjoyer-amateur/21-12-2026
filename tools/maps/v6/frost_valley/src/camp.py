"""Third part: chapel, lift, camps, yard and small things"""
from things import *
RED='#b23a2c'; CANV='#c9a869'
@reg('Chapel',dist=6,k=.55)
def _(m): # same walls as Cabin30x24x11WDWD: doors 10 wide in the east and west, window bands north and south
    w,d,h=30,24,11; stone='#8b94a0'; r_=np.random.default_rng(4); PL='#e9e4d6'; TR='#5a3d2a'
    for s in(-1,1):
        m.box(0,-1.3,s*(d/2-.7),w+.8,2.6,2.4,stone,.25,zone='K'); [m.box(s*(w/2-.7),-1.3,q*(d/2-.7-(d-10)/4+.0),2.4,2.6,(d-10)/2,stone,.25,zone='K') for q in(-1,1)]
        m.box(0,1.2,s*(d/2-.7),w,2.2,1.4,PL,.05,zone='L'); m.box(0,8,s*(d/2-.7),w,3,1.4,PL,.05,zone='L')
        for i in range(6): x=-w/2+.5+i*(w-1)/5; m.box(x,-.2,s*(d/2-.7),1.1,11.2,1.9,TR,.08,zone='W')
        m.box(0,3.05,s*(d/2-.7),w,.5,2.1,TR,.06,zone='W'); m.box(0,7.75,s*(d/2-.7),w,.5,2.1,TR,.06,zone='W'); snowcap(m,0,3.55,s*(d/2+.0),w,.9,.3)
        for q in(-1,1): m.box(s*(w/2-.7),1.2,q*(8.45),1.4,9.8,5.7,PL,.05,zone='L'); m.box(s*(w/2-.7),0,q*5.5,1.9,10.4,1,TR,.08,zone='W'); m.box(s*(w/2-.7),0,q*11.3,1.9,11.2,1.2,TR,.08,zone='W')
        m.box(s*(w/2-.7),10,0,1.4,1.2,12,PL,.04,zone='L'); m.box(s*(w/2-.7),9.9,0,2.0,.7,12,TR,.06,zone='W'); m.box(s*(w/2+.9),-.6,0,3.6,.85,11.4,'#9aa3af',.12,zone='C')
    m.box(0,h,0,w+.4,.5,d+.4,TR,.06,zone='W'); g=13.0; run,ri=d/2+2.0,g*(d/2+2)/(d/2); top=h+.5+g; L=math.hypot(run,ri); an=math.degrees(math.atan2(ri,run))
    for s in(-1,1): # gables with a round window, plaster
        P=[(-d/2,0),(d/2,0),(0,g)]; m.ext(P,.9,PL,b=.04,at=(s*(w/2-.6),h+.4,0),zone='L',T=Ry(-90)); m.lathe([(1.5,-.2),(2.1,-.2),(2.1,.45),(1.5,.45)],TR,16,(s*(w/2-.3),h+4.6,0),'x','W',T=np.diag([s,1,s])); m.lathe([(0,.15),(1.5,.15)],'#ffd58a',16,(s*(w/2-.3),h+4.6,0),'x','G',T=np.diag([s,1,s])); m.box(s*(w/2+.2),h+3.1,0,.3,3.0,.25,TR,.03); m.box(s*(w/2+.2),h+4.5,0,.3,.25,3.0,TR,.03)
        T=Rx(s*an); c=np.array([0,top-ri/2,s*run/2]); m.box(c[0],c[1]-.35,c[2],w+3,.6,L+.2,'#5f4632',.05,T,'W'); [m.box(e*(w/2+1.5),c[1]-.7,c[2],.5,1.4,L+.2,TR,.06,T,'W') for e in(-1,1)]
    snowroof(m,w+3.2,run,ri,top+.3,3,1.0)
    # bell tower over the west gable
    x0=-w/2+5; m.box(x0,top-5,0,8,12,8,PL,.08,zone='L'); [m.box(x0+a*3.8,top-6,b*3.8,1,13.2,1,TR,.08,zone='W') for a in(-1,1) for b in(-1,1)]; y=top+7
    [m.box(x0,y+q,0,8.8,.7,8.8,TR,.1,zone='W') for q in(-.2,5.6)]; [m.box(x0+a*3.6,y,b*3.6,1,6,1,TR,.08,zone='W') for a in(-1,1) for b in(-1,1)]; [m.box(x0+a*3.7,y+.5,0,.5,1.4,7,TR,.05,zone='W') for a in(-1,1)]; [m.box(x0,y+.5,b*3.7,7,1.4,.5,TR,.05,zone='W') for b in(-1,1)]
    m.lathe([(0,2.6),(.5,2.5),(.8,1.6),(1.0,.6),(1.4,0),(1.2,0),(0,1.2)],'#c79a3a',14,(x0,y+2.0,0),zone='M'); m.box(x0,y+4.5,0,6.6,.5,.6,TR,.05,zone='W'); m.cyl(x0,y+1.4,0,.22,1,'#8a6a2a',8,zone='M')
    for a in range(4):
        T=Ry(90*a); R_=[]
        for i,(q,yy) in enumerate(((5.3,0),(5.25,.55),(3.4,3.6),(1.7,9),(.12,16))): R_.append([(u*q,yy,q) for u in np.linspace(-1,1,4)])
        P=np.array(R_)@T.T+[x0,y+6.2,0]; m.sheet(P[2:][::-1],'#6b747f','H'); m.sheet(P[:3][::-1],SNOW,'S')
        P2=(np.array(R_[1:4])*[1,1,1.0]+[0,.12,.10])@T.T+[x0,y+6.2,0]
    V=np.array([(-5.3,0,-5.3),(5.3,0,-5.3),(5.3,0,5.3),(-5.3,0,5.3)])+[x0,y+6.2,0]; m.add(V,np.repeat([[0,-1.,0]],4,0),[(0,1,2),(0,2,3)],TR,'W'); m.box(x0,y+21.6,0,.28,3.6,.28,'#d8b04a',.03,zone='M'); m.box(x0,y+23.6,0,.28,.28,1.9,'#d8b04a',.03,zone='M')
    b=6; ww=(d-1.4)/b
    for i in range(b): m.box(0,-.4,-d/2+.7+ww*(i+.5),w-1.4,.52,ww-.06,sh('#9a8f80',.92+.1*((i*5)%3)),.03,zone='C')
@reg('Pew')
def _(m):
    m.box(0,1.5,0,6.6,.3,1.6,W2,.06,zone='W'); m.box(0,1.8,-.75,6.6,2.2,.25,W1,.06,Rx(-6),'W'); [m.box(s*3.1,0,-.05,.35,3.4,1.9,W3,.08,zone='W') for s in(-1,1)]
@reg('Altar')
def _(m):
    m.box(0,0,0,8,.5,5,'#8b94a0',.1,zone='C'); m.box(0,.5,0,5,3,2.2,W1,.12,zone='W'); m.box(0,3.5,0,5.6,.3,2.8,W2,.06,zone='W'); m.box(0,3.78,0,2.0,.08,2.9,'#e8edf2',.02,zone='F'); [m.cyl(s*1.8,3.8,0,.16,1.1,'#f3ead2',8) for s in(-1,1)]; [m.cyl(s*1.8,4.9,0,.08,.3,'#ffcf7a',6,zone='G') for s in(-1,1)]; m.box(0,3.8,-.6,.25,2.6,.25,'#d8b04a',.03,zone='M'); m.box(0,5.3,-.6,1.5,.25,.25,'#d8b04a',.03,zone='M')
# --- chair lift -----------------------------------------------------------------------------------------------------
@reg('LiftHead')
def _(m): # end station: the cable comes from +x at height 17, wheel lies flat
    for a in(-1,1):
        for b in(-1,1): beam(m,(a*5,-1.4,b*4.4),(a*4.2,12.6,b*3.8),1.1,W1); m.box(a*5,-1.6,b*4.4,2.4,2,2.4,'#7b8593',.3,zone='C')
        beam(m,(a*4.8,1,-4.2),(a*4.3,11.6,3.8),.5,W3); beam(m,(-4.8,6,a*4.2),(4.8,6,a*4.2),.7,W2)
    m.box(0,12.2,0,11.4,.7,10,W2,.1,zone='W'); m.box(0,12.9,0,3,2.2,3,'#59626e',.2,zone='M'); m.cyl(0,15.1,0,.5,1.4,IRON,10,zone='M'); m.lathe([(4.6,-.3),(5.3,-.3),(5.3,-.1),(5.0,0),(5.3,.1),(5.3,.3),(4.6,.3)],RED,26,(0,16.4,0),zone='M'); [m.box(0,16.25,0,9.6,.3,.5,RED,.05,Ry(q*60),'M') for q in range(3)]
    T=Rx(10); m.box(0,19.6,0,14,.5,15,W3,.08,T,'W'); snowcap(m,0,20.2,0,14.2,15,1.0,T,1); [beam(m,(a*5,12.8,b*4.4),(a*5.4,19.4-b*.9,b*5.4),.6,W1) for a in(-1,1) for b in(-1,1)]
    m.box(-3.4,12.9,2.6,2.2,3.0,2.4,'#4f6f5f',.15,zone='M'); [m.box(5.55,.8+i*1.5,-4.3,.2,.25,2.0,IRON,.03) for i in range(0)]
@reg('LiftMast')
def _(m): # 34 high, arms along z
    m.box(0,-1.6,0,4.2,2.6,4.2,'#8b95a3',.3,zone='C'); m.cyl(0,.9,0,1.05,33.4,'#6f8090',12,r2=.62,zone='M'); [m.lathe([(.95,0),(1.2,0),(1.2,.4),(.95,.4)],'#59626e',12,(0,y,0),zone='M') for y in(9,18,27)]; m.box(0,33.6,0,1.2,1.1,13,'#6f8090',.15,zone='M'); [m.bar((0,30,0),(0,33.8,s*4.4),.5,'#6f8090','M') for s in(-1,1)]
    for s in(-1,1):
        m.box(0,34.5,s*5.3,4.6,.5,.5,IRON,.08,zone='M'); [m.lathe([(0,-.18),(.62,-.18),(.62,.18),(0,.18)],RED,10,(x,34.9,s*5.3),'z','M') for x in(-1.8,-.6,.6,1.8)]
    snowcap(m,0,34.7,0,1.4,10,.4); [m.tube([(1.15,y,-.45),(1.15,y,.45)],.07,ST,4) for y in range(2,33,2)]; m.box(1.02,3.4,0,.12,1.3,1.3,'#e0b23a',.02)
@reg('LiftChair')
def _(m): # hangs under the cable, 0 = cable
    m.box(0,-.3,0,1.1,.6,.35,IRON,.08,zone='M'); m.tube([(0,0,0),(0,-3.6,0),(0,-4.4,-.55),(0,-8.0,-.55)],.13,IRON,6); 
    m.box(0,-8.3,.4,4.6,.22,1.7,RED,.06,Rx(-4)); m.box(0,-8.1,-.5,4.6,2.1,.2,RED,.06,Rx(-9)); [m.tube([(s*2.3,-6.2,-.65),(s*2.35,-7.4,.1),(s*2.35,-7.5,1.3)],.09,IRON,5) for s in(-1,1)]; m.tube([(-2.35,-8.2,-.5),(2.35,-8.2,-.5)],.11,IRON,5); snowcap(m,0,-8.06,.45,4.4,1.5,.3)
from land import LIFT,MASTS # stations and masts, one line
def liftline():
    a,b=np.array(LIFT[0]),np.array(LIFT[1]); return a,b,(b-a)/np.linalg.norm(b-a)
def cable_y(t,ya,yb): # through station, masts (35.2 over the ground at 0), station
    a,b,u=liftline(); L=np.linalg.norm(b-a); k=[0]+[float((np.array(p)-a)@u)/L for p in MASTS]+[1]; y=[ya]+[35.2]*len(MASTS)+[yb]; i=min(max(np.searchsorted(k,t)-1,0),len(k)-2); f=(t-k[i])/(k[i+1]-k[i]); s=(k[i+1]-k[i])*L; return y[i]*(1-f)+y[i+1]*f-s*.045*4*f*(1-f)*.5
@model_('SoftLiftCable')
def _():
    m=M(ground=False,ao=False); m.fix=False; a,b,u=liftline(); no=np.array([-u[1],u[0]]); ya,yb=float(G.at(*LIFT[0]))+16.4,float(G.at(*LIFT[1]))+16.4
    for s in(-1,1): m.tube([(*(a+(b-a)*t+no*5.3*s*(1 if 0<t<1 else 1))[[0]],cable_y(t,ya,yb),(a+(b-a)*t+no*5.3*s)[1]) for t in np.linspace(0,1,57)],.13,'#2a2f38',4,cap=False)
    m.S=[]; return m.done()
# --- camps ----------------------------------------------------------------------------------------------------------------
@reg('SnowCat',dist=5)
def _(m): # tracked groomer, front +x, 19 long
    for s in(-1,1):
        P=[(-7.6,1.6),(-6.6,.2),(5.8,.0),(7.6,1.4),(7.2,3.0),(5.8,3.4),(-6.4,3.4),(-7.4,2.8)]; m.ext(P,2.8,'#2c3036',b=.15,at=(0,0,s*3.7),zone='R')
        for i in range(17): x=-6.6+i*.8; m.box(x,-.12,s*3.7,.24,.3,3.1,'#454b54',.03); m.box(x,3.36,s*3.7,.24,.2,3.1,'#454b54',.03)
        for x in(-5.6,-2.8,0,2.8,5.6): m.lathe([(0,0),(1.15,0),(1.15,.25),(.5,.35),(0,.35)],'#8b97a5',12,(x,1.55,s*5.1),'z' if s>0 else 'z','M',T=np.diag([1,1,1]) if s>0 else Ry(180))
    m.box(-.6,2.6,0,14.6,1.6,4.8,'#3b424b',.2,zone='M'); m.box(-4.4,4.0,0,6.4,2.8,7.4,RED,.35,zone='P1'); m.box(-4.4,6.7,0,5.6,.35,6.4,'#8e2c22',.12); [m.box(-6.2+i*.9,7.02,0,.35,.16,5.0,'#5c1d17',.03) for i in range(5)]
    m.box(2.0,4.0,0,6.6,2.4,7.0,RED,.35,zone='P1'); m.ext([(-1.3,6.3),(4.8,6.3),(3.9,9.8),(-1.1,9.8)],6.4,'#23303c',b=.12,zone='V'); 
    for x0,x1 in((-1.3,-1.1),(4.8,3.9),(1.7,1.6)): [m.bar((x0,6.3,s*3.22),(x1,9.8,s*3.22),.32,RED,'P1') for s in(-1,1)]
    [m.bar((4.84,6.3,q*3.1),(3.94,9.8,q*3.1),.3,RED,'P1') for q in(-1,1)]; m.box(1.4,9.7,0,5.9,.45,7.0,RED,.15,zone='P1'); snowcap(m,1.2,10.12,0,5.4,6.4,.5); snowcap(m,-4.4,7.05,0,5.8,6.6,.5)
    m.box(1.4,10.2,0,1,.5,1.6,'#ffb23a',.12,zone='G'); [m.lathe([(0,0),(.5,0),(.62,.35),(0,.45)],'#fff1c4',10,(4.6,9.9,z),'x','G') for z in(-2.4,2.4)]; [m.box(5.25,4.6,z,.3,1.0,1.4,'#fff1c4',.06,zone='G') for z in(-2.4,2.4)]; m.box(5.2,4.5,0,.3,1.2,2.6,'#20242a',.04)
    P=[]; # blade
    a=np.linspace(-.9,.8,7); G_=np.array([[(9.6-.9*math.cos(q),1.9+1.9*math.sin(q)*1.2,z) for z in np.linspace(-6.4,6.4,6)] for q in a]); m.sheet(G_,'#d9a53a','M'); m.sheet((G_-[.22,0,0])[::-1],'#a87f2b','M'); [m.bar((6.6,1.6,s*2),(8.7,1.8,s*2.4),.5,IRON,'M') for s in(-1,1)]; [m.box(8.75,1.0,z,.3,2.6,.4,'#a87f2b',.05,zone='M') for z in(-5,-1.7,1.7,5)]
    [m.tube([(4.6,8.8,s*3.3),(5.4,9.0,s*4.4)],.08,DK,5) for s in(-1,1)]; [m.box(5.5,8.3,s*4.6,.15,1.4,.8,DK,.05) for s in(-1,1)]; m.box(-8.2,2.4,0,1.4,.8,3,IRON,.1,zone='M')
@reg('Tent')
def _(m): # canvas tent 14 x 12, open at +z
    w,h=6.4,8.6; zs=np.linspace(-6,6,9); pr=[(-w-.6,-.3),(-w,2.8),(-w*.52,5.9),(0,h),(w*.52,5.9),(w,2.8),(w+.6,-.3)]; R_=[]
    for z in zs: s=.18*(1-math.cos((z+6)/12*4*math.pi))/2; R_.append([(x*(1-.03*s),y-s*(1.6 if 1<y<8 else .8)*(y>0),z) for x,y in pr])
    P=np.array(R_); m.sheet(P,CANV,'F'); m.sheet(P[::-1]*[.985,.985,1],sh(CANV,.62),'F')
    V=np.array([(x,y,-6) for x,y in pr]); m.add(np.r_[V,[(0,2,-6)]],np.repeat([[0,0,-1.]],8,0),[(i,i+1,7) for i in range(6)],sh(CANV,.92),'F'); m.add(np.r_[V,[(0,2,-6)]]+[0,0,.05],np.repeat([[0,0,1.]],8,0),[(i,i+1,7) for i in range(6)],sh(CANV,.6),'F')
    for s in(-1,1): # flaps tied back
        q=np.array([[(s*x,y,6.0+o) for x,y,o in((w+.5,-.2,0),(w*.72,-.1,.5),(w*.62,1.4,.3))],[(s*x,y,6.0+o) for x,y,o in((w,2.8,0),(w*.72,2.8,.45),(w*.55,3.0,.3))],[(s*x,y,6.0+o) for x,y,o in((w*.5,6,0),(w*.4,6,.25),(w*.3,6,.2))],[(s*x,y,6.0+o) for x,y,o in((.1,h-.1,0),(.05,h-.15,.1),(0,h-.2,.1))]]); m.sheet(q if s<0 else q[::-1],sh(CANV,1.05),'F',True)
        logx(m,(s*(w+.2),-.2,6.3),(-s*.8,h+1.2,6.3),.2,W3,6); logx(m,(s*(w+.2),-.2,-6.3),(-s*.8,h+1.2,-6.3),.2,W3,6); [m.tube([(s*w*.9,3.6,z),(s*(w+4),-.2,z*1.1)],.05,'#d9cfae',4) for z in(-5.6,5.6)]
    logx(m,(0,h+.1,-7),(0,h+.1,7),.2,W3,6)
    q=np.array([[(x*1.0,y+.2+.35*k,z) for x,y,k in((-w*.62,5.3,.2),(-w*.3,7.0,1),(0,h+.05,.9),(w*.3,7.0,1),(w*.62,5.3,.2))] for z in np.linspace(-6,5.4,7)]); m.sheet(q,SNOW,'S')
    m.box(-3.6,0,-3,2.6,1.2,5.6,'#4f6f8f',.4,zone='F'); m.box(-3.6,1.1,-5,2.4,.5,1.3,'#e4e6ea',.2,zone='F'); m.box(3.6,0,-3.6,3,1.8,2.4,W2,.1,zone='W'); m.cyl(3.4,1.8,-3.4,.4,.9,'#ffd68c',8,zone='G')
@reg('FirePit',dist=3)
def _(m): # place for the fire effect: no flames here
    m.lathe([(3.9,-.12),(3.1,.04),(2.0,.12),(0,.10)],'#4a4542',18,zone='E'); put(m,np.concatenate([boulder((1.5,1.25,1.3),90+i,tris=70)+[2.55*math.cos(i*.63),.36,2.55*math.sin(i*.63)] for i in range(10)]),base='#7a8088',snow=None,seed=5,dark=lambda Q:.55+.45*np.clip((np.hypot(Q[:,0],Q[:,2])-1.9)/1.0,0,1))
    for i in range(6): a=i*1.05+.2; e=np.array([math.cos(a)*1.75,.3,math.sin(a)*1.75]); t=np.array([-math.cos(a)*.35,1.35+.15*(i%3),-math.sin(a)*.35]); logx(m,e,t,.24,'#2b211c' if i%2 else '#4a3325',7)
    g=np.random.default_rng(2); [m.box(*(g.uniform(-1.2,1.2),.12,g.uniform(-1.2,1.2)),.5,.28,.4,('#ff7a2a','#ff9a3c','#e2531c')[i%3],.08,Ry(g.uniform(0,90)),'G') for i in range(9)]
    for i in range(3): a=i*2.094+.4; logx(m,(math.cos(a)*3.1,-.2,math.sin(a)*3.1),(-math.cos(a)*.15,6.0,-math.sin(a)*.15),.13,W3,6)
    m.tube([(0,5.7,0),(0,3.9,0)],.05,DK,4); m.lathe([(0,0),(.7,.1),(.95,.7),(.9,1.3),(1.0,1.4),(.82,1.4),(.7,.5)],'#2c2f34',12,(0,2.7,0),zone='M')
@reg('SeatLog')
def _(m): logx(m,(-3.4,.85,0),(3.4,.85,0),.95,W1,10); snowcap(m,.4,1.68,0,4.6,1.4,.3); [m.box(s*2.2,-.3,0,.8,.6,2.4,W3,.12,zone='W') for s in(-1,1)]
@reg('Hearth',dist=3)
def _(m): # fireplace 4.6 wide, 11 high, 2.6 deep, opening to +z, embers only
    r=np.random.default_rng(3); c='#8d8f96'; w,h,d=4.6,11,2.6
    for s in(-1,1):
        for j in range(3): m.box(s*(w/2-.55),j*1.3,0,1.15,1.27,d,sh(c,r.uniform(.84,1.1)),.16,zone='K')
    m.box(0,3.9,0,w,1,d,sh(c,1.05),.16,zone='K'); m.box(0,4.9,.15,w+.7,.45,d+.7,W1,.08,zone='W'); m.box(0,0,-d/2+.2,w-2,3.9,.35,'#2b2d32',.03,zone='K'); m.box(0,-.1,.5,w+.6,.45,d+1.4,sh(c,.78),.1,zone='K')
    for j in range(4): k=1-.07*j; [m.box(q*w*.21*k,5.35+j*1.42,-.15,w*.41*k,1.38,d*.8,sh(c,r.uniform(.86,1.1)),.16,zone='K') for q in(-1,1)]
    for a,b in((0,-.45),(0,.35),(.42,0)): logx(m,(-1.1,.55+a,b),(1.1,.55+a,b+.1),.25,'#33251d',7)
    [m.box(x,.36,z,.45,.25,.4,('#ff7a2a','#ff9a3c','#e2531c')[i%3],.07,zone='G') for i,(x,z) in enumerate(((-.8,.6),(-.2,.1),(.5,.55),(.9,-.2),(-.6,-.4)))]
    m.cyl(-w*.33,5.35,.5,.16,.7,'#e9edf2',8); m.cyl(w*.3,5.35,.5,.24,.55,'#b5482c',10); m.box(.2,5.35,.4,.9,.75,.3,'#d9b04a',.05)
@reg('Stove',dist=3)
def _(m): # iron stove with shelf and pots, 8 wide
    m.box(-1.8,.5,0,3.6,2.8,2.3,'#363a41',.14,zone='M'); [m.box(-1.8+a*1.5,0,b*.9,.35,.5,.35,'#2a2d33',.05,zone='M') for a in(-1,1) for b in(-1,1)]; m.box(-2.4,1.0,1.18,1.5,1.3,.14,'#555b64',.05,zone='M'); m.box(-2.4,1.3,1.27,1.0,.35,.06,'#ff9a3c',.02,zone='G'); m.box(-1.8,3.3,0,4,.2,2.6,'#24272c',.05,zone='M'); m.tube([(-.6,3.4,-.6),(-.6,8.2,-.6),(-.6,8.8,-1.4)],.32,'#2f333a',8)
    m.lathe([(0,0),(.55,0),(.65,.8),(.55,.8),(.5,.4),(0,.4)],'#7c8894',12,(-2.6,3.5,.2),zone='M'); m.lathe([(0,0),(.75,0),(.8,.55),(.7,.55),(.65,.3),(0,.3)],'#b5482c',12,(-1.4,3.5,.4),zone='M'); m.box(2.2,0,0,4,3,2.2,W2,.08,zone='W'); m.box(2.2,3,0,4.3,.25,2.5,W1,.05,zone='W'); [m.box(1.3+i*1.8,.5,1.12,1.5,2.1,.12,sh(W2,1.12),.04,zone='W') for i in(0,1)]; m.box(2.2,6.2,-.7,4,.2,1,W1,.04,zone='W'); [m.lathe([(0,0),(.3,0),(.35,.7),(0,.75)],c,9,(.8+i*.75,6.4,-.7)) for i,c in enumerate(('#d9d2c0','#6f8f6a','#c08a3a','#d9d2c0','#7a4b3a'))]; m.lathe([(0,0),(.7,.1),(.95,.5),(.8,.5),(.6,.2),(0,.18)],'#d9d2c0',12,(2.6,3.25,.1)); m.box(1.2,3.25,.2,.9,.5,.6,'#c89a5a',.2)
@reg('Well')
def _(m):
    r=np.random.default_rng(1)
    for j in range(3):
        for i in range(10): a=(i+.5*(j%2))*2*math.pi/10; m.box(math.cos(a)*2.5,-.6+j*1.15,math.sin(a)*2.5,1.62,1.12,1.0,sh('#8b94a0',r.uniform(.86,1.1)),.16,Ry(-math.degrees(a)+90),'K')
    m.lathe([(2.1,2.0),(0,2.0)],'#1c2733',12,zone='R'); [beam(m,(s*3.0,-1,0),(s*3.0,7.4,0),.65,W1) for s in(-1,1)]; logx(m,(-3.4,5.4,0),(3.9,5.4,0),.4,W2,8); m.tube([(3.9,5.4,0),(4.2,5.4,0),(4.2,4.3,0),(4.8,4.3,0)],.13,IRON,5); m.tube([(0,5.2,.4),(0,3.4,.4)],.06,'#c9b48a',4); m.lathe([(0,0),(.55,0),(.68,1.1),(.58,1.1)],'#7a5232',9,(0,2.4,.4),zone='W')
    for s in(-1,1): T=Rx(s*38); m.box(0,7.6,s*1.55,8.2,.3,4.2,W3,.05,T,'W')
    snowroof(m,8.4,3.2,2.5,9.35,2,.7)
@reg('LanternPost')
def _(m): # wooden post with an oil lamp, 11 high, arm to +x
    m.box(0,-1.4,0,1.5,2.2,1.5,'#7b8593',.3,zone='K'); m.box(0,.4,0,.75,10.4,.75,W1,.1,zone='W'); beam(m,(-.2,10.0,0),(3.2,10.0,0),.5,W2); beam(m,(.2,7.8,0),(2.2,9.8,0),.35,W2); snowcap(m,1.4,10.25,0,3.8,.8,.35); snowcap(m,0,10.8,0,.95,.95,.4)
    m.tube([(2.7,9.8,0),(2.7,9.2,0)],.06,DK,4); m.lathe([(.4,0),(.85,0),(0,.55)],DK,8,(2.7,8.75,0),zone='M'); m.cyl(2.7,7.55,0,.45,1.2,'#ffd68c',8,zone='G'); m.cyl(2.7,7.3,0,.62,.28,DK,8,zone='M'); [m.bar((2.7+.55*math.cos(q),7.5,.55*math.sin(q)),(2.7+.6*math.cos(q),8.8,.6*math.sin(q)),.08,DK,'M') for q in np.arange(4)*math.pi/2]
@reg('WoodStack')
def _(m): # split logs under a small roof, 8 x 3.4, 5 high
    r=np.random.default_rng(4); [m.box(a*3.9,-.8,b*1.3,.5,6.2+b*-.5,.5,W3,.06,zone='W') for a in(-1,1) for b in(-1,1)]; m.box(0,.0,0,7.6,.3,2.8,W3,.05,zone='W')
    for j in range(5):
        for i in range(8-j%2): x=-3.3+i*.94+(.47 if j%2 else 0); q=r.uniform(.40,.48); T=Ry(0); m.lathe([(q,-1.5),(q,1.5)],sh('#6b4a30',r.uniform(.85,1.15)),7,(x,.75+j*.82,r.uniform(-.1,.1)),'z','W'); [m.lathe([(0,s*1.5),(q,s*1.5)][::-s],sh('#d2a468',r.uniform(.88,1.08)),7,(x,.75+j*.82,0),'z','W') for s in(1,-1)]
    T=Rx(7); m.box(0,5.1,0,9.2,.3,4.2,W2,.05,T,'W'); snowcap(m,0,5.45,0,9.2,4.2,.75,T,3)
@reg('LogDeck')
def _(m): # big trunks, 20 long along x, 6 high
    r=np.random.default_rng(6); R1=1.35
    for j,n in enumerate((4,3,2)):
        for i in range(n): z=(i-(n-1)/2)*2.72; q=R1*r.uniform(.92,1.04); o=r.uniform(-.7,.7); logx(m,(-10+o,R1-.1+j*2.33,z),(10+o,R1-.1+j*2.33,z),q,sh(W3,r.uniform(.9,1.2)),10)
    [beam(m,(x,-1,s*5.6),(x,4.2,s*6.2),.7,W1) for x in(-6.5,6.5) for s in(-1,1)]; snowcap(m,0,2*2.33+2*R1-.25,-1.3,18,2.3,.6,seed=1); snowcap(m,1,2*2.33+2*R1-.25,1.4,17,2.2,.6,seed=2); [snowcap(m,0,2.33+2*R1-.3,s*3.2,16,1.4,.35,Rx(s*22)) for s in(-1,1)]
@reg('SawLine',dist=4)
def _(m): # roller table 34 long along x, blade in the middle, log on the carriage
    [ (m.box(x,-.1,s*1.8,.6,2.4,.6,W3,.08,zone='W')) for x in np.linspace(-16,16,9) for s in(-1,1)]; [m.box(0,2.2,s*1.8,34,.55,.5,W1,.08,zone='W') for s in(-1,1)]; [m.cyl(x,2.62,-1.7,.3,3.4,'#8b97a5',8,'z','M') for x in np.linspace(-15.5,15.5,14) if abs(x)>2]
    m.lathe([(0,-.07),(2.7,-.07),(2.7,.07),(0,.07)],'#c3ccd5',26,(0,3.2,-.2),'z','M'); 
    for i in range(18): a=i*math.pi/9; m.box(2.72*math.cos(a),3.2+2.72*math.sin(a)-.14,-.2,.42,.28,.1,'#dfe5ea',.02,Rz(math.degrees(a)+20),'M')
    m.ext([(-2.9,5.0),(2.9,5.0),(2.2,6.5),(-2.2,6.5)],.9,'#c9902e',at=(0,0,-.2),zone='M'); m.bar((0,6.2,-.2),(0,6.2,-3.2),.4,IRON,'M'); m.box(0,-.1,-3.4,1,6.6,.7,IRON,.08,zone='M'); m.box(1.2,.0,-4.4,4.4,3.0,2.6,'#4f6f5f',.2,zone='M'); m.cyl(3.6,1.4,-4.4,.9,.5,DK,12,'x'); m.box(.4,3.0,-4.4,1.2,1.4,1.4,'#c2352d',.12)
    logx(m,(-15.5,4.0,.1),(-3.2,4.0,.1),1.12,W3,11); m.box(9.5,2.95,.1,11,.5,2.3,'#d2a468',.05,zone='W'); m.box(9.2,3.45,.0,11,.5,2.2,'#c9995c',.05,zone='W'); m.box(9.8,3.95,.15,10.6,.5,2.2,'#d8ad72',.05,zone='W')
    R_=[[(q*math.cos(a)*3.4*(1+.12*math.sin(a*3)),y,2.6+q*math.sin(a)*2.4) for a in np.linspace(0,2*math.pi,15)] for q,y in((1,-.1),(.7,.75),(.35,1.4),(0.01,1.6))]; m.sheet(np.array(R_),'#d9b377','D')
@reg('BoardStack')
def _(m): # sawn boards on battens, 12 x 5 x 4.6
    r=np.random.default_rng(2)
    for j in range(6): [m.box(r.uniform(-.25,.25),.35+j*.7,-1.95+i*1.3,12,.45,1.2,sh('#cfa269',r.uniform(.88,1.1)),.04,zone='W') for i in range(4)]; [m.box(x,.8+j*.7,0,.4,.25,5,W3,.03,zone='W') for x in(-4.4,0,4.4)]
    [m.box(x,-.4,0,.6,.75,5.2,W3,.05,zone='W') for x in(-4.4,4.4)]; snowcap(m,0,4.35,0,12,5.1,.75,seed=4)
@reg('FishHut')
def _(m): # small hut on the ice, 8 x 7, open door at +z, hole in front
    for s in(-1,1): m.box(s*3.8,.3,0,.35,7,6.8,sh('#8f4a3a',1),.06,zone='W'); [m.box(s*4.02,.3+i*1.15,0,.14,1.05,7,sh('#9c5242',.9+.08*(i%2)),.04,zone='W') for i in range(6)]; m.box(s*2.8,.3,3.4,1.9,7.4,.35,'#9c5242',.05,zone='W'); m.box(s*2.6,-.1,0,.7,.5,8.6,W3,.08,zone='W')
    m.box(0,.3,-3.4,7.6,7.6,.35,'#8f4a3a',.05,zone='W'); m.box(0,7.1,3.4,4,.9,.35,'#9c5242',.05,zone='W'); m.box(0,.25,0,7.4,.3,6.8,W2,.05,zone='W'); [m.box(s*1.95,.3,3.6,.4,6.8,.3,'#e9e4d6',.05,zone='W') for s in(-1,1)]; T=Rx(9); m.box(0,8.0,0,9.6,.35,9,W3,.05,T,'W'); snowcap(m,0,8.4,0,9.6,9,.9,T,2); m.cyl(2.4,7.6,-2,.4,3.4,'#3a3f46',8,zone='M'); m.lathe([(.3,0),(.8,0),(0,.5)],'#3a3f46',8,(2.4,11.2,-2),zone='M')
    m.box(-2.6,.5,-1.6,1.8,1.7,3,W2,.08,zone='W'); m.box(2.3,.5,-2,1.6,2.2,1.6,'#363a41',.1,zone='M'); m.box(2.3,1,-1.15,.8,.6,.1,'#ff9a3c',.02,zone='G')
@reg('IceHole')
def _(m):
    m.lathe([(1.5,.04),(0,.04)],'#16303f',14,zone='R'); [m.box(1.9*math.cos(a),-.2,1.9*math.sin(a),1.1,.55,.7,'#c4e0f0',.1,Ry(-math.degrees(a)+90+q*9),'I') for q,a in enumerate(np.arange(9)*.698)]; m.box(3.4,0,0,1.4,1.5,1.4,W2,.08,zone='W'); m.tube([(3.2,1.6,0),(1.4,3.6,0),(.2,4.2,0)],.07,W3,5); m.tube([(.2,4.2,0),(.1,0,0)],.02,'#dfe5ea',3); m.lathe([(0,0),(.55,0),(.7,1.1),(.6,1.1)],'#8b97a5',10,(2.6,0,2.0),zone='M')
@reg('Boat')
def _(m): # rowing boat frozen in, 13 long along x
    zz=np.linspace(-1,1,9); xs=np.linspace(-6.5,6.5,11); R_=[];I_=[]
    for x in xs: t=abs(x/6.5); w=2.5*(1-t**2.6)+.06; b=.0+1.3*t**3; R_.append([(x,b-.6+(2.9+.7*t**2-b)*abs(u)**1.8,u*w) for u in zz]); I_.append([(x*.985,b-.25+(2.6+.7*t**2-b)*abs(u)**1.8,u*w*.965) for u in zz])
    m.sheet(np.array(R_),'#3f6a86','W'); m.sheet(np.array(I_)[::-1],'#a47b50','W')
    for q in(0,-1): m.tube([tuple(np.array(r[q])+[0,.05,0]) for r in R_],.17,'#e6e2d6',5)
    [m.box(x,1.4,0,1.1,.22,3.9,W2,.05,zone='W') for x in(-3,.4,3.4)]; snowcap(m,-1.2,.9,0,3.6,3.0,1.0); logx(m,(-5,2.7,1.4),(3.4,2.5,-1.2),.12,W2,6); m.T0=1
    T=Rz(4)@Rx(9)
    for z in m.z: m.z[z]=[(V@T.T+[0,-.25,0],N@T.T,F,c) for V,N,F,c in m.z[z]]
@reg('CargoSled')
def _(m): # with sacks and boxes under a net
    for s in(-1,1): m.tube([(-5,.3,s*1.7),(4,.3,s*1.7),(5.6,1.2,s*1.7),(5.5,2.8,s*1.7)],.2,RED,7); [m.box(x,.4,s*1.7,.3,1.3,.3,W3,.05,zone='W') for x in(-4,0,3.4)]
    m.tube([(5.5,2.8,-1.7),(5.5,2.8,1.7)],.16,RED,6); [m.box(-.3,1.65,-1.7+i*.86,9.2,.25,.74,sh(W2,.9+.1*(i%2)),.05,zone='W') for i in range(5)]
    m.box(-2.8,1.9,0,3,2.4,3.2,W2,.08,zone='W'); [m.box(-2.8+a*1.45,1.9,0,.25,2.45,3.3,W3,.04,zone='W') for a in(-1,1)]; [m.lathe([(0,0),(.95,.1),(1.05,.8),(.7,1.5),(.28,1.7),(.4,2.0),(0,2.0)],c,9,(x,1.9,z),zone='F') for x,z,c in((.4,-.8,'#b39a6d'),(.5,1.0,'#a58c60'),(2.6,.1,'#bda578'))]; m.cyl(2.3,1.9,-1.4,.55,1.2,'#8b97a5',10,zone='M'); m.box(-2.8,4.3,0,2.6,.7,2.2,'#4f6f8f',.3,zone='F'); snowcap(m,-2.8,4.95,0,2.5,2.0,.3)
@reg('Snowman2')
def _(m):
    from ml import ico
    for y,r,s in((1.4,1.75,1),(3.9,1.3,2),(5.9,.92,3)): V,F=ico(2); V=V*(1+.03*np.sin(V@[5,7,3]+s))[:,None]; m.add(V*r+[0,y,0],V,F,SNOW,'S')
    m.lathe([(.17,0),(0,1.1)],'#e8762c',7,(0,5.9,.85),'z'); [m.box(s*.33,6.15,.82,.17,.2,.12,DK,.04) for s in(-1,1)]; [m.box(0,3.4+i*.55,1.2,.2,.2,.15,DK,.04) for i in range(3)]; m.lathe([(.85,0),(1.08,-.1),(1.08,.38),(.8,.4)],RED,12,(0,4.95,0),zone='F'); m.box(.6,3.7,1.12,.5,1.5,.25,RED,.08,zone='F'); m.cyl(0,6.6,0,1.1,.16,DK,12); m.cyl(0,6.75,0,.72,1.1,DK,12); [m.tube([(s*1.1,4.2,0),(s*2.2,5.0,.2),(s*2.7,5.7,.3)],.09,'#5c3f28',4) for s in(-1,1)]
@reg('DeadTree')
def _(m): # broken trunk with stubs
    logx(m,(0,-1.5,0),(.5,11,.2),.75,'#6a5546',8); g=np.random.default_rng(3)
    for i in range(5): a=i*1.26; m.lathe([(.32,0),(0,1.4+.6*(i%2))],'#c49a68',4,(.5+.4*math.cos(a),10.9,.2+.4*math.sin(a)),zone='W')
    for i in range(8): y=2.4+i*1.05; a=i*2.4; l=g.uniform(.9,2.6); m.tube([(.04*y,y,0),(.04*y+math.cos(a)*l,y+.25*l,math.sin(a)*l)],.13,'#5c4a3d',5)
@reg('FallenTree')
def _(m): # 20 long along x, 2.4 high
    logx(m,(-10,1.0,0),(9,.7,0),1.0,'#6a5546',9); g=np.random.default_rng(5); snowcap(m,-1,1.8,0,16,1.5,.45)
    for i in range(6): a=i*1.05; m.lathe([(.45,0),(0,2.0+(i%3)*.5)],'#5c4a3d',5,(-9.8,1.0+.8*math.sin(a),.8*math.cos(a)),'x',T=Ry(180)@Rx(0),zone='W')
    for i in range(12): x=-5+i*1.15; a=g.uniform(.4,2.7) if i%2 else g.uniform(-.5,.3); l=g.uniform(1,3.0); m.tube([(x,.9,0),(x+.7*l,.9+max(.1,math.sin(a))*l*.8,math.cos(a)*l)],.14,'#5c4a3d',5)
@reg('Fence8')
def _(m): # split rail fence, 8 long
    [m.box(s*3.95,-1.2,0,.55,4.6,.55,W3,.08,zone='W') for s in(-1,1)]; logx(m,(-4.2,2.6,0),(4.2,2.75,.05),.22,W2,6); logx(m,(-4.2,1.3,.05),(4.2,1.15,0),.22,W1,6); snowcap(m,0,2.88,0,7.8,.45,.25); [snowcap(m,s*3.95,3.4,0,.75,.75,.35) for s in(-1,1)]
@reg('SignPost')
def _(m):
    m.box(0,-1.2,0,.6,9,.6,W1,.08,zone='W'); snowcap(m,0,7.8,0,.8,.8,.35)
    for y,a,c in((6.2,12,W2),(4.9,-24,sh(W2,.9)),(3.6,70,sh(W2,1.08))): T=Ry(a); m.ext([(-1.2,-.5),(2.6,-.5),(3.3,0),(2.6,.5),(-1.2,.5)],.25,c,b=.04,at=(0,y,0),zone='W',T=T)
@reg('FireDrum',dist=3)
def _(m): # burning drum, rim at 3.3
    m.lathe([(0,0),(1.25,0),(1.25,1.0),(1.33,1.1),(1.25,1.2),(1.25,2.1),(1.33,2.2),(1.25,2.3),(1.25,3.3),(1.12,3.3),(1.1,2.5)],'#7a4a35',16,zone='X'); m.lathe([(1.12,2.55),(0,2.55)],'#3a2a22',12,zone='E'); [m.box(.5*math.cos(a),2.5,.5*math.sin(a),.5,.35,.45,c,.08,Ry(a*50),'G') for a,c in((0,'#ff7a2a'),(2,'#ff9a3c'),(4,'#e2531c'))]; logx(m,(-.7,2.4,.2),(.6,3.9,-.3),.2,'#33251d',6); logx(m,(.6,2.4,.5),(-.3,3.8,-.6),.18,'#4a3325',6); [m.box(1.24*math.cos(a),.6,1.24*math.sin(a),.12,.4,.4,'#1d1512',.02,Ry(-math.degrees(a))) for a in np.arange(6)*1.047]
@reg('Table8',dist=3)
def _(m): # plank table with benches, 8 x 7
    [m.box(0,2.75,-1.2+i*1.2,8,.3,1.12,sh(W2,.92+.08*(i%2)),.05,zone='W') for i in range(3)]; [beam(m,(s*3,0,q*1.3),(s*3,2.8,-q*.9),.4,W3) for s in(-1,1) for q in(-1,1)]; m.box(0,.9,0,6,.3,.5,W3,.05,zone='W')
    for q in(-1,1): m.box(0,1.5,q*2.9,7.6,.28,1.2,W2,.05,zone='W'); [m.box(s*2.9,0,q*2.9,.4,1.5,1.1,W3,.05,zone='W') for s in(-1,1)]
    m.lathe([(0,0),(.7,.1),(.95,.5),(.85,.5),(.6,.2),(0,.18)],'#d9d2c0',12,(-1.6,3.05,0)); [m.lathe([(0,0),(.26,0),(.3,.6),(.24,.6),(.2,.3),(0,.3)],c,8,(x,3.05,z)) for x,z,c in((.5,.8,'#6f8f6a'),(1.6,-.7,'#b5482c'))]; m.cyl(2.6,3.05,.2,.16,.7,'#efe6cf',7); m.cyl(2.6,3.75,.2,.09,.25,'#ffcf7a',5,zone='G')
@reg('RoofSnow46',dist=5) # snow for the saw mill hall roof, 48 x 30, gaps for the ladder in the west
def _(m): snowcap(m,1.6,0,0,44,28,.65,seed=3)
if __name__=='__main__': main()
