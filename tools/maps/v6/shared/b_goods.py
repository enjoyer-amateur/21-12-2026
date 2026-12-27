"""Things to hide in and behind, goods on pallets. Same places as the old collision boxes (kit.H, kit.crates)."""
import re
from lib import *
WD='#a9794a'; WL='#c49a68'; PLY='#c7a06b'; CARD='#b98b58'; ST='#59636b'
def pallet(p,x,y,z,w,d,r=0):
    T=Ry(r); f=lambda a,b,c,ww,h,dd,col,**k:p.box(*(T@A(a,0,c)+A(x,y+b,z)),ww,h,dd,'W',col,0,T,**k)
    for a in(-1,0,1): f(a*(w/2-.3),.12,0,.5,.34,d,sh(WL,.72),skip='yY'); f(a*(w/2-.3),0,0,.6,.12,d,sh(WL,.85),skip='yY')
    n=max(3,round(d/1.1)); [f(0,.46,-d/2+d*(i+.5)/n,w,.14,d/n-.16,sh(WL,.92+.07*(i%3)),skip='y') for i in range(n)]
def drum(p,x,y,z,c,r=1.3,h=4.2,n=10,zn='R'):
    p.lathe([(r-.06,0),(r,.1),(r,h*.31),(r+.09,h*.34),(r,h*.37),(r,h*.64),(r+.09,h*.67),(r,h*.7),(r,h-.1),(r-.15,h),(r-.17,h-.13),(0,h-.13)],zn,[sh(c,.8),c,c,c,c,c,c,c,sh(c,1.15),sh(c,.7),sh(c,.92)],n,(x,y,z),ang=25); p.box(x+r*.5,y+h-.14,z,.28,.1,.28,'M','#3a4147',skip='y'); p.box(x-r*.4,y+h-.14,z+r*.3,.2,.1,.2,'M','#3a4147',skip='y')
def crate(p,x,y,z,s,r=0,c=PLY,seed=1):
    """plywood box in a frame of boards"""
    T=Ry(r); f=lambda a,b,e,w,h,d,col,t=I3,**k:p.box(*(T@A(a,0,e)+A(x,y+b,z)),w,h,d,'W',col,k.pop('b',0),T@t,**k); b=.6; q=s/2
    f(0,.25,0,s-.34,s-.4,s-.34,sh(c,.86),g=None,skip='y'); [f(a*(q-.8),0,0,.5,.26,s-.1,sh(WD,.7),skip='yY') for a in(-1,1)]
    for t in range(4):
        R=Ry(90*t); g=lambda a,h0,w,h,col,o=0:p.box(*(T@R@A(a,0,q-.1+o)+A(x,y+h0,z)),w,h,.2,'W',col,0,T@R,skip='z')
        g(0,.25,s,b,WL); g(0,s-b,s,b,sh(WL,1.04)); [g(a*(q-b/2),.25+b,b,s-2*b-.25,sh(WL,.95),0) for a in(-1,1)]
        if t%2==0: L=math.hypot(s-2*b,s-2*b-.2)-.5; m=T@R@A(0,0,q-.13)+A(x,y+s/2-.2,z); p.box(*m,L,b*.85,.16,'W',sh(WL,.88),0,T@R@Rz(45),skip='z')
        else: v=T@R@A(0,0,q-.12)+A(x,y+s*.42,z); p.box(v[0],v[1],v[2],s*.3,s*.2,.14,'R','#e6e3d8',0,T@R,skip='z'); p.box(*(T@R@A(0,0,q-.03)+A(x,y+s*.47,z)),s*.07,s*.1,.14,'R','#c2452d',0,T@R,skip='z')
    [f(0,s-.06,-q+s*(i+.5)/4,s-.1,.14,s/4-.08,sh(WL,.92+.06*(i%2)),skip='y') for i in range(4)]
def boxes(p,x,y,z,w,h,d,r=0,seed=1):
    pallet(p,x,y,z,w,d,r); T=Ry(r); g=np.random.default_rng(seed); n=max(1,round((h-.6)/1.5)); hh=(h-.6)/n; a,b=max(1,round(w/2.7)),max(1,round(d/2.7))
    for k in range(n):
        for i in range(a):
            for j in range(b):
                u,v=(w-.25)/a,(d-.25)/b; c=sh(CARD,g.uniform(.9,1.12)); m=T@A(-w/2+.12+u*(i+.5)+g.uniform(-.03,.03),0,-d/2+.12+v*(j+.5)+g.uniform(-.03,.03))+A(x,y+.6+k*hh,z); p.box(*m,u-.07,hh-.05,v-.07,'R',c,0,T,skip='y')
                for s in(-1,1):
                    if (j==b-1 and s>0) or (j==0 and s<0): q=T@A(0,0,s*(v/2-.03))+m; p.box(q[0],q[1]+hh*.38,q[2],u*.34,hh*.16,.1,'R','#e2cfa4',0,T)
    for s in(-1,1): m=T@A(s*w*.24,0,0)+A(x,y+.5,z); p.box(*m,.2,h-.42,d+.06,'R','#2f6fa8',0,T,skip='y')
def two(f,seed=1):
    """the three places of kit.crates: big left, right, small on top"""
    p=Part(); f(p,-3,0,0,5.5,5.6,0,seed); f(p,3.2,0,.6,4.9,5,12,seed+1); f(p,-2.6,5.6,.1,4.5,4.4,8,seed+2); return p
def crates(): return two(lambda p,x,y,z,s,h,r,k:crate(p,x,y,z,h,r,[PLY,sh(PLY,.9),sh(PLY,1.08)][k%3]))
def gboxes(): return two(lambda p,x,y,z,s,h,r,k:boxes(p,x,y,z,s,h,s,r,k))
DR=['#c2452d','#2f6fa8','#d9a42e','#5d6a74']
def gdrums():
    def f(p,x,y,z,s,h,r,k):
        pallet(p,x,y,z,s,s,r); T=Ry(r)
        for i,(a,b) in enumerate(((-1,-1),(1,-1),(1,1),(-1,1))): v=T@A(a*(s/4-.02),0,b*(s/4-.02)); drum(p,x+v[0],y+.6,z+v[2],DR[(k+i//3)%4],s/4-.1,h-.62)
        v=A(x,y+.6+(h-.62)*.5,z); 
    return two(f)
def greels():
    p=Part()
    def reel(at,T,R,w,c):
        q=Part(); [q.lathe([(.35,s0),(R,s0),(R,s0+.34),(.35,s0+.34)],'W',[sh(WL,.86),sh(WL,1.05),sh(WL,.92)],18,ang=20) for s0 in(0,w-.34)]; k=max(3,int(w/.8)); pr=[(R*.72+(.12 if i%2 else 0),.34+(w-.68)*i/(2*k)) for i in range(2*k+1)]; q.lathe(pr,'R',c,18,ang=80); q.cyl(0,-.03,0,.55,w+.06,'M',ST,8)
        for s0 in(-.0,w): [q.cyl(math.cos(a)*R*.5,s0-.06,math.sin(a)*R*.5,.13,.12,'M','#c3cacd',6) for a in(0,2.1,4.2)]
        p.add(q,at,T=T)
    reel((-3,0,0),I3,2.8,3.4,'#2b3238'); reel((-2.6,3.4,.1),I3,2.2,2.4,'#c2452d'); reel((3.2,2.75,-1.7),Rx(90),2.75,4.4,'#2b3238'); [p.slab([(0,0),(1.5,0),(0,.9)],-1.5,1.5,'W',sh(WL,.8),Ry(0 if s>0 else 180),(3.2+s*1.5,0,.5)) for s in(1,-1)]; return p
def gsacks():
    def f(p,x,y,z,s,h,r,k):
        pallet(p,x,y,z,s,s,r); T=Ry(r); g=np.random.default_rng(k); n=max(2,round((h-.6)/1.3)); hh=(h-.6)/n
        for j in range(n):
            for i in range(3):
                R=T@Ry(90*(j%2)+g.uniform(-4,4)); m=T@Ry(90*(j%2))@A(0,0,(i-1)*s*.325)+A(x,y+.6+j*hh-.03,z); w,d=s*.95,s*.32; X=np.linspace(-1,1,5); pr=[]
                rings=[[m+R@A(u*w/2,hh*.5+hh*.62*np.sign(math.sin(a))*abs(math.sin(a))**.7*(1-.45*abs(u)**5),d/2*1.08*np.sign(math.cos(a))*abs(math.cos(a))**.7*(1-.12*abs(u)**5)) for a in np.linspace(0,2*np.pi,9)[:-1]] for u in X]; c=sh(['#cfc6b2','#b9ae98','#d8d0be'][(i+j)%3],1)
                for a,b in zip(rings,rings[1:]):
                    for q in range(8): P=[a[q],a[(q+1)%8],b[(q+1)%8],b[q]]; ce=m+A(0,hh*.5,0); nn=[un((v-ce)*A(1,1,1)-(R@A(1,0,0))*((v-ce)@(R@A(1,0,0)))) for v in P]; p.raw('F',[[P[0],P[1],P[2]],[P[0],P[2],P[3]]],[[nn[0],nn[1],nn[2]],[nn[0],nn[2],nn[3]]],c)
                for ring,sg in((rings[0],-1),(rings[-1],1)): p.raw('F',[[ring[0],ring[q],ring[q+1]] for q in range(1,7)],R@A(sg,0,0),sh(c,.85))
    return two(f)
def goods(w,h,d):
    """loads for a box w x h x d, long side is cut into pallets"""
    p=Part(); L,s,t=(w,d,0) if w>=d else (d,w,90); n=max(1,round(L/5.4)); q=Part(); [boxes(q,-L/2+L*(i+.5)/n,0,0,L/n-.35,h-(.95 if i%2 and h>3 else 0),s-.25,0,i+3) for i in range(n)]; p.add(q,r=t); return p
# --- hides: open to +z, collision in kit.H --------------------------------------------------------------------
def h_crate():
    """huge transport crate, lid on, front open"""
    p=Part(); g=np.random.default_rng(2); b=lambda x,y,z,w,h,d,c,zn='W',**k:p.box(x,y,z,w,h,d,zn,c,**k)
    for s in(-1,1):
        b(s*3.6,.2,0,.34,6.2,6.6,PLY); [b(s*3.84,y,0,.2,.75,7.0,sh(WL,.98),skip='X' if s<0 else 'x') for y in(.0,3.0,5.65)]; [b(s*3.86,.75,z,.24,5.0,.75,WL,skip='yY') for z in(-3.1,3.12)]; [b(s*3.36,.2,z,.16,6.2,.5,sh(WL,.8)) for z in(-1.4,1.4)]; b(s*3.6,.0,3.36,.86,6.4,.42,sh(WL,1.04),b=.05); v=(s*3.98,1.5,0); b(v[0],1.55,0,.1,1.2,1.7,'#e6e3d8','R'); b(s*4.06,1.75,0,.1,.75,.35,'#c2452d','R'); b(s*4.1,2.25,0,.16,.3,.75,'#c2452d','R',T=I3)
        [p.box(s*3.78,y,z,.72,.78,.8,'M','#79838a',.05) for y in(-.02,5.72) for z in(-3.24,)]
    b(0,.0,-3.2,6.7,2.4,.34,PLY); b(0,5.2,-3.2,6.7,1.2,.34,PLY); [b(0,y,-3.43,7.3,.6,.2,WL,skip='Z') for y in(.0,1.8,5.2,5.85)]; b(0,0,0,6.7,.14,6.4,sh(PLY,.8),skip='y'); 
    [b(-3.32+i*1.33,6.4,0,1.27,.42,7.1,sh(WL,g.uniform(.9,1.06))) for i in range(6)]; [b(0,6.8,z,7.8,.26,.6,sh(WL,.86),skip='y') for z in(-2.6,2.6)]; [p.box(-2+i*.9,.14,-1.9+g.uniform(-.3,.5),1.6,.35,1.1,'N','#cdb36a',.12,Ry(g.uniform(-40,40))) for i in range(5)]; return p
def h_vent():
    """big air unit on a roof, open front"""
    p=Part(); C='#cfd5d8'; 
    for s in(-1,1): p.box(s*3.4,.3,0,.5,6.1,8,'R',C,.07); [p.box(s*3.7,1.0+i*.62,-.9,.2,.34,4.6,'M','#8d989f',0,Rz(s*22)) for i in range(7)]; p.box(s*3.68,.9,2.6,.1,4.6,1.7,'R','#b9c1c5'); p.box(s*3.78,3.0,2.0,.14,.6,.2,'M','#39424a'); p.box(s*3.4,0,0,.8,.32,8.1,'M','#5b666e'); p.box(s*3.05,1,-1,.12,4.4,5.2,'M','#7f8b93')
    p.box(0,6.4,0,7.7,.75,8.2,'R',sh(C,.94),.1); p.box(0,.0,-3.7,6.3,2.2,.5,'R',sh(C,.9)); [p.box(0,.35+i*.42,-3.98,5.6,.24,.14,'M','#8d989f') for i in range(4)]; p.box(0,.02,0,6.3,.14,7.4,'M','#8b959c',skip='y')
    p.lathe([(2.7,0),(2.7,.55),(2.4,.7),(2.25,.55),(2.25,.12),(0,.12)],'R',['#7d8890','#8f9aa1','#8f9aa1','#59636b','#252b30'],20,(0,7.1,0),ang=40); [p.box(0,7.4,0,.55,.1,4.2,'M','#aab3b8',0,Ry(i*45)@Rz(12)) for i in range(4)]; p.cyl(0,7.3,0,.5,.32,'M','#d9dee0',10); [p.tube([(-2.5,7.85,a),(2.5,7.85,a)],.05,'M','#d9dee0',4,False) for a in(-1.2,0,1.2)]; p.tube([(2.9,7.1,3.2),(2.9,8,3.2),(3.95,8,3.2),(3.95,0,3.2)],.15,'M','#c4a052',6); return p
def h_tarp():
    p=Part()
    for s in(-1,1):
        for z,h in((-1.75,1),(1.7,1)): boxes(p,s*4.6,0,z,2.4,4,3.3,0,int(5+s+z)) 
    p.box(0,0,-2.8,6.8,1.4,1.1,'W',sh(PLY,.9)); p.box(0,1.45,-2.8,6.6,1.5,1.0,'W',PLY); [p.box(x,0,-2.2,.4,3,.16,'W',WL,skip='yz') for x in(-3,0,3)]
    U,V=np.linspace(-1,1,17),np.linspace(-1,1,11); f=lambda u,v:A(u*6.35*(1-.02*math.cos(v*9)),6.15+.5*math.cos(u*2.9)*math.cos(v*2.0)-7.5*max(abs(u)-.88,0)*(1+.25*math.sin(v*11))-6*max(abs(v)-.9,0)*(1+.3*math.sin(u*15))+.07*math.sin(u*11+v*4),v*4.05); G=[[f(u,v) for u in U] for v in V]; nr=lambda u,v:un(-np.cross(f(u+.02,v)-f(u-.02,v),f(u,v+.02)-f(u,v-.02)))
    NN=[[nr(u,v)*(1 if nr(u,v)[1]>0 else -1) for u in U] for v in V]; col=lambda u,v:H('#3f8f78')*(1+.12*math.sin(u*11+v*4))
    for j in range(10):
        for i in range(16): I=((j,i),(j,i+1),(j+1,i+1),(j+1,i)); P=[G[a][b] for a,b in I]; N=[NN[a][b] for a,b in I]; C=[np.clip(col(U[b],V[a]),0,1) for a,b in I]; p.raw('F',[[P[0],P[1],P[2]],[P[0],P[2],P[3]]],[[N[0],N[1],N[2]],[N[0],N[2],N[3]]],[[C[0],C[1],C[2]],[C[0],C[2],C[3]]]); p.raw('F',[[P[0]-N[0]*.03,P[1]-N[1]*.03,P[2]-N[2]*.03],[P[0]-N[0]*.03,P[2]-N[2]*.03,P[3]-N[3]*.03]],[[-N[0],-N[1],-N[2]],[-N[0],-N[2],-N[3]]],[[C[0]*.8,C[1]*.8,C[2]*.8],[C[0]*.8,C[2]*.8,C[3]*.8]])
    for a in(-1,1):
        for b in(-1,1): p.tube([(a*6.0,5.5,b*3.75),(a*6.9,.05,b*4.7)],.05,'F','#e8e2cf',4,False); p.cyl(a*5.75,0,b*3.62,.15,5.95,'M','#8d989f',6); p.box(a*6.9,-.1,b*4.7,.12,.5,.12,'M','#59636b')
    return p
def pipe(p,x0,y,z,r,L,c,zn='R'): p.lathe([(r*.82,.1),(r*.82,0),(r,0),(r,L),(r*.82,L),(r*.82,L-.1)],zn,c,16,(x0,y,z),'x',ang=20); [p.lathe([(r*.82,q),(0,q)] if i else [(0,q),(r*.82,q)],'R','#1b1f23',16,(x0,y,z),'x') for i,q in enumerate((.5,L-.5))]
def h_pipes():
    p=Part()
    for s in(-1,1):
        for z in(-2.6,2.6): p.box(s*5.4,0,z,.9,8.2,.6,'M','#3f6d92',.06); p.box(s*5.4,0,z,1.4,.25,1.1,'M','#59636b')
        p.box(s*5.4,.25,0,1.0,.5,5,'M','#3f6d92'); p.box(s*5.4,7.1,0,1.1,.5,5.2,'M','#3f6d92',.05); p.bar((s*5.2,.7,2.2),(s*5.2,7.0,-2.2),.35,'M','#4d7fa8'); p.bar((s*5.72,.7,-2.2),(s*5.72,7.0,2.2),.35,'M','#4d7fa8'); p.box(s*5.4,3.4,0,.16,2.6,4.8,'M','#8d989f'); p.box(s*5.4,4.95,-1.9,1.0,.45,2.2,'M','#3f6d92')
    pipe(p,-6.6,1.22,-2.6+.62,1.2,13.2,'#9a5a38','X'); pipe(p,-6.3,6.6,-1.95,1.15,12.6,'#d9a42e'); pipe(p,-6.6,8.6,-1.2,1.0,13,'#9aa5ac','M'); pipe(p,-6.3,8.6,1.1,1.0,12.6,'#9aa5ac','M'); return p
def h_barrels(): p=Part(); [drum(p,x,0,z,c,1.6,5,16) for x,z,c in((-3.4,-1,DR[0]),(0,-2.6,DR[1]),(3.4,-1,DR[0]),(-4,3,DR[2]))]; p.lathe([(0,.0),(1.2,.05),(1.7,.0)][::-1],'R','#3a3630',10,(-1.6,.06,.4)) if 0 else 0; return p
OLD=[l.split('|')[0].strip() for l in open('/root/v6/rail_yard/w/count.txt') if l.startswith('Goods')]
def goods_model(n): return finish(goods(*map(float,re.match(r'Goods([\d.]+)x([\d.]+)x([\d.]+)',n).groups())),back=False)
if __name__=='__main__':
    save({'Crates':crates(),'HideCrate':h_crate()},ao=.32,back=False); save({'GoodBoxes':gboxes(),'GoodDrums':gdrums(),'GoodReels':greels(),'GoodSacks':gsacks(),'HideBarrels':h_barrels(),**{n:goods_model(n) for n in OLD}},back=False); save({'HideVent':h_vent(),'HidePipes':h_pipes(),'HideTarp':h_tarp()})
