"""Buildings with the same openings as kit.hall (N,E,S,W: D door, O open, W window band, B bullet hole, X solid), but as real houses."""
from mk import *
from dam import CON,CON2,CON3,ST,ST2,YE,ZN
class Side:
    """one wall: local u along it, seen from outside to the right, o = studs outwards"""
    def __init__(s,m,px,pz,r,ln,t): s.m=m; s.p=A(px,0,pz); s.r=r; s.T=Ry(r); s.ln=ln; s.t=t
    def b(s,u,y,o,w,h,d,c,zone='R',bev=.06,tilt=0): # o = middle of the box, 0 = middle of the wall
        T=s.T@Rx(tilt) if tilt else s.T; s.m.box(*(s.T@A(u,y,o)+s.p),w,h,d,c,bev,T,zone)
def sides(m,w,d,t=1.4): return [Side(m,0,-d/2+t/2,180,w,t),Side(m,w/2-t/2,0,90,d-2*t,t),Side(m,0,d/2-t/2,0,w,t),Side(m,-w/2+t/2,0,-90,d-2*t,t)]
def opening(q,L,h,dw=12):
    """solid parts of a wall: (u0,u1,y0,y1)"""
    a=L/2
    if q=='X': return [(-a,a,0,h)]
    if q=='D': return [(-a,-dw/2,0,h),(dw/2,a,0,h),(-dw/2,dw/2,min(10,h-1),h)]
    if q=='O': return [(-a,-a+2,0,h),(a-2,a,0,h),(-a+2,a-2,h-2,h)]
    if q=='B': return [(-a,a,0,3.3),(-a,a,5.9,h),(-a,-1.3,3.3,5.9),(1.3,a,3.3,5.9)]
    n=max(2,round(L/14)+1); P=[-a+.6+i*(L-1.2)/(n-1) for i in range(n)]; return [(-a,a,0,3.4),(-a,a,8,h)]+[(p-.6,p+.6,3.4,8) for p in P]
def walls(m,w,d,h,code,dw,col,zone,inn,skin,frame,sash='#8fb4c4',leaf=None,lz='R'):
    """skin(side,u0,u1,y0,y1) dresses the outside"""
    for S_,q in zip(sides(m,w,d),code):
        L_=S_.ln; m.L=5
        for u0,u1,y0,y1 in opening(q,L_,h,dw): S_.b((u0+u1)/2,y0,.1,u1-u0,y1-y0,1.1,col,zone,.04); S_.b((u0+u1)/2,y0,-.58,u1-u0,y1-y0,.24,inn,'L',.02)
        m.L=0
        for u0,u1,y0,y1 in opening(q,L_,h,dw): skin(S_,u0,u1,y0,y1,q)
        if q=='W':
            n=max(2,round(L_/14)+1); P=[-L_/2+.6+i*(L_-1.2)/(n-1) for i in range(n)]; S_.b(0,3.32,.3,L_-.2,.22,1.9,frame,lz,.05); S_.b(0,7.9,.3,L_-.2,.26,1.9,frame,lz,.05)
            for a,b in zip(P,P[1:]):
                a+=.6; b-=.6; k=max(1,round((b-a)/4.2))
                for i in range(k): # sashes tilted outwards at the top
                    u=a+(b-a)*(i+.5)/k; e=(b-a)/k; i and S_.b(a+(b-a)*i/k,3.4,.3,.22,4.6,.5,frame,lz,.03); S_.b(u,6.0,1.15,e-.4,1.95,.07,sash,'V',.01,-32); S_.b(u,5.92,1.68,e-.24,.18,.2,frame,lz,.02,-32); [S_.b(u+s*(e/2-.2),6.0,1.15,.16,2.1,.2,frame,lz,.02,-32) for s in(-1,1)]
        if q=='B': [S_.b(s*1.45,3.0,.35,.3,3.2,1.7,frame,lz,.04) for s in(-1,1)]; [S_.b(0,y,.35,3.2,.3,1.7,frame,lz,.04) for y in(3.0,5.9)]
        if q=='D':
            [S_.b(s*(dw/2+.2),0,.15,.5,10.2,1.9,frame,lz,.05) for s in(-1,1)]; S_.b(0,10,.15,dw+.9,.45,1.9,frame,lz,.05); S_.b(0,-.12,0,dw,.24,1.9,CON3,'C',.03)
            if leaf: leaf(S_,dw,L_)
def slide(col,col2):
    """sliding door leaf, pushed to the side, on a rail"""
    def f(S_,dw,L_):
        e=min(dw*.8,L_/2-dw/2-.3)
        if e<2.4: return
        u=dw/2+e/2+.1; S_.b(u,.3,1.0,e,9.6,.24,col,'R',.04); [S_.b(u,y,1.14,e-.1,.5,.14,col2,'R',.03) for y in(.4,4.9,9.3)]; [S_.b(u+s*(e/2-.25),.3,1.14,.5,9.6,.14,col2,'R',.03) for s in(-1,1)]; S_.b(e/2,10.5,1.05,dw+e*.9,.3,.24,ST2,'M',.03); S_.b(u-e/2+.7,4.2,1.3,.14,1.4,.14,'#d5dade','M',.03)
    return f
def flatroof(m,w,d,h,edge,top,zone,ez='M',rim=.45,over=1.0):
    """level roof, top at h+1, with a raised edge outside of the walking area"""
    m.L=5; m.b(0,h-.02,0,w+1.4,1,d+1.4,top,zone,.02); m.L=0
    for s in(-1,1): m.b(0,h-.4,s*(d/2+over),w+2*over+.5,1.4+rim,.5,edge,ez,.08); m.b(s*(w/2+over),h-.4,0,.5,1.4+rim,d+2*over-.5,edge,ez,.08)
    for s in(-1,1): m.b(0,h-.5,s*(d/2+over*.5),w+2*over,.2,over,shade(edge,.8),ez,.02); m.b(s*(w/2+over*.5),h-.5,0,over,.2,d,shade(edge,.8),ez,.02)
def beams(m,w,d,h,n,c,zone='M',t=.8,b=.5): [m.b(-w/2+w*(i+.5)/n,h-t,0,b,t,d-1.4,c,zone,.05) for i in range(n)]
def lamps(m,P,y,L=3): [(m.b(x,y,z,L,.22,.7,'#fff3d6','G',.05),m.b(x,y+.2,z,L+.2,.2,.9,ST2,'M',.04)) for x,z in P]
WO,WO2,WO3='#d09a60','#b07f4a','#8f6540'
def lodge():
    """visitor centre 36x26x13 DWWB: timber boards on a stone foot, grass roof, terrace door"""
    m=K(); w,d,h=36,26,13
    def skin(S_,u0,u1,y0,y1,q):
        ya=max(y0,2.2)
        if y1-ya>.4:
            k=max(1,round((u1-u0)/1.15)); [S_.b(u0+(u1-u0)*(i+.5)/k,ya,.74,(u1-u0)/k-.09,y1-ya,.2,shade(WO,.88+.24*(((i*7+int(u0*3))%5)/5)),'W',.03) for i in range(k)]
        if y0<1: k=max(1,round((u1-u0)/2.6)); [S_.b(u0+(u1-u0)*(i+.5)/k,j*1.1-.2,.84,(u1-u0)/k-.06,1.06 if j else 1.26,.42,shade('#a19c92',.86+.26*((i*5+j*3)%4)/4),'K',.1) for i in range(k) for j in(0,1)]; S_.b((u0+u1)/2,2.15,.86,u1-u0,.2,.6,CON2,'C',.05)
    walls(m,w,d,h,'DWWB',12,WO2,'W','#e4d9c3',skin,'#3f5a4a',leaf=slide('#c08a52','#96683a'),lz='W')
    for a in(-1,1):
        for b in(-1,1): m.b(a*(w/2+.1),0,b*(d/2+.1),1.3,h,1.3,WO3,'W',.12)
    m.b(0,0,0,w-1,.12,d-1,'#a77b4e','W',.02); [m.b(-w/2+1.5*(i+.5),.1,0,1.42,.07,d-2.6,shade('#b88a58',.9+.2*((i*3)%4)/4),'W',.02) for i in range(1,23)]
    m.L=4; m.b(0,h-.08,0,w+1.2,.95,d+1.2,'#6d8f45','N',.05); m.L=0; m.b(0,h-.3,0,w-1,.25,d-1,'#cfa673','W',.03); over=1.3
    for s in(-1,1): m.b(0,h-.7,s*(d/2+over),w+2*over+.6,1.9,.45,WO3,'W',.08); m.b(s*(w/2+over),h-.7,0,.45,1.9,d+2*over,WO3,'W',.08); m.b(0,h-.75,s*(d/2+.6),w+2.4,.2,1.4,WO,'W',.02); m.b(s*(w/2+.6),h-.75,0,1.4,.2,d,WO,'W',.02)
    [m.b(x,h-1.5,0,.7,1.0,d+2.2,WO2,'W',.08) for x in(-14,-7,0,7,14)]; lamps(m,[(-10.5,0),(10.5,0)],h-1.6)
    for i in range(3): T=Rx(-24); m.box(-11+i*7,h+1.6,-6.4,6.2,.16,3.6,'#1f2f4a',.03,T,'R'); [m.box(-11+i*7+a,h+1.72,-6.4,.06,.1,3.5,'#8fa3b8',.01,T,'M') for a in(-2,0,2)]; [m.b(-11+i*7+a,h+.8,-7.5,.16,1.9,.16,ST,'M',.03) for a in(-2.6,2.6)]; [m.b(-11+i*7+a,h+.8,-5.1,.16,.7,.16,ST,'M',.03) for a in(-2.6,2.6)]
    r=np.random.default_rng(3)
    for i in range(26): x,z=r.uniform(-16.5,16.5),r.uniform(-1,11.5); m.lathe([(0,0),(.05,.3),(.16,.8),(0,1.0)],('#7ea24a','#93ad4f','#d8c14a','#c96f8a')[i%4],5,(x,h+.8,z),'y','N')
    # model of the dam in a glass case, posters
    m.b(8,0,-5,5,2.6,3,WO3,'W',.08); m.b(8,2.6,-5,4.8,.12,2.8,'#6d8f45','N',.02); m.b(8,2.7,-5,4.4,.9,.35,CON,'C',.04); m.b(8,2.72,-5.8,4.4,.5,1.1,'#3f86a8','R',.02); m.b(8,2.7,-5,4.9,1.5,2.9,'#cfe6ee','V',.02)
    for i,c in enumerate(('#3f86a8','#c98a3a','#5b8a4e')): m.b(-w/2+1.55,4,-7+i*4.4,.12,4,3,'#f0ece0','R',.03); m.b(-w/2+1.63,5,-7+i*4.4,.1,2.7,2.6,c,'R',.02)
    return m.out(6,.4,wear=.07)
def industrial(w,d,h,code,dw,base,rib,leafc,roofc,extra=None):
    """works building: concrete frame, corrugated sheets, level roof with skylights"""
    m=K()
    def skin(S_,u0,u1,y0,y1,q):
        ya=max(y0,2.4)
        if y1-ya>.5:
            k=max(1,round((u1-u0)/.95)); [S_.b(u0+(u1-u0)*(i+.5)/k,ya,.72,(u1-u0)/k*.55,y1-ya,.2,shade(rib,1+.04*((i*3)%3-1)),'Y',.05) for i in range(k)]
        if y0<1: S_.b((u0+u1)/2,-.2,.76,u1-u0,2.6,.36,CON2,'C',.06); S_.b((u0+u1)/2,2.36,.8,u1-u0,.16,.5,shade(CON2,.85),'C',.03)
    walls(m,w,d,h,code,dw,shade(rib,.86),'Y',base,skin,ST2,leaf=slide(leafc,shade(leafc,.72)),lz='M')
    for a in(-1,1):
        for b in(-1,1): m.b(a*(w/2-.3),-.2,b*(d/2-.3),1.9,h+.2,1.9,CON,'C',.12); m.tube([(a*(w/2+1.0),h,b*(d/2-1.7)),(a*(w/2+.85),h-1.2,b*(d/2-1.7)),(a*(w/2+.85),.2,b*(d/2-1.7))],.2,ST,7,'M')
    m.L=5; m.b(0,-.02,0,w-1,.28,d-1,CON2,'C',.02); m.L=0; m.b(0,.2,0,w-6,.16,.3,YE,'R',.01); flatroof(m,w,d,h,ST2,roofc,'C'); m.b(0,h-.35,0,w-2,.34,d-2,'#d3cfc4','Y',.02); n=max(3,round(w/7)); beams(m,w,d,h-.3,n,ST); lamps(m,[(x*w*.25,0) for x in(-1,1)] if w>24 else [(0,0)],h-1.5)
    if extra: extra(m)
    return m.out(6,.4,wear=.06,streak=.10)
def sky(m,x,z,y,w=5,d=3): m.b(x,y-.1,z,w,.7,d,ST2,'M',.06); m.b(x,y+.55,z,w-.3,.16,d-.3,'#a9c8d4','V',.04); [m.b(x-w/2+w*i/3,y+.6,z,.16,.2,d,ST2,'M',.03) for i in range(4)]
def vent(m,x,z,y,r=.8,h=1.6): m.lathe([(r,0),(r,h),(r*1.5,h),(r*1.5,h+.5),(r*.9,h+.9),(0,h+.9)],ZN,14,(x,y,z),'y','M')
def workshop():
    def ex(m): sky(m,9,6,14); sky(m,-2,6,14); vent(m,13,-9,14); m.b(-5,14,-6,5,2.4,4,'#9fa8ae','R',.12); [m.b(-5,14.5+i*.4,-3.96,4.4,.16,.12,ST2,'M',.02) for i in range(4)]; m.b(0,10.2,0,.8,1.1,23,YE,'R',.06); m.b(0,9.2,3,2.2,1.2,2,'#c98d22','R',.1); m.cylm((0,9.2,3),(0,5.8,3),.08,'#2c2f33',6); m.lathe([(.25,-.12),(.55,-.12),(.55,.12),(.25,.12)],YE,12,(0,5.4,3),'z'); m.b(11,.1,2,6,1,4,ST2,'M',.1); m.b(11,1.1,2,3.6,2.4,2.8,'#4d8298','R',.3); m.lathe([(0,0),(1.3,0),(1.5,.5),(1.3,1),(0,1)],'#b9c1c6',16,(12.7,2.3,2),'x','M')
    return industrial(34,26,13,'WWDB',12,'#dcd8cc','#5d8397','#c4622d','#8b8f90',ex)
def intakehouse():
    def ex(m): sky(m,5,0,13,4,3); vent(m,-7,-5,13,.7,1.3); m.b(-6,13,3,4,1.8,3,'#9fa8ae','R',.12)
    return industrial(24,18,12,'WDWD',8,'#dcd8cc','#cfc8b4','#33617f','#8b8f90',ex)
def powerhouse():
    """machine hall 72x38x15, roof top 17: brick with stone frames and tall windows, crane rail, floor with rings. n: closed (penstocks come in), e/w: two gates, s: window band 3.4..10 between pillars"""
    m=K(); BR,ST_='#bd755a','#ddd4bf'; w,d,h=72,38,15.8
    Pz=[-34.8,-23.2,-11.6,0,11.6,23.2,34.8]
    # north wall
    m.L=6; m.b(0,-.5,-18.3,72,h+.5,1.3,BR,'B',.04); m.L=0; [m.b(x,0,-19.0,1.8,h-.6,.6,shade(BR,.9),'B',.08) for x in Pz]; m.b(0,0,-19.05,72.4,1.6,.5,ST_,'C',.08); m.b(0,11.8,-19.05,72.4,.6,.5,ST_,'C',.06); [m.b(x,12.7,-18.98,3,2,.3,'#6d9cb3','V',.02) or m.b(x,12.5,-19.05,3.6,.25,.5,ST_,'C',.03) for x in(-29,-17.4,-5.8,5.8,17.4,29)]
    # south wall: pillars, parapet wall, windows with stone frames above (y 10..15)
    for x in Pz: m.b(x,-.5,18.3,2.4,h+.5,1.5,BR,'B',.05); m.b(x,0,19.1,1.5,h-1.6,.6,shade(BR,.9),'B',.08); m.b(x,-.1,19.1,2.8,1.7,1.1,ST_,'C',.12); m.b(x,13.6,19.15,2.2,.8,.9,ST_,'C',.1)
    m.L=5; m.b(0,-.5,18.3,72,3.9,1.2,BR,'B',.04); m.b(0,10,18.3,72,h-10,1.2,BR,'B',.04); m.L=0; m.b(0,3.3,18.4,72,.3,1.9,ST_,'C',.06); m.b(0,9.9,18.4,72,.4,1.7,ST_,'C',.06); m.b(0,0,19.0,71.8,1.3,.5,ST_,'C',.08)
    for a,b in zip(Pz,Pz[1:]):
        x=(a+b)/2; e=b-a-2.4; [m.b(x-e/2+e*i/4,3.5,18.3,.22 if 0<i<4 else .3,6.5,.4,ST2,'M',.03) for i in range(5)]; [m.b(x-e/2+e*(i+.5)/4,8.0,19.2,e/4-.2,2.1,.07,'#8fb4c4','V',.01,Rx(-34)) for i in range(4)]; [m.b(x-e/2+e*(i+.5)/4,8.1,19.85,e/4-.1,.18,.18,ST2,'M',.02) for i in range(4)]; m.b(x,11.6,18.98,e-1.5,2.2,.12,'#6d9cb3','V',.02); [m.b(x-(e-1.5)/2+(e-1.5)*i/5,11.5,19.0,.18,2.4,.2,ST_,'C',.02) for i in range(6)]; m.b(x,11.3,19.05,e-1,.25,.4,ST_,'C',.04); m.b(x,13.8,19.05,e-1,.3,.4,ST_,'C',.04)
    # gates east and west
    for s in(-1,1):
        T=Ry(90*s); q=lambda u,y,o,a,b,c,col,z,bv=.06,s=s:m.box(s*(35.3+o),y,-s*u,a,b,c,col,bv,Ry(90*s),z)
        for u,e in((-16.5,5),(0,5),(16.5,5)): q(u,-.5,0,e,h+.5,1.4,BR,'B'); q(u,0,.85,e-1.4,h-1.4,.5,shade(BR,.9),'B'); q(u,-.1,.8,e+.3,1.7,.7,ST_,'C',.1)
        q(0,11,0,38,h-11,1.3,BR,'B'); q(0,10.9,.2,38,.5,1.9,ST_,'C')
        for u in(-8.25,8.25): [q(u-5.75+11.5*i/4,8.9,.1,.2,2.1,.3,ST2,'M',.02) for i in range(5)]; q(u,8.8,.1,11.5,.3,.5,ST2,'M'); q(u,9.1,.1,11.4,1.8,.08,'#8fb4c4','V',.01); [q(u+k*4.35,0,.95,2.7,8.7,.2,'#3f6f58','R',.04) for k in(-1,1)]; [q(u+k*4.35,y,1.08,2.6,.4,.12,'#2c5040','R',.03) for k in(-1,1) for y in(.3,4.2,8.1)]
        q(0,-.15,0,36,.3,2.2,CON3,'C',.03); q(0,12.3,.72,12,2,.25,ST_,'C',.06)
    # cornice and roof
    for s in(-1,1): m.b(0,h-.9,s*19.45,74.4,.7,1.3,ST_,'C',.12); m.b(s*36.55,h-.9,0,1.3,.7,38,ST_,'C',.12); m.b(0,h-.2,s*19.95,74.6,1.75,.6,ST_,'C',.1); m.b(s*36.95,h-.2,0,.6,1.75,39.4,ST_,'C',.1)
    m.L=7; m.b(0,15.9,0,73.4,1.08,39.4,'#8d908d','C',.02); m.L=0; m.b(0,15.6,0,71,.3,36,'#d8d3c6','L',.02); [m.b(0,16.96,-19+6.3*i,73,.05,.12,'#6f7371','R',.01) for i in range(1,6)]
    # inside: steel trusses, crane rail, floor tiles
    for x in Pz[1:-1]: m.b(x,14.6,0,.7,1.0,35.4,ST,'M',.05); [m.b(x,0,s*17.2,1,14.6,.9,ST,'M',.05) for s in(-1,)]
    for s in(-1,1): m.b(0,11.9,s*16.4,69,.9,.7,ST,'M',.05); m.b(0,12.8,s*16.4,69,.25,.25,'#9aa3a9','M',.03)
    m.b(12,12.9,0,1.3,1.4,32.8,YE,'R',.06); m.b(14.4,12.9,0,1.3,1.4,32.8,YE,'R',.06); m.b(13.2,14.1,3,3.4,.9,3,'#c98d22','R',.1); m.cylm((13.2,13,3),(13.2,8.6,3),.1,'#2c2f33',6); m.b(13.2,7.8,3,1,.9,.7,YE,'R',.1)
    m.L=6; m.b(0,-.4,0,70.4,.5,36.2,'#a79f8f','C',.02); m.L=0; [m.b(-34+3.4*(i+.5),.1,z,3.3,.07,3.3,('#8d8576','#b9b09d')[(i+j)%2],'C',.02) for i in range(20) for j,z in enumerate((8,11.4,14.8))]
    lamps(m,[(x,z) for x in(-29,-6,20) for z in(6,)],14.2,5)
    # control room corner behind glass, half height
    m.b(27,0,10.5,.3,3.2,7,'#dcd8cc','L',.05); m.b(27,3.2,10.5,.12,4.6,7,'#a9c8d4','V',.01); [m.b(27,0,7+3.5*i,.3,8,.3,ST2,'M',.03) for i in range(3)]; m.b(27,7.8,10.5,.3,.3,7.2,ST2,'M',.03)
    return m.out(9,.42,wear=.06,streak=.10)
def sitecabin():
    """23.4 x 8.4 x 9.1 site office: panels, windows, door, steps"""
    m=K(); m.L=4; m.b(0,.5,0,23.2,8.1,8.2,'#dfe2dd','R',.08); m.L=0; m.b(0,.3,0,23.4,.5,8.4,ST2,'M',.06); m.b(0,8.4,0,23.4,.7,8.4,'#c4622d','R',.1); [m.b(a*11.45,.4,b*3.95,.5,8.2,.5,'#c4622d','R',.06) for a in(-1,1) for b in(-1,1)]; [m.b(a*9,0,b*3,1.4,.4,1.4,CON2,'C',.05) for a in(-1,0,1) for b in(-1,1)]
    [m.b(-11+1.1*i,.9,s*4.12,.5,7.4,.12,'#cfd4d0','R',.03) for i in range(21) for s in(-1,1)]
    for x in(-6.6,.4,7.4):
        for s in(-1,1):
            if s>0 and x==.4: continue
            m.b(x,3.5,s*4.2,3.9,3.3,.24,'#f3f1ea','R',.06); m.b(x,3.75,s*4.3,3.4,2.8,.14,'#3f5a6c','R',.02); m.b(x,3.75,s*4.34,.18,2.8,.2,'#f3f1ea','R',.02); m.b(x,3.3,s*4.45,4.3,.2,.6,'#cfd4d0','R',.03)
    m.b(.4,.7,4.2,3.6,7,.3,'#3f6f58','R',.06); m.b(.4,4.6,4.34,2,2,.12,'#3f5a6c','R',.02); m.b(1.6,3.6,4.5,.14,.6,.3,'#d5dade','M',.03); m.b(.4,7.9,4.7,4.4,.2,1.6,'#c4622d','R',.05); m.b(8.9,5.2,-4.7,2.4,1.8,1.1,'#cfd4d0','R',.1); [m.b(8.9,5.4+i*.3,-5.28,2,.1,.06,ST2,'M',.01) for i in range(5)]; m.b(-11.8,4,1,.3,1.6,1.3,'#d9d3c4','R',.06)
    m.b(0,9.05,0,22.4,.08,7.6,'#a8adab','M',.02); return m.out(4,.6,wear=.05,streak=.14)
def gaugehut():
    """river station of stone 23.4 x 8.4 x 9.1, level roof with stone edge"""
    m=K(); r=np.random.default_rng(6); m.L=4; m.b(0,-1,0,22.6,9.4,7.6,'#7f7a70','K',.05); m.L=0
    def course(ax,s,L_,o):
        for j in range(6):
            u=-L_/2; y=-.4+j*1.42
            while u<L_/2-.01:
                e=min(r.uniform(1.6,3.1),L_/2-u); e=e if L_/2-u-e>.7 else L_/2-u; c=shade(('#a39d90','#948e82','#b0a898','#8a857b')[r.integers(4)],r.uniform(.93,1.06)); x=u+e/2; u+=e
                if ax=='z' and s>0 and ((abs(x-0)<2.6 and y<6.6) or (abs(abs(x)-7.4)<2.0 and 2<y<5.6)): continue
                p=(x,y,s*(o-.2)) if ax=='z' else (s*(o-.2),y,x); m.b(*p,*((e-.07,1.36,.5) if ax=='z' else(.5,1.36,e-.07)),c,'K',.09)
    course('z',1,23.2,4.15); course('z',-1,23.2,4.15); course('x',1,8,11.65); course('x',-1,8,11.65)
    m.b(0,0,4.0,4,6.8,.3,WO2,'W',.05); [m.b(-1.5+i,.1,4.18,.92,6.6,.14,shade(WO2,.9+.1*(i%2)),'W',.03) for i in range(4)]; m.b(0,6.8,4.2,5.2,.8,.9,'#8a857b','K',.1); [m.b(0,y,4.3,3.8,.3,.1,ST2,'M',.02) for y in(1.4,5.2)]
    for x in(-7.4,7.4): m.b(x,2.4,3.95,3.3,3.2,.3,'#33434d','R',.03); m.b(x,2.4,4.05,.2,3.2,.2,'#e6e0d0','W',.02); m.b(x,3.9,4.05,3.3,.2,.2,'#e6e0d0','W',.02); m.b(x,2.0,4.4,4.2,.4,.8,'#8a857b','K',.08); m.b(x,5.7,4.25,4.4,.7,.7,'#8a857b','K',.08); [m.b(x+s*2.5,2.5,4.45,1.5,3,.16,'#3f6f58','W',.04) for s in(-1,1)]
    m.b(0,8.2,0,23.4,.55,8.4,'#8a857b','K',.12); m.L=4; m.b(0,8.7,0,22.6,.38,7.6,'#9b968b','K',.03); m.L=0
    m.lathe([(0,0),(.45,0),(.45,7),(0,7)],ST,12,(-11.2,.4,-5),'y','M'); m.b(-11.2,5.6,-5,1.4,1.6,1.2,'#c9cfd4','R',.08); [m.b(12.3,-2+i*1.0,2.6,.14,.5,.9,('#e9edf2','#b5362b')[i%2],'R',.01) for i in range(8)]; return m.out(4,.62,wear=.07)
def tunnel():
    """portal of cut stone, looks to +z; tunnel 12 deep behind it, closed by a gate; rock cap above"""
    m=K(); r=np.random.default_rng(8); R_=8.0; yc=5.2; arc=[(R_*math.cos(a),yc+7.0*math.sin(a)) for a in np.linspace(0,np.pi,13)]; m.L=5
    # front wall round the arch: pieces left, right and over it
    for s in(-1,1): m.b(s*13,-2,0,10,21.4,2.4,'#a59f92','K',.06)
    m.L=0
    for i in range(12): a,b=arc[i],arc[i+1]; m.ext([a,b,(b[0],19.4),(a[0],19.4)],2.3,'#a59f92','z',.02,zone='K'); m.ext([(a[0],a[1]),(b[0],b[1]),(b[0]*1.2,yc+(b[1]-yc)*1.24),(a[0]*1.2,yc+(a[1]-yc)*1.24)],3.0,shade('#b3ab99',r.uniform(.9,1.08)),'z',.09,at=(0,0,.25),zone='K')
    for s in(-1,1): [m.b(s*8.75,-.5+j*1.45,.25,1.7,1.4,3.0,shade('#b3ab99',r.uniform(.9,1.08)),'K',.09) for j in range(4)]
    m.ext([(-1.1,yc+6.8),(1.1,yc+6.8),(1.5,yc+9.4),(-1.5,yc+9.4)],3.8,'#c4bca9','z',.12,at=(0,0,.3),zone='K')
    for s in(-1,1):
        for j in range(14):
            u=0; y=-1+j*1.45
            while u<7.5:
                e=min(r.uniform(1.5,3),7.7-u); x=s*(18-u-e/2); u+=e
                if (abs(x)-e/2)<max(10.2,0) and y<10.6 or (x/R_/1.25)**2+((y+.7-yc)/8.9)**2<1.02: continue
                m.b(x,y,1.25,e-.07,1.38,.5,shade(('#a39d90','#948e82','#b0a898')[r.integers(3)],r.uniform(.92,1.06)),'K',.09)
    for j in range(4):
        y=13.6+j*1.45; u=-10
        while u<10:
            e=min(r.uniform(1.6,3),10-u); x=u+e/2; u+=e
            if (x/R_/1.25)**2+((y+.7-yc)/8.9)**2<1.05: continue
            m.b(x,y,1.25,e-.07,1.38,.5,shade(('#a39d90','#948e82','#b0a898')[r.integers(3)],r.uniform(.92,1.06)),'K',.09)
    for j in range(3): # stones in the corners beside the arch
        y=9.0+j*1.5; e=9.75*math.sqrt(max(0,1-((y-yc)/8.95)**2))
        for s in(-1,1):
            u=e
            while u<10.25: k=min(2.3,10.35-u); k=k if 10.35-u-k>.6 else 10.35-u; m.b(s*(u+k/2),y,1.25,k-.07,1.44,.5,shade(('#a39d90','#948e82','#b0a898')[r.integers(3)],r.uniform(.92,1.06)),'K',.09); u+=k
    m.b(0,-1,-11.2,20,15,.4,'#121416','R',.02); m.b(0,19.2,.3,37,1.1,3.6,'#b3ab99','C',.14); m.b(0,16.4,1.7,11,1.9,.3,'#46515c','R',.08); m.b(0,16.6,1.86,10.4,1.5,.1,'#e9e4d6','R',.03)
    # wing walls that step down
    for s in(-1,1): m.ext([(-1,-2),(9,-2),(9,3),(4,11),(-1,17)],2,'#948e82','x',.12,at=(s*18.6,0,0),zone='K')
    # the tube
    P=np.array([[(x*1.0,y,z) for x,y in [(R_,-.5)]+arc+[(-R_,-.5)]] for z in(-1,-4,-7,-10,-13)]); C=np.array([[H('#8d877b')*f for _ in range(15)] for f in(1,.75,.5,.34,.25)]); m.sheet(P,C,'C'); 
    f_=np.cross(P[1,0]-P[0,0],P[0,1]-P[0,0])
    [m.tube([(x*.97,yc+(y-yc)*.97,z) for x,y in [(R_,0)]+arc+[(-R_,0)]],.28,'#5d5a54',5,'C') for z in(-4,-8)]; m.b(0,-.6,-6,16,.7,14,'#45484c','A',.02)
    for s in(-1,1): m.b(s*3.75,.1,-10,7.4,11.8,.3,'#5b6a62','M',.04); [m.b(s*3.75+k*1.2,.1,-9.8,.16,11.8,.16,'#42504a','M',.02) for k in range(-3,4)]; [m.b(s*3.75,y,-9.78,7.3,.5,.2,'#42504a','M',.03) for y in(.6,5.6,10.6)]
    [m.b(s*4,11,-6,2.4,.25,.8,'#ffdf9f','G',.05) for s in(-1,1)]; m.b(0,10.7,2.2,2,.6,.8,'#ffdf9f','G',.08)
    [m.b(s*8.3,.1,-6,.8,.6,12,CON2,'C',.06) for s in(-1,1)]
    # hill over it
    u=np.linspace(-1,1,13); v=np.linspace(0,1,7); G=np.array([[(a*19,19.3+3.2*b*(1-a*a*.5)+.9*n3(A(a*19,0,b*14),4,3),-.6-15*b) for a in u] for b in v]); m.sheet(G,H('#74904a')*np.ones((7,13,1)),'N'); m.b(0,14,-14.4,38,8,1,'#6f6a60','K',.1); [m.b(s*19,10,-8,1,10,13,'#6f6a60','K',.1) for s in(-1,1)]
    return m.out(7,.62,wear=.08,streak=.10)
if __name__=='__main__':
    F=dict(Lodge=lodge,Workshop=workshop,IntakeHouse=intakehouse,PowerHouse=powerhouse,SiteCabin=sitecabin,GaugeHut=gaugehut,Tunnel=tunnel); want=[a for a in sys.argv[1:]] or list(F); D={'Hy'+n:F[n]() for n in want}; save('hydro_dam',D)
