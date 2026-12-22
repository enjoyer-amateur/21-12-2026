"""Smooth clothes for R15 bodies. Front = +Z, every piece is centred on its body part.
A piece = patches (grids) with own colours, so trims are sharp and cloth is smooth."""
import numpy as np, math
def H(h): return np.array([int(h[i:i+2],16)/255 for i in(0,2,4)])
class Piece:
    def __init__(s): s.V=[];s.N=[];s.C=[];s.I=[];s.n=0
    def grid(s,P,col,flip=False,wrap=False,double=0):
        """P: rows x cols x 3, col: rows x cols x 3 or colour"""
        r,c,_=P.shape; col=np.broadcast_to(col,(r,c,3)).copy()
        Q=np.concatenate([P[:,-2:-1],P,P[:,1:2]],1) if wrap else P
        du=np.gradient(Q,axis=1); dv=np.gradient(Q,axis=0)
        if wrap: du,dv=du[:,1:-1],dv[:,1:-1]
        n=np.cross(du,dv); l=np.linalg.norm(n,axis=2,keepdims=True); 
        bad=l[...,0]<1e-9; n=n/np.maximum(l,1e-9)
        if bad.any(): m=P.mean((0,1)); d=P-m; d/=np.maximum(np.linalg.norm(d,axis=2,keepdims=True),1e-9); n[bad]=d[bad]
        if flip: n=-n
        i=np.arange(r*c).reshape(r,c); a,b,d,e=i[:-1,:-1],i[:-1,1:],i[1:,:-1],i[1:,1:]
        F=np.concatenate([np.stack([a,b,e],-1).reshape(-1,3),np.stack([a,e,d],-1).reshape(-1,3)])
        if flip: F=F[:,::-1]
        s.add(P.reshape(-1,3),n.reshape(-1,3),col.reshape(-1,3),F)
        if double:
            s.add((P-n*double).reshape(-1,3),-n.reshape(-1,3),col.reshape(-1,3)*.72,F[:,::-1])
            for e0 in (P[0],P[-1],P[:,0],P[:,-1]): pass
    def add(s,V,N,C,F): s.V.append(V);s.N.append(N);s.C.append(np.clip(C,0,1));s.I.append(F+s.n);s.n+=len(V)
    def done(s): return np.concatenate(s.V),np.concatenate(s.N),np.concatenate(s.I),np.concatenate(s.C)
    def ball(s,c,r,col,k=10):
        t=np.linspace(0,2*np.pi,k+1); f=np.linspace(-np.pi/2,np.pi/2,k//2+2)[:,None]; r=np.broadcast_to(r,3)
        s.grid(np.stack([np.sin(t)*np.cos(f)*r[0],np.broadcast_to(np.sin(f),(len(f),k+1))*r[1],np.cos(t)*np.cos(f)*r[2]],-1)+c,H(col) if isinstance(col,str) else col,wrap=True)
    def tube(s,pts,r,col,k=8):
        pts=np.array(pts,float); r=np.broadcast_to(r,len(pts)); T=np.gradient(pts,axis=0); T/=np.linalg.norm(T,axis=1,keepdims=True); up=np.array([0,0,1.]) if abs(T[0][2])<.8 else np.array([1.,0,0]); A=np.cross(T,up); A/=np.linalg.norm(A,axis=1,keepdims=True); B=np.cross(T,A); t=np.linspace(0,2*np.pi,k+1)
        P=pts[:,None]+(A[:,None]*np.cos(t)[None,:,None]+B[:,None]*np.sin(t)[None,:,None])*r[:,None,None]; s.grid(P,H(col),wrap=True,flip=True)
def spow(v,p): return np.sign(v)*np.abs(v)**p
def ring(th,hx,hz,n): return spow(np.sin(th),2/n)*hx,spow(np.cos(th),2/n)*hz
def smooth(y,k): # k: [(y,value)...]
    k=sorted(k); ys=[a for a,_ in k]; vs=[b for _,b in k]; x=np.interp(y,ys,range(len(ys))); i=np.clip(np.floor(x).astype(int),0,len(ys)-2); f=x-i; f=f*f*(3-2*f); v=np.array(vs,float); return v[i]*(1-f)+v[i+1]*f
def folds(th,y,A,seed,long=5,cre=(),w=26):
    r=np.random.default_rng(seed); f=0
    for k in range(3): m=long+k*2-1; f=f+np.sin(m*th+r.uniform(0,6)+1.3*np.sin(y*r.uniform(1,3)+r.uniform(0,6)))*(.55-.13*k)
    f=f*A
    for yc,sp,a in cre: f=f+a*np.sin(w*(y+.10*np.sin(2*th+r.uniform(0,6))+.05*np.sin(3*th)))*np.exp(-((y-yc)/sp)**2)
    return f
def body(pc,ys,hx,hz,n,segs,fold=lambda t,y:0*t*y,shade=None,cx=None,cz=None):
    """segs: [(from(y),to(y),count,colour or f(y)->colour rows,offset)], angles from the front, going right"""
    y=ys[:,None]
    X,Z,N_=(np.asarray(v)[:,None] for v in(hx,hz,n))
    for a,b,k,col,off in segs:
        A,B=np.broadcast_to(np.asarray(a(ys)),ys.shape)[:,None],np.broadcast_to(np.asarray(b(ys)),ys.shape)[:,None]
        th=A+(B-A)*np.linspace(0,1,k+1)[None]; wrap=np.allclose(B-A,2*np.pi)
        f=fold(th,y)*np.ones_like(th); ox,oz=ring(th,X+off+f,Z+off+f,N_)
        P=np.stack([ox+(0 if cx is None else np.asarray(cx)[:,None]),y*np.ones_like(th),oz+(0 if cz is None else np.asarray(cz)[:,None])],-1)
        c=np.asarray(col(ys))[:,None,:] if callable(col) else (H(col) if isinstance(col,str) else col)[None,None]
        q=1+np.clip(f*5.0,-.34,.16)
        if shade is not None: q=q*shade(ys)[:,None]
        pc.grid(P,np.clip(c*q[...,None],0,1),wrap=wrap)
full=lambda k,col,off=0:[(lambda y:-np.pi+0*y,lambda y:np.pi+0*y,k,col,off)]
def grad(base,to,y0,y1,p=1.6):
    a,b=H(base),H(to); return lambda ys:a+(b-a)*(np.clip((ys-y1)/(y0-y1),0,1)**p)[:,None]   # "to" at y0, base at y1
def dense(*k): # rows: (from,to,count) joined
    return np.unique(np.concatenate([np.linspace(a,b,c) for a,b,c in k]))
# --- pieces -----------------------------------------------------------------------------
def torso(o):
    pc=Piece(); ys=dense((-.86,.55,20),(.55,.87,11)); puff=o.get('puff',0)
    hx=smooth(ys,[(-.86,.99),(-.3,.95),(.3,1.02),(.6,1.0),(.76,.80),(.83,.55),(.87,.30)]); hz=smooth(ys,[(-.86,.56),(-.3,.54),(.3,.58),(.6,.55),(.78,.44),(.87,.28)]); n=smooth(ys,[(-.86,3.2),(.6,3.2),(.87,2)])
    F=lambda t,y:folds(t,y,.016,o['seed'],6,((-.55,.3,.02),(.45,.2,.012)))*np.clip((.8-y)*4,0,1)+puff*(np.abs(np.sin((y+.86)*np.pi/.36))**.6-.6)*np.clip((.75-y)*5,0,1)
    op=o['open']; e=lambda y:smooth(y,op); w=o.get('trimw',.11); tr=o['trim']; coat=o['coat'] if not o.get('hem') else o['coat']
    sh=lambda y:np.interp(y,[-.86,-.6,.5,.87],[.86,1,1.04,.92])
    segs=[(lambda y:-e(y),lambda y:e(y),12,o['shirt'],-.03),(e,lambda y:e(y)+w,2,tr,.045),(lambda y:-e(y)-w,lambda y:-e(y),2,tr,.045),(lambda y:e(y)+w,lambda y:2*np.pi-e(y)-w,40,coat,.02)]
    body(pc,ys,hx,hz,n,segs,F,sh)
    # lapels: raised folded cloth from the neck to the chest
    if o.get('lapel'):
        for s in(-1,1):
            v=np.linspace(0,1,9); u=np.linspace(0,1,4); U,Vv=np.meshgrid(u,v); y=.80-.95*Vv; inn=smooth(y.ravel(),op).reshape(y.shape); wid=np.interp(Vv,[0,.25,.45,1],[.30,.42,.46,.0]); th=s*(inn+wid*U)
            X=smooth(y.ravel(),[(-.3,.95),(.3,1.02),(.6,1.0),(.76,.80),(.83,.55)]).reshape(y.shape); Z=smooth(y.ravel(),[(-.3,.54),(.3,.58),(.6,.55),(.78,.44)]).reshape(y.shape); a,b=ring(th,X+.075+.03*U*(1-U)*4,Z+.075+.03*U*(1-U)*4,3.2)
            pc.grid(np.stack([a,y,b],-1),H(o['lapel']),flip=s>0 and False or s<0)
    for i in range(o.get('buttons',0)):
        y=.18-.26*i; t=float(smooth(np.array([y]),op)[0])+w*2.2; pc.ball(np.array([math.sin(t)*.98 if False else ring(t,1.0,.62,3.2)[0],y,ring(t,1.0,.62,3.2)[1]]),(.045,.045,.03),o['metal'],8)
    if o.get('zip'): pc.tube([(0,y,.60 if y<.5 else .52) for y in np.linspace(-.84,.66,8)],.022,o['metal'],6)
    for s in ((-1,1) if o.get('pocket') else ()): # chest pockets
        u,v=np.meshgrid(np.linspace(-.2,.2,5),np.linspace(-.14,.14,4)); th=s*.62+u*1.0; a,b=ring(th,1.06,.64,3.2); pc.grid(np.stack([a,.12+v,b],-1),H(o['trim'])); 
    if o.get('sash'): 
        yy=dense((-.86,-.46,9)); body(pc,yy,np.interp(yy,[-.86,-.66,-.46],[1.02,1.05,1.0]),np.interp(yy,[-.86,-.66,-.46],[.60,.63,.59]),0*yy+3.2,full(40,o['sash'],.02),lambda t,y:.014*np.sin(26*y+2*np.sin(2*t)))
    return pc.done()
def hips(o):
    pc=Piece(); ys=dense((-.34,.30,14)); hx=smooth(ys,[(-.34,.72),(-.2,.93),(.05,.96),(.3,.93)]); hz=smooth(ys,[(-.34,.42),(-.15,.53),(.3,.52)])
    body(pc,ys,hx,hz,0*ys+3,full(36,o['pants']),lambda t,y:folds(t,y,.012,o['seed']+3,5))
    yb=dense((-.04,.17,5)); body(pc,yb,0*yb+1.0,0*yb+.575,0*yb+3.1,full(36,o['belt'],0)); 
    u,v=np.meshgrid(np.linspace(-.17,.17,3),np.linspace(-.13,.13,3)); pc.grid(np.stack([u,v+.065,0*u+.66-.4*u*u],-1),H(o['metal'])); pc.grid(np.stack([u*.55,v*.5+.065,0*u+.675],-1),H(o['belt'])*.7)
    return pc.done()
def arm_up(o):
    pc=Piece(); ys=dense((-.70,.35,14),(.35,.66,9)); wd=o.get('sleeve',1); hx=smooth(ys,[(-.70,.40),(-.55,.47),(.2,.50),(.42,.49),(.56,.38),(.63,.22),(.66,.02)])*wd; puff=o.get('puff',0)
    col=o['coat'] if not o.get('shoulder') else grad(o['coat'],o['shoulder'],.62,.1,1)
    body(pc,ys,hx,hx*.98,smooth(ys,[(-.7,2.6),(.4,3),(.66,2)]),full(26,col,.02),lambda t,y:folds(t,y,.013,o['seed']+5,4,((-.5,.24,.022),(.3,.16,.012)))*np.clip((.6-y)*5,0,1)+puff*(np.abs(np.sin((y+.7)*np.pi/.36))**.6-.6)*np.clip((.55-y)*5,0,1))
    if o.get('armtrim'): yb=dense((-.12,.04,4)); body(pc,yb,0*yb+.53*wd,0*yb+.52*wd,0*yb+2.8,full(24,o['trim'],.02))
    return pc.done()
def arm_low(o):
    pc=Piece(); wd=o.get('cuff',1); ys=dense((-.52,.35,14),(.35,.66,8)); hx=smooth(ys,[(-.52,.50*wd),(-.3,.45*(1+wd)/2),(.1,.44),(.4,.45),(.58,.30),(.66,.02)])*o.get('sleeve',1); puff=o.get('puff',0)
    col=grad(o['coat'],o['hem'],-.52,-.05) if o.get('hem') else o['coat']
    body(pc,ys,hx,hx*.98,smooth(ys,[(-.52,2.6),(.4,2.8),(.66,2)]),full(26,col,.02),lambda t,y:folds(t,y,.013,o['seed']+7,4,((.34,.2,.024),(-.2,.2,.012)))*np.clip((.6-y)*5,0,1)+puff*(np.abs(np.sin((y+.52)*np.pi/.36))**.6-.6)*np.clip((.5-y)*5,0,1))
    yb=dense((-.55,-.36,5)); body(pc,yb,0*yb+.525*wd*o.get('sleeve',1),0*yb+.515*wd*o.get('sleeve',1),0*yb+2.6,full(26,o['trim'],.025))
    th=np.linspace(-np.pi,np.pi,27); a,b=ring(th,.54*wd,.53*wd,2.6); c,d=ring(th,.30,.30,2.6); pc.grid(np.stack([np.stack([c,0*th-.46,d],-1),np.stack([a,0*th-.55,b],-1)]),H(o['trim'])*.35,wrap=True)
    return pc.done()
def leg_up(o):
    pc=Piece(); w=o.get('leg',1); ys=dense((-.76,.4,15),(.4,.74,8)); hx=smooth(ys,[(-.76,.40*w),(-.6,.46*w),(.2,.49),(.5,.47),(.66,.33),(.74,.05)])
    body(pc,ys,hx,hx*1.0,smooth(ys,[(-.76,2.6),(.4,3),(.74,2)]),full(26,o['pants']),lambda t,y:folds(t,y,.013+.03*(w-1),o['seed']+11,4 if w<1.1 else 9,((-.55,.25,.02),(.45,.15,.012)))*np.clip((.66-y)*5,0,1)); return pc.done()
def leg_low(o):
    pc=Piece(); w=o.get('leg',1); ys=dense((-.60,.4,16),(.4,.74,8)); hx=smooth(ys,[(-.60,.49*w**1.6),(-.4,.45*w**1.4),(.1,.43*w),(.4,.45),(.62,.32),(.74,.05)])
    col=grad(o['pants'],o['hem'],-.6,-.05) if o.get('hem') else o['pants']
    body(pc,ys,hx,hx*1.02,smooth(ys,[(-.6,2.6),(.4,2.8),(.74,2)]),full(26,col),lambda t,y:folds(t,y,.013+.03*(w-1),o['seed']+13,4 if w<1.1 else 9,((.42,.2,.02),(-.42,.18,.026)))*np.clip((.66-y)*5,0,1))
    if o.get('boot'): yb=dense((-.60,-.02,9)); body(pc,yb,np.interp(yb,[-.6,-.1,-.02],[.50,.50,.54]),np.interp(yb,[-.6,-.1,-.02],[.52,.50,.54]),0*yb+2.8,full(26,o['shoe'],.03),lambda t,y:folds(t,y,.008,3,3,((-.4,.2,.014),))); yb=dense((-.12,.02,4)); body(pc,yb,0*yb+.555,0*yb+.555,0*yb+2.8,full(26,o['trim'],.03))
    return pc.done()
def foot(o): # y: 0 = ground
    pc=Piece(); th=np.linspace(-np.pi,np.pi,31); 
    def lay(rows,col):
        P=[]
        for y,sx,sz,zc in rows: a,b=ring(th,sx,sz,2.7); P.append(np.stack([a,0*th+y,b+zc],-1))
        pc.grid(np.array(P),H(col),wrap=True)
    lay([(0,.40,.66,.16),(.02,.47,.73,.17),(.13,.49,.75,.17),(.17,.47,.73,.17)],o['sole'])
    r=[(.15,.45,.71,.17),(.26,.455,.70,.165),(.38,.44,.62,.11),(.48,.42,.52,.02),(.58,.42,.45,-.03),(.72,.43,.45,-.03)]; lay(r,o['shoe'])
    f=np.linspace(-1.0,1.0,13); P=[]
    for y,sx,sz,zc in [(.16,.465,.725,.17),(.24,.47,.72,.165),(.33,.45,.665,.135)]: a,b=ring(f,sx,sz,2.7); P.append(np.stack([a,0*f+y,b+zc],-1))
    pc.grid(np.array(P),H(o.get('toe',o['sole'])))
    for i in range(3): z=.50-.13*i; pc.tube([(-.17,.40+.07*i,z),(0,.44+.07*i,z-.01),(.17,.40+.07*i,z)],.022,o['trim'],5)
    return pc.done()
def tail(o): # coat skirt, 0 = middle of the hips. double = seen from inside too
    pc=Piece(); t=o['tail']; L=t['len']; k=48; v=np.linspace(0,1,17)[:,None]; gap=t.get('gap',.62); th=np.linspace(gap,2*np.pi-gap,k+1)[None]; g0=.40
    th=th+(np.pi-th)*(1-v)*-.0; r=np.random.default_rng(o['seed']); hem=(np.abs(((th*t.get('points',9)/(2*np.pi))%1)-.5)*2)*t.get('spike',.25)
    y=.34-(L+hem*np.clip(v*1.4-.4,0,1)/1)*v; fl=t.get('flare',.42)*v**1.15; f=.07*v*np.sin(9*th+1.2*np.sin(3*th))+.02*np.sin(5*th+6*v); a,b=ring(th,1.03+fl+f,.61+fl*1.0+f,3.0-.6*v)
    P=np.stack([a,y*np.ones_like(th),b],-1); q=np.clip(1+f*2.6,.6,1.18)*(1-.18*v); base=H(o['coat']); c=np.broadcast_to(base,P.shape)*q[...,None]
    if o.get('hem'): m=np.clip((v-.45-.10*np.sin(9*th))/.5,0,1)**1.5; c=c*(1-m[...,None])+H(o['hem'])*m[...,None]
    e=np.minimum(np.arange(k+1),k-np.arange(k+1))<=1; c=np.where(e[None,:,None],H(o['trim']),c)
    pc.grid(P,c,double=.045); return pc.done()
def cape(o): # 0 = middle of the chest
    pc=Piece(); t=o['cape']; k=30; v=np.linspace(0,1,19)[:,None]; u=np.linspace(-1,1,k+1)[None]; L=t['len']; w=.92+.62*v; f=.11*v*np.sin(8*u+.6)+.03*np.sin(5*u+5*v)
    hem=t.get('spike',0)*np.abs((((u+1)*3.5)%1)-.5)*2*v**3
    P=np.stack([-u*w*(1),(.80-(L+hem)*v)*np.ones_like(u),-(.68+.72*v**.9+.10*(1-u*u)*v+f)*np.ones_like(u)],-1); c=np.broadcast_to(H(t['col']),P.shape)*np.clip(1+f*2.4,.6,1.2)[...,None]*(1-.15*v[...,None])
    if o.get('hem'): m=np.clip((v-.5)/.5,0,1)**1.6; c=c*(1-m[...,None])+H(o['hem'])*m[...,None]
    e=(np.minimum(np.arange(k+1),k-np.arange(k+1))<=0)[None,:]|(np.arange(19)>=18)[:,None]; c=np.where(e[...,None],H(o['trim']),c); pc.grid(P,c,double=.05); return pc.done()
def neck(o): # collar and scarf, 0 = middle of the chest
    pc=Piece(); kind=o.get('collar','fold')
    if kind in('fold','high'):
        h=.34 if kind=='fold' else .52; gap=.55; th=np.linspace(gap,2*np.pi-gap,33)[None]; rows=np.array([[.42,.36,.74],[.47,.42,.74+h*.55],[.53+(.10 if kind=='high' else 0),.48+(.08 if kind=='high' else 0),.74+h]]+([[.68,.62,.74+h*.62],[.80,.68,.74+h*.05]] if kind=='fold' else [])); 
        P=[]
        for sx,sz,y in rows: a,b=ring(th[0],sx,sz,2.5); P.append(np.stack([a,y+.10*np.cos(th[0])*(-1 if y>.8 else 0),b],-1))
        pc.grid(np.array(P),H(o['trim'] if kind=='fold' else o['coat']),double=.05)
    if kind=='fur':
        for i in range(14): a=(i+.5)/14*2*np.pi; pc.ball(np.array([math.sin(a)*.62,.86+.05*(i%2),math.cos(a)*.52]),.20,o['trim'],8)
    if o.get('scarf'):
        t=np.linspace(0,2*np.pi,33); s=np.linspace(0,2*np.pi,13)[:,None]; R=.50+.035*np.sin(5*t); P=np.stack([np.sin(t)*(R+.20*np.cos(s))*1.12,.93+.05*np.sin(2*t+1)+.21*np.sin(s)*np.ones_like(t),np.cos(t)*(R+.20*np.cos(s))*.98],-1); q=1+.16*np.sin(3*s+4*t); pc.grid(P,H(o['scarf'])*q[...,None],wrap=True)
        for x,L in((.24,1.15),(-.02,.8)): 
            v=np.linspace(0,1,9)[:,None]; u=np.linspace(-1,1,5)[None]; P=np.stack([x+u*(.15+.05*v),.86-L*v+0*u,.66+.05*np.sin(5*v+2*u)+.02],-1); pc.grid(P,H(o['scarf'])*(1-.22*np.abs(u)-.1*v)[...,None],flip=True,double=.05)
    return pc.done() if pc.V else None
def gems(o): # glowing stones, own colour
    pc=Piece()
    for x,y,z,r in o['gems']: 
        for s in(1,-1): t=np.linspace(0,2*np.pi,5); P=np.stack([np.stack([x+np.sin(t)*r*.62,y+np.cos(t)*r,0*t+z],-1),np.stack([0*t+x,0*t+y,0*t+z+s*r*.4],-1)]); pc.grid(P,np.ones(3),flip=s>0,wrap=False)
    return pc.done()
def crown(o):
    pc=Piece(); th=np.linspace(0,2*np.pi,65)[None]; v=np.array([0,.5,1])[:,None]; sp=np.abs((th*8/(2*np.pi))%1-.5)*2; P=np.stack([np.sin(th)*(.66+.06*v),v*(.20+.42*sp),np.cos(th)*(.66+.06*v)],-1); pc.grid(P,H('ffc93a')*(.86+.2*v)[...,None],double=.05,wrap=True)
    for i in range(8): a=i/8*2*np.pi; pc.ball(np.array([math.sin(a)*.72,.63,math.cos(a)*.72]),.06,'fff2b8',8); a=(i+.5)/8*2*np.pi; pc.ball(np.array([math.sin(a)*.70,.14,math.cos(a)*.70]),(.07,.09,.07),'e0245a' if i%2 else '3fb8ff',8)
    return pc.done()
V=[(-.86,.42),(-.45,.13),(-.1,.10),(.3,.30),(.7,.62),(.87,.8)]
JK=[(-.86,.30),(-.4,.22),(.2,.30),(.7,.55),(.87,.7)]
SHUT=[(-.86,.012),(.5,.012),(.7,.05),(.87,.25)]
KIM=[(-.86,.02),(-.4,.03),(0,.16),(.6,.5),(.87,.75)]
O=dict(
 Recruit=dict(seed=1,coat='5a7544',trim='45592f',lapel='4d653a',shirt='d9d2bb',pants='565040',belt='3b2f22',metal='b9a46a',shoe='3b2d22',sole='1f1a16',toe='33271d',open=JK,buttons=3,pocket=1,boot=1),
 Ranger=dict(seed=2,coat='80502f',trim='4d2f1c',lapel='693f24',shirt='cdb98f',pants='41352b',belt='2d2018',metal='caa14c',shoe='4a3020',sole='221913',toe='3f291c',open=V,buttons=2,tail=dict(len=1.75,flare=.40,spike=.05,points=5),boot=1,scarf='a8452f'),
 Polar=dict(seed=3,coat='4fa8ea',trim='f4f8fc',shirt='f4f8fc',pants='34506f',belt='f4f8fc',metal='ffb347',shoe='f0f5fa',sole='8fa6bd',toe='dce8f2',open=SHUT,zip=1,puff=.055,collar='fur',boot=1,sleeve=1.06),
 Ronin=dict(seed=4,coat='9c2331',trim='f0e2c4',shirt='f5eee0',pants='26262f',belt='26262f',metal='d9b04a',shoe='2a2430',sole='15131a',toe='f5eee0',open=KIM,trimw=.16,sash='26262f',leg=1.28,sleeve=1.10,cuff=1.32,collar='none'),
 Astro=dict(seed=5,coat='f1f4f9',trim='ff8a2a',shirt='d5dde9',pants='f1f4f9',belt='4a5468',metal='4fd8ff',shoe='e6ebf3',sole='ff8a2a',toe='c9d2e0',open=SHUT,zip=1,puff=.028,armtrim=1,boot=1,sleeve=1.08,collar='none',leg=1.03),
 Shadow=dict(seed=6,coat='20202f',trim='7d4fe6',lapel='2c2744',shirt='14141d',pants='191922',belt='34304a',metal='9a7cf0',shoe='1c1c28',sole='4b3a86',toe='2a2740',open=V,tail=dict(len=2.0,flare=.45,spike=.45,points=8),scarf='6236c9',hem='5a2fc4'),
 Agent=dict(seed=7,coat='f6eeda',trim='e9b02e',lapel='e9b02e',shirt='8a1530',pants='efe5cd',belt='c98a1c',metal='ffd65a',shoe='c98a1c',sole='f6eeda',toe='ffd65a',open=V,buttons=3,armtrim=1,shoulder='f0b93a',tail=dict(len=1.35,flare=.36,spike=.12,points=6),cape=dict(len=3.7,col='a8152f'),collar='high',boot=1),
 Dragon=dict(seed=8,coat='5f1019',trim='ff8428',lapel='3a0b12',shirt='26100f',pants='2a1418',belt='1d0f10',metal='ffb347',shoe='3b1015',sole='ff8428',toe='5f1019',open=V,tail=dict(len=1.7,flare=.45,spike=.5,points=9),hem='ff6a1a',collar='high',armtrim=1,boot=1),
 Ember=dict(seed=9,coat='3d241c',trim='ff9d2e',lapel='58301f',shirt='efe9df',pants='2b211e',belt='6e4022',metal='ffc04a',shoe='40271f',sole='f4eee4',toe='f4eee4',open=V,tail=dict(len=1.15,flare=.42,spike=.5,points=8),hem='ff8a1e',shoulder='7a3a18',buttons=2),
 Violet=dict(seed=10,coat='2b1d42',trim='c07bff',lapel='3f2a63',shirt='191225',pants='17121f',belt='33264a',metal='d9c8ff',shoe='231a35',sole='f0eafa',toe='f0eafa',open=V,tail=dict(len=1.55,flare=.48,spike=.7,points=7),hem='a445ff',collar='high'),
 Tempest=dict(seed=11,coat='e4eaf5',trim='2f56ad',lapel='b9c7e2',shirt='1d2740',pants='1f2739',belt='2c3a5c',metal='bfe6ff',shoe='e9eff8',sole='2f56ad',toe='bcd0ee',open=V,tail=dict(len=1.4,flare=.45,spike=.6,points=8),scarf='274a94',hem='6fc4ff',shoulder='8fb0e6',boot=1,gems=[(0,.12,.66,.17)]),
)
# where a part's middle sits on the plain figure (for the preview)
AT=dict(Torso=[(0,3.2,0)],Neck=[(0,3.2,0)],Cape=[(0,3.2,0)],Gems=[(0,3.2,0)],Hips=[(0,2.2,0)],Tail=[(0,2.2,0)],ArmU=[(1.45,3.42,0),(-1.45,3.42,0)],ArmL=[(1.45,2.4,0),(-1.45,2.4,0)],LegU=[(.5,1.45,0),(-.5,1.45,0)],LegL=[(.5,.75,0),(-.5,.75,0)],Foot=[(.5,0,0),(-.5,0,0)],Crown=[(0,5.0,0)])
def man():
    pc=Piece(); f=np.linspace(-np.pi/2,np.pi/2,15)[:,None]; t=np.linspace(-np.pi,np.pi,29)[None]; e=2/4.5
    P=np.stack([spow(np.sin(t),e)*spow(np.cos(f),e)*.6,spow(np.sin(f),e)*.6*np.ones_like(t),spow(np.cos(t),e)*spow(np.cos(f),e)*.6],-1); pc.grid(P,H('ffcf9f'),wrap=True)
    for s in(-1,1): pc.ball(np.array([s*.2,.06,.60]),(.06,.13,.03),'1a1a22',8)
    pc.tube([(-.16,-.2,.61),(0,-.25,.615),(.16,-.2,.61)],.022,'5a3426',5)
    h=Piece(); h.ball(np.array([0,0,0.]),(.33,.26,.36),'ffcf9f',12); return pc.done(),h.done()
def make():
    R={}; R['Wear_Man_Head'],R['Wear_Man_Hand']=man()
    for k,o in O.items():
        P=dict(Torso=torso(o),Hips=hips(o),ArmU=arm_up(o),ArmL=arm_low(o),LegU=leg_up(o),LegL=leg_low(o),Foot=foot(o)); n=neck(o)
        if n: P['Neck']=n
        if 'tail' in o: P['Tail']=tail(o)
        if 'cape' in o: P['Cape']=cape(o)
        if 'gems' in o: P['Gems']=gems(o)
        if k=='Agent': P['Crown']=crown(o)
        for p,v in P.items(): R[f'Wear_{k}_{p}']=v
    return R
if __name__=='__main__':
    import sys; from fit import F as OLD,FC,tri,pic
    R=make(); print(len(R),'tris',sum(len(v[2]) for v in R.values()),'verts',sum(len(v[0]) for v in R.values()))
    HEAD=dict(Ranger='AB',Polar='ABG',Ronin='AB',Astro='AG',Shadow='B',Dragon='BG'); 
    def rotm(v,rot,off): a=math.radians(rot); M=np.array([[math.cos(a),0,math.sin(a)],[0,1,0],[-math.sin(a),0,math.cos(a)]]); return v@M.T+off
    def vt(m,at,off,rot,s=1):
        v,n,i,c=m; v=rotm(v+at,rot,0)*s+off; T=v[i]; N=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); l=np.linalg.norm(N,axis=1); ok=l>1e-10; return T[ok].astype(np.float32),(N[ok]/l[ok,None]).astype(np.float32),c[i].mean(1)[ok].astype(np.float32)
    def man(k,off,rot):
        o=[]; 
        def bx(x,y,z,w,h,d,c):
            Vv=np.array([[a,b,e] for a in(-.5,.5) for b in(0,1) for e in(-.5,.5)],float)*[w,h,d]+[x,y,z]; I=np.array([[0,1,3],[0,3,2],[4,6,7],[4,7,5],[0,4,5],[0,5,1],[2,3,7],[2,7,6],[0,2,6],[0,6,4],[1,5,7],[1,7,3]]); o.append(tri((Vv,None,I,None),c,off,rot))
        bx(0,4,0,1.16,1.16,1.16,'ffcf9f'); bx(0,3.8,0,.6,.4,.6,'ffcf9f'); bx(.26,4.55,.58,.12,.28,.03,'1a1a22'); bx(-.26,4.55,.58,.12,.28,.03,'1a1a22')
        for s in(-1,1): bx(s*1.45,1.62,0,.62,.36,.62,'ffcf9f')
        for n,m in R.items():
            _,a,p=n.split('_')
            if a=='Man': continue
            if a==k:
                for j,at in enumerate(AT[p]):
                    mm=m if not(j and p in('ArmU','ArmL')) else (m[0]*[-1,1,-1],m[1],m[2],m[3]); 
                    if p=='Gems': mm=(m[0],m[1],m[2],m[3]*0+H('5fe0ff'))
                    o.append(vt(mm,np.array(at),np.array(off),rot))
        for n,m in OLD.items():
            a,sl,z=n.split('_')
            if a==k and ((sl=='Head' and z in HEAD.get(k,'')) or (k=='Dragon' and sl=='Back') or (k in('Astro','Polar','Ronin') and sl=='Back')): o.append(tri(m,FC[k]['ABG'.index(z)],off,rot))
        return o
    sel=sys.argv[1:] or list(O); o=[]
    for i,k in enumerate(sel): x=(i-(len(sel)-1)/2)*4.9; o+=man(k,(x,0,0),18)+man(k,(x,-7.2,2),200)
    o=[tuple(np.ascontiguousarray(a) for a in t) for t in o]; w=len(sel)*4.9
    pic(o,(0,.4,w*1.05+14),(0,-1.0,0),2*math.degrees(math.atan(.5*w/(w*1.05+12))),1900,int(1900*14.5/w) if w>14 else 1100,'cloth.png')
