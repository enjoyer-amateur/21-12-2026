"""Pieces that stand in THE ARCHIVE many times, the start platform, the plazas, islands, sky."""
from ax import *
import layout as Y
def rail(): # 10 wide, x along, +Z outside
    p=Part(); B=lambda x,y,z,w,h,d,zn='Stone',c=S0,b=0:p.box(x,y,z,w,h,d,zn,c,b,grid=False)
    B(0,-.5,-.9,10,1.0,1.6,'Trim',S1); B(0,2.75,-.9,10,.42,1.15,'Trim',S2); B(-5,.4,-.9,1.1,2.95,1.5); B(-5,3.35,-.9,1.4,.3,1.75,'Trim',S2); p.loft([[A(-5+u,3.65,-.9+v) for u,v in((-.5,-.65),(.5,-.65),(.5,.65),(-.5,.65))],[A(-5,4.3,-.9)]*4],'Trim',S2,0,cap=(0,0),grid=False) if 0 else None
    for x in(-2.9,0,2.9): P=parch(2.5,1.0,1.15,2); p.band(P,-.14,.14,-1.05,-.75,'Stone',S2,0,at=(x,.5,0),grid=False)
    return p
def post(): # tall post with light in it
    p=Part(); p.box(0,-.6,0,3.4,1.5,3.4,'Trim',S1,.14); p.box(0,.9,0,2.6,5.0,2.6,'Stone',S0,.16); p.box(0,5.9,0,3.3,.6,3.3,'Trim',S2,.12); p.loft([[A(u*q,v,w*q) for u,w in((-1.35,-1.35),(1.35,-1.35),(1.35,1.35),(-1.35,1.35))] for q,v in((1,6.5),(.25,7.5))],'Trim',S1,0,grid=False)
    for t in(0,90,180,270): T=Ry(t); q=T@A(0,0,1.35); p.box(q[0],1.6,q[2],.95,3.6,.14,'Glow','#e9d8ff',0,T,grid=False); p.band([(-.62,-.2),(.62,-.2),(.62,3.8),(-.62,3.8)],-.1,.1,1.25,1.56,'Trim',S2,0,closed=True,T=T,at=(0,1.6,0),grid=False)
    p.block(0,0,0,3.0,6.4,3.0); return p
def lamp(): # gothic lantern on a pillar
    p=Part(); p.box(0,0,0,2.3,.8,2.3,'Trim',S1,.12); p.box(0,.8,0,1.5,.6,1.5,'Trim',S2,.1); p.box(0,1.4,0,1.0,4.4,1.0,'Stone',S1,.12); p.box(0,5.8,0,1.9,.45,1.9,'Trim',S2,.1)
    p.box(0,6.35,0,.95,1.75,.95,'Glow','#efe0ff',0,grid=False); 
    for s in(-1,1):
        for t in(-1,1): p.box(s*.72,6.2,t*.72,.2,2.1,.2,'Trim',S1,0,grid=False)
    p.box(0,8.3,0,2.0,.3,2.0,'Trim',S2,.06); p.loft([[A(u*q,v,w*q) for u,w in((-1,-1),(1,-1),(1,1),(-1,1))] for q,v in((1,8.6),(.45,9.7),(.08,11))],'Trim',S1,0,grid=False); p.crystal(.2,.6,[VW,VI],at=(0,11.3,0),n=4,zone='Glow'); p.block(0,0,0,1.8,9,1.8); return p
def arcade(): # wall under the edge: 10 wide, 34 deep, +Z outside
    p=Part(); b=lambda x,y,z,w,h,d,c=S1:p.box(x,y,z,w,h,d,'Stone',c,0,grid=False)
    for y,h in((-34,12),(-22,20.4)): b(-5,y,-.6,2.2,h,2.2,S0)
    b(-5,-3,-.4,2.7,1.2,2.8,S2); b(-5,-14,-.4,2.6,.8,2.7,S2); b(0,-1.7,-.6,10,1.3,2.2,S2)
    a=parch(7.8,20,6.2,4,y=-34); spandrel(p,a,-1.6,-1.5,.0,'Stone',S0,grid=False); p.band(a,-.1,.5,-.1,.35,'Stone',S2,0,grid=False)
    p.slab([(-3.95,-34),(3.95,-34),(3.95,-9),(0,-6.5),(-3.95,-9)],-2.2,-2.0,'Stone','#4f4a60',bevel=0,grid=True) # pale mist behind the arch
    return p
def tintarcade(D): # darker to the top, violet haze below
    for z,(V,N,F,C) in D.items():
        q=np.clip((-V[:,1]-8)/26,0,1)[:,None]; D[z]=(V,N,F,np.clip(C*(1-.35*q)+q**1.5*H('#6a647e')*.5,0,1))
    return D
def plinth():
    p=Part()
    for r,h0,h1 in((4.3,0,.5),(3.7,.5,1.05)): p.lathe([(0,h0),(r,h0),(r,h1),(0,h1)],'Trim' if h0 else 'Stone',S1 if h0 else S0,8,at=(0,0,0),a0=math.pi/8,closed=False,cap=(0,0),bevel=.1)
    p.block(0,0,0,7,1.05,7); return p
def plinthglow(): 
    p=Part(); p.lathe([(3.72,.62),(3.84,.62),(3.84,.86),(3.72,.86)],'Glow','#ffffff',8,a0=math.pi/8); p.lathe([(3.0,1.06),(3.3,1.06),(3.3,1.12),(3.0,1.12)],'Glow','#ffffff',8,a0=math.pi/8); return p
def capsule(): # glass column for one aura. floor of the stand at 2.0
    p=Part(); hx=lambda pr,zn,c,**k:p.lathe(pr,zn,c,6,closed=False,cap=(0,0),a0=math.pi/6,**k)
    hx([(0,0),(4.3,0),(4.3,.7),(0,.7)],'Stone',S1,bevel=.12); hx([(0,.7),(3.7,.7),(3.7,1.7),(0,1.7)],'Trim',S0,bevel=.12); hx([(0,1.7),(3.9,1.7),(3.9,2.0),(0,2.0)],'Trim',S2)
    hx([(0,12.4),(3.9,12.4),(3.9,12.9),(0,12.9)],'Trim',S2); hx([(0,12.9),(3.5,12.9),(3.0,14),(0,14)],'Trim',S1,bevel=.1); hx([(0,12.25),(3.0,12.25),(3.0,12.42),(0,12.42)],'Glow','#ffffff')
    for i in range(6):
        a=math.pi/6+i*math.pi/3; p.box(3.62*math.sin(a),2,3.62*math.cos(a),.34,10.4,.34,'Trim',S2,0,Ry(math.degrees(a)),grid=False); T=Ry(i*60); q=T@A(0,1.05,3.2); p.box(q[0],q[1],q[2],2.6,.18,.14,'Glow','#ffffff',0,T,grid=False)
        if i!=0: p.slab([(-1.7,2.05),(1.7,2.05),(1.7,12.3),(-1.7,12.3)],3.06,3.14,'Glass','#cdb8ff',T=T,bevel=0,grid=False)
    p.block(0,0,0,7,13,7); return p
def monolith(): # floating crystal in the middle of the auras
    p=Part()
    for r,h in((11.4,.6),(9.6,1.2),(7.8,1.8)): p.lathe([(0,h-.6),(r,h-.6),(r,h),(0,h)],'Stone',S1,12,closed=False,cap=(0,0),bevel=.1); p.lathe([(r-.02,h-.32),(r+.1,h-.32),(r+.1,h-.16),(r-.02,h-.16)],'Glow',VI,12)
    g=np.random.default_rng(5)
    for i in range(9): a=i*.7; r=4.6+g.uniform(-.6,.8); p.crystal(.9*g.uniform(.6,1.2),2.6*g.uniform(.5,1.2),['#3a2a5c','#5a3f8f','#241a3d'],T=Ry(math.degrees(a))@Rx(24),at=(r*math.sin(a),1.8,r*math.cos(a)),n=5,low=.2,zone='Trim')
    p.block(0,0,0,16,1.8,16); p.block(0,1.8,0,9.6,3,9.6); return p
HC=['#5b2fb8','#8a52f0','#2c1660','#b58cff','#46239a','#7040d8']
def heart(r=5.2,h=15.5,low=1.15): # big crystal, dark violet with bright edges
    p=Part(); p.crystal(r,h,HC,n=8,low=low,belly=1.6,zone='Gem')
    R=[A(r*math.sin(2*math.pi*i/8),1.6,r*.8*math.cos(2*math.pi*i/8)) for i in range(8)]
    for i in range(8): # edges of light
        q=R[i]; w=q*A(1,-1,1)
        for a,b in((q,A(0,h,0)),(w,A(0,-h*low,0)),(q,w)): tubeline(p,[a*1.004,b*1.004],.085,'Glow','#e6d2ff',3,0)
    p.crystal(r*.28,h*.42,['#ffffff','#e6d2ff'],at=(0,-h*.12,0),n=6,low=1,zone='Glow') if 0 else None
    return p
def orbit(r=11.0): p=Part(); torus(p,r,.17,(0,0,0),Rx(90),'Glow','#d9b8ff',56,4,0,300,True); torus(p,r*.9,.1,(0,0,0),mulT(Rz(9),Rx(90)),'Glow','#a566ff',50,4,150,460,True); p.crystal(.42,.9,[VW,VI],at=(r,0,0),n=4,zone='Glow'); return p
def pad(): # start platform: top at 1.6, half side 27, corners cut
    p=Part(); P=lambda h,c:[(-h,-h+c),(-h+c,-h),(h-c,-h),(h,-h+c),(h,h-c),(h-c,h),(-h+c,h),(-h,h-c)]
    def slab(h,c,y0,y1,zn,cc,bv=.14): p.loft([[A(x,y,z) for x,z in P(h,c)] for y in(y0,y1)],zn,cc,bv,grid=True)
    slab(31.4,14,0,.55,'Stone',S1); slab(29.2,13,.55,1.08,'Trim',S0); slab(27,12,1.08,1.6,'Stone','#3b3650')
    def ringline(h,c,y,w,col): 
        a,b=P(h,c),P(h-w,c-w*.4); p.loft([[A(x,y,z) for x,z in a],[A(x,y+.02,z) for x,z in b]],'Glow',col,0,cap=(0,0),grid=False)
    p.slab([(x,z) for x,z in P(26.2,11.6)],0,.05,'Trim','#4a4464',T=Rx(-90),at=(0,1.66,0),bevel=0,grid=False) if 0 else None
    # tiles
    for i in range(-3,4):
        for j in range(-3,4):
            x,z=i*7.2,j*7.2
            if abs(i)==3 and abs(j)==3: continue
            q=[(x-3.5,z-3.5),(x+3.5,z-3.5),(x+3.5,z+3.5),(x-3.5,z+3.5)]
            if abs(i)+abs(j)==5: s,t=np.sign(i),np.sign(j); q=[(x+a*3.5,z+b*3.5) for a,b in((-s,-t),(s if abs(i)<3 or 1 else 0,-t),(s,-t*.2),(-s*.2 if 1 else 0,t),(-s,t))]; q=[(np.clip(a,-25.4,25.4),np.clip(b,-25.4,25.4)) for a,b in q]
            k=.92+((i*7+j*13)%5)*.045; p.loft([[A(a,1.55,b) for a,b in q],[A(a,1.70,b) for a,b in q]],'Floor',H('#4d4768')*k,0,grid=False)
    T=Rx(-90); at=(0,1.8,0)
    p.slab(star4(9.4,.12,.45),0,.06,'Glow','#efe4ff',T=T,at=at,bevel=0,grid=False); hoop(p,6.4,.12,.05,at,T,col='#b98aff',n=40); hoop(p,10.8,.18,.05,at,T,col='#efe4ff',n=56); hoop(p,11.7,.07,.05,at,T,col='#a566ff',n=56)
    for i in range(4):
        R=Ry(90*i); f=lambda a,b:R@A(a,0,b); 
        for s in(-1,1): p.loft([[f(s*3,-13)+A(0,y,0),f(s*3,-24.6)+A(0,y,0),f(s*3.16,-24.6)+A(0,y,0),f(s*3.16,-13)+A(0,y,0)] for y in(1.75,1.84)],'Glow','#b98aff',0,grid=False)
        q=f(18.6,-18.6)*A(.86,0,.86); emblem(p,2.0,(q[0],1.8,q[2]),T,col='#c9a4ff',depth=.05)
    p.loft([[A(x,y,z) for x,z in off(P(29.2,13),d)] for d,y in((-.02,.74),(.1,.74),(.1,.92),(-.02,.92))],'Glow','#8f4dff',0,closed=True,grid=False)
    for h,c,y0,y1 in((31.4,14,0,.55),(29.2,13,0,1.08),(27,12,0,1.6)): p.block(0,y0,0,2*h,y1,2*(h-c)); p.block(0,y0,0,2*(h-c),y1,2*h); p.block(0,y0,0,2*h-c,y1,2*h-c)
    return p
def edge(): # line of light round the platform, changes its colour
    p=Part(); P=[(-27,-15),(-15,-27),(15,-27),(27,-15),(27,15),(15,27),(-15,27),(-27,15)]; p.loft([[A(x,y,z) for x,z in off(P,d)] for d,y in((-.9,1.61),(-.9,1.86),(.06,1.86),(.06,1.3))],'Glow','#ffffff',0,closed=False,cap=(0,0),grid=False); return p
def claw(): # leaning tower: front (+Z) looks to the platform, it leans that way
    p=Part(); D1,D2='#38324e','#4c4568'
    p.box(0,0,0,11.5,1.2,11.5,'Stone',S1,.2); p.box(0,1.2,0,10,1.4,10,'Trim',D2,.2); p.loft([[A(u*w,y,v*w) for u,v in((-1,-1),(1,-1),(1,1),(-1,1))] for y,w in((2.6,4.4),(4.2,3.7))],'Stone',S1,.12); p.block(0,0,0,11,2.6,11)
    # sections of the claw: height, lean, half width, half depth
    S=[(3.4,-1.0,4.1,3.6),(12,.0,3.8,3.3),(22,2.2,3.3,2.9),(31,4.9,2.7,2.4),(38,7.6,2.0,1.9)]; sec=lambda y,l,w,d:[A(-w*.62,y,l-d),A(w*.62,y,l-d),A(w,y,l-d*.3),A(w,y,l+d*.35),A(w*.5,y,l+d),A(-w*.5,y,l+d),A(-w,y,l+d*.35),A(-w,y,l-d*.3)]
    R=[sec(*q) for q in S]; tip=[q+A(0,(q[2]-8.2)*2.6+4.2,1.2) for q in R[-1]]; R.append(tip); p.loft(R,'Trim',D1,.16,seg=1,ang=20)
    # recessed seams of light on the front and both sides
    f=lambda t:np.array([np.interp(t,[0,.25,.52,.78,1],[q[i] for q in S]) for i in range(4)])
    for s in(-1,1):
        a=[]; 
        for t in np.linspace(.04,.93,9): y,l,w,d=f(t); a.append((A(s*w*1.01,y,l-d*.16),A(s*w*1.01,y,l+d*.2),A(s*(w*1.01+.12),y,l+d*.2),A(s*(w*1.01+.12),y,l-d*.16)))
        p.loft(a,'Strip','#ffffff',0,grid=False)
        for off_,k in((.0,0),(1.7,1)): # veins that wind up
            Q=[]
            for t in np.linspace(.02,.86,12): y,l,w,d=f(t); ph=t*7+off_+s*.4; Q.append((s*(w*.98+.16*1),y,l+d*.8*math.sin(ph)*.55) if 1 else 0)
            tubeline(p,Q,.17,'Trim','#8a7fb0',4,2,taper=lambda q:1-.55*q)
    a=[]
    for t in np.linspace(.05,.6,7): y,l,w,d=f(t); a.append((A(-w*.13,y,l+d*1.0),A(w*.13,y,l+d*1.0),A(w*.13,y,l+d*1.0+.12),A(-w*.13,y,l+d*1.0+.12)))
    p.loft(a,'Strip','#ffffff',0,grid=False); y,l,w,d=f(.72); emblem(p,1.7,(0,y,l+d*1.0+.05),Rx(-16)@np.eye(3) if 0 else Rx(16),col='#efe4ff',depth=.2,ring=True)
    for q0,q1,sw in((3.4,20,7.0),(20,38,6)): # stairs of colliders
        for k in range(4): y=q0+(q1-q0)*k/4; t=(y+(q1-q0)/8-3.4)/34.6; _,l,w,d=f(t); p.block(0,y,l,2*w,(q1-q0)/4,2*d)
    return p
def screen():
    p=Part(); W,Hh=19.6,11.6; P=[(-W/2+1,-Hh/2),(W/2-1,-Hh/2),(W/2,-Hh/2+1),(W/2,Hh/2-1),(W/2-1,Hh/2),(-W/2+1,Hh/2),(-W/2,Hh/2-1),(-W/2,-Hh/2+1)]
    p.slab(P,-.75,-.12,'Trim','#1d1930',bevel=.1); p.band(P,-.42,.42,-.9,.16,'Trim','#4c4568',0,closed=True,grid=False); p.band(P,-.55,-.3,.1,.26,'Glow','#ffffff',0,closed=True,grid=False)
    for s in(-1,1): p.slab([(0,-1.8),(1.6,0),(0,1.8),(-.4,0)],-.5,.0,'Trim','#4c4568',at=(s*W/2+(.3 if s>0 else -1.2+.0),0,0),bevel=0,grid=False) if s>0 else p.slab([(0,-1.8),(.4,0),(0,1.8),(-1.6,0)],-.5,.0,'Trim','#4c4568',at=(-W/2-.3,0,0),bevel=0,grid=False)
    p.crystal(.6,1.5,[VW,VI],at=(0,-Hh/2-1.5,-.2),n=4,zone='Glow'); return p
def railb(): # a piece of the balustrade that is broken in the middle
    p=Part(); B=lambda x,y,z,w,h,d,zn='Stone',c=S0,T=None:p.box(x,y,z,w,h,d,zn,c,0,T,grid=False)
    B(0,-.5,-.9,10,1.0,1.6,'Trim',S1); B(-5,.4,-.9,1.1,2.95,1.5); B(-5,3.35,-.9,1.4,.3,1.75,'Trim',S2)
    g=np.random.default_rng(3)
    for a,b,h0,h1 in((-4.5,-1.7,2.75,2.75),(2.9,5,2.6,2.75)): p.loft([[A(x,y,-.9+z) for y,z in((h,-.57),(h,.57),(h+.42,.57),(h+.42,-.57))] for x,h in((a,h0),(b+(.4 if a<0 else 0),h1-(.18 if a<0 else 0)))],'Trim',S2,0,grid=False)
    P=parch(2.5,1.0,1.15,2); p.band(P,-.14,.14,-1.05,-.75,'Stone',S2,0,at=(-2.9,.5,0),grid=False); B(1.25,.5,-.9,.5,1.1,.5); B(-1.2,.5,-.9,.45,.8,.5); B(2.9,.5,-.9,.7,2.15,.7)
    B(.9,.42,-1.5,3.4,.42,1.0,'Trim',S2,Ry(24)@Rz(9)); 
    for i in range(5): B(g.uniform(-2,2.6),.45,-1.6-g.uniform(0,1.6),g.uniform(.5,1.1),g.uniform(.3,.6),g.uniform(.5,.9),'Stone',S0,Ry(g.uniform(0,90))@Rx(g.uniform(-15,15)))
    return p
def debris(k): # fallen blocks. 0 small, 1 wide, 2 with a piece of an arch, 3 the point of a tower
    p=Part()
    if k==0: stones(p,5,9,2.0,.8); p.block(0,0,0,2.4,1.3,2.4)
    if k==1: stones(p,11,17,3.6,1.05,flat=.42); p.block(0,0,0,4.4,1.9,4.4)
    if k==2:
        stones(p,17,10,3.0,.95); q=parch(7,1.5,6.0,6); q=q[2:9]; q=[(u-1.2,v-4.6) for u,v in q]; T=mulT(Ry(18),Rx(-84),Rz(35)); p.band(q,-.6,.6,-.55,.55,'Stone',S2,0,T=T,at=(.4,.75,.6),grid=False); p.block(0,0,0,5,1.9,4)
    if k==3:
        T=mulT(Ry(35),Rz(83)); R=[[T@A(q*math.sin(math.pi/4+math.pi/2*i),v,q*math.cos(math.pi/4+math.pi/2*i))+A(2.2,1.0,0) for i in range(4)] for q,v in((1.35,0),(.85,3.2),(.15,7.6))]; p.loft(R,'Stone',S1,0,grid=False,flat=True); stones(p,23,7,2.4,.8); p.block(0,0,0,5.5,1.8,3)
    return p
def ruin(k): # broken things that stand in the abyss round the lobby. top at about 0 to 30, they go down into the clouds
    p=Part(); g=np.random.default_rng(40+k)
    def leg(x,z,w,h): 
        p.box(x,-44,z,w,44+h,w,'Stone',S1,0,grid=True); p.box(x,h*.45,z,w*1.16,.9,w*1.16,'Trim',S0,0,grid=False); m=8; top=[h+g.uniform(-.2,2.6) for _ in range(m)]; P=lambda i,r:(lambda t:(r*max(-1,min(1,1.42*math.cos(t))),r*max(-1,min(1,1.42*math.sin(t)))))(2*math.pi*i/m+.01); p.loft([[A(x+P(i,w/2)[0],h-.2,z+P(i,w/2)[1]) for i in range(m)],[A(x+P(i,w/2)[0]*.94,top[i],z+P(i,w/2)[1]*.94) for i in range(m)]],'Stone',S0,0,grid=False,flat=True)
    if k==0: # half an arch
        leg(-7,0,4.4,16); ar=parch(12,15,11,8); q=ar[1:7]; p.band(q,-1.2,1.2,-1.6,1.6,'Stone',S0,0,grid=False); p.band(q,-1.35,-1.1,-.4,.4,'Trim',S2,0,grid=False); leg(7.4,0,4.0,5)
    if k==1: # a tower without its top
        leg(0,0,7.5,22); leg(5.6,3,3.2,12); leg(-5.2,-2,3.0,15); [p.slab(parch(1.5,3,2,3),0,.2,'Stone','#1b1926',at=(0,6+8*i,3.76),bevel=0,grid=False) for i in range(2)]
    if k==2: # three columns, one leans
        for x,h in((-6,13),(0,18)): p.lathe([(0,-44),(1.5,-44),(1.5,h),(0,h+.8)],'Stone',S0,8,at=(x,0,0),closed=False,cap=(0,0)); p.lathe([(1.5,h-1.6),(2.1,h-1),(2.1,h-.2),(1.4,h)],'Trim',S2,8,at=(x,0,0))
        T=Rz(-17); p.lathe([(0,-44),(1.5,-44),(1.5,11),(0,12)],'Stone',S1,8,at=(9,0,0),T=T,closed=False,cap=(0,0)); p.box(-3,18.6,0,9,1.8,3,'Stone',S0,0,Rz(3),grid=False)
    return p
def dead(seed): # bare tree, 1 high
    p=Part(); g=np.random.default_rng(seed); col=H('#a3968c')
    def twig(P,r0,r1,n):
        P=np.array(P); m=len(P); t=np.gradient(P,axis=0); t/=np.linalg.norm(t,axis=1,keepdims=True); R=[]
        for i,(q,d) in enumerate(zip(P,t)):
            e=np.cross(d,[.31,.17,.94]); e/=np.linalg.norm(e); f=np.cross(d,e); k=r0+(r1-r0)*i/(m-1); R.append([q+k*(math.cos(a)*e+math.sin(a)*f)*(1+.18*math.sin(a*2+i)) for a in np.arange(n)*2*math.pi/n])
        p.loft(R,'Wood',col,0,grid=False)
    def grow(a,d,l,r,k):
        n=4 if k>1 else 3; P=[a]; q=d.copy()
        for i in range(n): q=q+g.normal(size=3)*(.2 if k<4 else .11); q[1]+=.05; q/=np.linalg.norm(q); P.append(P[-1]+q*l/n)
        r1=r*(.62 if k>0 else .12); twig(P,r,r1,{4:8,3:6,2:5}.get(k,3))
        if k:
            for i in range(3 if k in(4,3) else 2):
                t=n-(0 if i==0 else g.integers(0,max(1,n-1))); side=g.normal(size=3); side-=side@q*q; side/=np.linalg.norm(side); w=.35 if i==0 else g.uniform(.75,1.15); e=q*math.cos(w)+side*math.sin(w); e[1]=e[1]*.8+.16; e/=np.linalg.norm(e); grow(P[t],e,l*g.uniform(.6,.82),r1*(.9 if i==0 else .68),k-1)
    grow(A(0,-.02,0),A(g.uniform(-.12,.12),1,g.uniform(-.12,.12)),.34,.036,4)
    for i in range(5): a=i*1.257+g.uniform(-.3,.3); c=A(math.sin(a),0,math.cos(a)); twig([A(0,.1,0)+c*.012,A(0,.035,0)+c*.05,A(0,-.012,0)+c*.105],.024,.005,4)
    P=np.concatenate([q[1].reshape(-1,3) for q in p.L]); h=P[:,1].max(); p.L=[(z,T/h,N,C) for z,T,N,C in p.L]; return p
def flag(k): # cloth in four pieces, each one hangs on the one above. 1 wide, 1 high together, top at 0
    p=Part(); g=np.random.default_rng(9); n=8; m=4; xs=np.linspace(-.5,.5,n+1); y0,y1=-k/m,-(k+1)/m; rows=np.linspace(y0,y1,3)
    fold=lambda x,y:.055*math.sin(x*9.5+1)*(.35-y*.8)+.02*math.sin(x*21)
    torn=[-.86-.14*(1-abs(x)*2)+g.uniform(-.075,.05) for x in xs]; side=lambda y:1-.05*abs(math.sin(y*17))*(.3-y)
    T=[];C=[]; base=H('#ffffff')
    pt=lambda x,y,i:A(x*side(y),max(y,torn[i]) if k==m-1 else y,fold(x,y))
    for a,b in zip(rows[:-1],rows[1:]):
        for i in range(n):
            q=[pt(xs[i],a,i),pt(xs[i+1],a,i+1),pt(xs[i+1],b,i+1),pt(xs[i],b,i)]; 
            if k>=2 and (i,round(a*8)) in((2,-5),(5,-6)): continue # holes
            for t in((0,2,1),(0,3,2)):
                u=np.array([q[j] for j in t]); 
                if np.linalg.norm(np.cross(u[1]-u[0],u[2]-u[0]))<1e-7: continue
                T+=[u,u[::-1]]
    T=np.array(T); N=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); N/=np.linalg.norm(N,axis=1,keepdims=True); c=np.clip(.8+T[:,:,1]*.34+T[:,:,2]*5.5,.2,1); p.L.append(('Cloth',T,np.repeat(N[:,None],3,1),np.repeat(c[:,:,None],3,2)*base))
    if k==1: # faded star
        q=np.array(star4(.3,.17,.45)); 
        for s in(1,-1): P=[A(x*.95,-.36+y*.42,fold(x*.95,-.36+y*.42)+.055*s) for x,y in q]; m_=A(0,-.36,fold(0,-.36)+.055*s); U=np.array([[m_,P[i],P[(i+1)%len(P)]][::s] for i in range(len(P))]); N=np.cross(U[:,1]-U[:,0],U[:,2]-U[:,0]); N/=np.linalg.norm(N,axis=1,keepdims=True); p.L.append(('Main',U,np.repeat(N[:,None],3,1),np.full(U.shape,.8)))
    return p
def chain(): # 10 long, hangs from 0, a broken lantern at its end
    p=Part()
    for i in range(12): T=Ry(90*(i%2)); p.band([(-.16,-.36),(.16,-.36),(.16,.36),(-.16,.36)],-.05,.05,-.05,.05,'Gold','#6f665f',0,closed=True,T=T,at=(0,-.4-i*.62,0),grid=False)
    p.loft([[A(u*q,-v,w*q) for u,w in((-1,-1),(1,-1),(1,1),(-1,1))] for q,v in((.1,7.6),(.75,8.3))],'Gold','#5d544f',0,grid=False); [p.box(s*.6,-10,t*.6,.13,1.75,.13,'Gold','#5d544f',0,grid=False) for s in(-1,1) for t in(-1,1)]; p.box(0,-10.2,0,1.5,.24,1.5,'Gold','#5d544f',0,grid=False); p.box(0,-9.8,0,.5,.85,.5,'Glow','#ffc98a',0,grid=False); return p
def stage(): # curved stand for the skins. middle of the plaza = 0, the figures stand on a circle of 22 behind it (-Z) and look to +Z
    p=Part(); ar=lambda r,a0=-64,a1=64,n=24:[(r*math.sin(t),-r*math.cos(t)) for t in np.radians(np.linspace(a0,a1,n+1))]
    for r0,h0,h1,cc in((15.6,0,.55,S0),(17.0,.55,1.1,S1),(18.4,1.1,1.65,S1)):
        q=ar(r0)+ar(27.5)[::-1]; p.loft([[A(x,y,z) for x,z in q] for y in(h0,h1)],'Stone',cc,.08,grid=True); e=ar(r0-.02); p.loft([[A(x*k,y,z*k) for x,z in e] for k,y in((1,h1-.3),(1-.006,h1-.3),(1-.006,h1-.14),(1,h1-.14))],'Glow','#efe4ff',0,closed=True,ring=False,grid=False)
    for i in range(5):
        a=(i-2)*25; T=Ry(-a); x,z=22*math.sin(math.radians(a)),-22*math.cos(math.radians(a)); b=lambda u,v,w:tuple(T@A(u,v,w)+A(x,0,z))
        p.box(*b(0,1.6,0),7.2,.9,6.6,'Trim',S1,.14,T); p.box(*b(0,2.5,0),6.6,.5,6.0,'Glow','#f4ecff',0,T,grid=False); p.box(*b(0,3.0,0),6.9,.22,6.3,'Trim','#cfc3ee',0,T,grid=False); p.box(*b(0,1.6,3.32),4.6,.16,.1,'Glow',VI,0,T,grid=False)
        p.block(*b(0,1.6,0),7,1.5,6.4,T)
        p.slab([(-4.3,0),(4.3,0),(4.3,13.6),(-4.3,13.6)],-.08,.08,'Glass','#cdb8ff',T=T,at=b(0,1.7,-4.0),bevel=0,grid=False)
    for i in range(6): # pillars and beam over it
        a=math.radians((i-2.5)*25); x,z=26.0*math.sin(a),-26.0*math.cos(a); p.box(x,1.6,z,1.0,13.4,1.0,'Trim',S2,.1,Ry(-math.degrees(a))); p.block(x,1.6,z,1.2,13,1.2); xx,zz=22.4*math.sin(a),-22.4*math.cos(a); p.crystal(.55,1.3,['#ffffff',VW],at=(xx,14.2,zz),n=4,zone='Glow'); emblem(p,1.5,(xx,15.9,zz+0),Ry(-math.degrees(a)),col='#ffffff',depth=.2,ring=False)
    def beam(r0,r1,y0,y1,zn,cc): p.loft([[A(r*math.sin(t),y,-r*math.cos(t)) for r,y in((r0,y0),(r1,y0),(r1,y1),(r0,y1))] for t in np.radians(np.linspace(-65,65,27))],zn,cc,0,grid=False)
    beam(21.4,27,15,15.7,'Trim','#b9b0d6'); beam(21.25,21.5,15.1,15.6,'Glow','#ffffff'); 
    p.block(0,0,-23.5,28,1.65,9)
    for s in(-1,1): T=Ry(-s*46); q=T@A(0,0,-21.6); p.block(q[0],0,q[2],19,1.65,11,T)
    return p
def pillar(): # stands in the clouds and carries a tree, top at 0
    p=Part(); pr=[(0,-40),(5.4,-40),(4.6,-30),(4.2,-14),(4.5,-7),(5.6,-4.4),(6.2,-2.2),(6.2,-.6),(5.6,-.2),(5.2,-.2),(5.0,-.7),(0,-.5)]; p.lathe(pr,'Stone',S0,10,closed=False,cap=(0,0)); p.lathe([(0,-.55),(5.1,-.75)][::-1],'Leaf','#4a3a63',10,closed=False,cap=(0,0)); 
    for i in range(5): a=i*1.257; p.box(4.5*math.sin(a),-26,4.5*math.cos(a),1.3,18,1.2,'Stone',S1,0,Ry(math.degrees(a)),grid=False)
    return p
def cypress(): # 1 high
    g=np.random.default_rng(3); p=Part(); n=9; R=[]
    prof=[(.012,0),(.012,.07),(.062,.1),(.092,.2),(.098,.34),(.09,.5),(.07,.66),(.045,.82),(.02,.94),(.002,1.0)]
    p.lathe([(0,0),(.014,0),(.012,.12),(0,.12)],'Wood','#3a2c3f',6,closed=False,cap=(0,0))
    for k in range(3): # three rough shells, turned
        R=[]
        for j,(r,y) in enumerate(prof[2:]):
            R.append([A(r*(1.0-.1*k)*(1+.34*(-1)**(i+j))*math.sin(2*math.pi*(i+k*.33)/n),y+(.02 if (i+j)%2 else -.012)+k*.01,r*(1-.1*k)*(1+.34*(-1)**(i+j))*math.cos(2*math.pi*(i+k*.33)/n)) for i in range(n)])
        p.loft(R,'Leaf','#2c4148' if k else '#3a5558',0,grid=False,ang=80,cap=(1,1))
    return p
def tower(seed): # for the skyline behind the houses. y=0 is the ground, it goes down into the clouds
    g=np.random.default_rng(seed); p=Part(); L=[(0,0,7.5,58)]+[(s*g.uniform(8,11),g.uniform(-3,3),g.uniform(3.4,5),g.uniform(30,46)) for s in(-1,1)]+[(g.uniform(-4,4),7,g.uniform(3,4),g.uniform(20,30))]
    for x,z,w,h in L:
        p.box(x,-40,z,w,h+40,w,'Stone',S1,0,grid=True); p.box(x,h*.62,z,w*1.12,1,w*1.12,'Trim',S0,0,grid=False); p.box(x,h,z,w*1.14,1.2,w*1.14,'Trim',S0,0,grid=False); spire(p,x,h+1.2,z,w*.6,w*2.4+4,S1,4,VW)
        for s in(-1,1):
            for t in(-1,1): spire(p,x+s*w*.5,h+1.2,z+t*w*.5,w*.11,w*.8,S0,4,fin=False)
        for k in range(int(h/9)):
            if g.random()<.75: p.slab(parch(w*.16,2.6,1.6,3),0,.2,*(('Glow','#8a6cc0' if g.random()<.7 else '#c99a62') if g.random()<.35 else ('Stone','#1b1926')),at=(x+(k%2-.5)*w*.36,4+k*8.6,z+w/2),bevel=0,grid=False)
    return p
def haze(D,y0,y1,k=.75,col='#6b657e'): # far things get paler to the bottom
    for z,(V,N,F,C) in D.items():
        if z=='Glow': continue
        q=np.clip((y1-V[:,1])/(y1-y0),0,1)[:,None]*k; D[z]=(V,N,F,C*(1-q)+H(col)*q)
    return D
def isle(): # floating island with a castle, 40 wide
    g=np.random.default_rng(8); p=Part(); n=18; R=[]
    for q,y in((.2,-1),(.62,.6),(.9,.4),(1.0,-1.4),(.86,-4.2),(.62,-9),(.4,-14),(.2,-20),(.05,-27)): R.append([A(20*q*g.uniform(.86,1.12)*math.sin(2*math.pi*i/n),y+g.uniform(-.8,.8)*(1 if y<-1 else .3),13*q*g.uniform(.86,1.12)*math.cos(2*math.pi*i/n)) for i in range(n)])
    p.loft(R,'Stone','#4e4768',0,flat=True,grid=False)
    for i in range(7): a=i*.9+.3; r=g.uniform(8,16); p.lathe([(0,-2),(g.uniform(1.4,2.6),-2),(g.uniform(.8,1.4),-g.uniform(8,12)),(0,-g.uniform(15,21))],'Stone','#443d5e',6,at=(r*math.sin(a),-2,r*.6*math.cos(a)),closed=False,cap=(0,0),flat=True)
    for x,z,w,h in((0,-1,6,24),(-6,1,4.2,16),(6.2,.4,4.4,18),(-11,0,3,10),(11.4,-1,3.2,11.5),(3.2,4,3,11),(-3,4.6,2.6,8.6),(0,3,14,6)):
        p.box(x,-.5,z,w,h,w if w<10 else 6,'Stone',S0,0,grid=False)
        if w<10: p.box(x,h-.6,z,w*1.16,.7,w*1.16,'Trim',S2,0,grid=False); spire(p,x,h,z,w*.56,w*2.3,S1,4,VW,fin=w>4); [p.slab(parch(w*.2,1.5,1,3),0,.15,'Glow','#d3b0ff',at=(x,h*f,z+w/2),bevel=0,grid=False) for f in(.35,.7)]
    return p
def slab(): # hanging stone in the sky
    p=Part(); p.loft([[A(u*w,y,v*d) for u,v in((-1,-.6),(-.6,-1),(.6,-1),(1,-.6),(1,.6),(.6,1),(-.6,1),(-1,.6))] for y,w,d in((-30,.2,.2),(-24,2.6,2.2),(18,3,2.6),(27,2.2,2.0),(30,.4,.4))],'Trim','#3a3354',0,grid=False); p.box(0,-14,2.45,.5,22,.4,'Glow','#8a5cff',0,grid=False); return p
def rocks(k):
    g=np.random.default_rng(20+k); p=Part(); n=7; R=[]
    for q,y in((.25,1),(.8,.7),(1,.1),(.75,-.5),(.3,-1.1)): R.append([A(q*g.uniform(.75,1.2)*math.sin(2*math.pi*i/n),y+g.uniform(-.15,.15),.8*q*g.uniform(.75,1.2)*math.cos(2*math.pi*i/n)) for i in range(n)])
    p.loft(R,'Trim','#3f3859',0,flat=True,grid=False); return p
def bigring(a0,a1): # thin stone arch in the sky, radius 100
    p=Part(); n=44; R=[]
    for t in np.radians(np.linspace(a0,a1,n)): c,s=math.cos(t),math.sin(t); R.append([A(r*c,r*s,z) for r,z in((97,-2.4),(103,-2.4),(104,0),(103,2.4),(97,2.4),(96,0))])
    p.loft(R,'Trim','#7d73a6',0,grid=False); 
    Q=[[A(r*math.cos(t),r*math.sin(t),z) for r,z in((99.6,2.5),(100.4,2.5),(100.4,2.8),(99.6,2.8))] for t in np.radians(np.linspace(a0+2,a1-2,n))]; p.loft(Q,'Glow','#b58cff',0,grid=False); return p
def clouds(R=330,c=9.0): # sea of clouds far below
    g=np.random.default_rng(6); n=int(2*R/c)+1; xs=np.linspace(-R,R,n); X,Z=np.meshgrid(xs,xs); S=g.uniform(-R,R,(520,2)); rr=g.uniform(16,44,520); hh=rr*g.uniform(.34,.6,520); Yy=np.full(X.shape,-46.)
    for (sx,sz),r,h in zip(S,rr,hh): d2=((X-sx)**2+(Z-sz)**2)/r**2; Yy=np.maximum(Yy,np.where(d2<1,-48+h*np.sqrt(np.maximum(1-d2,0))*1.5,-60))
    rad=np.hypot(X,Z); Yy=np.minimum(Yy,-25); Yy-=np.clip((rad-240)/90,0,1)*8
    V=np.c_[X.ravel(),Yy.ravel(),Z.ravel()]; i=np.arange(n*n).reshape(n,n); a,b,d,e=i[:-1,:-1].ravel(),i[:-1,1:].ravel(),i[1:,:-1].ravel(),i[1:,1:].ravel(); F=np.r_[np.c_[a,d,b],np.c_[b,d,e]]; k=(np.hypot(*(V[F].mean(1)[:,[0,2]].T))<R); F=F[k]
    nr=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); N=np.zeros_like(V); [np.add.at(N,F[:,j],nr) for j in range(3)]; N/=np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-9); N[N[:,1]<0]*=-1
    q=np.clip((V[:,1]+48)/20,0,1)[:,None]; C=H('#2b2838')*(1-q)+H('#726c86')*q; u=np.unique(F); m=np.zeros(len(V),int); m[u]=np.arange(len(u)); return {'Cloud':(V[u],N[u],m[F],C[u])}
def noise3(P,seed,octs=5):
    from scipy.ndimage import map_coordinates
    g=np.random.default_rng(seed); o=np.zeros(len(P)); a=1; f=1
    for _ in range(octs): G=g.random((24,24,24)); o+=a*map_coordinates(G,((P*f)%24).T,order=1,mode='grid-wrap'); a*=.55; f*=2.03
    return (o-1.05)/1.1
def skycol(d):
    """colour of the sky in a direction: deep blue on top, violet, pink at the horizon, milky way"""
    y=d[:,1]; st=[(-.35,'#201e2b'),(-.05,'#454155'),(.03,'#5d586e'),(.12,'#514c63'),(.28,'#37344a'),(.55,'#211f30'),(1,'#15141f')]
    C=np.stack([np.interp(y,[s[0] for s in st],[H(s[1])[i] for s in st]) for i in range(3)],1)
    n=noise3(d*A(3,10,3)+7,1); k=np.clip((n+.05)*2,0,1)*np.clip(1-abs(y-.2)/.4,0,1); C=C*(1-k[:,None]*.5)+H('#6d6880')*k[:,None]*.5 # torn clouds
    n2=noise3(d*A(2.4,7,2.4)+31,2); k=np.clip((n2-.02)*2.4,0,1)*np.clip(1-abs(y-.35)/.45,0,1); C=C*(1-k[:,None]*.55)+H('#1b1a27')*k[:,None]*.55
    m=A(-.18,.42,-.89); m/=np.linalg.norm(m); q=np.clip(d@m,-1,1); a=np.degrees(np.arccos(q)); C+=(np.exp(-(a/9)**2)*.34+np.exp(-(a/26)**2)*.16)[:,None]*H('#b9b4d2') # the moon behind the mist
    return np.clip(C,0,1)
def dome(R=1000):
    a=np.linspace(0,2*np.pi,145)[:-1]; e=np.radians(np.r_[-30,-18,-10,-6,-3,-1,1,3,5,7,9,11.5,14,17,20,24,28,32,37,42,48,54,61,69,78,90]); V=np.array([[math.cos(t)*math.sin(u),math.sin(t),-math.cos(t)*math.cos(u)] for t in e for u in a]); n=len(a); F=[]
    for i in range(len(e)-1):
        for j in range(n): k=(j+1)%n; q=[i*n+j,i*n+k,(i+1)*n+k,(i+1)*n+j]; F+=[[q[0],q[1],q[2]],[q[0],q[2],q[3]]]
    F=np.array(F); T=V[F]; nr=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); f=(nr*T.mean(1)).sum(1)>0; F[f]=F[f][:,::-1]; F=F[np.linalg.norm(nr,axis=1)>1e-7]; return {'Sky':(V*R,-V,F,skycol(V))}
def stars(R=985,n=420):
    g=np.random.default_rng(9); d=g.normal(size=(n*3,3)); d/=np.linalg.norm(d,axis=1,keepdims=True); d=d[d[:,1]>.12][:n]; V=[];C=[];F=[]
    for q in d:
        u=np.cross(q,[0,1,.01]); u/=np.linalg.norm(u); v=np.cross(q,u); s=.7+g.random()**5*3.4; c=H(['#ffffff','#cfd9ff','#ffe0f4','#e2ccff'][g.integers(4)])*g.uniform(.25,.5); i=len(V)
        if s>2.4: # big ones with four points
            for k in range(8): t=k*math.pi/4; r=s*2.1 if k%2==0 else s*.42; V.append(q*R+(u*math.cos(t)+v*math.sin(t))*r); C.append(c)
            V.append(q*R); C.append(c); F+=[[i+8,i+k,i+(k+1)%8] for k in range(8)]
        else: V+= [q*R+u*s,q*R+v*s,q*R-u*s,q*R-v*s]; C+=[c]*4; F+=[[i,i+1,i+2],[i,i+2,i+3]]
    V,F=np.array(V),np.array(F); T=V[F]; nr=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); f=(nr*T.mean(1)).sum(1)>0; F[f]=F[f][:,::-1]; return {'Sky':(V,-V/R,F,np.array(C))}
def archruin(k): # things in the practice lane
    p=Part(); c=C2['red']
    if k==0: ar=parch(9,8,7.2); spandrel(p,ar,17,-1.1,1.1,'Stone',S0,-7,7); p.band(ar,-.4,-.12,.9,1.35,'Glow',c[0],0,grid=False); [p.box(s*5.9,0,0,2.8,8.2,3,'Stone',S0,.14) for s in(-1,1)]; [p.block(s*5.9,0,0,2.8,17,3) for s in(-1,1)]; p.block(0,14.5,0,9,2.5,2.2)
    if k==1: p.loft([[A(u*w,y,v*1.1) for u,v in((-1,-1),(1,-1),(1,1),(-1,1))] for y,w in((0,3.4),(10,2.9))]+[[A(-2.9,13.4,-1.1),A(2.9,10.4,-1.1),A(2.9,10.4,1.1),A(-2.9,13.4,1.1)]],'Stone',S1,.12); p.box(0,2,1.05,.35,7,.3,'Glow',c[0],0,grid=False); p.block(0,0,0,6.4,11.5,2.2)
    if k==2: hoop(p,6.2,.9,1.8,(0,9.5,-.9),zone='Trim',col='#4c4568',n=26); hoop(p,5.2,.12,2.0,(0,9.5,-1),col=c[0],n=30); p.box(0,0,0,3.4,2.6,2.6,'Stone',S1,.14); p.block(0,0,0,3.4,2.6,2.6)
    if k==3: crystals(p,0,0,0,2.6,['#ff4a62','#ffb0ba','#c21f3a'],33,9); p.block(0,0,0,3.4,4.4,3.4)
    return p
def lane(): # floor of the practice range: from z=0 (behind the booths) to -142
    p=Part(); w=33
    for i in range(18):
        z=-4-i*8
        for j in range(8): x=(j-3.5)*8.25; k=.86+((i*5+j*3)%7)*.035; p.box(x,-.6,z,8.0,.6,7.75,'Floor',H('#4a4362')*k,0,grid=False) if not(i>10 and (i*7+j*5)%11==0) else None
    p.box(0,-2.2,-72,2*w,1.4,144,'Stone','#1a1826',0,grid=False)
    for s in(-1,1): p.box(s*w,-2.4,-72,1.6,3.4,146,'Trim',S1,0,grid=True); p.box(s*(w-.85),.7,-72,.14,.24,146,'Glow','#ff3a55',0,grid=False); p.box(s*18,-.02,-72,.4,.12,144,'Glow','#ff6a7c',0,grid=False)
    for i in range(7): p.box(0,-.02,-16-i*19,30,.12,.3,'Glow','#ff3a55',0,grid=False)
    return p
def words():
    p=Part(); p.text('THE ARCHIVE',11,1.0,'Glow','#ffffff',(0,0,0),bevel=0,space=1.25); p.box(0,-8.2,0,92,.22,.5,'Glow','#c9a4ff',0,grid=False); p.slab(star4(4.4,.12,.4),-.2,.3,'Glow','#ffffff',at=(0,12,0),bevel=0,grid=False)
    for s in(-1,1): torus(p,17,.13,(0,8.0,0),np.eye(3)@np.diag([1.,.32,1.]),'Glow','#c9a4ff',30,3,20 if s>0 else 100,80 if s>0 else 160,True)
    return p
def book(): # book of quests, 7 high, stands
    p=Part(); 
    p.box(0,-3.6,0,5.4,7.2,.5,'Cloth','#4a2478',.06,at=None) if 0 else None
    for s in(-1,1): p.box(0,-3.6,s*.85,5.6,7.2,.34,'Cloth','#3c1d66',.08)
    p.box(-2.75,-3.6,0,.34,7.2,2.0,'Cloth','#2c1450',.08); p.box(.1,-3.3,0,5.0,6.6,1.4,'Wood','#efe3cf',0)
    for s in(-1,1):
        T=np.eye(3) if s>0 else Ry(180); p.band([(-2.4,-3.2),(2.4,-3.2),(2.4,3.2),(-2.4,3.2)],-.08,.08,1.02,1.14,'Gold','#d9a94a',0,closed=True,T=T,grid=False)
        for k in range(3): # rose
            n=5+k; r=1.7-.52*k; p.band([(r*(1+.16*math.cos(n*t))*math.cos(t+k),r*(1+.16*math.cos(n*t))*math.sin(t+k)+.3) for t in np.linspace(0,2*math.pi,n*6,endpoint=False)],-.07,.07,1.02,1.16,'Glow','#e27aff',0,closed=True,T=T,grid=False)
        for x in(-2.45,2.45):
            for y in(-3.25,3.25): p.slab([(x-.5,y-.5),(x+.5,y-.5),(x+.5,y+.5),(x-.5,y+.5)],1.0,1.2,'Gold','#d9a94a',T=T,bevel=0,grid=False)
    return p
def page():
    p=Part(); n=6; R=[[A(-1.1+2.2*i/n,-1.5*(1),.28*math.sin(i/n*3.1)),A(-1.1+2.2*i/n,1.5,.28*math.sin(i/n*3.1+.5))] for i in range(n+1)]
    P=[]
    for i in range(n): a,b,c,d=R[i][0],R[i+1][0],R[i+1][1],R[i][1]; P+=[[a,b,c],[a,c,d],[a,c,b],[a,d,c]]
    P=np.array(P); N=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]); N/=np.linalg.norm(N,axis=1,keepdims=True); p.L.append(('Wood',P,np.repeat(N[:,None],3,1),np.broadcast_to(H('#f3e7cf'),P.shape).copy())); return p
def slot():
    p=Part(); p.lathe([(0,0),(2.9,0),(2.9,.16),(2.7,.24),(0,.24)],'Main','#ffffff',8,a0=math.pi/8,closed=False,cap=(0,0)); return p
def brazier(): # bowl for the fires, flames start at 5.5
    p=Part(); hx=lambda pr,zn,c,n=8,**k:p.lathe(pr,zn,c,n,closed=False,cap=(0,0),a0=math.pi/8,**k)
    hx([(0,0),(2.0,0),(2.0,.6),(1.5,.9),(0,.9)],'Stone',S1,bevel=.08); hx([(0,.9),(1.0,.9),(.62,1.6),(.55,3.2),(.95,3.9),(0,3.9)],'Trim',S0); hx([(0,3.8),(.9,3.8),(1.75,4.5),(2.15,5.3),(1.85,5.3),(1.55,4.9),(0,4.8)],'Trim',S1); hx([(2.1,5.08),(2.32,5.08),(2.32,5.42),(2.02,5.42)],'Gold','#c9a45a') if 0 else p.lathe([(2.05,5.05),(2.32,5.05),(2.32,5.42),(1.95,5.42)],'Gold','#c9a45a',8,a0=math.pi/8)
    for i in range(4): a=i*math.pi/2; p.crystal(.2,.95,['#c9a45a','#8a6a34'],at=(2.2*math.sin(a),5.4,2.2*math.cos(a)),n=4,low=.3,zone='Gold')
    g=np.random.default_rng(2)
    for i in range(7): a=i*.9; q=0 if i==0 else 1.05; p.crystal(.55,.5,['#ffffff','#d8d8d8','#9a9a9a'],T=Rx(g.uniform(0,90))@Ry(i*50),at=(q*math.sin(a),4.95,q*math.cos(a)),n=5,low=1,zone='Glow')
    p.block(0,0,0,3.4,5.4,3.4); return p
def halo(): p=Part(); torus(p,1.25,.09,(0,0,0),Rx(90),'Glow','#ffffff',28,4); return p
def cup():
    p=Part(); G='#ffc84a'; n=8
    p.lathe([(0,0),(3.0,0),(3.0,.9),(2.4,1.4),(.9,2.0),(.7,3.2),(1.1,3.9),(3.0,5.0),(4.4,7.4),(4.9,10.6),(4.5,10.6),(3.9,7.6),(0,5.4)],'Gold',G,n,closed=False,cap=(0,0),bevel=.12); p.lathe([(4.86,9.7),(5.15,9.7),(5.15,10.7),(4.86,10.7)],'Gold','#ffd97a',n,bevel=.06)
    for s in(-1,1): tubeline(p,[(s*4.7,9.8,0),(s*7.0,10.2,0),(s*7.6,8.2,0),(s*6.2,6.2,0),(s*3.7,5.7,0)],.5,'Gold',G,6,5)
    p.gem(star4(2.0,.2,.5),(0,0),.5,Rx(12),(0,8.1,4.25),['#fff0b8','#ffd97a'],zone='Glow',split=False); return p
def cupring(): p=Part(); torus(p,9.4,.22,(0,0,0),Rx(90),'Glow','#ffcf6a',50,4,0,290,True); torus(p,8.2,.13,(0,0,0),mulT(Rz(14),Rx(90)),'Glow','#ffe6a8',44,4,120,400,True); return p
P=[('RailB',railb,1),*[('Debris'+'ABCD'[k],lambda k=k:debris(k),1) for k in range(4)],*[('Ruin'+'ABC'[k],lambda k=k:ruin(k),0) for k in range(3)],*[('Flag'+'ABCD'[k],lambda k=k:flag(k),0) for k in range(4)],('Chain',chain,0),*[('Dead'+'ABC'[k],lambda k=k:dead(60+k),0) for k in range(3)],('Slot',slot,0),('Brazier',brazier,1),('Rail',rail,1),('Post',post,1),('Lamp',lamp,1),('Plinth',plinth,1),('PlinthR',plinthglow,0),('Capsule',capsule,1),('Monolith',monolith,1),('Heart',heart,0),('Orbit',orbit,0),('Pad',pad,1),('Edge',edge,0),('Claw',claw,1),('Screen',screen,0),('Stage',stage,1),('Pillar',pillar,0),('Cypress',cypress,0),('TowerA',lambda:tower(1),0),('TowerB',lambda:tower(5),0),('Isle',isle,0),('Slab',slab,0),('RockA',lambda:rocks(0),0),('RockB',lambda:rocks(1),0),('RockC',lambda:rocks(2),0),('RingA',lambda:bigring(8,172),0),('RingB',lambda:bigring(-12,125),0),('LaneA',lambda:archruin(0),1),('LaneB',lambda:archruin(1),1),('LaneC',lambda:archruin(2),1),('LaneD',lambda:archruin(3),1),('Lane',lane,1),('Words',words,0),('Book',book,0),('Page',page,0),('Halo',halo,0),('Cup',cup,0),('CupRing',cupring,0)]
if __name__=='__main__':
    for n,f,fl in P:
        if len(sys.argv)>1 and n not in sys.argv[1:]: continue
        D=save(n,f(),ao=0 if n[:4]=='Flag' or n in('Book','Page','Halo','Words','Lane','PlinthR','Cup') else .55,floor=bool(fl))
        if n[:4]=='Ruin': pickle.dump((haze(D,-40,14,.62),[]),open(f'/root/ax/out/{n}.pkl','wb'))
        if n in('TowerA','TowerB'): pickle.dump((haze(D,-10,75,.72),[]),open(f'/root/ax/out/{n}.pkl','wb'))
        if n=='Isle': pickle.dump((haze(D,-30,40,.6),[]),open(f'/root/ax/out/{n}.pkl','wb'))
        if n=='Slab': pickle.dump((haze(D,-60,40,.5),[]),open(f'/root/ax/out/{n}.pkl','wb'))
    if len(sys.argv)<2 or 'Arcade' in sys.argv: q=arcade(); D=tintarcade(finish(q,floor=False)); pickle.dump((D,[]),open('/root/ax/out/Arcade.pkl','wb')); print('Arcade',{k:len(v[2]) for k,v in D.items()})
    if len(sys.argv)<2 or 'Sky' in sys.argv:
        for n,D in(('Clouds',clouds()),('Dome',dome()),('Stars',stars())): pickle.dump((D,[]),open(f'/root/ax/out/{n}.pkl','wb')); print(n,{k:len(v[2]) for k,v in D.items()})
