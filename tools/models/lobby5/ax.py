"""THE ARCHIVE: gothic kit on top of tools/models/lobby/forge.py. Studs, y up, front +Z, ground y=0.
Zones: Stone, Trim (polished dark metal), Glow (neon, colours inside), Glass, Gold, Wood, Cloth, Gem (glows softly)."""
import sys; sys.path[:0]=['/root/lo','/root/mp','/root/lb']
import forge; from forge import *; import pickle, os
forge.LIT=LIT=('Stone','Trim','Gold','Wood','Cloth','Leaf','Floor')
_c={}
def CIN():
    if 0 not in _c: _c[0]=bpy.data.fonts.load('/root/ax/font/cinzel700.ttf')
    return _c[0]
forge.FONT=CIN
S0,S1,S2,S3,INKY='#5b5770','#454258','#77728c','#8e89a4','#292637'
VI,VW,VD='#a45cff','#eadcff','#6a2fd8'
C2={'violet':('#a45cff','#eadcff'),'blue':('#3f86ff','#d3e6ff'),'orange':('#ff8f1f','#ffe2b0'),'red':('#ff2f4a','#ffd0d6'),'gold':('#ffb93a','#fff0c4'),'green':('#2fe08a','#d2ffe6'),'pink':('#d95cff','#ffe0ff')}
def parch(w,h,rise,n=7,x=0,y=0):
    """pointed arch: from the left foot up and down to the right foot"""
    a=w/2; R=(a*a+rise*rise)/(2*a); t1=math.acos(max(-1,min(1,-(R-a)/R))); L=[(R-a+R*math.cos(t),h+R*math.sin(t)) for t in np.linspace(math.pi,t1,n+1)]; L[-1]=(0,h+rise)
    P=([(-a,0)] if h>0 else [])+L+[(-u,v) for u,v in L[-2::-1]]+([(a,0)] if h>0 else []); return [(u+x,v+y) for u,v in P]
def rarch(w,h,n=16,x=0,y=0): a=w/2; return [(x-a,y)]+[(x+a*math.cos(t),y+h+a*math.sin(t)) for t in np.linspace(math.pi,0,n+1)]+[(x+a,y)]
def spandrel(p,arch,top,z0,z1,zone,col,x0=None,x1=None,**k):
    """the wall over an arch, up to 'top'"""
    A_=[q for q in arch if q[1]>arch[0][1]+1e-6]; x0=arch[0][0] if x0 is None else x0; x1=arch[-1][0] if x1 is None else x1
    P=[(x0,A_[0][1])]+([] if abs(x0-A_[0][0])<1e-6 else [A_[0]])+A_[1:-1]+([] if abs(x1-A_[-1][0])<1e-6 else [A_[-1]])+[(x1,A_[-1][1]),(x1,top),(x0,top)]
    return p.slab(P,z0,z1,zone,col,**{'bevel':0,'grid':True,**k})
def spire(p,x,y,z,r,h,col=S1,n=4,tip=VW,zone='Stone',turn=45,fin=True):
    if hsh(x,y,z,h)<BREAK: return broken(p,x,y,z,r,h,col,n,turn,zone)
    a0=math.radians(turn)
    R=[[A(q*math.sin(a0+2*math.pi*i/n),v,q*math.cos(a0+2*math.pi*i/n)) for i in range(n)] for q,v in((r*1.16,0),(r*1.16,r*.22),(r*.92,r*.3),(r*.5,h*.45),(r*.1,h))]
    p.loft(R,zone,col,0,at=(x,y,z),grid=False)
    if fin: p.crystal(r*.26,r*.75,[tip,VI,tip],at=(x,y+h+r*.45,z),n=4,zone='Glow')
def hsh(*q): # the same place always breaks in the same way
    v=math.sin(sum(a*b for a,b in zip(q,(12.9898,78.233,37.719,4.581))))*43758.5453; return v-math.floor(v)
BREAK=.36 # part of all spires that is broken off
def broken(p,x,y,z,r,h,col=S1,n=4,turn=45,zone='Stone'):
    """what is left of a spire: a stump with a jagged top"""
    a0=math.radians(turn); g=np.random.default_rng(int(hsh(x,y,z)*1e6)); m=n*2; c=g.uniform(.16,.42); q=lambda i,R:A(*(lambda k,t:(R*((1-t)*math.sin(a0+2*math.pi*k/n)+t*math.sin(a0+2*math.pi*(k+1)/n)),0,R*((1-t)*math.cos(a0+2*math.pi*k/n)+t*math.cos(a0+2*math.pi*(k+1)/n))))(i//2,.5*(i%2)))
    w=lambda v:.92+(.5-.92)*min(1,(v-.3*r/h)/.45) if v<.45 else .5-.4*(v-.45)/.55
    top=[h*np.clip(c+g.uniform(-.13,.13)+(.07 if i%2 else 0),.1,.6) for i in range(m)]
    R=[[q(i,k*r)+A(0,v,0) for i in range(m)] for k,v in((1.16,0),(1.16,r*.22),(.92,r*.3))]+[[q(i,r*w(max(top[i]/h,.06)))+A(0,max(top[i],r*.42),0) for i in range(m)]]
    p.loft(R,zone,col,0,at=(x,y,z),grid=False)
def stones(p,seed,n,rad,s=1.,col=S0,zone='Stone',flat=.5,arch=False):
    """fallen blocks, half in the dust"""
    g=np.random.default_rng(seed)
    for i in range(n):
        a=i*2.4+g.uniform(-.5,.5); r=rad*math.sqrt((i+.2)/n); w,h,d=[s*g.uniform(*q) for q in((.7,1.9),(.45,1.0),(.6,1.3))]; k=1.25-.55*r/rad; T=Ry(g.uniform(0,180))@Rx(g.uniform(-26,26))@Rz(g.uniform(-24,24)); y=(rad-r)*flat*g.uniform(.0,.75)
        q=A(r*math.sin(a),y*.8+h*k*.2,r*math.cos(a)); H_=A(w,h,d)*k/2; V=[[T@(A(u*H_[0]*g.uniform(.8,1.05),v*H_[1],t*H_[2]*g.uniform(.8,1.05)))+q for u,t in((-1,-1),(1,-1),(1,1),(-1,1))] for v in(-1,1)]; p.loft(V,zone,H(col)*g.uniform(.82,1.12),0,grid=False,flat=True)
def pier(p,x,z,w,h,d=None,sp=0,col=S0,glow=None,y=0,base=True,sr=None,turn=None):
    """buttress in three steps with a spire"""
    d=d or w; T=None
    if base: p.box(x,y,z,w*1.42,1.5,d*1.42,'Stone',S1,.18); p.box(x,y+1.5,z,w*1.22,.9,d*1.22,'Trim',S2,.16)
    p.box(x,y+2.2 if base else y,z,w,h*.62-(2.2 if base else 0),d,'Stone',col,.22); p.box(x,y+h*.62,z,w*1.14,.7,d*1.14,'Trim',S2,.12); p.box(x,y+h*.62+.7,z,w*.84,h*.38-.7,d*.84,'Stone',col,.2); p.box(x,y+h,z,w*1.1,.8,d*1.1,'Trim',S2,.14)
    if glow: p.box(x,y+h*.2,z+d/2-.05,w*.16,h*.36,.3,'Glow',glow,.05); p.slab([(0,-.9),(.45,0),(0,.9),(-.45,0)],0,.35,'Glow',glow,at=(x,y+h*.2-1.6,z+d/2),bevel=0)
    if sp: spire(p,x,y+h+.8,z,sr or w*.62,sp)
    p.block(x,y,z,w*1.25,h,d*1.25)
def shaft(p,x,z,r,h,y=0,col=S2,n=8,zone='Stone',cap=True):
    """slim round column"""
    pr=[(r*1.7,0),(r*1.7,.5),(r*1.25,1.0),(r,1.4),(r,h-1.4),(r*1.3,h-1.0),(r*1.75,h-.45),(r*1.75,h)]
    p.lathe([(0,0)]+pr+[(0,h)],zone,col,n,at=(x,y,z),closed=False,cap=(0,0))
def star4(r,q=.17,m=.42,n=4):
    """compass star outline: long points up/down/left/right, short ones between"""
    P=[]
    for i in range(2*n):
        a=math.pi/2+math.pi*i/n; R=r if i%2==0 else r*m; P.append((R*math.cos(a),R*math.sin(a))); a+=math.pi/(2*n); P.append((r*q*math.cos(a),r*q*math.sin(a)))
    return P
def emblem(p,r,at,T=np.eye(3),zone='Glow',col=VW,depth=.2,ring=True,q=.15,m=.45):
    p.slab(star4(r,q,m),0,depth,zone,col,T=T,at=at,bevel=0,grid=False)
    if ring: hoop(p,r*.74,r*.045,depth*.8,at,T,zone,col,28)
def hoop(p,r,w,t,at,T=np.eye(3),zone='Glow',col=VI,n=36,a0=0,a1=360):
    """flat ring in the plane x,y of T"""
    full=abs(a1-a0)>=360; an=np.radians(np.linspace(a0,a1,n+1)); an=an[:-1] if full else an
    p.band([(r*math.cos(a),r*math.sin(a)) for a in an],-w,w,0,t,zone,col,0,closed=full,T=T,at=at,grid=False)
def torus(p,r,t,at,T=np.eye(3),zone='Glow',col=VI,n=40,m=5,a0=0,a1=360,taper=False,sq=1):
    """thin round ring, open ones can get thinner to the ends"""
    full=abs(a1-a0)>=360; an=np.radians(np.linspace(a0,a1,n+1)); an=an[:-1] if full else an; R=[]
    for i,a in enumerate(an):
        q=t*(math.sin(math.pi*i/(len(an)-1))**.6*.92+.08 if taper else 1); c,s=math.cos(a),math.sin(a); R.append([A((r+q*math.cos(b))*c,(r+q*math.cos(b))*s,q*sq*math.sin(b)) for b in np.arange(m)*2*math.pi/m])
    p.loft(R,zone,col,0,closed=full,T=T,at=at,grid=False)
def tubeline(p,P,r,zone,col,n=5,smooth=6,taper=None):
    P=curve(P,smooth) if len(P)>2 and smooth else np.array(P,float); t=np.gradient(P,axis=0); t/=np.maximum(np.linalg.norm(t,axis=1,keepdims=True),1e-9); R=[]; u=np.array([.13,.21,.97]); m=len(P)
    for i,(q,d) in enumerate(zip(P,t)): e=np.cross(d,u); e/=np.linalg.norm(e); f=np.cross(d,e); k=r*(taper(i/(m-1)) if taper else 1); R.append([q+k*(math.cos(a)*e+math.sin(a)*f) for a in np.arange(n)*2*math.pi/n])
    p.loft(R,zone,col,0,grid=False)
def crystals(p,x,y,z,s,cols,seed=0,n=6,zone='Gem',rock=True):
    g=np.random.default_rng(seed)
    if rock: p.lathe([(0,0),(s*1.15,0),(s*.95,s*.28),(s*.55,s*.42),(0,s*.45)],'Stone',S1,7,at=(x,y,z),closed=False,cap=(0,0),flat=True)
    for i in range(n):
        a=i*2.4+g.uniform(0,.6); far=0 if i==0 else s*g.uniform(.35,.8); h=s*(1.9 if i==0 else g.uniform(.7,1.4)); tilt=0 if i==0 else g.uniform(14,34)
        p.crystal(s*(.3 if i==0 else g.uniform(.15,.24)),h,cols,T=Ry(math.degrees(a))@Rx(tilt),at=(x+far*math.sin(a),y+s*.3,z+far*math.cos(a)),n=5,low=.25,zone=zone,belly=0)
def banner(p,x,y,z,w,h,cloth,mark,T=np.eye(3),rose=False):
    """hanging cloth: only the rod stays in the house, the cloth moves in the wind (props.flag, client/LobbyLife)"""
    T=np.asarray(T); p.__dict__.setdefault('FLAGS',[]).append((x,y,z,w,h,cloth,mark if not isinstance(mark,tuple) else mark[0],math.degrees(math.atan2(T[0][2],T[0][0])))); p.box(*(T@A(0,-.2,0)+A(x,y,z)),w*1.2,.5,.5,'Gold','#8c7bb8',.08,T); return
    P=[(-w/2,0),(-w/2,-h*.82),(0,-h),(w/2,-h*.82),(w/2,0)]; at=A(x,y,z); T=np.asarray(T)
    p.slab(P,-.12,.12,'Cloth',cloth,T=T,at=at,bevel=0,grid=True); p.band(P,-.05,.32,.1,.24,'Gold',mark if not isinstance(mark,tuple) else mark[0],0,T=T,at=at,grid=False); q=T@A(0,-h*.45,.14)+at
    emblem(p,w*.3,q,T,'Glow',mark if not isinstance(mark,tuple) else mark[1],.1,ring=False)
    p.box(*(T@A(0,-.2,0)+at),w*1.2,.5,.5,'Gold','#8c7bb8',.08,T)
def books(p,x,y,z,w,h,rng,T=np.eye(3),d=1.2):
    """one shelf full of books. x left end, faces +Z"""
    T=np.asarray(T); c=0; COL=('#5b3a7d','#7a2f55','#2f3f7a','#6d5230','#3b2a57','#8a6b3a','#46305f','#2c4a5c','#7d4a8c')
    while c<w-.4:
        b=rng.uniform(.45,1.0)*1.5; b=min(b,w-c); u=h*rng.uniform(.68,.95); k=COL[rng.integers(len(COL))]
        q=T@A(c+b/2,0,0)+A(x,y,z); p.box(q[0],q[1],q[2],b*.94,u,d*rng.uniform(.8,1),'Wood',k,0,T,grid=False,flat=True)
        if rng.random()<.45: q=T@A(c+b/2,0,d*.5)+A(x,y,z); p.box(q[0],q[1]+u*.62,q[2],b*.95,u*.09,.12,'Gold','#d9a94a',0,T,grid=False,flat=True)
        c+=b
def steps(p,w,z,n,rise=.55,run=1.5,col=S1,y=0,edge=None,x=0):
    """stairs up to the back (-Z), top edge at z"""
    for i in range(n): p.box(x,y,z+run*(n-1-i)/2+0,w+ (n-1-i)*1.2,rise*(i+1),run*(n-i),'Stone',col,.08); 
    if edge: p.box(x,y+rise*n-.12,z+run/2+run*0+.03,w,.16,.16,'Glow',edge,0,grid=False)
def bake(D,lights,shadow=True,zones=('Stone','Trim','Gold','Wood','Cloth','Leaf','Floor')):
    """coloured light painted into the points: (place, colour, power, reach)"""
    T=np.concatenate([v[0][v[2]] for z,v in D.items() if z in zones and z!='Glass'])
    for z in D:
        if z not in zones: continue
        V,N,F,C=D[z]; add=np.zeros_like(C)
        for at,col,pw,far in lights:
            d=A(*at)-V; r=np.linalg.norm(d,axis=1); k=r<far
            if not k.any(): continue
            u=d[k]/np.maximum(r[k,None],1e-6); l=np.clip((N[k]*u).sum(1)*.75+.25,0,1)*np.clip(1-(r[k]/far)**2,0,1)**2*pw
            if shadow:
                t,i=tr(T,V[k]+N[k]*.06,u,1,far); l=np.where((i[:,0]>=0)&(t[:,0]<r[k]-.5),l*.12,l)
            add[k]+=l[:,None]*H(col)
        D[z]=(V,N,F,np.clip(C*(1+add*1.25)+add*.26,0,1))
    return D
def save(n,p,lights=(),L=9,ao=.55,far=6.,floor=True,rays=48,shadow=True):
    D=finish(p,ao=ao,far=far,floor=floor,rays=rays); D=bake(D,lights,shadow) if len(lights) else D
    pickle.dump((D,p.B),open(f'/root/ax/out/{n}.pkl','wb')); pickle.dump(getattr(p,'FLAGS',[]),open(f'/root/ax/out/{n}.flags','wb')); print(n,{k:len(v[2]) for k,v in D.items()},'=',sum(len(v[2]) for v in D.values()),'blocks',len(p.B),flush=True); return D
