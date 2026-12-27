"""Models of the oil rig. Names Ri..., saved into oil_rig/models.pkl"""
import sys; sys.path.insert(0,'/root/v6/hydro_dam/src')
from mk import *
from bld import industrial,walls,flatroof,beams,lamps,slide,sky,vent
from dam import rail13
from things import cab,wheel,insul
ST,ST2,ST3='#66727c','#48535d','#8d99a1'; YE='#e8b02c'; WH='#eef0ec'; OR='#e5632b'; RE='#c23b2c'; BL='#2f6c9c'; GR='#4d7d63'; DK='#2b3035'; LEG='#e0a02e'
def ring(m,x,y,z,r0,r1,t,c,ax='y',n=20,zone='R'): m.lathe([(r0,-t/2),(r1,-t/2),(r1,t/2),(r0,t/2)],c,n,(x,y,z),ax,zone)
def flange(m,p,r,ax,c=ST3,n=12): ring(m,*p,r*.6,r*1.38,.26,c,ax,n,'M'); ring(m,p[0]+(.3 if ax=='x' else 0),p[1]+(.3 if ax=='y' else 0),p[2]+(.3 if ax=='z' else 0),r*.6,r*1.38,.26,c,ax,n,'M')
def valve(m,x,y,z,r,c=RE):
    """gate valve on a pipe along x, wheel up"""
    m.lathe([(r,-r*1.3),(r*1.35,-r*.9),(r*1.35,r*.9),(r,r*1.3)],c,14,(x,y,z),'x'); m.cyl(x,y+r*.8,z,r*.55,r*1.3,c,12); m.cyl(x,y+r*2,z,.12,r*.9,ST3,8); ring(m,x,y+r*2.9,z,r*.8,r*.98,.16,DK,'y',16); [m.bar((x-r*.9*math.cos(a),y+r*2.9,z-r*.9*math.sin(a)),(x+r*.9*math.cos(a),y+r*2.9,z+r*.9*math.sin(a)),.12,DK) for a in(0,1.05,2.1)]
# --- deck -----------------------------------------------------------------------------------------------------------
def tile(kind):
    """24 x 24 of deck, top y 0: four plates with weld seams, small things; zone P gets the colour of the deck"""
    def f():
        m=K(ground=False); r=np.random.default_rng(kind+3); m.b(0,-.6,0,24,.45,24,DK,'M',0)
        for i in range(2):
            for j in range(3):
                x,z=-6+12*i,-8+8*j; xs=np.linspace(x-5.93,x+5.93,6); zs=np.linspace(z-3.93,z+3.93,5); P=np.array([[(a,-.02,b) for a in xs] for b in zs]); q=.93+.05*r.uniform(-1,1)+.09*fb(P,6,2,kind)+.07*n3(P,1.7,kind+4)-.10*np.clip(n3(P*[1,1,1],3.1,kind+9)-.25,0,1)*2; e=np.minimum(abs(abs(P[...,0]-x)-5.93),abs(abs(P[...,2]-z)-3.93))<.05; q=q-.13*e; m.sheet(P[::-1],np.repeat(np.clip(q,0,1.08)[...,None],3,2)[::-1],'P')
        for a in(-6,6):
            for b in(-4,4): ring(m,a,.02,b,.16,.42,.1,ST2,'y',10,'M')
        if kind==1: m.b(3,-.05,7.6,4,.12,1.4,ST2,'M',0); [m.b(1.2+i*.4,.05,7.6,.14,.08,1.3,DK,'M',0) for i in range(10)]
        if kind==2: m.b(-6,-.08,8,4,.14,4,ST3,'Q',0); [m.lathe([(0,0),(.16,0),(.16,.1),(0,.1)],DK,6,(-6+a*1.75,.05,8+b*1.75)) for a in(-1,1) for b in(-1,1)]; m.bar((-6.8,.16,8),(-5.2,.16,8),.12,YE)
        return m.out(2,.4,wear=0,dirt=0)
    return f
def lane():
    """12 x 5 walkway strip of diamond plate with yellow edges, .13 high"""
    m=K(); [m.b(-4+4*i,-.05,0,3.94,.18,4.4,shade(ST3,1+.05*(i-1)),'Q',0) for i in range(3)]; [m.b(0,-.05,s*2.4,12,.19,.34,YE,'R',0) for s in(-1,1)]; return m.out(2,.3,wear=.05,dirt=0)
def rail12(): return rail13()
def grate(): # 19 x 15 grating, top 0
    m=K(ground=False); [m.b(0,-1.5,s*7.2,19,1.4,.6,ST2,'M',.05) for s in(-1,1)]; [m.b(s*9.2,-1.5,0,.6,1.4,15,ST2,'M',.05) for s in(-1,1)]; m.b(0,-1.3,0,.5,1.1,15,ST2,'M',.04); m.L=6; m.b(0,-.6,0,18.6,.2,14.6,'#3a4147','M',0); m.L=0; k=22; [m.b(-9.3+18.6*(i+.5)/k,-.28,0,.34,.28,14.8,shade('#9da8ae',.94+.09*(i%2)),'M',0) for i in range(k)]; [m.b(0,-.24,z,18.6,.2,.16,'#8b969d','M',0) for z in(-4.9,0,4.9)]; return m.out(4,.5,wear=.05,dirt=0)
def leg():
    """leg 9 thick, 44.6 high from the sea floor side (y 0) up to the deck; dark and overgrown at the water (y 7)"""
    m=K(ground=False); P=[]; ys=[0,6.5,8.5,11,18,30,44.6]; a=np.linspace(0,2*math.pi,17); G=np.array([[(4.5*math.cos(t),y,4.5*math.sin(t)) for t in a] for y in ys]); C=np.array([[ (H('#39433a') if y<7.5 else H('#6d5a36') if y<10.5 else H(LEG))*(1+.10*n3(A(4*math.cos(t),y*.4,4*math.sin(t)),2.2,3)-.12*max(0,n3(A(4*math.cos(t),y*.05,4*math.sin(t)),1.3,5))) for t in a] for y in ys]); m.sheet(G,np.clip(C,0,1),'R')
    for y in(15.5,33.5): m.lathe([(4.5,-.5),(4.95,-.5),(4.95,.5),(4.5,.5)],shade(LEG,.85),16,(0,y,0)); 
    m.lathe([(4.6,41.4),(5.8,43.4),(5.8,44.6)],ST2,16,(0,0,0)); [m.tube([(4.9*math.cos(t),y0,4.9*math.sin(t)),(4.9*math.cos(t),y1,4.9*math.sin(t))],.28,c,6) for t,y0,y1,c in((.4,3,43,ST3),(.62,3,43,RE),(2.6,3,43,ST3))]; [m.b(4.85*math.cos(t),y,4.85*math.sin(t),.5,3.6,.5,'#c9cfd3','M',.05) for t in(1.2,3.6,5.4) for y in(1.6,)]; return m.out(4,.35,wear=.03,dirt=0)
# --- buildings ------------------------------------------------------------------------------------------------------
def quarters():
    """accommodation block 42x34x12, doors N and S (12), window bands E W; roof top 13"""
    m=K(); w,d,h=42,34,12
    def skin(S_,u0,u1,y0,y1,q):
        k=max(1,round((u1-u0)/3.2)); e=(u1-u0)/k
        if y1-y0>.8: [S_.b(u0+e*(i+.5),y0+.06,.74,e-.1,y1-y0-.1,.22,shade(WH,.97+.05*((i*3)%2)),'R',0) for i in range(k)]
        if y0<1: S_.b((u0+u1)/2,-.1,.8,u1-u0,1.0,.4,ST2,'M',.05)
        if y1>h-1: S_.b((u0+u1)/2,h-2.2,.84,u1-u0,1.2,.3,BL,'R',.03)
        if q=='D' and u1-u0>8 and y0<1: # round-corner cabin windows beside the doors
            for u in(u0+4,u1-4): S_.b(u,4.2,.9,3.0,2.7,.2,ST3,'M',.08); S_.b(u,4.45,.98,2.5,2.2,.14,'#33506a','R',.05); S_.b(u,7.0,1.2,3.3,.2,.9,BL,'R',.03)
    walls(m,w,d,h,'WDWD',12,WH,'R','#e6e4da',skin,ST2,leaf=slide(BL,shade(BL,.75)),lz='M')
    for a in(-1,1):
        for b in(-1,1): m.lathe([(0,-.1),(1.1,-.1),(1.1,h+.2),(0,h+.2)],WH,16,(a*(w/2-.4),0,b*(d/2-.4))); m.tube([(a*(w/2+1.0),h,b*(d/2-3)),(a*(w/2+.9),.2,b*(d/2-3))],.2,ST3,7,'M')
    m.L=5; m.b(0,-.02,0,w-1,.28,d-1,'#5f8296','L',0); m.L=0; m.b(0,.2,0,3,.16,d-4,'#c9b37a','R',0); flatroof(m,w,d,h,BL,'#7f9488','R'); m.b(0,h-.35,0,w-2,.34,d-2,'#f1efe6','L',.02); beams(m,w,d,h-.3,6,'#d5d9d6','R',.5,.5); lamps(m,[(x,z) for x in(-11,11) for z in(-7,7)],h-1.2)
    for i in range(6): m.b(-18+i*7.2,h+1.0,16.2,.5,.12,1.2,ST2,'M',0)
    m.tube([(-17,h+1.6,-14),(17,h+1.6,-14)],.22,ST3,6,'M'); [m.b(x,h+1,-14,.6,.6,.6,ST2,'M',.04) for x in(-16,-8,0,8,16)]
    # inside: mess, tv corner, partition with lockers
    m.b(-4,0,-7,.5,8,12,'#e6e4da','L',.05); m.b(-4,8,-7,.6,.3,12.2,ST2,'M',.04); [m.b(-3.4,.1,-12+i*1.7,1.3,7,1.6,('#4f7d9c','#5b88a6')[i%2],'R',.05) for i in range(5)]; [m.b(-2.72,4.2,-12.5+i*1.7,.1,.7,.14,DK,'M',0) for i in range(5)]
    m.b(-19.2,5,10,.3,3.4,5.6,DK,'R',.05); m.b(-19.02,5.2,10,.06,3,5.2,'#4f9fd0','G',0); m.b(-11,.1,10,3,1.4,7,'#8a4a3c','F',.3); m.b(-9.7,1.2,10,1,2,7,'#7c4236','F',.3); m.b(-15,.1,10,2.4,1.3,3.6,'#a87a4a','W',.06)
    m.b(8,4,-15.5,6,3.6,.14,'#e9e4d6','R',0); m.b(6,4.4,-15.42,2.4,2.8,.1,'#3f7a94','R',0); m.b(9.8,4.4,-15.42,1.6,1.2,.1,OR,'R',0); return m.out(6,.42,wear=.03,streak=.10)
def shaker():
    def ex(m): sky(m,5,-3,12,4,3); vent(m,-6,4,12,.7,1.4); [m.b(-4+i*4.4,.1,3,3.6,1.6,5,'#8d5a3c','X',.08) or m.box(-4+i*4.4,1.8,3,3.4,.5,5.4,ST3,.05,Rx(8),'M') for i in range(3)]; m.tube([(-9,1.2,.2),(9,1.2,.2)],.45,BL,10)
    return industrial(22,18,11,'WDWD',9,'#dcd9cd','#d8b04a',ST,'#7d8486',ex)
def pumphouse():
    def ex(m):
        sky(m,6,4,12,5,3); vent(m,-8,-6,12); vent(m,-4.5,-6,12)
        for x,q in((-7,-4),(-7,4.5)): m.b(x,.1,q,6.4,.7,3.4,ST2,'M',.06); m.lathe([(0,0),(1.2,0),(1.35,.3),(1.35,2.6),(1.2,2.9),(0,2.9)],BL,18,(x-3,2.1,q),'x'); m.lathe([(1.5,-.6),(1.9,-.3),(1.9,.3),(1.5,.6)],GR,18,(x+1.8,2.1,q),'x'); m.tube([(x+1.8,2.6,q),(x+1.8,8,q),(x+1.8,8.6,q-1),(x+1.8,8.6,-10.4)],.45,GR,10); flange(m,(x+1.8,5,q),.45,'y'); [m.b(x-2.8+i*.42,3.35,q,.2,.25,1.7,shade(BL,.8),'R',0) for i in range(6)]
        m.b(9,.1,-7.6,5,6.6,1.6,'#d5dad6','R',.08); [m.b(7.2+i*1.7,3.4,-6.76,1.2,2.2,.1,DK,'R',0) for i in range(3)]; [m.b(7.2+i*1.7,4.6,-6.7,.9,.5,.08,('#7dffb2','#ffcf6a','#7dffb2')[i],'G',0) for i in range(3)]
    return industrial(26,22,11,'DWWB',10,'#dcd9cd','#cf5a35',ST,'#7d8486',ex)
def module(kind):
    """equipment container 23.4 x 8.4 x 9.1. 0: work cabin with door and windows, 1: generator with louvres and exhaust, 2: store with roller door"""
    def f():
        m=K(); m.L=5; m.b(0,.4,0,23,8.2,8,'#ffffff','P',.1); m.L=0
        for a in(-1,1):
            for b in(-1,1): m.b(a*11.35,0,b*3.9,.7,9.0,.6,ST2,'M',.06); m.b(a*11.35,8.55,b*3.85,.8,.5,.75,ST3,'M',.05)
        for y,h_ in((0,.6),(8.5,.5)): [m.b(0,y,s*4.0,22.6,h_,.4,ST2,'M',.05) for s in(-1,1)]; [m.b(s*11.5,y,0,.4,h_,7.6,ST2,'M',.05) for s in(-1,1)]
        [m.b(-10.4+i*1.6,.8,s*4.02,.7,7.6,.12,'#e9ecec','P',0) for i in range(14) for s in(-1,1) if not(s>0 and ((kind==0 and i in(2,3,4,8,9,10,11)) or (kind==1 and 2<=i<=11) or (kind==2 and 3<=i<=9)))]; [m.b(s*11.52,.8,z,.12,7.6,.7,'#e9ecec','P',0) for s in(-1,1) for z in(-2.8,-1.2,.4,2)]
        if kind==0:
            m.b(-5.4,.6,4.08,3.6,7,.24,ST,'R',.05); m.b(-5.4,4.6,4.2,1.8,1.8,.1,'#33506a','R',0); m.b(-4.1,3.4,4.3,.16,.8,.24,WH,'M',0); m.b(-5.4,7.8,4.5,4.4,.2,1.4,ST2,'M',.04)
            m.b(4.8,3.4,4.08,6.6,3.2,.24,ST2,'M',.05); m.b(4.8,3.65,4.18,6.1,2.7,.12,'#33506a','R',0); [m.b(4.8+a,3.6,4.24,.18,2.8,.1,ST2,'M',0) for a in(-1.5,1.5)]; m.b(9.4,5.8,-4.5,2.6,2,1.2,WH,'R',.08); [m.b(9.4,6+i*.35,-5.13,2.2,.12,.06,ST2,'M',0) for i in range(5)]
        if kind==1:
            m.b(0,1.4,4.06,15.6,5.8,.2,ST2,'M',.04); [m.box(0,1.7+i*.62,4.2,15,.12,.5,ST3,0,Rx(35),'M') for i in range(9)]; [m.b(x,1.4,4.24,.25,5.8,.3,ST2,'M',0) for x in(-7.6,-2.6,2.6,7.6)]
            m.lathe([(.8,0),(.8,3.2),(1.0,3.2),(1.0,3.6),(.7,3.6)],ST3,14,(7,9,-1.5),'y','M'); m.tube([(7,9,-1.5),(7,12.6,-1.5),(6.2,13.4,-1.5)],.42,'#7a4a34',10,'X'); m.lathe([(0,0),(2.3,0),(2.3,.7),(2.0,.7),(2.0,.2),(0,.2)],ST2,20,(-6,9.0,0),'y','M'); [m.b(-6,9.55,0,4.2,.08,.35,DK,'M',0,Ry(a)) for a in(0,45,90,135)]; m.b(9.6,2,4.2,1.6,3.4,.4,WH,'R',.05); m.b(9.6,4,4.43,1,.7,.06,'#7dffb2','G',0)
        if kind==2: m.b(0,.6,4.02,10.4,7.6,.12,ST2,'M',.03); [m.b(0,.8+i*.62,4.12,9.8,.54,.16,shade(ST3,1+.04*(i%2)),'M',.0) for i in range(12)]; m.b(0,8.1,4.3,10.8,.8,.8,ST2,'M',.06); m.b(-7.6,2.4,4.2,2,2.6,.6,RE,'R',.06); m.b(-7.6,3.2,4.52,1.3,1,.06,WH,'R',0); ring(m,-9.6,5,4.3,.55,.95,.25,OR,'z',16)
        m.b(0,8.95,0,22.6,.12,7.6,'#eceeee','P',0); [m.b(x,9.04,0,.3,.1,7.4,ST2,'M',0) for x in(-6,0,6)] if kind!=1 else None
        m.ext([(0,.8),(-.7,-.55),(.7,-.55)],.08,'#f0c020','z',0,(-10.2 if kind else 10.2,6.6,4.14)); return m.out(4,.55,wear=.05,streak=.16)
    return f
def basket():
    """open cargo basket 23 x 7 x 4.6 with casing pipes that stick up, slings"""
    m=K(); [m.b(0,0,s*3.4,23,.6,.62,OR,'R',.05) for s in(-1,1)]; m.b(0,.3,0,22.6,.3,6.6,WO_,'W',0); [m.b(-11.2+i*4.48,.3,s*3.4,.45,3.6,.45,OR,'R',.04) for i in range(6) for s in(-1,1)]; [m.b(0,y,s*3.4,23,.4,.35,OR,'R',.04) for y in(1.9,3.6) for s in(-1,1)]; [m.b(s*11.2,y,0,.4,.5,6.8,OR,'R',.04) for s in(-1,1) for y in(.3,1.9,3.6)]
    r=np.random.default_rng(2)
    for row,k in enumerate((5,4,5)): [pipe_(m,(-10.8+r.uniform(-.2,.4),1.2+row*1.12,(i-(k-1)/2)*1.24),21.4,.57,shade('#7f8a90',r.uniform(.85,1.1))) for i in range(k)]
    [m.tube([(s*11,4,z),(s*3,6.4,0)],.09,DK,5) for s in(-1,1) for z in(-3.2,3.2)]; return m.out(3,.55,wear=.05)
WO_='#a8814f'
def pipe_(m,p,l,r,c,cap=RE): # pipe along x with thread protectors
    m.lathe([(r*.72,0),(r,0),(r,l),(r*.72,l)],c,10,p,'x','M'); m.lathe([(r*.72,-.02),(r*1.12,-.02),(r*1.12,.9),(r*.98,.9)],cap,10,p,'x'); m.lathe([(r*.98,l-.9),(r*1.12,l-.9),(r*1.12,l+.02),(r*.72,l+.02)],BL,10,p,'x'); [m.lathe([(0,0),(r*.74,0)],'#1a1d20',10,(p[0]+a,p[1],p[2]),'x') for a in(.12,l-.12)]
def tote(): # chemical tank in a frame 4.4 x 4.4 x 5
    m=K(); [m.b(a*2.0,0,b*2.0,.35,4.9,.35,ST3,'M',.04) for a in(-1,1) for b in(-1,1)]; [m.b(0,y,s*2.0,3.7,.22,.22,ST3,'M',0) or m.b(s*2.0,y,0,.22,.22,3.7,ST3,'M',0) for s in(-1,1) for y in(.2,4.55)]; m.b(0,.6,0,3.5,3.5,3.5,'#e4e8e0','P',.45); m.cyl(0,4.1,0,.6,.35,BL,12); m.b(0,1.8,1.85,1.7,1.2,.1,WH,'R',0); m.b(-.4,2.1,1.92,.7,.7,.06,OR,'R',0); m.lathe([(0,0),(.3,0),(.3,.5),(0,.5)],RE,8,(1.1,.9,1.7),'z'); return m.out(2,.55,wear=.04)
def rafts():
    """three life raft drums on cradles, 12 long, 3.4 deep, 4 high"""
    m=K(); 
    for i in range(3): x=-4+i*4; [m.b(x+a,0,0,.4,1.6,3,YE,'R',.04) for a in(-1.1,1.1)]; m.lathe([(0,-1.75),(1.2,-1.7),(1.35,-1.5),(1.35,1.5),(1.2,1.7),(0,1.75)],WH,18,(x,2.5,0),'x'); [ring(m,x+a,2.5,0,1.3,1.42,.22,OR,'x',18) for a in(-.8,.8)]; m.b(x,2.2,1.38,1.2,.8,.06,OR,'R',0)
    return m.out(2.5,.55)
def davit():
    """lifeboat hangs outside of the edge: deck edge at x 0, sea at +x. boat 14 long along z"""
    m=K(ground=False)
    for z in(-4.6,4.6): m.b(-1.6,0,z,3.4,.5,1.4,ST2,'M',.06); m.b(-1.4,.4,z,1.1,9,1.0,WH,'R',.1); m.tube([(-1.4,8.6,z),(-1.0,11,z),(.8,12.6,z),(3.4,13,z),(5.0,12.6,z)],.5,WH,10); m.bar((-1.4,3,z),(1.6,12.4,z),.4,WH); [m.cylm((4.4+a,12.6,z),(4.4+a,8.0,z*.92),.07,DK,5) for a in(-.2,.2)]; ring(m,4.4,12.3,z,.1,.5,.3,ST2,'z',12)
    m.b(-2.4,.5,0,1.6,2.2,2.6,ST,'R',.1); m.lathe([(0,-1.1),(.7,-1.1),(.7,1.1),(0,1.1)],YE,12,(-2.4,3.1,0),'z')
    X=np.linspace(-7,7,13); P=[]; 
    for t in X:
        u=abs(t)/7; w=2.7*(1-u**3.2)**.6+.02; lo=1.9-.0+1.2*u**4; hi=7.0-1.1*u**2.6-1.2*u**9; md=4.2; a=np.linspace(-math.pi/2,1.5*math.pi,19); P.append([(4.4+w*np.sign(math.cos(q))*abs(math.cos(q))**.62,md+((hi-md) if math.sin(q)>0 else (md-lo))*np.sign(math.sin(q))*abs(math.sin(q))**.85,t) for q in a])
    m.sheet(np.array(P),H(OR)*np.ones((13,19,1)),'R'); m.b(4.4,6.5,2.4,2.8,1.7,3.6,OR,'R',.5); m.b(4.4,7.1,4.24,2.2,.8,.1,'#27323c','R',0); [m.b(4.4+s*1.42,7.1,2.4,.1,.8,2.6,'#27323c','R',0) for s in(-1,1)]; [m.tube([(4.4+s*(2.66*(1-(abs(t)/7)**3.2)**.6+.1),4.2,t) for t in X[1:-1]],.17,WH,6) for s in(-1,1)]; [m.b(4.4+s*2.62,5.0,z,.1,.7,1.3,'#27323c','R',0) for s in(-1,1) for z in(-3.4,-1.2,1.0)]; m.b(4.4,2.2,-6.4,.3,1.4,1.4,ST2,'M',.05)
    return m.out(3,.5,wear=.03,dirt=0)
# --- cranes -----------------------------------------------------------------------------------------------------------
def pedcrane(h,boom):
    """offshore crane: round pedestal, slewing house with cabin, boom of lattice that points up along +x"""
    def f():
        m=K(); hp=h*.62; m.L=6; m.lathe([(0,0),(3.8,0),(3.8,1.0),(2.9,2.2),(2.7,hp),(3.6,hp+1.4),(3.6,hp+2.2),(0,hp+2.2)],YE,26); m.L=0; [m.lathe([(2.72,y),(2.95,y),(2.95,y+.5),(2.72,y+.5)],shade(YE,.8),26,(0,0,0)) for y in(hp*.35,hp*.7)]
        for i in range(int(hp/1.3)): m.b(-3.25,1.2+i*1.3,0,.16,.16,1.5,ST2,'M',0)
        [m.b(-3.25,.8,s*.8,.2,hp-1,.2,ST2,'M',0) for s in(-1,1)]; y=hp+2.2
        m.lathe([(2.9,0),(4.8,0),(4.8,.3),(2.9,.3)],ST3,26,(0,hp-1.4,0),'y','Q'); P=[(4.6*math.cos(a),4.6*math.sin(a)) for a in np.linspace(0,2*math.pi,17)]; [m.tube([(x,hp-1.1+q,z) for x,z in P],.1,YE,5) for q in(1.6,3)]; [m.tube([(x,hp-1.1,z),(x,hp+1.9,z)],.1,YE,5) for x,z in P[::2]]
        m.b(-2.4,y,0,11,1.0,7,ST2,'M',.12); m.L=5; m.b(-4.6,y+1,0,6,5,6.4,WH,'R',.2); m.L=0; m.b(-4.6,y+1.4,3.26,4.6,3.6,.12,ST3,'M',0); [m.b(-4.6,y+1.7+i*.5,3.36,4.4,.16,.1,ST2,'M',0) for i in range(6)]; m.b(-7.9,y+1.2,0,1.2,3.6,5.4,DK,'R',.2)
        m.ext([(1.0,y+.6),(4.6,y+.6),(5.4,y+2.4),(4.9,y+5.2),(1.0,y+5.2)],3,YE,'z',.12,(0,0,3.6)); m.ext([(4.75,y+1.2),(5.5,y+2.45),(5.05,y+4.8),(4.6,y+4.8),(4.4,y+1.2)],2.7,'#33506a','z',0,(0,0,3.6)); m.b(3.2,y+2.2,5.12,2.4,2.4,.1,'#33506a','R',0)
        ay=y+h*.34; [m.bar((-5,y+1,s*2),(-2.2,ay,s*.9),.6,YE) for s in(-1,1)]; [m.bar((1.4,y+1,s*2),(-2.2,ay,s*.9),.6,YE) for s in(-1,1)]; m.b(-2.2,ay-.3,0,1,1,2.6,ST2,'M',.1)
        tip=A(boom,y+1.6+boom*.30,0); m.lattice((2.6,y+1.6,0),tuple(tip),2.6,1.3,max(6,round(boom/7)),.36,YE,(0,1,0)); m.b(tip[0],tip[1]-1,0,2.4,1.4,1.6,YE,'R',.1); [m.cylm((-2.2,ay+.3,s*.7),tuple(tip+A(-1,.8,s*.4)),.1,DK,5) for s in(-1,1)]; m.lathe([(0,-1.2),(.9,-1.2),(.9,1.2),(0,1.2)],ST,14,(-2.6,y+2,0),'z','M')
        hk=tip[1]-boom*.30*.62; [m.cylm((tip[0],tip[1]-.6,s*.4),(tip[0],hk,s*.4),.09,DK,5) for s in(-1,1)]; m.b(tip[0],hk-1.6,0,1.1,1.8,1.3,RE,'R',.15); m.tube([(tip[0],hk-1.6,0),(tip[0],hk-2.3,0),(tip[0]+.6,hk-2.7,0),(tip[0]+.5,hk-3.3,0),(tip[0]-.2,hk-3.4,0),(tip[0]-.6,hk-2.9,0)],.22,ST2,7); m.b(tip[0],tip[1]+.5,0,.4,.5,.4,'#ff5a4a','G',.08)
        return m.out(4,.5,wear=.05,dirt=.1,streak=.06)
    return f
# --- drilling ------------------------------------------------------------------------------------------------------------
def drillfloor():
    """34 x 34 floor, top y 5, solid sides with doors, two stairs (south x 6, west z 6), driller's cabin, wind walls, pipe ramp to the west"""
    m=K(); m.L=6; m.b(0,0,0,33,4.2,33,'#8c4a34','R',.1); m.L=0; m.b(0,4.1,0,34,.7,34,ST2,'M',.08)
    for i in range(6):
        for j in range(6):
            if (i,j) in((2,2),(3,2),(2,3),(3,3)): continue
            m.b(-14.15+5.66*i,4.7,-14.15+5.66*j,5.58,.3,5.58,shade(ST3,.95+.07*((i*5+j*3)%3)/2),'Q',0)
    m.b(0,4.66,0,11.2,.3,11.2,'#6a4a3a','R',0); ring(m,0,5.0,0,1.6,3.4,.4,YE,'y',28); ring(m,0,5.1,0,.7,1.6,.5,ST2,'y',20,'M')
    for s in(-1,1):
        [m.b(x,.2,s*16.6,.7,4,.5,'#7c402c','R',.04) for x in range(-15,16,6)]; [m.b(s*16.6,.2,z,.5,4,.7,'#7c402c','R',.04) for z in range(-15,16,6)]
    m.b(9,.2,16.6,3.4,3.8,.4,ST2,'M',.05); [m.b(-9+i*1.1,1,16.7,.5,2.4,.2,DK,'M',0) for i in range(5)]; m.tube([(16.8,1,-12),(18,1,-12),(18,1,4),(16.8,1,4)],.5,BL,10)
    # wind walls north and east with frame
    for a,b in((-16.6,-6),(-6,5),(5,16.6)): m.b((a+b)/2,5,-16.7,b-a-.2,6.4,.3,'#d9dcd6','Y',.03); [m.b(a+(b-a)*(i+.5)/8,5.1,-16.5,.5,6.2,.14,'#c6cac4','Y',0) for i in range(8)]
    [m.b(x,5,-16.6,.5,7,.6,RE,'R',.05) for x in(-16.6,-6,5,16.6)]; m.b(0,11.4,-16.6,33.8,.4,.7,RE,'R',.05); m.b(16.7,5,-9,.3,6.4,15,'#d9dcd6','Y',.03); [m.b(16.7,5,z,.6,7,.5,RE,'R',.05) for z in(-9,-1.4)]
    # driller's cabin in the southeast corner
    m.b(12.6,5,11.6,7,2.4,8,WH,'R',.12); m.b(12.6,7.3,11.6,6.4,3.4,7.4,'#a9c8d4','V',.03); [m.b(12.6+a*3.3,7.2,11.6+b*3.8,.4,3.7,.4,ST2,'M',.04) for a in(-1,1) for b in(-1,0,1)]; m.b(12.6,10.8,11.6,8,.6,9,WH,'R',.12); m.b(12,7.3,11.6,2,1.5,4,DK,'R',.1); [m.b(11,8.4,10.4+i*1.2,.1,.8,1,('#4fb0e0','#7dffb2','#ffcf6a')[i],'G',0) for i in range(3)]
    # draw works
    m.b(-10.5,5,-11.5,8,.6,6,ST2,'M',.06); m.lathe([(0,-2.4),(2.2,-2.4),(2.2,-2),(1.5,-2),(1.5,2),(2.2,2),(2.2,2.4),(0,2.4)],BL,22,(-11,7.6,-11.5),'x'); m.b(-7,5.5,-11.5,1.8,3.6,3.4,BL,'R',.2); m.b(-14.6,5.5,-11.5,1.4,3.2,3,YE,'R',.15)
    # ramp for the pipes to the west
    m.ext([(-17,4.6),(-17,5.0),(-27,.7),(-27,.2)],5,ST,'z',.04,(0,0,-8),zone='M'); [m.ext([(-17,5.0),(-17,5.7),(-27,1.4),(-27,.7)],.4,YE,'z',.03,(0,0,-8+s*2.5)) for s in(-1,1)]
    # railings
    m.rail((-16.6,16.6),(-1,16.6),5,3.4,YE,5); m.rail((9,16.6),(9.2,16.6),5,3.4,YE,5); m.rail((-16.6,10.2),(-16.6,16.6),5,3.4,YE,5); m.rail((-16.6,-5),(-16.6,1.6),5,3.4,YE,5); m.rail((-16.6,-16),(-16.6,-11),5,3.4,YE,5); m.rail((16.6,-1.4),(16.6,7),5,3.4,YE,5)
    return m.out(6,.55,wear=.07,streak=.12)
def drillstair():
    """8 wide, rises 5 over 10: foot at z +5 (y 0), top z -5 (y 5)"""
    m=K(); [m.ext([(5.2,0),(5.2,.5),(-5,5.0),(-5,4.0),(4.0,0)],.4,ST2,'x',.04,(s*3.8,0,0),zone='M') for s in(-1,1)]; n=8; [m.b(0,5*(i+1)/n-.25,5-10*(i+.5)/n,7.3,.25,1.3,ST3,'Q',0) or m.b(0,5*(i+1)/n-.1,5-10*(i+.05)/n,7.3,.12,.16,YE,'R',0) for i in range(n)]
    for s in(-1,1): [m.tube([(s*3.8,q,5),(s*3.8,5+q,-5)],.14,YE,6) for q in(1.8,3.4)]; [m.tube([(s*3.8,2.5-z/2,z),(s*3.8,2.5-z/2+3.4,z)],.14,YE,6) for z in(5,0,-5)]
    return m.out(3,.5)
def drillpipes():
    """rack 30 x 16 with drill pipes in three rows, stops at the ends"""
    m=K(); r=np.random.default_rng(4); [m.b(x,0,0,1,1,16.4,ST2,'M',.06) for x in(-11,0,11)]; [m.b(x,1,s*8,.7,5.4,.6,YE,'R',.05) for x in(-11,0,11) for s in(-1,1)]
    for row in range(3): [pipe_(m,(-14.6+r.uniform(-.25,.25),1.75+row*1.42,-6.9+i*1.53+(.7 if row%2 else 0)),29,.7,shade('#8b979d',r.uniform(.8,1.08)),(RE,YE,GR)[row]) for i in range(10-row%2)]; row<2 and [m.b(x,2.42+row*1.42,0,.8,.12,15,WO_,'W',0) for x in(-8,8)]
    return m.out(3,.35,wear=.06)
# --- process ------------------------------------------------------------------------------------------------------------------
def separator():
    """30 x 8 lying vessel on a skid, 10.5 high; zone P = its colour"""
    m=K(); r=4.0; y=6.4; m.b(0,0,s*3.6 if 0 else 0,30,.9,.8,ST2,'M',.06); [m.b(0,0,s*3.7,30,.9,.8,ST2,'M',.06) for s in(-1,1)]; [m.b(x,0,0,.8,.8,8,ST2,'M',.05) for x in(-14.6,-5,5,14.6)]; P=[(0,0)]+[(r*math.sin(a),2.6*(1-math.cos(a))) for a in np.linspace(.25,math.pi/2,7)]+[(r,6),(r,10),(r,14.6),(r,19),(r,24)]; P+=[(a,29.4-b) for a,b in P[7::-1]]; m.L=0; m.lathe(P,'#f4f6f4',36,(-14.7,y,0),'x','P')
    for x in(-9,9): m.ext([(-3.6,.8),(3.6,.8),(3.9,4.4),(2.6,3.4),(0,2.9),(-2.6,3.4),(-3.9,4.4)],1.4,ST2,'x',.06,(x,0,0),zone='M')
    for x in(-12,-4,4,12): ring(m,x,y,0,r-.02,r+.09,.35,'#c5cbc9','x',36)
    m.b(1.5,3,3.95,8,1.7,.1,WH,'R',0) if 0 else None
    for x,h_ in((-7,1.6),(0,1.2),(6,1.6)): m.lathe([(0,r-.2),(.7,r-.2),(.7,r+h_),(1.1,r+h_),(1.1,r+h_+.35),(0,r+h_+.35)],ST3,14,(x,y,0),'y','M')
    m.tube([(6,y+r+1.8,0),(6,y+r+2.6,0),(7,y+r+3.2,0),(13,y+r+3.2,0),(14,y+r+2.6,0),(14,y+r+1.4,1.5),(14,2,4.6),(14,1.2,4.6)],.5,YE,10); valve(m,10,y+r+3.2,0,.5); m.tube([(-7,y+r+1.8,0),(-7,y+r+2.5,.6),(-7,y+r+2.5,3.4),(-7,y+1,4.8),(-7,1.4,4.8),(-10,1.4,4.8)],.4,GR,10)
    # platform with ladder and gauges
    m.b(-1,y+r-.3,-2.4,8,.25,2.4,ST3,'Q',0); m.rail((-5,-3.5),(3,-3.5),y+r,2.8,YE,4); [m.b(3.2,1+i*1.2,-4.4,.16,.16,1.6,ST2,'M',0) for i in range(9)]; [m.b(3.2,1,-4.4+s*.8,.2,y+r+1.6,.2,ST2,'M',0) for s in(-1,1)]
    m.b(-13,3.6,4.4,.5,4,.5,WH,'R',.05); m.b(-13,3.9,4.68,.25,3.2,.06,'#4fb0e0','G',0); [m.lathe([(0,0),(.55,0),(.55,.2),(0,.2)],WH,12,(-11.4+i*1.5,5.4,4.0),'z') for i in(0,1)]; return m.out(4,.5,wear=.04,streak=.10,dirt=.15)
def storagetank():
    """tank 20 thick, 26 high, smooth, stairs of rungs come from the map ladder at z +"""
    m=K(); r=10; m.lathe([(0,-.1),(r+.6,-.1),(r+.6,.5),(r,.8),(r,5),(r,10),(r,15),(r,20),(r,25.3),(r-.3,25.8),(r*.6,26.0),(0,26.2)],'#f4f6f4',44,zone='P')
    for y in(5,10.1,15.2,20.3): m.lathe([(r-.02,y),(r+.10,y),(r+.10,y+.22),(r-.02,y+.22)],'#c5cbc9',44)
    m.lathe([(r+.02,16.4),(r+.07,16.4),(r+.07,19),(r+.02,19)],BL,44); m.lathe([(r+.02,.8),(r+.05,.8),(r+.05,3.4),(r+.02,3.4)],ST2,44)
    P=[(r-.5)*A(math.cos(a),0,math.sin(a)) for a in np.linspace(math.pi/2+.28,math.pi/2+2*math.pi-.28,25)]; [m.tube([tuple(p+A(0,26+q,0)) for p in P],.12,YE,5) for q in(1.7,3.2)]; [m.tube([tuple(p+A(0,25.8,0)),tuple(p+A(0,29.2,0))],.12,YE,5) for p in P[::2]]
    m.cyl(0,26,0,1.4,.7,ST2,16); m.tube([(5,26,0),(5,28,0),(5.5,28.7,0),(6.6,28.7,0),(7,28,0)],.35,ST3,8); m.lathe([(0,0),(1.6,0),(1.6,.4),(0,.4)],ST3,18,(-r-.3,3.2,0),'x','M'); m.tube([(0,1.4,-r-.4),(0,1.4,-r-2)],.6,GR,10); flange(m,(0,1.4,-r-1.2),.6,'z'); [m.tube([(r*1.01*math.cos(a),25,r*1.01*math.sin(a)),(r*1.04*math.cos(a),25,r*1.04*math.sin(a)),(r*1.04*math.cos(a),.6,r*1.04*math.sin(a))],.2,RE,6) for a in(-.7,)]
    return m.out(5,.5,wear=.035,streak=.16,dirt=.12)
def cooler():
    """bank of air coolers 18 x 18, 12 high: walkable under it"""
    m=K(); [m.b(a*8.2,0,b*8.2,1,8,1,ST2,'M',.06) for a in(-1,1) for b in(-1,0,1)]; [m.b(0,7.4,b*8.2,18,.9,1,ST2,'M',.06) for b in(-1,0,1)]; [m.b(a*8.2,7.4,0,1,.9,18,ST2,'M',.06) for a in(-1,1)]; [m.bar((a*8.2,1,-8),(a*8.2,7.4,0),.35,ST2,'M') for a in(-1,1)]
    m.b(0,8.3,0,17.6,2.2,17.6,'#dfe3e0','R',.1); [m.b(s*8.86,8.7,-8+i*1.0,.14,1.4,.5,ST3,'M',0) for s in(-1,1) for i in range(17)]
    for x in(-4.3,4.3):
        for z in(-4.3,4.3): m.lathe([(3.9,0),(3.6,1.5),(3.75,1.7),(3.4,1.7),(3.4,.2)],WH,24,(x,10.4,z)); m.lathe([(0,.5),(3.4,.5)],DK,24,(x,10.4,z)); [m.b(x,11.1,z,6.4,.08,.7,ST3,'M',0,Ry(a+x)) for a in(0,45,90,135)]; m.cyl(x,11.0,z,.6,.5,ST2,10)
    m.lathe([(0,-8.6),(.9,-8.6),(.9,8.6),(0,8.6)],BL,14,(0,9.2,9.6),'x'); m.tube([(-7,9.2,9.6),(-7,5,9.6),(-7,1.4,9.6),(-7,1.4,6)],.6,BL,10); m.tube([(7,9.2,9.6),(7,5,9.6),(7,1.4,9.6),(7,1.4,6)],.6,GR,10); m.b(0,0,0,6,5,5,ST,'R',.15); m.b(0,5,0,3,.5,3,ST2,'M',.05); m.b(1,2.2,2.56,3,1.8,.1,DK,'R',0); m.b(1,2.6,2.63,1.2,.7,.05,'#7dffb2','G',0); return m.out(4,.5,wear=.04,streak=.1)
def overrack():
    """pipe rack 80 long (x), y 14 for the lower side of the pipes: 4 portals, 5 pipes that go down at both ends"""
    m=K(); 
    for i in range(4): x=-30+20*i; [m.b(x,0,s*5.6,1.3,14.4,1.3,ST2,'M',.08) for s in(-1,1)]; m.b(x,13.2,0,1.3,1.0,12.4,ST2,'M',.08); m.b(x,17.6,0,1,.7,12.4,ST2,'M',.08); [m.b(x,14,s*5.6,1,4,1,ST2,'M',.06) for s in(-1,1)]; [m.b(x,-.05,s*5.6,2.6,.5,2.6,ST3,'M',.05) for s in(-1,1)]; [m.bar((x,9.5,s*5.4),(x,13.4,s*2.2),.5,ST2,'M') for s in(-1,1)]
    for z,r,c,y in((-3.6,1.05,ST3,15.2),(-.9,1.05,YE,15.2),(1.6,.8,RE,15),(3.6,.6,GR,14.8),(-2.6,.6,BL,18.9),(0,.8,ST3,19.1),(2.8,.7,'#d5d9d6',19.0)):
        e=39.6 if y<17 else 36; m.tube([(-e,1,z),(-e,y-2,z),(-e+.6,y-.6,z),(-e+2,y,z)]+[(e-2,y,z),(e-.6,y-.6,z),(e,y-2,z),(e,1,z)],r,c,10); [flange(m,(x,y,z),r,'x') for x in(-20,1,22)]; [flange(m,(s*e,4.4,z),r,'y') for s in(-1,1)]; [m.b(s*e,-.05,z,r*3,.9,r*3,ST2,'M',.05) for s in(-1,1)]
    valve(m,-10,15.2,-.9,1.05,RE); valve(m,12,15,1.6,.8,YE); m.b(0,18.0,5.0,79,.3,1.6,ST3,'M',0); [m.tube([(-39,18.5+.0,4.6+i*.4),(39,18.5,4.6+i*.4)],.16,(DK,OR,DK)[i],5) for i in range(3)]; return m.out(4,.5,wear=.05,dirt=.1,streak=.05)
def heatshield(): # 14 x 9 wall with struts, shiny
    m=K(); [m.b(-6+i*2.4,0.2,0,2.3,8.8,.25,shade('#c9cfd2',.95+.05*(i%2)),'M',.03) for i in range(6)]; [m.b(x,0,-.5,.6,9.4,.6,ST2,'M',.05) for x in(-7,0,7)]; [m.bar((x,7,-.6),(x,.3,-4),.4,ST2,'M') for x in(-7,0,7)]; m.b(0,9,-.2,15,.4,1,YE,'R',.05); return m.out(3,.5,wear=.05,streak=.2)
# --- pipe deck ------------------------------------------------------------------------------------------------------------------
def piperun(): # 26 long: two pipes 3 thick (middle y 1.6 and 5.1) as on the old deck, three thin ones, frames
    m=K(); 
    for y,c in((2.6,RE),(6.0,YE)): m.lathe([(1.5,-13),(1.5,13)],c,18,(0,y,0),'x'); [ring(m,x,y,0,1.2,2.0,.35,shade(c,.75),'x',18) for x in(5.8,6.25)]; ring(m,-7,y,0,1.45,1.62,.5,ST3,'x',18,'M')
    for s in(-1,1): [m.b(-11,0,s*2.2,.8,8.6,.6,ST2,'M',.05)]; 
    [m.b(-11,y,0,.8,.7,5,ST2,'M',.05) for y in(.35,3.85,7.9)]; [m.tube([(-13,8.9,z),(13,8.9,z)],r,c,8) for z,r,c in((-1.5,.4,BL),(-.3,.3,GR),(.9,.45,ST3))]; [m.b(x,8.55,-.2,.4,.9,3.6,ST2,'M',0) for x in(-11,)]; m.b(-11,0,0,1.6,.3,6,ST3,'M',.03); return m.out(4,.55,wear=.05,dirt=.1,streak=.06)
def pipelow(): # 28 long single big pipe on saddles with a valve
    m=K(); m.lathe([(1.5,-14),(1.5,14)],'#aeb8bd',18,(0,2.6,0),'x'); [ring(m,x,2.6,0,1.2,2.05,.35,ST3,'x',18,'M') for x in(-4.2,-3.75,4.2,3.75)]; m.lathe([(1.5,-2.2),(2.1,-1.5),(2.1,1.5),(1.5,2.2)],BL,18,(0,2.6,0),'x'); m.cyl(0,4.2,0,.8,1.6,BL,12); ring(m,0,6.3,0,1.1,1.36,.2,RE,'y',18); [m.bar((-1.2*math.cos(a),6.3,-1.2*math.sin(a)),(1.2*math.cos(a),6.3,1.2*math.sin(a)),.14,RE) for a in(0,1.05,2.1)]; m.cyl(0,5.7,0,.16,.7,ST3,8); [m.b(x,0,0,1,1.5,3.6,ST2,'M',.06) for x in(-10,10)]; [ring(m,x,2.6,0,1.48,1.62,.8,ST2,'x',18,'M') for x in(-10,10)]; return m.out(3,.55,wear=.05,streak=.08)
def pipeend(): # pipes of 'piperun' bend down through the deck edge: origin at the end of the run, goes +x
    m=K(ground=False); [m.tube([(-.2,y,0),(1.6,y,0),(2.9,y-.5,0),(3.5+q,y-1.8,0),(3.5+q,-22,0)],1.5,c,16) for y,c,q in((2.6,RE,0),(6.0,YE,3.4))]; [ring(m,.6,y,0,1.2,2.05,.35,ST3,'x',18,'M') for y in(2.6,6)]; return m.out(4,.45,wear=.05,dirt=0)
def pipeend1(): m=K(ground=False); m.tube([(-.2,2.6,0),(1.6,2.6,0),(2.9,2.1,0),(3.5,.8,0),(3.5,-22,0)],1.5,'#aeb8bd',16); ring(m,.6,2.6,0,1.2,2.05,.35,ST3,'x',18,'M'); return m.out(4,.45,dirt=0)
def manifold():
    """valve stand 5.4 wide, 8 high (cover on the pipe deck)"""
    m=K(); m.b(0,0,0,5.4,.5,5,ST2,'M',.06); [m.b(a*2.3,.4,b*2.1,.4,7.4,.4,ST3,'M',0) for a in(-1,1) for b in(-1,1)]; m.b(0,7.6,0,5.2,.4,4.8,ST3,'M',.05)
    for i,(x,c) in enumerate(((-1.5,RE),(0,YE),(1.5,GR))): m.tube([(x,.4,0),(x,7.4,0)],.5,c,10); valve_y=2.2+i*1.5; m.lathe([(.5,-.7),(.85,-.4),(.85,.4),(.5,.7)],shade(c,.8),12,(x,valve_y,0)); m.cylm((x,valve_y,0),(x,valve_y,2.2),.14,ST3,8); ring(m,x,valve_y,2.25,.5,.66,.14,DK,'z',14); [flange(m,(x,y,0),.5,'y') for y in(1.0,6.2)]
    m.tube([(-1.5,1.6,-.2),(1.5,1.6,-.2)],.35,ST3,8); m.b(0,4.2,-1.9,4,3,.5,WH,'R',.06); [m.lathe([(0,0),(.4,0),(.4,.14),(0,.14)],DK,10,(-1.2+i*1.2,5.8,-2.3),'z') for i in range(3)]; return m.out(3,.55,wear=.05)
# --- helideck -------------------------------------------------------------------------------------------------------------------
def helitop():
    """round deck, radius 46, top y 0: green paint with white ring and H, landing circle, lights, drain"""
    m=K(ground=False); R_=[(0,4),(4,8),(8,12),(12,16),(16,20),(20,24.4)]; 
    def annulus(r0,r1,c,k=1,n=72,seed=1):
        a=np.linspace(0,2*np.pi,n+1); q=max(2,int((r1-r0)/3)+1); P=np.array([[(r*math.cos(t),-.02,r*math.sin(t)) for t in a] for r in np.linspace(r0,r1,q)]); C=H(c)*(1+.07*fb(P,9,3,seed)+.05*n3(P,2.3,seed+3)-.10*np.clip(n3(P*[1,1,1],4,seed+5)-.3,0,1)*2)[...,None]; m.sheet(P[::-1],np.clip(C,0,1)[::-1],'R')
    B_=[(.05,'#55806a'),(24.4,'#f0c23a'),(27.4,'#55806a'),(42.6,'#eceee8'),(44.2,'#5d6870'),(46,None)]; rr=[];cc=[]
    for (r0,c),(r1,_) in zip(B_,B_[1:]): # one sheet, colours change exactly at the rings
        k=max(2,int((r1-r0)/5)+2); q=np.linspace(r0,r1,k); q[0]+=.004; q[-1]-=.004; rr+=list(q); cc+=[H(c)]*k
    a=np.linspace(0,2*np.pi,61); P=np.array([[(r*math.cos(t),-.02,r*math.sin(t)) for t in a] for r in rr]); C=np.array([[c]*61 for c in cc])*(1+.07*fb(P,9,3,1)+.05*n3(P,2.3,4)-.10*np.clip(n3(P,4,6)-.3,0,1)*2)[...,None]; m.sheet(P[::-1],np.clip(C,0,1)[::-1],'R'); m.lathe([(46,-.02),(46.2,-.3),(46.2,-2.4),(0,-2.4)],ST2,60)
    for w,d,x,z in((3,20,-7,0),(3,20,7,0),(11,3,0,0)): m.b(x,-.06,z,w,.26,d,'#eceee8','R',0)
    for a in np.arange(20)*math.pi/10: m.lathe([(0,0),(.45,0),(.4,.25),(.2,.42),(0,.45)],'#8dffb0',8,(43.4*math.cos(a),0,43.4*math.sin(a)),'y','G')
    for a in np.arange(8)*math.pi/4+.2: ring(m,33*math.cos(a),.03,33*math.sin(a),.2,.55,.1,ST2,'y',10,'M')
    return m.out(3,.3,wear=0,dirt=0)
def windsock(): m=K(); m.cyl(0,0,0,.6,.4,ST2,12); [m.lathe([(.2,i*3),(.2,i*3+3)],(RE,WH)[i%2],8,(0,0,0)) for i in range(5)]; [m.lathe([(1.0-.13*i,i*1.5),(1.0-.13*(i+1),i*1.5+1.5)],(OR,WH)[i%2],12,(.2,14,0),None,'F',40,Rz(-72)) if 0 else m.lathe([(1.0-.13*i,i*1.5),(1.0-.13*(i+1),i*1.5+1.5)],(OR,WH)[i%2],12,(.2+0,14.2-i*0,0),'x','F') for i in range(5)]; return m.out(2,.3)
def fuelskid():
    """helicopter fuel: tank in a frame, pump, hose reel; 24 x 7.6 x 9"""
    m=K(); m.b(0,0,0,24,.8,7.4,ST2,'M',.08); m.lathe([(0,0),(1.8,.3),(2.7,1.2),(3.0,2.4),(3.0,12.6),(2.7,13.8),(1.8,14.7),(0,15)],WH,26,(-10.6,4.4,0),'x'); [m.b(x,.8,0,1,2,6,ST2,'M',.06) for x in(-8,2)]; [ring(m,x,4.4,0,2.98,3.08,.4,BL,'x',26) for x in(-6,-1,1.6)]; [m.b(a*11.6,.6,b*3.4,.5,8.2,.5,YE,'R',.05) for a in(-1,1) for b in(-1,1)]; [m.b(0,8.4,b*3.4,23.6,.5,.5,YE,'R',.05) for b in(-1,1)]; [m.b(a*11.6,8.4,0,.5,.5,7,YE,'R',.05) for a in(-1,1)]
    m.b(8.6,.8,-1.2,4,4.4,3.6,RE,'R',.12); m.b(8.6,2.6,.66,2.6,1.6,.1,WH,'R',0); [ring(m,8.4,2.7,z,.3,1.7,.2,ST2,'z',20) for z in(1.4,3.0)]; m.lathe([(0,-.7),(1.3,-.7),(1.3,.7),(0,.7)],DK,18,(8.4,2.7,2.2),'z'); m.tube([(8.4,4,2.2),(10.4,3.2,3.4),(11,.6,4.4),(9,.2,5.6),(6,.2,5.4)],.2,DK,7); m.b(-2,3.8,3.0,6,1.6,.1,RE,'R',0) if 0 else None; m.ext([(0,1),(1,0),(0,-1),(-1,0)],.08,OR,'z',0,(-3.6,4.6,3.04)); m.cyl(-3,7.2,0,.8,.8,ST3,12); return m.out(3,.5,wear=.04)
def firemon(): m=K(); m.b(0,0,0,3,.4,3,ST2,'M',.05); m.cyl(0,.4,0,.5,2.6,RE,12); m.b(0,3,0,1.2,1.0,1.2,RE,'R',.15); m.tube([(0,3.6,0),(.6,4.2,0),(3.0,5.2,0)],.32,RE,10); m.lathe([(.3,0),(.55,.9),(.4,.9)],ST2,10,(3.0,5.2,0),None if 0 else 'x'); ring(m,-.9,3.6,0,.4,.55,.14,DK,'x',12); return m.out(2,.5)
def slingload(): # crates and bags under a net 23 x 8 x 7
    m=K(); r=np.random.default_rng(9); m.b(0,0,0,22,.5,7.6,WO_,'W',.05)
    for i in range(6):
        x=-9+i*3.6; h=r.uniform(3,6); m.b(x,.5,r.uniform(-.5,.5),3.2,h,6,('#d5d9d2','#b98a52','#4d7f9a','#c7b48a','#8f9a62','#c96a3a')[i],('F','W','R','F','F','R')[i],.25 if i!=1 else .08); m.b(x,.5+h*.45,0,3.26,.2,6.9,DK,'F',0); m.b(x,.5,0,.25,h+.06,6.6 if h>4 else 6.3,DK,'F',0)
    [ring(m,10.4,1.4,z,.5,1.2,.5,DK,'x',14) for z in(-2,1)]; return m.out(3,.55,wear=.06)
# --- far things -----------------------------------------------------------------------------------------------------------------
def ship():
    """supply ship 112 long (x), 24 wide, water line y 0"""
    m=K(ground=False); X=[-56,-54,-30,0,24,40,50,56]; W=[10.8,11.6,12,12,12,10,6,.6]; T=[7,7,7,7,7.4,10,12.5,14.4]; P=[]
    for x,w,t in zip(X,W,T): b=w*(.94 if x<30 else .7 if x<45 else .35); P.append([(x,t,-w),(x-(1 if x>45 else 0),1.6,-(w+b)/2),(x-(3 if x>45 else 0),-4,-b),(x-(3 if x>45 else 0),-4,b),(x-(1 if x>45 else 0),1.6,(w+b)/2),(x,t,w)])
    P=np.array(P,float); C=np.array([[H('#b5392c') if j in(2,3) else H('#22507a')*(1 if j in(0,5) else .9) for j in range(6)] for _ in X]); m.sheet(P,C,'R',False); m.ext([(-10.8,-4),(10.8,-4),(11.6,7),(-11.6,7)],.6,'#22507a','x',0,(-56,0,0)); m.b(-14,5.4,0,83,.6,22.8,GR,'R',0); [m.b(-14,6,s*11.6,84,2.4,.5,'#22507a','R',.05) for s in(-1,1)]; m.ext([(27,5.9),(40,9.5),(55,13.6),(55,13.2),(27,5.4)],.2,GR,'z',0) if 0 else None
    dk=np.array([[(x,t-.4,s*w*.96) for s in(-1,1)] for x,w,t in zip(X[4:],W[4:],T[4:])]); m.sheet(dk,H(GR)*np.ones((4,2,1)),'R',True)
    m.L=8; m.b(36,8,0,16,8,17,WH,'R',.2); m.b(36,16,0,13,6,15,WH,'R',.2); m.b(38,22,0,10,6,16,WH,'R',.25); m.L=0; m.b(43.1,24,0,.2,3,15,'#27384a','R',0); [m.b(38,24,s*8.06,9.4,3,.14,'#27384a','R',0) for s in(-1,1)]; m.b(33,24,0,.2,3,14,'#27384a','R',0); m.b(38,28,0,11,.6,17,OR,'R',.1); m.lattice((36,28,0),(36,42,0),2.4,1,4,.25,WH); m.b(36,38,0,.6,.6,7,WH,'R',.05); m.lathe([(0,0),(1.6,0),(1.8,1),(1.2,2.2),(0,2.6)],WH,14,(41,28.4,3)); [m.b(31+i*3.4,10.6,s*8.56,1.6,1.8,.14,'#27384a','R',0) for i in range(4) for s in(-1,1)]; [m.b(31.4+i*3.4,17.6,s*7.56,1.6,1.8,.14,'#27384a','R',0) for i in range(3) for s in(-1,1)]; [m.b(28.6,8,s*6,3,14,3,OR,'R',.3) for s in(-1,1)]
    r=np.random.default_rng(3)
    for i in range(9): x=-48+(i%5)*14.5; z=-6 if i<5 else 6; h=r.choice([8,8,5]); m.b(x,6,z,12.4 if h==8 else 9,h,7.6,('#c4553a','#3a6d94','#d9a42c','#8d979c','#4d7d63')[r.integers(5)],'R',.1)
    for i in range(5): m.lathe([(0,0),(1.3,0),(1.3,24),(0,24)],'#8b979d',10,(-50,7.4+(i>2)*2.4,-1.8+(i%3)*2.7-7 if 0 else (-2.7+(i%3)*2.7+(1.3 if i>2 else 0))),'x','M') if 0 else None
    return m.out(6,.45,wear=.03,streak=.06,dirt=0)
def farrig():
    """another platform far away, 150 wide, water line y 0"""
    m=K(ground=False,ao=False); m.plain=True; c='#8d7a55'; d='#6b757d'; [m.b(x,-4,z,9,44,9,c,'R',0) for x in(-40,0,40) for z in(-22,22)]; [m.bar((a,2,s*22),(a+40,36,s*22),2,c) for a in(-40,0) for s in(-1,1)]; m.b(0,38,0,110,5,62,d,'R',0); m.b(-30,43,0,40,18,46,'#c9cdca','R',0); m.b(-30,61,0,46,2,46,'#5d7d6c','R',0); m.b(18,43,8,34,10,34,'#b98a4a','R',0); m.b(14,53,4,20,8,20,d,'R',0); m.lattice((6,43,-14),(6,122,-14),18,6,7,1.6,'#a8553c'); m.lattice((44,43,20),(96,84,40),7,3,7,1.1,'#a6afb5',(0,1,0)); [m.cyl(x,43,-18,6,16,'#d5d9d6',10,b=0) for x in(28,42)]; m.lattice((-48,43,26),(-48,70,26),5,5,3,1,YE); m.lattice((-48,70,26),(-6,88,30),4,2,6,.9,YE,(0,1,0)); return m.out(3,0,wear=.03,dirt=0)
def tanker():
    m=K(ground=False,ao=False); m.ext([(-150,-6),(140,-6),(160,16),(160,20),(-155,14),(-155,2)],46,'#7a2f28','z',0); m.b(-20,13,0,250,3,46.4,'#a84a3a','R',0); m.b(-128,14,0,34,34,40,'#dfe1da','R',0); m.b(-120,48,0,20,8,46,'#dfe1da','R',0); m.b(-109.8,50,0,.4,4,44,'#2b3a48','R',0); m.b(-138,48,0,12,16,12,'#c4553a','R',0); [m.b(x,16,0,4,6,40,'#c9c4b4','R',0) for x in(-70,-30,10,50,90)]; m.tube([(-100,20,0),(120,20,0)],1.5,'#c9c4b4',6); m.lattice((10,16,8),(10,46,8),4,2,3,1,'#c9c4b4'); m.b(148,18,0,10,8,26,'#a84a3a','R',0); return m.out(3,0,wear=.03,dirt=0)
def turbine():
    m=K(ground=False,ao=False); m.lathe([(5,-4),(5,20),(4,24),(2.4,150)],WH,12); m.b(0,150,0,9,7,14,WH,'R',.8); [m.ext([(0,0),(3.4,8),(2.6,20),(.6,78),(-.6,78),(-1.6,12)],1,WH,'z',0,(0,153.5,8.6),T=Rz(20+120*i)) for i in range(3)]; m.lathe([(0,0),(2.6,0),(1.4,3),(0,3.6)],WH,10,(0,153.5,7),'z'); return m.out(3,0,dirt=0)
def old(n): return lambda:P2.REG[n]().done() # models of version 5 that stay, with collision by hand
import props2 as P2
if __name__=='__main__':
    F=dict(Derrick=old('Derrick'),Flare=old('Flare'),Helideck=old('Helideck'),TileA=tile(0),TileB=tile(1),TileC=tile(2),Lane=lane,Rail12=rail12,Grate=grate,Leg=leg,Quarters=quarters,Shaker=shaker,PumpHouse=pumphouse,ModuleA=module(0),ModuleB=module(1),ModuleC=module(2),Basket=basket,Tote=tote,Rafts=rafts,Davit=davit,CraneBig=pedcrane(58,80),CraneSmall=pedcrane(40,46),DrillFloor=drillfloor,DrillStair=drillstair,DrillPipes=drillpipes,Separator=separator,StorageTank=storagetank,Cooler=cooler,OverRack=overrack,HeatShield=heatshield,PipeRun=piperun,PipeLow=pipelow,PipeEnd=pipeend,PipeEnd1=pipeend1,Manifold=manifold,HeliTop=helitop,WindSock=windsock,FuelSkid=fuelskid,FireMon=firemon,SlingLoad=slingload,Ship=ship,FarRig=farrig,Tanker=tanker,Turbine=turbine)
    want=[a for a in sys.argv[1:]] or list(F); [save('oil_rig',{'Ri'+n:F[n]()}) for n in want]
