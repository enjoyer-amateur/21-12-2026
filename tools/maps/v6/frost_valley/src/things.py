"""Second part of the built things of Frost Valley"""
from wood import *
W1,W2,W3='#8a5c38','#a4744a','#6e4a2d'
def beam(m,a,b,w,c=W1,h=None,z='W'): m.bar(a,b,w,c,z,h,min(.1,w*.2))
# --- bridges, along x, 40 long, floor at 0 ---------------------------------------------------------------------
@reg('LogBridge')
def _(m):
    for z in(-3.6,0,3.6): logx(m,(-20.5,-1.5,z),(20.5,-1.5,z),.8,sh(W1,.8+.06*z),9)
    n=30
    for i in range(n): x=-19.7+i*39.4/(n-1); m.box(x,-.62,.12*math.sin(i*3),1.27,.5,9.6+.5*math.sin(i*7),sh(W2,.84+.22*((i*7)%5)/4),.07,zone='W')
    for s in(-1,1):
        for x in(-18,-6,6,18): m.cyl(x,-1.6,s*4.5,.42,5.0,W1,8,zone='W',b=.08); beam(m,(x,-.4,s*4.5),(x,-2.4,s*2.2),.5,W3)
        logx(m,(-19.4,2.9,s*4.5),(19.4,2.9,s*4.5),.36,W2,7); logx(m,(-19.0,1.5,s*4.5),(19.0,1.5,s*4.5),.26,W1,6)
        snowcap(m,0,3.16,s*4.5,37,.7,.35,seed=s); [snowcap(m,x,3.38,s*4.5,1.0,1.0,.35) for x in(-18,-6,6,18)]; snowcap(m,0,-.12,s*4.25,38,.9,.32,seed=3+s)
        m.box(s*19.6,-9,0,3.4,7.7,10.4,'#7b8593',.35,zone='K'); m.box(s*18.4,-10,0,2.4,4.4,11.2,'#6c7684',.4,zone='K')
    for s in(-1,1): [beam(m,(s*17.4,-6,z),(s*9,-2.1,z),.8,W3) for z in(-3.4,3.4)]
@reg('ArchBridge')
def _(m):
    r_=np.random.default_rng(2); C_='#8a94a2'; x=np.linspace(-20.5,20.5,28); y0=lambda x:.0*x
    for s in(-1,1): # wall with an arch: stones in a ring, blocks above
        a=np.linspace(math.radians(8),math.radians(172),16); R1=13.6
        P=lambda q,r:np.array([-math.cos(q)*r,-10.2+math.sin(q)*(r-4.4),0])
        for i in range(15):
            q=(a[i]+a[i+1])/2; c=(P(a[i],R1+.9)+P(a[i+1],R1+.9))/2; t=P(a[i+1],R1+.9)-P(a[i],R1+.9); an=math.degrees(math.atan2(t[1],t[0])); m.box(c[0],c[1]-.85,s*7.6,np.linalg.norm(t)*.98,1.7,1.7,sh('#99a2ae',r_.uniform(.9,1.1)),.14,Rz(an),'K')
        for row in range(6):
            yy=-9+row*1.45
            for i in range(17):
                xx=-20+i*2.5+(1.25 if row%2 else 0); inn=-10.2+math.sqrt(max(0,1-(xx/(R1+1.7))**2))*(R1+1.7-4.4)
                if abs(xx)<R1+1.9 and yy<inn: continue
                m.box(xx,yy,s*7.45,2.44,1.4,1.5,sh(C_,r_.uniform(.84,1.08)),.12,zone='K')
        for i in range(16): m.box(-19.2+i*2.56,-.2,s*7.2,2.5,3.2+.12*math.sin(i*3),1.6,sh(C_,r_.uniform(.86,1.1)),.18,zone='K')
        for i in range(9): m.box(-18.2+i*4.55,2.98,s*7.2,4.5,.5,2.1,sh('#a3acb8',r_.uniform(.93,1.06)),.1,zone='K')
        snowcap(m,0,3.46,s*7.2,40,2.0,.55,seed=s); m.box(0,-.05,s*5.95,40,.18,1.0,'#dfe8f1',.05,zone='S')
    for s in(-1,1): # mortar behind the stones
        xx=np.linspace(-20.5,20.5,40); lo=np.where(abs(xx)<15.2,-10.2+np.sqrt(np.clip(1-(xx/15.3)**2,0,1))*10.9,-10); P=np.stack([np.stack([xx,lo,0*xx+s*6.9],-1),np.stack([xx,0*xx-.1,0*xx+s*6.9],-1)]); put(m,face(quads(P),np.array([0,0,s])),base='#59626e',snow=None,seed=3)
    # vault below, road above
    n=18; a=np.linspace(0,np.pi,n); u=np.array([[(-math.cos(q)*(R1:=13.7),-10.2+math.sin(q)*(13.7-4.4),z) for z in(-6.9,-2.3,2.3,6.9)] for q in a]); P_=quads(u); put(m,face(P_,-(P_.mean(1)-[0,-9,0])*[1,1,0]),base='#69727f',snow=None,seed=4); m.box(0,-1.35,0,40.6,1.3,14,'#7a8492',.1,zone='U')
    for s in(-1,1): m.box(s*17.8,-10,0,6.2,8.7,14.4,'#76808e',.3,zone='K')
    for i in range(9): m.box(-18+i*4.5,-.12,(i%3-1)*3.2,3.4,.16,3.6+i%2,'#7e8794',.06,zone='U')
# --- waterfall ----------------------------------------------------------------------------------------------------
@model_('IceFall')
def _():
    m=M(ground=False); m.fix=False; g=np.random.default_rng(3)
    for k,(hw_,z0,seed) in enumerate(((13.5,0,1),(9,2.4,5))): # two curtains of frozen columns
        u=np.linspace(-1,1,54 if k==0 else 38); y=np.r_[np.linspace(-9,30.5 if k==0 else 18,17),]; G_=[]
        for i,yy in enumerate(y):
            t=(yy+9)/(y[-1]+9); w=hw_*(1.16-.32*t); x=u*w; c=np.abs(np.sin(x*1.15+seed+.5*np.sin(yy*.12+x)))**.55*1.3+np.abs(np.sin(x*2.9+seed*2))*.45; bul=1.8*math.sin(t*9+seed)*.35+2.2*(1-t)**2; G_.append(np.stack([x,0*x+yy+.6*np.sin(x*.8)*(i in(0,)),z0+(c+bul+1.6*fb(np.stack([x,0*x+yy,0*x],-1),.13,seed))*(1-abs(u)**6)-abs(u)**6*2],-1))
        G_.append(G_[-1]+[0,1.0,-1.6]); G_.append(G_[-1]+[0,.2,-5]); P=face(quads(np.array(G_)),np.array([0,.4,1.])); N,_=normals(P,60); Q=P.reshape(-1,3); v=np.clip((Q[:,1]+9)/40,0,1); w_=np.abs(np.sin(Q[:,0]*1.15+seed+.5*np.sin(Q[:,1]*.12+Q[:,0])))**.6; col=H('#6fa9cf')*(1-w_)[:,None]+H('#d8edf8')*w_[:,None]; col=col*(.86+.2*v)[:,None]; up=N.reshape(-1,3)[:,1]>.62; col[up]=H(SNOW); m.z.setdefault('I',[]).append((Q,N.reshape(-1,3),np.arange(len(Q)).reshape(-1,3),np.clip(col,0,1)))
    for i in range(16): x=g.uniform(-15,15); r=g.uniform(1,2.4); m.lathe([(r*1.2,-1),(r,1.2),(r*.6,2.4*g.uniform(.7,1.6)),(0,3.2)],'#cfe6f5',9,(x,-8.6,5.4+g.uniform(-1.5,2.5)+(1-abs(x)/15)*2.2),zone='I')
    return m.done(dist=6,k=.5)
FX=lambda x:-192-5*np.cos(np.asarray(x)*.05)+abs(np.asarray(x))*.035
for i,(a,b) in enumerate(((-96,-48),(-50,-9.5),(9.5,50),(48,96))): MAKE[f'MeshFallCliff{i}']=lambda a=a,b=b,i=i:rockm(loc(wall([(x,float(FX(x))) for x in np.linspace(a,b,12)][::1],-9.6 if i in(1,2) else -2,10,seed=61+i,cap=99,ends='a' if i==0 else 'b' if i==3 else '',step=2.6,relief=3.6,lip=6,back=4,block=(9,5.6)),0,-190),seed=61+i,ground=False,dist=9)
@reg('IceSlabs')
def _(m):
    g=np.random.default_rng(5)
    for i in range(11): w,d=g.uniform(4,9),g.uniform(3,6); x=(i-5)*3.0+g.uniform(-1,1); T=Ry(g.uniform(-60,60))@Rx(g.uniform(-34,-12))@Rz(g.uniform(-18,18)); y=g.uniform(-.8,1.2); m.box(x,y,g.uniform(-2.4,2.4),w,.9,d,sh('#a9d2ea',g.uniform(.9,1.1)),.14,T,'I'); snowcap(m,x+T[0,1]*.5,y+.9*T[1,1]+.42,g.uniform(-.1,.1),w*.0+.1,.1) if 0 else None
    logx(m,(-15,1.6,1.4),(3,3.0,-.8),.9,W3,9); logx(m,(2,1.2,2.6),(16,2.6,.4),.8,W1,9); m.box(7,-.8,-1,9,2.2,5,'#8fc0dd',.3,Ry(20),'I'); m.box(-8,-.8,-1.4,8,2.0,5,'#97c6e1',.3,Ry(-14),'I')
# --- watch tower: floor at 16, ladder on the west side (gap z +-2.5) -----------------------------------------------
@reg('Lookout',dist=6)
def _(m):
    for a in(-1,1):
        for b in(-1,1): logx(m,(a*8.6,-1.2,b*8.6),(a*7.0,26.6,b*7.0),.72,sh(W1,.86),9); m.box(a*8.6,-1.4,b*8.6,2.6,2.0,2.6,'#7b8593',.4,zone='K')
    for s in(-1,1):
        for k in(-1,1): logx(m,(-8*k,.8,s*8.5),(7.5*k,14.6,s*7.75),.36,W1,7); logx(m,(s*8.5,.8,-8*k),(s*7.75,14.6,7.5*k),.36,W1,7)
        logx(m,(-8.8,7.4,s*8.2),(8.8,7.4,s*8.2),.42,W2,7); logx(m,(s*8.2,7.7,-8.8),(s*8.2,7.7,8.8),.42,W2,7); logx(m,(-9.4,14.7,s*7.6),(9.4,14.7,s*7.6),.5,W1,8)
    for i in range(11): m.box(0,15.4,-7.9+i*1.58,17.4,.6,1.5,sh(W2,.86+.2*((i*3)%4)/3),.06,zone='W')
    def par(x,z,w,T):
        for i in range(3): c=np.array([x,16.5+i*1.12,z]); a=T@np.array([w/2,0,0]); logx(m,c-a,c+a,.55,sh(W1,.9+.1*(i%2)),8)
        p=np.array([x,19.55,z]); snowcap(m,p[0],19.7,p[2],w,1.0,.35,T)
    par(0,-7.6,16,np.eye(3)); par(0,7.6,16,np.eye(3)); par(7.6,0,14.6,Ry(90)); par(-7.6,-5,5,Ry(90)); par(-7.6,5,5,Ry(90))
    for s in(-1,1): logx(m,(-8,26.4,s*7.2),(8,26.4,s*7.2),.5,W1,8); logx(m,(s*7.2,26.6,-8),(s*7.2,26.6,8),.5,W1,8)
    for a in range(4): # hipped roof
        T=Ry(90*a); L=[(-10.6,26.2,10.6),(10.6,26.2,10.6),(0,33.2,0)]; P=np.array([L])@T.T; n=np.cross(P[0,1]-P[0,0],P[0,2]-P[0,0]); n/=np.linalg.norm(n); m.add(P[0]-n*.1,np.repeat(-n[None],3,0),[(0,2,1)],sh(W3,.95),'W'); m.box(*(T@np.array([0,0,10.55])+np.array([0,25.7,0])),21.2,.7,.35,W2,.06,T,'W')
        nn=6; R_=[]
        for i in range(nn+1):
            t=i/nn; w=10.75*(1-t)+.05; y=26.2+7*t+.95*(1-(1-t)**8)+.15*math.sin(i*2+a); R_.append([(u*w,y-.25*abs(u)**6,w) for u in np.linspace(-1,1,7)])
        m.sheet((np.array(R_)@T.T)[::-1],SNOW,'S')
    m.cyl(0,23.6,0,.6,1.4,'#ffd68c',10,zone='G'); m.cyl(0,25,0,.8,.3,DK,10); m.box(0,25,0,.12,1.6,.12,DK,.02); m.box(4.6,16,-4.8,3.4,2.4,2.2,W2,.12,zone='W'); m.cyl(-4.8,16,5,.9,2.2,'#7a4e2c',12,zone='W'); m.tube([(5,18.6,-4.9),(5.6,20.2,-5.6)],.22,DK,8)
# --- mine tower on the hill: 12 x 12 at the foot, wheel at 27 ------------------------------------------------------
@reg('Headframe',dist=7)
def _(m):
    for a in(-1,1):
        for b in(-1,1): beam(m,(a*6,-1.6,b*5),(a*2.6,27,b*2.8),1.3,W1)
        beam(m,(a*2.6,25,2.6),(a*4.4,-1.4,17),1.3,W3)
        for y,k in((6,.79),(13,.55),(20,.30)):
            wx,wz=2.6+3.4*k,2.8+2.2*k; beam(m,(-wx,y,a*wz),(wx,y,a*wz),.85,W2); beam(m,(a*wx,y+.4,-wz),(a*wx,y+.4,wz),.85,W2)
        for (y0,k0),(y1,k1) in(((0,1),(6,.79)),((6,.79),(13,.55)),((13,.55),(20,.30))): beam(m,(-(2.6+3.4*k0),y0+.5,a*(2.8+2.2*k0)),(2.6+3.4*k1,y1,a*(2.8+2.2*k1)),.55,W3); beam(m,(a*(2.6+3.4*k0),y0+.5,-(2.8+2.2*k0)),(a*(2.6+3.4*k1),y1,2.8+2.2*k1),.55,W3)
    m.box(0,26.6,0,8.4,.7,9.4,W2,.1,zone='W'); snowcap(m,0,27.28,-3.6,8.2,2,.5); 
    for x in(-1.7,1.7): beam(m,(x,27.2,-1.8),(x*.55,31.4,0),.6,W1); beam(m,(x,27.2,1.8),(x*.55,31.4,0),.6,W1)
    m.lathe([(2.9,-.28),(3.3,-.28),(3.3,-.1),(3.05,0),(3.3,.1),(3.3,.28),(2.9,.28)],'#7c3a2c',22,(0,31.3,0),'x','X'); m.cyl(-1.2,31.3,0,.35,2.4,IRON,10,'x','M'); [m.bar((0,31.3+.3*math.cos(q),.3*math.sin(q)),(0,31.3+3*math.cos(q),3*math.sin(q)),.2,'#7c3a2c','X') for q in np.arange(8)*math.pi/4]
    m.tube([(0,31.3,-3.2),(0,2.2,-2.8)],.09,DK,5); m.tube([(0,33.6,2.2),(0,5,13)],.09,DK,5)
    m.box(0,-1,-2.6,5.6,1.8,5.2,'#767d88',.2,zone='C'); m.box(0,.8,-2.6,4.4,.12,4.0,'#20242a',.02); [m.box(x,.8,-2.6,.35,2.6,4.8,W2,.08,zone='W') for x in(-2.7,2.7)]; m.lathe([(1.3,0),(1.6,2.2),(1.65,2.4),(1.35,2.4)],'#6a5244',12,(0,2.6,-2.6),zone='W'); m.tube([(-1.5,4.8,-2.6),(0,6.6,-2.6),(1.5,4.8,-2.6)],.1,IRON,6)
    # winch house
    m.box(0,-1.5,16,11,1.7,8.4,'#6f7987',.2,zone='K')
    for i in range(6): logx(m,(-5.4,.7+i*1.2,12.2),(5.4,.7+i*1.2,12.2),.62,sh(W1,.9+.08*(i%2)),7) if i>4 else [logx(m,(s*5.4,.7+i*1.2,12.2),(s*2.2,.7+i*1.2,12.2),.62,sh(W1,.9+.08*(i%2)),7) for s in(-1,1)]
    for i in range(6): logx(m,(-5.4,.7+i*1.2,19.8),(5.4,.7+i*1.2,19.8),.62,sh(W1,.95-.08*(i%2)),7); [logx(m,(s*5.2,.7+i*1.2,11.8),(s*5.2,.7+i*1.2,20.2),.62,sh(W1,.9+.08*(i%2)),7) for s in(-1,1)]
    m.box(0,.2,16,10,.12,7.6,W2,.02,zone='W'); T=Rx(17); m.box(0,8.3,16,13,.45,11.4,W3,.06,T,'W'); snowcap(m,0,8.95,16,13.2,11.6,.8,T,2); m.lathe([(0,-1.8),(1.3,-1.8),(1.3,-1.5),(.8,-1.4),(.8,1.4),(1.3,1.5),(1.3,1.8),(0,1.8)],'#7c3a2c',14,(0,2.6,16.6),'x','X'); m.box(3.4,.3,17,1.8,2.6,2.4,'#4f6f5f',.2)
def cart(m,load=True,tip=False):
    T=Rx(0); m.S=[]
    for s in(-1,1): m.box(0,.75,s*1.25,5.4,.45,.4,IRON,.06,zone='M'); [m.lathe([(0,-.12),(.72,-.12),(.72,.05),(.85,.05),(.85,.16),(0,.16)],'#5d646e',12,(x,.75,s*1.55),'z','M') for x in(-1.7,1.7)]
    w0,w1,d0,d1,h=2.2,2.9,1.15,1.7,2.7; R_=[[(-w0,1.3,-d0),(w0,1.3,-d0),(w0,1.3,d0),(-w0,1.3,d0)],[(-w1,1.3+h,-d1),(w1,1.3+h,-d1),(w1,1.3+h,d1),(-w1,1.3+h,d1)]]
    for i in range(4):
        j=(i+1)%4; q=[R_[0][i],R_[0][j],R_[1][j],R_[1][i]]; V=np.array(q,float); n=np.cross(V[1]-V[0],V[3]-V[0]); n/=np.linalg.norm(n); n=n*np.sign(n@(V.mean(0)-[0,2.6,0])); m.add(V,np.repeat(n[None],4,0),[(0,1,2),(0,2,3)],'#8a4f35','X'); m.add(V-n*.18,np.repeat(-n[None],4,0),[(0,1,2),(0,2,3)],'#6a3d2b','X'); m.bar(tuple(V[2]),tuple(V[3]),.3,'#9a5c3e','X'); m.bar(tuple(V[0]+n*.05),tuple(V[3]+n*.05),.24,IRON,'M')
    m.box(0,1.15,0,4.6,.2,2.5,'#6a3d2b',.03,zone='X'); [m.box(s*3.0,1.0,0,.7,.4,.8,IRON,.08,zone='M') for s in(-1,1)]
    if load: put(m,np.concatenate([boulder((2.3,1.7,2.1),70+i,tris=60)+[x,y,z] for i,(x,y,z) in enumerate(((-1.6,3.6,.2),(.2,3.8,-.4),(1.7,3.6,.3),(-.5,4.3,.4),(.9,4.4,-.2)))]),base='#6d7480',snow=None,seed=2)
MAKE['OreCart']=mk(lambda m:cart(m),dist=3); MAKE['OreCartEmpty']=mk(lambda m:cart(m,False),dist=3)
@reg('SoftRails')
def _(m): # 16 long along x
    [m.box(-7+i*2.8,-.12,.1*math.sin(i*5),1.0,.3,5.4,sh(W3,.85+.1*(i%3)),.05,zone='W') for i in range(6)]
    for z in(-1.8,1.8): m.box(0,.16,z,16,.3,.28,'#a4adb8',.04,zone='M')
@reg('BufferStop')
def _(m):
    for z in(-1.8,1.8): beam(m,(0,-1,z),(0,3.4,z),.9,W1); beam(m,(2.8,-.6,z),(0,2.8,z),.7,W3)
    m.box(-.3,2.2,0,.8,1.2,6,'#a33a2c',.12,zone='W'); snowcap(m,-.2,3.4,0,1.1,6.0,.4)
if __name__=='__main__': main()
