"""Things that belong to a place: furniture, machines, goods. All with the size (w, h, d) they get. Front = +z, long side along x (turned by itself if d > w)."""
from props import *
SCR='#0f2a3a'; STEEL='#a9b4bf'; CART='#b98a57'
def kindof(name,f):
    def make(w,h,d,**k):
        def g():
            m=M(); L_,s,t=(w,d,0) if w>=d else (d,w,90); q=M(); f(q,L_,h,s,**k); m.merge(q,(0,0,0),t); return m
        return reg(f'{name}{w:g}x{h:g}x{d:g}'+''.join(str(v) for v in k.values()),g)
    KIND[name]=make; return make
KIND={}
def gen(m,w,h,d):
    b=h-1.1; m.box(0,0,0,w,.5,d*.9,DARK,.08); m.box(0,.5,0,w-.6,b-.5,d-.5,'#d9a62e',.22); m.box(0,b,0,w-.3,.3,d-.2,'#e9c25a',.12)
    for s in(-1,1):
        for i in range(2): x=(-.3+i*.42)*w; m.box(x,.95,s*(d/2-.22),w*.36,b-1.5,.14,'#e5b440',.06); m.box(x+w*.14,b*.5,s*(d/2-.1),.14,.7,.16,DARK,.04); [m.box(x,1.15+j*.32,s*(d/2-.13),w*.24,.14,.1,'#7a5c1b',.02) for j in range(4)]
        m.box(s*(w/2-.28),.9,0,.14,b-1.3,d*.72,'#2b313a',.04); [m.box(s*(w/2-.2),1.05+j*(b-1.6)/7,0,.1,.16,d*.68,STEEL,.02) for j in range(7)]
    m.box(w*.3,b*.62,d/2-.12,w*.13,b*.22,.12,'#20262e',.04); m.box(w*.3,b*.7,d/2-.05,w*.09,b*.08,.06,'#7dffb2',.02,None,'G'); m.cyl(-w*.28,b+.25,0,.28,.85,'#59626e',12); m.cyl(-w*.28,b+1,0,.36,.12,DARK,12); m.cyl(w*.1,b+.25,d*.2,.3,.25,'#d9502e',12); [m.tube([(x,b+.2,-.25),(x,b+.55,0),(x,b+.2,.25)],.07,DARK,6) for x in(-w*.42,w*.42)]
kindof('Generator',gen)
def power(m,w,h,d):
    n=max(1,round(w/2.1)); q=w/n; m.box(0,0,0,w,.35,d,'#3b434e',.06); m.box(0,.35,0,w-.06,h-.8,d-.3,'#c4ccd3',.08); m.box(0,h-.45,0,w,.25,d-.1,'#8d98a3',.06)
    for i in range(n):
        x=-w/2+q*(i+.5)
        for s in((1,-1) if d>2.6 else (1,)):
            z=s*(d/2-.12); m.box(x,.6,z,q-.16,h-1.25,.16,'#dbe1e6',.05); m.box(x+q*.34,h*.42,z+s*.1,.12,.8,.12,DARK,.03); [m.box(x,.8+j*.24,z+s*.07,q*.55,.1,.06,'#6e7986',.01) for j in range(3)]
            m.box(x-q*.12,h*.7,z+s*.08,q*.42,h*.1,.06,'#20262e',.02); [m.box(x-q*.22+j*q*.16,h*.62,z+s*.09,.14,.14,.08,c,.03,None,'G') for j,c in enumerate(('#6dffa2','#ffd36a','#ff7a5a'))]
            if i%2==0: m.ext([(0,.34),(-.32,-.24),(.32,-.24)],.05,'#f0c020','z',.01,(x-q*.08,h*.5,z+s*.12))
    m.box(0,h-.2,0,w*.98,.2,d*.4,'#59626e',.04); [m.tube([(-w/2+.1,h+.02,a),(w/2-.1,h+.02,a)],.09,c,6) for a,c in((-.2,'#d9502e'),(0,'#2a2f38'),(.2,'#2f6fae'))]
kindof('Switchgear',power)
def onpallet(m,w,d,x=0,z=0,y=0):
    [m.box(x+a*(w/2-.3),y,z,.5,.4,d,shade(WOOD,.82),.04) for a in(-1,0,1)]; n=max(3,round(d/.9)); [m.box(x,y+.4,z-d/2+d*(i+.5)/n,w,.16,d/n-.14,shade(WOOD,.95+.08*(i%2)),.03) for i in range(n)]
def goods(m,x,z,w,h,d,y=0,seed=1,c=CART):
    """boxes on a pallet with straps"""
    onpallet(m,w,d,x,z,y); r=np.random.default_rng(seed); a=max(1,round(w/2.2)); b=max(1,round(d/2.2)); n=max(1,round((h-.6)/1.7)); hh=(h-.56)/n
    for k in range(n):
        for i in range(a):
            for j in range(b):
                q=(w-.3)/a; e=(d-.3)/b; f=r.uniform(.88,1.1); px,pz=x-w/2+.15+q*(i+.5),z-d/2+.15+e*(j+.5); m.box(px,y+.56+k*hh,pz,q-.06,hh-.05,e-.06,shade(c,f),.09); m.box(px,y+.56+k*hh+hh*.42,pz,q*.3,hh*.12,e-.02,shade('#e8d3a2',f),.02)
    [m.box(x+s*w*.22,y+.5,z,.16,h-.44,d+.02,'#2f6fae',.03) for s in(-1,1)]
def pallet(m,w,h,d): n=max(1,round(w/5.4)); [goods(m,-w/2+w*(i+.5)/n,0,w/n-.5,h-(.9 if i%2 and h>3 else 0),d-.3,0,i+3) for i in range(n)]
kindof('Goods',pallet)
def bench_(m,w,h,d):
    t=min(h,3.2); m.box(0,t-.3,0,w,.3,d,'#9c6b3b',.07); [m.box(a*(w/2-.4),0,b*(d/2-.35),.32,t-.3,.32,'#4b5563',.05) for a in(-1,1) for b in(-1,1)]; m.box(0,.7,0,w-.7,.14,d-.5,'#59626e',.04)
    m.box(w*.28,.85,0,w*.3,t-1.2,d-.7,'#b5362b',.08); [m.box(w*.28,1+j*(t-1.5)/3,d/2-.33,w*.27,(t-1.6)/3,.08,'#c9483b',.03) for j in range(3)]; [m.box(w*.28,1.3+j*(t-1.5)/3,d/2-.26,w*.12,.08,.1,STEEL,.02) for j in range(3)]
    m.box(-w*.12,.85,0,1.6,.9,1.1,'#2f6fae',.1); m.box(-w*.3,.85,.1,1.3,.7,1.2,CART,.05)
    m.box(-w*.36,t,.35,.9,.55,.7,'#3f6d8a',.1); m.box(-w*.36,t+.3,.85,.8,.4,.3,'#3f6d8a',.05); m.cyl(-w*.36,t+.35,1,.07,.5,STEEL,8,'z'); m.box(w*.1,t,.1,1.7,.7,.8,'#b5362b',.1); m.tube([(w*.1-.5,t+.7,.1),(w*.1-.4,t+1,.1),(w*.1+.4,t+1,.1),(w*.1+.5,t+.7,.1)],.06,DARK,6)
    if h>4.2:
        m.box(0,t+.3,-d/2+.12,w-.3,h-t-.3,.16,'#6f7c74',.04)
        for i in range(max(3,int(w/1.5))): x=-w/2+.9+i*1.45; k=i%4; y=t+1; (m.box(x,y,-d/2+.26,.13,1.1,.1,STEEL,.03),m.box(x,y+1,-d/2+.26,.5,.28,.14,DARK,.04)) if k==0 else (m.lathe([(.2,-.04),(.32,-.04),(.32,.04),(.2,.04)],STEEL,12,(x,y+1,-d/2+.28),'z'),m.box(x,y-.1,-d/2+.26,.16,.9,.08,STEEL,.02)) if k==1 else (m.box(x,y+.6,-d/2+.26,.1,.8,.08,STEEL,.02),m.box(x,y,-d/2+.26,.22,.6,.16,'#d9a62e',.05)) if k==2 else m.ext([(0,0),(1,.1),(1,.7),(0,.35)],.05,STEEL,'z',.01,(x-.4,y+.3,-d/2+.26))
kindof('Workbench',bench_)
def console(m,w,h,d):
    t=2.7; m.ext([(-d/2,0),(d/2-.5,0),(d/2-.5,1.9),(d/2,2.3),(d/2,2.6),(-d/2+d*.35,3.1),(-d/2,3.1)],w,'#7b8894','x',.08) if d>=2 else None
    n=max(1,round(w/2.4))
    for i in range(n):
        x=-w/2+w*(i+.5)/n; m.box(x,3.1,-d*.3,w/n-.5,1.5,.3,'#2b313a',.06); m.box(x,3.22,-d*.3+.14,w/n-.75,1.25,.08,('#3fb6e8','#48d597','#3fb6e8','#f0b64a')[i%4],.02,None,'G'); m.box(x,2.98,d*.12,w/n-.9,.1,.6,'#23272f',.02,Rx(14)); [m.cyl(x-w/n*.3+j*.34,2.62+0,d*.36,.09,.16,c,8,b=.02) for j,c in enumerate(('#d9502e','#f0b64a','#48d597','#e9edf2'))]
        m.box(x,.4,d/2-.5,w/n-.4,1.3,.1,'#8d9aa6',.03)
kindof('Desk',console)
def table(m,w,h,d):
    t=2.6; L_=min(w,7); m.box(0,t-.22,0,L_*.74,.22,d*.66,'#a8743f',.08); [m.box(a*L_*.32,0,b*d*.26,.24,t-.2,.24,'#7d5530',.05) for a in(-1,1) for b in(-1,1)]
    for x,s in((-L_*.2,1),(L_*.2,1),(-L_*.18,-1),(L_*.22,-1)): z=s*d*.44; m.box(x,1.3,z,1.2,.16,1.1,'#3f6fb0',.06); m.box(x,1.4,z+s*.5,1.2,1.5,.14,'#3f6fb0',.05); [m.cyl(x+a*.5,0,z+b*.45,.06,1.3,'#4b5563',6,b=.02) for a in(-1,1) for b in(-1,1)]
    m.cyl(-L_*.2,t,0,.16,.32,'#e9edf2',10); m.cyl(L_*.1,t,.4,.16,.32,'#d9502e',10); m.box(L_*.22,t,-.2,.9,.04,.7,'#eef1f4',.01,Ry(12)); m.lathe([(0,0),(.4,0),(.62,.24),(.56,.24),(.36,.06),(0,.06)],'#e9edf2',16,(-.1,t,-.3))
kindof('Table',table)
def bed(m,w,h,d):
    for a in(-1,1):
        for b in(-1,1): m.box(a*(w/2-.18),0,b*(d/2-.18),.32,h,.32,'#56616d',.06)
        for y in(1.2,h-1.8,h-.5): m.box(a*(w/2-.18),y,0,.2,.2,d-.5,'#56616d',.04)
    for k,y in enumerate((1.1,h-2)):
        m.box(0,y,0,w-.4,.24,d-.3,'#56616d',.05); m.box(0,y+.24,0,w-.6,.62,d-.5,'#eef1f4',.2); m.box(w*.1,y+.32,0,w*.72,.66,d-.34,('#3f6fb0','#8a4a3c')[k],.22); m.box(-w/2+1,y+.8,0,1.2,.36,d*.66,'#ffffff',.16)
    m.box(0,h-1.05,d/2-.18,w-.4,.18,.18,'#56616d',.04); [m.cyl(w*.3+s*.55,0,d/2+.02,.08,h-.6,STEEL,8) for s in(-1,1)]; [m.tube([(w*.3-.55,.9+i*.95,d/2+.02),(w*.3+.55,.9+i*.95,d/2+.02)],.07,STEEL,6) for i in range(int((h-1.4)/.95)+1)]
kindof('Bunk',bed)
def counter(m,w,h,d):
    m.box(0,0,d*.18,w,h-.5,d*.5,'#e6ebef',.12); m.box(0,.3,d*.18+d*.25,w-.4,h-1.4,.1,'#2d6fd0',.04); m.box(0,h-.5,d*.14,w+.2,.25,d*.62,'#4b5563',.08); m.box(0,h*.62,d*.18+d*.25+.05,w-.6,.14,.06,'#ffd36a',.02,None,'G')
    n=max(1,round(w/5))
    for i in range(n): x=-w/2+w*(i+.5)/n; m.box(x,h-.25,-.1,.3,.5,.2,DARK,.04); m.box(x,h+.15,-.1,1.5,1.05,.14,'#23272f',.05); m.box(x,h+.24,-.19,1.3,.85,.06,'#3fb6e8',.02,None,'G'); m.box(x+1.2,h-.25,.2,.7,.4,.8,'#59626e',.06)
    m.box(0,0,-d*.34,w,1,d*.3,'#59626e',.08); m.box(0,1,-d*.34,w-.3,.12,d*.24,'#23272f',.03); [m.box(-w*.3+i*w*.32,1.12,-d*.34,1.7,1.1,.9,c,.2) for i,c in enumerate(('#8a3b2e','#2d4f7a','#3f7a5a'))]
kindof('Counter',counter)
def vend(m,w,h,d):
    n=max(1,round(w/3.2)); q=w/n
    for i in range(n):
        x=-w/2+q*(i+.5); c=('#c2352d','#2d6fd0','#2f8f6b')[i%3]; m.box(x,.12,0,q-.12,h-.2,d-.2,c,.15); m.box(x,0,0,q-.3,.2,d-.5,DARK,.03); m.box(x-q*.13,h*.27,d/2-.13,q*.6,h*.6,.08,'#10202c',.03)
        for a in range(4):
            y=h*(.3+.14*a); m.box(x-q*.13,y-.05,d/2-.06,q*.58,.06,.1,STEEL,.01)
            for j in range(5): m.cyl(x-q*.13-q*.22+j*q*.11,y,d/2-.04,.1,.5,('#f0b64a','#d9502e','#48d597','#3fb6e8','#e9edf2')[(j+a+i)%5],8,b=.03)
        m.box(x+q*.33,h*.5,d/2-.08,q*.17,h*.2,.08,'#23272f',.02); m.box(x+q*.33,h*.62,d/2-.03,q*.12,h*.05,.04,'#7dffb2',.01,None,'G'); m.box(x-q*.13,h*.1,d/2-.09,q*.55,h*.1,.08,'#23272f',.03); m.box(x,h*.89,d/2-.09,q*.8,h*.06,.06,'#fff0cc',.02,None,'G')
kindof('Vending',vend)
def rack(m,w,h,d,c='#2f6fae',seed=1):
    n=max(1,round(w/8)); q=w/n; k=max(2,round(h/3.2)); hh=h/k; r=np.random.default_rng(int(w*7+h+seed))
    for i in range(n+1):
        for b in(-1,1): m.box(-w/2+.16+(w-.32)*i/n,0,b*(d/2-.16),.3,h,.3,c,.05)
        m.bar((-w/2+.16+(w-.32)*i/n,.5,-d/2+.3),(-w/2+.16+(w-.32)*i/n,h*.5,d/2-.3),.14,c); m.bar((-w/2+.16+(w-.32)*i/n,h*.5,d/2-.3),(-w/2+.16+(w-.32)*i/n,h-.4,-d/2+.3),.14,c)
    for j in range(k):
        y=.25+j*hh; [m.box(0,y,b*(d/2-.16),w-.4,.34,.18,'#e0762c',.04) for b in(-1,1)]; m.box(0,y+.3,0,w-.5,.12,d-.5,'#98a3ae',.03)
        for i in range(n):
            x=-w/2+q*i+.45; e=-w/2+q*(i+1)-.45
            while x<e-.8:
                a=min(r.uniform(1.3,2.6),e-x); t=r.uniform(.5,.88)*(hh-.65); u=r.integers(6)
                if u==0 and d>2: m.cyl(x+a/2,y+.42,0,min(a,d)*.42,t,('#2f6fae','#c2452d','#dba32c')[r.integers(3)],14)
                elif u==5: pass
                else: m.box(x+a/2,y+.42,r.uniform(-.1,.1),a-.14,t,(d-.7)*r.uniform(.8,1),shade((CART,'#5d7f9e','#b98a57','#7a8f6a','#c9a06c')[u-1],r.uniform(.88,1.08)),.08); m.box(x+a/2,y+.42+t*.35,(d-.7)*.51*0+(d/2-.36),a*.35,t*.25,.05,'#eef1f4',.01)
                x+=a
kindof('Rack',rack)
def pump(m,w,h,d):
    m.box(0,0,0,w,.45,d,'#4b5563',.08); r=min(h*.3,d*.3); m.hcyl(-w*.2,.9,0,r,w*.42,'#2f6fae',20,b=.2); [m.box(-w*.2-w*.18+i*w*.06,.85,0,.12,2*r+.14,2*r+.12,'#2a5f96',.04) for i in range(7)]; m.cyl(-w*.43,.9+r,0,r*.8,.4,DARK,18,'x'); m.box(-w*.2,.9+2*r-.1,0,1,.6,.9,'#59626e',.08); m.cyl(w*.02,.9+r,0,.28,w*.12,STEEL,12,'x')
    m.lathe([(0,-.7),(r*1.05,-.7),(r*1.25,-.4),(r*1.25,.4),(r*1.05,.7),(0,.7)],'#d9502e',24,(w*.24,.9+r,0),'x'); [m.box(x,.4,0,.8,.7,d*.6,'#59626e',.08) for x in(-w*.32,-w*.08,w*.24)]
    m.cyl(w*.24,.9+r*2,0,.42,h-1.4-r*2,'#d9502e',14); flange(m,w*.24,h-.6,0,.42,'y','#8b97a5'); m.cyl(w*.24+.6,.9+r,0,.5,w*.24-.7,'#d9502e',14,'x'); flange(m,w*.5-.4,.9+r,0,.5,'x','#8b97a5'); m.lathe([(.4,0),(.62,0),(.62,.14),(.4,.14)],'#f0b64a',16,(w*.24+.5,h*.72,0),'x'); m.cyl(w*.1,h*.5,d*.28,.3,.12,'#eef1f4',14,'z')
kindof('Pump',pump)
def kitchen(m,w,h,d):
    t=min(h,3.3); m.box(0,.25,0,w,t-.5,d-.2,'#dfe5ea',.06); m.box(0,0,-.1,w-.1,.3,d-.5,'#4b5563',.03); m.box(0,t-.25,0,w+.1,.25,d,'#4b5563',.05); n=max(2,round(w/2))
    for i in range(n): x=-w/2+w*(i+.5)/n; m.box(x,.5,d/2-.08,w/n-.14,t-1.05,.1,'#eef2f5' if i!=1 else '#23272f',.03); m.box(x+w/n*.3,t*.62,d/2,.1,.5,.1,STEEL,.02)
    m.box(-w*.25,t-.02,0,1.9,.08,d*.6,'#20262e',.02); [m.lathe([(0,0),(.32,0),(.32,.05),(0,.05)],'#b5482c',14,(-w*.25+a*.45,t+.06,b*.4)) for a in(-1,1) for b in(-1,1)]; m.cyl(-w*.25+.45,t+.1,.4,.34,.6,STEEL,14); m.box(w*.2,t-.02,0,1.8,.06,d*.55,'#aeb8c2',.02); m.tube([(w*.2,t,-d*.35),(w*.2,t+1,-d*.35),(w*.2,t+1.1,-d*.1),(w*.2,t+.8,-d*.05)],.07,STEEL,8); m.box(w*.42,t,-.1,.8,1,.8,'#23272f',.08)
kindof('Kitchen',kitchen)
def stove(m,w,h,d): # stone fireplace up to the ceiling
    r=np.random.default_rng(3); c='#8d8f96'
    for s in(-1,1):
        for j in range(3): m.box(s*(w/2-.6),j*1.3,0,1.2,1.26,d,shade(c,r.uniform(.86,1.1)),.16)
    m.box(0,3.9,0,w,1,d,shade(c,1.05),.16); m.box(0,4.9,.15,w+.5,.4,d+.5,'#6d4629',.08); m.box(0,0,-d/2+.3,w-2,4,.5,'#33363c',.04); m.box(0,0,.3,w-1.6,.35,d+.6,shade(c,.8),.08); k=max(1,round((h-5.3)/1.3)); [m.box(0,5.3+j*(h-5.3)/k,-.2,w*(.8-.02*j),(h-5.3)/k-.04,d*.75,shade(c,r.uniform(.88,1.1)),.16) for j in range(k)]
    [m.hcyl(0,.35+a*.4,b,.24,w-2.4,'#6d4629',10) for a,b in((0,-.35),(0,.3),(1,0))]; [m.lathe([(0,0),(.42,.3),(.3,.8),(0,1.7)],q,10,(x,.6,.05),zone='G') for x,q in((-.45,'#ff8a3c'),(.4,'#ffb04a'),(0,'#ffd36a'))]; m.cyl(-w*.3,5.3,.2,.14,.6,'#e9edf2',8); m.cyl(w*.28,5.3,.2,.2,.5,'#b5482c',10)
kindof('Fireplace',stove)
def chiller(m,w,h,d):
    m.box(0,0,0,w-.2,.4,d-.2,'#59626e',.06); m.box(0,.35,0,w,h-.35,d,'#a9b4bf',.16); n=max(2,int((h-1.4)/.42))
    for s in(-1,1):
        m.box(-w*.12,.8,s*(d/2-.02),w*.64,h-1.5,.08,'#4b5560',.02); [m.box(-w*.12,.86+(h-1.65)*i/n,s*(d/2+.04),w*.62,.2,.1,'#8a96a2',.02,Rx(s*20)) for i in range(n)]; m.box(w*.35,.8,s*(d/2+.02),w*.2,h-1.6,.08,'#bcc6cf',.03); m.box(w*.42,h*.45,s*(d/2+.1),.1,.5,.1,DARK,.02)
    k=2 if w>7.5 else 1; r=min(w/k,d)*.38
    for i in range(k): x=(-.25+.5*i)*w if k>1 else 0; m.lathe([(r,0),(r+.18,0),(r+.18,.5),(r,.5)],'#7e8a96',26,(x,h-.02,0)); m.lathe([(0,.04),(r,.04),(r,.1),(0,.1)],'#262b33',26,(x,h,0)); [m.box(x,h+.16,0,r*1.7,.05,.34,'#5d6875',.02,Ry(60*j)) for j in range(3)]; m.cyl(x,h+.1,0,.34,.2,DARK,12); [m.lathe([(q*r,.44),(q*r+.05,.44),(q*r+.05,.48),(q*r,.48)],STEEL,24,(x,h,0)) for q in(.35,.65,.92)]; [m.box(x,h+.45,0,2*r,.05,.06,STEEL,.01,Ry(45*j)) for j in range(4)]
    m.tube([(w/2-.1,h*.3,d*.2),(w/2+.45,h*.3,d*.2),(w/2+.45,.1,d*.2)],.13,'#59626e',8)
kindof('Chiller',chiller)
def workstand(m): # 14 x 8 deck at 9, open below
    for a in(-1,1):
        for b in(-1,1): m.box(a*6,0,b*3.3,.45,9,.45,YEL,.06); m.cyl(a*6-.2,0,b*3.3,.01,.01,DARK,4) if 0 else None; m.box(a*6,0,b*3.3,.9,.2,.9,DARK,.05)
        m.bar((a*6,.6,-3.3),(a*6,8.6,3.3),.25,YEL); m.bar((a*6,.6,3.3),(a*6,8.6,-3.3),.25,YEL); m.box(a*6,4.4,0,.3,.3,6.6,YEL,.05); rail(m,(a*6.8,-3.8),(a*6.8,3.8),10.4,3)
    m.box(0,9,0,14,.35,8,'#c99a28',.08); [m.box(-6.6+i*.94,9.35,0,.84,1.02,7.7,shade('#8b97a5',.95+.08*(i%2)),.05) for i in range(15)]; rail(m,(-6.8,-3.8),(6.8,-3.8),10.4,3); m.box(-3,10.4,-2.6,2,1,1.2,'#b5362b',.1)
REG['WorkStand']=workstand and (lambda:(lambda m:(workstand(m),m)[1])(M()))
# --- goods: same place as two crates with one on top -------------------------------------------------------------------
def reel(m,x,y,z,r,w,ax,c):
    f=lambda p,cc:m.lathe(p,cc,26,(x,y,z),ax); f([(0,0),(r,0),(r,.35),(0,.35)],shade(WOOD,1.02)); f([(0,w-.35),(r,w-.35),(r,w),(0,w)],shade(WOOD,1.02)); f([(r*.8,.35),(r*.8,w-.35)],c)
    for i in range(int((w-.8)/.5)): f([(r*.8,.45+i*.5),(r*.84,.65+i*.5),(r*.8,.85+i*.5)],shade(c,.8+.12*(i%2)))
    f([(0,-.05),(.55,-.05),(.55,w+.05),(0,w+.05)],'#4b5563')
def g_reels(m): reel(m,-3,0,0,2.75,3,'y','#d9502e'); reel(m,-2.8,3,0,2.2,2.6,'y','#2a2f38'); reel(m,1.5,2.5,.6,2.5,3.2,'x','#2a2f38'); [m.ext([(-.8,0),(.8,0),(.1,.8)],3,shade(WOOD,.8),'x',.04,(3.1,0,.6+s*1.9),T=Ry(0 if s<0 else 180)) for s in(-1,1)]; X=np.array([[0,1,0],[-1,0,0],[0,0,1.]]); m.S=[(2,np.array(a,float),R,np.array(b,float)) for a,R,b in(((-3,1.5,0),np.eye(3),(5.5,3,5.5)),((-2.8,4.3,0),np.eye(3),(4.4,2.6,4.4)),((3.1,2.5,.6),X,(5,3.2,5)))]
def g_goods(m): goods(m,-3,0,5.4,5.6,5.2,0,2); goods(m,3.2,.4,4.8,4.4,4.8,0,5,'#c9a06c'); goods(m,-2.8,0,4.4,4,4.2,5.6,8,'#a87f52')
def g_drums(m):
    for x,z,n,c in((-3,0,0,'#2f6fae'),(3.1,.4,0,'#c2452d')): onpallet(m,5.2,5.2,x,z); [barrel(m,x+a*1.28,.56,z+b*1.28,c if (a+b) else '#dba32c',1.22,4.4,12) for a in(-1,1) for b in(-1,1)]; m.lathe([(2.95,2.6),(3.02,2.6),(3.02,2.8),(2.95,2.8)],'#23272f',4,(x,0,z)) if 0 else None
    onpallet(m,4.8,4.8,-3,0,4.96); [barrel(m,-3+a*1.2,5.52,b*1.2,'#5d6875',1.14,4,12) for a in(-1,1) for b in(-1,1)]
def case(m,x,y,z,w,h,d,c,r=0):
    T=Ry(r); B=lambda a,b,e,W,Hh,D,cc,bv=.05:m.box(*(np.array([a,b,e],float)@T.T+(x,y,z)),W,Hh,D,cc,bv,T); B(0,0,0,w,h,d,c,.12); [B(a*(w/2-.1),-.02 if 0 else 0,b*(d/2-.1),.34,h,.34,STEEL,.05) for a in(-1,1) for b in(-1,1)]; B(0,h*.62,0,w+.08,.16,d+.08,STEEL,.03)
    for s in(-1,1): [B(q*w*.28,h*.52,s*(d/2+.05),.5,.6,.12,'#c9d1d8') for q in(-1,1)]; B(0,h*.22,s*(d/2+.06),1.2,.16,.14,DARK)
    [B(a*(w/2-.1),h-.3,b*(d/2-.1),.5,.34,.5,'#dfe5ea',.12) for a in(-1,1) for b in(-1,1)]
def g_cases(m): case(m,-3,0,0,5.6,5.4,5.4,'#4c6272'); case(m,3.2,0,.6,5,3.6,4.8,'#d8dde2',12); case(m,-2.5,5.4,.1,4.2,3,4.2,'#d8dde2',-7); case(m,3.3,3.6,.5,3.2,1.9,3,'#d9502e',20)
for n,f in dict(GoodReels=g_reels,GoodBoxes=g_goods,GoodDrums=g_drums,GoodCases=g_cases).items(): REG[n]=(lambda f=f:(lambda m:(f(m),m)[1])(M()))
# --- places to hide where a locker was: free inside |x| < 2.55, gap at the back between 4 and 5.6 ------------------------------
def n_rack(m):
    for s in(-1,1): q=M(); rack(q,4.4,8.4,2.0,seed=2+s); m.merge(q,(s*3.6,0,0),90)
    [m.box(0,i*1.33,-1.9,5,1.29,.62 if i else .7,shade(CART,.92+.08*(i%2)),.06) for i in range(3)]; m.box(0,5.7,-2,5.2,2.3,.14,'#7d8894',.03); [m.box(-1.8+i*1.2,6,-1.9,.5,1.7,.1,'#59626e',.02) for i in range(4)]; m.box(0,8.1,0,5.4,.3,4.2,'#98a3ae',.04); m.box(-.9,8.4,0,2.4,1.3,2.6,shade(CART,1.05),.08); m.box(1.5,8.4,.2,1.6,1,2,'#5d7f9e',.08)
def n_power(m):
    for s in(-1,1): q=M(); power(q,4.4,8,2.0); m.merge(q,(s*3.65,0,0),s*90)
    m.box(0,0,-1.95,5.1,4,.6,'#8d98a3',.08); [m.box(-1.8+i*1.2,.6,-1.62,.9,2.8,.1,'#6e7986',.03) for i in range(4)]; m.box(0,5.6,-2.05,5.1,2.4,.3,'#59626e',.05); [m.tube([(-2.5,6+i*.5,-1.8),(2.5,6+i*.5,-1.8)],.14,c,8) for i,c in enumerate(('#d9502e','#2a2f38','#2f6fae','#dba32c'))]; m.box(0,8,0,7,.24,3.2,'#98a3ae',.04); [m.tube([(-3.4,8.38,a),(0,8.44,a),(3.4,8.38,a)],.14,c,8) for a,c in((-1,'#2a2f38'),(-.5,'#d9502e'),(0,'#2a2f38'),(.6,'#2f6fae'))]
def n_vend(m):
    for s in(-1,1): q=M(); vend(q,2.3,7.8,4); m.merge(q,(s*3.75,0,0),0)
    m.box(0,0,-1.95,5,4,.5,'#dfe5ea',.08); m.box(0,3.7,-1.9,5.1,.3,.7,'#4b5563',.05); m.box(0,5.6,-2.05,5.1,2.4,.24,'#2d6fd0',.05); m.box(0,6.1,-1.9,4,1.3,.06,'#ffe9b8',.02,None,'G'); m.box(0,8,0,9.9,.5,4.3,'#4b5563',.1); m.box(0,8.08,2.14,9,.3,.08,'#fff0cc',.02,None,'G')
def n_loft(m):
    c='#8a5c38'
    for a in(-1,1):
        for b in(-1,1): m.box(a*3,0,b*2,.5,9.4,.5,shade(c,.9),.07)
        m.box(a*3,0,0,.2,5.4,3.6,shade(c,1.08),.04); [m.box(a*3,.3+i*1,0,.3,.1,3.6,shade(c,.75),.02) for i in range(5)]; m.box(a*3,6.2,0,.24,.3,4,c,.05); m.box(a*3,8.8,0,.24,.3,4,c,.05)
        u=np.linspace(-1,1,13); X=a*(2.35+.0*u); P=np.array([np.stack([a*2.15+u*.42,0*u+y,2.05+.13*np.sin(u*8)],1) for y in(7.1,3.5,.5)]); m.sheet(P if 0 else P,'#a8433a',double=True)
    m.box(0,7.3,0,6.2,.34,4.2,shade(c,.95),.06); m.box(0,7.64,0,5.6,.7,3.7,'#eef1f4',.24); m.box(.7,7.72,0,4.1,.76,3.86,'#3f6d58',.26); m.box(-2,8.3,0,1.2,.4,2.6,'#ffffff',.18); m.box(0,9,2,5.6,.22,.2,c,.05); m.tube([(-2.6,7.15,2.05),(2.6,7.15,2.05)],.07,STEEL,6)
    m.box(0,3.7,-1.7,5.4,.26,1,c,.05); m.box(-1.2,0,-1.75,2.6,3.7,.8,shade(c,.85),.06); m.box(1.5,0,-1.9,2.3,3.7,.4,shade(c,.8),.05); m.box(0,5.6,-2.05,5.5,1.7,.2,shade(c,.9),.04); [m.box(-2+i*.42,5.75,-1.85,.32,1.1,.5,k,.04) for i,k in enumerate(('#c2452d','#2f6fae','#dba32c','#3f7a5a','#7a4a86'))]; m.box(1.4,6.7,-1.8,.8,.3,.5,'#fff0cc',.08,None,'G')
def n_wood(m):
    c='#7a5233'; r=np.random.default_rng(4)
    for s in(-1,1):
        for b in(-1,1): m.box(s*2.8,0,b*2,.36,7.8,.36,c,.05); m.box(s*4.7,0,b*2,.36,7.3,.36,c,.05)
        [m.box(s*3.75,.1,b*1.6,2,.25,.4,c,.04) for b in(-1,1)]
        for row in range(8):
            for i in range(3 if row%2==0 else 2): m.cyl(s*3.75-.66*(1 if row%2==0 else .5)+i*.66,.68+row*.62,-2,.32*r.uniform(.94,1.04),4,shade('#8a6038',r.uniform(.85,1.12)),8,'z',b=.05); 
    [m.box(0,i*1.3,-2,5.1,1.24,.4,shade(c,1+.1*(i%2)),.05) for i in range(3)]; m.box(0,5.7,-2,5.1,1.8,.3,shade(c,.9),.05); [m.box(0,7.75-.0*i,-2.3+i*.95,10.4,.26,.9,shade(c,1.05+.1*(i%2)),.05) for i in range(6)]
for n,f in dict(NookRack=n_rack,NookPower=n_power,NookVending=n_vend,NookLoft=n_loft,NookWood=n_wood).items(): REG[n]=(lambda f=f:(lambda m:(f(m),m)[1])(M()))
for k,n in dict(rack='NookRack',power='NookPower',vend='NookVending',loft='NookLoft',wood='NookWood').items(): K.H[k]=K.H['locker']; K.HC[k]='metal'; HM[k]=n
def put(kind,x,z,w,h,d,r=0,y=0,**k):
    n=KIND[kind](w,h,d,**k); return [dict(K.box(x,z,w,d,h,'metal',y,r),hull=True),mod(n,x,z,r,y)]
GOODS={'Oil Rig':('GoodDrums','Crates','GoodReels'),'Hydro Dam':('GoodReels','Crates'),'Airport':('GoodBoxes','GoodCases'),'Rocket Base':('GoodCases','GoodReels','Crates'),'Rail Yard':('Crates','GoodBoxes','GoodDrums'),'Cargo Ship':('Crates','GoodDrums'),'Frost Valley':('Crates',)}
