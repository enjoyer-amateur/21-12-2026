"""Sea containers 23.4 x 9 x 8.4 (foot y 0, long side x, doors at +x). Paint = colour of the piece."""
from lib import *
L,HH,W=23.4,9.0,8.4; RU='#8a4e2f'; MT='#a7afb7'; DK='#2c3138'
def frame(p,worn,open_=False):
    p.quad((-L/2+.3,.16,-W/2+.3),(L/2-.3,.16,-W/2+.3),(L/2-.3,.16,W/2-.3),(-L/2+.3,.16,W/2-.3),'R','#3a3f44',(0,-1,0)) if not open_ else 0
    rail='P'; k=.86; hx,hz=L/2,W/2
    for x in(-1,1):
        for z in(-1,1):
            p.box(x*(hx-.3),0,z*(hz-.3),.6,HH,.6,'P',sh('#ffffff',.86),skip='yY')
            for y in(-.02,HH-.5): p.box(x*(hx-.33),y,z*(hz-.33),.86,.6,.86,'M','#6b737c',.07 if y>0 else 0); p.box(x*(hx-.33),y+.17,z*(hz+.14),.4,.26,.08,'R','#15181c',skip='z' if z>0 else 'Z'); p.box(x*(hx+.14),y+.17,z*(hz-.33),.08,.26,.4,'R','#15181c')
    for z in(-1,1):
        p.box(0,.12,z*(hz-.22),L-1.2,.55,.4,'X' if worn>1 else 'P','#8a5a3c' if worn>1 else sh('#ffffff',.86),skip='xX'); p.box(0,HH-.42,z*(hz-.2),L-1.2,.4,.36,'P',sh('#ffffff',.92),skip='xX')
        for x in(-3.2,3.2): p.box(x,.2,z*(hz+.02),1.5,.4,.12,'R',DK,skip='z' if z>0 else 'Z') # fork pockets
def side(p,z,worn,w0=-L/2+.6,w1=L/2-.6,seed=1,two=False): lo=(('X',RU,.1,1.3) if worn==1 else ('X',RU,.3,4.2)) if worn else None; p.corr(w1-w0,HH-1.05,'P','#ffffff',Ry(0 if z>0 else 180),((w0+w1)/2,.65,z*(W/2-.1)),1.9,.36,3,lo,seed=seed+(z>0),vary=.045,two=two)
def roof(p,worn):
    p.corr(L-.7,W-.7,'P','#e9e9e9',Rx(-90),(0,HH-.12,W/2-.35),2.6,.14,3,None,seed=4,vary=.07); 
def closedend(p,worn,two=False): p.corr(W-1.2,HH-1.05,'P','#ffffff',Ry(-90),(-L/2+.1,.65,0),1.9,.36,3,('X',RU,.2,1.2) if worn else None,seed=9,two=two); p.box(-L/2+.24,.12,0,.4,.55,W-1.2,'P',sh('#ffffff',.86),skip='zZ'); p.box(-L/2+.24,HH-.42,0,.4,.4,W-1.2,'P',sh('#ffffff',.92),skip='zZ')
def leaf(p,z0,T,at,worn,seed=0):
    """one door leaf, 3.55 wide, 7.9 high, outside +z"""
    q=Part(); w,h=3.55,7.85; q.box(0,0,-.1,w,h,.2,'P','#ececec'); 
    for y in(.25,2.15,4.05,5.95): q.box(0,y,.04,w-.5,1.6,.1,'P','#ffffff' if y!=.25 or not worn else '#d9c9bb',skip='z')
    for x in(-.95,.95):
        q.tube([(x,-.15,.3),(x,h+.15,.3)],.09,'M',MT,5); [q.box(x,y,.2,.34,.28,.26,'M','#79828b') for y in(.1,2.0,h-.4)]; q.box(x+.42,3.25,.34,1.05,.17,.12,'M',MT); q.box(x+.9,3.1,.3,.18,.5,.28,'M','#5b636b')
    [q.box(z0*(w/2-.02),y,.06,.2,.45,.3,'M','#5b636b') for y in(.6,2.7,4.9,7.0)]
    if z0<0: q.box(.05,5.05,.13,1.1,.62,.1,'R','#e9edf0',skip='z'); q.box(-.2,5.36,.21,.4,.12,.1,'R','#39434d',skip='z'); q.box(.02,5.16,.21,.84,.08,.1,'R','#39434d',skip='z')
    p.add(q,at,T=T)
def doors(p,worn):
    for z in(-1,1): leaf(p,z*-1,Ry(90),(L/2-.02,.55,z*1.82),worn)
    p.box(L/2-.24,.1,0,.4,.42,W-1.2,'P',sh('#ffffff',.86),skip='zZ'); p.box(L/2-.24,HH-.5,0,.4,.48,W-1.2,'P',sh('#ffffff',.92),skip='zZ'); p.box(L/2+.03,.5,0,.12,7.9,.1,'R',DK)
def container(worn=0,kind=''):
    p=Part(); frame(p,worn); [side(p,z,worn,seed=3+worn*5) for z in(-1,1)]; roof(p,worn); closedend(p,worn); doors(p,worn)
    if kind=='band': # shipping line: light band and a round mark, painted on boards
        for z in(-1,1):
            T=Ry(0 if z>0 else 180); p.box(0,5.7,z*(W/2-.02),L-1.3,1.15,.05,'P','#ffffff',T=T); p.L[-1]
    return p
def reefer():
    p=Part(); frame(p,0)
    for z in(-1,1): p.corr(L-1.2,HH-1.05,'P','#ffffff',Ry(0 if z>0 else 180),(0,.65,z*(W/2-.1)),.97,.1,3,None,vary=.02)
    p.corr(L-.7,W-.7,'P','#eeeeee',Rx(-90),(0,HH-.12,W/2-.35),3,.08,3,None); doors(p,0); x=-L/2 # cooling unit in the front wall
    p.box(x+.35,.4,0,.5,HH-.8,W-1.2,'R','#dfe4e8',.06); p.box(x+.08,.7,0,.2,3.1,W-1.8,'R','#3a434c',.05); [p.box(x-.02,.9+i*.42,0,.12,.2,W-2.2,'M','#8b959e') for i in range(7)]
    p.lathe([(1.45,0),(1.6,0),(1.6,.22),(1.45,.22)],'R','#59636d',20,(x+.12,6.1,1.4),'x',T=Ry(180)); p.cyl(x+.09,6.1,1.4,1.45,.04,'R','#20262c',20,'x',T=Ry(180)); [p.box(x-.02,6.1-.12,1.4,.05,.24,2.7,'M','#8b959e',T=Rx(a),skip='X') for a in(0,60,120)]; p.lathe([(0,0),(.35,0),(.3,.14),(0,.14)],'M','#6a747d',10,(x+.02,6.1,1.4),'x',T=Ry(180))
    p.box(x+.05,5.1,-1.9,.1,2,1.9,'R','#c9d0d6',.04); p.box(x-.04,6.2,-1.9,.1,.6,1.2,'R','#1d2a33'); p.box(x-.12,6.35,-2.1,.1,.18,.4,'G','#7dffb2'); return p
def openbox(worn=0):
    p=Part(); frame(p,worn,True); hx,hz=L/2,W/2; T=I3; roof(p,worn); closedend(p,worn,True); w0,w1=-hx+.6,hx-.6; side(p,-1,worn,seed=5,two=True)
    # front side with the bullet window: middle x 5, y 4.6, 2.6 wide
    a,b,y0,y1=5-1.75,5+1.75,2.85,6.35; side(p,1,worn,w0,a,7,True); side(p,1,worn,b,w1,8,True)
    p.corr(b-a,y0-.65,'P','#ffffff',I3,(5,.65,hz-.1),1.9,.36,1,two=True); p.corr(b-a,HH-.4-y1,'P','#ffffff',I3,(5,y1,hz-.1),1.9,.36,1,two=True)
    for s in(-1,1): p.box(5+s*1.52,3.3,hz-.22,.45,2.6,.56,'M','#59626b',.06); p.box(5,4.6+s*1.52-.225,hz-.22,3.5,.45,.56,'M','#59626b',.06)
    # inside: plywood floor and lining sheets of steel
    p.box(0,.0,0,L-.7,.14,W-.9,'W','#8a6a48',g=6,skip='y'); [p.box(-hx+.6+i*(L-1.2)/12,.14,0,.05,.09,W-1,'W','#5d4630',skip='yxX') for i in range(1,12)]
    p.box(0,HH-.55,0,L-1,.1,W-.8,'P','#bdbdbd',g=6,skip='Yxzz'); [p.box(x,HH-.72,0,.25,.2,W-.8,'P','#a5a5a5') for x in np.linspace(-9.6,9.6,5)]
    for z in(-1,1): q=Part(); leaf(q,0,I3,(0,0,0),worn); p.add(q,(14.02,.5,z*4.2),T=Ry(0 if z>0 else 180)@np.diag([1.,1,1])); 
    for z in(-1,1): p.box(hx-.24,HH-.5,0,.4,.48,W-1.2,'P',sh('#ffffff',.92),skip='zZ') if z>0 else 0
    return p
if __name__=='__main__':
    save({'Container':container(0),'ContainerWorn':container(1),'ContainerRusty':container(2),'ContainerCool':reefer()},back=False); save({'OpenBox':openbox(0),'OpenBoxRusty':openbox(1)})
