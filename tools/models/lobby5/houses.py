"""The seven places of THE ARCHIVE. Real studs, origin = LobbyConfig.section(name), front +Z looks to the start platform."""
from ax import *
def shellhall(p,W,zb,zf,h,ribs=(),col=S0,back=True):
    """back wall, side walls with buttresses, dark pitched ceiling"""
    a=W/2
    if back: p.box(0,0,zb,W,h,1.8,'Stone',S1,.1); p.block(0,0,zb,W,h+6,1.8)
    for s in(-1,1):
        p.box(s*a,0,(zb+zf)/2,1.8,h,zf-zb,'Stone',S1,.1); p.block(s*a,0,(zb+zf)/2,1.8,h,zf-zb); p.box(s*a,h,(zb+zf)/2,2.6,.8,zf-zb+.6,'Trim',S2,.12); p.box(s*(a-1),0,(zb+zf)/2,.5,1.4,zf-zb-1,'Trim',S1,.1)
        for z in ribs: p.box(s*(a+1.3),0,z,2.2,h*.72,2.4,'Stone',col,.16); p.loft([[A(s*(a+1.3)+u,y,z+v) for u,v in((-w,-1.2),(w,-1.2),(w,1.2),(-w,1.2))] for y,w in((h*.72,1.1),(h*.9,.35))],'Trim',S2,0)
def roof(p,W,zb,zf,h,top,col=S1,ribs=3,rib=S2,line=VI):
    a=W/2+.6
    for s in(-1,1):
        P=[A(s*a,h+.4,zb),A(0,top,zb),A(0,top,zf),A(s*a,h+.4,zf)]; Q=[q-A(0,1.1,0) for q in P]; p.loft([P,Q],'Stone',col,0,grid=True)
        for i in range(ribs): z=zb+(zf-zb)*(i+.5)/ribs; p.loft([[A(s*a*(1-t)+0,h+.4+(top-h-.4)*t-1.0,z+e) for t in(0,1)]+[A(s*a*(1-t),h+.4+(top-h-.4)*t-1.9,z+e) for t in(1,0)] for e in(-.45,.45)],'Trim',rib,0,grid=False)
    p.box(0,top-.5,(zb+zf)/2,1.2,1.2,zf-zb,'Trim',S2,.1); p.slab([(-a+.6,h),(a-.6,h),(0,top-1)],zb-.4,zb+.9,'Stone',S1,bevel=0,grid=True); hoop(p,(top-h)*.2,.14,.2,(0,h+(top-h)*.36,zb+1),col=line) if line else None
def lancet(p,x,y,z,w,h,rise,glow,frame=S2,mull=True,T=np.eye(3),deep=.5):
    """window or niche with light in it"""
    at=(x,y,z); P=parch(w,h,rise); p.slab(P,0,deep*.35,'Glow',glow,T=T,at=at,bevel=0,grid=False); p.band(P,-.1,.42,0,deep,'Trim',frame,0,T=T,at=at,grid=False)
    if mull: q=np.asarray(T)@A(0,0,deep*.5)+A(*at); p.box(q[0],q[1],q[2],.22,h+rise*.8,.3,'Trim',frame,0,T,grid=False); q=np.asarray(T)@A(0,h*.55,deep*.5)+A(*at); p.box(q[0],q[1],q[2],w,.22,.3,'Trim',frame,0,T,grid=False)
def niche(p,x,y,z,w,h,rise,back,frame=S2,d=1.2):
    """arched field in a wall, softly lit colour in it"""
    P=parch(w,h,rise); p.slab(P,-.1,.12,'Stone',back,at=(x,y,z),bevel=0,grid=True); p.band(P,-.12,.55,0,d,'Trim',frame,0,at=(x,y,z),grid=False)
def rose(p,x,y,z,r,cols,n=8):
    """round window"""
    p.lathe([(r*1.0,-.3),(r*1.28,-.3),(r*1.28,.5),(r*1.12,.8),(r*1.0,.5)],'Trim',S2,28,at=(x,y,z),T=Rx(90)); p.lathe([(0,.1),(r*1.02,.1)],'Glow',cols[0],28,at=(x,y,z),T=Rx(90),closed=False,cap=(0,0)); emblem(p,r*.92,(x,y,z+.12),col=cols[1],depth=.16,ring=False)
    for i in range(n): T=Rz(360*i/n+22.5); p.slab([(-.12,r*.3),(.12,r*.3),(.12,r),(-.12,r)],.1,.45,'Trim',S1,T=T,at=(x,y,z),bevel=0,grid=False)
def gable(p,x,y,z,w,h,col,line,d=1.6):
    P=[(-w/2,0),(w/2,0),(0,h)]; p.slab(P,-d/2,d/2,'Stone',col,at=(x,y,z),bevel=0); p.band([(-w/2-.6,-.2),(0,h+.7),(w/2+.6,-.2)],-.45,.45,-d/2-.4,d/2+.4,'Trim',S2,0,at=(x,y,z),grid=False)
    if line: p.band([(-w/2+1.2,.7),(0,h-1.3),(w/2-1.2,.7)],-.13,.13,d/2,d/2+.25,'Glow',line,0,at=(x,y,z),grid=False)
def title(p,t,size,y,z,col=VW,x=0,T=np.eye(3)): p.text(t,size,.5,'Sign',col,(x,y,z),T,bevel=0,space=1.12)
def tier(p,z,h,w,d,edge,col=S1):
    """low stage for a row of stands: z = middle"""
    if h<=0: return
    p.box(0,0,z,w,h,d,'Stone',col,.12); p.box(0,h-.3,z+d/2+.02,w-.6,.14,.12,'Glow',edge,0,grid=False); p.block(0,0,z,w,h,d)
    if h>.9: p.box(0,0,z+d/2+.75,w,h/2,1.5,'Stone',col,.1); p.block(0,0,z+d/2+.75,w,h/2,1.5)
def front3(p,W,z,wc,hc,rc,ws,hs,rs,top,cols,wall=S0,pw=2.6):
    """facade with three arches: middle wide and high. returns x of the four piers"""
    xo=W/2; xi=wc/2+pw/2; d=2.4
    ca=parch(wc,hc,rc); spandrel(p,ca,top,z-d/2,z+d/2,'Stone',wall); p.band(ca,-.1,.75,z+d/2-.2,z+d/2+.5,'Trim',S2,0,grid=False); p.band(ca,-.42,-.2,z+d/2-.9,z+d/2+.1,'Glow',cols[1],0,grid=False)
    for s in(-1,1):
        x=s*(xi+pw/2+ws/2); sa=parch(ws,hs,rs,x=x); spandrel(p,sa,top-6,z-d/2,z+d/2,'Stone',wall); p.band(sa,-.1,.55,z+d/2-.2,z+d/2+.4,'Trim',S2,0,grid=False); p.band(sa,-.36,-.18,z+d/2-.9,z+d/2+.1,'Glow',cols[0],0,grid=False)
        p.box(x,top-6,z,ws+1,1,d+1,'Trim',S2,.12)
        for k in range(3): p.box(x+(k-1)*ws*.32,top-5,z,ws*.17,1.9,d*.8,'Stone',wall,.1)
        p.slab(parch(1.3,2.2,1.4),0,.25,'Glow',cols[0],at=(x,top-9.7,z+d/2),bevel=0,grid=False)
    p.box(0,top,z,wc+pw,1.1,d+1.1,'Trim',S2,.14)
    return xi,xi+pw+ws
def crest(p,z,xi,xo,h1,h2,cols,sp=(11,8),w=2.6): # piers with spires
    for s in(-1,1): pier(p,s*xi,z,w,h1,sp=sp[0],glow=cols[1]); pier(p,s*xo,z,w*.92,h2,sp=sp[1],glow=cols[0])

# ARMORY: blue, three rows of rifles, suits of armour in the wall -----------------------------------------------------------------
def suit(p,x,y,z,s,col,zone='Glow'):
    """suit of armour made of light"""
    b=lambda a,q,d,w,h,l,bv=.1,T=None:p.box(x+a*s,y+q*s,z+d*s,w*s,h*s,l*s,zone,col,bv*s,T,grid=False)
    for q in(-1,1): b(q*.42,0,0,.55,.28,.9); b(q*.42,.28,-.1,.46,1.5,.5); b(q*1.12,1.75,0,.42,1.35,.45,T=Rz(q*6)); p.lathe([(0,0),(.55,0),(.42,.4),(0,.55)],zone,col,7,at=(x+q*1.05*s,y+2.95*s,z),T=np.eye(3)*s,closed=False,cap=(0,0))
    p.loft([[A(x+u*s,y+v*s,z+w*s) for u,w in((-a,-c),(a,-c),(a,c),(-a,c))] for v,a,c in((1.7,.55,.32),(2.2,.6,.36),(3.1,.95,.45),(3.4,.6,.3))],zone,col,0,grid=False)
    p.lathe([(0,0),(.34,0),(.4,.35),(.33,.72),(0,.95)],zone,col,8,at=(x,y+3.45*s,z),T=np.eye(3)*s,closed=False,cap=(0,0)); b(0,3.7,.34,.5,.1,.14,0)
def relic(p,k,x,y,z,r):
    a,b='#5f9dff','#d3e6ff'; at=(x,y,z)
    if k in(0,4): torus(p,r*1.15,r*.05,at,mulT(Rz(20),Ry(62)),'Glow',b,30,4); torus(p,r*1.1,r*.05,at,mulT(Rz(-24),Rx(72)),'Glow',a,30,4); p.crystal(r*.34,r*.75,[b,a,'#3f86ff'],at=at,n=6,low=1,belly=.1)
    if k in(1,3): p.crystal(r*.5,r*1.35,[b,a,'#3f86ff'],at=at,n=6,low=1,belly=.35); torus(p,r*1.0,r*.045,at,Rx(84 if k==1 else 74),'Glow',b,30,4)
    if k==2: hoop(p,r*1.2,r*.05,.3,at,col=b); hoop(p,r*.8,r*.035,.3,at,col=a); p.gem(star4(r*1.45,.13,.42),(0,0),.7,np.eye(3),at,[b,a,'#8fbcff','#3f86ff'],split=False)
def armory():
    p=Part(); W,zb,zf=58,-25,11; c=C2['blue']; B='#3f86ff'
    shellhall(p,W,zb,zf,25,(-17,-5)); roof(p,W,zb+.5,zf-1,25,39,S1,line=c[0])
    xi,xo=front3(p,W,zf,25,13.5,13,10.6,11,8,30,c); crest(p,zf,xi,xo,35,27,c,(13,9)); gable(p,0,31,zf,21,13,S0,c[0]); rose(p,0,35.6,zf+.9,2.7,c)
    for s in(-1,1): banner(p,s*xi,22,zf+2.5,3.4,9.5,'#1d3f9e',('#7ea6ff',c[1]))
    tier(p,-6.6,1.1,55,10.2,c[0]); tier(p,-18,2.2,55,12.6,c[0])
    for i in range(5): # niches with armour of light
        x=(i-2)*11; niche(p,x,4.6,zb+1,8.2,9,6.4,'#1b3f96'); relic(p,i,x,10.6,zb+2.6,2.5); p.box(x,4.2,zb+2.6,6.4,1.1,3,'Trim',S1,.12); p.box(x,5.05,zb+4.12,5.6,.16,.12,'Glow',c[0],0,grid=False)
        p.box(x,17.6,zb+2.4,2.4,.4,1.2,'Glow',c[1],0,grid=False)
    for s in(-1,1):
        for z in(-18,-6): lancet(p,s*(W/2-1.0),9,z,3.6,7,4.6,'#2f6df0',T=Ry(-90*s))
        for z in(-12,0): shaft(p,s*(W/2-2.2),z,.8,24)
        p.box(s*22,24.4,-7,1,.5,26,'Glow',c[0],0,grid=False)
    title(p,'ARMORY',3.0,28.2,zf+1.75,c[1])
    return p,[((x,14,-20),B,1.3,17) for x in(-22,-11,0,11,22)]+[((x,20,0),B,.9,24) for x in(-14,14)]+[((0,16,18),'#6fa4ff',.5,24)]

# BULLET LAB: bronze, tanks with glowing liquid, armillary sphere on the roof ------------------------------------------------------------
BZ,BZ2,BZ3='#8a5a34','#b9803f','#4d3527'
def tank2(p,x,z,r,h,y=0,ribs=6,cr=5):
    b=lambda pr,zn,c,n=20,**k:p.lathe(pr,zn,c,n,at=(x,y,z),closed=False,cap=(0,0),**k)
    b([(0,0),(r*1.42,0),(r*1.42,.9),(r*1.26,1.3),(r*1.26,2.4),(r*1.06,3.2),(0,3.2)],'Gold',BZ); b([(r*1.27,1.55),(r*1.31,1.55),(r*1.31,2.0),(r*1.27,2.0)],'Glow','#ffb54a')
    b([(0,h-3),(r*1.06,h-3),(r*1.28,h-2.2),(r*1.28,h-1),(r*.95,h+.3),(r*.55,h+1.3),(0,h+1.6)],'Gold',BZ); b([(r*.72,3.1),(r*.82,h*.4),(r*.72,h-3)],'Glow','#ff9a2a',14) if 0 else None
    p.lathe([(r*.8,3.15),(r*.84,h*.5),(r*.8,h-2.95)],'Liquid','#ff9a2a',14,at=(x,y,z),closed=False,cap=(0,0),tint=lambda P,C:C*(.72+.5*np.clip((P[:,:,1:2]-y-3)/(h-6),0,1)))
    p.lathe([(r*.93,3.1),(r*.97,h*.5),(r*.93,h-2.9)],'Glass','#ffb45a',20,at=(x,y,z),closed=False,cap=(0,0))
    for i in range(ribs): a=2*math.pi*(i+.5)/ribs; p.box(x+math.sin(a)*r*1.05,y+3,z+math.cos(a)*r*1.05,.42,h-6,.42,'Gold',BZ2,.06,Ry(math.degrees(a)),grid=False)
    for q in(.36,.66): p.lathe([(r*1.0,-.22),(r*1.12,-.22),(r*1.12,.22),(r*1.0,.22)],'Gold',BZ2,20,at=(x,y+h*q,z))
    g=np.random.default_rng(int(abs(x)*7+r*10)) # floating crystals and a spiral of light
    for i in range(cr): a=i*2.3; q=r*.45*g.uniform(.4,1); p.crystal(r*.12*g.uniform(.8,1.5),r*.2*g.uniform(.8,1.5),['#ffd27a','#ff9a2a','#ffe9b8'],T=Rz(g.uniform(-30,30)),at=(x+q*math.cos(a),y+4.2+(h-8.5)*(i+.5)/cr,z+q*math.sin(a)),n=5,zone='Gem')
    tubeline(p,[(x+r*.5*math.cos(t),y+3.4+(h-6.8)*t/15.7,z+r*.5*math.sin(t)) for t in np.linspace(0,15.7,34)],r*.055,'Glow','#ffd68a',4,0); p.block(x,y,z,r*2.3,h,r*2.3)
def armillary(p,x,y,z,r,col='#d99a4a',glow='#ffcf7a'):
    p.lathe([(0,0),(r*.42,0),(r*.34,r*.12),(r*.1,r*.22),(r*.08,r*.55),(0,r*.55)],'Gold',col,12,at=(x,y,z),closed=False,cap=(0,0)); c=(x,y+r*1.45,z)
    for T,q in((np.eye(3),1),(Ry(90),.985),(Rx(90)@Ry(0),1.02),(mulT(Rz(23),Rx(90)),.86),(mulT(Ry(45),Rx(20)),.78)): torus(p,r*q,r*.035,c,T,'Gold',col,30,5)
    p.lathe([(r*.27*math.sin(t),-r*.27*math.cos(t)) for t in np.linspace(0,math.pi,7)],'Gem',glow,10,at=c,closed=False,cap=(0,0)); T=Rz(23); p.box(*(A(*c)-T@A(0,r*1.12,0)*0),.01,.01,.01,'Gold',col,0) if 0 else tubeline(p,[A(*c)-T@A(0,r*1.15,0),A(*c)+T@A(0,r*1.15,0)],r*.03,'Gold',col,5,0)
def lab():
    p=Part(); W,zb,zf=58,-25,9; c=C2['orange']
    # round drum in the middle, lower wings
    p.box(0,0,zb,W,20,1.8,'Stone',S1,.1); p.block(0,0,zb,W,24,1.8)
    for s in(-1,1): p.box(s*W/2,0,-8,1.8,20,zf-zb,'Stone',S1,.1); p.block(s*W/2,0,-8,1.8,20,zf-zb); p.box(s*W/2,20,-8,2.6,.8,zf-zb+.6,'Gold',BZ,.12)
    n=28; an=[math.radians(a) for a in np.linspace(-90,90,n//2+1)] # half drum with arches of light
    for s in(-1,1): p.box(s*22.4,20,-8,13.2,1.2,33,'Stone',S1,.1); p.box(s*22.4,21.2,-8,11.6,.8,31,'Gold',BZ,.12)
    R=15.2; zc=-6.5
    p.lathe([(R-1.2,19.6),(R+.9,19.6),(R+.9,21),(R+.3,21.4),(R+.3,27.2),(R+1.3,27.7),(R+1.3,29.2),(R+.2,29.8),(R-1.2,29.8)],'Stone',S0,32,at=(0,0,zc),grid=False); p.lathe([(R+.85,20.1),(R+1.05,20.1),(R+1.05,20.7),(R+.85,20.7)],'Glow',c[0],32,at=(0,0,zc)); p.lathe([(R+1.2,27.9),(R+1.55,27.9),(R+1.55,28.9),(R+1.2,28.9)],'Gold',BZ2,32,at=(0,0,zc))
    for i in range(12):
        a=2*math.pi*(i+.5)/12
        if math.cos(a)>-.4: p.slab(parch(2.6,2.6,1.8),0,.25,'Glow','#ffb14a',T=Ry(math.degrees(a)),at=((R+.28)*math.sin(a),22.2,zc+(R+.28)*math.cos(a)),bevel=0,grid=False)
        p.box((R+.6)*math.sin(2*math.pi*i/12),21.2,zc+(R+.6)*math.cos(2*math.pi*i/12),1.1,6.4,1.1,'Gold',BZ,.1,Ry(360*i/12))
    p.lathe([(R+.2,29.7),(R*.93,33),(R*.76,36),(R*.5,38.4),(R*.2,39.6),(0,39.8)],'Gold',BZ3,28,at=(0,0,zc),closed=False,cap=(0,0)); 
    for i in range(14): a=2*math.pi*i/14; tubeline(p,[((R*q+.15)*math.sin(a),y+.1,zc+(R*q+.15)*math.cos(a)) for q,y in((1.0,29.8),(.93,33),(.76,36),(.5,38.4),(.2,39.6))],.26,'Gold',BZ2,4,0)
    armillary(p,0,39.6,zc,6.4)
    for s in(-1,1): # wings: front arches and pipes
        pier(p,s*13.4,zf,2.6,20,sp=0,glow=c[1]); pier(p,s*29,zf,2.4,21,sp=8,glow=c[0]); x=s*21.2; ar=parch(13,9.6,7,x=x); spandrel(p,ar,20,zf-1.1,zf+1.1,'Stone',S0); p.band(ar,-.1,.6,zf+.9,zf+1.5,'Gold',BZ,0,grid=False); p.band(ar,-.36,-.18,zf,zf+1.2,'Glow',c[0],0,grid=False)
        tank2(p,s*22,-19,4.0,17.5,2.2); tubeline(p,[(s*22,21,-19),(s*22,25,-18),(s*18.6,26.5,-14),(s*16,26.5,-10)],.8,'Gold',BZ2,8,4); tubeline(p,[(s*28.4,3,9.6),(s*31.2,5,8),(s*31.2,17,6),(s*28,22,2)],.55,'Gold',BZ,7,4)
        for k in range(2): p.box(s*(W/2-1.05),5+k*7,-14+k*8,.4,1.4,5,'Glow','#ff9a2a',0,grid=False)
    ar=parch(24.2,7.2,12.3); spandrel(p,ar,21.4,zf-1.2,zf+1.2,'Stone',S0); p.band(ar,-.1,.8,zf+1,zf+1.7,'Gold',BZ2,0,grid=False); p.band(ar,-.42,-.2,zf,zf+1.3,'Glow',c[1],0,grid=False); p.box(0,21.2,zf,29,1.2,3.6,'Gold',BZ,.14)
    tank2(p,0,-17.5,5.6,18.6,2.2,8,8)
    tier(p,-5.6,1.1,55,9.6,c[0]); tier(p,-17.4,2.2,55,13.8,c[0])
    title(p,'BULLET LAB',2.7,24.6,zf+2.0+0,c[1]) if 0 else None; p.box(0,22.4,zf+1.6,27,4.4,1.2,'Trim',S1,.3); title(p,'BULLET LAB',2.6,24.7,zf+2.25,c[1]); [p.box(q*11,21.8,zf+1,1.2,5.6,2.2,'Gold',BZ,.12) for q in(-1.27,1.27)]
    return p,[((0,12,-9),'#ff8f1f',1.5,20),((-22,11,-12),'#ff8f1f',1.2,17),((22,11,-12),'#ff8f1f',1.2,17),((0,24,16),'#ffb14a',.6,22),((-22,14,14),'#ff9a2a',.6,16),((22,14,14),'#ff9a2a',.6,16)]

# SKIN STUDIO: violet cathedral, a street of figures in front of dark mirrors ----------------------------------------------------------------
STUDIO=[(s*(19.6-i*2.9),9.5-i*8.2,-s*(38-i*5)) for i in range(4) for s in(-1,1)] # x, z, turn
def studio():
    p=Part(); W,zb,zf=56,-25,14; c=C2['violet']
    shellhall(p,W,zb,zf-2,27,(-16,-4,8)); roof(p,W,zb+.5,zf-3,27,45,S1,4,line=None)
    for s in(-1,1):
        x=s*21.6; sa=parch(9,12,8,x=x); spandrel(p,sa,26,zf-3.2,zf-1,'Stone',S0); p.band(sa,-.1,.55,zf-1.2,zf-.6,'Trim',S2,0,grid=False); p.box(x,26,zf-2,10,1,3.4,'Trim',S2,.12); pier(p,s*15.6,zf-1,3,40,sp=15,glow=c[1]); pier(p,s*27.6,zf-2,2.5,29,sp=10,glow=c[0])
        gable(p,x,27,zf-2,8.6,7,S0,c[0]); p.slab(parch(1.6,2.6,1.8),0,.3,'Glow',c[0],at=(x,21.4,zf-1),bevel=0,grid=False)
        # curtains of the great arch
        Q=[]
        for y,wd in((33,7.6),(26,7.2),(18,5.0),(12.5,2.6),(6,3.1),(1.6,3.9)): Q.append([A(s*(13.9-wd*t),y-(1.5*t if y>30 else 0),zf-1.4+.42*math.sin(t*15)+(.5 if t>0 else 0)) for t in np.linspace(0,1,8)]+[A(s*(13.9-wd*t),y-(1.5*t if y>30 else 0),zf-1.9+.42*math.sin(t*15)) for t in np.linspace(1,0,8)])
        p.loft(Q,'Cloth','#6b35b8',0,grid=False,ang=60); torus(p,1.5,.28,(s*12.4,12.5,zf-1.5),Rx(90),'Gold','#b79cf0',12,4)
    ca=parch(28.2,18,18); spandrel(p,ca,41,zf-2.4,zf+.2,'Stone',S0); p.band(ca,-.1,.9,zf,zf+.8,'Trim',S2,0,grid=False); p.band(ca,-.46,-.2,zf-.6,zf+.4,'Glow',c[1],0,grid=False); p.box(0,41,zf-1,33,1.2,4,'Trim',S2,.14); gable(p,0,42.2,zf-1,25,17,S0,c[0]); rose(p,0,47.6,zf,3.2,c); spire(p,0,59.4,zf-1,1.8,11,S1,4)
    # the way in the middle: mirrors behind every figure
    for x,z,t in STUDIO:
        T=Ry(t); s=1 if x>0 else -1; b=lambda q:tuple(T@A(*q)+A(x,0,z)); y0=1.2
        P=[(-3.2,0),(3.2,0),(3.2,13.2 if s<0 else 15.6),(-3.2,15.6 if s<0 else 13.2)]; at=b((0,.6,-3.6)); p.slab(P,-.5,.3,'Trim','#2b2440',T=T,at=at,bevel=.08); p.slab(off(P,-.55),.3,.42,'Mirror','#5b3f96',T=T,at=at,bevel=0,grid=False); p.band(P,-.12,.2,.2,.55,'Glow',c[0],0,closed=True,T=T,at=at,grid=False)
        q=b((0,0,-3.7)); p.block(q[0],0,q[2],6.6,15,1.4,T)
        q=b((0,0,0)); p.box(q[0],0,q[2],6.6,.75,6.4,'Stone',S1,.16,T); p.box(q[0],.75,q[2],5.6,.75,5.4,'Trim',S1,.14,T); p.block(q[0],0,q[2],6.2,1.4,6.0,T)
        P=[(-2.85,-2.75),(2.85,-2.75),(2.85,2.75),(-2.85,2.75)]; p.band(P,-.09,.09,-.12,.12,'Glow',c[1],0,closed=True,T=T@Rx(-90),at=(q[0],1.25,q[2]),grid=False)
    # the end of the street: a gate of light for the figure made of light
    niche(p,0,0,zb+1,15,17,12.5,'#5a2fb0',d=2); hoop(p,5.6,.16,.2,(0,16,zb+1.3),col=c[1]); emblem(p,3.6,(0,24.4,zb+1.35),col=c[1]); p.lathe([(0,0),(6.6,0),(6.6,.8),(5.6,.8),(5.6,1.7),(0,1.7)],'Stone',S1,20,at=(0,0,zb+6),closed=False,cap=(0,0),bevel=.1); torus(p,5.7,.1,(0,1.62,zb+6),Rx(90),'Glow',c[1],28,4); p.block(0,0,zb+6,10,1.7,10)
    for s in(-1,1):
        for z in(-17,-5,6): lancet(p,s*(W/2-1),12,z,3.4,8,5,'#7a3ff0',T=Ry(-90*s))
        crystals(p,s*10.4,0,zb+4.4,1.7,['#ff5fc0','#ffb0e6','#c23fa0'],3+s,6)
    title(p,'SKIN STUDIO',3.0,38.6,zf+.45,c[1])
    return p,[((0,14,-14),'#a45cff',1.5,24),((0,24,0),'#a45cff',1.0,26),((-20,9,6),'#b98aff',.8,14),((20,9,6),'#b98aff',.8,14),((0,20,24),'#b98aff',.6,28)]

# PRACTICE RANGE: five red gates ------------------------------------------------------------------------------------------------------------
def symbol(p,k,x,y,z,r,col='#ffd0d6'):
    at=(x,y,z); 
    if k==0: hoop(p,r,r*.05,.2,at,col=col); hoop(p,r*.45,r*.05,.2,at,col=col); [p.slab([(-.09,r*.6),(.09,r*.6),(.09,r*1.35),(-.09,r*1.35)],0,.2,'Glow',col,T=Rz(90*i),at=at,bevel=0,grid=False) for i in range(4)]
    if k==1: [hoop(p,r*q,r*.05,.2,at,col=col) for q in(1.1,.72,.36)]
    if k==2: emblem(p,r*1.5,at,col=col,ring=False)
    if k==3: p.band([(r*1.2*math.cos(a),r*1.2*math.sin(a)-r*.15) for a in(math.pi/2,math.pi*7/6,math.pi*11/6)],-.09,.09,0,.2,'Glow',col,0,closed=True,at=at,grid=False); hoop(p,r*.4,r*.05,.2,(x,y-.15*r,z),col=col)
    if k==4: p.band([(-r,-r),(r,-r),(r,r),(-r,r)],-.09,.09,0,.2,'Glow',col,0,closed=True,at=at,grid=False); p.band([(-r*.4,-r*.4),(r*.4,-r*.4),(r*.4,r*.4),(-r*.4,r*.4)],-.09,.09,0,.2,'Glow',col,0,closed=True,at=at,grid=False); [p.slab([(-.08,r*.7),(.08,r*.7),(.08,r*1.4),(-.08,r*1.4)],0,.2,'Glow',col,T=Rz(90*i),at=at,bevel=0,grid=False) for i in range(4)]
BAY=10.26
def rng_():
    p=Part(); c=C2['red']; z=3.0
    for i in range(5):
        x=(i-2)*BAY; k=2-abs(i-2); h=9+k*1.2; r=5.4+k*.5; w=7.4; ar=parch(w,h,r,x=x); top=h+r+3.4+k*1.4
        spandrel(p,ar,top,z-1.3,z+1.3,'Stone',S0,x-BAY/2+1.2,x+BAY/2-1.2); p.band(ar,-.1,.6,z+1,z+1.7,'Trim',S2,0,grid=False); p.band(ar,-.44,-.14,z+.4,z+1.5,'Glow',c[0],0,grid=False); p.band(ar,.7,.95,z+1.2,z+1.5,'Glow','#ff6a7c',0,grid=False)
        gable(p,x,top,z,BAY-1.4,5+k*1.6,S0,c[0]); p.slab([(0,-1.2),(.55,0),(0,1.2),(-.55,0)],0,.5,'Glow',c[1],at=(x,top-1.6,z+1.3),bevel=0) if k<2 else None; symbol(p,i,x,8.4+k*.3,z+.1,1.55)
        p.slab(ar,-.1,.1,'Glass','#ff3a55',at=(0,0,z-.6),bevel=0,grid=False); p.box(x,0,z-.6,w,1.0,1.4,'Stone',S1,.1)
    for i in range(6):
        x=(i-2.5)*BAY; k=2-abs(i-2.5)+.5; pier(p,x,z,2.6,20+k*3,3.4,sp=8+k*1.4,glow=c[0])
    for s in(-1,1): # broken walls at both ends
        for a,h,w in((33,17,5),(38.4,11,4.6)): p.loft([[A(s*a+u,y,z+v) for u,v in((-w/2,-1.3),(w/2,-1.3),(w/2,1.3),(-w/2,1.3))] if q==0 else [A(s*a-w/2,h*(1.2 if s>0 else .8),z-1.3),A(s*a+w/2,h*(.8 if s>0 else 1.2),z-1.3),A(s*a+w/2,h*(.8 if s>0 else 1.2),z+1.3),A(s*a-w/2,h*(1.2 if s>0 else .8),z+1.3)] for q,y in((0,0),(1,0))],'Stone',S1,.1); p.block(s*a,0,z,w,h,2.6)
        p.box(s*33,3,z+1.35,.3,9,.2,'Glow',c[0],0,grid=False); crystals(p,s*29.5,0,8.4,2.4,['#ff4a62','#ffb0ba','#c21f3a'],11+s,8); crystals(p,s*36,0,7.6,1.6,['#ff4a62','#ffb0ba','#c21f3a'],15+s,6); p.block(s*29.5,0,8.4,3.4,3.6,3.4)
    # booths behind the gates
    p.box(0,0,-14.6,52,2.6,1.1,'Stone',S1,.14); p.box(0,2.6,-14.6,53,.5,1.9,'Trim',S2,.12); p.box(0,2.2,-14.0,51,.16,.12,'Glow',c[0],0,grid=False); p.block(0,0,-14.6,52,3.1,1.6)
    for i in range(6): x=(i-2.5)*BAY; p.slab([(-13.4,0),(1.8,0),(1.8,8),(-3,8),(-13.4,4.2)],-.35,.35,'Stone',S1,T=Ry(-90),at=(x,0,0),bevel=.1); p.block(x,0,-5.8,.8,8,15)
    p.block(0,0,z-.6,5*BAY,30,1.4)
    p.box(0,20.2,z+2.6,19.4,3.4,.8,'Trim',S1,.2); p.band([(-9.2,20.6),(9.2,20.6),(9.2,23.2),(-9.2,23.2)],-.08,.08,z+3,z+3.12,'Glow',c[0],0,closed=True,grid=False); title(p,'PRACTICE RANGE',1.6,21.95,z+3.0,c[1])
    return p,[(((i-2)*BAY,7,9),'#ff2f4a',1.0,14) for i in range(5)]+[(((i-2)*BAY,7,-6),'#ff2f4a',1.0,13) for i in range(5)]

# HALL OF FAME: gold, apse with an angel ------------------------------------------------------------------------------------------------------
def pedestal(p,x,z,h,col,line,w=8.2,y=0):
    P=[(w/2*a,w/2*b) for a,b in((-1,-.62),(-.62,-1),(.62,-1),(1,-.62),(1,.62),(.62,1),(-.62,1),(-1,.62))]; at=(x,y,z)
    p.loft([[A(u,v,w_) for u,w_ in off(P,d)] for d,v in((.5,0),(.5,.6),(0,.9),(0,h-.9),(.35,h-.6),(.35,h))],'Gold',col,.1,at=at,grid=False); p.loft([[A(u,v,w_) for u,w_ in off(P,d)] for d,v in((.38,h-.42),(.46,h-.42),(.46,h-.22),(.38,h-.22))],'Glow',line,0,closed=True,at=at,grid=False)
    q=(x,y+h*.52,z+w/2)
    for s in(-1,1): # laurel
        for i in range(6): a=math.radians(-68+i*25); r=h*.17+.45; p.slab([(0,-.42),(.2,0),(0,.42),(-.2,0)],0,.12,'Glow',line,T=Rz(s*(-math.degrees(a)*1+20)),at=(q[0]+s*r*math.cos(a),q[1]+r*math.sin(a),q[2]),bevel=0,grid=False)
    p.block(x,y,z,w,h,w)
def fame():
    p=Part(); c=C2['gold']; W,zb,zf=60,-26,9; L='#7a7090'
    # half round apse of tall columns
    R=20; zc=-7
    for i in range(13):
        a=math.radians(-96+i*16); x,z=R*math.sin(a),zc-R*math.cos(a)*.95
        shaft(p,x,z,1.1,28,1.6,L); p.block(x,0,z,2.6,30,2.6)
        if i<12:
            b=math.radians(-96+(i+.5)*16); x2,z2=(R+1.2)*math.sin(b),zc-(R+1.2)*math.cos(b)*.95; T=Ry(-math.degrees(b)); w=6.0
            p.box(x2,0,z2,w,30,.9,'Stone','#4b4468',.0,T); p.block(x2,0,z2,w,30,1.0,T); q=T@A(0,0,.55)+A(x2,0,z2); lancet(p,q[0],7,q[2],2.3,13,3.2,'#e8a03c',L,False,T); spandrel(p,parch(w-.6,24,5),31,.4,1.6,'Stone',L,T=T,at=(x2,0,z2))
    def arcring(pr,zn,cc): p.loft([[A(u*math.sin(t),v,zc-u*math.cos(t)) for u,v in pr] for t in np.radians(np.linspace(-112,112,23))],zn,cc,0,grid=False)
    arcring([(R-1.6,30.6),(R+2.4,30.6),(R+2.4,32.6),(R+1.8,33.2),(R-1.6,33.2)],'Stone',S0); arcring([(R+2.3,31.2),(R+2.6,31.2),(R+2.6,32),(R+2.3,32)],'Gold','#c79a4a'); arcring([(R-1.75,31.4),(R-1.55,31.4),(R-1.55,32),(R-1.75,32)],'Glow',c[0])
    for i in range(16):
        a=2*math.pi*(i+.5)/16
        if math.cos(a)>.4: continue
        p.box((R+.4)*math.sin(a),33.2,zc+(R+.4)*math.cos(a),1.2,3.4,1.2,'Stone',S0,.1,Ry(math.degrees(a)))
        if i%2: spire(p,(R+.4)*math.sin(a),36.6,zc+(R+.4)*math.cos(a),.75,5.5,S2,4,c[1])
    # great front arch and wings
    for s in(-1,1):
        pier(p,s*16.4,zf+1,3.2,37,sp=14,glow=c[1],col=S0); pier(p,s*29,zf-1,2.5,24,sp=9,glow=c[0]); x=s*23; sa=parch(8.6,10.5,7,x=x); spandrel(p,sa,22,zf-2,zf,'Stone',S0); p.band(sa,-.1,.55,zf-.3,zf+.3,'Trim',S2,0,grid=False); p.band(sa,-.36,-.18,zf-1,zf+.1,'Glow',c[0],0,grid=False); p.box(x,22,zf-1,11,1,3.4,'Trim',S2,.12); gable(p,x,23,zf-1,8.4,6.4,S0,c[0]); banner(p,s*16.4,24,zf+2.95,3.4,10,'#3a2a55',('#e0b25a',c[1]))
        p.box(s*29,0,-6,1.6,19,16,'Stone',S1,.1); p.block(s*29,0,-6,1.6,19,16)
    ca=parch(29.6,16,16.6); spandrel(p,ca,37,zf-.4,zf+2,'Stone',S0); p.band(ca,-.1,.9,zf+1.8,zf+2.6,'Gold','#b98d45',0,grid=False); p.band(ca,-.46,-.2,zf+.9,zf+2.2,'Glow',c[1],0,grid=False); p.box(0,37,zf+.8,35,1.2,4,'Trim',S2,.14); gable(p,0,38.2,zf+.8,23,14,S0,c[0]); emblem(p,3.3,(0,43.4,zf+1.65),col=c[1])
    # steps, pedestals (bronze left, silver right, gold middle), base of the angel
    P=lambda r:[(r*math.sin(a),r*.82*math.cos(a)) for a in np.linspace(0,2*math.pi,24,endpoint=False)]
    for i,(r,h) in enumerate(((21,.6),(19.4,1.2),(17.8,1.8))): p.loft([[A(u,v,w) for u,w in P(r)] for v in(h-.6,h)],'Stone',S1,.08,at=(0,0,-4),grid=True); p.loft([[A(u,v,w) for u,w in off(P(r),d)] for d,v in((-.02,h-.32),(.1,h-.32),(.1,h-.18),(-.02,h-.18))],'Glow',c[0],0,closed=True,at=(0,0,-4),grid=False)
    p.block(0,0,-4,30,1.8,24); p.block(0,0,-4,38,1.0,14)
    pedestal(p,0,2.2,6.4,'#d9a53a',c[1],8.2,1.8); pedestal(p,-10.6,1,3.6,'#a8683c','#ffbf8f',7,1.8); pedestal(p,10.6,1,4.8,'#aab0c4','#f3f6ff',7,1.8)
    pedestal(p,0,-14.5,7.6,'#8f6f3a',c[1],9,1.8)
    for s in(-1,1): # frames of the two boards
        T=Ry(-28*s); at=(s*23.4,1.0,-1.6); P=[(-7.9,0),(7.9,0),(7.9,12.6),(5.4,14.4),(-5.4,14.4),(-7.9,12.6)]; p.slab(P,-.7,0,'Trim','#2a2438',T=T,at=at,bevel=.12); p.band(P,-.5,.3,-.5,.35,'Gold','#c79a4a',0,closed=True,T=T,at=at,grid=False); p.band(off(P,-.6),-.1,.1,.0,.3,'Glow',c[0],0,closed=True,T=T,at=at,grid=False); p.block(at[0],0,at[2],16,15.4,1.6,T)
        q=T@A(0,14.6,-.2)+A(*at); p.crystal(.6,1.3,[c[1],c[0]],at=tuple(q),n=4,zone='Glow')
    title(p,'HALL OF FAME',2.7,34.7,zf+2.2,c[1])
    return p,[((0,24,-8),'#ffb93a',1.4,30),((0,9,10),'#ffc65a',.8,20),((-23,9,5),'#ffb93a',.7,15),((23,9,5),'#ffb93a',.7,15),((0,26,18),'#ffd48a',.5,26)]

# GIFTS AND QUESTS: round library ---------------------------------------------------------------------------------------------------------------
def shelf(p,x,z,w,n,T,g,h=4.6,y=0,d=2.4,frame='#4a3a63',back=True):
    """bookcase, n rows. x,z = middle"""
    at=lambda a,b,q:tuple(T@A(a,b,q)+A(x,y,z)); H_=n*h+1.2
    if back: p.box(*at(0,0,-d/2+.15),w,H_,.3,'Wood','#2b2140',0,T)
    for s in(-1,1): p.box(*at(s*(w/2-.3),0,0),.6,H_,d,'Wood',frame,.08,T)
    for i in range(n+1): p.box(*at(0,i*h+.1,0),w-1,.45,d,'Wood',frame,.05,T); 
    for i in range(n): books(p,*at(-w/2+.8,i*h+.55,-.1),w-1.6,h-.9,g,T,d*.62)
    p.box(*at(0,H_,0),w+.7,.7,d+.7,'Trim',S2,.12,T); p.block(*at(0,0,0),w,H_,d,T)
def daily():
    p=Part(); c=C2['pink']; g=np.random.default_rng(4); R=22; zc=-7; WG='#ffd9a0'
    for i in range(9): # round wall: bookcases between columns, open to the front
        a=math.radians(-112+i*28); x,z=R*math.sin(a),zc-R*math.cos(a); T=Ry(-math.degrees(a)); shaft(p,(R-.6)*math.sin(a+.244),zc-(R-.6)*math.cos(a+.244),.95,27,0,S0) if i<8 else None
        p.block((R-.6)*math.sin(a+.244),0,zc-(R-.6)*math.cos(a+.244),2,27,2)
        if 1<=i<=7: shelf(p,x,z,8.6,4,T,g)
        if not 1<=i<=7: continue
        q=T@A(0,0,-1.6)+A(x,0,z); p.box(q[0],0,q[2],11.2,28,1.2,'Stone',S1,0,T); p.block(q[0],0,q[2],11.2,28,1.2,T); q=T@A(0,20.4,-.9)+A(x,0,z); lancet(p,q[0],q[1],q[2],4.2,2.6,3,'#b45cff',S2,False,T); 
        q=T@A(0,0,-.7)+A(x,0,z); spandrel(p,parch(9.4,21,5),28,-.5,.9,'Stone',S0,T=T,at=(q[0],0,q[2]))
    pr=[(R-2.2,27.6),(R+1.4,27.6),(R+1.4,29.2),(R+.8,29.8),(R-2.2,29.8)]; p.lathe(pr,'Stone',S0,36,at=(0,0,zc),grid=False); p.lathe([(R+1.3,28),(R+1.65,28),(R+1.65,28.9),(R+1.3,28.9)],'Gold','#a37cc8',36,at=(0,0,zc)); p.lathe([(R-2.35,28.2),(R-2.15,28.2),(R-2.15,28.8),(R-2.35,28.8)],'Glow',c[1],36,at=(0,0,zc))
    # great bronze ring over it on four arms
    p.lathe([(14,35.2),(17.4,35.2),(17.8,35.8),(17.8,37),(17.2,37.8),(14,37.8),(13.5,37),(13.5,35.8)],'Gold','#8a5a3a',36,at=(0,0,zc)); p.lathe([(13.4,36.2),(13.6,36.2),(13.6,36.8),(13.4,36.8)],'Glow','#ffd9a0',36,at=(0,0,zc)); p.lathe([(17.7,36.2),(17.95,36.2),(17.95,36.8),(17.7,36.8)],'Glow','#ffd9a0',36,at=(0,0,zc))
    for i in range(8): a=2*math.pi*(i+.5)/8; tubeline(p,[((R-.6)*math.sin(a),29.6,zc+(R-.6)*math.cos(a)),((R-1.6)*math.sin(a),33,zc+(R-1.6)*math.cos(a)),(17.4*math.sin(a),36.4,zc+17.4*math.cos(a))],.45,'Gold','#8a5a3a',6,3)
    # spiral gallery of books at the left: ramps round a column
    cx,cz=-20.5,3.5; n=30; 
    for k in range(n): # wedge pieces of the ramp
        a0=math.radians(150-k*21); a1=math.radians(150-(k+1)*21); y=1+k*.78; r0,r1=2.6,6.4
        P=[(cx+r*math.sin(a),cz+r*math.cos(a)) for r,a in((r0,a0),(r1,a0),(r1,a1),(r0,a1))]; p.loft([[A(u,v,w) for u,w in P] for v in(y,y+.55)],'Trim','#5a4a7a',0,grid=False)
        am=(a0+a1)/2; T=Ry(math.degrees(am)); 
        if k%2==0 and k<26: q=(cx+4.4*math.sin(am),y+.55,cz+4.4*math.cos(am)); books(p,*(T@A(-1.6,0,-.2)+A(*q)),3.2,2.4,g,T,1.1)
        p.box(cx+6.3*math.sin(am),y+.5,cz+6.3*math.cos(am),2.4,.9,.18,'Gold','#c0a0e8',0,T,grid=False); 
    p.lathe([(0,0),(3.2,0),(3.2,1),(2.5,1.4),(2.5,25),(3,25.6),(0,25.6)],'Stone',S1,10,at=(cx,0,cz),closed=False,cap=(0,0)); spire(p,cx,25.6,cz,2.4,8,S1,8,c[1],turn=0); p.block(cx,0,cz,11,26,11)
    # round stage with the book of quests
    for r,h in((8.6,.6),(7.4,1.2),(6.2,1.8)): p.lathe([(0,h-.6),(r,h-.6),(r,h),(0,h)],'Stone',S1,12,at=(0,0,-10),closed=False,cap=(0,0),bevel=.1); p.lathe([(r-.02,h-.3),(r+.1,h-.3),(r+.1,h-.16),(r-.02,h-.16)],'Glow',c[0],12,at=(0,0,-10))
    p.block(0,0,-10,13,1.2,13); p.block(0,0,-10,9,1.8,9)
    # frame of the quest board at the right
    T=Ry(-24); at=(16.6,.6,4.5); P=[(-8.6,0),(8.6,0),(8.6,15.6),(7.2,16.4),(6.6,17.8),(3,17.8),(2,19.2),(-2,19.2),(-3,17.8),(-6.6,17.8),(-7.2,16.4),(-8.6,15.6)]
    p.slab(P,-.8,0,'Trim','#241a38',T=T,at=at,bevel=.12); p.band(P,-.45,.35,-.6,.4,'Trim','#6a5590',0,closed=True,T=T,at=at,grid=False); p.band(off(P,-.55),-.1,.1,0,.35,'Glow',c[0],0,closed=True,T=T,at=at,grid=False); q=T@A(0,17.6,.05)+A(*at); emblem(p,1.1,tuple(q),T,col=c[1],ring=False); p.block(at[0],0,at[2],17.4,19,1.6,T)
    for s in(-1,1): q=T@A(s*8.9,-.6,.2)+A(*at); p.box(*q,2,2.2,2.6,'Stone',S1,.16,T)
    # stacks of books, crystals, lanterns
    for x,z,n_ in((-10.5,6.5,5),(-7.6,8.2,3),(7,9,4)):
        for k in range(n_): p.box(x+g.uniform(-.2,.2),k*.62,z,2.6,.56,1.9,'Wood',('#5b3a7d','#7a2f55','#2f3f7a','#6d5230')[k%4],.06,Ry(g.uniform(-25,25)))
        p.block(x,0,z,2.4,n_*.62,1.8)
    crystals(p,-12,0,-2,1.5,['#e07aff','#ffd6ff','#a43fe0'],5,6); crystals(p,25.4,0,9.2,1.9,['#e07aff','#ffd6ff','#a43fe0'],6,7)
    for s in(-1,1): pier(p,s*27.4,5.4,2.4,24,sp=9,glow=c[0])
    p.box(0,29.8,zc+R-.4,24,4.2,1.4,'Trim',S1,.3); title(p,'GIFTS AND QUESTS',1.9,31.9,zc+R+.35,c[1])
    return p,[((0,12,-10),'#c45cff',1.5,24),((0,24,-7),'#c98aff',.8,24),((-20,16,12),'#ffb878',.8,16),((17,10,12),'#d95cff',.9,15)]+[((11*math.sin(a),13,zc-11*math.cos(a)),'#ffb060',1.5,16) for a in(-1.35,-.75,0,.75,1.35)]

# COIN BANK: vault door with a golden star ----------------------------------------------------------------------------------------------------------
def goldbars(p,x,y,z,n=3,s=1.):
    for k in range(n):
        for i in range(n-k):
            for j in range(2): cx=x+(i-(n-k-1)/2)*1.25*s; cz=z+(j-.5)*2.3*s; a,b=.55*s,1.05*s; p.loft([[A(cx+u*q,y+k*.72*s+v,cz+w*q) for u,w in((-a,-b),(a,-b),(a,b),(-a,b))] for q,v in((1,0),(.82,.66*s))],'Gold','#f0b13c',.04*s,grid=False)
def bank():
    p=Part(); c=C2['green']; z0=-6; cy=15.6; D='#3d4456'; G='#33524c'
    # heavy body with a round arch
    ar=rarch(33,cy-.0,20); P=[(-27,0),(-16.5,0)]+ar[1:-1]+[(16.5,0),(27,0),(27,27),(21,34),(12,38.4),(-12,38.4),(-21,34),(-27,27)]
    p.slab(P,-19,z0,'Stone',S0,bevel=0); p.band([(-27,0),(-27,27),(-21,34),(-12,38.4),(12,38.4),(21,34),(27,27),(27,0)],-.6,.6,-18.6,z0+.6,'Trim',S2,0,grid=False); p.box(0,0,-20,54,32,2,'Stone',S1,.1)
    for r,w,zz,zo,cc in((17.2,.5,z0+.3,'Trim',S2),(18.8,.22,z0+.1,'Glow',c[0]),(20.6,.7,z0+.7,'Trim',G)): p.band([(r*math.cos(t),cy+r*math.sin(t)) for t in np.linspace(math.radians(-12),math.radians(192),30)][::-1],-w,w,z0-1,zz,zo,cc,0,grid=False)
    p.block(0,0,-14,54,38,12); 
    # the door: octagon frame, ring, golden star
    Q=lambda r,n=8,o=22.5:[(r*math.cos(math.radians(360*i/n+o)),r*math.sin(math.radians(360*i/n+o))) for i in range(n)]
    p.lathe([(0,0),(16.6,0),(16.6,1.2),(15.6,1.8),(14.6,1.2),(14.6,.6),(0,.6)],'Trim',D,40,at=(0,cy,z0-3),T=Rx(90),closed=False,cap=(0,0)); 
    for i in range(16): a=2*math.pi*(i+.5)/16; p.lathe([(0,0),(.55,0),(.42,.5),(0,.6)],'Gold','#b79a5a',8,at=(15.6*math.cos(a),cy+15.6*math.sin(a),z0-1.3),T=Rx(90),closed=False,cap=(0,0))
    for i in range(8): # locking bolts and green light between them
        T=Rz(45*i); p.slab([(-1.0,10.4),(1.0,10.4),(1.3,14.4),(-1.3,14.4)],0,1.5,'Trim','#59627a',T=T,at=(0,cy,z0-2.4),bevel=.12); T=Rz(45*i+22.5); p.slab([(-2.1,12.6),(2.1,12.6),(2.3,13.3),(-2.3,13.3)],0,.5,'Glow',c[0],T=T,at=(0,cy,z0-2.4),bevel=0,grid=False)
    p.slab(Q(10.6),0,2.4,'Gold','#b8954f',at=(0,cy,z0-2.4),bevel=.3); p.band(Q(9.6),-.35,.35,2.2,2.9,'Gold','#d9b566',0,closed=True,at=(0,cy,z0-2.4),grid=False); p.slab(Q(8.6),2.3,2.6,'Gold','#94783f',at=(0,cy,z0-2.4),bevel=0)
    st=star4(8.4,.2,.5); p.gem(st,(0,0),1.5,np.eye(3),(0,cy,z0+.2),['#fff0b0','#f0bf55','#fff8d8','#dba23a'],zone='Gold',split=False)
    for s in(-1,1): # chevrons of green light, banners, crystals, bars
        for k in range(3): p.band([(s*(20.5+k*2.1),5+k*1.5),(s*(20.5+k*2.1),16+k),(s*(17.9+k*2.1),20.4+k*1.6)],-.24,.24,z0,z0+.45,'Glow',c[0] if k!=1 else c[1],0,grid=False)
        pier(p,s*28.4,z0+2,3,30,sp=11,glow=c[0]); banner(p,s*24.2,27.4,z0+1.5,4.2,11.5,'#134a36',('#d9b566',c[1]))
        x=s*20.6; p.box(x,0,2.4,9.6,1.0,5.6,'Stone',S1,.16); p.box(x,1,2.4,8.6,1.6,4.8,'Trim',S1,.16); p.box(x,2.0,4.85,7.8,.16,.12,'Glow',c[0],0,grid=False); p.block(x,0,2.4,9.4,2.6,5.4); goldbars(p,x-s*1.3,2.6,2.4,4 if s<0 else 3); goldbars(p,x+s*2.7,2.6,2.6,2,.8); p.block(x,2.6,2.4,7,2.4,4)
        x=s*27.4; p.lathe([(0,0),(2.3,0),(2.3,.7),(1.7,1.1),(1.7,4.2),(2.1,4.7),(0,4.7)],'Stone',S1,8,at=(x,0,5.4),closed=False,cap=(0,0)); p.crystal(1.15,2.9,['#4affb0','#c8ffe6','#1fae72'],at=(x,8,5.4),n=6,low=.8,belly=.35); p.block(x,0,5.4,4,9.6,4)
        spire(p,s*14,38,z0-6,1.7,10,S1,4,c[1]); gable(p,s*21.4,33,z0-1.2,0.1,.1,S0,None) if 0 else None
    p.gem(star4(1.7,.2,.5),(0,0),.8,np.eye(3),(0,38.4,z0+.7),['#c8ffe6','#4affb0'],zone='Glow',split=False); spire(p,0,38.4,z0-7,2.4,16,S1,4,c[1])
    for i,(w,h) in enumerate(((23,.55),(20,1.1))): p.box(0,0,z0+2.6-i*1.2,w,h,5.2-i*2.4,'Stone',S1,.1); p.box(0,h-.26,z0+2.6-i*1.2+(5.2-i*2.4)/2+.02,w-.6,.14,.12,'Glow',c[0],0,grid=False); p.block(0,0,z0+2.6-i*1.2,w,h,5.2-i*2.4)
    p.slab([(-10,-1.6),(10,-1.6),(11.4,0),(10,1.6),(-10,1.6),(-11.4,0)],0,.8,'Trim',S1,at=(0,35.6,z0+.2),bevel=.2); title(p,'COIN BANK',2.1,35.6,z0+1.25,c[1])
    return p,[((0,16,4),'#2fe08a',1.1,24),((-21,12,4),'#2fe08a',.9,16),((21,12,4),'#2fe08a',.9,16),((0,30,4),'#6affb8',.6,20),((-21,6,8),'#ffc65a',.5,10),((21,6,8),'#ffc65a',.5,10)]
ALL=dict(Armory=armory,Lab=lab,Studio=studio,Range=rng_,Ranks=fame,Daily=daily,Bank=bank)
def more(n,p,D):
    if n=='Bank': # the gold stays gold
        q=finish(p); 
        if 'Gold' in q: V,N,F,C=q['Gold']; D['Gold']=(V,N,F,np.clip(C*1.12,0,1))
        pickle.dump((D,p.B),open('/root/ax/out/Bank.pkl','wb'))
if __name__=='__main__':
    for n in sys.argv[1:] or ALL: p,l=ALL[n](); D=save(n,p,l); more(n,p,D)
