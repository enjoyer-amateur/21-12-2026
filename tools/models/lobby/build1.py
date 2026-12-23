"""Lobby buildings. Studs, ground y=0, front +Z. p.block(...) = what you bump into."""
from forge import *
WH,INK,STEEL='#f3f6fc','#232a44','#59637f'
def floor(p,w,z0,z1,col,edge,h=.5,r=5,dark=INK):
    """flat base with round front corners, a coloured edge"""
    P=[(-w/2,z0),(w/2,z0)]+[(w/2-r+r*math.cos(a),z1-r+r*math.sin(a)) for a in np.linspace(0,math.pi/2,7)]+[(-w/2+r-r*math.sin(a),z1-r+r*math.cos(a)) for a in np.linspace(0,math.pi/2,7)]
    for d,a,b,c in((1.1,-1,h-.34,dark),(.75,h-.36,h-.17,edge),(0,-.5,h,col)): p.loft([[A(x,a,z) for x,z in off(P,d)],[A(x,b,z) for x,z in off(P,d)]],'Plain',c,.08)
    p.block(0,-1,(z0+z1)/2,w+1.6,h+1,z1-z0+1.6); return P
def bolt(p,x,y,z,r=.28,col='#c9d1e2',T=None): p.lathe([(0,.16),(r*.7,.16),(r,.05),(r,0)],'Metal',col,8,T=(np.eye(3) if T is None else T)@Rx(90),at=(x,y,z),closed=False,cap=(1,0))
def sign3(p,t,size,y,z,col=WH,out=INK,depth=1.1,T=None): p.text(t,size,depth,'Plain',col,(0,y,z),T,outline=out)
def crossmark(p,x,y,z,r,c1,c2,t=.7): # crosshair badge
    p.lathe([(r*.78,-t/2),(r,-t/2),(r,t/2),(r*.78,t/2)],'Plain',c1,36,.08,T=Rx(90),at=(x,y,z)); p.lathe([(0,-t/2),(r*.8,-t/2),(r*.8,t*.1),(0,t*.1)],'Plain',c2,36,T=Rx(90),at=(x,y,z),closed=False,cap=(0,0)); p.lathe([(0,0),(r*.17,0),(r*.17,t*.7),(0,t*.7)],'Glow','#ff5b5b',16,T=Rx(90),at=(x,y,z),closed=False,cap=(0,0))
    for a in range(4): q=Rz(90*a); p.box(*(q@A(0,r*.78,0)+A(x,y,z)-A(0,r*.32,0)),r*.17,r*.64,t*.8,'Plain',c1,.05,T=q) if 0 else p.slab([(-r*.085,r*.4),(r*.085,r*.4),(r*.085,r*1.12),(-r*.085,r*1.12)],-t*.3,t*.55,'Plain',c1,T=q,at=(x,y,z),bevel=.05)
def ammobox(p,x,y,z,c,turn=0,s=1):
    T=Ry(turn); at=lambda a,b,d:tuple(T@A(a*s,b*s,d*s)+A(x,y,z)); b=lambda a,q,d,w,h,l,co,zn='Plain',bv=.1:p.box(*at(a,q,d),w*s,h*s,l*s,zn,co,bv*s,T)
    b(0,0,0,4.4,2.3,2.8,c); b(0,2.3,0,4.6,.7,3,c); 
    for e in(-1.5,1.5): b(e,0,0,.45,3.06,3.12,STEEL,'Metal',.05)
    b(0,1.5,1.45,.9,1.1,.3,'#ffc93c','Metal',.06); p.block(*at(0,0,0),4.6*s,3*s,3*s,T)
def barrel(p,x,z,c,y=0,h=4.4,r=1.45):
    p.lathe([(0,0),(r-.12,0),(r,.12),(r,h*.3),(r+.12,h*.33),(r,h*.36),(r,h*.63),(r+.12,h*.66),(r,h*.69),(r,h-.12),(r-.12,h),(r-.2,h-.15),(0,h-.15)],'Metal',c,20,at=(x,y,z),closed=False,cap=(0,0)); p.block(x,y,z,2*r*.9,h,2*r*.9)
def armory():
    p=Part(); B,D,Y,L='#2f80f5','#16408f','#ffc93c','#8fc0ff'; floor(p,77,-23,11,'#c9d3e6',Y)
    for q in(-1,1): p.box(q*37.6,.4,-9.4,1.5,4.4,27.4,'Plain',D,.2); p.box(q*37.6,4.4,-9.4,2.1,.7,27.6,'Plain',Y,.15)
    p.box(0,.4,-15,74,2.3,15.5,'Plain','#aebbd6',.15); p.block(0,0,-15,74,2.7,15.5); p.box(0,2.3,-7.05,74.2,.42,.5,'Plain',Y,.1); p.box(0,.45,-6,60,1.15,2.4,'Plain','#93a3c6',.12); p.block(0,0,-6,60,1.6,2.4)
    # half round hall: ribbed shell, white front arch, ribs inside
    n=20; X=lambda q,r=0:arc(38.5+r,17.5+r,4,176,q,0,2.2)
    p.band(X(n),-.25,.35,-23,5,'Roof',B,.05); 
    for z in np.arange(-22,5,3.4): p.band(X(n),.3,.72,z,z+.9,'Roof',L if 0 else '#4a93fa',.1)
    p.band(X(n,.2),-1.5,1.5,4.6,7.2,'Plain',WH,.25); p.band(X(n,.2),-.55,.55,7.1,7.6,'Plain',B,.12); p.band(X(n),-1,-.3,-15.4,-14.2,'Metal',STEEL,.1); p.band(X(n),-1,-.3,-5.4,-4.2,'Metal',STEEL,.1)
    for s in(-1,1): # feet of the arch
        p.loft([[A(s*38.6+a,y,z) for a,z in((-w,-d),(w,-d),(w,d),(-w,d))] for y,w,d in((0,3.4,3.6),(3,3,3.2),(5.6,2.2,2.3))],'Plain',D,.25,at=(0,0,5.9)); p.box(s*38.6,5.4,5.9,4.7,.7,4.9,'Plain',Y,.15); p.block(s*38.6,0,5.9,6,8,6.6)
        for a,b in((-1.9,1.6),(1.9,1.6),(-1.6,4),(1.6,4)): bolt(p,s*38.6+a,b,9.5-b*.18)
        p.block(s*37.6,0,-9,1.6,14,27)
        for k,z in enumerate((-19,-9.2)): # windows in the side of the shell
            pass
    # back wall: slats, light strips, round window
    W=arc(38,17,4,176,24,0,2.2); W=[(x,y) for x,y in W]+[(-37.9,.4),(37.9,.4)]; p.slab(W,-23.4,-22.4,'Plain',D,bevel=.1); p.block(0,0,-23,76,19,1.2)
    for i in range(11):
        y=4.2+i*1.32; w=min(33.5,36.5*math.sqrt(max(.02,1-((y+1.6-2.2)/16.4)**2))-1.2); p.box(0,y,-22.1,2*w,.95,.5,'Wood','#3a5fae' if i%2 else '#3465bb',.1)
    for s in(-1,1):
        p.box(s*17.5,5.2,-21.7,.9,8.6,.5,'Metal',STEEL,.1); p.box(s*17.5,5.7,-21.4,.35,7.6,.35,'Glow','#bfe1ff',.05); p.box(s*29,5.2,-21.7,.7,5.4,.5,'Metal',STEEL,.1); p.box(s*29,5.6,-21.4,.3,4.6,.35,'Glow','#bfe1ff',.05)
    crossmark(p,0,12.2,-21.6,4.2,WH,D,.9)
    # letters in front of the arch
    p.band(arc(24,10.6,38,142,18,0,10.2),-2.7,2.7,8,9,'Plain',D,.3) if 0 else None
    p.slab([(-17.5,-3.4),(17.5,-3.4),(19.5,-1.6),(19.5,2.0),(17,3.8),(5.5,3.8),(4,5.2),(-4,5.2),(-5.5,3.8),(-17,3.8),(-19.5,2.0),(-19.5,-1.6)],7.4,8.8,'Plain',D,at=(0,20.6,0),bevel=.3); p.band([(-17.5,-3.4),(17.5,-3.4),(19.5,-1.6),(19.5,2.0),(17,3.8),(5.5,3.8),(4,5.2),(-4,5.2),(-5.5,3.8),(-17,3.8),(-19.5,2.0),(-19.5,-1.6)],-.75,.12,8.2,9.2,'Plain',Y,.12,closed=True,at=(0,20.6,0)); sign3(p,'ARMORY',7.6,20.5,9.4)
    for x in(-9,9): p.box(x,17.6,7.6,1.2,3.4,1.2,'Metal',STEEL,.1)
    # goods in the corners
    ammobox(p,-31,.5,7.4,'#56704b',12); ammobox(p,-31.4,3.6,7.3,'#6a8757',-6,.8); barrel(p,-26.4,8,'#e24b4b',.5); ammobox(p,31.4,.5,7.2,'#4b6b8f',-14); barrel(p,26.6,8.2,'#ffb52e',.5); barrel(p,28.2,5,'#3f8ff0',.5,3.6,1.2)
    return p
def pipe(p,P,r,col,zone='Metal',n=12):
    """round pipe with flanges"""
    P=curve(P,5) if len(P)>2 else np.array(P,float); t=np.gradient(P,axis=0); t/=np.linalg.norm(t,axis=1,keepdims=True); u=np.array([0,0,1.]); R=[]
    for q,d in zip(P,t): e=np.cross(d,u); e=e if np.linalg.norm(e)>.2 else np.cross(d,[0,1.,0]); e/=np.linalg.norm(e); f=np.cross(d,e); R.append([q+r*(math.cos(a)*e+math.sin(a)*f) for a in np.arange(n)*2*math.pi/n])
    p.loft(R,zone,col,0,grid=False)
    for q,d in((P[0],t[0]),(P[-1],t[-1])): e=np.cross(d,[.3,.2,1]); e/=np.linalg.norm(e); f=np.cross(d,e); p.loft([[q+d*z+r*1.35*(math.cos(a)*e+math.sin(a)*f) for a in np.arange(n)*2*math.pi/n] for z in(-.25,.25)],zone,'#e8edf7',.05,grid=False)
def bulletshape(p,L,r,at,T,shell='#e2a33a',tip='#ff7a1f',band='#8a4a12'):
    p.lathe([(0,0),(r*.86,0),(r*.96,L*.015),(r*.96,L*.05),(r*.8,L*.065),(r*.8,L*.09),(r,L*.11),(r,L*.56),(r*.93,L*.6),(0,L*.6)],'Gold',shell,32,at=at,T=T,closed=False,cap=(0,0)); p.lathe([(r*.9,L*.585),(r*.96,L*.6),(r*.96,L*.64),(r*.9,L*.655)],'Metal',band,32,at=at,T=T); q=np.linspace(0,1,9); p.lathe([(r*.9*(1-t**2.1),L*(.64+.36*t)) for t in q],'Plain',tip,32,at=at,T=T,closed=False,cap=(1,0))
def tank(p,x,z,liquid,light,frame,h=15,r=4.6,y=.5):
    p.lathe([(0,0),(r+1.3,0),(r+1.3,1),(r+.9,1.5),(r+.9,2.6),(r+.2,3.1),(0,3.1)],'Metal',frame,28,at=(x,y,z),closed=False,cap=(0,0),bevel=.08); p.lathe([(0,3),(r-.35,3),(r-.35,h-4.2),(r-1.2,h-3.8),(0,h-3.8)],'Glow',liquid,24,at=(x,y,z),closed=False,cap=(0,0)); p.lathe([(r-.1,3),(r,3),(r,h-2),(r-.1,h-2)],'Glass','#dff3ff',28,at=(x,y,z))
    p.lathe([(0,h-2.2),(r+.2,h-2.2),(r+.9,h-1.7),(r+.9,h-.6),(r*.9,h+.6),(r*.45,h+1.5),(0,h+1.7)],'Metal',frame,28,at=(x,y,z),closed=False,cap=(0,0),bevel=.08)
    for k in range(4): a=math.radians(45+90*k); c,s=math.cos(a)*(r+.35),math.sin(a)*(r+.35); p.box(x+c,y+2.6,z+s,.8,h-4.6,.8,'Metal','#f1f4fa',.12,Ry(-math.degrees(a)))
    p.lathe([(r+.35,h*.52),(r+.75,h*.52),(r+.75,h*.52+.7),(r+.35,h*.52+.7)],'Metal','#f1f4fa',28,at=(x,y,z),bevel=.06); p.block(x,y,z,2*r+1,h+1,2*r+1)
def lab():
    p=Part(); O,D,W_,Y='#ff8a1f','#9a4500',WH,'#ffd24a'; floor(p,77,-23,11,'#dfe3ec',O)
    p.box(0,.4,-15,74,2.3,15.5,'Plain','#c4cad8',.15); p.block(0,0,-15,74,2.7,15.5); p.box(0,2.3,-7.05,74.2,.42,.5,'Plain',O,.1); p.box(0,.45,-6,60,1.15,2.4,'Plain','#aab2c4',.12); p.block(0,0,-6,60,1.6,2.4)
    # back wall: white panels with round windows, gauges
    p.box(0,.4,-22.6,76,15.6,1.6,'Plain','#e8ecf5',.2); p.block(0,0,-22.6,76,16,1.6)
    for i in range(7): x=(i-3)*10.7; p.slab([(-4.9,0),(4.9,0),(4.9,10.4),(3.7,11.6),(-3.7,11.6),(-4.9,10.4)],-.1,.5,'Plain',W_ if i%2 else '#d3dae8',at=(x,3.6,-21.8),bevel=.14); p.lathe([(2.1,-.2),(2.9,-.2),(2.9,.5),(2.4,.75),(2.1,.5)],'Metal',O if i%2 else STEEL,28,T=Rx(90),at=(x,10.2,-21.2),bevel=.05); p.lathe([(0,.1),(2.15,.1)],'Glow','#ffbe6b' if i%2 else '#8fe3ff',24,T=Rx(90),at=(x,10.2,-21.2),closed=False,cap=(0,0)); [p.box(x+q,4.6,-21.2,1.1,.5,.3,'Glow',c,.05) for q,c in((-1.5,'#7dff8a'),(0,'#ffd24a'),(1.5,'#ff6a5a'))]
    for s in(-1,1):
        p.box(s*37.4,.4,-9,1.8,13.5,26,'Plain','#e8ecf5',.2); p.block(s*37.4,0,-9,1.8,14,26); p.box(s*37.4,5,-9,2.1,1,26.2,'Plain',O,.1)
        tank(p,s*37.6,8.2,'#ff9c2e','#ffd890','#5a6480'); pipe(p,[(s*37.6,16.8,8.2),(s*37.6,19.8,8.2),(s*34,21.2,7.4),(s*24,21.2,5)],.95,'#cfd6e6'); pipe(p,[(s*37.2,14,2),(s*37.2,17,-6),(s*37.2,14.5,-14)],.7,O)
    # roof: flat rounded canopy with a hex pattern of ribs
    P=[(-38.5,-23.6),(38.5,-23.6)]+[(38.5-9+9*math.cos(a),7.5-9+9*math.sin(a)) for a in np.linspace(0,math.pi/2,8)]+[(-38.5+9-9*math.sin(a),7.5-9+9*math.cos(a)) for a in np.linspace(0,math.pi/2,8)]
    for d,a,b,c in((0,15.6,17.6,W_),(.5,16.1,17.1,O),(-3,17.5,18.2,'#cdd5e6'),(-6,18.1,18.8,O)): p.loft([[A(x,a,z) for x,z in off(P,d)],[A(x,b,z) for x,z in off(P,d)]],'Roof',c,.18)
    for x in(-24,-8,8,24): p.box(x,15.2,-7,3.2,.5,18,'Glow','#fff0d2',.1)
    # the big bullet on the roof, on two cradles
    bulletshape(p,40,4.7,(-20,25.2,-8),Rz(-90))
    for x in(-12,2): p.slab([(-5,-7),(5,-7),(5.6,-1),(4.2,-1.8),(2.2,-4.4),(0,-5),(-2.2,-4.4),(-4.2,-1.8),(-5.6,-1)],-1,1,'Metal',STEEL,T=Ry(90),at=(x,25.6,-8),bevel=.15)
    p.box(0,17.4,6.6,46,6.6,1.6,'Plain',D,.5); p.band([(-22.4,.6),(22.4,.6),(22.4,6),(-22.4,6)],-.5,.2,1,1.5,'Plain',Y,.12,closed=True,at=(0,17.4,6.6)); sign3(p,'BULLET LAB',7,20.7,8.1)
    for s in(-1,1): barrel(p,s*30,8.4,'#ffb52e',.5); barrel(p,s*27.2,9,'#5a6480',.5,3.4,1.15)
    return p
if __name__=='__main__':
    import sys,lview as view,pickle,build2
    for n in sys.argv[1:]:
        q=getattr(sys.modules['__main__'],n,None) or getattr(build2,n); P=q(); D=finish(P); pickle.dump((D,P.B),open(f'/root/lo/b_{n}.pkl','wb')); print(n,{k:len(v[2]) for k,v in D.items()},sum(len(v[2]) for v in D.values()),len(P.B),flush=True); view.clear(); view.add(D); view.shot((-34,26,78),(0,10,-4),46,1000,560,f'/root/lo/v_{n}.png')
