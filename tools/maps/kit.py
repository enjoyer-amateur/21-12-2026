"""Pieces and ready-made objects. Studs. x east, z south, y up, r = turn. A ramp climbs towards its local -z."""
import math
def P(s,x,y,z,w,h,d,c,r=0,**k): return dict(s=s,x=x,y=y,z=z,w=w,h=h,d=d,c=c,r=r,**k)   # y = bottom
def box(x,z,w,d,h,c="wall",y=0,r=0,**k): return P("box",x,y,z,w,h,d,c,r,**k)
def cyl(x,z,w,h,c="metal",y=0,**k): return P("cyl",x,y,z,w,h,w,c,0,**k)
def hc(x,z,l,dia,c="metal",y=0,r=0,**k): return P("hcyl",x,y,z,l,dia,dia,c,r,**k)          # lying cylinder along local x
def ball(x,z,dia,c="metal",y=0,**k): return P("ball",x,y,z,dia,dia,dia,c,0,**k)
def ramp(x,z,w,d,h,c="path",y=0,r=0): return P("ramp",x,y,z,w,h,d,c,r)
def turn(x,z,r): a=math.radians(r); return x*math.cos(a)+z*math.sin(a),-x*math.sin(a)+z*math.cos(a)
def at(x,z,r,y,L):
    out=[]
    for p in L:
        q=dict(p); dx,dz=turn(p["x"],p["z"],r); q["x"],q["z"],q["y"],q["r"]=x+dx,z+dz,y+p["y"],(p["r"]+r)%360; out.append(q)
    return out
def up(x0,z0,y0,x1,z1,y1,w,c="path",rail=True):
    """walkway between two points; a ramp if the heights differ"""
    L=math.hypot(x1-x0,z1-z0); r=math.degrees(math.atan2(-(x1-x0),-(z1-z0))); cx,cz=(x0+x1)/2,(z0+z1)/2; h=y1-y0
    if h<0: return up(x1,z1,y1,x0,z0,y0,w,c,rail)
    if h<.01:
        o=[box(cx,cz,w,L,1.4,c,y0-1.4,r)]
        if rail: o+=at(cx,cz,r,y0,[box(s*(w/2-.3),0,.5,L,.5,"rail",2.6) for s in(-1,1)]+[box(s*(w/2-.3),t*(L/2-.6),.5,.5,2.6,"rail") for s in(-1,1) for t in(-1,0,1)])
        return o
    return [ramp(cx,cz,w,L,h,c,y0,r)]
def slab(x0,z0,x1,z1,y,holes=(),th=2,c="floor"):
    xs=sorted({x0,x1,*[v for h in holes for v in(h[0],h[2])]}); zs=sorted({z0,z1,*[v for h in holes for v in(h[1],h[3])]}); out=[]
    for a,b in zip(zs,zs[1:]):
        run=None
        for u,v in zip(xs,xs[1:]):
            ho=any(h[0]<=u and v<=h[2] and h[1]<=a and b<=h[3] for h in holes)
            if not ho: run=(run[0],v) if run else(u,v)
            if (ho or v==x1) and run: out.append(box((run[0]+run[1])/2,(a+b)/2,run[1]-run[0],b-a,th,c,y-th)); run=None
    return out
def hole_wall(w,h,c,o=0,cy=4.6,V=2.6,t=1.2):
    """wall along local x with one square bullet hole"""
    a,b=o-V/2+w/2,w/2-o-V/2
    return [box(0,0,w,t,cy-V/2,c),box(0,0,w,t,h-cy-V/2,c,cy+V/2),box(-w/2+a/2,0,a,t,V,c,cy-V/2),box(w/2-b/2,0,b,t,V,c,cy-V/2)]
def hall(x,z,w,d,h,r=0,y=0,sides="DWDW",c="wall",roof="roof",dw=12,t=1.4):
    """open building. sides N,E,S,W: D wide door, O fully open, W window band, B bullet hole, X solid"""
    L=[]
    for (px,pz,ln,rr),k in zip(((0,-d/2+t/2,w,0),(w/2-t/2,0,d-2*t,90),(0,d/2-t/2,w,0),(-w/2+t/2,0,d-2*t,90)),sides):
        if k=="O": q=[box(s*(ln/2-1),0,2,t,h,c) for s in(-1,1)]+[box(0,0,ln,t,2,c,h-2)]
        elif k=="D": e=(ln-dw)/2; q=[box(s*(dw+e)/2,0,e,t,h,c) for s in(-1,1)]+[box(0,0,dw,t,max(h-10,1),c,min(10,h-1))]
        elif k=="W": n=max(2,round(ln/14)+1); q=[box(0,0,ln,t,3.4,c),box(0,0,ln,t,h-8,c,8)]+[box(-ln/2+.6+i*(ln-1.2)/(n-1),0,1.2,t,4.6,c,3.4) for i in range(n)]
        elif k=="H": # windows left and right, wall in the middle: a fireplace stands there
            q=[box(0,0,ln,t,3.4,c),box(0,0,ln,t,h-8,c,8),box(0,0,8,t,4.6,c,3.4)]+[box(s*(ln/2-.6),0,1.2,t,4.6,c,3.4) for s in(-1,1)]
        elif k=="B": q=hole_wall(ln,h,c,t=t)
        else: q=[box(0,0,ln,t,h,c)]
        L+=at(px,pz,rr,0,q)
    if roof: L.append(box(0,0,w+2,d+2,1,roof,h,roof=True))
    return at(x,z,r,y,L)
def ladder(x,z,y0,y1,face=0):
    """Roblox truss you can climb. (x,z) = point of the edge it leans on, face = where it looks (0 = +z, 90 = +x). Its top is level with y1."""
    a=math.radians(face); return dict(s="ladder",x=x+1.04*math.sin(a),z=z+1.04*math.cos(a),y=y0,h=y1-y0,r=face,c="ladder")
def ladder_at(x,z,w,d,r,y0,y1,side="N",off=0,out=0):
    """ladder on one side of a box w x d turned by r. off = along the wall, out = how far the edge stands out"""
    lx,lz,f={"N":(off,-d/2-out,180),"S":(off,d/2+out,0),"E":(w/2+out,off,90),"W":(-w/2-out,off,-90)}[side]; dx,dz=turn(lx,lz,r); return ladder(x+dx,z+dz,y0,y1,f+r)
# --- objects -----------------------------------------------------------------
def container(x,z,r=0,c="cargo",y=0,open_=False):
    f=[box(sx*11.7,sz*4,.7,.7,9.1,"dark") for sx in(-1,1) for sz in(-1,1)]
    if not open_: return at(x,z,r,y,[box(0,0,23.4,8.4,9,c)]+f)
    return at(x,z,r,y,[box(0,-4,23.4,.5,9,c),*at(0,4,0,0,hole_wall(23.4,8.5,c,5,t=.5)),box(-11.5,0,.5,7.6,9,c),box(0,0,23.4,8.5,.5,c,8.5),box(14.4,-4.2,5.5,.4,8.6,c),box(14.4,4.2,5.5,.4,8.6,c)]+f)
def wagon(x,z,r=0,c="train",y=0):
    """passenger car, walk in through 4 side doors; bullets also fit under it"""
    L=[box(0,0,48,10,.9,"dark",1.3)]
    for s in(-1,1):
        for a,b in((-24,-17),(-11,11),(17,24)): m,l=(a+b)/2,b-a; L+=[box(m,s*4.7,l,.6,2.8,c,2.2),box(m,s*4.7,l,.6,2.4,c,8.4)]; L+=[box(a+.5+i*(l-1),s*4.7,1,.6,3.4,c,5) for i in((0,1) if l<10 else(0,.5,1))]
        L+=[box(q,s*4.7,6,.6,1,c,9.8) for q in(-14,14)]+[box(s*23.7,0,.6,8.8,8.6,c,2.2)]
    L+=[box(0,0,48.6,10.4,.8,"light",10.8,roof=True)]+[hc(a,s*3.6,1,2.2,"dark",0,90) for a in(-18,-13,13,18) for s in(-1,1)]+[box(a,b*2.6,4,1.6,1.6,"seat",2.2) for a in(-7,0,7) for b in(-1,1)]
    return at(x,z,r,y,L)
def loco(x,z,r=0,c="cargo",y=0): return at(x,z,r,y,[box(0,0,36,9,1.4,"dark",1),box(-4,0,24,7,8,c,2.4),box(13,0,8,9,11,c,2.4),box(17.2,0,.4,7,3,"glass",9),box(-4,0,20,3,1.2,"dark",10.4),hc(18.5,0,1,2,"light",4)]+[hc(a,s*3.4,1,2.6,"dark",0,90) for a in(-13,-8,8,13) for s in(-1,1)])
def tanker(x,z,r=0,c="light",y=0): return at(x,z,r,y,[box(0,0,40,8,1.2,"dark",1.4),hc(0,0,36,8.6,c,2.8),cyl(0,0,3,1.4,"dark",11.2),box(-19,0,1,8,3,"dark",2.6),box(19,0,1,8,3,"dark",2.6)]+[hc(a,s*3.4,1,2.4,"dark",0,90) for a in(-15,-10,10,15) for s in(-1,1)])
def hopper(x,z,r=0,c="rust",y=0):
    """open wagon: go in through the lowered end, bullets drop in from above"""
    return at(x,z,r,y,[box(0,0,36,9,.9,"dark",1.2),box(0,-4.3,36,.6,6,c,2.1),*at(0,4.3,0,2.1,hole_wall(36,6,c,-6,2.6,t=.6)),box(-17.7,0,.6,8,6,c,2.1),ramp(21,0,8,6,2.1,c,0,90)]+[box(a,s*4.7,.5,.4,6,"dark",2.1) for a in(-12,-4,4,12) for s in(-1,1)]+[hc(a,s*3.4,1,2.2,"dark",0,90) for a in(-13,13) for s in(-1,1)])
def flat(x,z,r=0,y=0): return at(x,z,r,y,[box(0,0,40,9,1,"dark",1.2),box(-11,0,9,6,5,"wood",2.2),box(9,1.5,7,5,4,"wood",2.2),ramp(23,0,8,6,2.2,"wood",0,90)]+[hc(a,s*3.4,1,2.2,"dark",0,90) for a in(-15,15) for s in(-1,1)])
def fuel_truck(x,z,r=0,c="light",y=0): return at(x,z,r,y,[box(0,0,26,7,1,"dark",2),hc(-3,0,18,7,c,3),box(10,0,6,7.6,6.5,"cargo",2.4),box(13.1,0,.3,6.4,2.6,"glass",5.6)]+[hc(a,s*3.4,1.2,3.4,"dark",0,90) for a in(-9,-4,9) for s in(-1,1)])
def box_truck(x,z,r=0,c="light",y=0):
    """hide in the back, ramp down behind"""
    return at(x,z,r,y,[box(-3,0,20,8,.8,"dark",2),box(-3,-3.8,20,.5,7.6,c,2.8),*at(-3,3.8,0,2.8,hole_wall(20,7.6,c,3,3.4,t=.5)),box(6.8,0,.5,7.2,7.6,c,2.8),box(-3,0,20,8,.5,c,10.4),box(10.6,0,6,7.6,6.4,"cargo2",2.2),box(13.7,0,.3,6.4,2.4,"glass",5.4),ramp(-17,0,7,8,2.8,"dark",0,-90)]+[hc(a,s*3.6,1.2,3.4,"dark",0,90) for a in(-9,9) for s in(-1,1)])
def plane(x,z,r=0,c="light",y=0,stairs=(1,1),L=92):
    """airliner: cabin floor at 10 studs, two doors with stairs, windows for bullets, walk under the wings"""
    h=L/2; q=[hc(0,0,L-6,6,c,4),box(0,0,L,11,.8,c,9.2),box(0,0,L,11.6,.7,c,18.3,roof=True),box(0,0,L-4,7,1,c,19,roof=True)]
    for s in(-1,1):
        d0,d1=(-h+14,h-20); seg=[(-h,d0-3.5),(d0+3.5,d1-3.5),(d1+3.5,h)] if stairs[0 if s<0 else 1] else [(-h,h)]
        for a,b in seg:
            m,l=(a+b)/2,b-a; q+=[box(m,s*5.4,l,.7,3.4,c,10),box(m,s*5.4,l,.7,3,c,15.3)]; n=max(2,round(l/7)+1); q+=[box(a+.9+i*(l-1.8)/(n-1),s*5.4,1.8 if n>2 else 2.4,.7,1.9,c,13.4) for i in range(n)]
        if len(seg)>1:
            for d in((d1,) if s<0 else(d0,)): q+=at(d,s*17,0 if s>0 else 180,0,[ramp(0,0,6,22,10,"stairs")])+[box(d,s*5.4,7,.7,1,c,17.3)]; 
            o=d0 if s<0 else d1; q+=[box(o,s*5.4,7,.7,8.3,c,10)]
        q+=[box(-2,s*26,17,42,1.4,c,6.6),box(-9,s*42,9,14,1.2,c,6.8),hc(6,s*20,11,5,"metal",1.7),box(-h+3,s*9,9,14,1,c,12)]
    q+=[box(-h+4,0,12,1.4,16,c,19),box(-h-.4,0,.8,11,8.4,c,10),box(h+1.5,0,3,9.6,7,c,9.6),box(h+4,0,3,7,5,c,9.6),box(h+3.2,0,2,8,2.4,"glass",14.6),box(-2,0,6,1.6,4,"dark",0),box(h-8,0,1.6,1.6,4,"dark",0)]
    q+=[box(a,(3.4 if i%2 else -3.4),2.4,3,3,"seat",10) for i,a in enumerate(range(int(-h+24),int(h-28),9))]
    return at(x,z,r,y,q)
def heli(x,z,r=0,y=0): return at(x,z,r,y,[box(0,0,13,7,6.4,"cargo2",2),box(8,0,4,6,4,"glass",2.6),box(-15,0,18,1.8,2,"cargo2",5.4),box(-23,0,3,.6,6,"cargo2",5.4),cyl(0,0,1.4,2,"dark",8.4),box(0,0,40,1.4,.3,"dark",10.4),box(0,0,1.4,40,.3,"dark",10.4)]+[box(0,s*3.4,14,.7,.7,"dark",.6) for s in(-1,1)]+[box(a,s*3.4,.5,.5,1.4,"dark",.9) for a in(-4,4) for s in(-1,1)])
def tower_legs(x,z,s,h,c="metal",y=0,step=14,t=1.8):
    q=[box(a*s/2,b*s/2,t,t,h,c) for a in(-1,1) for b in(-1,1)]
    for i in range(1,int(h//step)+1): q+=[box(0,b*s/2,s,t*.6,t*.6,c,i*step) for b in(-1,1)]+[box(a*s/2,0,t*.6,s,t*.6,c,i*step) for a in(-1,1)]
    return at(x,z,0,y,q)
def crane(x,z,h,boom,r=0,y=0,c="yellow"): return at(x,z,r,y,[box(0,0,6,6,h,c),box(boom/2-6,0,boom+12,3.4,3.4,c,h),box(-10,0,7,6,5,"dark",h-3),box(3.6,3,4,4,5,"glass",h-5),box(boom-6,0,.4,.4,h*.45,"dark",h*.55),box(boom-6,0,3,3,2,"dark",h*.55-2)])
def tank(x,z,d,h,c="light",y=0): return [cyl(x,z,d,h,c,y),cyl(x,z,d+.8,1,"dark",y+h*.33),cyl(x,z,d+.8,1,"dark",y+h*.7),cyl(x,z,d*.5,1.2,"dark",y+h)]
def pipes_over(x0,z0,x1,z1,y,n=3,c="metal"):
    L=math.hypot(x1-x0,z1-z0); r=math.degrees(math.atan2(-(z1-z0),x1-x0)); q=[hc(0,(i-(n-1)/2)*3,L,2.2,("metal","yellow","rust")[i%3],1) for i in range(n)]; k=max(2,int(L//26)+1)
    return at((x0+x1)/2,(z0+z1)/2,r,y,q)+[p for i in range(k) for p in at(x0+(x1-x0)*(i+.5)/k,z0+(z1-z0)*(i+.5)/k,r,0,[box(0,0,1.4,n*3+2,1,"dark",y),box(0,n*1.5+.6,1.4,1.4,y,"dark"),box(0,-n*1.5-.6,1.4,1.4,y,"dark")])]
def barrier(x,z,r=0,n=3,y=0): return at(x,z,r,y,[box((i-(n-1)/2)*7,0,6.4,1.8,3.4,"concrete") for i in range(n)])
def crates(x,z,r=0,y=0): return at(x,z,r,y,[box(-3,0,5.6,5.6,5.6,"wood"),box(3.2,.6,5,5,5,"wood",0,12),box(-2.4,.2,4.4,4.4,4.4,"wood",5.6,8)])
def lamp(x,z,h=22,r=0,y=0): return at(x,z,r,y,[box(0,0,1,1,h,"dark"),box(2.4,0,6,1.2,.6,"dark",h),box(4.6,0,2,1.6,.4,"lampc",h-.4)])
def rock(x,z,s=1,r=0,y=0): return at(x,z,r,y,[box(0,0,12*s,9*s,8*s,"rock"),box(3*s,3*s,8*s,8*s,5.5*s,"rock",0,30),box(-4*s,-1*s,6*s,7*s,11*s,"rock",0,-20)])
def tree(x,z,h=20,y=0): return [cyl(x,z,2.4,h*.5,"trunk",y),box(x,z,h*.62,h*.62,h*.26,"leaf",y+h*.38,20,soft=True),box(x,z,h*.46,h*.46,h*.24,"leaf",y+h*.6,50,soft=True),box(x,z,h*.26,h*.26,h*.22,"leaf",y+h*.8,10,soft=True)]
def bush(x,z,y=0): return [box(x-2.6,z,6,6,6,"leaf",y,15,soft=True),box(x+2.6,z+1,6,6.4,5.4,"leaf",y,40,soft=True),box(x,z-2.4,6.4,5.4,6.6,"leaf",y,-20,soft=True)]
def fence(x0,z0,x1,z1,y=0,h=8):
    L=math.hypot(x1-x0,z1-z0); r=math.degrees(math.atan2(-(z1-z0),x1-x0)); n=max(2,int(L//10)+1)
    return at((x0+x1)/2,(z0+z1)/2,r,y,[box(-L/2+i*L/(n-1),0,.7,.7,h,"dark") for i in range(n)]+[box(0,0,L,.3,.5,"dark",q) for q in(1.5,h/2+.6,h-.5)])
# --- hiding objects (open side = local +z) ------------------------------------
H={"crate":[(-3.6,0,.6,7,6.4,0),(3.6,0,.6,7,6.4,0),(0,-3.2,6.6,.6,2.4,0),(0,-3.2,6.6,.6,1.2,5.2),(0,0,7.8,7,.6,6.4)],
 "locker":[(-2.8,0,.5,4.4,8,0),(2.8,0,.5,4.4,8,0),(0,-2,5.2,.5,4,0),(0,-2,5.2,.5,2.4,5.6),(0,0,6.1,4.4,.5,8)],
 "tarp":[(-4.6,0,2.4,7,4,0),(4.6,0,2.4,7,4,0),(0,-2.8,6.8,1.2,3,0),(0,0,12,7.4,.4,6)],
 "pipes":[(-5.4,0,1.4,6,7.6,0),(5.4,0,1.4,6,7.6,0)],
 "barrels":[(-3.4,-1,3.2,3.2,5,0),(0,-2.6,3.2,3.2,5,0),(3.4,-1,3.2,3.2,5,0),(-4,3,3.2,3.2,5,0)],
 "vent":[(-3.4,0,.6,8,6.4,0),(3.4,0,.6,8,6.4,0),(0,0,7.4,8,.8,6.4),(0,-3.7,6.2,.5,2.2,0)],
 "rocks":[(-5.4,0,5,8,7,0),(5.4,0,5,8,6,0),(0,-3.6,7,2.6,3.4,0),(0,-.6,13,6,1.8,6.2)],"bush":[],"spot":[]}
HC=dict(crate="wood",locker="metal",tarp="tarp",pipes="dark",barrels="rust",vent="metal",rocks="rock")
def hide(k,x,z,r=0,y=0,note="",cam=None):
    q=[box(a,b,w,d,h,HC[k],yy) if k!="barrels" else cyl(a,b,w,h,"rust",yy) for a,b,w,d,h,yy in H[k]]
    if k=="pipes": q+=[hc(0,-2.6,12,2.4,"rust",0),hc(0,-2.6,12,2.4,"yellow",5.4),hc(0,-1.2,12,2,"metal",7.6)]
    o=at(x,z,r,y,q)+(bush(x,z,y) if k=="bush" else [])
    return o,dict(k=k,x=x,z=z,y=y,r=r,note=note,cam=cam)
class Map:
    def __init__(s,name,like,size,**k): s.name,s.like,s.size=name,like,size; s.P=[]; s.hides=[]; s.smokes=[]; s.areas=[]; s.routes=[]; s.views=[]; s.fall=k.get("fall",-60); s.k=k
    def add(s,*L):
        for l in L:
            if isinstance(l,dict): s.P.append(l)
            else: s.add(*l)
    def hide(s,*a,**k): o,h=hide(*a,**k); s.P+=o; s.hides.append(h)
