"""Third set: start platform, corner towers, Hall of Fame, Coin Bank, closed practice range, lamp, bench, fountain, fence."""
from build2 import *
NAVY,NAVY2,NAVY3,GOLD,ICE='#1f2747','#2c3764','#3b4a80','#ffc83a','#e9eef9'
def rsq(a,r,n=7): # rounded square, half side a
    o=[]
    for sx,sz,t0 in((1,1,0),(-1,1,90),(-1,-1,180),(1,-1,270)): o+=[(sx*(a-r)+r*math.cos(math.radians(t0+t)),sz*(a-r)+r*math.sin(math.radians(t0+t))) for t in np.linspace(0,90,n)]
    return o
def rrect(w,h,r,n=5,cx=0,cy=0):
    o=[]
    for sx,sy,t0 in((1,1,0),(-1,1,90),(-1,-1,180),(1,-1,270)): o+=[(cx+sx*(w/2-r)+r*math.cos(math.radians(t0+t)),cy+sy*(h/2-r)+r*math.sin(math.radians(t0+t))) for t in np.linspace(0,90,n)]
    return o
def plan(p,P,y0,y1,zone,col,bevel=.1,**k): p.loft([[A(x,y,z) for x,z in P] for y in(y0,y1)],zone,col,bevel,**k)
def ringband(p,P,d0,d1,y0,y1,zone,col,bevel=.06): p.loft([[A(x,y,z) for x,z in off(np.array(P),d)] for d,y in((d0,y0),(d1,y0),(d1,y1),(d0,y1))],zone,col,bevel,closed=True)
PADA,PADR=27,12
SLOTS=[(s*17.5,(i-2)*7.9,0) for s in(-1,1) for i in range(5)]
def pad():
    p=Part(); P=rsq(PADA,PADR)
    plan(p,off(np.array(P),3.4),-.5,.62,'Plain',NAVY,.16); plan(p,off(np.array(P),1.9),.3,1.0,'Plain',NAVY3,.12); plan(p,off(np.array(P),1.05),.8,1.08,'Plain',NAVY,.05); plan(p,P,.8,1.3,'Plain','#dfe6f6',.08)
    # big smooth plates on top, narrow gaps between them
    k=5; s=2*PADA/k
    from shapely.geometry import Polygon,box as sb
    S=Polygon(P).buffer(-.7,16)
    for i in range(k):
        for j in range(k):
            c=sb(-PADA+i*s+.14,-PADA+j*s+.14,-PADA+(i+1)*s-.14,-PADA+(j+1)*s-.14).intersection(S).simplify(.02)
            if c.is_empty or c.area<2: continue
            plan(p,list(c.exterior.coords)[:-1],1.1,1.44,'Plain',('#46558c','#3f4d82')[(i+j)%2],.07)
    # target in the middle: rings with a cross, flat inlays, each one clearly higher than the one below
    for r0,r1,y,c in((9.0,10.0,1.66,'#dfe6f6'),(0,7.8,1.62,NAVY),(5.4,6.6,1.78,'#46b4ff'),(0,1.5,1.94,'#ff4d61')): p.lathe([(r0,1.3),(r1,1.3),(r1,y),(r0,y)],'Plain',c,64,.05) if r0 else p.lathe([(0,1.3),(r1,1.3),(r1,y),(0,y)],'Plain',c,64,.05,closed=False,cap=(0,0))
    for a in range(4): T=Ry(90*a); p.slab([(-.42,2.4),(.42,2.4),(.42,12.2),(-.42,12.2)],0,.2,'Plain','#46b4ff',T=T@Rx(90),at=(0,1.98,0),bevel=.04)
    for x,z,a in SLOTS: # sockets, the game lights the plates in them
        T=Ry(-a); p.slab(rrect(6.6,6.6,1.5),-.3,.2,'Plain',NAVY,T=T@Rx(-90),at=(x,1.46,z),bevel=.05)
    for d,y in((3.4,.62),(1.9,1.0),(0,1.44)):
        h=PADA+d; c=PADA-PADR; g=(c*math.sqrt(2)+PADR+d); p.block(0,-1,0,2*h,y+1,2*c); p.block(0,-1,0,2*c,y+1,2*h); [p.block(0,-1,0,2*g*.985,y+1,11,Ry(q)) for q in(45,-45)]; [p.block(0,-1,0,2*g*.95,y+1,20,Ry(q)) for q in(45,-45)]
    return p
def edge(): p=Part(); P=rsq(PADA,PADR); ringband(p,P,2.05,2.75,.9,1.2,'Ring','#ffffff',.05); return p
def slot(): p=Part(); p.slab(rrect(5.8,5.8,1.2),0,.3,'Ring','#ffffff',T=Rx(-90),bevel=.06); return p
def tower():
    p=Part(); p.loft([[A(r*math.sin(a),y,r*math.cos(a)) for a in np.linspace(0,2*math.pi,9)[:-1]] for r,y in((3.0,-.4),(3.0,.7),(2.6,1.0))],'Plain',NAVY,.12,ang=30); p.loft([[A(r*math.sin(a),y,r*math.cos(a)) for a in np.linspace(0,2*math.pi,9)[:-1]] for r,y in((2.2,.9),(2.2,1.6),(1.8,1.9))],'Plain',NAVY3,.1,ang=30)
    for s in(-1,1): # two blades that lean to the platform, a line of light between them
        L=[(-1.5,1.7),(1.1,1.7),(1.5,6),(2.6,12.6),(1.9,14.2),(.3,13.2),(-.9,7)]; p.slab(L,.42,1.05,'Plain','#f3f6fc',T=Ry(0),at=(0,0,0),bevel=.14) if s>0 else p.slab(L,-1.05,-.42,'Plain','#f3f6fc',bevel=.14)
        L2=[(-1.1,2.2),(.8,2.2),(1.2,6),(1.9,10.6),(1.2,10.8),(-.5,7)]; p.slab(L2,1.05,1.2,'Plain',NAVY2,bevel=.05) if s>0 else p.slab(L2,-1.2,-1.05,'Plain',NAVY2,bevel=.05)
    p.slab([(-1.2,1.8),(.8,1.8),(1.2,6),(2.25,12.5),(1.75,13.6),(.55,12.8),(-.6,7)],-.44,.44,'Strip','#ffffff',bevel=0,edge=1)
    p.block(0,0,0,4.2,2,4.2); p.block(.5,1.5,0,3.4,12.5,2.4); return p
def hexa(r,ph=30): return [(r*math.sin(math.radians(ph+60*i)),r*math.cos(math.radians(ph+60*i))) for i in range(6)]
def bigcup(p,x,y,z,s):
    G,G2='#ffc83a','#ffdf7a'; at=(x,y,z); L=lambda pr,c,n=40,b=.0:p.lathe([(r*s,h*s) for r,h in pr],'Gold',c,n,b,at=at,closed=False,cap=(0,0),ang=50)
    L([(0,0),(2.5,0),(2.5,.5),(2.1,.8),(1.0,1.2),(.62,1.9),(.55,2.7),(.85,3.2),(.62,3.6),(1.1,4.0),(2.2,4.8),(3.0,6.3),(3.35,8.6),(3.4,9.6),(3.65,9.75),(3.65,10.1),(3.2,10.1),(3.1,8.8),(2.6,6.8),(0,5.6)],G)
    for q in(-1,1):
        P=[A(q*3.2*s,9.0*s,0),A(q*4.7*s,9.3*s,0),A(q*5.3*s,8.0*s,0),A(q*4.7*s,6.5*s,0),A(q*3.4*s,5.7*s,0),A(q*2.4*s,5.3*s,0)]; pipe_=curve(np.array(P),5); t=np.gradient(pipe_,axis=0); t/=np.linalg.norm(t,axis=1,keepdims=True); R=[]
        for c,d in zip(pipe_,t): e=np.cross(d,[0,0,1]); e/=np.linalg.norm(e); R.append([c+s*(.42*math.cos(a)*e+.34*math.sin(a)*A(0,0,1)) for a in np.arange(12)*2*math.pi/12]) # fat round handles
        p.loft(R,'Gold',G2,0,at=at,grid=False,ang=60)
    p.slab(star(1.55*s),0,.35*s,'Gold','#fff0b8',at=(x,y+7.3*s,z+3.0*s),bevel=.08)
def truss(p,a,b,w,col=STEEL):
    """square lattice beam from a to b"""
    a,b=A(*a),A(*b); d=b-a; L=np.linalg.norm(d); d/=L; u=A(0,0,1) if abs(d[2])<.9 else A(1,0,0); v=np.cross(d,u); v/=np.linalg.norm(v); C=[(-1,-1),(1,-1),(1,1),(-1,1)]; r=.2
    def bar(q0,q1,r):
        e=q1-q0; l=np.linalg.norm(e); e/=l; f=np.cross(e,[.3,.9,.2]); f/=np.linalg.norm(f); g=np.cross(e,f); p.loft([[q+r*(math.cos(t)*f+math.sin(t)*g) for t in np.arange(6)*math.pi/3] for q in(q0,q1)],'Metal',col,0,grid=False,ang=70)
    for i,j in C: o=(u*i+v*j)*w/2; bar(a+o,b+o,r)
    n=max(2,round(L/w)); 
    for k in range(n):
        for (i,j),(i2,j2) in zip(C,C[1:]+C[:1]): q0=a+d*L*k/n+(u*i+v*j)*w/2; q1=a+d*L*(k+1)/n+(u*i2+v*j2)*w/2; bar(q0,q1,.12) if k%2==0 else bar(a+d*L*k/n+(u*i2+v*j2)*w/2,a+d*L*(k+1)/n+(u*i+v*j)*w/2,.12)
BOARDX,BOARDZ,BOARDT=22.6,-12.0,28
def fame():
    p=Part(); floor(p,60,-21,10,NAVY2,GOLD,h=.5,r=8,dark=NAVY)
    # raised round stage with a line of light
    c=(0,0,-6.5); p.lathe([(0,.4),(18.6,.4),(18.6,.95),(18.2,1.15),(0,1.15)],'Plain',NAVY3,72,.05,at=c,closed=False,cap=(0,0)); p.lathe([(17.0,1.1),(17.6,1.1),(17.6,1.32),(17.0,1.32)],'Gold',GOLD,72,at=c); p.lathe([(0,1.1),(16.4,1.1),(16.4,1.3),(0,1.3)],'Plain','#4a5a98',72,.04,at=c,closed=False,cap=(0,0))
    for k in range(12): T=Ry(30*k+15); p.slab([(-.55,6.6),(.55,6.6),(1.5,15.6),(-1.5,15.6)],0,.14,'Plain','#5a6cb2',T=T@Rx(-90)@Rz(180) if 0 else T@Rx(90)@Rz(0),at=(c[0],1.46,c[2]),bevel=.02) if abs(((30*k+15+180)%360)-180)<75 else None
    p.block(0,0,c[2],33,1.3,20); p.block(0,0,c[2],20,1.3,33); [p.block(0,0,c[2],33,1.3,13,Ry(q)) for q in(45,-45)]
    # back: three tall panels, the outer ones turned to the front
    pan=plate(23,26,2.4); p.slab(pan,-1.0,0,'Plain',NAVY,at=(0,14.2,-19.4),bevel=.25); p.band(pan,-1.1,.0,-.4,.6,'Gold',GOLD,.14,closed=True,at=(0,14.2,-19.4)); p.block(0,0,-20,23,27,1.6)
    for r,z,q in((9.6,.35,'#2f3f7d'),(7.4,.7,'#3d51a0'),(5.0,1.05,'#5670d6')): p.lathe([(0,0),(r,0),(r,z),(0,z)],'Plain',q,48,.08,T=Rx(90),at=(0,16.4,-19.4),closed=False,cap=(0,0))
    for s in(-1,1):
        T=Ry(-s*BOARDT); at=(s*BOARDX,10.4,BOARDZ); p.slab(plate(17.2,14.4,1.4),-.9,0,'Plain',NAVY,T=T,at=at,bevel=.2); p.band(plate(17.2,14.4,1.4),-.95,.0,-.3,.5,'Gold',GOLD,.12,closed=True,T=T,at=at); p.slab(plate(15.4,12.5,.6),-.2,.12,'Plain','#12172c',T=T,at=at,bevel=.03); 
        for q in(-6,6): w=T@A(q,0,-.6)+A(*at); p.box(w[0],.4,w[2],1,3.6,1,'Metal',STEEL,.12)
        w=T@A(0,0,-.5)+A(*at); p.block(w[0],0,w[2],17.2,18,1.6,T)
    # three pedestals: chamfered hexagons with a plate in front
    def ped(x,z,h,r,c,c2,n):
        H6=lambda q:hexa(q,30); lo=1.25; f=lambda q,y0,y1,co,zn='Plain',b=.12:p.loft([[A(x+a,y,z+d) for a,d in H6(q)] for y in(y0,y1)],zn,co,b,ang=20)
        f(r+.9,lo-.2,lo+.7,NAVY); f(r+.35,lo+.6,lo+1.1,c,'Gold',.08); f(r,lo+1,h-1.1,'#f1f4fc',b=.18); f(r+.35,h-1.2,h-.7,c,'Gold',.08); f(r+.8,h-.8,h,NAVY,b=.16); f(r+.2,h-.1,h+.18,c2,'Plain',.06)
        ap=r*math.cos(math.pi/6); w=min(3.6,(h-lo-2.0)); y=(lo+h)/2-.05; p.slab(plate(w*1.25,w,.45),0,.35,'Gold',c,at=(x,y,z+ap),bevel=.1); p.text(n,w*.82,.4,'Plain',WH,(x,y-.02,z+ap+.62),outline=NAVY)
        p.block(x,0,z,2*ap+.6,h+.15,r+.8); p.block(x,0,z,r+.8,h+.15,2*ap+.6); [p.block(x,0,z,2*ap+1.0,h+.15,r*.9,Ry(q)) for q in(60,-60)]
    ped(0,-7.5,8.2,5.0,'#ffc83a','#ffe38a','1'); ped(-11.6,-4.6,6.2,4.3,'#c9d3e6','#e6ecf8','2'); ped(11.6,-4.6,5.0,4.3,'#d98a4e','#f0b283','3')
    # portal of lattice beams with the name
    for s in(-1,1): p.box(s*27.4,.4,3.6,4.2,1.1,4.2,'Plain',NAVY,.2); truss(p,(s*27.4,1.4,3.6),(s*27.4,24.4,3.6),2.2,'#8f9cc0'); p.block(s*27.4,0,3.6,3.2,25,3.2); p.box(s*27.4,24.2,3.6,3.6,.8,3.6,'Plain',NAVY,.15); p.slab(star(2.5),-.45,.45,'Gold',GOLD,at=(s*27.4,28.0,3.6),bevel=.18)
    truss(p,(-26,23.2,3.6),(26,23.2,3.6),2.0,'#8f9cc0')
    s_=plate(46,7.4,1.8); p.slab(s_,3.6,5.4,'Plain',NAVY,at=(0,25.6,0),bevel=.25); p.band(s_,-.8,.14,4.9,5.9,'Gold',GOLD,.14,closed=True,at=(0,25.6,0)); sign3(p,'HALL OF FAME',5.4,25.6,6.0,'#ffd75e','#5a3b00',1.1)
    for x in(-15,-5,5,15): p.lathe([(0,-1.2),(.75,-1.1),(.95,0),(1.2,1.3),(1.0,1.3),(.85,.2),(0,.2)],'Metal',INK,14,T=Rx(160),at=(x,21.2,3.4),closed=False,cap=(0,0)); p.lathe([(0,.9),(.96,.9)],'Glow','#fff3cf',14,T=Rx(160),at=(x,21.2,3.4),closed=False,cap=(0,0)); p.box(x,21.8,3.6,.3,1,.3,'Metal',STEEL,.03)
    for s in(-1,1): # rope between golden posts
        X=[s*12,s*17,s*22]
        for x in X: p.lathe([(0,0),(.9,0),(.9,.25),(.3,.5),(.2,.7),(.2,3.4),(.45,3.6),(.45,4),(0,4.25)],'Gold',GOLD,14,at=(x,.5,7.6),closed=False,cap=(0,0)); p.block(x,0,7.6,1,4.6,1)
        for a,b in zip(X,X[1:]): t=np.linspace(0,1,9); P=np.array([[a+(b-a)*q,3.9-1.1*4*q*(1-q),7.6] for q in t]); p.loft([[c+.17*A(0,math.cos(u),math.sin(u)) for u in np.arange(8)*math.pi/4] for c in P],'Cloth','#c23a52',0,grid=False,ang=70)
    return p
def famecup(): p=Part(); bigcup(p,0,0,0,1.0); return p
def coinat(p,x,y,z,r,T=np.eye(3),c='#ffc83a',h=.42,n=10): p.lathe([(0,0),(r,0),(r,h),(r*.82,h),(r*.82,h*.72),(0,h*.72)],'Gold',c,n,at=(x,y,z),T=T,closed=False,cap=(0,0),grid=False)
def gemat(p,x,y,z,s,c,T=np.eye(3)): p.crystal(s*.8,s*1.0,c,T=T,at=(x,y,z),n=6,low=.9,belly=.22*s,zone='Gem')
def bank2():
    p=Part(); G,G2,D,W_='#2fbf5b','#5fdc84','#0f6a33','#f2fbf4'; g=np.random.default_rng(6); floor(p,60,-22,10,'#dff2e4',GOLD,r=8,dark=D); base=p; p=Part()
    cy=11.4; R0=8.6; z1=-7.0
    # body: fat rounded block with a round hole in front
    out=rrect(40,25,5.5,7,0,cy+1.6); n=72; an=np.arange(n)*2*math.pi/n; po=np.array(out)
    def ray(a): # where the outline is in this direction
        d=A(math.cos(a),math.sin(a)); best=None
        for q,w in zip(po,np.roll(po,-1,0)):
            e=w-q; M=np.array([[d[0],-e[0]],[d[1],-e[1]]]); 
            if abs(np.linalg.det(M))<1e-9: continue
            t,u=np.linalg.solve(M,q-A(0,cy))
            if t>0 and -1e-6<=u<=1+1e-6: best=t if best is None else max(best,t)
        return best
    rr=np.array([ray(a) for a in an]); O_=lambda k,z,dd=0:[A((rr[i]+dd)*math.cos(a),cy+(rr[i]+dd)*math.sin(a),z) for i,a in enumerate(an)]; I_=lambda r,z:[A(r*math.cos(a),cy+r*math.sin(a),z) for a in an]
    p.loft([O_(0,-21),O_(0,z1-1.0),O_(0,z1-.35,-.5),O_(0,z1,-1.3),I_(R0+.5,z1),I_(R0+.5,-13)],'Plain',G,0,ang=50); p.loft([O_(0,-21),O_(0,-21.3,-1)],'Plain',D,0,cap=(0,1),ang=50)
    for zc in(-18.2,-13.4,-9.6): p.loft([O_(0,zc-.7,-.2),O_(0,zc-.7,.45),O_(0,zc+.7,.45),O_(0,zc+.7,-.2)],'Plain',G2,.1,closed=True,ang=40)
    p.block(0,20.5,-14,40,4.6,15); [p.block(s*15.2,0,-14,9.6,25,15) for s in(-1,1)]; p.block(0,0,-20.5,40,25,2)
    # steel ring with bolts
    Q=Rx(90); L=lambda pr,cc,zn='Metal',n=56,b=.1,at=(0,cy,z1),T=Q,**k:p.lathe(pr,zn,cc,n,b,T=T,at=at,**k)
    L([(R0,-3),(R0+2.8,-3),(R0+2.8,.9),(R0+2.2,1.6),(R0+.7,1.6),(R0,.9)],'#8b97b4'); L([(R0+1.9,1.5),(R0+2.25,1.5),(R0+2.25,2.0),(R0+1.9,2.0)],GOLD,'Gold')
    for k in range(16): a=2*math.pi*(k+.5)/16; bolt(p,(R0+1.2)*math.cos(a),cy+(R0+1.2)*math.sin(a),z1+1.55,.5,'#e6ebf5')
    # treasure room
    p.lathe([(R0+.3,-13),(R0+.3,-2)],'Plain','#7a4a10',48,T=Q,at=(0,cy,z1),closed=False,ang=50,inward=True); p.lathe([(0,0),(R0+.4,0)],'Plain','#c98a1e',48,T=Q,at=(0,cy,z1-12.6),closed=False,cap=(0,0)); 
    for k in range(10): a=math.radians(36*k); p.slab([(-.3,1.6),(.3,1.6),(1.5,8.8),(-1.5,8.8)],0,.25,'Gold','#ffcf4a',T=Rz(36*k),at=(0,cy,z1-12.6),bevel=.03)
    p.lathe([(0,0),(8.6,0),(8.6,.4),(0,.4)],'Glow','#ffe9ad',36,T=Q,at=(0,cy+0,z1-12.9),closed=False,cap=(0,0)) if 0 else None
    # the heap: grows out of the door and down to the floor
    ZF=z1+1.7
    def height(x,z): # surface of the heap: level in the vault, a slope in front of it
        if z<=ZF: return 5.2-.9*(x/6.6)**2+.35*math.sin(x*1.3+z)
        t=(z-ZF)/7.2; w=9.6*math.sqrt(max(0,1-t*t*.8)); e=max(0,1-(x/max(w,.1))**2); return .2+(4.7*(1-t)**1.15)*e**.6
    n2,k2=21,18; ZZ=np.r_[np.linspace(-18.5,ZF,8),np.linspace(ZF+.05,ZF+7.2,10)]; H_=[]
    for z in ZZ:
        ww=6.9 if z<=ZF else 9.7; H_.append([A(x,height(x,z)-.25,z) for x in np.linspace(-ww,ww,n2)])
    bm=bmesh.new(); vv=[[bm.verts.new(q) for q in r] for r in H_]; [bm.faces.new((vv[j][i],vv[j+1][i],vv[j+1][i+1],vv[j][i+1])) for j in range(k2-1) for i in range(n2-1)]; p.put(bm,'Gold','#e2a322',0,edge=1,ang=60,grid=False); q=p.L[-1]; f=np.cross(q[1][:,1]-q[1][:,0],q[1][:,2]-q[1][:,0]); w=f[:,1]<0; q[1][w]=q[1][w][:,::-1]; q[2][q[2][:,:,1]<0]*=-1
    for i in range(96):
        z=g.uniform(-13,1.2); x=g.uniform(-6.2,6.2) if z<ZF else g.uniform(-8.6,8.6); h=height(x,z)
        if z>ZF and h<.8: continue
        T=Ry(g.uniform(0,360))@Rx(g.uniform(-38,38))@Rz(g.uniform(-30,30)); coinat(p,x,max(h-.25,.55),z,g.uniform(.85,1.15),T,('#ffc83a','#ffd866','#f4b52a')[i%3])
    for x,z in((-6,3.0),(4.0,3.8),(-2,4.4),(1.2,3.0),(-3.4,2.4)): coinat(p,x,.5,z,1.05,Ry(20*x),'#ffd866')
    for x,z,s,c in((-3.6,-5.2,1.5,('#ff5a78','#ff93a6','#d92f50')),(3.4,-6.4,1.7,('#4fc3ff','#9fe0ff','#1f8fe0')),(.2,-3.0,1.25,('#9a6bff','#c5a8ff','#6b3fe0')),(4.6,-3.0,1.1,('#58e08a','#a4f5c0','#22a95a'))): gemat(p,x,height(x,z)+s*.55,z,s,c,Rz(g.uniform(-24,24)))
    p.block(0,0,-13,15,5.0,12); p.block(0,0,-5,15,4.4,3.4); p.block(0,0,-2.4,13,3.4,2.4)
    # the door, wide open
    hinge=A(-(R0+2.6),cy,z1+1.4); T=Ry(-150); c=hinge+T@A(R0+2.2,0,0); Dm=T@Rx(90); L2=lambda pr,cc,zn='Metal',n=52,b=.1:p.lathe(pr,zn,cc,n,b,T=Dm,at=tuple(c),closed=False,cap=(0,0))
    L2([(0,-1.6),(R0-.5,-1.6),(R0-.2,-1.3),(R0-.2,.4),(R0+1.3,.7),(R0+1.3,1.7),(R0+.8,2.1),(0,2.1)],'#aab5cd'); p.lathe([(R0-1.6,2.0),(R0-.9,2.0),(R0-.9,2.4),(R0-1.6,2.4)],'Gold',GOLD,52,.06,T=Dm,at=tuple(c)); L2([(0,2.0),(R0-2.6,2.0),(R0-2.6,2.5),(R0-3.1,2.8),(0,2.8)],'#c9d2e4'); p.lathe([(0,-1.95),(R0-2.4,-1.95),(R0-2.4,-1.5),(0,-1.5)],'Metal','#8b97b4',52,.05,T=Dm,at=tuple(c),closed=False,cap=(0,0))
    for k in range(8): a=2*math.pi*k/8; q=c+T@A((R0-2.0)*math.cos(a),(R0-2.0)*math.sin(a),-1.2); p.lathe([(0,0),(.62,0),(.62,1.5),(0,1.5)],'Metal','#eef2fa',12,.06,T=T@Rz(math.degrees(a)-90),at=tuple(q),closed=False,cap=(0,0))
    p.lathe([(2.9,3.5),(3.45,3.5),(3.6,3.8),(3.45,4.1),(2.9,4.1),(2.75,3.8)],'Gold',GOLD,36,.04,T=Dm,at=tuple(c)); p.lathe([(0,2.7),(1.1,2.7),(1.1,4.1),(.7,4.5),(0,4.5)],'Gold','#ffe08a',18,.05,T=Dm,at=tuple(c),closed=False,cap=(0,0))
    for k in range(5): q=c+T@(Rz(72*k)@A(0,2.0,3.8)); p.loft([[q+T@(Rz(72*k)@A(a,b,d)) for a,d in((-.26,-.26),(.26,-.26),(.26,.26),(-.26,.26))] for b in(-1.8,1.8)],'Gold',GOLD,.05,grid=False)
    for y in(-4,4): p.lathe([(0,-1.3),(1.0,-1.3),(1.0,1.3),(0,1.3)],'Metal','#6b7690',18,.1,at=(hinge[0],cy+y,hinge[2]),closed=False,cap=(0,0))
    p.block(c[0],1.5,c[2],2*R0+2,20,3.6,T)
    # roof: flat cap and sign
    p.box(0,26.4,-14,31,1.4,15,'Plain',W_,.3); p.box(0,27.6,-14,25,.8,12,'Gold',GOLD,.15); [p.box(s*4.2,28.2,-13,2.2,1.6,3.6,'Plain',W_,.25) for s in(-1,1)]
    s_=plate(37,6.6,1.6); p.slab(s_,-6.4,-4.8,'Plain',D,at=(0,25.4,0),bevel=.25); p.band(s_,-.75,.14,-5.2,-4.3,'Gold',GOLD,.14,closed=True,at=(0,25.4,0)); sign3(p,'COIN BANK',5.0,25.4,-4.2,WH,NAVY,1.0)
    for v in p.L: v[1][...]+=A(7,0,0) # vault stands right of the middle, its door swings to the left
    base.L+=p.L; base.B+=[(x+7,*o) for x,*o in p.B]; p=base
    for x,z,n3,rr_ in((-22,-14.5,9,4.6),(-18.4,-7.4,4,3.4),(-26.4,-6.6,6,3.0)): # towers of giant coins behind the door
        for i in range(n3): coinat(p,x+g.uniform(-.3,.3),.5+i*1.25,z+g.uniform(-.3,.3),rr_,Ry(g.uniform(0,90)),('#ffc83a','#ffd866')[i%2],1.25,18)
        p.block(x,0,z,rr_*1.7,.5+n3*1.25,rr_*1.7)
    # two stands in front: a tower of coins, a cluster of gems
    def stand(x,z,c): p.lathe([(0,.4),(4.2,.4),(4.2,1.0),(3.8,1.3),(3.8,2.2),(3.5,2.5),(0,2.5)],'Plain',D,32,.08,at=(x,0,z),closed=False,cap=(0,0)); p.lathe([(3.75,1.5),(3.98,1.5),(3.98,1.95),(3.75,1.95)],'Gold',GOLD,32,at=(x,0,z)); p.block(x,0,z,6.6,2.5,6.6); p.block(x,0,z,6.6,2.5,6.6,Ry(45)); p.block(x,2,z,4.6,5,4.6)
    stand(25,4.4,0); stand(15.6,5.4,0)
    for q,(x,z,n3) in enumerate(((23.8,3.7,9),(26.4,4.0,6),(24.9,6.1,3))):
        for i in range(n3): coinat(p,x+g.uniform(-.14,.14),2.5+i*.5,z+g.uniform(-.14,.14),1.35,Ry(g.uniform(0,90)),('#ffc83a','#ffd866')[i%2],.5,18)
    for x,z,s,h,t,c in((15.6,5.0,1.5,1,0,('#4fc3ff','#a6e4ff','#1f8fe0')),(17.2,6.0,1.05,1,-16,('#6fd2ff','#c4eeff','#2f9fe8')),(13.9,6.1,1.0,1,15,('#5fcaff','#b5e9ff','#2496e4')),(15.5,7.2,.8,1,6,('#8adcff','#d2f3ff','#3fa9ee'))): p.crystal(s*.75,s*3.0,c,T=Rz(t),at=(x,2.4,z),n=6,low=.2,belly=s*1.9,zone='Gem')
    return p
def rangefront(p):
    """closes the shooting stand: glass and steel between the posts, no way in"""
    R,D='#ef4352','#8c1522'
    for i in range(5):
        x=(i-2)*10.26; p.box(x,.5,2.4,8.5,2.4,.9,'Plain',D,.14); p.box(x,2.9,2.4,8.7,.4,1.2,'Plain',R,.1); p.slab(rrect(8.3,5.4,.3),-.09,.09,'Glass','#bfe6ff',at=(x,6.1,2.4),bevel=0); p.box(x,8.8,2.4,8.7,.4,.7,'Plain',R,.1); p.box(x,3.3,2.4,.24,5.5,.4,'Metal',STEEL,.03)
        for q in(-1,1): p.box(x+q*4.2,3.3,2.4,.3,5.5,.5,'Metal',STEEL,.03)
        p.slab(plate(4.4,1.9,.35),0,.2,'Plain',WH,at=(x,1.75,2.86),bevel=.04); p.box(x,1.05,3.05,1.5,1.4,.3,'Plain',INK,.12); p.text('E',1.0,.1,'Plain',WH,(x,1.76,3.28),bevel=0)
    for s in(-1,1): p.box(s*30.6,.5,-8.6,.9,8.4,21,'Wood','#a8683c',.15); p.box(s*30.6,8.9,-8.6,1.5,.6,21.4,'Plain',R,.12)
    p.block(0,0,2.4,62,16,1.2); [p.block(s*30.6,0,-8.6,1.2,16,22) for s in(-1,1)]
def practice2(): return practice()
def front(): p=Part(); rangefront(p); return p
def fence(): # 12 wide panel, posts at both ends stand half in the next one
    p=Part(); w=12; p.box(0,-.4,0,w,1.5,1.5,'Stone','#d9d3c4',.15); p.box(-w/2,-.4,0,1.7,10.4,1.7,'Plain',NAVY,.18); p.box(-w/2,10,0,2.1,.6,2.1,'Plain','#ef4352',.12)
    for y in(1.6,5.4,9.0): p.box(0.85,y,0,w-1.7,.4,.4,'Metal','#8f9cc0',.04)
    for i in range(9): p.box(-w/2+1.5+i*1.16,1.2,0,.24,8.2,.24,'Metal','#6d7aa3',.02)
    p.block(0,0,0,w,10.4,1.2); return p
def lamp2():
    p=Part(); p.lathe([(0,-.3),(1.5,-.3),(1.5,.5),(1.15,.9),(.6,1.1),(0,1.1)],'Plain',NAVY,20,.08,closed=False,cap=(0,0)); p.lathe([(0,1),(.42,1),(.3,12.6),(0,12.6)],'Plain',NAVY2,14,closed=False,cap=(0,0)); p.lathe([(.36,2.6),(.62,2.6),(.62,3.2),(.36,3.2)],'Gold',GOLD,16,.04)
    p.lathe([(0,12.4),(.9,12.5),(1.25,13.0),(1.25,13.4),(0,13.4)],'Plain',NAVY,24,.05,closed=False,cap=(0,0)); p.lathe([(0,13.35),(1.05,13.35),(1.5,14.4),(1.5,15.6),(1.05,16.6),(0,16.6)],'Glow','#ffeec2',24,closed=False,cap=(0,0)); p.lathe([(0,16.5),(1.75,16.5),(1.75,16.85),(1.1,17.5),(0,17.7)],'Plain',NAVY,24,.06,closed=False,cap=(0,0)); p.lathe([(0,17.6),(.3,17.7),(.3,18.1),(0,18.4)],'Gold',GOLD,10,closed=False,cap=(0,0))
    for k in range(4): a=math.radians(45+90*k); p.box(1.56*math.cos(a),13.3,1.56*math.sin(a),.2,3.3,.2,'Plain',NAVY,.03,Ry(-math.degrees(a)))
    p.block(0,0,0,1.3,17,1.3); p.block(0,0,0,2.4,1.1,2.4); return p
def bench2():
    p=Part()
    for s in(-1,1): p.slab([(-1.7,0),(-.9,0),(-.6,1.9),(1.2,1.9),(1.5,0),(2.2,0),(1.9,2.5),(-1.0,2.5),(-1.9,5.4),(-2.5,5.4)],-.35,.35,'Plain',NAVY,T=Ry(-90),at=(s*3.6,0,0),bevel=.1)
    for i in range(4): p.box(0,2.5,-.75+i*.82,9.4,.42,.7,'Wood',('#c98f54','#d49b60')[i%2],.1)
    for i in range(3): y=3.3+i*.8; p.box(0,y,-1.35-.26*i,9.4,.66,.36,'Wood',('#d49b60','#c98f54')[i%2],.09,Rx(-17))
    p.block(0,0,.2,9.4,2.9,3.2); p.block(0,2.6,-1.6,9.4,2.8,.8); return p
def fountain2():
    p=Part(); S_,S2='#f2eee4','#dcd5c6'
    oct_=lambda r,n=48:[(r*math.sin(2*math.pi*i/n),r*math.cos(2*math.pi*i/n)) for i in range(n)]
    p.lathe([(7.0,-.4),(8.8,-.4),(8.8,.5),(8.4,.8),(8.4,2.3),(8.9,2.6),(8.9,3.2),(8.6,3.4),(7.2,3.4),(7.0,3.2)],'Stone',S_,56,.08); p.lathe([(8.42,1.1),(8.62,1.1),(8.62,1.9),(8.42,1.9)],'Plain','#5fb7e6',56,.03); p.lathe([(0,.2),(7.05,.2),(7.05,.4),(0,.4)],'Plain','#3b86b8',48,closed=False,cap=(0,0))
    p.lathe([(0,.3),(2.2,.3),(2.2,.9),(1.4,1.4),(1.0,2.6),(1.0,5.2),(1.5,5.9),(3.6,6.9),(4.6,7.6),(4.7,8.0),(4.3,8.1),(3.4,7.4),(0,7.2)],'Stone',S2,40,.05,closed=False,cap=(0,0)); p.lathe([(0,7.1),(.9,7.1),(.6,7.8),(.55,9.6),(.9,10.1),(2.0,10.7),(2.4,11.1),(2.2,11.3),(1.5,10.9),(0,10.8)],'Stone',S_,32,.04,closed=False,cap=(0,0)); p.lathe([(0,10.7),(.5,10.8),(.75,11.6),(.4,12.4),(0,12.8)],'Gold',GOLD,16,closed=False,cap=(0,0))
    p.lathe([(0,2.75),(7.02,2.75)],'Water','#7fd6ff',48,closed=False,cap=(0,0)); p.lathe([(0,7.72),(4.25,7.72)],'Water','#9fe2ff',36,closed=False,cap=(0,0)); p.lathe([(0,11.05),(2.05,11.05)],'Water','#b9ecff',28,closed=False,cap=(0,0))
    # falling water: single streams with gaps
    for n,r0,y0,r1,y1,w in((14,4.6,8.0,6.2,2.8,.5),(8,2.3,11.2,3.3,7.75,.4)):
        for i in range(n):
            a0=2*math.pi*(i+.5)/n; R=[]
            for t in np.linspace(0,1,7): y=y0+(y1-y0)*t**1.8; r=r0+(r1-r0)*t**.8; e=(math.sin(a0),math.cos(a0)); ww=w*(1+.35*t); R.append([A(r*e[0]+u*e[1]*ww+v*e[0]*.12,y+v*.05,r*e[1]-u*e[0]*ww+v*e[1]*.12) for u,v in((-1,0),(-.5,.8),(.5,.8),(1,0),(.5,-.8),(-.5,-.8))])
            p.loft(R,'Fall','#d8f4ff',0,grid=False,ang=80)
    for k in range(12): p.block(0,0,0,17.4,3.4,4.6,Ry(15*k)) if k<12 else None
    p.block(0,3,0,5.6,5,5.6); p.block(0,3,0,2.6,9.5,2.6); return p
if __name__=='__main__':
    import sys,lview as view,pickle; view.MATS.update(Strip=(0,.3),Ring=(0,.4),Water=(0,.05),Fall=(0,.2)); me=sys.modules['__main__']
    CAM={'pad':((-46,44,66),(0,0,0),44),'tower':((14,10,24),(0,7,0),44),'fame':((-6,8,46),(0,13,-5),62),'bank2':((22,18,52),(0,12,-6),50),'practice2':((-34,18,58),(0,9,-6),50),'fence':((8,8,24),(0,5,0),44),'lamp2':((8,12,24),(0,9,0),50),'bench2':((8,7,14),(0,2,0),44),'fountain2':((10,15,24),(0,5,0),48)}
    for n in sys.argv[1:]:
        P=getattr(me,n)(); D=finish(P,floor=n not in('slot','famecup','edge'),ao=.3 if n=='pad' else .62); pickle.dump((D,P.B),open(f'/root/lo/b_{n}.pkl','wb')); print(n,{k:len(v[2]) for k,v in D.items()},len(P.B),flush=True)
        if n in CAM:
            view.clear(); view.add(D)
            if n=='pad': view.add(finish(edge(),floor=False)); [view.add(finish(slot(),floor=False),(x,1.6,z)) for x,z,_ in SLOTS[:3]]
            if n=='practice2': view.add(finish(front()))
            if n=='fame': view.add(finish(famecup(),floor=False),(0,12.6,-16.4)); 
            e,t,f=CAM[n]; view.shot(e,t,f,1000,620,f'/root/lo/v_{n}.png')
