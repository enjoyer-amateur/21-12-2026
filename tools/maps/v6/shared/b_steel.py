"""Stairs, walkways, landings, ramps, tanks, vessels, pipe racks, cranes: same names and measures as props.py / props2.py, new look, far fewer triangles.
model(name, REG) -> Part or None. The measures come from the name or from the old builder function (its closure)."""
import re
from lib import *
YE='#e2b02e'; BL='#4a5964'; BR='#5d6d78'; GR='#a9b2b7'; GD='#8c979d'; WL='#b58a5a'
SO=[] # collision of the model that is being built: beams (1, middle, R, size)
def solid(a,b,w,h=None):
    a,b=A(*a),A(*b); d=b-a; l=np.linalg.norm(d); d=d/l; u=A(0,1,0) if abs(d[1])<.95 else A(1,0,0); e=un(np.cross(u,d)); SO.append((1,(a+b)/2,np.stack([e,np.cross(d,e),d],1),A(w,h or w,l)))
def clos(f):
    o=dict(zip(f.__code__.co_freevars,[c.cell_contents for c in (f.__closure__ or ())]))
    if 'f' in o and callable(o['f']) and len(o)==1: return clos(o['f'])
    return o
def rail(p,a,b,y,h=3,c=YE,step=7,z='M'):
    """a,b = (x,z)"""
    L=math.dist(a,b)
    if L<.2: return
    solid((a[0],y+h,a[1]),(b[0],y+h,b[1]),.32); solid((a[0],y+h*.52,a[1]),(b[0],y+h*.52,b[1]),.25); [solid((q[0],y,q[1]),(q[0],y+h,q[1]),.3) for q in(a,b)]
    n=max(1,round(L/step)); f=lambda t:(a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t); [p.tube([(a[0],y+q,a[1]),(b[0],y+q,b[1])],r,z,c,6) for q,r in((h,.15),(h*.52,.1))]
    for i in range(1,n): u,v=f(i/n); solid((u,y,v),(u,y+h,v),.28)
    for i in range(n+1): u,v=f(i/n); p.cyl(u,y-.3,v,.12,h+.3,z,c,6,cap=(0,0)); p.box(u,y,v,.42,.08,.42,z,sh(c,.8),skip='y')
def stair(w,d,h,c):
    p=Part(); n=max(3,round(h/.95)); wood=c in('snowp','wood')
    if c=='snowp':
        for i in range(n): z=d/2-d*(i+.5)/n; y=h*(i+1)/n; p.box(0,y-.9,z,w-.4,.86,d/n+.06,'W',sh('#8f6440',.9+.12*(i%2)),skip='yZ' if 0 else 'y'); p.box(0,y-.1,z-.12,w-.9,.16,d/n-.3,'S','#eef4fa',.06)
        for s in(-1,1):
            x=s*(w/2+.15); p.bar((x,-.5,d/2+.2),(x,h-.35,-d/2),.7,'W','#6d4a30',h=1.5); k=max(2,round(d/7)); [p.cyl(x,h*j/k-.6,d/2-d*j/k,.3,3.9,'W','#7b5638',7) for j in range(k+1)]; [p.cyl(x,h*j/k+3.3,d/2-d*j/k,.34,.14,'S','#f2f6fb',7,cap=(0,1)) for j in range(k+1)]; solid((x,2.8,d/2),(x,h+2.8,-d/2),.4); solid((x,1.5,d/2),(x,h+1.5,-d/2),.3); solid((x,-.5,d/2+.2),(x,h-.35,-d/2),.7,1.5); p.tube([(x,2.8,d/2),(x,h+2.8,-d/2)],.2,'W','#8f6440',6); p.tube([(x,1.5,d/2),(x,h+1.5,-d/2)],.13,'W','#8f6440',5)
        return p
    for i in range(n):
        z=d/2-d*(i+.5)/n; y=h*(i+1)/n-(.09 if i==n-1 else .03); g=d/n
        p.box(0,y-.22,z,w-.7,.22,g*.92,'Q',sh(GR,.95+.07*(i%2))); p.box(0,y-.34,z+g*.46,w-.72,.4,.14,'M',YE); [p.box(s*(w/2-.4),y-.55,z,.16,.31,g*.7,'M',BR,skip='yY') for s in(-1,1)]
    for s in(-1,1):
        x=s*(w/2-.17); p.bar((x,-.1,d/2),(x,h-.4,-d/2),.34,'M',BL,h=1.25); p.bar((x+s*.12,.46,d/2),(x+s*.12,h+.16,-d/2),.62,'M',BL,h=.18); p.box(x,-.1,d/2-.3,.8,.3,1.2,'M',BL,skip='y')
        a=A(x,3,d/2-.4); b=A(x,h+3,-d/2+.2); solid(a,b,.32); solid(a-A(0,1.35,0),b-A(0,1.35,0),.25); solid(a,a-A(0,3,0),.3); solid(b,b-A(0,3,0),.3); solid((x,-.1,d/2),(x,h-.4,-d/2),.4,1.25); p.tube([a-A(0,2.9,0),a,b,b-A(0,2.9,0)],.15,'M',YE,6); p.tube([a-A(0,1.35,0),b-A(0,1.35,0)],.1,'M',YE,5,False); k=max(1,round(d/6)); [p.cyl(*(a+(b-a)*i/k-A(0,3,0)),.12,3,'M',YE,6,cap=(0,0)) or 0 for i in range(1,k)]; [solid(a+(b-a)*i/k-A(0,3,0),a+(b-a)*i/k,.3) for i in range(1,k)]
    if d>30: # a post under the long ones
        m=h*.55; [solid((s*(w/2-.9),0,d/2-d*.55),(s*(w/2-.9),m-1.0,d/2-d*.55),.7) for s in(-1,1)]; [p.box(s*(w/2-.9),-.0,d/2-d*.55,.7,m-1.0,.7,'M',BL,skip='yY') for s in(-1,1)]; p.box(0,m-1.4,d/2-d*.55,w-1.2,.6,.6,'M',BL); [p.box(s*(w/2-.9),0,d/2-d*.55,1.6,.35,1.6,'C','#a9aaa6') for s in(-1,1)]
    return p
def deck(p,w,d,y=0):
    """plates on a frame, long side z, top at y"""
    for s in(-1,1): p.box(s*(w/2-.22),y-1.5,0,.44,1.5,d,'M',BL); p.box(s*(w/2-.02),y-1.45,0,.14,.18,d,'M',sh(BL,1.2)); p.box(s*(w/2-.02),y-.24,0,.14,.24,d,'M',YE)
    n=max(1,round(d/4)); [p.box(0,y-.26,-d/2+d*(i+.5)/n,w-.86,.22,d/n-.1,'Q',sh(GR,.94+.09*(i%2))) for i in range(n)]; p.box(0,y-1.1,0,.5,.84,d-.6,'M',BR,skip='zZ'); m=max(1,round(d/7)); [p.box(0,y-1.2,-d/2+d*i/m+(.25 if i==0 else -.25 if i==m else 0),w-.8,.92,.4,'M',BR) for i in range(m+1)]
def walk(w,L,r):
    p=Part(); deck(p,w,L)
    if r: [rail(p,(s*(w/2-.22),-L/2+.3),(s*(w/2-.22),L/2-.3),0) for s in(-1,1)]
    return p
def landing(v):
    p=Part(); w,d,R,G,y,low=(v[k] for k in('w','d','R','G','y','low')); deck(p,w,d); [p.box(0,-1.5,s*(d/2-.2),w-.8,1.5,.4,'M',BL) for s in(-1,1)]; [p.box(0,-.24,s*(d/2-.02),w,.24,.14,'M',YE) for s in(-1,1)]
    for a,b,e,g in R: q=lambda u,h:u-math.copysign(.25,u) if abs(abs(u)-h/2)<.05 else u; rail(p,(q(a,w),q(b,d)),(q(e,w),q(g,d)),0)
    for a,b in G:
        f=low-y; SO.append((2,A(a,f/2-.7,b),I3,A(1.2,-f-1.4,1.2))); p.cyl(a,f,b,.55,-f-1.4,'M',BR,10,cap=(0,0)); p.cyl(a,-2.0,b,.8,.5,'M',BL,10); p.box(a,f-.3,b,2.3,.75,2.3,'C','#a9aaa6',.1); p.cyl(a,f+.4,b,.75,.25,'M',BL,10,cap=(0,1)); [p.bar((a,-4.6,b),(a+(3 if a<0 else -3)*u,-1.4,b+(3 if b<0 else -3)*(1-u)),.36,'M',BL) for u in(0,1)]
        if -f>8: p.cyl(a,f+2.5,b,.6,1.2,'M',YE,10,cap=(0,0))
    if len(G)==2 and y-low>13.5 and math.dist(*G)<26: (a,b),(c,e)=G; k=low-y+7.6; p.bar((a,k,b),(c,-2.2,e),.28,'M',BR); p.bar((c,k,e),(a,-2.2,b),.28,'M',BR) # braces stay over the heads
    return p
def plank(w,d,h,c):
    p=Part(); L=math.hypot(d,h); T=Rx(math.degrees(math.atan2(h,d))); n=max(3,round(L/2.4)); f=lambda x,y,z:T@A(x,y,z)+A(0,h/2,0); q=lambda x,y,z,a,b,e,zn,cl,**k:p.box(*(f(x,y+b/2,z)-A(0,b/2,0)),a,b,e,zn,cl,0,T,**k)
    if c=='wood': [q(0,-.3,-L/2+L*(i+.5)/(n*2),w-.2,.26,L/(n*2)-.08,'W',sh(WL,.9+.1*(i%2))) for i in range(n*2)]; [q(s*(w/2-.3),-.7,0,.4,.4,L,'W',sh(WL,.75)) for s in(-1,1)]; return p
    q(0,-.24,0,w-.5,.2,L,'Q',YE if c=='yellow' else '#b9c0c4'); [q(0,-.05,-L/2+L*(i+.5)/n,w-.7,.09,.22,'M',sh(GD,.9),skip='y') for i in range(n)]; [q(s*(w/2-.17),-.3,0,.3,.55,L,'M',YE if c!='yellow' else BL) for s in(-1,1)]; return p
def tank(d,h):
    r=d/2; p=Part(); W='#ffffff'; k=max(3,round(h/5)); n=28; pr=[(r+.35,-.0),(r+.35,.45),(r,.5)]+[(r,h*i/k) for i in range(1,k+1)]+[(r-.12,h+.05),(r*.52,h+.3)]; c=[sh(W,.55),sh(W,.6)]+[sh(W,1-.05*(i%2)) for i in range(k)]+[sh(W,.8),sh(W,.97)]; p.lathe(pr,'P',c,n,ang=20)
    for i in range(1,k): p.lathe([(r-.02,h*i/k-.09),(r+.07,h*i/k-.09),(r+.07,h*i/k+.09),(r-.02,h*i/k+.09)],'P',sh(W,.8),n)
    g=np.random.default_rng(int(d*3+h))
    for i in range(k):
        for j in range(5): a=j*1.2566+(i%2)*.63; y0=max(h*i/k,.5); p.box(r*math.cos(a),y0+.1,r*math.sin(a),.14,h*(i+1)/k-y0-.2,.16,'P',sh(W,.82),T=Ry(-math.degrees(a)),skip='xyY')
    p.lathe([(r-.02,h*.70),(r+.1,h*.70),(r+.1,h*.70+1.4),(r-.02,h*.70+1.4)],'R','#c8512f',n) if h>12 else 0
    p.cyl(0,h-.1,0,r*.5,1.25,'M','#9aa5ac',18,cap=(0,1)); p.cyl(0,h+1.15,0,r*.5+.12,.14,'M','#7d8890',18,cap=(1,1)); p.cyl(r*.2,h+1.25,0,.75,.7,'M','#8d989f',10); p.cyl(r*.2,h+1.95,0,.9,.14,'M','#c3cacd',10); p.tube([(-r*.2,h+1.2,.4),(-r*.2,h+2.6,.4),(-r*.2-.7,h+2.6,.4),(-r*.2-.7,h+2.1,.4)],.2,'M','#c4a052',7)
    m=20; pt=lambda q,y:A(math.cos(math.radians(q*18))*(r-.3),y,math.sin(math.radians(q*18))*(r-.3))
    for q in range(m):
        if q not in(4,5): [p.tube([pt(q,h+y),pt(q+1,h+y)],t,'M',YE,5,False) for y,t in((3,.12),(1.6,.08))]
        if q!=5: p.cyl(*pt(q,h),.1,3,'M',YE,5,cap=(0,0))
    # valve, man hole, gauge
    p.cyl(r-.2,1.9,0,.7,1.5,'M','#6f7c84',10,'x'); p.cyl(r+1.1,1.9,0,1.0,.25,'M','#8d989f',10,'x'); p.cyl(r+1.35,1.9,0,.6,1.1,'M','#c8512f',10,'x'); p.cyl(r+1.9,2.4,0,.16,1.0,'M','#c3cacd',6); p.lathe([(.55,0),(.7,0),(.7,.14),(.55,.14),(.55,0)],'M','#c8512f',12,(r+1.9,3.4,0)); [p.box(r+1.9,3.42,0,1.2,.09,.12,'M','#c8512f',T=Ry(a)) for a in(0,90)]
    a=math.radians(-60); T=Ry(60); v=A(math.cos(a)*r,3.2,math.sin(a)*r); p.cyl(*v,1.35,.45,'P',sh(W,.75),14,'x',T=T); p.cyl(*(v+T@A(.45,0,0)),1.5,.16,'M','#8d989f',14,'x',T=T); a=math.radians(200); p.box((r+.14)*math.cos(a),2,(r+.14)*math.sin(a),.2,h*.6,.5,'M','#e6eaeb',T=Ry(-200)); return p
def vessel(L,d,leg=2.4):
    r=d/2; y=leg+r-.4; p=Part(); W='#ffffff'; pr=[(0,0),(r*.5,.1*r),(r*.8,.32*r),(r*.95,.6*r),(r,.95*r),(r,L-.95*r),(r*.95,L-.6*r),(r*.8,L-.32*r),(r*.5,L-.1*r),(0,L)]; p.lathe(pr,'P',W,22,(-L/2,y,0),'x',ang=50)
    for q in(-.34,-.12,.12,.34): p.lathe([(r-.02,L*q-.12),(r+.09,L*q-.12),(r+.09,L*q+.12),(r-.02,L*q+.12)],'M','#9aa5ac',22,(0,y,0),'x')
    for x in(-L*.27,L*.27):
        a=np.linspace(math.radians(205),math.radians(335),8); pol=[(-r*.92,0),(r*.92,0)]+[( (r+.1)*math.cos(t),y+(r+.1)*math.sin(t)) for t in a[::-1]]; p.slab(pol,-.45,.45,'M',BR,Ry(90),(x,0,0)); p.box(x,-.05,0,2.8,.55,d*1.02,'C','#a9aaa6',.08); [p.box(x,.5,z,1.5,y-r*.75,.2,'M',BL) for z in(-r*.6,0,r*.6)]
    p.cyl(-L*.2,y+r-.25,0,.95,.9,'P',sh(W,.8),12); p.cyl(-L*.2,y+r+.6,0,1.12,.2,'M','#8d989f',12); [p.cyl(-L*.2+.9*math.cos(t),y+r+.8,.9*math.sin(t),.09,.1,'M','#c3cacd',4) for t in np.arange(8)*math.pi/4]
    p.cyl(L*.08,y+r-.2,0,.5,1.3,'M','#8d989f',10); p.cyl(L*.08,y+r+1.05,0,.72,.18,'M','#c3cacd',10); p.tube([(L*.08,y+r+1.2,0),(L*.08,y+r+1.9,0),(L*.4,y+r+1.9,0),(L*.45,y+r+1.4,.4),(L*.45,y,r+.55),(L*.45,.3,r+.55)],.3,'M',YE,8); p.cyl(L*.45,1.6,r+.55,.5,.7,'M','#c8512f',8); p.lathe([(.4,0),(.55,0),(.55,.12),(.4,.12),(.4,0)],'M','#c8512f',10,(L*.45,2.0,r+1.15),'z'); p.cyl(L*.45,2.0,r+.9,.1,.3,'M','#c3cacd',5,'z')
    p.cyl(L*.18,y+.3,r-.1,.5,.25,'R','#f0f1ee',12,'z'); p.box(L*.18,y+.3,r+.18,.08,.4,.06,'R','#c2452d'); 
    if r>3: k=int((y+r)/1.1); [p.box(-L*.2,.5+i*1.1,-(math.sqrt(max(0,(r+.5)**2-min(max(.5+i*1.1-y,0),r)**2)) if .5+i*1.1>y else r+.5),1.2,.12,.2,'M',YE) for i in range(k)]
    return p
def pipes(L,y,n):
    p=Part(); C=('#9aa5ac',YE,'#a5603c')
    for i in range(n):
        z=(i-(n-1)/2)*3; c=C[i%3]; p.cyl(-L/2,y+2.08,z,1.05,L,'M' if i%3!=2 else 'X',c,12,'x'); m=int(L//13)+1
        for k in range(1,m+1): q=-L/2+k*L/(m+1); p.lathe([(1.0,-.42),(1.34,-.42),(1.34,-.1),(1.12,-.1),(1.12,.1),(1.34,.1),(1.34,.42),(1.0,.42)],'M',sh(c,.82),12,(q,y+2.08,z),'x',ang=20)
    k=max(2,int(L//26)+1)
    for i in range(k):
        x=-L/2+L*(i+.5)/k; p.box(x,y,0,1.3,.95,n*3+2,'M',BL); p.box(x,y+.85,0,1.7,.16,n*3+2,'M',sh(BL,1.2))
        for s in(-1,1): z=s*(n*1.5+.6); p.box(x,0,z,1.2,y,1.2,'M',BL); p.box(x,-.1,z,2.4,.6,2.4,'C','#a9aaa6',.08); p.bar((x,y*.6,z),(x,y+.2,s*n*.8),.42,'M',BR); p.box(x,2.2,z,1.36,1.3,1.36,'M',YE,skip='yY')
        if y>13: p.bar((x,7.6,-(n*1.5+.6)),(x,y-.2,n*1.5+.6),.26,'M',BR); p.bar((x,7.6,n*1.5+.6),(x,y-.2,-(n*1.5+.6)),.26,'M',BR)
    if n>1: z=-(n-1)/2*3; p.cyl(L*.2,y+2.9,z,.16,1.3,'M','#c3cacd',6); p.lathe([(.8,0),(1.0,0),(1.0,.16),(.8,.16),(.8,0)],'M','#c8512f',12,(L*.2,y+4.1,z)); [p.box(L*.2,y+4.13,z,1.8,.1,.16,'M','#c8512f',T=Ry(a)) for a in(0,90)]
    return p
def lattice(p,s0,s1,h,c,step,t,y0=0,cx=0,cz=0,z='M'):
    n=max(1,round(h/step)); f=lambda i:(s0+(s1-s0)*i/n)/2
    for a in(-1,1):
        for b in(-1,1): p.bar((cx+a*s0/2,y0,cz+b*s0/2),(cx+a*s1/2,y0+h,cz+b*s1/2),t,z,c,skip='zZ')
    for i in range(n):
        q0,q1=f(i),f(i+1); y,Y=y0+h*i/n,y0+h*(i+1)/n; g=1 if i%2 else -1
        for s in(-1,1): p.bar((cx-q1,Y,cz+s*q1),(cx+q1,Y,cz+s*q1),t*.55,z,c,skip='zZ'); p.bar((cx+s*q1,Y,cz-q1),(cx+s*q1,Y,cz+q1),t*.55,z,c,skip='zZ'); p.bar((cx-q0*g,y,cz+s*q0),(cx+q1*g,Y,cz+s*q1),t*.42,z,sh(c,.92),skip='zZ'); p.bar((cx+s*q0,y,cz-q0*g),(cx+s*q1,Y,cz+q1*g),t*.42,z,sh(c,.92),skip='zZ')
def crane(h,boom):
    p=Part(); lattice(p,5.4,5.4,h,YE,5.6,.7); p.box(0,-.2,0,8.6,1.4,8.6,'C','#a9aaa6',.15); [p.box(a*2.7,1.2,b*2.7,1.7,.4,1.7,'M',BL) for a in(-1,1) for b in(-1,1)]; [p.box(-.7+s*.45,1,2.0,.12,h-1,.12,'M',GR,skip='yY') for s in(-1,1)]; [p.box(-.7,1.6+i*1.4,2.0,.9,.1,.1,'M',GR,skip='xX') for i in range(int((h-2)/1.4))]
    p.cyl(0,h-.6,0,3.5,1.1,'M',BL,16); p.box(0,h-1.3,0,7.4,.3,7.4,'Q',GD); [rail(p,(a*3.6,-3.6),(a*3.6,3.6),h-1.0,2.6,YE,9) for a in(-1,1)]
    y0=h+.5; L0,L1=-14,boom; n=round((L1-L0)/6); X=lambda i:L0+(L1-L0)*i/n; [p.bar((L0,y0,a),(L1,y0,a),.46,'M',YE) for a in(-1.4,1.4)]; p.bar((L0+4,y0+3,0),(L1-3,y0+3,0),.46,'M',YE)
    for i in range(n):
        for a in(-1.4,1.4): m=(X(i)+X(i+1))/2; p.bar((X(i),y0,a),(m,y0+3,0),.22,'M',sh(YE,.92),skip='zZ'); p.bar((m,y0+3,0),(X(i+1),y0,a),.22,'M',sh(YE,.92),skip='zZ')
        p.bar((X(i),y0,-1.4),(X(i+1),y0,1.4),.2,'M',sh(YE,.92),skip='zZ')
    p.box((L0-4)/2+.5,y0+.2,0,abs(L0)-4,.14,1.6,'Q',GD); lattice(p,2.6,.9,10.6,YE,3.4,.4,h+.6); [p.tube([(0,h+11,0),(q,y0+3 if q>0 else y0+.3,0)],.1,'M','#39424a',4,False) for q in(boom*.45,boom*.85,L0+2)]; p.cyl(0,h+11,0,.25,.5,'G','#ff5a4a',8)
    [p.box(-9.2-i*1.35,h-3,0,1.25,3.4,4.2-.2*(i%2),'C',sh('#a9aaa6',.95+.08*(i%2)),.08) for i in range(4)]; p.box(-6.6,h+1.0,0,3.6,2.2,2.6,'R','#d5dadc',.1); p.cyl(-6.6,h+1.6,1.3,.9,.3,'M',BL,10,'z')
    # cab with big windows
    p.box(3.7,h-5.2,3.0,3.8,.5,3.8,'R','#eceeea'); p.box(3.7,h-.9,3.0,4.0,.45,4.0,'R','#eceeea',.08); p.box(3.7,h-4.75,3,3.6,1.3,3.6,'R','#d9642e'); p.box(3.7,h-3.45,3,3.45,2.6,3.45,'R','#22384a'); [p.box(3.7+a*1.75,h-3.5,3+b*1.75,.24,2.7,.24,'R','#eceeea') for a in(-1,1) for b in(-1,1)]; p.bar((5.5,h-3.4,1.6),(5.5,h-1.0,2.9),.35,'R','#35536b')
    p.box(boom-6,h-.15,0,3.6,.7,3.6,'M',BL,.08); [p.cyl(boom-6+a,h+.0,b-.15,.42,.3,'R','#23282c',8,'z') for a in(-1.2,1.2) for b in(-1.5,1.5)]; [p.tube([(boom-6+a,h,0),(boom-6+a,h*.55,0)],.07,'M','#2a2f35',4,False) for a in(-.45,.45)]
    p.box(boom-6,h*.55-1.5,0,2.0,1.9,1.1,'M',YE,.12); [p.box(boom-6+a,h*.55-1.45,0,.3,1.8,1.16,'R','#23282c') for a in(-.45,.45)]; X0=boom-6; hk=[(X0,h*.55-1.4,0),(X0,h*.55-2.3,0)]+[(X0+.6*math.sin(t)-.0,h*.55-2.95-.65*math.cos(t)*-1-.65*0,0) for t in np.linspace(0,4.2,7)[1:]]; p.tube(hk,.2,'M','#39424a',6); return p
def model(n,reg=None):
    f=lambda rx:(lambda m:[float(v) for v in m.groups()] if m else None)(re.match(rx+'$',n)); N=r'([\d.]+)'
    v=clos(reg) if reg is not None and getattr(reg,'__closure__',None) else {}
    if n.startswith('Plank') and reg is not None and reg.__defaults__: q=reg.__defaults__[0]; return plank(q['w'],q['d'],q['h'],q['c'])
    if m:=re.match(f'Plank{N}x{N}x{N}([a-z])$',n): return plank(*map(float,m.groups()[:3]),{'w':'wood','y':'yellow'}.get(m[4],'dark'))
    if m:=re.match(f'Stair{N}x{N}x{N}([a-z])$',n): return stair(v.get('w',float(m[1])),v.get('L_',float(m[2])),v.get('h',float(m[3])),v.get('c','stairs'))
    if m:=re.match(f'Walk{N}x{N}(r?)$',n): return walk(v.get('w',float(m[1])),v.get('L_',float(m[2])),bool(m[3]))
    if n.startswith('Landing'): return landing(v) if 'R' in v else None
    if q:=f(f'Tank{N}x{N}'): return tank(*q)
    if q:=f(f'Vessel{N}x{N}'): return vessel(*q)
    if q:=f(f'Pipes{N}x{N}x{N}'): return pipes(q[0],q[1],int(q[2]))
    if q:=f(f'Crane{N}x{N}'): return crane(*q)
PRE=('Plank','Stair','Walk','Landing','Tank','Vessel','Pipes','Crane')
def solids(n): # short lists: only the hand rails of stairs, decks and their rails have boxes in the map already
    return [o for o in SO if o[0]==1 and .2<o[3][0]<.45 and o[3][2]>4 and o[3][1]<.45] if n.startswith('Stair') else None
def zones(n,reg=None): SO.clear(); p=model(n,reg); return p and finish(p,ao=.45,rays=32,back=n.startswith('Crane'),floor=n.startswith(('Tank','Vessel','Pipes','Plank')))
if __name__=='__main__':
    if 'solid' in sys.argv: finish=lambda *a,**k:{'x':1}
    import v6; v6.load=(lambda o:lambda k:None if k=='shared' else o(k))(v6.load); import chk,maps2 as MM,props2 as P2; N={}; Sd={}
    for F in MM.MAPS:
        try: m=chk.ready(F)
        except Exception as e: print('!!',F.__name__,e); continue
        for q in m.X:
            if q['s']=='mod' and q['m'].startswith(PRE) and q['m'] not in N and not(q['m'].startswith('Tanker')) and q['m'] not in __import__('natural').NEW: 
                z=zones(q['m'],P2.REG[q['m']]); N.update({q['m']:z} if z else {}); Sd[q['m']]=solids(q['m'])
    if 'solid' not in sys.argv: save(N)
    pickle.dump({k:v for k,v in Sd.items() if v},open(D+'steel_solid.pkl','wb'))
