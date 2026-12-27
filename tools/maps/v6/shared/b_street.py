"""Barriers, lamps, fences, gate."""
from lib import *
CO='#b9bbb7'; MT='#a4adb3'; DK='#39424a'
def barrier(kind=0):
    """concrete barrier 6.6 long (x), 2.1 deep, 3.4 high"""
    p=Part(); pr=[(-1.05,0),(-1.05,.55),(-.62,1.35),(-.42,3.25),(-.3,3.4),(.3,3.4),(.42,3.25),(.62,1.35),(1.05,.55),(1.05,0)]; T=Ry(90); L=3.28
    p.slab(pr,-L,L,'C',CO,T,b=.09)
    for x in(-1.7,1.7): [p.box(x,-.0,z*1.06,1.2,.42,.1,'R','#24292d',skip='z' if z>0 else 'Z') for z in(-1,1)] # lifting pockets
    for x in(-1,1): p.box(x*3.3,.6,0,.14,2.2,.3,'M','#6b747b'); p.tube([(x*2.2-.35,3.3,0),(x*2.2-.35,3.75,0),(x*2.2+.35,3.75,0),(x*2.2+.35,3.3,0)],.07,'X','#8a4e2f',5,False)
    a=math.degrees(math.atan2(.2,1.9)) # leaning side face
    for z in(-1,1):
        f=lambda x,y:A(x,y,z*(.62-.2*(y-1.35)/1.9+.07))
        if kind==0: # red and white chevrons on a board
            p.quad(f(-3.0,1.75),f(3.0,1.75),f(3.0,3.0),f(-3.0,3.0),'R','#f0efe9',(0,0,z)); h=lambda x,y:f(x,y)+A(0,0,z*.1)
            for i in range(5): x=-2.75+i*1.2; p.quad(h(x,1.75),h(x+.6,1.75),h(x+1.1,3.0) if i<4 else h(x+.9,3.0),h(x+.5,3.0),'R','#d2462c',(0,0,z))
        elif kind==1: [p.box(x,2.2,z*.6,.5,.35,.12,'G','#ffb04a') for x in(-2.2,2.2)]
    return p
def plastic(c):
    """light plastic barrier, 6.2 long, stands in line, 3.4 high"""
    p=Part(); pr=[(-.95,0),(-.95,.7),(-.5,1.2),(-.5,3.1),(-.32,3.4),(.32,3.4),(.5,3.1),(.5,1.2),(.95,.7),(.95,0)]; p.slab(pr,-3.1,3.1,'R',c,Ry(90),b=.12)
    for z in(-1,1): [p.box(x,1.35,z*.5,1.45,1.55,.14,'R',sh(c,.78),.0,skip='z' if z>0 else 'Z') for x in(-1.9,0,1.9)]; [p.box(x,0,z*.96,1.3,.35,.1,'R','#22272b',skip='z' if z>0 else 'Z') for x in(-1.6,1.6)]
    p.cyl(-1.9,3.4,0,.24,.12,'R',DK,10); return p
def mast(twin=False):
    """yard mast 24 high, arm to +x, lamp head at x 4.7"""
    p=Part(); h=24; p.box(0,0,0,2.0,.55,2.0,'C',CO,.1); [p.cyl(x,.5,z,.13,.22,'M','#d8dcde',6) for x in(-.65,.65) for z in(-.65,.65)]
    p.lathe([(.85,.55),(.85,.75),(.5,1.0),(.46,4.2),(.38,4.4),(.2,h-.2)],'M','#87929a',10,ang=20); p.box(0,1.7,.42,.5,1.5,.2,'M','#6d777f'); p.box(0,4.3,0,1.0,.24,1.0,'R','#e2b02e')
    for s in((-1,1) if twin else (1,)):
        p.tube([(0,h-1.6,0),(s*.5,h-.3,0),(s*1.9,h+.35,0),(s*3.6,h+.5,0)],.17,'M','#87929a',8); p.box(s*4.7,h+.3,0,2.7,.38,1.35,'R','#4a545c',.1); [p.box(s*4.7+q*.6,h+.66,0,.16,.18,1.0,'R','#4a545c',skip='y') for q in(-1,0,1)]; p.box(s*4.7,h+.2,0,2.1,.12,1.0,'G','#fff0c4')
    p.tube([(0,h-3.2,0),(1.2,h-.05,0)],.1,'M','#87929a',5); p.cyl(0,h-.25,0,.26,.3,'M','#c3cacd',8); return p
def shiplamp():
    p=Part(); h=24; p.box(0,0,0,1.7,.3,1.7,'R','#e8e9e4',.05); [p.box(x,.25,z,.14,1.5,.9,'R','#e8e9e4',T=Ry(a)) for x,z,a in((.65,0,90),(-.65,0,90),(0,.65,0),(0,-.65,0))]
    p.cyl(0,.3,0,.42,h*.55,'R','#e8e9e4',12); p.cyl(0,.3+h*.55,0,.28,h*.45-.3,'R','#e8e9e4',10); p.cyl(0,3.2,0,.52,.9,'R','#e2b02e',12); [p.box(-.5,1.6+i*1.5,0,.55,.1,.8,'M','#8d979d') for i in range(14)]
    p.tube([(0,h-2.2,0),(3.6,h+.35,0)],.13,'R','#e8e9e4',6); p.tube([(0,h,0),(3.8,h+.62,0)],.17,'R','#e8e9e4',7); p.box(4.7,h+.35,0,1.9,.5,1.6,'R','#39434b',.1); p.box(4.7,h+.24,0,1.5,.14,1.2,'G','#fff0c4'); [p.tube([(4.7+a,h+.5,z*.75),(4.7+a,h-.05,z*.75),(4.7+a,h-.05,-z*.75)],.04,'M','#cfd4d6',4,False) for a in(-.7,0,.7) for z in(1,)]
    p.cyl(0,h,0,.16,1.8,'M','#cfd4d6',6); return p
def woodlamp():
    p=Part(); h=24; g=np.random.default_rng(3); p.lathe([(.75,-.4),(.62,3),(.5,h*.6),(.38,h+1)],'W','#7b5638',9); p.lathe([(.38,h+1),(.5,h+1.05),(.3,h+1.5),(0,h+1.6)],'S','#f2f6fb',9)
    p.box(2.3,h-.1,0,5.8,.5,.5,'W','#8a623f',.06); p.bar((.3,h-3.2,0),(2.9,h-.05,0),.36,'W','#8a623f'); p.box(2.5,h+.4,0,5.4,.22,.62,'S','#f2f6fb',.08); [p.box(0,h-2.6+i*.32,0,1.0,.16,1.0,'M','#4b555d') for i in(0,1)]; p.box(0,3.4,.5,.9,1.2,.3,'W','#d9c08a',.03)
    p.tube([(4.7,h-.1,0),(4.7,h-.55,0)],.06,'M','#30363c',5); p.lathe([(.85,h-.95),(.3,h-.55),(0,h-.5)],'M','#30363c',8,(4.7,0,0)); p.lathe([(0,h-2.0),(.42,h-2.0),(.56,h-1.0),(0,h-1.0)],'G','#ffd58a',8,(4.7,0,0)); [p.bar((4.7+.47*math.cos(a),h-2.05,.47*math.sin(a)),(4.7+.62*math.cos(a),h-.95,.62*math.sin(a)),.08,'M','#30363c') for a in(.4,1.97,3.54,5.11)]; p.cyl(4.7,h-2.2,0,.5,.18,'M','#30363c',8); return p
def ribbon(p,a,b,w,z,c):
    a,b=A(*a),A(*b); d=un(b-a); s=un(np.cross(d,A(0,0,1)))*w/2; P=[a-s,b-s,b+s,a+s]; p.quad(*P,z,c,(0,0,1)); p.quad(*[q-A(0,0,.012) for q in P],z,sh(c,.85),(0,0,-1))
def fence(L=20,h=8,hole=False,barb=True):
    """chain fence, middle at x 0, foot y 0, posts at both ends (panels stand end to end)"""
    p=Part(); n=max(1,round(L/10)); GA='#9aa5ac'
    for i in range(n+1): x=-L/2+L*i/n; p.cyl(x,-.6,0,.2,h+.7,'M',GA,8); p.cyl(x,h+.1,0,.25,.12,'M','#c3cacd',8); p.lathe([(.55,-.3),(.55,.12),(.2,.3)],'C','#a9aaa6',8,(x,0,0)); barb and p.bar((x,h+.05,0),(x,h+1.15,.75),.12,'M',GA)
    for y in(.42,h-.1): p.tube([(-L/2,y,0),(L/2,y,0)],.1,'M',GA,6,False)
    s=1.3; H=h-.55; k=int((L+H)/s)
    for i in range(k+1):
        u=-L/2-H+i*s; x0,x1=max(u,-L/2),min(u+H,L/2)
        if x1-x0<.2 or(hole and abs((x0+x1)/2-1)<2.2): continue
        ribbon(p,(x0,.45+x0-u,.03),(x1,.45+x1-u,.03),.085,'M','#b4bcc1'); ribbon(p,(-x0,.45+x0-u,-.05),(-x1,.45+x1-u,-.05),.085,'M','#a6afb5')
    if barb: [p.tube([(-L/2,h+.05+1.1*t,.75*t),(L/2,h+.05+1.1*t,.75*t)],.045,'M','#8a949a',4,False) for t in(.35,.68,1)]; [p.box(-L/2+1+j*2,h+.05+1.1*t-.07,.75*t,.05,.28,.05,'M','#c3cacd',T=Rz(35)) for j in range(1,int(L/2),2) for t in(.35,1)]
    return p
def gate(L=20,h=8):
    """closed double gate on rollers, same line and height as the fence"""
    p=Part(); 
    for s in(-1,1):
        p.box(s*(L/2-.6),-.6,0,1.2,h+1.4,1.2,'M','#5b666f',.08); p.box(s*(L/2-.6),h+.8,0,1.5,.2,1.5,'M','#c3cacd'); a,b=s*.15,s*(L/2-1.4)
        for y in(.7,h*.5,h-.4): p.bar((a,y,0),(b,y,0),.36,'M','#7c8890')
        for x in(a+s*.16,(a+b)/2,b-s*.16): p.bar((x,.55,0),(x,h-.25,0),.26,'M','#7c8890')
        p.bar((a+s*.2,.7,0),((a+b)/2,h*.5,0),.2,'M','#7c8890'); p.bar(((a+b)/2,h*.5,0),(b-s*.2,h-.4,0),.2,'M','#7c8890'); m=int(abs(b-a)/.8); [p.bar((a+(b-a)*(j+.5)/m,.75,.0),(a+(b-a)*(j+.5)/m,h+.35,0),.1,'M','#9aa5ac') for j in range(m)]
        p.cyl(a+s*1.2,.42,-.15,.4,.3,'R','#24292d',10,'z'); p.quad(*[A(s*4.6+u*1.5,3.2+v*1.0+1,.27) for u,v in((-1,-1),(1,-1),(1,1),(-1,1))],'R','#f0efe9',(0,0,1)); p.quad(*[A(s*4.6+u*1.5,3.2+v*1.0+1,-.27) for u,v in((-1,-1),(1,-1),(1,1),(-1,1))],'R','#f0efe9',(0,0,-1)); [p.quad(*[A(s*4.6+u*1.2,4.2+v*.22,z*.36) for u,v in((-1,-1),(1,-1),(1,1),(-1,1))],'R','#d2462c',(0,0,z)) for z in(-1,1)]
    p.box(0,3.6,0,.5,.7,.5,'M','#e2b02e',.05); return p
if __name__=='__main__':
    save({'Barrier':barrier(0),'BarrierPlain':barrier(2),'BarrierLight':barrier(1),'BarrierRed':plastic('#d2462c'),'BarrierWhite':plastic('#eceeea'),'LampMast':mast(),'LampTwin':mast(True),'LampShip':shiplamp(),'Fence20':fence(),'FenceHole20':fence(hole=True),'FenceGate20':gate()},back=False); save({'LampWood':woodlamp()})
