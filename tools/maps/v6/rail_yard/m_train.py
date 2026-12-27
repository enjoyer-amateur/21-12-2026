"""Rolling stock. Wheels stand on the rail tops (1.12), floors at 3.2, step boards below the doors."""
from kr import *
DK='#2f353b'; IR='#454c52'; CRE='#e7dcc0'; WH='P'
def wheel(s,x,z,r=.92,y=None):
    y=1.12+r if y is None else y; g=1 if z>0 else -1; p=[(r+.14,-.26),(r+.14,-.12),(r,.18),(r*.72,.06),(.3,.3),(0,.3)]; s.lathe(p if g>0 else [(a,-b) for a,b in p[::-1]],'#54504d',10,(x,y,z),'z',zone='X')
def bogie(s,x,wb=2.6,r=.92):
    for a in(-wb,wb):
        for z in(-2.6,2.6): wheel(s,x+a,z,r)
        s.b(x+a,1.9,0,.4,.4,5,DK,'M')
    for g in(-1,1): s.prof([(x-wb-1.5,1.75),(x-wb+1,1.55),(x-1,1.35),(x+1,1.35),(x+wb-1,1.55),(x+wb+1.5,1.75),(x+wb+1.5,2.35),(x-wb-1.5,2.35)],-.18,.18,IR,'M',at=(0,0,g*3.6)); [s.b(x+a,1.6,g*3.85,.9,.9,.3,'#3b4147','M') for a in(-wb,wb)]; [s.b(x+a,1.5,g*3.8,.55,.9,.4,'#7a4a36','M',skip='bt') for a in(-.6,.6)]
    s.b(x,1.6,0,1.6,.8,7,IR,'M')
def ends(s,L,y=3.0,w=2.9):
    """buffers, coupling hook, air pipes at both ends"""
    for g in(-1,1):
        for z in(-w,w): s.lathe([(.42,0),(.38,1.1),(.95,1.15),(.9,1.42),(0,1.45)] if g>0 else [(0,-1.45),(.9,-1.42),(.95,-1.15),(.38,-1.1),(.42,0)],DK,8,(g*L/2,y,z),'x',zone='M')
        s.b(g*(L/2+.5),y-.2,0,1.2,.35,.3,DK,'M'); s.rod([(g*(L/2),y-.2,1),(g*(L/2+.7),y-.9,1.1),(g*(L/2+.9),y-.5,1.2)],.1,'#1f2226',5)
def coach(kind=0):
    """48 long; doors open at x +-14 on both sides, windows open, bullets fit under it. Paint = lower and upper half"""
    s=B(); y=3.2; Wn=[(-22.9,-18.1),(-10.2,-5.4),(-4.9,-.35),(.35,4.9),(5.4,10.2),(18.1,22.9)]; D=[(-17,-11),(11,17)]
    s.b(0,2.35,0,48,.8,9.4,DK,'M'); s.hp(0,2.3,0,48,.9,10,c='dark'); s.floor(-23.7,-4.5,23.7,4.5,y,'#8a7256' if kind else '#6f7a7c','W' if kind else 'M',5,cell=(3,1.5),noise=.05)
    [s.b(0,2.3,g*4.85,48,.85,.35,IR,'M') for g in(-1,1)]
    for g in(-1,1):
        z=g*4.72; r=0 if g>0 else 180; f=lambda a,b:(a,b) if g>0 else (-b,-a); dh=[f(*q) for q in D]; wh=[f(*q) for q in Wn]
        k=dict(zone='P',ci='#d9ceb4' if not kind else '#8a5f3c',zi='L' if not kind else 'W',dirt=.12,noise=.03,step=6,top=False,hull=False,ends=False); band=CRE if kind==0 else '#efe4c6'
        s.wall(0,z,r,48,2.5,.5,[(a,b,0,2.5) for a,b in dh],'#ffffff',y=y,seed=1,**k); s.wall(0,z,r,48,4.1,.5,[(a,b,.35,3.75,.18) for a,b in wh]+[(a,b,0,4.1) for a,b in dh],band if kind==0 else '#ffffff',y=y+2.5,seed=2,**{**k,'zone':'M' if kind==0 else 'P','dirt':0}); s.wall(0,z,r,48,2,.5,[(a,b,0,1.0) for a,b in dh],'#ffffff',y=y+6.6,seed=3,**{**k,'dirt':0})
        for a,b in((-24,-17),(-11,11),(17,24)):
            for yy,hh,c in((2.42,.16,'#c9a24a'),(6.6,.16,'#c9a24a')): s.b((a+b)/2,y+yy,z+g*.28,b-a,hh,.08,c,'M',skip='n' if g>0 else 's')
            s.b((a+b)/2,y+8.35,z+g*.32,b-a,.3,.18,sh('#ffffff',.8),'P')
        for a,b in D: # frame, slid door leaf beside the opening, step board, grab rails
            for u in(a,b): s.b(u,y,z,.35,7.6,.66,'#c8ccc9','M')
            s.b((a+b)/2,y+7.5,z,6.3,.35,.66,'#c8ccc9','M'); s.b((a+b)/2,1.45,g*5.6,6,.25,1.5,'#6e7275','Q'); [s.b((a+b)/2+q,1.5,g*5.1,.25,1.0,.3,DK,'M') for q in(-2.6,2.6)]; s.hp((a+b)/2,.2,g*5.55,6,1.5,1.5,c='dark'); [s.rod([(u+q,y+1.6,z+g*.45),(u+q,y+4.6,z+g*.45)],.09,'#d9b45a',5,'M') for u,q in((a,-.5),(b,.5))]
        # luggage rack over the windows
        for a,b in((-10.6,10.6),): s.b(0,y+6.6,g*3.9,b-a,.12,1.2,'#9aa4a6','M'); s.b(0,y+6.75,g*3.35,b-a,.3,.12,'#c9a24a','M'); 
        # seats
        for x,t in((-9.2,1),(-4.9,-1),(4.9,1),(9.2,-1)): c='#345f86' if not kind else '#7c2f2f'; s.b(x,y+.35,g*3.35,1.9,1.1,2.1,c,'F',skip='b'); s.box(x-t*1.05,y+.6,g*3.35,.6,3.4,2.1,c,.16,zone='F'); s.hp(x-t*.3,y,g*3.35,2.4,3.4,2.1,c='seat')
        for x in(-20.5,20.5): c='#345f86' if not kind else '#7c2f2f'; s.b(x,y+.35,g*3.5,4.6,1.1,1.7,c,'F',skip='b')
    # hull: per side 4 piers at the doors, 3 sills, one beam; ends, roof
    for g in(-1,1):
        [s.hp(x,y,g*4.7,1.1,8.6,.6,c='train') for x in(-17.5,-10.6,10.6,17.5)]; [s.hp(x,y,g*4.7,w,2.8,.6,c='train') for x,w in((-21,6),(0,20.2),(21,6))]; s.hp(0,y+6.6,g*4.7,48,2,.6,c='train'); s.hp(g*23.7,y,0,.6,8.6,8.8,c='train')
    s.hp(0,y+8.6,0,48.6,1.6,8.4,c='light'); [s.hp(q*17,1.1,0,8,1.2,7.6,c='dark') for q in(-1,1)]
    for g in(-1,1): # ends with the gangway
        s.wall(g*23.72,0,g*90,8.9,8.6,.5,[],'#ffffff','P',ci='#d9ceb4' if not kind else '#8a5f3c',zi='L',y=y,top=False,hull=False,dirt=.12,step=5); s.b(g*24.15,y+.1,0,.5,7.2,3.8,'#23272b','P'); [s.b(g*24.3,y,q*1.9,.8,7.4,.4,'#3b4147','F') for q in(-1,1)]; s.b(g*24.3,y+7.3,0,.8,.4,4.2,'#3b4147','F'); s.b(g*23.4,y,0,.1,7,3.2,'#6f7a7c' if not kind else '#6b4a30','M'); [s.b(g*24.0,y+3,q*3.2,.1,2.6,1.6,'#33464f','P') for q in(-1,1)]; [s.lathe([(0,0),(.35,0),(.3,.2)] if g>0 else [(.3,-.2),(.35,0),(0,0)],'#ff6a50',8,(g*24.05,y+1.4,q*3.4),'x',zone='G') for q in(-1,1)]
    # curved roof, ceiling, lamps, vents
    n=8; R=[(-5.25+10.5*i/n,y+8.6+1.75*math.sqrt(max(0,1-((i-n/2)/(n/2))**2)*.98+.02)) for i in range(n+1)]; P=[(-5.25,y+8.35)]+R+[(5.25,y+8.35)]; cr='#b9bdb9' if not kind else '#d6d2c4'; s.prof(P[::-1],-24.3,24.3,cr,'M',ax='x',nz=4,cc=[sh(cr,.8)]+[sh(cr,.9+.1*math.sin(i)) for i in range(n+2)])
    s.quad([(-23.4,y+8.3,-4.5),(23.4,y+8.3,-4.5),(23.4,y+8.3,4.5),(-23.4,y+8.3,4.5)],'#ece4d0','L',n=(0,-1,0)); [s.b(x,y+8.15,0,3.4,.14,.7,'#fff2d4','G') for x in(-20,-14,-7,0,7,14,20)]; [s.b(x,y+10.15,0,2.4,.6,1.6,'#8f9592','M') for x in(-18,-9,0,9,18)] if not kind else [s.b(0,y+10.2,0,40,.9,3.4,'#c9c4b4','M'),s.b(0,y+11.1,0,41,.2,4.2,cr,'M')]
    for x in(-11,-17,11,17): s.rod([(x,y,1.9),(x,y+8.3,1.9)],.1,'#d9b45a',6,'M')
    [bogie(s,x) for x in(-17,17)]; [s.b(x,1.25,z,5,1.1,1.6,'#3b4147','M') for x,z in((-5,3.6),(4,-3.6),(3,3.4))]; ends(s,48.6); return s
def under(s,L,w=8.6,y=3.1,c=IR):
    [s.b(0,y-.9,g*(w/2-.3),L,.9,.6,c,'M') for g in(-1,1)]; s.b(0,y-.75,0,L,.6,2.2,DK,'M'); [s.b(g*(L/2-.3),y-.95,0,.6,1.0,w,c,'M') for g in(-1,1)]; [s.b(-L/2+L*i/6,y-.8,0,.4,.6,w-1,DK,'M') for i in range(1,6)]
    s.rod([(-L*.18,1.9,w/2-.2),(L*.18,1.9,w/2-.2)],.09,'#d0d4d2',5,'M'); s.lathe([(.55,-.06),(.7,-.06),(.7,.06),(.55,.06)],'#d0d4d2',10,(L*.05,2.2,w/2+.15),'z',zone='M')
def tank(kind=0):
    """kind 0 milk (steel, blue band), 1 oil (paint with dark runs), 2 gas (white, sun roof)"""
    s=B(); L=40; r=4.15; yc=3.3+r; under(s,L); s.hp(0,1.4,0,L,1.8,8,c='dark'); [bogie(s,x) for x in(-13.5,13.5)]; ends(s,L,2.9)
    pf=[(0,-18.3),(r*.5,-18.1),(r*.82,-17.5),(r*.97,-16.6),(r,-15.6)]; N=[(r,-15.6),(r,-7.8),(r,0),(r,7.8),(r,15.6)]; body=pf+N[1:]+[(a,-b) for a,b in pf[::-1]][1:]; body=pf+[(r,-7.8),(r,0),(r,7.8)]+[(a,-b) for a,b in pf[::-1]]
    s.lathe(body,'#ffffff',24,(0,yc,0),'x','P'); s.P.append(K.hc(0,0,36,8.4,'light',3.3))
    for x in(-15.4,-7.8,0,7.8,15.4): s.lathe([(r+.09,-.14),(r+.09,.14)],'#c9ced0' if kind!=1 else '#2b2d2f',24,(x,yc,0),'x',zone='M')
    if kind==0: s.lathe([(r+.05,-3.4),(r+.05,3.4)],'#2f6a9a',24,(3.9,yc,0),'x',zone='M')
    if kind==1:
        for x,q in((0,1),(0,-1),(9,1),(-9,-1)): # runs of oil from the dome
            a0=.25; V=[];
            for i in range(6): a=a0+i*.3; w=.9*(1-i/7); V+=[(x-w,yc+(r+.06)*math.cos(a),q*(r+.06)*math.sin(a)),(x+w,yc+(r+.06)*math.cos(a),q*(r+.06)*math.sin(a))]
            V=np.array(V); Nn=(V-[0,yc,0])*[0,1,1]; Nn/=np.linalg.norm(Nn,axis=1,keepdims=True); s.add(V,Nn,[f for i in range(5) for f in((2*i,2*i+1,2*i+3),(2*i,2*i+3,2*i+2))],'#33291f','M')
    if kind==2:
        n=8; [s.quad([(-14,yc+(r+.7)*math.cos(a0),(r+.7)*math.sin(a0)),(14,yc+(r+.7)*math.cos(a0),(r+.7)*math.sin(a0)),(14,yc+(r+.7)*math.cos(a1),(r+.7)*math.sin(a1)),(-14,yc+(r+.7)*math.cos(a1),(r+.7)*math.sin(a1))],'#e9ecea','M',two=True) for a0,a1 in zip(np.linspace(-1,1,n+1),np.linspace(-1,1,n+1)[1:])]; s.lathe([(r+.05,-.7),(r+.05,.7)],'#d9732c',24,(-11.4,yc,0),'x',zone='M')
    s.cyl(0,yc+r-.3,0,1.6,1.5 if kind!=2 else 1.9,'#ffffff',14,zone='P'); s.lathe([(1.9,0),(1.9,.3),(.9,.6),(0,.65)],IR,14,(0,yc+r+1.2+(.4 if kind==2 else 0),0),zone='M')
    if kind!=2: # catwalk on top, ladder at the side
        for g in(-1,1): s.b(g*5.4,yc+r+.15,0,7.4,.16,2.2,'#7d868a','Q'); [s.b(g*(2.2+q),yc+r-.3,0,.2,.5,1.8,IR,'M',skip='bt') for q in(0,6)]; s.rod([(g*1.9,yc+r+.3,1.05),(g*1.9,yc+r+2.6,1.05),(g*9,yc+r+2.6,1.05),(g*9,yc+r+.3,1.05)],.1,'#d3a52e',5,'M')
    for q in(-.7,.7): s.rod([(q,yc+r+.4,2.0),(q,yc+r*.72,3.6),(q,yc,r+.5),(q,3.1,r+.5)],.1,'#d3a52e',5,'M')
    [s.b(0,3.6+i*.95,r+.5-(max(0,(3.6+i*.95-yc))**2)*.1,1.4,.14,.14,'#d3a52e','M') for i in range(7)]; [s.b(x,3.0,0,1.6,2.2,6.6,IR,'M') for x in(-12,12)]; [s.beam4((g*19.4,3.1,q*3.6),(g*16.6,6.6,q*3.2),.35,.35,IR,'M') for g in(-1,1) for q in(-1,1)]
    s.cyl(0,1.5,0,.6,1.9,IR,10,zone='M'); [s.rod([(0,1.9,0),(0,1.9,g*3.8)],.32,IR,8,'M') for g in(-1,1)]; [s.lathe([(.15,0),(.6,0),(.6,.15),(.15,.15)],'#b8402c',10,(1.2,2.1,g*4.3),'z',zone='M') for g in(-1,1)]; s.b(-14,4.6,r*.98,2.6,1.4,.15,'#d9732c','M'); s.b(-14,4.6,-r*.98,2.6,1.4,.15,'#d9732c','M'); return s
def hopper(load=False):
    """open wagon, one end let down as a ramp at +x; steel with ribs; hole in the +z side at x -6"""
    s=B(); L=36; y=3.1; under(s,L,9); s.hp(0,1.2,0,L,1.9,9,c='dark'); [bogie(s,x) for x in(-12.5,12.5)]; ends(s,L,2.8,3.1); c='#ffffff'; T_=.5
    s.floor(-18,-4.2,18,4.2,y,'#7d6148','W',4,cell=(1.8,8.4),noise=.1)
    for g in(-1,1):
        z=g*4.3; hs=[(-7.3,-4.7,1.7,4.3)] if g>0 else []; s.wall(0,z,0 if g>0 else 180,L,6,T_,hs,c,'P',ci='#8f8a84',y=y,step=3,dirt=.35,noise=.08,seed=5+g,hull=False,top=False,ends=True); s.b(0,y+5.8,z,L+.2,.45,.95,sh(c,.82),'P'); s.b(0,y,z+g*.35,L,.5,.3,sh(c,.75),'P')
        for x in(-17.6,-13,-8.8,-3.2,1.6,6.2,10.8,15.2): s.b(x,y+.3,z+g*.42,.5,5.6,.45,sh(c,.86),'P',skip='bt')
        if g>0: [s.b(-6+q*1.55,y+1.3,z,.5,3.4,.9,'#4a4038','X') for q in(-1,1)]; [s.b(-6,y+q,z,3.6,.5,.9,'#4a4038','X') for q in(1.2,4.25)]
        s.beam4((17.8,y+5.4,z),(24.6,.9,g*3.6),.12,.12,'#5a5f63','M')
    s.wall(-17.7,0,-90,8.2,6,.5,[],c,'P',ci='#8f8a84',y=y,step=3,dirt=.35,noise=.08,hull=False); [s.b(-18.1,y+.2,q,.4,5.6,.5,sh(c,.86),'P',skip='bt') for q in(-2.6,0,2.6)]; s.b(-17.75,y+5.8,0,.95,.45,8.8,sh(c,.82),'P')
    # ramp: the end door
    a=A(17.9,y,0); b=A(26,.05,0); d=b-a; l=np.linalg.norm(d); n=A(-d[1],d[0],0)/l; s.quad([a+[0,0,-4],a+[0,0,4],b+[0,0,4],b+[0,0,-4]],np.array([H('#8a7a6a'),H('#8a7a6a'),H('#6a5a4a'),H('#6a5a4a')]),'X',n=n); s.quad([a+[0,-.4,-4],a+[0,-.4,4],b+[0,-.1,4],b+[0,-.1,-4]],'#4a3a30','X',n=-n); [s.b(*(a+(b-a)*t+[0,.02,0]),.25,.14,7.6,'#4a3a30','X') for t in(.2,.4,.6,.8)]; [s.beam4(a+[0,-.05,g*4],b+[0,.05,g*4],.4,.35,sh(c,.8),'P') for g in(-1,1)]
    s.hp(0,y,-4.3,L,6,.6,c='rust'); s.P+=[dict(q,y=q['y']+y,z=q['z']+4.3) for q in K.hole_wall(36,6,'rust',-6,2.6,t=.6)]; s.hp(-17.7,y,0,.6,6,8,c='rust'); s.P.append(K.ramp(22,0,8,8,y,'rust',0,90))
    r=rng(3) # what is left of the last load
    for x,z,w,h in((-15,-2.6,4.6,1.7),(-15.6,2.4,3.2,1.1),(3,-3.4,5,.8)):
        k=8; P=[(x,y+h,z)]+[(x+w/2*math.cos(a)*r.uniform(.8,1.1),y+.03,np.clip(z+w/2*math.sin(a),-4.0,4.0)) for a in np.linspace(0,2*math.pi,k,endpoint=False)]; P=np.array(P); [s.add(P[[0,1+i,1+(i+1)%k]],np.repeat((lambda v:v/np.linalg.norm(v)*np.sign(v[1]))(np.cross(P[1+i]-P[0],P[1+(i+1)%k]-P[0]))[None],3,0),[(0,1,2)],sh('#8c7f70',r.uniform(.8,1.15)),'K') for i in range(k)]
    return s
def spin(s,T,at,o):
    """o turned by T and moved into s"""
    for z,l in o.z.items():
        for V,N,F,c in l: s.z.setdefault(z,[]).append((V@T.T+at,N@T.T,F,c))
def wreck():
    """derailed: the wagon leans against its spilled gravel, 17 degrees over"""
    s=B(); o=hopper(); T=Ry(9)@Rx(17); spin(s,T,A(0,-.35,-1.2),o); r=rng(8)
    n,m=15,11; X=np.linspace(-15,17,n); Z=np.linspace(2.5,13,m); u,v=np.meshgrid((X+15)/32,(Z-2.5)/10.5); h=5.2*np.sin(np.pi*np.clip(u,0,1))**.55*np.clip(1-v,0,1)**1.15*(1+.18*np.sin(u*17+v*5)+.12*np.sin(u*9-v*13)); edge=(u<.01)|(u>.99)|(v>.99); h=np.where(edge,-.7,h-.15); P=np.stack([X[None]+0*v,h,Z[:,None]+0*u+.8*np.sin(u*11)*v],-1); cc=H('#8d8375')*(1+r.uniform(-.16,.16,h.shape)[...,None]); s.sheet(P[:,::-1],cc[:,::-1],'K',double=True)
    for i in range(16): a,b=r.uniform(-15,18),r.uniform(10,14); q=r.uniform(.35,.9); V,F=ico(1); s.add(V*[q,q*.7,q*.9]*r.uniform(.8,1.15,(12+30,1))[:len(V)]+[a,q*.3,b],V,F,sh('#8d8375',r.uniform(.8,1.15)),'K')
    s.P=[]; s.hp(-1,-.4,-2,37,3.6,8,r=9,c='dark'); s.hp(-1,3.2,-1.4,36,2.2,7,r=9,c='dark')
    for i,(z0,hh) in enumerate(((4.0,4.4),(5.8,3.4),(7.6,2.4),(9.4,1.5),(11.2,.7))): s.hp(1,-.5,z0,26-i*2.5,hh+.2,1.9,c='gravel')
    return s
def flat(load='crates'):
    s=B(); L=40; y=3.2; under(s,L,9); s.hp(0,1.2,0,L,2,9,c='dark'); [bogie(s,x) for x in(-13.5,13.5)]; ends(s,L,2.8,3.1); s.b(0,y-.62,0,L,.44,8.9,'#5d4a38','W'); s.floor(-L/2,-4.5,L/2,4.5,y,'#8a6b4c','W',4,cell=(1.75,9),noise=.1); r=rng(4)
    for g in(-1,1):
        for x in(-17,-9,-1,7,15): s.b(x,y-.5,g*4.65,.45,2.6 if load!='box' else 1.0,.35,IR,'M')
        s.b(0,y-.2,g*4.6,L,.45,.2,IR,'M')
    if load!='box':
        a=A(19.9,y,0); b=A(27.5,.05,0); n=A(y,7.6,0)/math.hypot(y,7.6); s.quad([a+[0,0,-3],a+[0,0,3],b+[0,0,3],b+[0,0,-3]],'#8a6b4c','W',n=n); s.quad([a+[0,-.35,-3],a+[0,-.35,3],b+[0,-.1,3],b+[0,-.1,-3]],'#4a3a2a','W',n=-n); [s.b(*(a+(b-a)*t),.3,.16,5.6,'#5d4a38','W') for t in np.linspace(.12,.9,7)]; [s.quad([a+[0,0,g*3],b+[0,0,g*3],b+[0,-.1,g*3],a+[0,-.35,g*3]],'#5d4a38','W',n=(0,0,g)) for g in(-1,1)]; s.P.append(K.ramp(23.8,0,6,7.8,y,'path',0,90))
    if load=='crates':
        from props import woodbox
        for x,z,w,h,d,c in((-11,0,9,5,6,'#a8804f'),(9,1.2,7,4,5,'#8f6a42')):
            s.b(x,y+.1,z,w-.3,h-.2,d-.3,sh(c,.86),'W',skip='b'); [s.b(x+a*(w/2-.3),y,z+b*(d/2-.3),.6,h,.6,c,'W',skip='b') for a in(-1,1) for b in(-1,1)]; [s.b(x,y+q,z+b*(d/2-.12),w-.8,.55,.24,sh(c,1.05),'W') for b in(-1,1) for q in(0,h-.55)]; [s.b(x+a*(w/2-.12),y+q,z,.24,.55,d-.8,sh(c,1.05),'W') for a in(-1,1) for q in(0,h-.55)]
            [s.beam4((x-w/2+.7,y+.6,z+b*(d/2-.14)),(x+w/2-.7,y+h-.6,z+b*(d/2-.14)),.2,.5,sh(c,1.02),'W') for b in(-1,1)]; [s.b(x-w/2+w*i/4,y+.3,z,.06,h-.4,d-.22,sh(c,.55),'W',skip='btew') for i in range(1,4)]; s.hp(x,y,z,w,h,d,c='wood')
        s.b(-1.4,y,-2.4,3,2.2,2.6,'#48708a','F'); s.hp(-1.4,y,-2.4,3,2.2,2.6,c='wood')
    if load=='logs':
        k=0
        for row,(m,yy) in enumerate(((4,0),(3,1.75),(2,3.5))):
            for i in range(m): q=.98+r.uniform(-.1,.08); z=-(m-1)*1.02+i*2.04; x0,x1=-17+r.uniform(-.8,.8),12.6+r.uniform(-.8,.8); c=sh(('#7a5b40','#6d4f38','#85664a')[(i+row)%3],r.uniform(.9,1.1)); s.lathe([(q,x0),(q*.97,(x0+x1)/2),(q*.93,x1)],c,9,(0,y+.98+yy,z),'x',zone='W'); [s.lathe([(q*.95,0),(0,0)] if g>0 else [(0,0),(q*.95,0)],'#cfa877',9,(x1 if g>0 else x0,y+.98+yy,z),'x',zone='W') for g in(-1,1)]
        [s.b(x,y,g*4.2,.5,5.4,.5,'#5d4a38','W') for x in(-12,-1,9) for g in(-1,1)]; [s.rod([(x,y+3.2,-4.2),(x,y+4.9,-2.3),(x,y+5.6,0),(x,y+4.9,2.3),(x,y+3.2,4.2)],.08,'#b8b4a8',4,'M') for x in(-12,9)]; s.hp(-2.2,y,0,30,2.2,8.2,c='wood'); s.hp(-2.2,y+2.2,0,30,1.7,6,c='wood'); s.hp(-2.2,y+3.9,0,30,1.7,4,c='wood')
    return s
def loco(kind=0):
    """0 yard engine: long bonnet, cab at +x; 1 main line engine: full body, slanted fronts"""
    s=B(); y=3.2; c='#ffffff'; L=36 if kind==0 else 38; under(s,L,9,y,DK); [bogie(s,x,2.9,.92) for x in(-11.5,11.5)]; ends(s,L,3,3); s.b(0,1.4,0,9,1.6,7.4,DK,'M'); s.b(0,y-.05,0,L,.3,9.2,'#6a6f72','Q'); s.hp(0,1.2,0,L,2.3,9,c='dark')
    ye='#e2b63a'
    if kind==0:
        yb=y+.25; P=[(-3.1,yb),(3.1,yb),(3.1,yb+5.6),(2.3,yb+6.4),(-2.3,yb+6.4),(-3.1,yb+5.6)]; s.prof(P,-16.6,8.2,c,'P',ax='x',nz=4,cc=[c,sh(c,.98),sh(c,.92),sh(c,.86),sh(c,.92),sh(c,.98)]); s.hp(-4.2,yb,0,24.8,6.4,6.4,c='cargo')
        for g in(-1,1):
            for i in range(6): x=-14.4+i*3.9; s.b(x,yb+.7,g*3.12,3.3,4.2,.14,sh(c,.9),'P'); [s.b(x,yb+1.2+j*.62,g*3.22,2.5,.26,.12,'#23272b','M') for j in range(5 if i in(0,1,4) else 0)]; s.b(x+1.2,yb+2.6,g*3.24,.18,.7,.14,'#c9ced0','M')
            s.b(-4.2,yb+5.05,g*3.12,24.8,.35,.12,ye,'M'); s.rod([(-17.4,y+.3,g*4.3),(-17.4,y+3.4,g*4.3),(7.6,y+3.4,g*4.3)],.1,ye,5,'M'); [s.rod([(x,y+.3,g*4.3),(x,y+3.4,g*4.3)],.09,ye,5,'M') for x in(-12,-6,0,6)]
        for i,x in enumerate((-13,-8.6)): s.lathe([(1.7,0),(1.7,.35),(1.4,.5)],IR,14,(x,yb+6.35,0),zone='M'); s.lathe([(0,.3),(1.4,.3)],'#1f2327',14,(x,yb+6.35,0),zone='M'); [s.b(x,yb+6.7,0,3,.08,.18,'#7d868a','M',Ry(a)) for a in(0,60,120)]
        s.b(-1.5,yb+6.4,0,3.4,.8,1.8,IR,'M'); s.cyl(-1.5,yb+7.2,0,.5,.9,'#23272b',10,zone='M'); s.lathe([(0,0),(.34,.0),(.3,1)],'#c9a24a',8,(4,yb+7,0),'x',zone='M'); s.b(4.2,yb+6.4,0,.3,.7,.3,IR,'M')
        s.wall(8.4,0,-90,8.6,10.4,.4,[(-4,-3.2,5.6,8.6),(3.2,4,5.6,8.6)],c,'P',y=yb,inner=False,hull=False,top=False); s.wall(16.8,0,90,8.6,10.4,.4,[(-3.8,-.4,5.4,9),(.4,3.8,5.4,9)],c,'P',y=yb,inner=False,hull=False,top=False)
        for g in(-1,1): s.wall(12.6,g*4.3,0 if g>0 else 180,8.4,10.4,.4,[(-3.4,3.4,5.4,9)],c,'P',y=yb,inner=False,hull=False,top=False,seed=3); s.b(12.6,yb+5.5,g*4.25,6.8,3.4,.12,'#6f97a5','V'); s.b(12.6,yb+4.6,g*4.52,8.4,.35,.12,ye,'M'); s.b(12.6+g*2.4,yb+.3,g*4.5,2.6,4.2,.14,sh(c,.9),'P'); [s.b(17.6,1.4+j*1.05,g*3.9,1.2,.2,1.6,IR,'Q') for j in range(3)]; s.b(12.6,yb+9.0,g*4.55,7.2,.25,.7,IR,'M')
        [s.b(17.0,yb+5.5,q*2.1,.12,3.4,3.3,'#6f97a5','V') for q in(-1,1)]; [s.b(8.2,yb+5.6,q*3.6,.12,3,.8,'#6f97a5','V') for q in(-1,1)]; P=[(-4.8,yb+10.3),(4.8,yb+10.3),(4.8,yb+10.7),(2.6,yb+11.4),(-2.6,yb+11.4),(-4.8,yb+10.7)]; s.prof(P,7.6,17.6,sh(c,.8),'P',ax='x'); s.hp(12.6,yb,0,9,11.2,9,c='cargo')
        for g,x in((1,17.1),(-1,-16.7)): s.b(x,yb+1.6,0,.35,1.9,5.6,ye,'M'); [s.prof([(-2.4+i*1.6,yb+1.65),(-1.8+i*1.6,yb+1.65),(-1.0+i*1.6,yb+3.45),(-1.6+i*1.6,yb+3.45)],x+g*.19,x+g*.22,'#23272b','P',ax='x') for i in range(3)]; [s.lathe([(0,0),(.5,0),(.55,-.3)] if g>0 else [(.55,.3),(.5,0),(0,0)],'#fff4cc',10,(x+g*.35,yb+4.6,q*2.2),'x',zone='G') for q in(-1,1)]
    else:
        yb=y+.25; prof_=[(-19,yb),(19,yb),(19,yb+4.4),(17.2,yb+8.6),(15.6,yb+9.6),(-15.6,yb+9.6),(-17.2,yb+8.6),(-19,yb+4.4)]
        s.prof(prof_,-4.6,4.6,c,'P',cc=[c,sh(c,.98),sh(c,.96),sh(c,.9),'#a9adaa','#a9adaa',sh(c,.96),sh(c,.98)][:8]); s.prof([(-4.9,yb+8.7),(4.9,yb+8.7),(4.2,yb+9.75),(2,yb+10.3),(-2,yb+10.3),(-4.2,yb+9.75)],-15.8,15.8,'#a9adaa','M',ax='x',nz=2)
        for g in(-1,1):
            s.quad([(-18.98,yb+1.6,g*4.66),(18.98,yb+1.6,g*4.66),(18.98,yb+3.4,g*4.66),(-18.98,yb+3.4,g*4.66)],CRE,'M',n=(0,0,g)); s.b(0,yb+3.4,g*4.66,38,.18,.12,'#c9a24a','M')
            for x in(-9.5,-3.2,3.2,9.5): s.b(x,yb+4.4,g*4.66,4.6,3,.16,IR,'M'); [s.b(x,yb+4.7+j*.5,g*4.76,4.2,.22,.14,'#7d868a','M') for j in range(5)]
            for x in(-14.8,14.8): s.b(x,yb+.4,g*4.68,2.2,7.8,.14,sh(c,.88),'P'); s.b(x,yb+5,g*4.74,1.5,2.4,.12,'#33464f','P'); [s.rod([(x+q,yb+1,g*4.95),(x+q,yb+5,g*4.95)],.08,'#d9b45a',5,'M') for q in(-1.5,1.5)]; [s.b(x,1.3+j*1.0,g*4.6,2,.18,.7,IR,'Q') for j in range(2)]
            for q in(-1,1): # windscreens and lamps
                X=lambda yy:g*(19-(yy-4.4)*1.8/4.2+.06); s.quad([(X(5),yb+5,q*.3),(X(5),yb+5,q*4.0),(X(8),yb+8,q*3.8),(X(8),yb+8,q*.3)],'#2c3f49','P',n=(g,.4,0)); s.lathe([(0,0),(.55,0),(.6,-.3)] if g>0 else [(.6,.3),(.55,0),(0,0)],'#fff4cc',10,(g*19.25,yb+2.5,q*3.2),'x',zone='G')
            s.quad([(g*19.05,yb+1.6,-4.6),(g*19.05,yb+1.6,4.6),(g*19.05,yb+3.4,4.6),(g*19.05,yb+3.4,-4.6)],CRE,'M',n=(g,0,0)); s.b(g*19.1,yb+3.9,0,.2,.3,8.4,'#c9a24a','M'); s.b(g*19.2,1.2,0,.6,1.4,7,DK,'M')
        [s.lathe([(1.7,0),(1.7,.35),(1.4,.5)],IR,14,(x,yb+10.2,0),zone='M') for x in(-7,0)]; [s.lathe([(0,.4),(1.4,.4)],'#1f2327',14,(x,yb+10.2,0),zone='M') for x in(-7,0)]; s.b(7,yb+10.2,0,3,.7,2,IR,'M'); s.hp(0,yb,0,37,9.6,9.2,c='cargo'); s.hp(0,yb+9.6,0,31,.8,6,c='cargo')
    return s
def handcar():
    s=B(); c='#a8402c'; [wheel(s,a*2.4,b*2.6,.66) for a in(-1,1) for b in(-1,1)]; s.b(0,2.3,0,8,.5,6,'#7d6148','W'); [s.b(0,1.8,g*2.3,7.6,.5,.5,DK,'M') for g in(-1,1)]; [s.beam4((g*1,2.8,0),(0,6,0),.35,.5,c,'M') for g in(-1,1)]; s.beam4((-3.6,6.9,0),(3.6,5.5,0),.35,.5,c,'M'); [s.rod([(g*3.6,6.2-g*.7,-1.6),(g*3.6,6.2-g*.7,1.6)],.16,'#c9a24a',6,'W') for g in(-1,1)]; s.b(2.6,2.8,-1.9,1.8,1.4,1.4,'#48708a','M'); s.hp(0,1.4,0,8,1.4,6,c='wood'); s.hp(0,2.8,0,2,3.4,1,c='metal'); return s
MODELS={'Coach':coach,'CoachOld':lambda:coach(1),'TankMilk':tank,'TankOil':lambda:tank(1),'TankGas':lambda:tank(2),'OpenWagon':hopper,'Derailed':wreck,'FlatCrates':flat,'FlatLogs':lambda:flat('logs'),'FlatBox':lambda:flat('box'),'YardEngine':loco,'MainEngine':lambda:loco(1),'HandCar':handcar}
