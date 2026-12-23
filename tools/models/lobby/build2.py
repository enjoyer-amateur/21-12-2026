from build1 import *
def star(r,q=.48,n=5,a=90): return [((r if i%2==0 else r*q)*math.cos(math.radians(a+i*180/n)),(r if i%2==0 else r*q)*math.sin(math.radians(a+i*180/n))) for i in range(2*n)]
def plate(w,h,c): return [(-w/2+c,-h/2),(w/2-c,-h/2),(w/2,-h/2+c),(w/2,h/2-c),(w/2-c,h/2),(-w/2+c,h/2),(-w/2,h/2-c),(-w/2,-h/2+c)]
def curtain(p,x0,x1,y0,y1,z,col,amp=.7,wave=2.2,pull=0,trim='#ffc93c',lay='Cloth'):
    """hanging cloth with real folds. pull: how far it is gathered to x0 half way down"""
    n=max(8,int(abs(x1-x0)/wave*6)); T_=np.linspace(0,1,n+1); R=[]; ys=np.linspace(0,1,9 if pull else 4)
    for t in ys:
        y=y1+(y0-y1)*t; g=1-pull*math.exp(-((t-.62)/.24)**2)-pull*.35*max(0,t-.62); R.append([A(x0+(x1-x0)*q*g,y,z+amp*(.55+.45*t)*(math.sin(q*abs(x1-x0)/wave*2*math.pi)+.25*math.sin(q*abs(x1-x0)/wave*4*math.pi+1))) for q in T_])
    q=[r+[v-A(0,0,.35) for v in r[::-1]] for r in R]; c=H(col)
    p.loft(q,lay,col,0,edge=1,ang=60,grid=False,tint=lambda P,C:C*(.72+.4*np.clip((P[:,:,2:3]-z+amp)/(2*amp),0,1)))
    p.loft([[A(v[0],y0+a,v[2]+o) for v,o in[(v,.12) for v in R[-1]]+[(v,-.45) for v in R[-1][::-1]]] for a in(-.02,.75)],lay,trim,0,grid=False)
def studio():
    p=Part(); V,D,L,Y='#a24be8','#4d1a80','#d9b3ff','#ffc93c'; floor(p,79,-23,11,'#5b3a86','#ffc93c'); p.block(0,-1,-7,77.5,1.72,30)
    # wooden stage boards
    for i in range(13): p.box(0,.38,-21+i*2.3,77.5,.34,2.18,'Wood',('#b98adf','#a97ad2','#c398e6')[i%3],.07)
    # round back wall, curtain with folds, frames behind the people
    p.box(0,.4,-22.4,77,20,1.4,'Plain',D,.2); p.block(0,0,-22.2,77,20,2)
    curtain(p,-37.4,37.4,.8,19.6,-20.2,'#7c2fc4',.75,2.6)
    for i in range(8):
        x=(4.5-(i+1))*9.18; c=('#ff6fb8','#ffc93c','#5fd0ff','#7dff8a','#ff9a4d','#8f9bff','#ff6f7d','#d78bff')[i]
        P=[(-3.6,0)]+[(-3.6*math.cos(a),8+3.6*math.sin(a)) for a in np.linspace(0,math.pi,11)]+[(3.6,0)]
        p.slab(P,-.35,.05,'Plain',D,at=(x,.72,-17.6),bevel=.08); p.band(P,-.55,.12,-.3,.5,'Gold',Y,.1,at=(x,.72,-17.6)); p.band([(a*.86,b-.0) for a,b in P],-.05,.22,.0,.3,'Glow',c,.0,at=(x,.72,-17.6))
        p.box(x,.5,-17.6,8.2,.5,1.6,'Plain',V,.12); p.block(x,0,-17.9,8,12,1.4)
    # theatre front: side towers, arch, bulbs
    for s in(-1,1):
        x=s*37.6
        p.box(x,.4,5.4,5.2,1.6,5.2,'Plain',D,.25); p.box(x,2,5.4,4.2,17.4,4.2,'Plain',V,.3); p.box(x,19.4,5.4,5.4,1.5,5.4,'Plain',Y,.25); p.box(x,20.9,5.4,4.2,1.1,4.2,'Plain',D,.2); p.lathe([(0,0),(1.5,.2),(2,1.5),(1.5,2.9),(0,3.5)],'Glow','#ffe9b0',18,at=(x,22,5.4),closed=False,cap=(0,0)); p.block(x,0,5.4,5,22,5)
        p.slab(plate(2.5,13.5,.8),0,.35,'Plain',D,at=(x,10.6,7.5),bevel=.1)
        for k in range(6): p.lathe([(0,.55),(.42,.35),(.55,0),(0,0)],('Glow','Glow2')[k%2],'#ffe9b0',10,T=Rx(90),at=(x,5.6+k*2,7.85),closed=False,cap=(0,0))
        curtain(p,s*35.4,s*21,.7,19,3.6,'#e0559b',.7,2.2,pull=.62); p.box(s*30.4,7.6,3.7,4.6,.8,2.6,'Gold',Y,.2,Rz(s*-9)); p.box(s*37.6,.4,-8.6,1.5,19.6,24,'Plain',D,.2); p.block(s*37.6,0,-8.6,1.5,20,24)
    top=[(-38,17.6),(-24,17.6),(-12,16.4),(12,16.4),(24,17.6),(38,17.6),(38,20.6),(27,21.6),(20,25.4),(8,27.6),(-8,27.6),(-20,25.4),(-27,21.6),(-38,20.6)]
    p.slab(top,4,7,'Plain',V,bevel=.3); p.band(top,-.75,.18,6,7.6,'Gold',Y,.15,closed=True)
    q=off(np.array(top),-1.9); n=len(q); L_=[np.linalg.norm(q[(i+1)%n]-q[i]) for i in range(n)]
    for i in range(n):
        m=max(1,round(L_[i]/2.7))
        for j in range(m): b=q[i]+(q[(i+1)%n]-q[i])*j/m; p.lathe([(0,.6),(.4,.4),(.52,0),(0,0)],('Glow','Glow2')[(i*7+j)%2],'#fff0c4',8,T=Rx(90),at=(b[0],b[1],7.05),closed=False,cap=(0,0))
    sign3(p,'SKIN STUDIO',6.1,21.6,7.7,WH,D); curtain(p,-35.4,35.4,14.6,18,3.2,'#e0559b',.45,1.9)
    # roof
    p.band(arc(39,5.2,8,172,18,0,18.4),-.4,.4,-23.2,4.4,'Roof',V,.1); 
    for z in(-20,-13,-6,1): p.band(arc(39,5.2,8,172,18,0,18.4),.35,.85,z-.6,z+.6,'Roof',L,.1)
    for s in(-1,1): p.slab([(s*38,17.6),(s*38,19.4),(s*20,23),(0,23.7),(0,17.6)][::s],-23.3,-22.4,'Plain',D,bevel=.1)
    for x in(-24,-8,8,24): T=Rx(-38); p.lathe([(0,-1.3),(.8,-1.2),(1,0),(1.25,1.5),(1.05,1.5),(.9,.2),(0,.2)],'Metal',INK,16,T=mulT(Rx(148)),at=(x,16.6,1),closed=False,cap=(0,0)); p.lathe([(0,.9),(1.02,.9)],'Glow','#fff3cf',16,T=Rx(148),at=(x,16.6,1),closed=False,cap=(0,0))
    return p
def column(p,x,z,h,r,col,gold,y=0):
    p.box(x,y,z,r*3,.9,r*3,'Stone','#e9e3d2',.15); p.lathe([(0,0),(r*1.38,0),(r*1.38,.5),(r*1.12,.9),(0,.9)],'Gold',gold,24,at=(x,y+.9,z),closed=False,cap=(0,0)); n=48; R=[]
    for t in(0,.04,.12,.3,.55,.8,.92,.97,1): q=r*(1.02-.16*t*t); R.append([A(x+q*(1-.075*(i%4==0))*math.sin(2*math.pi*i/n),y+1.7+(h-4.6)*t,z+q*(1-.075*(i%4==0))*math.cos(2*math.pi*i/n)) for i in range(n)])
    p.loft(R,'Stone',col,0,ang=25); p.lathe([(r*.86,0),(r*1.1,.25),(r*.95,.55),(r*1.4,1.5),(0,1.5)],'Gold',gold,24,at=(x,y+h-2.9,z),closed=False,cap=(0,0)); p.box(x,y+h-1.4,z,r*3,1.4,r*3,'Stone',col,.18); p.block(x,y,z,r*2.2,h,r*2.2)
def ranks():
    p=Part(); W_,G,D,B='#f8f5ec','#ffc42e','#8a6200','#efe7d3'; floor(p,60,-21,10,'#efe6cf',G)
    # floor pattern, back hall
    p.lathe([(0,0),(8.5,0),(8.5,.14),(0,.14)],'Stone','#ffdf87',40,at=(0,.45,1.5),closed=False,cap=(0,0)); p.slab(star(7.6),0,.12,'Stone',W_,T=Rx(-90),at=(0,.55,1.5),bevel=.03)
    p.box(0,.4,-20,56,16.6,1.6,'Stone',B,.2); p.block(0,0,-20,56,17,1.6)
    for s in(-1,1): p.box(s*27.2,.4,-9,1.8,16.6,21,'Stone',B,.2); p.block(s*27.2,0,-9,1.8,17,21); p.box(s*27.2,4.2,-9,2.2,.8,21.2,'Gold',G,.1)
    p.box(0,4.2,-19,53,.8,.7,'Gold',G,.1)
    # niche behind the winners with rays, a board on each side
    P=[(-8.4,0)]+[(-8.4*math.cos(a),8+8*math.sin(a)) for a in np.linspace(0,math.pi,17)]+[(8.4,0)]; p.slab(P,0,.5,'Plain','#d9641c',at=(0,.5,-19.2),bevel=.05); p.band(P,-.9,.35,.2,1.3,'Gold',G,.18,at=(0,.5,-19.2))
    for k in range(9): a=math.radians(10+k*20); T=Rz(math.degrees(a)-90); p.slab([(-.12,1.5),(.12,1.5),(.95,7.1),(-.95,7.1)],.5,.75,'Plain','#ffb13d',T=T,at=(0,8,-19.2),bevel=.03)
    for s in(-1,1):
        p.slab(plate(16,12.6,.9),0,.5,'Plain',INK,at=(s*17.9,9.6,-19.15),bevel=.1); p.band(plate(16,12.6,.9),-.55,.2,.2,1.1,'Gold',G,.14,closed=True,at=(s*17.9,9.6,-19.15))
    # podium
    def step(x,h,w,c,n):
        p.box(x,.5,-8.1,w,h-.5,9.2,'Stone',W_,.18); p.box(x,h-.6,-8.1,w+.5,.7,9.7,'Gold',c,.14); p.text(n,3 if h>3.4 else 2,.4,'Gold',c,(x,h*.48,-3.4)); p.block(x,0,-8.1,w,h+.1,9.2)
    step(0,4.95,10.6,'#ffcc40','1'); step(-10.9,3.36,10.2,'#d6deeb','2'); step(10.9,2.35,10.2,'#db8f52','3')
    # front
    for x in(-26,-17,17,26): column(p,x,5.6,17,1.75,W_,G)
    p.box(0,17,-7,58,1.7,29,'Stone',W_,.25); p.box(0,18.7,-7,59.4,.8,30.4,'Gold',G,.15); p.box(0,19.5,-7,58,3.6,29,'Stone',W_,.2); p.box(0,23.1,-7,60.4,1,31,'Stone',W_,.25)
    for i in range(15): p.box(-26.6+i*3.8,19.8,7.55,1.2,2.6,.5,'Stone','#e2d9c2',.1) if abs(i-7)>5 else None
    g=[(-30.4,0),(30.4,0),(0,11)]; p.slab([(-27.6,.3),(27.6,.3),(0,10)],5.4,6.4,'Plain','#d9641c',at=(0,24.1,0),bevel=.1); p.band([(-30.6,0),(0,11.4),(30.6,0)],0,1.5,-23,8.4,'Roof',G,.18,at=(0,24.1,0)); p.box(0,23.9,7,59.6,1.1,2.6,'Gold',G,.2); p.slab([(-28,0),(28,0),(0,10)],-22.6,-21.6,'Stone',B,at=(0,24.1,0),bevel=.1)
    # laurel and cup in the gable
    p.lathe([(0,0),(1.5,0),(1.5,.5),(.55,.9),(.45,2),(1.2,2.5),(2.1,3.7),(2.35,5.4),(2.05,5.4),(1.8,4),(0,3.2)],'Gold','#ffd75e',24,at=(0,24.9,7.4),closed=False,cap=(0,0))
    for s in(-1,1):
        p.band(arc(1.2,1.25,-80,80,10,1.9,0) if s>0 else arc(1.2,1.25,100,260,10,-1.9,0),-.2,.2,-.25,.25,'Gold','#ffd75e',.06,at=(0,29,7.4))
        for k in range(6): a=math.radians(-50+k*24); x,y=4.6*math.cos(a),4.2*math.sin(a); p.slab([(0,-.42),(1,0),(0,.42),(-1,0)],-.15,.25,'Gold','#ffd75e',T=Rz((a*57.3+70) if s>0 else (180-a*57.3-70)),at=(s*x,28.3+y,6.7),bevel=.06)
    sign3(p,'HALL OF FAME',4.6,21.1,7.9,G,'#5a3b00',1.0)
    for x in(-30.6,30.6): p.slab(star(1.9),-.4,.4,'Gold',G,at=(x*.985,26,6.8),bevel=.15)
    p.slab(star(2.6),-.6,.6,'Gold',G,at=(0,38,6),bevel=.25)
    for s in(-1,1): # fire bowls
        x=s*27; p.lathe([(0,0),(1.5,0),(1.5,.5),(.6,1),(.5,3.6),(1.3,4.2),(2.2,5.4),(1.9,5.4),(0,4.6)],'Gold',G,20,at=(x*1.0,.5,9) if 0 else (s*21.5,.5,7.4),closed=False,cap=(0,0)); p.lathe([(0,.3),(1.75,.3)],'Glow','#ff9a3d',16,at=(s*21.5,5.5,7.4),closed=False,cap=(0,0)); p.block(s*21.5,0,7.4,2.6,5.6,2.6)
    return p
def daily():
    p=Part(); K,D,Y,C='#ff5fae','#9c1f5e','#ffd24a','#fff1f7'
    # round pavilion for the present
    x,z=-13.8,-7; R=13.6; at=(x,0,z)
    p.lathe([(0,0),(R+1.6,0),(R+1.6,.35),(R+1.1,.45),(R+1.1,.7),(0,.7)],'Plain',INK,48,at=at,closed=False,cap=(0,0),bevel=.06); p.lathe([(R-.2,.6),(R+.8,.6),(R+.8,1.12),(R-.2,1.12)],'Gold',Y,48,at=at,bevel=.06); p.lathe([(0,.5),(R,.5),(R,.95),(0,.95)],'Plain',C,48,at=at,closed=False,cap=(0,0)); p.block(x,-1,z,2*R*.92,1.95,2*R*.92); p.block(x,-1,z,2*R*.92,1.95,2*R*.92,Ry(45))
    for k in range(12): a=math.radians(k*30); T=Ry(k*30); p.slab([(-.9,3),(.9,3),(2.6,R-1),(-2.6,R-1)],0,.12,'Plain','#ffc4df',T=T@Rx(-90)@Rz(180),at=(x,1.0,z),bevel=.02) if k%2==0 else None
    for k in range(8):
        a=22.5+45*k; q=Ry(a)@A(0,0,R-1.1)+A(*at); p.lathe([(0,0),(1.25,0),(1.25,.6),(.8,1.1),(.62,1.3),(.62,17.2),(.8,17.4),(1.3,18.2),(0,18.2)],'Plain',C,16,at=(q[0],.9,q[2]),closed=False,cap=(0,0)); p.block(q[0],0,q[2],1.4,19,1.4)
        P=[A((.66)*math.sin(t),2.4+15*t/(5*math.pi),.66*math.cos(t)) for t in np.linspace(0,5*math.pi,41)] # ribbon round the post
        p.loft([[v+A(q[0],.9-.55,q[2]),v+A(q[0],.9+.55,q[2]),v*A(1.14,1,1.14)+A(q[0],.9+.55,q[2]),v*A(1.14,1,1.14)+A(q[0],.9-.55,q[2])] for v in P],'Plain',K,0,ang=50)
    p.lathe([(R-2.2,18.6),(R+.6,18.6),(R+.9,19.2),(R+.9,20.6),(R+.4,21),(R-2.2,21)],'Plain',K,48,at=at,bevel=.12); p.lathe([(R+.7,19.4),(R+1.15,19.4),(R+1.15,20.3),(R+.7,20.3)],'Gold',Y,48,at=at,bevel=.08)
    dome=[(R*math.cos(t)*.985,20.9+8.6*math.sin(t)) for t in np.linspace(0,math.pi/2-.12,12)]; n=48
    R_=[[A(r*(1+.035*(abs(math.cos(4*2*math.pi*i/n))))*math.sin(2*math.pi*i/n)+x,y,r*(1+.035*abs(math.cos(4*2*math.pi*i/n)))*math.cos(2*math.pi*i/n)+z) for i in range(n)] for r,y in dome]
    p.loft(R_,'Roof',C,0,ang=50,tint=lambda P,C_:np.where(((np.floor((np.degrees(np.arctan2(P.mean(1)[:,0]-x,P.mean(1)[:,2]-z))+360)/22.5)%2)==0)[:,None,None],H(K),H('#fff4f9'))+0*C_)
    p.lathe([(R-1,20.6),(R-2.4,24),(R-6,27),(0,28.6)],'Plain','#ffd9ea',32,at=at,closed=False) # ceiling
    for s in(-1,1): # bow on top
        L_=[(0,0),(1.6,1.5),(4,2.7),(5.6,2.0),(5.9,.2),(5,-1.3),(3,-1.2)]; p.slab([(s*a,b) for a,b in L_],-1.1,1.1,'Plain',Y,at=(x,30.6,z+1),bevel=.5); p.slab([(s*(1.6+(a-1.6)*.5),b*.5+.1) for a,b in L_[1:]],1.0,1.25,'Plain','#e09a12',at=(x,30.6,z+1),bevel=.05)
        p.slab([(s*.3,0),(s*2.6,-1),(s*4.4,-3.6),(s*2.9,-3.3),(s*2,-4.4)],-.4,.5,'Plain',Y,at=(x,30.2,z+1.6),bevel=.2)
    p.lathe([(0,-1.5),(1.2,-1.1),(1.7,0),(1.2,1.1),(0,1.5)],'Plain',Y,18,at=(x,30.7,z+1.2),closed=False,cap=(0,0))
    p.slab(plate(15,5.6,1.2),0,1.2,'Plain',D,at=(x,19.6,z+R+.3),bevel=.25); p.band(plate(15,5.6,1.2),-.6,.15,.6,1.6,'Gold',Y,.12,closed=True,at=(x,19.6,z+R+.3)); sign3(p,'GIFTS',4.4,19.6,z+R+1.9) if 0 else p.text('GIFTS',4.4,1.0,'Plain',WH,(x,19.6,z+R+1.8),outline=INK)
    # quest board: thick wooden frame, dark screen, little roof. The rows are drawn on it by the game
    X=15.6; w,h=27,17
    for s in(-1,1): p.box(X+s*(w/2-.4),0,-7,2.2,22.4,2.2,'Wood','#a5673a',.25); p.box(X+s*(w/2-.4),0,-7,3.2,1.2,3.2,'Stone','#c9cfdd',.2); p.box(X+s*(w/2-.4),22.4,-7,2.8,.8,2.8,'Gold',Y,.15); p.block(X+s*(w/2-.4),0,-7,2.4,23,2.4)
    p.box(X,2.2,-7,w-1.6,h+1.4,1.2,'Wood','#8c5430',.12); p.box(X,2.9,-6.3,w-3.4,h,.35,'Plain','#1c2136',.05); p.block(X,1.5,-7,w-2,h+2,1.8)
    for y,hh in((2.0,1.3),(2.6+h,1.3)): p.box(X,y,-6.6,w-1.4,hh,2,'Wood','#b87443',.18)
    for s in(-1,1): p.box(X+s*(w/2-2.1),3,-6.6,1.2,h-.2,2,'Wood','#b87443',.16)
    for s,c in((-1,K),(1,K)): # roof of planks
        for i in range(4): T=Rx(26*s); y0=26-i*.92; p.box(X,24.9-.78*i,-7+s*(1.0+1.75*i),w+3.6,.42,2.1,'Roof',(K,'#ff79bb')[i%2],.1,Rx(24*s))
    p.box(X,25.6,-7,w+4.2,.9,1.1,'Gold',Y,.2); 
    for s in(-1,1): p.slab([(-6.4,0),(6.4,0),(0,2.9)],-.4,.4,'Wood','#b87443',T=Ry(90),at=(X+s*(w/2+.6),22.6,-7),bevel=.1)
    p.slab(plate(14.5,4.6,1),0,.9,'Plain',D,at=(X,24.2,.4),bevel=.2); p.band(plate(14.5,4.6,1),-.5,.12,.5,1.25,'Gold',Y,.1,closed=True,at=(X,24.2,.4)); p.text('QUESTS',3.6,.9,'Plain',WH,(X,24.2,1.7),outline=INK)
    for s in(-1,1): p.box(X+s*5,23.6,-2.6,.7,.7,6,'Metal',STEEL,.1); p.lathe([(0,0),(.9,0),(.9,.4),(.35,.7),(.35,3),(1.1,3.3),(.9,4.5),(0,4.9)],'Metal',STEEL,14,at=(X+s*(w/2+2.6),0,-2),closed=False,cap=(0,0)) if 0 else None
    P=[(X-w/2-.5,-11),(X+w/2+.5,-11),(X+w/2+.5,2.5),(X-w/2-.5,2.5)]
    for d,a,b,c in((.8,-1,.35,INK),(.4,.2,.6,Y),(0,-.5,.7,'#f3dcea')): p.loft([[A(a_,y,b_) for a_,b_ in off(P,d)] for y in(a,b)],'Plain',c,.08)
    p.block(X,-1,-4.2,w+2,1.7,14.6)
    return p
def bank():
    p=Part(); G,D,Y,W_='#35bf58','#12652a','#ffc93c','#f0f7ee'; floor(p,60,-22,10,'#d5e8d6',Y)
    p.box(0,.4,-20.6,57,18.4,2,'Stone','#2c8f49',.2); p.block(0,0,-20.6,57,19,2)
    for r in range(7): # stone blocks
        y=.6+r*2.55
        for i in range(8):
            x=-26.2+(i+.5*(r%2))*7.1
            if x<27 and not(abs(x)<13.6 and y<18): p.box(min(x,25),y,-19.6,6.8 if x<25 else 3.6,2.35,.7,'Stone',('#36a457','#2f9a50','#40ae60')[(i*3+r)%3],.16)
    for s in(-1,1): p.box(s*28.2,.4,-9.4,2,18.4,22,'Stone','#2c8f49',.2); p.block(s*28.2,0,-9.4,2,19,22); p.box(s*28.2,5.4,-9.4,2.5,.9,22.2,'Gold',Y,.12)
    # vault: frame ring with bolts, thick round door, wheel
    c=(0,10.2,-19.4); Q=Rx(90); L=lambda pr,z,cc,n=40,b=.1,**k:p.lathe(pr,z,cc,n,b,T=Q,at=c,**k)
    L([(8.4,0),(10.8,0),(10.8,1.2),(10.2,2),(8.9,2),(8.4,1.3)],'Metal','#6b7690'); L([(0,.2),(8.5,.2),(8.5,1.6),(8,2.1),(6.6,2.1),(6.3,1.7),(3.2,1.7),(2.9,2.2),(0,2.2)],'Metal','#c3cbdb',closed=False,cap=(0,0)); L([(6.35,1.6),(6.6,1.6),(6.6,2.35),(6.35,2.35)],'Gold',Y)
    for k in range(16): a=2*math.pi*k/16; bolt(p,10.0*math.cos(a)*.965,10.2+10.0*math.sin(a)*.965,-17.45,.42,'#e6ebf5')
    for k in range(8): T=Rz(45*k+22.5); q=T@A(0,4.75,0); p.box(q[0],10.2+q[1]-1.5,-17.8,.9,3,.7,'Metal','#8f9ab3',.12,T)
    for k in range(5): T=Rz(72*k); q=T@A(0,2.1,0); p.box(q[0],10.2+q[1]-2.1,-16.1,.62,4.2,.62,'Gold',Y,.15,T); q=T@A(0,4.3,0); p.lathe([(0,-.75),(.55,-.5),(.75,0),(.55,.5),(0,.75)],'Gold',Y,12,at=(q[0],10.2+q[1],-16.1),closed=False,cap=(0,0))
    L([(3.1,3),(3.6,3),(3.75,3.3),(3.6,3.6),(3.1,3.6),(2.95,3.3)],'Gold',Y,36,.05); L([(0,2),(1.2,2),(1.2,3.6),(.8,4.1),(0,4.1)],'Gold','#ffd966',20,closed=False,cap=(0,0))
    p.box(12.4,8,-18.6,1.6,4.6,2.6,'Metal','#6b7690',.2); p.block(0,0,-18,22,20,4)
    # front with columns, big cornice, coin
    for x in(-27,-19,19,27): column(p,x,5.6,18,1.7,W_,Y)
    p.box(0,18,-7.6,60,1.6,30,'Stone',W_,.25); p.box(0,19.6,-7.6,61.4,.8,31.4,'Gold',Y,.15); p.box(0,20.4,-7.6,60,5,30,'Stone',G,.2); p.box(0,25.4,-7.6,62,1.3,32,'Stone',W_,.3); p.box(0,26.7,-8,52,2.2,26,'Stone',G,.3); p.box(0,28.9,-8,53,.7,27,'Gold',Y,.12)
    sign3(p,'COIN BANK',4.9,22.9,8.2,WH,D,1.1)
    for s in(-1,1): p.lathe([(0,0),(2.2,0),(2.2,.7),(0,.7)],'Gold',Y,24,T=Q,at=(s*25.4,22.9,7.3),closed=False,cap=(0,0),bevel=.1); p.slab(star(1.3),.6,.95,'Gold','#ffe28a',at=(s*25.4,22.9,7.4),bevel=.08)
    for s in(-1,1): p.box(s*4.4,28.9,1.4,2.2,2.2,3.6,'Stone',W_,.25)
    # heaps of money: bags, bars, coins
    def bag(x,z,s,T=0): p.lathe([(0,0),(1.7*s,.05),(2.3*s,.9*s),(2.35*s,1.7*s),(1.7*s,2.9*s),(.75*s,3.5*s),(.7*s,3.8*s),(1.15*s,4.5*s),(.8*s,4.55*s),(0,4.0*s)],'Cloth','#c79a5b',18,at=(x,.5,z),closed=False,cap=(0,0),ang=60); p.lathe([(.7*s,3.4*s),(.95*s,3.4*s),(.95*s,3.75*s),(.7*s,3.75*s)],'Gold',Y,16,at=(x,.5,z)); p.block(x,0,z,3.6*s,4*s,3.6*s)
    bag(-22.6,-14,1.25); bag(-18.8,-15.4,1); bag(22.8,-14.4,1.2)
    for i in range(3):
        for j in range(3-i): p.box(17.4+(j+.5*i)*1.0,.5+i*1.05,-15.4,.95*1.0,1,4.4,'Gold',('#ffc93c','#ffd75e')[(i+j)%2],.16)
    return p
def practice():
    p=Part(); R,D,W_,Y='#ef4352','#8c1522','#f6f3ee','#ffc93c'; floor(p,62,-20,4,'#d8c3a5',R,r=2); p.block(0,-1,-8,61,1.66,23)
    for i in range(10): p.box(0,.36,-18.8+i*2.35,60.6,.3,2.25,'Wood',('#c99b6c','#bd8e5f','#d3a779')[i%3],.06)
    # counters with a thick wooden top, one for every booth, dividers between
    for i in range(6):
        x=(i-2.5)*10.26; p.box(x,.5,-12.6,.9,8.4,14,'Wood','#a8683c',.15); p.box(x,8.9,-12.6,1.5,.7,14.4,'Plain',R,.15); p.block(x,0,-12.6,1,10,14); p.box(x,.5,-19.4,1.7,14,1.7,'Wood','#7d4a28',.2); p.box(x,.5,3 if 0 else 1.6,1.7,13,1.7,'Wood','#7d4a28',.2); p.block(x,0,-19.4,1.7,14,1.7); p.block(x,0,1.6,1.7,14,1.7)
    for i in range(5):
        x=(i-2)*10.26; p.box(x,.5,-17.4,9.3,2.5,2.6,'Wood','#b87443',.12); p.box(x,3,-17.2,9.6,.55,3.8,'Wood','#dba56b',.16); p.block(x,0,-17.3,9.6,3.5,3.4); p.slab(plate(4,2,.4),0,.3,'Plain',W_,at=(x,1.8,-16.05),bevel=.06)
        p.box(x,.62,-10.8,4.6,.14,3.4,'Plain',D,.05); p.text(str(5-i),2.1,.35,'Plain',R,(x,1.78,-15.7)); p.box(x,12.7,-9,5,.3,.8,'Glow','#fff0d2',.06); p.box(x,13,-9,5.6,.4,1.3,'Metal',STEEL,.1)
        # sandbags on the counter ends
    # roof: two slopes of corrugated sheets on beams
    for z,y in((-20.6,14.1),(-9,17.4),(3.4,13.6)): p.box(0,y,z,63,1,1.2,'Wood','#7d4a28',.15)
    def sheet(z0,y0,z1,y1):
        n=30; w=[(-33+66*i/(6*n),.24*math.cos(i*math.pi/3)) for i in range(6*n+1)]
        p.loft([[A(x,y+q,z) for x,q in w]+[A(x,y+q-.25,z) for x,q in w[::-1]] for z,y in((z0,y0),((z0+z1)/2,(y0+y1)/2),(z1,y1))],'Roof','#c9414c',0,ang=70,grid=False,tint=lambda P,C:C*(.86+.2*np.clip((np.cos((P[:,:,:1]+33)/2.2*2*math.pi)+1)/2,0,1)))
    sheet(-23,14.4,-8.9,18.9); sheet(-9.1,18.9,6.2,14.1); p.lathe([(0,-33.7),(1.28,-33.7),(1.28,33.7),(0,33.7)],'Plain',D,18,T=Rz(90),at=(0,18.75,-9),closed=False,cap=(0,0))
    for s in(-1,1): p.slab([(-14,0),(14,0),(0,4.6)],-.4,.4,'Wood','#a8683c',T=Ry(90),at=(s*31,14.2,-8.8),bevel=.1)
    # sign on top with a target
    for x in(-15,15): p.box(x,15.5,2.2,1,6,1,'Wood','#7d4a28',.12)
    p.slab(plate(41,6.4,1.4),2.6,3.9,'Plain',D,at=(0,20.6,0),bevel=.25); p.band(plate(41,6.4,1.4),-.65,.15,3.2,4.4,'Plain',Y,.12,closed=True,at=(0,20.6,0)); sign3(p,'PRACTICE RANGE',4.5,20.6,4.5)
    for s in(-1,1):
        for r,q,c,t in((4.4,3.4,W_,.5),(3.5,2.45,R,.85),(2.55,1.5,W_,1.2),(1.6,.6,R,1.55),(.7,0,Y,1.9)): p.lathe([(q,-.5),(r,-.5),(r,t),(q,t)],'Plain',c,26,T=Rx(90),at=(s*24.4,20.4,3.2),bevel=.06) if q else p.lathe([(0,-.5),(r,-.5),(r,t),(0,t)],'Plain',c,32,T=Rx(90),at=(s*24.4,20.4,3.2),closed=False,cap=(0,0),bevel=.06)
        p.box(s*24.4,15,2.6,1,3,.8,'Wood','#7d4a28',.1)
    ammobox(p,-29,.5,-3,'#56704b',80); ammobox(p,-28.8,3.6,-3,'#6a8757',96,.75); ammobox(p,29,.5,-4,'#4b6b8f',95); barrel(p,28.8,0,'#e24b4b',.5,3.8,1.25)
    return p
def coin():
    p=Part(); Q=Rx(90); Y='#ffc93c'
    co=(0,0,0); K=lambda pr,cc,b=.12:p.lathe(pr,'Gold',cc,44,b,T=Q,at=co,closed=False,cap=(0,0)); K([(0,-1.1),(7.4,-1.1),(7.4,1.1),(6.5,1.1),(6.5,.7),(0,.7)],Y); p.lathe([(5.75,.65),(6.05,.65),(6.05,1),(5.75,1)],'Gold','#ffe28a',44,T=Q,at=co); p.slab(star(4.3),.6,1.35,'Gold','#ffe28a',at=co,bevel=.18)
    for k in range(40): T=Rz(9*k); q=T@A(0,7.42,0); p.box(co[0]+q[0],co[1]+q[1]-.17,co[2],.5,.34,2.3,'Gold','#e0a21c',.05,T)
    p.slab(star(4.3),-1.35,-.6,'Gold','#ffe28a',at=co,bevel=.18); return p
def bigstar():
    p=Part(); p.slab(star(4.4),-.8,.8,'Gold','#ffc93c',bevel=.35); p.slab(star(2.5),.8,1.2,'Plain',WH,bevel=.12); p.slab(star(2.5),-1.2,-.8,'Plain',WH,bevel=.12); return p
def balloon():
    p=Part(); K=('#ef4352','#f6f3ee','#ffb52e','#f6f3ee'); n=48; pr=[(1.6,-9.6),(3.4,-7.4),(6.2,-3.6),(8,0),(8.6,3),(8,6),(6,8.6),(3,10.1),(.2,10.5)]
    p.loft([[A(r*(1+.02*abs(math.cos(6*2*math.pi*i/n)))*math.sin(2*math.pi*i/n),y,r*(1+.02*abs(math.cos(6*2*math.pi*i/n)))*math.cos(2*math.pi*i/n)) for i in range(n)] for r,y in pr],'Cloth','#ffffff',0,ang=60,grid=False,tint=lambda P,C:np.array([H(K[int((math.degrees(math.atan2(q[0],q[2]))+360)//30)%4]) for q in P.mean(1)])[:,None]*np.ones((1,3,1)))
    p.lathe([(1.5,-10.1),(1.9,-10.1),(1.9,-9.4),(1.5,-9.4)],'Plain','#8c1522',24); p.box(0,-16.4,0,3.2,2.4,3.2,'Wood','#a8683c',.25); p.box(0,-14.2,0,3.6,.4,3.6,'Wood','#d3a779',.12)
    for x in(-1,1):
        for z in(-1,1): p.loft([[A(x*1.4+a,-14,z*1.4+b) for a,b in((-.05,-.05),(.05,-.05),(.05,.05),(-.05,.05))],[A(x*1.2+a,-9.8,z*1.2+b) for a,b in((-.05,-.05),(.05,-.05),(.05,.05),(-.05,.05))]],'Plain','#5a4632',0)
    return p
def wing(P,c): p=Part(); p.slab(P,-.03,.03,'Plain',c,T=Rx(-90),bevel=0,edge=1); return p
def bfly(): return wing([(0,-.25),(.35,-.6),(.75,-.5),(.6,-.05),(.95,.35),(.8,.75),(.4,.65),(0,.15)],'#ffffff')
def bird(): return wing([(0,-.55),(.9,-.6),(2.6,-1.0),(1.9,-.2),(1.0,.35),(0,.45)],'#ffffff')
def birdbody(): p=Part(); p.lathe([(0,-1.5),(.18,-1.2),(.34,-.2),(.3,.5),(.2,.8),(0,1.15)],'Plain','#f4f6fb',10,T=Rx(90),closed=False,cap=(0,0)); p.slab([(-.12,-1.2),(.12,-1.2),(.42,-2.1),(-.42,-2.1)],-.04,.04,'Plain','#dfe4ee',T=Rx(90)@Rx(180),bevel=0); return p
def plinth(): # foot dark, ring in any colour, top white
    p=Part(); p.lathe([(0,-.4),(5,-.4),(5,.25),(4.75,.42),(0,.42)],'Plain','#333c60',36,closed=False,cap=(0,0),bevel=.05); p.lathe([(4.0,.3),(4.72,.3),(4.62,.62),(4.1,.62)],'Ring','#ffffff',36,bevel=.05); p.lathe([(0,.35),(4.0,.35),(3.9,.7),(0,.7)],'Plain','#f4f6fb',36,closed=False,cap=(0,0),bevel=.05); return p
def stage():
    p=Part(); w,d=40,10.6
    def rr(w,z0,z1,r,k=5): return [(-w/2+r-r*math.sin(a),z0+r-r*math.cos(a)) for a in np.linspace(0,math.pi/2,k)][::1]+[(-w/2+r-r*math.cos(a),z1-r+r*math.sin(a)) for a in np.linspace(0,math.pi/2,k)]+[(w/2-r+r*math.sin(a),z1-r+r*math.cos(a)) for a in np.linspace(0,math.pi/2,k)]+[(w/2-r+r*math.cos(a),z0+r-r*math.sin(a)) for a in np.linspace(0,math.pi/2,k)]
    def slab(P,y0,y1,c,zn='Plain',b=.1): p.loft([[A(x,y,z) for x,z in P] for y in(y0,y1)],zn,c,b)
    m=rr(w,-d/2,d/2,2.2); slab(m,-.4,2.75,'#3a4468'); slab(off(np.array(m),.22),2.5,2.95,'#ffc93c','Gold'); slab(off(np.array(m),-.1),2.7,3.2,'#eef1f8'); slab(off(np.array(m),.12),.9,1.25,'#5fd0ff','Glow',0)
    for i,(z,h,c) in enumerate(((8.3,1.07,'#56618c'),(6.9,2.13,'#4a5580'))): slab(rr(28-i*1.4,2,z,1.2),-.4,h,c); slab(rr(28.3-i*1.4,2,z+.12,1.2),h-.32,h-.1,'#ffc93c','Gold',.05); p.block(0,0,(z+2)/2,28-i*1.4,h,z-2)
    p.block(0,0,0,w,3.2,d); return p
