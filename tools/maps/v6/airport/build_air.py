"""Aircraft and ground vehicles of the airport"""
import sys; sys.path.insert(0,'/root/v6/rocket_base')
from lib import *
CON='#b9b8b0'; CON2='#93938d'; DK='#2c3035'; ST='#80888f'; STD='#474e56'; YE='#e8b12c'; WH='#eef0ef'; RED='#c03a2b'; BL='#2b5f9e'; GL='#1d2c38'; ALU='#b4bcc2'
def loft(m,R,col,zone='R',cap=(1,1),twist=False):
    """closed rings of points -> smooth skin, normals look outwards"""
    P=np.array(R,float); k,n,_=P.shape; Q=np.concatenate([P,P[:,:1]],1); du=np.roll(P,-1,1)-np.roll(P,1,1); du=np.concatenate([du,du[:,:1]],1); dv=np.gradient(Q,axis=0); N=np.cross(du,dv); N/=np.maximum(np.linalg.norm(N,axis=2,keepdims=True),1e-9); c=P.mean(1,keepdims=True)
    if ((Q-c)*N).sum()<0: N=-N
    i=np.arange(k*(n+1)).reshape(k,n+1); a,b,d,e=i[:-1,:-1].ravel(),i[:-1,1:].ravel(),i[1:,:-1].ravel(),i[1:,1:].ravel(); m.add(Q.reshape(-1,3),N.reshape(-1,3),np.concatenate([np.stack([a,b,e],1),np.stack([a,e,d],1)]),col,zone)
    for s,q in ((0,P[0]),(1,P[-1])):
        if cap[s]: o=q.mean(0); d_=q.mean(0)-(P[1] if s==0 else P[-2]).mean(0); d_/=max(np.linalg.norm(d_),1e-9); m.add(np.r_[q,[o]],np.repeat(d_[None],n+1,0),[(j,(j+1)%n,n) for j in range(n)],col,zone)
def foil(x,y,z,c,t,ax='z',n=7):
    """wing section: leading edge at x, chord c to -x, thick t"""
    u=(1-np.cos(np.linspace(0,math.pi,n)))/2; h=2.6*(.2969*np.sqrt(u)-.126*u-.3516*u**2+.2843*u**3-.1015*u**4)*t/.52*.5; up=[(x-c*a,b) for a,b in zip(u,h)]; lo=[(x-c*a,-b*.55) for a,b in zip(u[1:-1][::-1],h[1:-1][::-1])]; return [(p,y+q,z) if ax=='z' else (p,z,q) for p,q in up+lo]
def wheel(m,x,y,z,r,w,ax='z',hub=ALU):
    m.lathe([(0,-w/2),(r*.6,-w/2),(r*.92,-w/2),(r,-w*.3),(r,w*.3),(r*.92,w/2),(r*.6,w/2),(0,w/2)],'#24272b',13,(x,y,z),ax,zone='R'); [m.lathe([(0,s*(w/2+.05)),(r*.52,s*(w/2+.03))],hub,12,(x,y,z),ax,zone='M') for s in(-1,1)]
def airliner():
    """fits the collision of kit.plane (L=92): floor y 10, openings of the doors and windows at the same places"""
    m=M(); X0,X1=-40,40; OUT='#eef0ef'; BELLY='#bcc4cb'
    zz=lambda y,rz=6.,ry=8.,cy=12.:rz*math.sqrt(max(0,1-((y-cy)/ry)**2))
    Y=[4,4.15,4.7,5.8,7.4,9.0,10,11.0,12.2,13.4,14.35,15.3,16.3,17.3,18.4,19.3,19.85,20]
    h=46; d0,d1=-32,26
    for s in(-1,1):
        seg=[(-h,d0-3.5),(d0+3.5,d1-3.5),(d1+3.5,h)]; win=[]; 
        for a,b in seg:
            l=b-a; n=max(2,round(l/7)+1); pw=1.8 if n>2 else 2.4; c=[a+.9+i*(l-1.8)/(n-1) for i in range(n)]; win+=[(p+pw/2,q-pw/2) for p,q in zip(c,c[1:]) if p+pw/2>X0+.5 and q-pw/2<X1-.5]
        door=d1 if s<0 else d0; gx=sorted({X0,X1,door-3.5,door+3.5,*[round(v,2) for w in win for v in w],*[v for v in range(-36,40,6)]}); gx=[v for i,v in enumerate(gx) if i==0 or v-gx[i-1]>.35 or any(abs(v-q)<.01 for w in win for q in w)]
        hole=lambda x,y:any(a-.01<x<b+.01 and 13.4<y<15.3 for a,b in win if not(b>door-3.5 and a<door+3.5)) or (abs(x-door)<3.5 and 10<y<17.3)
        for x,X in zip(gx,gx[1:]):
            for y,Y_ in zip(Y,Y[1:]):
                if hole((x+X)/2,(y+Y_)/2): continue
                P=[(x,y,s*zz(y)),(X,y,s*zz(y)),(X,Y_,s*zz(Y_)),(x,Y_,s*zz(Y_))]; N=[(0,(p[1]-12)/64,p[2]/36) for p in P]; ym=(y+Y_)/2; m.add(P,np.array(N)/np.linalg.norm(N,axis=1,keepdims=True),[(0,1,2),(0,2,3)],BELLY if ym<8.9 else '#ffffff' if 10<ym<12.2 else OUT,'P' if 10<ym<12.2 else 'R')
        # lining inside, its openings a bit bigger
        Yi=[10,11.6,13.4,15.3,16.6,17.6,18.2]; zi=lambda y:min(5.25,zz(y)-.35)
        for x,X in zip(gx,gx[1:]):
            for y,Y_ in zip(Yi,Yi[1:]):
                if hole((x+X)/2,(y+Y_)/2) or (abs((x+X)/2-door)<3.5 and y<17.3): continue
                P=[(x,y,s*zi(y)),(X,y,s*zi(y)),(X,Y_,s*zi(Y_)),(x,Y_,s*zi(Y_))]; m.add(P,[(0,-.15,-s)]*4,[(0,1,2),(0,2,3)],'#d8d8d2' if y>=11.6 else '#a9b0b6','R1')
        def reveal(a,b,y0,y1,c):
            q=[(a,y0),(b,y0),(b,y1),(a,y1)]
            for (u,v),(u2,v2) in zip(q,q[1:]+q[:1]): nn=np.array([-(v2-v),(u2-u),0.]); nn/=np.linalg.norm(nn); m.add([(u,v,s*(zz(v)+.02)),(u2,v2,s*(zz(v2)+.02)),(u2,v2,s*(zi(v2)-.02)),(u,v,s*(zi(v)-.02))],[nn]*4,[(0,1,2),(0,2,3)],c,'R1')
        for a,b in win:
            if b>door-3.5 and a<door+3.5: continue
            reveal(a,b,13.4,15.3,'#8f979d'); [m.box((a+b)/2,yy,s*(zz(yy)+.0),b-a+.5,.2,.16,ALU,.0,zone='M') for yy in(13.2,15.3)]; [m.box(xx,13.3,s*(zz(14.4)+.02),.2,2.1,.16,ALU,.0,zone='M') for xx in(a-.12,b+.12)]
        reveal(door-3.5,door+3.5,10,17.3,ALU); [m.box(door+q*3.65,9.9,s*5.3,.3,7.6,1.0,'#ffffff',.0,zone='P') for q in(-1,1)]; m.box(door,17.3,s*4.9,7.6,.35,1.2,'#ffffff',.0,zone='P'); m.box(door,9.7,s*5.55,7.4,.3,1.1,ST,.03,zone='M')
        m.box(door+(7.4 if s<0 else 7.4),10.2,s*6.35,6.6,6.9,.35,OUT,.12); m.box(door+7.4,13.6,s*6.56,1.6,1.5,.12,GL,.03); m.box(door+4.6,13,s*6.56,.2,1.6,.2,ST,.0,zone='M')
        od=d0 if s<0 else d1; [m.box(od+q*3.4,10,s*(zz(13)+.0),.12,7.2,.1,'#aab2b8',.0) for q in(-1,1)] # line of the closed door
    # nose and tail: rings
    n=len(Y); 
    def ring(x,cy,ry,rz):
        a=np.linspace(-math.pi/2,1.5*math.pi,29)[:-1]; return [(x,cy+ry*math.sin(t),rz*math.cos(t)) for t in a]
    nose=[]; 
    for x in(40,43,46,49,51.6,53.8,55.4,56.5,57): t=(x-40)/17; q=math.sqrt(max(0.004,1-t**2.4)); nose.append(ring(x,12-2.1*t**1.6,8*q*(1-.12*t),6*q))
    loft(m,nose,OUT,'R',(0,1)); tail=[]
    for x in(-40,-44,-48,-52,-56,-59,-60.4): t=(x+40)/-20.4; tail.append(ring(x,12+4.6*t**1.25,8*(1-t**1.35)+1.1*t,6*(1-t**1.5)+.9*t))
    loft(m,tail,OUT,'R',(0,1)); m.lathe([(0,0),(.7,.1),(.8,.8),(.6,1.2),(0,1.0)],DK,12,(-60.2,16.5,0),'x',zone='M')
    # cockpit glass: panes on the nose
    for s in(-1,1):
        for a0,a1,x0,x1 in((62,84,47.6,52.0),(38,60,46.4,51.0),(20,35,45.2,48.8)):
            pts=[]
            for a,x in((a0,x0),(a1,x0+.5),(a1,x1),(a0,x1-.6)):
                t=(x-40)/17; q=math.sqrt(1-t**2.4); r=math.radians(a); pts.append((x,12-2.1*t**1.6+8*q*(1-.12*t)*math.sin(r)*1.012,s*6*q*math.cos(r)*1.02))
            c=np.mean(pts,0); nn=c-A(44,10.5,0); nn/=np.linalg.norm(nn); m.add(np.array(pts)+nn*.1,[nn]*4,[(0,1,2),(0,2,3)],GL,'V1'); m.tube(pts+[pts[0]],.09,DK,4,cap=False)
    # wings
    for s in(-1,1):
        secs=[(4.2,9.2,18.5,2.2,6.9),(16,5.6,13.6,1.6,7.1),(30,1.4,10.4,1.15,7.35),(44,-2.8,7.4,.8,7.6),(48.6,-4.4,5.8,.6,7.7)]; loft(m,[foil(x,y,s*z,c,t) for z,x,c,t,y in secs],'#d5dade','R'); loft(m,[foil(-4.4,7.7,s*48.6,5.8,.6),foil(-5.6,8.6,s*50.0,5.0,.45),foil(-8.6,13.2,s*50.8,2.6,.25)],'#ffffff','P')
        for z0,z1 in((9,17),(24,40)): f=lambda z:np.interp(z,[4.2,16,30,44],[9.2-18.5,5.6-13.6,1.4-10.4,-2.8-7.4]); m.bar((f(z0)+2.2,7.9 if z0<20 else 7.9,s*z0),(f(z1)+1.7,8.0,s*z1),.14,'#9aa3aa','M',.1)
        for z in(11,25,34): x=np.interp(z,[4.2,16,30,44],[-9.3,-8,-9,-10.2]); loft(m,[[(x+q,6.6+.55*w*math.sin(t),s*z+.5*w*math.cos(t)) for t in np.linspace(0,6.283,9)[:-1]] for q,w in((4,.1),(2.5,.9),(0,1),(-1.6,.5),(-2.2,.1))],'#c3c9ce')
        # engine: inlet ring, fan, cowling, hot part
        E=(12.4,4.2,s*20); m.lathe([(2.1,.2),(2.2,-.1),(2.45,-.05),(2.62,.4),(2.75,1.6)],ALU,28,E,'x',zone='M',T=Ry(180)); m.lathe([(2.75,1.6),(2.8,4),(2.65,7),(2.25,9.4),(2.1,9.4)],'#ffffff',28,E,'x',zone='P',T=Ry(180)); m.lathe([(2.1,.2),(2.02,1.4),(1.9,2.0)],'#7a8289',28,E,'x',zone='M',T=Ry(180)); m.lathe([(2.0,1.9),(0,1.9)],'#1a1d21',24,E,'x',T=Ry(180)); m.lathe([(0,.7),(.3,.9),(.6,1.8),(0,1.9)],'#d9dcdc',14,E,'x',T=Ry(180))
        for i in range(14): a=i*2*math.pi/14; T=Rx(math.degrees(a)); p=np.array([0,1.25,0])@T.T; m.box(E[0]-1.7+p[0],E[1]+p[1]-.6,E[2]+p[2],.12,1.3,.42,'#5b636b',.0,T@Ry(35),'M')
        m.lathe([(1.7,8.6),(1.5,10.4),(1.25,11.8)],'#8a7f74',20,E,'x',zone='M',T=Ry(180)); m.lathe([(1.0,10.6),(.5,12.6),(0,13)],'#6b635b',14,E,'x',zone='M',T=Ry(180)); m.ext([(10,6.4),(6,7.4),(-1,7.2),(1,6.0)],.7,'#d5dade','z',.1,(0,0,s*20))
        # tail plane
        loft(m,[foil(-46,14.6,s*1.4,9,1.1),foil(-49.6,15.0,s*9,6.2,.7),foil(-53,15.4,s*17,3.8,.35)],'#d5dade')
    loft(m,[foil(-37,0,18.6,17,.9,'y'),foil(-42.6,0,22,14.6,1.2,'y'),foil(-48.6,0,30,10.6,.9,'y'),foil(-53.4,0,37.4,7.0,.5,'y')],'#ffffff','P')
    # gear
    for x,z,n_ in((-2,-5.2,2),(-2,5.2,2),(38,0,1)):
        m.cyl(x,1.4,z,.32,6 if n_==2 else 4,ALU,10,zone='M'); m.bar((x+.2,4.6,z),(x+2.2,6.6,z*.7),.3,STD,'M')
        for dx in((-1.35,1.35) if n_==2 else (0,)): [wheel(m,x+dx,1.3,z+q*.78,1.3,.8) for q in(-1,1)]
        if n_==2: m.bar((x-1.35,1.3,z),(x+1.35,1.3,z),.45,STD,'M')
    m.box(39.4,4.2,1.2,3,2,.16,OUT,.03); m.box(39.4,4.2,-1.2,3,2,.16,OUT,.03)
    # cabin: floor, runner, ceiling, lockers, lights, walls, seats
    m.box(0,9.7,0,82,.3,10.6,'#5a6470',.0,zone='F'); m.box(0,9.98,0,80,.06,3.0,'#3f5c7a',.0,zone='F'); m.box(0,18.1,0,82,.2,7.6,'#e6e6e0',.0,zone='R1'); [m.box(0,17.9,s*1.6,78,.16,.5,'#fff1d0',.0,None,'G') for s in(-1,1)]
    for s in(-1,1): [m.box(-24.5+q*10.1,15.7,s*3.3,9.8,1.5,1.7,'#d2d3cd',.18,None,'R1') for q in range(5)]
    for x,c in((40.6,'#c3c6c4'),(-40.6,'#c3c6c4')): m.box(x,10,0,.4,8.4,10.4,c,.03,zone='R1')
    m.box(40.3,10,0,.3,7,3,'#8e979e',.05); m.box(-39,10,3.4,2.4,7.6,3.2,'#aeb4b6',.1); m.box(-39,10,-3.4,2.4,7.6,3.2,'#aeb4b6',.1); [m.box(-37.7,11+i*1.6,s*3.4,.1,1.4,2.7,'#8e979e',.02) for i in range(4) for s in(-1,1)]
    for i,a in enumerate(range(-22,18,9)):
        for s in(-1,1):
            for q in(-.64,.64): z=s*3.6+q; m.box(a+.2,11.0,z,1.9,.6,1.2,'#2f5688',.0,zone='F'); m.box(a-.9,11.3,z,.55,2.6,1.2,'#2f5688',.2,Rz(10),'F'); m.box(a-1.15,13.75,z,.5,.8,1.05,'#e4e2da',.0,Rz(10),'F')
            m.box(a+.1,12.1,s*3.6,1.6,.22,.16,STD,.0); [m.box(a+.1,12.1,s*3.6+q*1.3,1.6,.22,.2,STD,.0) for q in(-1,1)]; m.box(a,10,s*3.6,.3,1.1,2.2,ST,.0,zone='M')
    m.cyl(10,20,0,.16,1.2,ST,6,zone='M'); m.ext([(0,0),(2.2,0),(.6,1.5),(0,1.5)],.2,ST,'z',.03,(-10,19.95,0),'M'); m.cyl(-4,19.95,0,.3,.4,'#ff5a4a',8,zone='G'); m.cyl(2,3.7,0,.3,.4,'#ff5a4a',8,zone='G')
    o=bake(m,7,6,.55,0.,var=0,back=True); return o
def firetruck():
    """airport fire engine on the collision of kit.box_truck: box x -13..7 open at the back (-x) with ramp, cab 7.6..13.8"""
    m=M(); R_='#c5281c'; W_='#eceae3'
    m.box(-1,1.7,0,30,1.1,5.4,DK,.12,zone='M'); m.box(-3,2.4,0,20.2,.42,7.9,'#8b9196',.05,zone='Q')
    # body walls with the bullet window on +z (x -1.4..2 -> hole at 0)
    HX,V=0,3.4; 
    m.box(-3,2.8,-3.8,20,7.4,.55,R_,.08); m.box(-3,2.8,3.8,20,2.9-.0,.55,R_,.06); m.box(-3,9.1-.0,3.8,20,1.1,.55,R_,.06)
    for a,b in((-13,HX-V/2),(HX+V/2,7)): m.box((a+b)/2,5.6,3.8,b-a,3.6,.55,R_,.05)
    m.box(6.85,2.8,0,.5,7.4,7.4,R_,.05); m.box(-3,10.2,0,20.4,.6,8.3,W_,.15)
    for s in(-1,1):
        m.box(-3,6.6 if s<0 else 4.4,s*4.12,20,.55,.12,W_,.02); m.box(-3,3.0,s*4.12,20,.3,.12,'#ffd23c',.02)
        for i in range(4): x=-10.6+i*4.6; (m.box(x,3.5,s*4.14,3.9,2.8 if s<0 else .8,.12,ALU,.03,zone='M'),[m.box(x,3.7+q*.45,s*4.22,3.7,.08,.06,ST,.0,zone='M') for q in range(6 if s<0 else 1)])
    m.box(HX,5.4,4.14,3.9,.3,.3,ALU,.04,zone='M'); m.box(HX,9.0,4.14,3.9,.3,.3,ALU,.04,zone='M'); [m.box(HX+q*1.85,5.4,4.14,.3,3.9,.3,ALU,.04,zone='M') for q in(-1,1)]
    # inside: shelves with hoses, bench
    [m.box(-4,yy,-3.0,14,.16,1.0,ALU,.03,zone='M') for yy in(5.4,7.8)]; [m.lathe([(.35,-.4),(.95,-.4),(.95,.4),(.35,.4)],['#d9c48f','#c9453a'][i%2],14,(-9.6+i*2.1,6.55,-3.0),'z',zone='F') for i in range(6)]; m.box(-3,9.95,0,16,.2,.6,'#fff1d0',.03,None,'G')
    # roof: cannon, ladder, blue lights
    m.box(2.6,10.8,0,2.6,.5,2.6,STD,.1,zone='M'); m.cyl(2.6,11.3,0,.5,1.0,STD,12,zone='M'); m.tube([(2.2,12.5,0),(5.2,13.2,0),(7.0,13.6,0)],.38,R_,12,'M'); m.lathe([(.38,0),(.62,.6),(.5,.6),(.3,0)],YE,12,(6.9,13.55,0),'x',zone='M')
    for z in(-2.2,-1.2): m.box(-5.4,11.0,z,14,.22,.22,ALU,.0,zone='M')
    [m.box(-12+i*1.2,11.02,-1.7,.16,.16,1,ALU,.0,zone='M') for i in range(12)]; m.box(9.6,10.0,0,1.5,.8,6.4,'#3a7bff',.2,None,'G'); m.box(-12.4,10.8,2.8,1,.7,1,'#3a7bff',.2,None,'G')
    # cab
    m.box(10.6,2.0,0,6.2,4.2,7.6,R_,.35); m.ext([(-3.1,0),(3.3,0),(2.5,3.9),(-3.1,3.9)],7.5,GL,'z',.25,(10.5,6.0,0)); m.box(10.2,9.6,0,5.6,.5,7.5,R_,.2)
    for x0,y0,x1,y1 in((13.75,5.9,12.95,9.8),(7.5,5.9,7.5,9.8),(10.4,5.9,10.4,9.8)): [m.bar((x0,y0,s*3.76),(x1,y1,s*3.76),.34,R_) for s in(-1,1)]
    m.box(13.85,1.3,0,.8,1.5,8,W_,.2); m.box(13.75,3.0,0,.2,1.6,5,'#22262a',.05); [m.box(13.8,3.1+i*.45,0,.14,.14,4.8,ALU,.0,zone='M') for i in range(3)]; [m.box(13.8,3.1,s*3.1,.2,1.0,1.0,'#fff2cf',.08,None,'G') for s in(-1,1)]; m.box(13.72,5.2,0,.12,.55,7.4,W_,.0)
    for s in(-1,1): m.box(12.6,7.0,s*4.3,.35,1.7,.9,DK,.12); m.box(9.4,1.2,s*3.4,3,.3,1.4,ALU,.05,zone='Q'); m.box(9.2,4.8,s*3.84,1,.2,.12,DK,.02)
    for x in(-9,9): 
        for s in(-1,1): wheel(m,x,1.75,s*3.5,1.75,1.25); m.lathe([(1.95,-.75),(2.3,-.75),(2.3,.75),(1.95,.75)],DK,14,(x,1.75,s*3.5),'z',a0=180,a1=360)
    # ramp (hull: from x -13.5 y 2.8 down to x -20.5 y 0)
    T=Rz(math.degrees(math.atan2(2.8,7))); m.box(-17,1.15,0,7.6,.3,7,ALU,.05,T,'Q'); [m.box(-17,1.35,s*3.4,7.6,.4,.25,YE,.03,T,'M') for s in(-1,1)]
    for s in(-1,1): m.box(-13.2,2.8,s*3.9,.4,7.4,.7,W_,.06); m.box(-13.4,4,s*3.9,.12,1.4,.4,'#ff4a3a',.03,None,'G')
    return bake(m,5,5,.58,0.,var=0,dirt=.1,dirth=1.6)
def tug():
    """push-back tractor 13 x 7, 5 high, with towbar to +x"""
    m=M(); m.box(0,1.0,0,12.6,2.4,6.8,YE,.35); m.box(-1,3.3,0,5.6,.5,6.0,DK,.1); [m.box(x,3.4,s*2.7,.35,2.6,.35,DK,.0) for x in(-3.6,1.4) for s in(-1,1)]; m.box(-1.1,5.9,0,6.0,.35,6.3,WH,.12); m.box(-2,3.7,1.3,1.6,.7,1.6,'#33475c',.15,zone='F'); m.box(-2.8,4.2,1.3,.4,1.5,1.6,'#33475c',.12,zone='F'); m.lathe([(.5,0),(.62,0),(.62,.12),(.5,.12)],DK,14,(.3,4.7,1.3),T=Rz(60)); m.box(1.0,3.7,1.3,.6,1.2,1.4,DK,.1)
    for x in(-4,4): [wheel(m,x,1.3,s*2.9,1.3,1.3) for s in(-1,1)]
    m.box(6.4,1.2,0,.4,1,5,DK,.08); [m.box(6.36,2.4,s*2.5,.16,.6,.8,'#fff2cf',.05,None,'G') for s in(-1,1)]; [m.box(-4+i*1.1,3.4,s*3.0,.6,.06,.7,DK,.0) for i in range(8) for s in(-1,1)]; m.cyl(-1,6.2,0,.35,.5,'#ff9a3a',10,zone='G')
    m.tube([(6.4,1.3,0),(17,1.1,0)],.2,RED,8,'M'); m.box(17,.7,0,.8,.8,2.2,RED,.1,zone='M'); [wheel(m,13,.55,q,.55,.3) for q in(-.7,.7)]; return bake(m,5,4,.58,0.,var=0,dirt=.12)
def belt():
    """belt loader: belt from (−9, 2) up to (9, 9.4); 5 wide"""
    m=M(); m.box(-1,1.0,0,13,1.3,5.2,YE,.2); [wheel(m,x,1.2,s*2.3,1.2,.9) for x in(-5,3.6) for s in(-1,1)]; m.box(-4.4,2.3,-1.5,2.6,1.1,1.8,DK,.12); m.box(-5.6,3.3,-1.5,.4,1.5,1.8,'#33475c',.1,zone='F'); an=math.degrees(math.atan2(7.2,18)); T=Rz(an); L_=19.4; P=lambda a,b,c:tuple(np.array([a,b,c],float)@T.T+A(0,5.7,.7))
    m.box(*P(0,-.35,0),L_,.6,3.0,'#c9ccca',.08,T,'M'); m.box(*P(0,.32,0),L_-.4,.12,2.3,'#24272b',.0,T); [m.box(*P(-9+i*1.2,.42,0),.12,.08,2.3,'#3d4247',.0,T) for i in range(16)]; [m.box(*P(0,.25,s*1.45),L_,.5,.2,YE,.03,T,'M') for s in(-1,1)]; m.bar((-3,2.2,.7),P(2,-.4,0),.5,STD,'M'); m.bar((3,2.2,.7),P(2.6,-.4,0),.35,STD,'M'); m.tube([P(-3,2.6,1.4),P(9,2.6,1.4)],.1,YE,6,'M'); [m.tube([P(x,.4,1.4),P(x,2.6,1.4)],.1,YE,6,'M') for x in(-3,1,5,9)]
    for i,(q,c) in enumerate(((-5,'#7a3f35'),(-1.4,'#2d4f7a'),(2.4,'#4a5a48'),(6,'#8a6a3a'))): m.box(*P(q,.4,0),1.9,1.1,1.5,c,.2,T@Ry(8*(i-1)),'F')
    return bake(m,5,4,.58,0.,var=0,dirt=.12)
def uld():
    """aluminium container on a dolly, 7 x 6, 7.4 high"""
    m=M(); m.box(0,.9,0,7.6,.5,6.4,STD,.08,zone='M'); [wheel(m,x,.6,s*2.5,.6,.5) for x in(-2.6,2.6) for s in(-1,1)]; [m.cyl(-3+i*1.0,1.4,-2.8,.16,5.6,ALU,7,'z',zone='M',b=.02) for i in range(7)]; m.tube([(3.8,1.1,0),(6.6,.9,0)],.15,STD,6,'M')
    p=[(-3.2,1.75),(2.0,1.75),(3.4,3.4),(3.4,7.3),(-3.2,7.3)]; m.ext(p,5.8,'#c3cacf','z',.08,(0,0,0),'M')
    for s in(-1,1): [m.box(x,1.9,s*2.93,.2,5.3,.12,ST,.0,zone='M') for x in(-3.1,-1.2,.7,2.4)]; m.box(-.2,4.4,s*2.93,6,.2,.12,ST,.0,zone='M'); m.box(-.3,5.2,s*2.98,2.6,1.3,.06,BL,.0); m.box(-.3,5.55,s*3.02,1.8,.2,.04,WH,.0)
    m.box(-3.24,2.0,0,.12,5,5.2,'#aeb6bc',.03,zone='M'); [m.box(-3.32,2.2+i*.8,0,.08,.1,5.0,ST,.0,zone='M') for i in range(6)]; return bake(m,5,4,.55,0.,var=.03,scale=6,dirt=.12)
def gpu():
    """ground power unit 8 x 4.4, 4.6 high, cable to the plane"""
    m=M(); m.box(0,1.0,0,8,3.4,4.4,WH,.3); m.box(0,1.0,0,8.1,.6,4.5,BL,.1); [wheel(m,x,.7,s*1.9,.7,.5) for x in(-2.6,2.6) for s in(-1,1)]; [m.box(-1.6,1.9+i*.42,s*2.22,3.4,.2,.1,STD,.0,zone='M') for i in range(5) for s in(-1,1)]; m.box(2.2,2.2,2.22,1.8,1.6,.12,'#22303b',.03); [m.box(1.7+i*.5,3.2,2.3,.24,.24,.08,c,.0,None,'G') for i,c in enumerate(('#7dffb0','#ffd36a','#ff6a4a'))]; m.tube([(-3,4.4,0),(-3,5.4,0),(-3.4,5.8,0)],.25,STD,8,'M'); m.tube([(4,2.4,1.2),(5,1.2,1.6),(6,.3,2),(9,.25,2.2)],.22,DK,7); m.tube([(4,1.1,0),(6.4,.9,0)],.14,STD,6,'M'); return bake(m,5,4,.55,0.,var=0,dirt=.12)
def cone(): m=M(); m.box(0,0,0,1.4,.14,1.4,'#e0561f',.03); m.lathe([(.5,.14),(.36,.8)],'#e0561f',12); m.lathe([(.36,.8),(.26,1.3)],WH,12); m.lathe([(.26,1.3),(.13,2.0),(0,2.0)],'#e0561f',12); return bake(m,5,2,.5,0.,var=0,back=False)
def chocks(): m=M(); [m.ext([(-.55,0),(.55,0),(0,.8)],1.8,YE,'z',.05,(x,0,0)) for x in(-1.9,1.9)]; m.tube([(-1.6,.2,.9),(1.6,.2,.9)],.06,'#d8d2c0',4); return bake(m,5,2,.5,0.,var=0,back=False)
def dock():
    """engine service steps: platform 9 high, 8 x 5"""
    m=M(); [m.box(a*3.7,0,b*2.2,.4,9,.4,YE,.05,zone='M') for a in(-1,1) for b in(-1,1)]; [m.bar((-3.7,.6,b*2.2),(3.7,8.4,b*2.2),.25,YE,'M') for b in(-1,1)]; m.box(0,8.6,0,8,.4,5,'#8b9399',.05,zone='Q'); [m.tube([(-3.8,9+q,b*2.3),(3.8,9+q,b*2.3)],.1,YE,6,'M') for q in(1.6,3) for b in(-1,1)]; [m.tube([(a*3.8,9,b*2.3),(a*3.8,12,b*2.3)],.1,YE,6,'M') for a in(-1,1) for b in(-1,1)]; [wheel(m,a*3.7,.4,b*2.2,.4,.3) for a in(-1,1) for b in(-1,1)]
    m.box(-2,9,0,2,1.1,1.4,RED,.1,zone='M'); return bake(m,6,4,.5,0.,var=0)
def car(k=0):
    """parked car, 13 long, paint = colour of the piece. k 0 saloon, 1 hatch, 2 van"""
    m=M(); P=lambda *a,b=.2:m.box(*a,'#ffffff',b,None,'P'); m.box(0,.9,0,12.2,.7,5.2,DK,.1); P(0,1.3,0,12.8,1.9,5.6,b=.5)
    if k==2: m.ext([(-6.3,0),(6.2,0),(4.2,3.6),(-6.3,3.6)],5.5,'#ffffff','z',.3,(0,3.0,0),'P'); m.ext([(2.0,.1),(5.0,.1),(3.4,2.9),(2.0,2.9)],5.9,GL,'z',.05,(0,3.1,0)); m.ext([(5.45,.3),(4.15,3.1),(4.05,3.1),(5.3,.3)],4.9,GL,'z',.02,(.6,3.1,0))
    else:
        t=[(-4.4,0),(3.4,0),(1.6,2.3),(-3.0,2.3)] if k==0 else [(-6.0,0),(3.2,0),(1.5,2.5),(-5.2,2.5)]; m.ext(t,5.0,GL,'z',.2,(0,3.1,0)); a=[q for q in t]; P((a[2][0]+a[3][0])/2,5.25 if k==0 else 5.45,0,a[2][0]-a[3][0]+.2,.3,4.8,b=.14); [m.bar((p[0],3.1,s*2.55),(q[0],5.4 if k==0 else 5.6,s*2.45),.26,'#ffffff','P') for p,q in((t[0],t[3]),(t[1],t[2]),((-.8,0),(-.8,0))) for s in(-1,1)]
    for x in(4,-4): [wheel(m,x,1.15,s*2.5,1.15,.8) for s in(-1,1)]
    [m.box(6.4,2.1,s*2,.12,.5,1.1,'#fff2cf',.03,None,'G') for s in(-1,1)]; [m.box(-6.4,2.2,s*2.1,.12,.5,.9,'#d8402c',.03,None,'G') for s in(-1,1)]; m.box(6.4,1.2,0,.14,.6,3,DK,.03); [m.box(2.2,3.2,s*2.95,.3,.5,.6,DK,.06) for s in(-1,1)]; return bake(m,5,3,.55,0.,var=0,back=False)
def bus():
    """apron bus, 27 long along x (front +x), 8.4 wide, 9.4 high; paint = lower half"""
    m=M(); m.box(0,.9,0,26.4,.7,7.6,DK,.1); m.box(0,1.4,0,27,2.9,8.2,'#ffffff',.3,None,'P'); m.box(0,4.0,0,26.4,3.6,7.9,GL,.2); m.box(0,7.5,0,27,1.3,8.2,WH,.35); m.box(-3,8.7,0,9,.7,5.4,'#c9ced1',.2); m.box(7,8.7,0,4,.6,4.6,'#c9ced1',.2)
    for s in(-1,1):
        for x in(-13.1,-9.4,-5.6,-1.9,1.9,5.6,9.4,13.0): m.box(x,4.2,s*3.98,.4,3.5,.14,WH,.0)
        for x in(-7.5,3.8): m.box(x,1.5,s*4.12,4.6,6.1,.12,'#3a4750',.0); [m.box(x+q,1.7,s*4.2,.18,5.8,.1,ALU,.0,zone='M') for q in(-2.3,0,2.3)]
        m.box(0,3.2,s*4.14,26.6,.45,.08,YE,.0); [wheel(m,x,1.4,s*3.4,1.4,1.0) for x in(-9.6+.0,9.8)]; [m.box(13.52,2.2,s*3,.12,.8,1.2,'#fff2cf',.05,None,'G'),m.box(-13.52,2.4,s*3.4,.12,1.2,.6,'#d8402c',.03,None,'G')]; m.box(13.2,5.6,s*4.5,.4,1.6,.7,DK,.1)
    m.box(13.5,4.3,0,.2,3.1,7.2,GL,.05); m.box(13.56,7.6,0,.12,.8,4.6,'#ffb545',.02,None,'G'); m.box(13.5,1.2,0,.3,.9,7.8,DK,.1); return bake(m,5,5,.58,0.,var=0,dirt=.1,dirth=1.4)
MAKE={'SoftBus':bus,'SoftAirliner':airliner,'SoftFireEngine':firetruck,'SoftTug':tug,'SoftBelt':belt,'SoftUld':uld,'SoftGpu':gpu,'SoftCone':cone,'SoftChocks':chocks,'SoftDock':dock,'SoftCarA':lambda:car(0),'SoftCarB':lambda:car(1),'SoftVan':lambda:car(2)}
if __name__=='__main__': save('/root/v6/airport',MAKE,sys.argv[1:])
