"""Better models for things that stand around often: cars, hedges, grass, drums, cable drums, vents. Same size and same place as before.
Zones as in the maps: P paint (gets its colour from the map), R own colours, V glass, G glows, X rusty metal, W wood, M metal, N/O leaves."""
import sys; sys.path[:0]=['/root/ar','/root/mp','/root/lod']
from arkit import *
class M_(B):
    def __init__(s): super().__init__(); s.k='R'
    def on(s,z): s.k=z; return s
    def box(s,c,size,col,R=np.eye(3),bev=.02):
        if max(size)>1.3 or min(size)>.3: return super().box(c,size,col,R,bev)
        h=np.asarray(size,float)/2; V=[];N=[];F=[]
        for a in range(3):
            for g in(-1,1):
                n=np.zeros(3); n[a]=g; u=np.zeros(3); u[(a+1)%3]=1; w=np.cross(n,u); i=len(V); V+=[(n+u*x+w*y)*h for x,y in((-1,-1),(1,-1),(1,1),(-1,1))]; N+=[n]*4; F+=[(i,i+1,i+2),(i,i+2,i+3)]
        s.add(np.array(V)@np.asarray(R).T+c,np.array(N)@np.asarray(R).T,H(col),F)
def done(b,ao=.8,far=2.5,ground=0.,rays=40,noao=('G','V')):
    D={k:[np.concatenate(o[0]),np.concatenate(o[1]),np.concatenate(o[3]),np.concatenate(o[2])] for k,o in b.P.items()}
    T=np.ascontiguousarray(np.concatenate([d[0][d[2]] for z,d in D.items() if z!='G']).reshape(-1,3),np.float32)
    for z,d in D.items():
        if z in noao: continue
        P,N=np.ascontiguousarray(d[0],np.float32),np.ascontiguousarray(d[1],np.float32); q=np.zeros(len(P),np.float32); L_.ao(fp(T),len(T)//3,fp(P),fp(N),len(P),ctypes.c_float(far),ctypes.c_float(ground),rays,fp(q)); d[3]=np.clip(d[3]*(1-ao*np.clip(q,0,1))[:,None],0,1)
    return {z:tuple(d) for z,d in D.items()}
TYRE,DARK,RUB,ALU,CHR='1b1c1f','202226','2a2c31','b9bec6','d5d9df'
def wheel(b,x,z,r=1.17,w=.86,g=1,rim=ALU,spokes=5):
    c=np.array([x,r,z]); M=np.eye(3) if g>0 else rot((0,1,0),180); b.on('R')
    ri=r*.68; b.lathe(c,M,[(r*.90,-w/2),(r,-w*.32),(r,w*.34),(r*.92,w/2),(ri,w*.44)],TYRE,16)
    b.lathe(c,M,[(ri,w*.45),(ri*.91,w*.42),(ri*.88,w*.12),(0,w*.10)],[rim,'5a5e66','2b2d32'],16)
    for i in range(spokes):
        a=2*np.pi*i/spokes+.3; d=np.array([math.cos(a),math.sin(a),0]); s=np.array([-math.sin(a),math.cos(a),0]); q=[(.0,.36,.17),(.93,.42,.13)]; P=np.stack([np.stack([d*ri*u-s*ri*k,d*ri*u+s*ri*k])+np.array([0,0,w*h]) for u,h,k in q]); b.grid(P@M.T+c,H(rim))
        for sg in(-1,1): b.grid(np.stack([np.stack([d*ri*u+s*ri*k*sg+[0,0,w*h],d*ri*u+s*ri*k*sg+[0,0,w*(h-.14)]]) for u,h,k in q])@M.T+c,H(rim)*.6,flip=sg>0)
    b.lathe(c,M,[(ri*.22,w*.36),(ri*.19,w*.45),(0,w*.45)],CHR,8)
class Car:
    """lofted body. top(x): height of the bonnet, belt line and boot; wid(x): half width; arches at the wheels"""
    def __init__(s,b,top,wid,ax,r=1.17,sill=.95,x0=-6.3,x1=6.3,crown=.10):
        s.b,s.top,s.wid,s.ax,s.r,s.sill,s.x0,s.x1,s.cr=b,top,wid,ax,r,sill,x0,x1,crown
    def bot(s,x):
        y=np.full(np.shape(x),s.sill)
        for a in s.ax: R=s.r*1.20; d=np.abs(x-a); y=np.maximum(y,np.where(d<R,s.r+np.sqrt(np.maximum(R*R-d*d,0)),0))
        return y
    PR=np.array([(0,.955),(.40,1.0),(.66,.985),(.86,.955),(.955,.895),(1.,.79),(1.012,.45),(1.02,0)])
    def side(s,x,v): # v 0 sill .. 1 middle of the top
        x=np.asarray(x,float); t,w=s.top(x),s.wid(x); i=np.linspace(0,1,len(s.PR)); yf,zf=np.interp(v,i,s.PR[:,0]),np.interp(v,i,s.PR[:,1]); bt=s.bot(x); y=bt+(t-bt)*np.minimum(yf,1)+np.maximum(yf-1,0)*50*.1*s.cr; return y,w*zf
    def build(s,paint='P'):
        xs=[s.x0,s.x1,*np.linspace(s.x0,s.x1,13)]
        for a in s.ax: xs+=list(a+s.r*1.20*np.cos(np.linspace(0,np.pi,9)))
        xs=np.unique(np.round(xs,3)); xs=xs[np.concatenate([[True],np.diff(xs)>.22])]; vs=np.linspace(0,1,len(s.PR)); X,V=np.meshgrid(xs,vs)
        for g in(1,-1):
            f=lambda x,v:(lambda q:np.stack([x,q[0],g*q[1]],-1))(s.side(x,v)); S=Surf(s.b,f,flip=g>0); s.b.on(paint); s.b.grid(f(X,V),np.ones(3)*1.,flip=g<0)
            if g>0: s.L=S
            else: s.R=S
            y,z=s.side(xs,0*xs); s.b.on('R'); e=np.stack([np.stack([xs,y,g*z],-1),np.stack([xs,y+.02,g*(z-.55)],-1)]); s.b.grid(e,H(DARK),flip=g<0) # edge of the arches, inwards
        for xe,sg in((s.x1,1),(s.x0,-1)): # front and back
            y,z=s.side(np.full(9,xe),np.linspace(0,1,9)); P=np.stack([np.stack([0*y+xe,y,z*k],-1) for k in(1,.5,0,-.5,-1)],1); s.b.on(paint); s.b.grid(P,np.ones(3),flip=sg<0)
        s.xs=xs
    def panel(s,g,pts_bot,pts_top,zone,col,off,n=(8,3),edge=0): # a sheet between two lines on the body sides
        pass
def quad(b,zone,A,B_,C,D_,col,n=6,m=3,bulge=0.,off=None,shade=None): # soft sheet with four corners A B (bottom), D C (top)
    u,v=np.meshgrid(np.linspace(0,1,n+1),np.linspace(0,1,m+1)); A,B_,C,D_=(np.asarray(q,float) for q in(A,B_,C,D_)); P=(A*(1-u)[...,None]+B_*u[...,None])*(1-v)[...,None]+(D_*(1-u)[...,None]+C*u[...,None])*v[...,None]; nn=unit(np.cross(B_-A,D_-A)); P=P+nn*((bulge*4*u*(1-u))[...,None]+(off or 0)); b.on(zone); c=H(col)
    if shade is not None: c=c*(1+shade*(v-.5))[...,None]
    b.grid(P,c); return P
def frame_(b,P,w,col,lift=.02): # dark rubber behind a window, a little bigger
    m=P.mean((0,1)); n=unit(np.cross(P[0,-1]-P[0,0],P[-1,0]-P[0,0])); d=P-m; l=np.linalg.norm(P[0,-1]-P[0,0]),np.linalg.norm(P[-1,0]-P[0,0]); b.on('R'); b.grid(m+d*(1+2*w/np.mean(l))-n*.018,H(col))
def lamp(b,c,size,R,front=True): # lamp unit: dark housing, glowing part
    b.on('R'); b.box(c,size,'303238',R,.05); b.on('G'); b.box(np.asarray(c)+R@np.array([size[0]*.30,size[1]*.05,0]),(size[0]*.5,size[1]*.62,size[2]*.80),'fff4dc' if front else 'ff3b2f',R,.04)
def car(kind):
    b=M_(); I=np.eye(3)
    K=dict(A=dict(L=6.38,W=2.72,ax=(3.95,-3.85),hood=((6.35,2.55),(5.6,2.92),(4.2,3.16),(2.7,3.32),(0,3.38),(-3.6,3.40),(-4.6,3.36),(-5.9,3.14),(-6.35,2.8)),roof=((2.75,3.30),(.95,5.08),(.2,5.30),(-1.2,5.36),(-2.4,5.16),(-4.15,3.38)),rw=2.14,doors=((1.9,-.55),(-.55,-2.75)),rear=(-2.62,-4.05)),
      B=dict(L=6.38,W=2.72,ax=(3.95,-3.85),hood=((6.35,2.6),(5.6,2.98),(4.2,3.2),(2.7,3.36),(0,3.42),(-4,3.46),(-5.9,3.42),(-6.35,3.0)),roof=((2.75,3.34),(1.05,5.16),(.2,5.42),(-2.4,5.50),(-4.6,5.32),(-6.05,3.40)),rw=2.18,doors=((1.95,-.5),(-.5,-2.7)),rear=(-4.75,-5.85)),
      V=dict(L=6.38,W=2.76,ax=(4.15,-3.75),hood=((6.38,2.7),(6.0,3.1),(5.3,3.34),(4.3,3.5),(0,3.5),(-6.38,3.5)),roof=((4.75,3.44),(2.95,5.70),(2.1,6.02),(0,6.12),(-5.7,6.10),(-6.34,5.9),(-6.40,3.5)),rw=2.42,doors=((3.4,.9),),rear=None))[kind]
    top=lambda x:ease(x,[(a,c) for a,c in K['hood']]) if False else np.interp(x,[a for a,_ in sorted(K['hood'])],[c for _,c in sorted(K['hood'])]); W=K['W']; L=K['L']
    tr=dict(A=.10,B=.05,V=.0)[kind]; wid=lambda x:W*(1-np.where(np.asarray(x)>0,.115,tr)*np.clip((np.abs(x)-4.3)/2.1,0,1)**2.2); c=Car(b,top,wid,K['ax'],x0=-L+.05,x1=L-.05); c.build()
    # cabin
    rk=sorted(K['roof']); rx=np.array([a for a,_ in rk]); ry=np.array([q for _,q in rk]); xs=np.unique(np.concatenate([rx,np.linspace(rx[0],rx[-1],9)])); roof=lambda x:np.interp(x,rx,ry); SEC=np.array([(0,.985),(.45,.93),(.80,.87),(.95,.79),(.99,.66),(1.005,.33),(1.01,0)]); bw=W*(1.0 if kind=='V' else .985); SK=.60 if kind=='V' else .40
    def cab(x,v,g): t,h=np.minimum(top(x)-SK,roof(x)-.02),roof(x); i=np.linspace(0,1,len(SEC)); yf,zf=np.interp(v,i,SEC[:,0]),np.interp(v,i,SEC[:,1]); q=np.clip((h-t-SK)/1.9,0,1); zz=bw*(.95*(1-q)+q*np.where(zf>.6,1-(1-zf)*(1-K['rw']/W)/.145*.72,zf)); return np.stack([x,t+(h-t)*yf,g*np.where(zf>.6,zz,bw*zf*(K['rw']/W)*1.02)],-1)
    X,V=np.meshgrid(xs,np.linspace(0,1,len(SEC)))
    for g in(1,-1): b.on('P'); b.grid(cab(X,V,g),np.ones(3),flip=g<0)
    GL='1d2730'
    def on_cab(x,y,g,off): i=np.linspace(0,1,len(SEC)); t=np.minimum(top(x)-SK,roof(x)-.02); v=np.interp((y-t)/(roof(x)-t),SEC[:,0],i); return cab(x,v,g)+np.array([0,.25*off,g*off])
    def side(poly,g): # bottom front, bottom back, top back, top front (x,y)
        a,b2,c2,d=(np.array(q,float) for q in poly); m=(a+b2+c2+d)/4
        for zone,col,off,k,n in(('R','121316',.022,1.0,(5,3)),('V',GL,.040,.90,(5,3))):
            u,v=np.meshgrid(np.linspace(0,1,n[0]+1),np.linspace(0,1,n[1]+1)); q=((a+(m-a)*0)*(1-u)[...,None]+b2*u[...,None])*(1-v)[...,None]+(d*(1-u)[...,None]+c2*u[...,None])*v[...,None]
            if k<1: w,h=abs(a[0]-b2[0]),abs(d[1]-a[1]); q=m+(q-m)*np.array([1-.16/w,1-.18/h])
            b.on(zone); b.grid(on_cab(q[...,0],q[...,1],g,off),(H(col)*(1+.3*(v-.5))[...,None]),flip=g>0)
    # windscreen and back window
    ws=[a for a in rk if a[0]>0][::-1]; f0,f1=rk[-1],rk[-2]; zb,zt=bw*.86,K['rw']*.86
    p0=np.array([f0[0]-.12*(f0[0]-f1[0]),f0[1]+.12*(f1[1]-f0[1])]); p1=np.array([f0[0]-.93*(f0[0]-f1[0]),f0[1]+.93*(f1[1]-f0[1])]); P=quad(b,'V',(p0[0],p0[1],zb),(p0[0],p0[1],-zb),(p1[0],p1[1],-zt),(p1[0],p1[1],zt),GL,6,2,.10,.05,.3); frame_(b,P,.10,'17181b')
    for s_ in(-.45,.35): b.on('R'); b.tube([[p0[0]+.10,p0[1]+.02,s_*2.3],[p0[0]-.55,p0[1]+.72,s_*2.3+1.05]],.028,'17181b',4)
    if K['rear']:
        r0,r1=K['rear'][1],K['rear'][0]; y0,y1=roof(r0)+.10 if kind=='A' else roof(r0)+.25,roof(r1)-.12; P=quad(b,'V',(r0+(.05 if kind=='A' else .16),y0,-zb*.96),(r0+(.05 if kind=='A' else .16),y0,zb*.96),(r1,y1,zt*.94),(r1,y1,-zt*.94),GL,6,2,.07,.05,.3); frame_(b,P,.10,'17181b')
    for g in(1,-1):
        if kind=='A': W_=[((1.92,3.62),(-.42,3.62),(-.42,4.98),(.72,4.86)),((-.66,3.62),(-3.0,3.62),(-2.22,4.80),(-.66,4.98))]
        elif kind=='B': W_=[((1.98,3.66),(-.40,3.66),(-.40,5.10),(.80,4.94)),((-.62,3.66),(-2.75,3.66),(-2.75,5.12),(-.62,5.10)),((-2.97,3.66),(-5.15,3.70),(-4.42,4.98),(-2.97,5.12))]
        else: W_=[((3.62,3.78),(1.05,3.78),(1.05,5.52),(2.52,5.44))]
        for w in W_: side(w,g)
        S=c.L if g>0 else c.R; b.on('R'); iv=lambda f:f
        def seam(xy,w=.035,col='141518'): S.line(xy,w,col,.012)
        for d0,d1 in K['doors']:
            for x in(d0,d1): seam([(x,v) for v in np.linspace(.05 if min(abs(x-a) for a in K['ax'])>1.5 else .30,.80,5)])
        seam([(x,.045) for x in np.linspace(K['ax'][1]+1.5,K['ax'][0]-1.5,4)],.16,'26282d')
        for d0,d1 in K['doors']: y,z=c.side(d1+.55,.66); b.box((d1+.62,y,g*(z+.05)),(.62,.12,.09),'2a2c31',I,.03)
        if kind=='V': # sliding door rail
            S.line([(x,.80) for x in np.linspace(.6,-5.4,8)],.10,'26282d',.02); [seam([(x,v) for v in np.linspace(.08,.80,5)]) for x in(.6,-2.2)]
        # mirrors
        mx=K['doors'][0][0]-.12; y=top(mx)+.32; b.on('P'); b.box((mx,y+.12,g*(W+.30)),(.34,.44,.56),'ffffff',rot((0,1,0),-g*12),.12); b.on('R'); b.box((mx+.02,y-.06,g*(W+.02)),(.20,.14,.40),RUB,I,.03); b.on('V'); b.box((mx-.18,y+.12,g*(W+.31)),(.03,.32,.44),'5d6b78',rot((0,1,0),-g*12),.01)
        for a in K['ax']: wheel(b,a,g*(W-.42),g=g); t=np.linspace(-6,186,11); R=c.r*1.215; S2=[np.array([a+R*math.cos(math.radians(q)),c.r+R*math.sin(math.radians(q))]) for q in t]; b.on('R'); pts=np.array([[x,y,g*(wid(x)*.988+.005)] for x,y in S2]); pts=pts[pts[:,1]>c.sill-.05]; b.sweep(pts,np.repeat([[0,0,g]],len(pts),0),.12,.05,'26282d',edge='34363c')
        # lamps
        def lampset(x0,x1,v0,v1,glow,xe,yy,zz,h,w):
            for zone,col,off,k in(('R','26282d',.030,0),('G',glow,.050,.07)): b.on(zone); S.sheet(np.linspace(x0+k*(1 if x1>x0 else -1),x1,4),np.linspace(v0+k*.6,v1-k*.6,3),col,off)
            b.on('R'); b.box((xe,yy,g*zz),(.10,h,w),'26282d',I,.03); b.on('G'); b.box((xe+(.03 if xe>0 else -.03),yy,g*zz),(.10,h*.62,w*.84),glow,I,.03)
        hf,hr=top(L-.1),top(-L+.1); yy=lambda v,x:float(c.side(np.array([x]),v)[0][0]); W0=float(wid(np.array([L-.05]))[()] if np.ndim(wid(np.array([L-.05])))==0 else wid(np.array([L-.05]))[0])
        lampset(5.35,L-.08,.36,.60,'fff4dc',L-.05,(yy(.36,L-.06)+yy(.60,L-.06))/2,W0*.74,yy(.60,L-.06)-yy(.36,L-.06),W0*.52)
        v0,v1=((.36,.60) if kind=='A' else (.34,.70)); yy_=(yy(v0,-L+.06)+yy(v1,-L+.06))/2; hh=yy(v1,-L+.06)-yy(v0,-L+.06); zz,ww=W0*(.74 if kind=='A' else .86),W0*(.50 if kind=='A' else .28); b.on('R'); b.box((-L+.05,yy_,g*zz),(.12,hh,ww),'26282d',I,.03); b.on('G'); b.box((-L+.01,yy_,g*zz),(.12,hh*.7,ww*.86),'ff3b2f',I,.03)
    # bumpers, grille, plates, floor
    b.on('R'); w=wid(L-.2)
    for sg,x in((1,L-.12),(-1,-L+.12)):
        P=np.array([[x-sg*1.05,0,w*1.05],[x-sg*.25,0,w*1.02],[x+sg*.10,0,w*.78],[x+sg*.18,0,0],[x+sg*.10,0,-w*.78],[x-sg*.25,0,-w*1.02],[x-sg*1.05,0,-w*1.05]]); Q=spline(P,11); G=np.stack([Q+[0,y,0]-np.array([sg*i,0,0]) for y,i in((.72,.22),(.80,.02),(1.30,0),(1.62,.04),(1.72,.20))]); b.grid(G,np.stack([np.full((11,3),k)*H('34363c') for k in(.7,1,1.05,1.1,1.2)]),flip=sg<0)
        b.box((x+sg*.20,1.46 if sg>0 else 1.95,0),(.05,.34,1.25),'eceff2',I,.02); b.box((x+sg*.225,1.46 if sg>0 else 1.95,0),(.02,.16,.95),'30343c',I,.005)
    b.box((L-.05,2.12,0),(.12,.42,2.3),'17181b',I,.05); [b.box((L+.02,1.98+i*.12,0),(.05,.035,2.2),'70757e',I,.01) for i in range(3)]; b.star((L+.06,2.14,0),(1,0,0),.19,.08,.04,CHR)
    b.box((0,1.42,0),(L*1.86,1.0,W*1.52),'141518',I,.05); b.tube([[-L+.9,.70,-1.3],[-L-.02,.70,-1.3]],.11,'6b6f77',8)
    b.on('R'); b.line_=0
    # bonnet and boot lines
    if kind!='V':
        for S in(c.L,c.R): S.line([(x,.80) for x in np.linspace(2.9,5.7,5)],.035,'141518',.012)
    else:
        b.box((-L-.02,4.6,0),(.03,2.9,.05),'141518',I,.005); [b.box((-L-.05,3.3,g*.35),(.09,.34,.12),'2a2c31',I,.03) for g in(-1,1)]; [quad(b,'V',(-L-.0,4.35,-g*.35 if g<0 else .35+1.45),(-L-.0,4.35,-g*.35-g*1.45*-1 if g<0 else .35),(-L+.02,5.45,.35 if g<0 else .35),(-L+.02,5.45,1.75 if g<0 else 1.75),GL,3,2,0,.05) for g in()]
        for g in(-1,1): b.on('V'); b.box((-L-.035,4.95,g*1.12),(.05,1.05,1.35),GL,I,.02)
    return done(b)

def pickup():
    b=M_(); I=np.eye(3); W,L=3.12,8.45; hood=((8.45,3.75),(7.9,4.35),(6.4,4.72),(3.9,4.92),(1.0,4.95),(-1.95,4.95),(-2.05,3.35),(-8.45,3.35)); hs=sorted(hood); top=lambda x:np.interp(x,[a for a,_ in hs],[c for _,c in hs]); wid=lambda x:W*(1-np.where(np.asarray(x)>0,.09,.0)*np.clip((np.abs(x)-6)/2.4,0,1)**2.2)
    c=Car(b,top,wid,(5.55,-5.3),r=1.62,sill=1.75,x0=-L+.05,x1=L-.05); c.build(); GL='1d2730'
    # bed: walls, floor, tail gate
    for g in(1,-1):
        b.on('P'); b.box((-5.25,4.15,g*(W-.16)),(6.42,1.72,.34),'ffffff',I,.08); b.on('R'); b.box((-5.25,5.04,g*(W-.16)),(6.44,.10,.40),RUB,I,.03); [b.box((-5.25+i*1.55,4.1,g*(W-.36)),(.10,1.4,.06),'2a2c31',I) for i in(-1,0,1)]
    b.on('P'); b.box((-8.30,4.15,0),(.30,1.72,W*2-.36),'ffffff',I,.07); b.on('R'); b.box((-8.47,4.45,0),(.08,.34,1.3),RUB,I,.03); b.box((-5.2,3.42,0),(6.1,.14,W*2-.6),'2b2d32',I,.02); [b.box((-5.2,3.52,z),(6.0,.07,.22),'383b42',I,.01) for z in(-2.1,-1.05,0,1.05,2.1)]
    for sg in(-1,1): b.box((-5.3,3.8,sg*2.35),(2.9,.7,.75),'2f3238',I,.12)
    # cabin
    rk=((-2.0,4.9),(-1.86,7.05),(-1.2,7.22),(.6,7.24),(1.5,7.08),(3.75,4.86)); rx=np.array([a for a,_ in rk]); ry=np.array([q for _,q in rk]); roof=lambda x:np.interp(x,rx,ry); xs=np.unique(np.concatenate([rx,[-.3,2.2,3.0]])); SEC=np.array([(0,.985),(.45,.94),(.80,.885),(.95,.80),(.99,.66),(1.005,.33),(1.01,0)])
    def cab(x,v,g): t=np.minimum(4.55,roof(x)-.02); h=roof(x); i=np.linspace(0,1,len(SEC)); yf,zf=np.interp(v,i,SEC[:,0]),np.interp(v,i,SEC[:,1]); return np.stack([x,t+(h-t)*yf,g*W*.985*zf],-1)
    X,V=np.meshgrid(xs,np.linspace(0,1,len(SEC)))
    for g in(1,-1): b.on('P'); b.grid(cab(X,V,g),np.ones(3),flip=g<0)
    y_=np.linspace(0,1,len(SEC)); e=cab(np.full(len(SEC),-1.86),y_,1); b.on('P'); b.grid(np.stack([e*[1,1,k] for k in(1,.5,0,-.5,-1)],1),np.ones(3),flip=True); P=quad(b,'V',(-1.98,5.35,-2.1),(-1.98,5.35,2.1),(-1.90,6.75,1.95),(-1.90,6.75,-1.95),GL,4,2,0,.03,.3); frame_(b,P,.10,'17181b')
    f=lambda k,z:(3.75+(1.5-3.75)*k,4.86+(7.08-4.86)*k,z); P=quad(b,'V',f(.10,W*.87),f(.10,-W*.87),f(.92,-W*.76),f(.92,W*.76),GL,6,2,.10,.05,.3); frame_(b,P,.11,'17181b')
    for g in(1,-1):
        i=np.linspace(0,1,len(SEC)); poly=[np.array(q) for q in((2.75,5.22),(-1.45,5.22),(-1.45,6.80),(1.28,6.80))]; m=sum(poly)/4
        for zone,col,off,k in(('R','121316',.022,0),('V',GL,.042,1)):
            u,v=np.meshgrid(np.linspace(0,1,6),np.linspace(0,1,4)); q=(poly[0]*(1-u)[...,None]+poly[1]*u[...,None])*(1-v)[...,None]+(poly[3]*(1-u)[...,None]+poly[2]*u[...,None])*v[...,None]; q=m+(q-m)*(np.array([1-.18/4.2,1-.2/1.6]) if k else 1); t=np.minimum(4.55,roof(q[...,0])-.02); vv=np.interp((q[...,1]-t)/(roof(q[...,0])-t),SEC[:,0],i); b.on(zone); b.grid(cab(q[...,0],vv,g)+np.array([0,.2*off,g*off]),H(col)*(1+.3*(v-.5))[...,None],flip=g>0)
        S=c.L if g>0 else c.R; b.on('R'); [S.line([(x,v) for v in np.linspace(.05,.80,5)],.04,'141518',.012) for x in(3.0,-1.5)]; y,z=c.side(np.array([-.8]),.62); b.box((-.8,float(y[0]),g*(float(z[0])+.05)),(.7,.14,.10),'2a2c31',I); b.box((0,2.0,g*(W+.12)),(6.6,.16,.62),'2a2c31',I,.05)
        b.on('P'); b.box((2.95,5.72,g*(W+.42)),(.40,.78,.72),'ffffff',rot((0,1,0),-g*10),.12); b.on('R'); b.box((3.0,5.36,g*(W+.10)),(.24,.16,.5),RUB,I); b.on('V'); b.box((2.73,5.72,g*(W+.43)),(.04,.6,.56),'5d6b78',rot((0,1,0),-g*10))
        for a in c.ax: wheel(b,a,g*(W-.42),r=1.62,w=1.15,g=g,spokes=6); t=np.linspace(-4,184,11); R=1.62*1.21; pts=np.array([[a+R*math.cos(math.radians(q)),1.62+R*math.sin(math.radians(q)),g*(float(wid(a))*.99)] for q in t]); b.on('R'); b.sweep(pts,np.repeat([[0,0,g]],len(pts),0),.30,.16,'2a2c31',edge='3a3d44')
        b.on('R'); b.box((L-.10,3.52,g*2.18),(.16,.74,1.30),'26282d',I,.05); b.on('G'); b.box((L-.03,3.55,g*2.18),(.10,.46,1.05),'fff4dc',I); b.on('R'); b.box((-L+.0,3.1,g*2.75),(.10,1.3,.42),'26282d',I); b.on('G'); b.box((-L-.05,3.1,g*2.75),(.08,1.1,.32),'ff3b2f',I)
    b.on('R'); b.box((L-.06,3.42,0),(.16,1.02,2.9),'17181b',I,.05); [b.box((L+.05,3.12+i*.30,0),(.08,.12,2.8),'8a8f98',I) for i in range(3)]; b.star((L+.12,3.42,0),(1,0,0),.28,.11,.05,CHR)
    for sg in(1,-1): b.box((sg*(L+.05),2.15,0),(.62,.66,W*2-.1),'3a3d44',I,.16); b.box((sg*(L+.38),2.2,0),(.05,.40,1.5),'eceff2',I)
    b.box((0,2.2,0),(L*1.8,1.1,W*1.5),'141518',I,.05); b.tube([[-L+1.4,1.35,-1.7],[-L-.1,1.35,-1.7]],.15,'6b6f77',8)
    b.on('W'); b.box((-6.2,4.35,.9),(2.6,1.6,2.4),'b48a55',I,.05); [b.box((-6.2+sx*1.2,4.35,.9),(.22,1.64,2.46),'96713f',I,.02) for sx in(-1,1)]
    return done(b,ground=0.)

def hedge(L=20.,W=3.7,H_=5.6,seed=3):
    b=M_(); b.on('O'); r=np.random.default_rng(seed); ph=r.uniform(0,6,6); A,C='3f6b2e','6f9a45'
    n=lambda x,y,z:.16*np.sin(1.3*x+ph[0]+1.1*z)+.12*np.sin(2.7*x+ph[1]+2*y)+.08*np.sin(4.9*x+3.1*y+ph[2])
    def f(u,v): # u along, v round the section from the ground over the top
        a=v*np.pi; z=spow(np.cos(a),.42)*W/2; y=spow(np.sin(a),.42)*H_; x=(u-.5)*L; k=1+n(x,y,z)*.35; return np.stack([x*(1-.012*np.sin(a*3)),y*(1+n(x,y,z)*.18),z*k],-1)
    S=Surf(b,f,flip=False); col=lambda u,v:(H(A)*(1-np.sin(np.pi*np.clip(v,0,1))[...,None]**1.5*.55)+H(C)*(np.sin(np.pi*np.clip(v,0,1))[...,None]**1.5*.55))*(.86+.22*np.sin(37*u+9*v+ph[3]))[...,None]
    S.sheet(np.linspace(0,1,15),np.linspace(0,1,10),col)
    for sg,u in((-1,0.),(1,1.)): # ends
        v=np.linspace(0,1,10); E=f(np.full(10,u),v); c=np.array([sg*L/2+sg*.14,0,0]); P=np.stack([E,E*.5+c*.5+[sg*.14,0,0],np.repeat([c],10,0)]); b.grid(P,H(A)*1.1,flip=sg>0)
    q=r.random(420); V_=np.where(q<.36,r.uniform(.002,.16,420),np.where(q<.72,r.uniform(.84,.998,420),r.uniform(.17,.83,420))); vv=np.linspace(0,1,400); Y=f(np.full(400,.5),vv); d=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(Y,axis=0),axis=1))]); V_=np.interp(r.uniform(.02,.98,420)*d[-1],d,vv); u=r.uniform(.0,1.,420); P,N=S.at(u,V_)
    for i in range(420):
        s_=r.uniform(.42,.78); t=unit(np.cross(N[i],r.normal(0,1,3))); w=np.cross(N[i],t); d_=unit(t+N[i]*r.uniform(.15,.75)); c=P[i]-N[i]*.03; q=mix(A,C,.15+.75*P[i][1]/H_*r.uniform(.6,1.25))*r.uniform(.8,1.22); nn=unit(N[i]*1.2+d_*.3); b.add(np.array([c-d_*s_*.4,c+w*s_*.34+N[i]*.05,c+d_*s_*.75,c-w*s_*.34+N[i]*.05]),np.repeat([nn],4,0),np.stack([q*.62,q,q*1.18,q]),[[0,1,2],[0,2,3]])
    return done(b,.7,2.,0.,32)
def spool():
    b=M_(); I=np.eye(3); c=np.array([0,2.5,0]); W1,W2='a9814f','7c5a33'
    for g in(-1,1):
        M=I if g>0 else rot((0,1,0),180); z=1.13
        b.on('W'); b.lathe(c,M,[(2.32,z-.02),(2.5,z),(2.5,z+.30),(2.42,z+.36),(0,z+.36)],[W2,W2,W1,W1],20); b.lathe(c,rot((0,1,0),180)@M,[(2.4,-z),(1.2,-z)],W2,20)
        b.on('R')
        for i in range(-4,5): x=i*.52; h=math.sqrt(max(2.4**2-x*x,0)); b.box(c+M@np.array([x,0,z+.365]),(.035,h*2,.012),'4a3620',M) # gaps between the boards
        for i in range(6): a=i*np.pi/3+.4; b.lathe(c+M@np.array([math.cos(a)*1.45,math.sin(a)*1.45,0]),M,[(.13,z+.36),(.13,z+.44),(0,z+.45)],'5d626b',6)
        b.lathe(c,M,[(.42,z+.36),(.42,z+.43),(.24,z+.43),(.22,z+.2),(0,z+.2)],['5d626b','70757e','2a2c31','17181b'],12)
    n=9; pr=[]
    for i in range(n): w=2.2/n; x=-1.1+i*w; pr+=[(1.78,x+.02),(1.90,x+w*.35),(1.90,x+w*.65),(1.78,x+w-.02)]
    b.lathe(c,I,pr,'26282d',18); b.on('W')
    for g in(-1,1): V=[(g*1.35,0),(g*2.85,0),(g*2.05,1.0)]; P=np.array([[[x,y,z] for x,y in V] for z in(-1.2,1.2)]); b.grid(P[:,[0,2]] if g<0 else P[:,[2,0]],H(W2)); b.grid(P[:,[2,1]] if g<0 else P[:,[1,2]],H(W1)); [b.add(P[k],np.repeat([[0,0,-1 if k==0 else 1]],3,0),H(W2),[[0,1,2]]) for k in(0,1)]
    return done(b,.8,2.)
def drum(r=1.18,h=3.2,holes=False,fire=0,logs=True,seed=1):
    b=M_(); I=rot((1,0,0),-90); q=np.random.default_rng(seed); R1,R2='7d4a30','5b3523'; b.on('X'); k=18
    pr=[(r*.94,0),(r*.99,.04)]
    for y in(h*.33,h*.66): pr+=[(r*.965,y-h*.045),(r*1.0,y-h*.015),(r*1.0,y+h*.015),(r*.965,y+h*.045)]
    pr+=[(r*.965,h-.12),(r*1.0,h-.07),(r*1.0,h),(r*.90,h),(r*.88,h-.14),(r*.88,h*.55)]
    t=np.linspace(0,2*np.pi,k+1); P=np.array([[ [math.cos(a)*x,y,math.sin(a)*x] for a in t] for x,y in pr]); ns=np.sin(np.arange(k+1)*0) ; co=np.array([[mix(R1,R2,.5+.5*math.sin(3*a+y*2.1)+.25*math.sin(7*a-y*3))*(1. if j<len(pr)-3 else .45) for a in t] for j,(x,y) in enumerate(pr)]); b.grid(P,co,wrap=True,flip=True)
    b.lathe((0,0,0),I,[(r*.88,h*.56),(0,h*.60)],'1a1614',14)
    if holes:
        for i in range(5):
            for y in(h*.17,h*.5): a=i*2*np.pi/5+(.6 if y>1 else 0); d=np.array([math.cos(a),0,math.sin(a)]); M=np.stack([[-d[2],0,d[0]],[0,1,0],d],1); b.on('R'); b.box(d*r*.965+[0,y,0],(r*.34,h*.10,.06),'140f0c',M); b.on('G'); b.box(d*r*.972+[0,y-.01,0],(r*.26,h*.055,.06),'ff8a2a',M)
    if fire: # embers and glowing wood
        b.on('G')
        for i in range(9): a=q.uniform(0,6.28); d=q.uniform(0,r*.6); b.gem((math.cos(a)*d,h*.62+q.uniform(0,.12),math.sin(a)*d),q.normal(0,1,3),q.uniform(.3,.5),q.uniform(.12,.2),['ff7a1e','ffb02e','ff5414'][i%3],5)
    if logs:
        b.on('W')
        for i in range(5): a=i*2.5+q.uniform(-.3,.3); d=np.array([math.cos(a),0,math.sin(a)]); p=-d*r*.35+[0,h*.58,0]; e=d*r*q.uniform(.35,.62)+[0,h*q.uniform(1.10,1.28),0]; b.tube([p,(p+e)/2+q.normal(0,.03,3),e],[r*.12,r*.125,r*.115],[H('3a2618'),H('6d4a2c'),H('8a6238')],7)
    return done(b,.8,1.6)
def vent():
    b=M_(); I=rot((1,0,0),-90); b.on('M'); W_,D_='eef1f4','c4c9d0'
    b.lathe((0,0,0),I,[(1.55,0),(1.55,.12),(1.08,.18),(.98,.5),(.98,2.6),(1.10,2.78)],[D_,D_,W_,W_,W_],20); b.lathe((0,0,0),I,[(1.0,1.25),(1.02,1.27),(1.02,1.72),(1.0,1.74)],'2f6fb0',20)
    b.lathe((0,0,0),I,[(1.10,2.62),(1.85,2.78),(2.0,3.05),(1.98,3.55),(1.78,4.10),(1.30,4.52),(.66,4.74),(0,4.8)],[D_,'9da3ac',W_,W_,W_,W_,W_],20)
    for i in range(8): a=i*np.pi/4; b.lathe((math.cos(a)*1.32,0,math.sin(a)*1.32),I,[(.10,.12),(.10,.22),(0,.24)],'70757e',6)
    b.torus((0,3.4,0),rot((1,0,0),90),1.03*1.0,.05,'70757e',n=16,k=4); b.on('M'); b.tube([[2.02,3.15,0],[2.25,3.15,0],[2.25,3.6,0],[2.0,3.6,0]],.05,'d13c2e',5); b.box((0,2.1,1.0),(.62,.42,.05),'e8b92c',np.eye(3),.02)
    return done(b,.8,1.8)
def edgelight():
    b=M_(); I=rot((1,0,0),-90); b.on('M'); b.lathe((0,0,0),I,[(.44,0),(.44,.10),(.36,.18),(.20,.24),(.16,.30),(.16,.66),(.26,.72),(.30,.84),(.30,.92)],['e8b92c','e8b92c','d9a51f','3a3d44','3a3d44','3a3d44','2a2c31','2a2c31'],12)
    b.on('G'); b.lathe((0,0,0),I,[(.27,.92),(.30,1.05),(.28,1.28),(.18,1.44),(0,1.50)],'6fb6ff',12); return done(b,.6,1.)
ALL=dict(SoftCarA=lambda:car('A'),SoftCarB=lambda:car('B'),SoftVan=lambda:car('V'),SoftPickup=pickup,SoftHedge=hedge,SoftCableSpool=spool,SoftFireDrum=lambda:drum(1.58,4.0,True,1,True,2),SoftHyDrum=lambda:drum(1.18,3.2,False,0,True,3),SoftFvFireDrum=lambda:drum(1.33,3.3,True,1,True,4),SoftCsVent=vent,SoftEdgeLight=edgelight)
