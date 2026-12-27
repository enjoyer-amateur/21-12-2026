"""Launch pad: deck, walls, ramps, trench, table, rocket, tower"""
from lib import *
CON='#b4aa98'; CON2='#9d9485'; DK='#4a4742'; ST='#6d747c'; STD='#454b53'; YE='#e2a92e'; WH='#ece9e2'; RED='#c8492c'
def quad(m,x0,z0,x1,z1,y,c,zone='C'): m.add([(x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1)],[(0,1,0)]*4,[(0,2,1),(0,3,2)],c,zone)
def tiles(m,x0,z0,x1,z1,y,nx,nz,col,seed=1,gap=.1,dep=.22,zone='C',skip=lambda x,z:False):
    """slabs with open joints; dark floor of the joints below"""
    g=np.random.default_rng(seed); X=np.linspace(x0,x1,nx+1); Z=np.linspace(z0,z1,nz+1)
    for i in range(nx):
        for j in range(nz):
            a,b,c,d=X[i]+gap,X[i+1]-gap,Z[j]+gap,Z[j+1]-gap
            if skip((a+b)/2,(c+d)/2): continue
            q=H(col)*g.uniform(.92,1.07); quad(m,a,c,b,d,y,q,zone)
def deck():
    m=M(); HX,HZ=(-9,9),(-15,3)
    for x0,x1,z0,z1,nx,nz in((-64,-9,-52,52,5,8),(9,64,-52,52,5,8),(-9,9,-52,-15,2,3),(-9,9,3,52,2,4)): tiles(m,x0,z0,x1,z1,12,nx,nz,CON,int(x0+z0)&7); quad(m,x0,z0,x1,z1,11.86,H(DK)*.9)
    # rails of the crawler, from the west ramp to the table
    for z in(-9.5,-2.5): m.box(-37,12,z,54,.14,1.1,ST,.04,zone='M'); [m.box(-37,12.02,z+s*.85,54,.16,.28,STD,.04,zone='M') for s in(-1,1)]
    # painted ring and keep-clear lines, sunk edge drains with grates
    m.lathe([(25,12.0),(25,12.16),(26,12.16),(26,12.0)],WH,56,(4,0,-6),zone='R'); m.lathe([(27,12.0),(27,12.16),(27.5,12.16),(27.5,12.0)],RED,56,(4,0,-6),zone='R')
    for s in(-1,1):
        m.box(0,12,s*49.2,121,.15,.5,YE,.03,zone='R'); m.box(s*61.2,12,0,.5,.15,98,YE,.03,zone='R'); m.box(0,12,s*46.6,118,.1,1.2,STD,.03,zone='M')
    [m.box(-58+i*4,12.02,s*46.6,.22,.16,1.3,ST,.02,zone='M') for i in range(30) for s in(-1,1)]
    # edge of the deck: lip all round
    for s in(-1,1): m.box(0,11,s*52.25,129,1.02,1.1,CON2,.14,zone='C'); m.box(s*64.25,11,0,1.1,1.02,103.6,CON2,.14,zone='C')
    # frame of the flame hole
    for s in(-1,1): m.box(0,11.1,-6+s*9.5,20.6,1.1,1,STD,.1,zone='M'); m.box(s*9.5,11.1,-6,1,1.1,18,STD,.1,zone='M')
    o=bake(m,7.5,5,.6,False,var=.07,scale=11)
    for z,(V,N,F,C) in o.items():
        d=np.hypot(V[:,0]-2,V[:,2]+6); t=np.arctan2(V[:,2]+6,V[:,0]-2); soot=np.exp(-(np.maximum(d-9,0)/(9+3*np.sin(t*7)+2*np.sin(t*13+1)))**1.3); C[:]=C*(1-.62*soot)[:,None]
    return o
def grate():
    """steel grating over the flame hole: bullets pass, people don't. 18 x 18, top y 0"""
    m=M(ground=False); [m.box(0,-.7,-9+i*2,18,.7,.34,ST,.05,zone='M') for i in range(1,9)]; [m.box(x,-1.6,0,.7,1,18,STD,.08,zone='M') for x in(-5.4,0,5.4)]; return bake(m,9,3,.4,False)
def wall(L):
    """side of the pad, y -3..11, looks to +z, plane of the wall z 0"""
    m=M(); n=max(2,round(L/8.7)); w=L/n; m.box(0,-3,.12,L,14,.24,CON,.02,zone='C')
    m.box(0,-3,.5,L,4.6,1.0,CON2,.16,zone='C'); m.box(0,9.7,.35,L,1.3,.7,CON2,.12,zone='C')
    for i in range(n+1): x=-L/2+w*i; x=min(max(x,-L/2+.8),L/2-.8); m.box(x,-3,.55,1.6,13.4,1.1,CON,.16,zone='C')
    for i in range(n):
        x=-L/2+w*(i+.5); m.box(x,2.3,.1,w-2.6,6.6,.5,H(CON)*(.95+.07*(i%3)),.12,zone='C'); [m.box(x+a,2.6+b,.4,.3,.3,.14,DK,.03) for a in(-w*.24,w*.24) for b in(1,4.6)]
        if i%3==1: m.box(x,3.2,.5,2.6,2.0,.5,STD,.08,zone='M'); [m.box(x,3.5+k*.45,.78,2.2,.2,.12,ST,.02,zone='M') for k in range(4)]
        if i%3==2: m.box(x,8.1,.7,1.1,.5,.9,STD,.08,zone='M'); m.box(x,7.95,.7,.8,.16,.6,'#ffe2a6',.03,None,'G')
    for y,r,c in((7.6,.26,'#b8583a'),(7.0,.2,ST)): m.tube([(-L/2,y,1.25),(L/2,y,1.25)],r,c,7,'M',cap=False)
    [m.box(-L/2+w*(i+.5)-w/4,6.5,.8,.25,1.6,1.1,STD,.04,zone='M') for i in range(n)]
    o=bake(m,7,5,.6,0.,var=.05,scale=18)
    for z,(V,N,F,C) in o.items():
        if z=='C': st=np.clip(n3(np.c_[V[:,0]*2.2,V[:,1]*.12,V[:,2]],3,4,2),0,1)*np.clip((V[:,1]+1)/10,0,1); C[:]=C*(1-.30*st)[:,None]*(1-.22*np.exp(-np.maximum(V[:,1],0)/1.6))[:,None]
    return o
def rampm(w,d,h):
    """climbs to -z like kit.ramp: foot at +d/2 y 0, top at -d/2 y h"""
    m=M(); L_=math.hypot(d,h); T=Rx(math.degrees(math.atan2(h,d))); n=round(L_/4.2); P=lambda x,y,s:np.array([x,y,s],float)@T.T+A(0,h/2,0)
    for i in range(n+1): # plates, the last one goes into the ground
        s=-L_/2+L_/n*(i+.5); q=P(0,-.5,s); m.box(q[0],q[1]-.5,q[2],w-1.8,.98,L_/n-.1,H(CON)*(.95+.08*((i*5)%3)/2),.04,T,'C')
    q=P(0,-1.1,2); m.box(q[0],q[1]-.5,q[2],w-1.9,1,L_+4,DK,.02,T,'C')
    for s in(-1,1):
        q=P(s*(w/2-.5),.1,1.5); m.box(q[0],q[1]-.75,q[2],1,1.7,L_+3,CON2,.12,T,'C'); q=P(s*(w/2-1.35),.0,0); m.box(q[0],q[1]-.05,q[2],.35,.16,L_-1,YE,.02,T,'R')
        V=[(s*(w/2-.25),-2.5,-d/2),(s*(w/2-.25),-2.5,d/2),(s*(w/2-.25),-.8,d/2),(s*(w/2-.25),h-.8,-d/2)]; m.add(V,[(s,0,0)]*4,[(0,1,2),(0,2,3)],CON,'C')
        for i in range(int(d//7)):
            z=-d/2+3.5+i*7; y=h*(.5-z/d)-.9; 
            if y>1.6: m.box(s*(w/2-.15),-2.5,z,.7,y+2.5,1.4,CON,.12,zone='C'); 
            if y>5: m.box(s*(w/2-.1),1,z+3.5,.5,min(y-3.6,5.5),4.2,H(CON)*.93,.1,zone='C')
    o=bake(m,6,5,.6,0.,var=.05,scale=18)
    V,N,F,C=o['C']; C[:]=C*(1-.2*np.exp(-np.maximum(V[:,1],0)/1.5))[:,None]; return o
def trenchside():
    """lining of the trench, 52 long, wall plane z 0, looks to +z, y -3..10"""
    m=M(); L=52; BR='#6e5f52'
    m.box(0,-3,.1,L,13,.2,BR,.02,zone='C')
    for i in range(13): # fire bricks, burnt
        for j in range(5): m.box(-26+4*(i+.5)+(1 if j%2 else -1)*0,-1.6+j*2.2,.24,3.86,2.06,.22,H(BR)*(.72+.42*((i*7+j*5)%5)/4),.07,zone='C')
    m.box(0,9.3,.4,L,.7,.8,STD,.08,zone='M'); m.tube([(-26,8.7,.7),(26,8.7,.7)],.34,'#a8512f',8,'M',cap=False)
    for i in range(6): x=-22+i*8.8; m.box(x,-3,.45,1.1,12.6,.9,CON2,.12,zone='C'); m.cyl(x+3,8.0,1.0,.2,.7,ST,8,'z',zone='M'); m.lathe([(.16,0),(.42,-.5),(.36,-.5),(.1,0)],ST,8,(x+3,8.4,1.0),zone='M')
    for x in(-17.6,0,17.6): m.box(x,6.2,.55,1.5,1.0,.7,STD,.1,zone='M'); m.box(x,6.35,.92,1.1,.66,.2,'#ffcf7a',.04,None,'G'); [m.box(x+q,6.1,1.1,.09,1.2,.09,ST,.02,zone='M') for q in(-.6,-.2,.2,.6)]
    o=bake(m,7,5,.55,0.,var=.06,scale=12)
    for z,(V,N,F,C) in o.items():
        if z!='G': C[:]=C*(1-.35*np.clip(n3(V*A(.6,1,1),7,3,2)+.35,0,1))[:,None]
    return o
def wing(s):
    """wing wall at the mouth of the trench: from (0,0) 26 long along +z, turned outwards; height 11 -> 2.4. s mirror"""
    m=M(); L=28; a=math.radians(17)*s
    P=lambda t,o:(math.sin(a)*t+math.cos(a)*o,math.cos(a)*t-math.sin(a)*o); g=[]
    n=7
    for i in range(n):
        t0,t1=L*i/n,L*(i+1)/n; h0,h1=11-8.6*(i/n)**1.0,11-8.6*((i+1)/n); 
        for o,sg in((-.9,-1),(.9,1)):
            p,q=P(t0,o),P(t1,o); nn=np.array([math.cos(a)*sg,0,-math.sin(a)*sg]); m.add([(p[0],-3,p[1]),(q[0],-3,q[1]),(q[0],h1,q[1]),(p[0],h0,p[1])],[nn]*4,[(0,1,2),(0,2,3)],H(CON)*(.93+.05*(i%3)),'C')
        p,q=P(t0-.05,0),P(t1+.05,0); m.bar((p[0],h0+.1,p[1]),(q[0],h1+.1,q[1]),2.5,CON2,'C',.8,.12)
        if i: p=P(t0,0); m.box(p[0],-3,p[1],2.3,h0+3-.2,1.1,CON2,.12,Ry(math.degrees(a)),'C')
    p=P(L-.4,0); m.box(p[0],-3,p[1],2.8,6.2,2.8,CON,.2,Ry(math.degrees(a)),'C'); o=bake(m,6,5,.6,0.,var=.05,scale=16); V,N,F,C=o['C']; C[:]=C*(1-.35*np.exp(-np.maximum(V[:,2],0)/9)*(1 if 1 else 0))[:,None]*(1-.18*np.exp(-np.maximum(V[:,1],0)/1.5))[:,None]; return o
def trenchtop():
    """beams under the deck slab over the trench, y 10 = underside, z along the trench"""
    m=M(ground=False); [m.box(0,-.06,z,20,.6,l,CON2,.0,zone='C') for z,l in((-33.5,37),(27.5,49))]; [m.box(0,-1.1,z,19.6,1.1,1.6,CON2,.12,zone='C') for z in(-47,-38,-29,-20,8,17,26,35,44)]; m.tube([(-3,-.75,-51),(-3,-.75,-17)],.4,ST,8,'M'); m.tube([(-3,-.75,5),(-3,-.75,51)],.4,ST,8,'M'); m.tube([(-4.4,-.7,-51),(-4.4,-.7,-17)],.25,'#b8583a',8,'M'); return bake(m,7,4,.5,False,var=.05,scale=14)
def deflector():
    """half flame deflector: curved steel at the trench wall (plane z 0, looks to +z), 18 long, 7.4 high"""
    m=M(); m.add([(-9,0,.1),(9,0,.1),(9,7.4,.1),(-9,7.4,.1)],[(0,0,1)]*4,[(0,1,2),(0,2,3)],'#2c2623','X'); n=8; pr=[(.3+3.4*(1-t)**2.4,7.4*t) for t in np.linspace(0,1,n+1)]
    for k in range(6):
        x0,x1=-9+3*k,-9+3*(k+1)
        for (z0,y0),(z1,y1) in zip(pr,pr[1:]): d=A(0,z0-z1,y1-y0); d=d/np.linalg.norm(d); m.add([(x0,y0,z0),(x1,y0,z0),(x1,y1,z1),(x0,y1,z1)],[(0,d[1],d[2])]*4,[(0,1,2),(0,2,3)],H('#7a6a5e')*(.8+.28*((k*3)%4)/3),'X')
        [m.cyl(x,y+.1,z,.12,.2,STD,6,'z',zone='M') for x in(x0+.4,x1-.4) for z,y in pr[1:-1:3]]
    for s in(-1,1): m.ext([(0,0),(3.7,0)]+[(z,y) for z,y in pr[1:]]+[(0,7.4)],.3,STD,'x',.04,(s*9.05,0,0),'M')
    m.box(0,7.3,.4,18.4,.4,.8,STD,.08,zone='M'); return bake(m,6,4,.6,0.,var=.06,scale=8)
def table():
    """launch table: 4 posts with hold-down arms, middle = rocket axis, y 0 = deck, engines hang between"""
    m=M()
    for sx in(-1,1):
        for sz in(-1,1):
            a=math.degrees(math.atan2(sx,sz)); T=Ry(a); r=9.9; P=lambda x,y,z:tuple(np.array([x,y,z],float)@T.T); B=lambda x,y,z,w,h,d,c,b=.15,zone='M':m.box(*P(x,y,z),w,h,d,c,b,T,zone)
            B(0,0,r+.6,4.6,.5,4.6,STD); B(0,.5,r+.4,3.0,4.2,2.6,'#c9a03a',.25); B(0,.5,r+2.1,1.2,3.2,1.2,STD); [B(s*1.62,.9,r+.4,.24,3.2,2.0,STD,.05) for s in(-1,1)]
            m.bar(P(0,4.4,r+.6),P(0,6.4,r-2.4),1.5,STD,'M'); B(0,5.7,r-2.6,2.2,1.0,1.4,ST); m.tube([P(1,1.2,r+1.6),P(1.2,3.4,r+2.4),P(.6,5.2,r+.6)],.16,'#b8583a',6,'M')
    for s in(-1,1): m.tube([(s*6.6,1.4,-9.6),(s*2,1.1,-10.6),(-s*2,1.1,-10.6)],.3,ST,7,'M')
    return bake(m,8,4,.6,0.,var=.05)
def rocket():
    """same outline as before: body r 8.5, 104 high, boosters at x +-12.1"""
    m=M(); W_='#eceae4'; K_='#2b2e34'; O_='#cf7b3c'; r=8.5
    # core stage: foam orange with ribs, white upper stage, long fairing
    m.lathe([(0,5.6),(6.6,5.6),(8.0,6.6),(8.5,8.4),(8.5,12)],K_,40); m.lathe([(r,12),(r,46)],O_,40,zone='P1'); m.lathe([(r,46),(r+.16,46.1),(r+.16,49.4),(r,49.5)],K_,40)
    for i in range(24): # stringers of the intertank
        a=i*math.pi/12; m.box(math.cos(a)*8.55,33.2,math.sin(a)*8.55,.3,5.6,.5,H(O_)*.92,.06,Ry(-math.degrees(a)),'P1')
    for y in(12.2,20,28,33,39,45.4): m.lathe([(r,y),(r+.17,y+.08),(r+.17,y+.42),(r,y+.5)],H(O_)*.84,40,zone='P1')
    m.lathe([(r,49.5),(r,68),(7.1,71)],W_,40); m.lathe([(r,52),(r+.1,52.05),(r+.1,53.3),(r,53.4)],'#2c5fa8',40); m.lathe([(r,54.2),(r+.1,54.25),(r+.1,54.7),(r,54.8)],RED,40)
    m.lathe([(7.1,71),(7.1,71.6),(6.6,71.8),(6.6,74)],K_,40); m.lathe([(6.6,74),(6.6,82),(6.3,86),(5.5,90.4),(4.3,94.4),(2.8,98),(1.5,100.6),(.7,102.4),(0,104)],W_,36); 
    for y in(78.4,): m.lathe([(6.6,y),(6.72,y+.05),(6.72,y+.45),(6.6,y+.5)],'#aab0b6',36)
    for a in(90,270): m.lathe([(6.62,74.2),(6.74,74.2),(6.74,82),(6.44,86),(5.64,90.4),(4.44,94.4),(2.94,98),(2.9,98)],'#c3c7cb',2,a0=a-1.2,a1=a+1.2)
    # tunnel for the cables, hatch
    m.box(0,12,r+.3,1.4,56,.9,W_,.25); m.box(-2.9,58,r-.35,2.4,3.4,.5,'#cfd3d6',.2)
    for i in range(4): # engines
        a=math.pi/4+i*math.pi/2; x,z=math.cos(a)*4.4,math.sin(a)*4.4; m.lathe([(.9,6),(1.1,4.8),(.9,4.4),(1.5,3.2),(2.2,1.4),(2.55,-.3),(2.4,-.3),(2.0,1.4),(1.2,3.4),(.7,4.4)],'#8b7a6c',20,(x,0,z),zone='M'); [m.lathe([(q,y),(q+.12,y+.05),(q+.12,y+.25),(q,y+.3)],'#5e5650',20,(x,0,z),zone='M') for q,y in((2.02,1.9),(1.55,3.0))]; m.tube([(x*.7,5.6,z*.7),(x*1.25,4.9,z*1.25),(x*1.12,4.2,z*1.12)],.25,ST,6,'M')
    for s in(-1,1): # boosters
        X=s*12.1; m.lathe([(0,2.8),(3.1,2.8),(3.5,3.6),(3.5,44.5),(3.4,47.6),(2.9,51.2),(2.1,54.2),(1.1,56.6),(0,57.6)],[W_]*9,28,(X,0,0)); m.lathe([(3.5,40.4),(3.6,40.45),(3.6,43.6),(3.5,43.7)],K_,28,(X,0,0)); m.lathe([(3.5,38.9),(3.58,38.95),(3.58,39.6),(3.5,39.7)],RED,28,(X,0,0))
        m.lathe([(1.1,3),(1.4,2.2),(2.5,.1),(2.3,.1),(1.0,2.6)],'#7a6c60',20,(X,0,0),zone='M'); m.lathe([(3.5,3.6),(3.75,3.6),(3.9,5.8),(3.5,6.6)],K_,28,(X,0,0))
        for y in(12,20.6,29.2): m.lathe([(3.5,y),(3.62,y+.05),(3.62,y+.5),(3.5,y+.55)],'#b4b8bc',28,(X,0,0))
        for y in(9.4,43): m.bar((s*8.2,y,0),(s*9.2,y,0),1.4,STD,'M'); [m.bar((s*8,y+.6,q*2.6),(s*9.6,y,q*1.4),.5,STD,'M') for q in(-1,1)]
        for a in(50,-50): T=Ry(-a if s>0 else 180-a); u=np.array([1,0,0])@T.T; m.ext([(0,0),(3.4,-2.2),(3.4,.8),(0,5.4)],.36,WH,'z',.1,(X+u[0]*3.3,4.6,u[2]*3.3),'R',T)
    o=bake(m,7,7,.45,-3.,var=.0)
    V,N,F,C=o['P1']; q=n3(V*A(1,.5,1),6,3,3); C[:]=np.clip(H(O_)*(C/np.maximum(H(O_),1e-3)).mean(1,keepdims=True)*(1+.13*q)[:,None],0,1); fr=np.clip(1-np.abs(V[:,1]-24)/7+.5*n3(V,5,9,2),0,1)[:,None]*.55; C[:]=C*(1-fr)+H('#efe6da')*fr
    o['R1']=o.pop('P1'); return o
def tower():
    """service tower 20 x 20, 104 high; rocket stands towards (-30, 18). Open floors, lift, stairs, 3 arms that end one stud before the rocket"""
    m=M(ground=False); c='#b5462a'; h=20; S=9.6; F_=[12.0*i for i in range(1,9)]
    for a in(-1,1):
        for b in(-1,1): m.box(a*S,0,b*S,1.5,103,1.5,c,.12,zone='M'); m.box(a*S,0,b*S,3,.7,3,STD,.1,zone='M')
    ys=[0]+F_
    for i,(y,Y) in enumerate(zip(ys,ys[1:]+[103])):
        for s in(-1,1): m.box(0,Y-.8,s*S,18,.9,.8,c,.08,zone='M'); m.box(s*S,Y-.8,0,.8,.9,18,c,.08,zone='M')
        for s in(-1,1): # X braces, two faces only full, so that it stays light
            d=1 if i%2 else -1; m.bar((-S*d,y+.3,s*S),(S*d,Y-.8,s*S),.42,c,'M'); m.bar((s*S,y+.3,-S*d),(s*S,Y-.8,S*d),.42,c,'M')
    for y in F_: # floors of grating: frame + bars, stairs in one half
        m.box(-3.4,y-.05,0,12,.28,18,'#7d858d',.05,zone='Q'); m.box(8,y-.05,0,2.4,.28,18,'#7d858d',.05,zone='Q')
        for s in(-1,1): [m.tube([(-9.4,y+q,s*9.4),(9.4,y+q,s*9.4)],.1,YE,5,'M',cap=False) for q in(1.6,3)]; [m.tube([(s*9.4,y+q,-9.4),(s*9.4,y+q,9.4)],.1,YE,5,'M',cap=False) for q in(1.6,3)]
    for i,y in enumerate([0]+F_[:-1]): # flights of stairs
        d=1 if i%2 else -1; m.bar((4.8,y+.2,-7*d),(4.8,y+11.9,7*d),3.2,'#8d959c','Q',.35); [m.tube([(4.8+q*1.7,y+3,-7*d),(4.8+q*1.7,y+14.6,7*d)],.09,YE,5,'M',cap=False) for q in(-1,1)]
    m.box(-4,0,-3,5,101,5,'#cfd2d2',.2,zone='M'); [m.box(-4,y+1.2,-.4,3,7,.3,STD,.06,zone='M') for y in[0]+F_[:-1]]; [m.box(-1.6,y+9.2,-.2,.7,.4,.4,'#ffe2a6',.05,None,'G') for y in[0]+F_[:-1]]
    # arms: axis from the tower towards the rocket
    u=np.array([-30,0,18.])/math.hypot(30,18); al=math.degrees(math.atan2(-u[2],u[0])); T=Ry(al); L0,L1=9.5,24.6
    for y,cc in((40,ST),(66,ST),(86,'#e6e3dc')):
        B=lambda a,yy,b,w,hh,d,co,bv=.1,z='M':m.box(*(np.array([a,y+yy,b],float)@T.T),w,hh,d,co,bv,T,z); mid=(L0+L1)/2; ln=L1-L0
        if y==86: # crew arm, closed, white room at the end
            B(mid-2,0,0,ln-4,.4,4,STD); B(mid-2,.4,-1.9,ln-4,5.6,.25,cc,.05); B(mid-2,.4,1.9,ln-4,2.2,.25,cc,.05); B(mid-2,5.0,1.9,ln-4,1.0,.25,cc,.05); B(mid-2,6,0,ln-4,.4,4.4,cc); B(L1-2.6,-.4,0,5,7.6,5.4,'#dedbd3',.3); B(L1-.2,1,0,.6,5,3.4,STD,.2); [B(L0+2+i*4,2.6,1.9,.25,2.4,.3,STD,.04) for i in range(3)]
        else:
            for b in(-1.5,1.5):
                for yy in(0,4): p=np.array([L0,y+yy,b])@T.T; q=np.array([L1-1.6,y+yy,b])@T.T; m.bar(p,q,.5,cc,'M')
                k=5
                for i in range(k): p=np.array([L0+(ln-1.6)*i/k,y+(0 if i%2 else 4),b])@T.T; q=np.array([L0+(ln-1.6)*(i+1)/k,y+(4 if i%2 else 0),b])@T.T; m.bar(p,q,.28,cc,'M')
            B(mid,-.1,0,ln-2,.3,2.6,'#7d858d',.04,'Q'); B(L1-1,-.6,0,1.6,5.4,4,'#c9a03a',.25); [m.tube([np.array([L0,y+5,q])@T.T,np.array([mid,y+3.2,q])@T.T,np.array([L1-2,y+4.6,q])@T.T],.3,['#2f3338','#b8583a','#dfe2e4'][k_],8,'M') for k_,q in enumerate((-.9,0,.9))]
        p=np.array([L0,y+11,0])@T.T; q=np.array([mid+3,y+4.4 if y!=86 else y+6.4,0])@T.T; m.tube([p,q],.14,STD,5,'M')
    # top: hammerhead crane, mast, beacons
    m.box(0,102.4,0,21.6,1.0,21.6,STD,.15,zone='M'); [m.tube([(s*10.4,103.4+q,-10.4),(s*10.4,103.4+q,10.4)],.1,YE,5,'M') for s in(-1,1) for q in(1.5,3)]; m.box(3,103.4,-4,7,6,8,'#d9d5cc',.2,zone='M'); m.box(3,109.4,-4,8,.6,9,STD,.1,zone='M'); m.box(-4,103.4,4,2.6,8,2.6,'#c9a03a',.15,zone='M')
    p=np.array([-12,112,6]); m.bar((3,112,1.8),(-22,112,14.8),1.3,'#c9a03a','M',1.0); m.tube([(-4,118,5.4),(-20,112.6,13.8)],.12,STD,5,'M'); m.tube([(-4,118,5.4),(3,112.6,1.8)],.12,STD,5,'M'); m.bar((-4,111,5.4),(-4,118.4,5.4),.7,'#c9a03a','M'); m.tube([(-19,112,13.3),(-19,104.5,13.3)],.1,STD,5,'M'); m.box(-19,103.2,13.3,1.4,1.4,1.0,'#c9a03a',.15,zone='M')
    m.cyl(8,103.4,8,.32,25,'#dfe2e4',8,zone='M'); m.cyl(8,128.2,8,.55,1,'#ff5a4a',10,zone='G'); return bake(m,14,6,.4,False,back=False)
def handrail(L):
    m=M(); n=max(1,round(L/6.5)); [m.cyl(-L/2+.15+(L-.3)*i/n,0,0,.15,3.1,YE,7,zone='M',b=.03) for i in range(n+1)]; [m.tube([(-L/2,y,0),(L/2,y,0)],r,YE,7,'M') for y,r in((3.1,.17),(1.7,.11))]; m.box(0,.05,0,L,.55,.14,YE,.03,zone='M'); return bake(m,20,2,.3,0.,var=0)
MAKE={'SoftPadDeck':deck,'SoftPadGrate':grate,'SoftPadWall54':lambda:wall(54),'SoftPadWall104':lambda:wall(104),'SoftPadRampW':lambda:rampm(26,44,12),'SoftPadRampE':lambda:rampm(20,40,12),'SoftPadRampN':lambda:rampm(18,40,12),'SoftTrenchSide':trenchside,'SoftTrenchWingA':lambda:wing(1),'SoftTrenchWingB':lambda:wing(-1),'SoftTrenchTop':trenchtop,'SoftFlameDeflector':deflector,'SoftLaunchTable':table,'SoftRocketV6':rocket,'SoftTowerV6':tower,'SoftRail13':lambda:handrail(13)}
if __name__=='__main__': save('/root/v6/rocket_base',MAKE,sys.argv[1:])
