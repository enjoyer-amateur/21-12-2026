"""Tracks and the edge of the yard."""
from kr import *
WOODS='#5d4b3b'; CONC='#a49e93'; BAL='#857d73'
RAILP=[(-.38,.52),(.38,.52),(.38,.62),(.13,.72),(.13,.94),(.23,.98),(.23,1.12),(-.23,1.12),(-.23,.98),(-.13,.94),(-.13,.72),(-.38,.62)]
def railc(top): return ['#59402f','#6b4a36','#5d4232','#4f382b','#6b4a36','#8a7f76',top,'#8a7f76','#6b4a36','#4f382b','#5d4232','#6b4a36']
def ballast(s,E,seed=1,stain='#5b4d41'):
    e0,e1=0,len(E)-1
    """E: rows of (left edge x, right edge x, z) or rows of points across; heights: flat .4, shoulders down to -.35"""
    r=rng(seed); P=[];C=[]
    for j,row in enumerate(E):
        n=len(row)
        for i,(p,h) in enumerate(row): w=0<i<n-1 and 0<j<e1; P.append((p[0]+(r.uniform(-.25,.25) if w else 0),h+(r.uniform(-.07,.05) if w else 0),p[1]))
    m=len(E[0]); P=np.array(P); r2=rng(seed+9); n=len(P); base=H(BAL)*(1+r2.uniform(-.17,.15,(n,1)))*(1+r2.uniform(-.03,.03,(n,3))); mid=np.array([w for row in E for w in [(.75 if .25<i/(m-1)<.75 else .1) for i in range(m)]])[:,None]*r2.uniform(.4,1,(n,1)); C=base*(1-mid*.6)+H(stain)*mid*.6
    k=len(E); F=[(j*m+i,j*m+i+1,(j+1)*m+i+1) for j in range(k-1) for i in range(m-1)]+[(j*m+i,(j+1)*m+i+1,(j+1)*m+i) for j in range(k-1) for i in range(m-1)]; F=np.array(F); f=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]]); f*=np.sign(f[:,1:2]); N=np.zeros_like(P)
    for i in range(3): np.add.at(N,F[:,i],f)
    N/=np.linalg.norm(N,axis=1,keepdims=True); s.add(P,N,F,np.clip(C,0,1),'K')
ACR=((-6.4,-.4),(-5.2,.12),(-4.2,.42),(-1.5,.36),(1.5,.36),(4.2,.42),(5.2,.12),(6.4,-.4))
def sleeper(s,x,z,w,c,r=0,y=.2): s.b(x,y,z,w,.36,1.1,c,'W' if c is not CONC and not isinstance(c,tuple) else 'C',r=r,skip='b')
def straight(L,conc=False,top='#b3b3b0',seed=1):
    s=B(); n=round(L/2.39); r=rng(seed); k=round(L/3.6); ballast(s,[[((x,-L/2+L*j/k),h) for x,h in ACR] for j in range(k+1)],seed)
    # both ends keep the same edge points, so that two pieces fit without a gap
    for i in range(n): z=-L/2+L*(i+.5)/n; c=sh(CONC if conc else WOODS,r.uniform(.84,1.16)); s.b(r.uniform(-.12,.12),.2,z,8.1,.36,1.05,c,'C' if conc else 'W',r=r.uniform(-1.3,1.3),skip='b')
    for g in(-2.6,2.6): s.prof(RAILP,-L/2,L/2,'#6b4a36','X',at=(g,0,0),caps=False,cc=railc(top))
    return s
def path(s,pts,off,top):
    """rail along a curved line of points (x,z), off beside it"""
    p=np.array(pts,float); t=np.gradient(p,axis=0); t/=np.linalg.norm(t,axis=1,keepdims=True); n=np.stack([-t[:,1],t[:,0]],1); q=p+n*off; cc=railc(top); m=len(RAILP)
    for i in range(m):
        if i==0: continue
        (u0,v0),(u1,v1)=RAILP[i],RAILP[(i+1)%m]; e=A(v1-v0,-(u1-u0)); e/=np.linalg.norm(e); V=[];N=[]
        for a,b in zip(q,n): V+=[(a[0]+b[0]*u0,v0,a[1]+b[1]*u0),(a[0]+b[0]*u1,v1,a[1]+b[1]*u1)]; N+=[(b[0]*e[0],e[1],b[1]*e[0])]*2
        F=[]; [F.extend([(2*j,2*j+1,2*j+3),(2*j,2*j+3,2*j+2)]) for j in range(len(q)-1)]; s.add(np.array(V),np.array(N),F,cc[i],'X')
LAT=lambda t:24*smooth(t)
def switch(g=1,L=43,seed=5,top='#b3b3b0'):
    """straight line + a second line that leaves to local g*x, 12 beside it at the end (z=+L/2). Two pieces (the other one turned by 180) make a crossover over 24 studs"""
    s=B(); r=rng(seed); k=20; E=[]
    for j in range(k+1):
        l=float(LAT(j/k/2)); z=-L/2+L*j/k; a=[(-6.4,-.4),(-5.2,.12),(-4.2,.42),(0,.36),(l/2,.36 if l<9 else .3),(l,.36),(l+4.2,.42),(l+5.2,.12),(l+6.4,-.4)]; row=[((g*x,z),h) for x,h in a]; E.append(row if g>0 else row[::-1])
    ballast(s,E,seed); n=18
    for i in range(n):
        t=(i+.5)/n; l=float(LAT(t/2)); z=-L/2+L*t; c=sh(WOODS,r.uniform(.84,1.16))
        if l<8.4: s.b(g*l/2,.2,z,8.1+l,.36,1.1,c,'W',r=r.uniform(-1,1),skip='b')
        else: s.b(0,.2,z,8.1,.36,1.05,c,'W',skip='b'); s.b(g*l,.2,z+.0,8.1 if l<8.8 else 8.1,.36,1.05,sh(WOODS,r.uniform(.84,1.16)),'W',r=-g*math.degrees(math.atan(24*6*(t/2)*(1-t/2)/86)) if l>8.8 else 0,skip='b')
    for q in(-2.6,2.6): s.prof(RAILP,-L/2,L/2,'#6b4a36','X',at=(q,0,0),caps=False,cc=railc(top))
    P=[(g*float(LAT(t/2)),-L/2+L*t) for t in np.linspace(.2,1,13)]; P=[(p[0],p[1]) for p in P]
    for q in(-2.6,2.6): path(s,P,q,top)
    # check rails and the point rod
    for x0 in(-g*2.0,): s.b(x0,.66,L*.18,.2,.4,9,'#6b4a36','X',skip='b')
    s.b(0,.6,-L/2+9.2,7,.12,.25,'#59626e','M'); return s
def curve(R=29,seed=7,top='#8f7a6a'):
    """quarter: starts at 0,0 towards -x, middle of the circle at (0,R), ends at (-R,R) towards +z"""
    s=B(); r=rng(seed); k=20; L=R*math.pi/2; f=lambda a,q:(-(R+q)*math.sin(a),R-(R+q)*math.cos(a)); E=[[(f(math.pi/2*j/k,x),h) for x,h in ACR] for j in range(k+1)]; ballast(s,E,seed); n=round(L/2.4)
    for i in range(n): a=math.pi/2*(i+.5)/n; p=f(a,0); s.b(p[0],.2,p[1],1.05,.36,8.1,sh(WOODS,r.uniform(.84,1.16)),'W',r=math.degrees(a),skip='b')
    P=[f(math.pi/2*t,0) for t in np.linspace(0,1,15)]
    for q in(-2.6,2.6): path(s,P,q,top)
    return s
def crossing(L=12):
    """wooden boards level with the rails: walk over the line here"""
    s=B(); r=rng(3)
    for x0,x1 in((-6.6,-3.1),(-2.0,2.0),(3.1,6.6)):
        n=round((x1-x0)/1.0); w=(x1-x0)/n
        for i in range(n): x=x0+w*(i+.5); s.b(x,.3,0,w-.1,.78,L,sh('#7b624a',r.uniform(.85,1.15)),'W',skip='b')
    for e in(-1,1): s.b(e*7.2,-.3,0,1.1,1.2,L,'#8a8378','C',skip='b')
    s.hp(0,-.4,0,15.4,1.4,L,c='wood'); return s
def buffer():
    s=B(); red='#a8402c'
    for g in(-1,1): s.beam4((g*2.6,.5,-4.6),(g*2.6,4.2,.0),.5,.7,'#5b4338','X'); s.beam4((g*2.6,.4,.2),(g*2.6,5,.2),.7,.6,'#5b4338','X',True); s.cyl(g*2.6,3.7,.8,.85,.75,'#3b434e',12,'z'); s.b(g*2.6,.5,-2.2,.5,.6,5,'#5b4338','X',skip='b')
    s.box(0,3.0,.35,9,1.5,1,red,.12,zone='P'); [s.b(-3.6+i*2.4,3.08,.87,1.2,1.34,.06,'#f1ece0','P') for i in range(4)]; s.b(0,.0,-4.4,8,1.1,1.6,'#8c867b','C',skip='b'); s.b(0,4.4,.35,.3,.6,.3,'#3b434e'); s.box(0,4.9,.35,1,1,.5,'#3b434e',.1); s.b(0,5.1,.62,.6,.6,.08,'#ff5a4a','G'); s.hp(0,0,.3,8.4,4.8,1.3,c='dark'); s.hp(0,0,-4.4,8,1.1,1.6,c='dark'); [s.hp(g*2.6,0,-1.8,.8,2.4,3.6,c='dark') for g in(-1,1)]; return s
# --- edge ------------------------------------------------------------------------------------------------
BRK='#a45e47'; STO='#a39a88'
def yardwall(L=20,h=8.6,look=0):
    s=B(); s.wall(0,0,0,L,h,1.3,(),BRK,'B',y=-1.5,step=3.4,dirt=.3,noise=.1,seed=look+2,top=False,hull=False,ends=False); s.P=[]
    for q in(-1,1): s.b(0,-1.5,q*.78,L,2.6,.3,sh(BRK,.72),'B',skip='bn' if q>0 else 'bs')
    s.prof([(-1.1,0),(1.1,0),(1.1,.35),(0,.95),(-1.1,.35)],-L/2,L/2,STO,'C',ax='x',at=(0,h-1.5,0),caps=False)
    for g in(-1,1): # recessed fields between piers
        s.b(0,h-2.7,g*.72,L,.5,.24,sh(BRK,1.08),'B',skip='n' if g>0 else 's'); [s.b(x,1.1,g*.74,1.3,h-3.8,.3,sh(BRK,1.05),'B',skip='bt'+('n' if g>0 else 's')) for x in(-3.4,3.4)]
        if look==1: s.quad([(-9,1.3,g*.69),(-4.4,1.3,g*.69),(-4.4,5.2,g*.69),(-9,5.2,g*.69)],'#8c4c3a','B',n=(0,0,g))
    s.box(-L/2,-1.5,0,2.5,h+1.4,2.5,sh(BRK,.94),.1,zone='B'); s.box(-L/2,h-.1,0,3,.5,3,STO,.1,zone='C'); s.prof([(-1.3,0),(1.3,0),(0,.9)],-1.3,1.3,STO,'C',at=(-L/2,h+.4,0)); s.hp(0,-1.5,0,L,h+.6,1.6); return s
def gate(w=18,h=8.4):
    """two closed leaves of steel, sheet below, bars above, between brick piers"""
    s=B(); c='#3f5650'
    for g in(-1,1):
        s.box(g*(w/2+1.5),-1.5,0,3,h+3,3,BRK,.1,zone='B'); s.box(g*(w/2+1.5),h+1.5,0,3.6,.6,3.6,STO,.12,zone='C'); V,F=ico(1); s.add(V*.95+[g*(w/2+1.5),h+2.9,0],V,F,STO,'C'); s.hp(g*(w/2+1.5),-1.5,0,3,h+3,3); a=w/2-.1; x=g*(a/2+.05)
        s.b(x,.25,0,a-.1,3.6,.24,c,'P'); [s.b(x,y,0,a-.1,.4,.42,sh(c,.86),'P') for y in(.2,3.8,h-.7)]; [s.b(g*(.12+u*(a-.3))+g*.05,.2,0,.4,h-.4,.42,sh(c,.86),'P') for u in(0,1)]
        [s.beam4((g*(.3+(a-.5)*i/8),4.1,0),(g*(.3+(a-.5)*i/8),h+.5,0),.2,.2,sh(c,.95),'P') for i in range(1,8)]; s.beam4((g*.4,.5,.16),(g*(a-.2),3.7,.16),.3,.12,sh(c,.8),'P'); s.beam4((g*.4,.5,-.16),(g*(a-.2),3.7,-.16),.3,.12,sh(c,.8),'P')
    s.b(0,3.2,.3,1.6,1,.3,'#8b97a5','M'); s.b(0,-1.5,0,w,1.7,1,'#8c867b','C',skip='b'); s.hp(0,-1,0,w,h+1,.8,c='dark'); return s
def arch(D=27,hw=8.2,vs=7,top=17.4,W=27):
    """street bridge over the live line: front at x=0 looking to +x, body to -x; the tunnel goes black behind it"""
    s=B(); st='#9c9382'; hole=(-hw,hw,0,vs+hw,1.0); R_=90; w2=W/2
    s.wall(-1.5,0,R_,W,top+1.4,3,[(hole[0],hole[1],1.5,hole[3]+1.5,1.0)],st,'U',y=-1.5,cell=(2.7,1.35),dirt=.35,noise=.07,seed=3,inner=False,top=False,hull=False); s.archring(-1.5,0,R_,hole,3,'#b8ae9a','U',wd=1.5,out=.3,n=13)
    [s.b(.25,vs-.5,g*(hw+1.6),.5,.9,3.4,'#b8ae9a','U') for g in(-1,1)]; [s.box(-.8,-1.5,g*(w2-1),4.2,top+2.6,3,sh(st,.93),.15,zone='U') for g in(-1,1)]
    s.b(.1,top-1,0,1.4,.9,W-4,'#b8ae9a','U'); s.b(-.9,top-.1,0,1.4,3.1,W-1,sh(st,1.02),'U'); s.box(-.9,top+3,0,2.1,.6,W-.6,'#b8ae9a',.1,zone='U'); [s.box(-.8,top+1.1,g*(w2-1),4.4,3.4,3.2,'#b8ae9a',.15,zone='U') for g in(-1,1)]
    # inside of the tunnel, darker and darker
    k=9; X=np.linspace(-3,-D,7); n=len(X); E=[(-hw,-1.),(-hw,vs*.5)]+[(-hw*math.cos(math.pi*i/k),vs+hw*math.sin(math.pi*i/k)) for i in range(k+1)]+[(hw,vs*.5),(hw,-1.)]; P=np.array([[(x,y,z) for z,y in E] for x in X]); f=np.clip(1-(-X-3)/(D-10),0.015,1)**1.6; C=np.array([[H('#6f675b')*.9*q for _ in E] for q in f]); NN=np.array([[(0,vs*.6-y,-z) for z,y in E] for x in X],float); NN/=np.linalg.norm(NN,axis=2,keepdims=True); m=len(E); F=[(j*m+i,j*m+i+1,(j+1)*m+i+1) for j in range(n-1) for i in range(m-1)]+[(j*m+i,(j+1)*m+i+1,(j+1)*m+i) for j in range(n-1) for i in range(m-1)]; s.add(P.reshape(-1,3),NN.reshape(-1,3),F,C.reshape(-1,3),'P')
    s.quad([(-D+.2,-1,-hw-.5),(-D+.2,-1,hw+.5),(-D+.2,vs+hw+.5,hw+.5),(-D+.2,vs+hw+.5,-hw-.5)],'#020203','P',n=(1,0,0)); s.quad([(-D,.12,-hw),(-8,.12,-hw),(-8,.12,hw),(-D,.12,hw)],np.array([H('#030303'),H('#4a443c'),H('#4a443c'),H('#030303')]),'P',n=(0,1,0))
    # road on top with pavement and the parapet at the far side
    s.quad([(-1.4,top+.3,-w2),(-6,top+.3,-w2),(-6,top+.3,w2),(-1.4,top+.3,w2)],'#9d9a90','C',n=(0,1,0)); s.floor(-D,-w2,-6,w2,top,'#4f5256','A',6); s.b(-5.9,top-.4,0,.5,.7,W,'#b9b5aa','C',skip='b'); s.box(-D+.7,top-.2,0,1.3,3.2,W-1,st,.12,zone='U'); [s.quad([(-D,-1,g*w2),(-1,-1,g*w2),(-1,top+.1,g*w2),(-D,top+.1,g*w2)],sh(st,.85),'U',n=(0,0,g)) for g in(-1,1)]
    s.hp(-1.5,-1,hw+3,4,top+4,W/2-hw+2.4,c='concrete'); s.hp(-1.5,-1,-hw-3,4,top+4,W/2-hw+2.4,c='concrete'); s.hp(-1.5,vs+hw,0,4,top-vs-hw+3,W,c='concrete'); return s
def wing(L=22,h0=17.6,h1=8.6):
    """retaining wall that steps down from the bridge (x -L/2) to the yard wall"""
    s=B(); st='#978d7b'; n=5
    for i in range(n): a=-L/2+L*i/n; h=h0+(h1-h0)*(i+.5)/n; s.wall(a+L/n/2,0,0,L/n,h+1.5,1.8,(),st,'U',y=-1.5,cell=(2.6,1.35),dirt=.35,noise=.07,seed=4+i,top=False,ends=True,hull=False,rc=None); s.b(a+L/n/2,h,0,L/n+.3,.6,2.4,'#b8ae9a','U'); s.hp(a+L/n/2,-1.5,0,L/n,h+2,2)
    return s
MODELS={'TrackA':lambda:straight(43),'TrackB':lambda:straight(43,seed=21,top='#9a8a7c'),'TrackC':lambda:straight(43,True,'#d3d6d8',4),'TrackAh':lambda:straight(21.5,seed=3),'TrackCh':lambda:straight(21.5,True,'#d3d6d8',6),'TrackSwL':lambda:switch(1),'TrackSwR':lambda:switch(-1),'TrackBend':curve,'Crossing':crossing,'BufferStop':buffer,'YardWall':yardwall,'YardWall2':lambda:yardwall(look=1),'YardGate':gate,'StreetArch':arch,'ArchWing':wing}
