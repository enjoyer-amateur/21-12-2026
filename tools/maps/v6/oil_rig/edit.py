"""Oil Rig v6: same decks, bridges, routes, spawns, hides and smokes as before; every deck is rebuilt as a real place. No terrain, only the sea (m.water).
Models: src/rig.py (helpers from ../hydro_dam/src) -> models.pkl"""
import math, numpy as np, natural, v6
import kit as K, props as P1, props2 as P2, maps2 as MM
from props import mod, light, hull
nature=False
_b,_c=v6.box,v6.cyl
def _ring(r,th,y0,h,n):
    o=[]
    for i in range(n): a=2*math.pi*(i+.5)/n; c,s=math.cos(a),math.sin(a); o.append((1,np.array([c*r,y0+h/2,s*r]),np.array([[c,0,-s],[0,1,0],[s,0,c]]),np.array([th,h,2*r*math.tan(math.pi/n)*1.02])))
    return o
def _bar(a,b,w):
    a,b=np.array(a,float),np.array(b,float); d=b-a; l=np.linalg.norm(d); d/=l; e=np.cross([0,1.,0],d); e/=np.linalg.norm(e); return (1,(a+b)/2,np.stack([e,np.cross(d,e),d],1),np.array([w,w,l]))
def _brace(n0=2): # lower braces of the derrick (props.lattice: 26 wide at the foot, 9 at the top, 78 high)
    o=[]; n=9; f=lambda i:(26-17*i/n)/2
    for i in range(n0):
        p,q=f(i),f(i+1); y,Y=78*i/n,78*(i+1)/n
        for s in(-1,1): o+=[_bar((-q,Y,s*q),(q,Y,s*q),.9),_bar((s*q,Y,-q),(s*q,Y,q),.9)]; o+=[_bar((-p*(1 if i%2 else -1),y,s*p),(q*(1 if i%2 else -1),Y,s*q),.8),_bar((s*p,y,-p*(1 if i%2 else -1)),(s*q,Y,q*(1 if i%2 else -1)),.8)]
    return o
def _house(w,d,dw,code): # door leaves beside the openings
    o=[]
    for (px,pz,r,ln),q in zip(((0,-d/2+.7,180,w),(w/2-.7,0,90,d-2.8),(0,d/2-.7,0,w),(-w/2+.7,0,-90,d-2.8)),code):
        e=min(dw*.8,ln/2-dw/2-.3)
        if q=='D' and e>2.4: t=math.radians(r); c,s=math.cos(t),math.sin(t); u=dw/2+e/2+.1; o.append((1,np.array([px+c*u+s*1.0,5,pz-s*u+c*1.0]),np.array([[c,0,s],[0,1,0],[-s,0,c]]),np.array([e,9.6,.5])))
    return o
def lx(x,y,z,l,r): return (2,np.array([x,y,z],float),np.array([[0,1,0],[-1,0,0],[0,0,1.]]),np.array([2*r,l,2*r],float)) # lying cylinder along x
# solid shapes by hand (names get 'Soft' in front = no automatic boxes); most of the collision are the hull pieces in layout.py
HAND=dict(Derrick=_brace()+[_c(0,1.4,4.6),_b(0,78,0,12,3,12),_b(-7,0,8,9,4.6,4.8),_b(6.4,46,0,5,1,9)],Flare=[_b(0,90,0,7,3,7)],Helideck=[r for r in [(1,np.array([math.cos(t)*48.6,.1,math.sin(t)*48.6]),np.array([[math.cos(t),0,-math.sin(t)],[0,1,0],[math.sin(t),0,math.cos(t)]]),np.array([5,.8,12.8])) for t in np.arange(24)*math.pi/12+.13] if not any(a<math.degrees(math.atan2(r[1][2],r[1][0]))%360<b for a,b in((132,164),(216,250)))],TileA=[],TileB=[],TileC=[_b(-6,0,8,4,.15,4)],Lane=[],Grate=[],Rail12=[],Leg=[],Ship=[],FarRig=[],Tanker=[],Turbine=[],HeliTop=[],WindSock=[_c(0,14,.4)],
 Davit=[_b(-1.4,0,z,1.2,9.4,1.2) for z in(-4.6,4.6)]+[_b(4.4,1.9,0,5.4,5,12),_b(4.4,6.5,2.4,2.8,1.7,3.6),_b(-2.4,.5,0,1.6,3.3,2.6)]+[_b(2,11.4,z,7,1.6,1) for z in(-4.6,4.6)],Rafts=[],Tote=[],Basket=[],SlingLoad=[],FireMon=[_c(0,4,.8),_b(1.6,4,0,3,1.6,.8)],FuelSkid=[_b(s2*11.6,.6,s*3.4,.6,8.2,.6) for s in(-1,1) for s2 in(-1,1)]+[_b(0,8.2,s*3.4,24,.8,.6) for s in(-1,1)]+[_b(0,0,0,24,.8,7.4),lx(-3,4.4,0,15,3),_b(8.6,.8,-.4,4.4,4.6,5.4)],
 DrillFloor=[_b(0,5,-16.7,34,7,.6),_b(16.7,5,-9,.6,7,15.4),_b(12.6,5,11.6,7.2,6.6,8.4),_b(-10.5,5,-11.5,9.6,4.8,6),_c(5,5.6,3.4),_b(17,.5,-4,2.6,1.2,17)]+[_b((a+c)/2,5,(b+d)/2,max(abs(c-a),.3),3.4,max(abs(d-b),.3)) for a,b,c,d in((-16.6,16.6,-1,16.6),(-16.6,10.2,-16.6,16.6),(-16.6,-5,-16.6,1.6),(-16.6,-16,-16.6,-11),(16.6,-1.4,16.6,7))]+[(1,np.array([-22,2.7,-8]),np.array([[math.cos(.405),-math.sin(.405),0],[math.sin(.405),math.cos(.405),0],[0,0,1.]]),np.array([10.8,1,5.4]))],DrillStair=[(1,np.array([s*3.8,4.1,0]),np.array([[1,0,0],[0,math.cos(.4636),-math.sin(.4636)],[0,math.sin(.4636),math.cos(.4636)]]),np.array([.3,3.2,11])) for s in(-1,1)],DrillPipes=[],
 Separator=[_b(s*9,0,0,1.6,5,8) for s in(-1,1)]+[_b(0,0,s*3.7,30,.9,.8) for s in(-1,1)]+[_b(-1,10.1,-2.4,8,.3,2.4)]+[_c(10,12.4,1,x,0) for x in(-7,0,6)]+[_b(14,1.2,3.4,1,11,3),_b(-7.4,1.2,4.8,1.6,8,1)],StorageTank=[_c(-.1,.6,10.6),_c(26,27.4,2),_b(6,26,0,3,3,1),_b(0,.8,-11,1.4,1.4,3)]+[r for r in _ring(9.5,.3,26,3.3,18) if not(abs(r[1][0])<2.6 and r[1][2]>0)],
 Cooler=[_b(a*8.2,0,b*8.2,1.1,8.4,1.1) for a in(-1,1) for b in(-1,0,1)]+[_b(0,7.4,0,18,3.2,18),lx(0,9.2,9.6,17.4,1),_b(0,0,0,6,5.4,5)]+[_c(10.4,12.2,3.8,x,z) for x in(-4.3,4.3) for z in(-4.3,4.3)]+[_b(s*7,.5,8.6,1.3,8,2.6) for s in(-1,1)],
 OverRack=[_b(x,0,s*5.6,1.5,18,1.5) for x in(-30,-10,10,30) for s in(-1,1)]+[_b(0,13.8,0,78,2.8,9.6),_b(0,17.6,1,78,2.2,9)]+[_b(s*39.6,0,z,2.2,14.4,3) for s in(-1,1) for z in(-2.4,2.6)],HeatShield=[_b(x,0,-2,.6,5,4) for x in(-7,0,7)],PipeRun=[_b(-11,0,0,1.6,8.8,6),lx(0,2.6,0,26,1.6),lx(0,6,0,26,1.6),_b(0,8.4,-.3,26,1,3.2)],PipeLow=[_b(x,0,0,1,1.6,3.6) for x in(-10,10)]+[lx(0,2.6,0,28,1.6),_c(4,6.4,1.1),lx(0,2.6,0,4.4,2.1)],PipeEnd=[lx(2.2,2.6,0,4.6,1.6),lx(4,6,0,8,1.6)],PipeEnd1=[lx(2.2,2.6,0,4.6,1.6)],Manifold=[],
 CraneBig=[_c(0,37,3),_c(34.5,36.4,4.8),_b(-3,38,0,10.5,6.4,7),_b(3.2,38.6,3.6,4.6,4.8,3)],CraneSmall=[_c(0,26,3),_c(23.4,25.2,4.8),_b(-3,27,0,10.5,6.4,7),_b(3.2,27.6,3.6,4.6,4.8,3)],Quarters=_house(42,34,12,'WDWD')+[_b(-4,0,-7,.6,8,12),_b(-3.4,0,-8.6,1.4,7,8.4),_b(-10.6,0,10,3.6,2.4,7),_b(-15,0,10,2.4,1.4,3.6)]+[_b(0,11.6,s*17.9,44,1.8,.6) for s in(-1,1)]+[_b(s*21.9,11.6,0,.6,1.8,36) for s in(-1,1)],
 Shaker=_house(22,18,9,'WDWD')+[_b(-4+i*4.4,0,3,3.7,2.4,5.2) for i in range(3)]+[_c(12,14.4,1.1,-6,4)],PumpHouse=_house(26,22,10,'DWWB')+[_b(-7,0,q,6.4,3.8,3.4) for q in(-4,4.5)]+[_b(9,0,-7.6,5,6.7,1.8)]+[_c(12,14.5,1.2,x,-6) for x in(-8,-4.5)],ModuleA=[],ModuleB=[_c(9,13,.9,7,-1.5),_c(9,9.8,2.2,-6,0)],ModuleC=[])
HAND={k:v for k,v in HAND.items() if v is not None}
SOLID={'SoftRi'+n:b for n,b in HAND.items()}
def alias():
    for n in HAND:
        if 'Ri'+n in natural.NEW: k='SoftRi'+n; natural.NEW[k]=natural.NEW['Ri'+n]; v6.NAMES.add(k); P2.REG[k]=lambda:P2.M().box(0,0,0,1,1,1)
def edit(m):
    alias(); H_=[dict(h) for h in m.hides]; hid=[]; m.P.clear(); m.hides.clear()
    exec(compile(open(__file__.replace('edit.py','layout.py')).read(),'layout.py','exec'),{**vars(MM),**globals(),'m':m})
    m.text=(m.text[0],"Fall into the sea and the round is over for you. Every deck has gaps in its railing.")
