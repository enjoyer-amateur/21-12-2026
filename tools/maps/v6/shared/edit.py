"""Shared models: replaces old models by name on every map (models.pkl) and chooses looks. edit() runs before, late() after the map's own edit.py.
A piece with look=1 keeps exactly its model. A map can switch things off with m.shared=dict(roof=0) (no roof objects) before late()."""
import sys; sys.path.insert(0,'/root/v6/shared'); sys.path.insert(0,'/root/mp')
import math, os, pickle, natural, v6, kit as K, props2 as P2
D='/root/v6/shared/'; SOLID={}
def rnd(q,k=0): # same place -> same number 0..1
    return (math.sin(q['x']*12.9898+q['z']*78.233+q['y']*37.719+k*11.13)*43758.5453)%1
def pick(q,L,k=0):
    r=rnd(q,k)*sum(w for _,w in L)
    for n,w in L:
        r-=w
        if r<0: return n
    return L[-1][0]
LOOKS={'Container':[('Container',5),('ContainerWorn',3),('ContainerRusty',2)],'OpenBox':[('OpenBox',1),('OpenBoxRusty',1)]}
# --- halls ------------------------------------------------------------------------------------------------
if os.path.exists(D+'steel_solid.pkl'): SOLID.update(pickle.load(open(D+'steel_solid.pkl','rb')))
if os.path.exists(D+'halls_solid.pkl'): SOLID.update({n:s for n,s in pickle.load(open(D+'halls_solid.pkl','rb')).items() if s})
def newhall(n):
    """a hall size that is not in models.pkl yet: build it now and keep it"""
    import b_hall; keep(n,*b_hall.hall_model(n))
# --- collision: short lists by hand, and nothing automatic for the models of this folder -----------------------
import numpy as np, re
B_=v6.box; Y_=v6.cyl
def tilt(d): from_=math.radians(d); c,s=math.cos(from_),math.sin(from_); return np.array([[c,0,s],[0,1,0],[-s,0,c]])
LX=np.array([[0,1,0],[-1,0,0],[0,0,1.]]) # cylinder along x
_g=[B_(-3,0,0,5.6,5.7,5.6),B_(3.2,0,.6,5.1,5.1,5.1,tilt(12)),B_(-2.6,5.6,.1,4.6,4.5,4.6,tilt(8))]
HAND={**{n:[B_(0,0,0,23.7,9.1,8.7)] for n in('Container','ContainerWorn','ContainerRusty','ContainerCool')},**{n:[B_(14,.4,s*4.35,3.6,8,.8) for s in(-1,1)] for n in('OpenBox','OpenBoxRusty')},
 'Truck':[B_(10.7,2,0,6.2,7,7.6),B_(9.4,9,0,2.6,1.9,6.6),B_(-.5,1.2,0,25,.9,6.8)],'Fueler':[B_(10.1,2,0,6.2,7,7.6),B_(-1,1.2,0,24,1.7,7.6),(2,np.array([-3.1,6.55,0]),LX,np.array([6.9,18.4,6.9])),B_(-3.1,10,0,14,1.1,2)],
 **{n:[B_(0,0,0,6.6,3.4,1.7)] for n in('Barrier','BarrierPlain','BarrierLight','BarrierRed','BarrierWhite')},**{n:[Y_(0,24.5,.45),B_(4.7,24.2,0,2.7,.5,1.4),B_(2.2,23.9,0,4,.8,.4)] for n in('LampMast','LampShip')},'LampTwin':[Y_(0,24.5,.45),B_(0,24.1,0,12,.6,1.2)],'LampWood':[Y_(0,25.5,.55),B_(2.5,23.9,0,5.6,.6,.6),B_(4.7,21.8,0,1.4,1.8,1.4)],
 'RoofAC':[B_(0,0,0,6,3.1,3.4)],'RoofVent':[Y_(0,2.9,1.15)],'RoofLight':[B_(0,0,0,9,1.2,4.2),B_(0,1.2,0,9,1,1.7)],'RoofSaw':[B_(0,0,0,12,1.8,7.3),B_(0,1.8,-1.4,12,1.6,4.6),B_(0,3.4,-2.6,12,1.4,2)],
 'FenceGate20':[B_(0,0,0,20,8.4,.5)],**{n:_g for n in('Crates','GoodBoxes','GoodDrums','GoodReels','GoodSacks')}}
def hand(n):
    """collision of the models that come in many sizes"""
    m=re.match(r'(Tank|Vessel|Crane|Pipes|Goods)([\d.]+)x([\d.]+)(?:x([\d.]+))?$',n)
    if not m: return None
    a,b=float(m[2]),float(m[3]); c=float(m[4] or 0); r=a/2
    if m[1]=='Tank': # shell, lid, valve, hand rail in 8 pieces with the gap for the ladder (+z)
        q=r-.3; return [Y_(0,b,r),Y_(b,b+1.25,r*.5),B_(r+1,1.2,0,2.4,2.4,1.4)]+[B_(q*math.cos(math.radians(t)),b,q*math.sin(math.radians(t)),.3,3.1,2*q*math.tan(math.radians(20.25)),tilt(-t)) for t in[108+20.25+i*40.5 for i in range(8)]]
    if m[1]=='Vessel': y=2+b/2; return [(2,np.array([0,y,0]),LX,np.array([b,a-b*.35,b]))]+[B_(s*a*.27,0,0,1.4,y*.6,b*.92) for s in(-1,1)]+[B_(-a*.2,y+b/2-.2,0,2.1,1.1,2.1),B_(a*.27,y+b/2+1.5,0,a*.4,.7,.7),B_(a*.45,0,b/2+.55,.7,y+b/2+1,.7)]
    if m[1]=='Crane': return [B_(0,0,0,6,a,6),B_(0,-.2,0,8.6,1.4,8.6),B_((b-14)/2,a+.3,0,b+14,2.4,3),B_(-10.6,a-3,0,6,3.6,4.2),B_(3.7,a-5.2,3,3.9,4.9,3.9),B_(b-6,a*.55-3.4,0,2,4,1.2),B_(0,a+.6,0,2,10,2)]
    if m[1]=='Pipes': n_=int(c); k=max(2,int(a//26)+1); return [B_(0,b+1,0,a,2.2,(n_-1)*3+2.2)]+[B_(-a/2+a*(i+.5)/k,0,s*(n_*1.5+.6),1.3,b+.9,1.3) for i in range(k) for s in(-1,1)]+[B_(-a/2+a*(i+.5)/k,b,0,1.4,.95,n_*3+2) for i in range(k)]
    return [B_(0,0,0,a,b,c)]
def quiet():
    """no automatic boxes for our own models: they have the lists above, the boxes of the map, or (halls) their own list"""
    import residual, pickle as _p
    mine=[n for n in v6.NAMES if n in HAND or hand(n) or n.startswith(('Plank','Hall')) and n in OWN]
    residual.SOFT=tuple(dict.fromkeys(residual.SOFT+tuple(mine)))
    for n in mine:
        s=HAND.get(n) or hand(n)
        OWN.add(n)
    if s: v6.SOLID[n]=s
OWN=set(pickle.load(open(D+'models.pkl','rb')))
AUTO=D+'auto.pkl'
if os.path.exists(AUTO):
    try: _a=pickle.load(open(AUTO,'rb'))
    except Exception: _a={}
    for n,(z,s) in _a.items():
        if n in natural.NEW: continue
        natural.NEW[n]=z; v6.NAMES.add(n); P2.REG[n]=lambda:P2.M().box(0,0,0,1,1,1)
        OWN.add(n)
        if s: SOLID[n]=s
def keep(n,z,s=None): # a model made on the way: known now and next time
    natural.NEW[n]=z; v6.NAMES.add(n); P2.REG[n]=lambda:P2.M().box(0,0,0,1,1,1)
    OWN.add(n)
    if s: v6.SOLID[n]=s
    try: a=pickle.load(open(AUTO,'rb'))
    except Exception: a={}
    a[n]=(z,s); t=AUTO+str(os.getpid()); pickle.dump(a,open(t,'wb')); os.replace(t,AUTO)
STEEL=('Plank','Stair','Walk','Landing','Tank','Vessel','Pipes','Crane','Goods')
def steel(m):
    """stairs, tanks, goods ... in sizes that are not in models.pkl yet"""
    for q in m.P:
        n=q.get('m')
        if q['s']!='mod' or n in natural.NEW or n=='Tanker' or not n.startswith(STEEL): continue
        try:
            if n.startswith('Goods'): import b_goods as B; z=B.goods_model(n); s=None
            else: import b_steel as B; z=B.zones(n,P2.REG.get(n)); s=B.solids(n)
        except Exception as e: print('shared: kept old',n,e); z=None
        if z: keep(n,z,s)
def halls(m):
    import re; RX=re.compile(r'Hall([\d.]+)x([\d.]+)x([\d.]+?)([DOWBX]{4})(brick|concrete2|concrete|metal|cargo2|cargo|yellow|white|glassw|wood|wall|light|dark)(\d+)(n?)$'); new=[]
    for q in [q for q in m.P if q['s']=='mod' and q['m'].startswith('Hall')]:
        r=RX.match(q['m'])
        if not r: continue
        if q['m'] not in natural.NEW: newhall(q['m'])
        w,d,h=map(float,r.groups()[:3]); x,z,y,t=q['x'],q['z'],q['y'],q['r']; loc=lambda p:K.turn(p['x']-x,p['z']-z,-t)
        if r[5] in('brick','concrete','concrete2'): # their walls were naked parts: now only collision
            for p in m.P:
                if p['s']=='box' and p['c']==r[5] and not p.get('hull') and y-.1<=p['y']<y+h and p['y']+p['h']<=y+h+.1:
                    u,v=loc(p)
                    if abs(u)<=w/2+.1 and abs(v)<=d/2+.1 and min(p['w'],p['d'])<1.6: p['hull']=True
        if r[7] or getattr(m,'shared',{}).get('roof',1)==0 or q.get('bare'): continue
        # things on the roof, where nothing else stands
        Y=y+h+1; B=[]
        for p in m.P:
            if p is q or p['s'] in('light','fx','sign') or p['c' if 'c' in p else 's']=='clear': continue
            u,v=loc(p)
            if p['s']=='ladder':
                if abs(p['y']+p['h']-Y)<3: B.append((u,v,7,7))
                continue
            hh=p.get('h',4) if p['s']!='mod' else 4; ww,dd=(p['w'],p['d']) if 'w' in p else (9,9); a=math.radians(p['r']-t); c,s=abs(math.cos(a)),abs(math.sin(a))
            if p['s']=='mod' and p['m'].startswith(('Hall','Back')) : continue
            if p['y']+hh>Y+.25 and p['y']<Y+6: B.append((u,v,(ww*c+dd*s)/2+3,(ww*s+dd*c)/2+3))
        for hi in m.hides:
            if abs(hi['y']-Y)<3: B.append((*K.turn(hi['x']-x,hi['z']-z,-t),9,9))
        for sx,sz,sy in m.smokes:
            if abs(sy-Y)<3: B.append((*K.turn(sx-x,sz-z,-t),9,9))
        def put(n,u,v,a,bw,bd):
            if abs(u)+bw/2>w/2-3 or abs(v)+bd/2>d/2-3 or any(abs(u-bu)<bw/2+rw and abs(v-bv)<bd/2+rd for bu,bv,rw,rd in B): return 0
            B.append((u,v,bw/2+2.6,bd/2+2.6)); dx,dz=K.turn(u,v,t); new.append(dict(s='mod',m=n,x=x+dx,y=Y,z=z+dz,r=(a+t)%360,c='white',sx=1,sy=1,sz=1)); return 1
        st=r[5]
        if st=='wood': continue
        g=lambda k:rnd(q,k)-.5
        if st=='brick' and d>=24:
            for u in range(int(-w/2+10),int(w/2-9),14): put('RoofSaw',u+.5,-d*.12,0,12,7.4)
        elif w>=30 or d>=30:
            n=max(1,int(max(w,d)//22))
            for i in range(n): e=(i-(n-1)/2)*max(w,d)/n; put('RoofLight',*((e,d*.16,0,9,4.4) if w>=d else (w*.16,e,90,4.4,9)))
        for k,(a,b) in enumerate(((.27,-.26),(-.3,.26),(-.28,-.24),(.3,.27))): put('RoofAC' if k%2==0 else 'RoofVent',w*a+2*g(k),d*b+2*g(k+9),0 if k<2 else 90,*((7,3.6) if k<2 else (3.6,7)))
    m.P+=new
LAMP={'Cargo Ship':'LampShip','Oil Rig':'LampShip','Frost Valley':'LampWood'}
def street(m):
    import re; new=[]; drop=set()
    for i,q in enumerate(m.P):
        if q['s']!='mod' or q.get('look'): continue
        a=re.match(r'Lamp(\d+)$',q['m']); b=re.match(r'Fence(\d+)x8$',q['m'])
        if a: q['sy']=q.get('sy',1)*float(a[1])/24; q['m']=LAMP.get(m.name,'LampMast')
        if b: # one long fence -> panels of about 20
            L=float(b[1])*q.get('sx',1); n=max(1,round(L/20)); drop.add(i)
            for j in range(n): dx,dz=K.turn(-L/2+L*(j+.5)/n,0,q['r']); new.append(dict(q,m='Fence20',x=q['x']+dx,z=q['z']+dz,sx=L/n/20))
        if q['m']=='Barrier': q['m']=pick(q,[('Barrier',3),('BarrierPlain',2),('BarrierLight',1)])
    m.P[:]=[q for i,q in enumerate(m.P) if i not in drop]+new
def late(m):
    halls(m); steel(m); street(m)
    for q in m.P:
        if q['s']=='mod' and q['m']=='Crates' and not q.get('look') and m.name!='Frost Valley' and rnd(q,3)<.3: q['m']='GoodSacks'
    for q in m.P:
        if q['s']=='mod' and q['m'] in LOOKS and not q.get('look'):
            q['m']=pick(q,LOOKS[q['m']])
            if q['m']=='Container' and q['c'] in('light','light2','#eef1f4'): q['m']='ContainerCool'
    quiet()
