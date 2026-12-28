"""Garment parts. s = way round the body in studs (0 = middle of the front, + = to the left arm), see rr()."""
from arkit import *
def table(hx,hz,r,n=4000):
    a=np.linspace(0,np.pi/2,60); P=[(0,hz),(hx-r,hz)]+[(hx-r+r*math.sin(t),hz-r+r*math.cos(t)) for t in a]+[(hx,-(hz-r))]+[(hx-r+r*math.cos(t),-(hz-r)-r*math.sin(t)) for t in a]+[(0,-hz)]; P=np.array(P); d=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]); q=np.linspace(0,d[-1],n); x,z=np.interp(q,d,P[:,0]),np.interp(q,d,P[:,1]); tx,tz=np.gradient(x),np.gradient(z); k=np.ones(41)/41; nx,nz=-tz,tx; nx=np.convolve(np.pad(nx,20,'edge'),k,'valid'); nz=np.convolve(np.pad(nz,20,'edge'),k,'valid'); l=np.hypot(nx,nz); return d[-1],q,x,z,nx/l,nz/l
TB=table(1,.55,.16); TL=table(.5,.5,.12); HALF=TB[0]; HL=TL[0]
def rr(s,T=TB):
    h,q,x,z,nx,nz=T; s=(np.asarray(s,float)+h)%(2*h)-h; a=np.abs(s); g=np.where(s<0,-1.,1.); f=lambda v:np.interp(a,q,v); return f(x)*g,f(z),f(nx)*g,f(nz)
def nrm(s,T=TB): # outward direction, checked
    x,z,nx,nz=rr(s,T); f=np.sign(nx*x+nz*z+1e-9); return nx*f,nz*f
SEG=lambda a,b,k:np.linspace(a,b,k+1)
BLK,BLK2,EDGE='1e1e26','16161c','6b6d7e'
SILVER,DSILV,GOLD,BRONZE='c9ccd8','8b8e9c','e2b25a','a98a63'
WHITE='e6e6ec'
def corner(s,T): # 1 on the corners of a block, for the light worn edges
    x,z,_,_=rr(s,T); nx,nz=nrm(s,T); return np.clip(np.minimum(np.abs(nx),np.abs(nz))/.7,0,1)**2.2
def tubecloth(b,ys,hx,hz,cx,col,T=TL,fold=None,shade=None,edge=.0,k=None,s0=None,s1=None,unit_=.5,hzu=None,flat=None):
    """closed cloth round a limb or the body. hx(y),hz(y) half sizes"""
    h=T[0]; ys=np.asarray(ys,float); 
    s=np.unique(np.round(np.concatenate([np.linspace(-h,h,33),*( [c+np.linspace(-.12,.12,5)] for c in ())]) if T is TL else np.linspace(-h,h,57),5)) if s0 is None else np.linspace(s0,s1,k)
    S,Y=np.meshgrid(s,ys); x,z,_,_=rr(S,T); nx,nz=nrm(S,T); ux=T[2].max(); uz=T[3].max(); HX,HZ=np.asarray(hx)[:,None],np.asarray(hz)[:,None]; f=fold(S,Y) if fold else 0*S
    P=np.stack([cx+x/ux*HX+nx*f,Y,z/uz*HZ+nz*f],-1); C=np.broadcast_to(H(col) if not callable(col) else col(S,Y),P.shape)*np.clip(1+f*7,.62,1.3)[...,None]
    if edge: e=(corner(S,T)*edge)[...,None]; C=C*(1-e)+H(EDGE)*e
    if shade is not None: C=C*np.asarray(shade)[:,None,None]
    b.grid(P,C,wrap=s0 is None,flip=True)
def rnd(ys,top,bot,r=.1): # rounds the ends of a block: factor per row
    d=np.minimum(np.clip((top-ys)/r,0,1),np.clip((ys-bot)/r,0,1)); return 1-.22*(1-np.sqrt(1-(1-d)**2))**1.0*1
def rows(top,bot,k,r=.1,ends=(1,1)):
    q=np.linspace(top-(r if ends[0] else 0),bot+(r if ends[1] else 0),k); a=[top-r*(1-math.cos(t)) for t in np.linspace(0,np.pi/2,5)[:-1]] if ends[0] else []; c=[bot+r*(1-math.cos(t)) for t in np.linspace(np.pi/2,0,5)[1:]] if ends[1] else []; return np.concatenate([a,q,c])
def creases(seed,A,cs): # wrinkles across: cs = (height, spread, how many per stud)
    r=np.random.default_rng(seed); p=[(c,w,m,r.uniform(0,6),r.uniform(0,6)) for c,w,m in cs]; q=r.uniform(0,6,4)
    def f(S,Y):
        o=.35*A*np.sin(5*S+q[0]+2*np.sin(2.2*Y+q[1]))*np.sin(2.7*Y+q[2])
        for c,w,m,a,bb in p: o=o+A*np.sin(m*(Y+.12*np.sin(2.3*S+a)+.05*np.sin(5.3*S+bb)))*np.exp(-((Y-c)/w)**2)
        return o
    return f
# --- the plain black body: sleeves, trousers, shoes -------------------------------------------------
def sleeve(b,up='ArmU',low='ArmL',cx=1.45,col=BLK,seed=1,cuff=BLK2,strap=True,w=1.,cuffcol=None):
    b.on(up); ys=rows(4.03,2.80,11,.11,(1,0)); k=rnd(ys,4.03,2.0,.11); tubecloth(b,ys,.505*w*k,.505*w*k,cx,col,fold=creases(seed,.016,((3.0,.2,24),(3.7,.18,20))),edge=.55); cap(b,cx,4.03,.505*w*.78,col,1)
    b.on(low); ys=rows(2.98,1.93,10,.05,(0,1)); tubecloth(b,ys,.50*w+0*ys,.50*w+0*ys,cx,col,fold=creases(seed+3,.016,((2.75,.18,24),(2.25,.12,20))),edge=.55)
    ys=np.linspace(2.16,1.90,4); tubecloth(b,ys,.53*w+0*ys,.53*w+0*ys,cx,cuffcol or cuff,edge=.7); band(b,cx,2.16,.03,.535*w,.02,EDGE); under(b,cx,1.90,.53*w,cuffcol or cuff)
    if strap: armstrap(b,cx,2.30)
def cap(b,cx,y,h,col,up=1):
    s=np.linspace(-HL,HL,25); x,z,_,_=rr(s,TL); P=np.stack([np.stack([cx+x/.5*h*k,0*s+y,z/.5*h*k],-1) for k in(1,.02)]); b.grid(P,H(col)*(1.05 if up>0 else .4),flip=up>0)
def under(b,cx,y,h,col): cap(b,cx,y,h,col,-1)
def loop(cx,y,h,T=TL,n=33,hz=None,tilt=lambda s:0*s):
    s=np.linspace(-T[0],T[0],n)[:-1]; x,z,_,_=rr(s,T); nx,nz=nrm(s,T); ux,uz=T[2].max(),T[3].max(); return np.stack([cx+x/ux*h,y+tilt(s),z/uz*(hz or h)],1),np.stack([nx,0*nx,nz],1)
def band(b,cx,y,w,h,t,col,T=TL,hz=None,tilt=lambda s:0*s,edge=None): P,N=loop(cx,y,h,T,33 if T is TL else 53,hz,tilt); b.sweep(P,N,w,t,col,closed=True,edge=edge)
def armstrap(b,cx,y,h=.505,metal=SILVER):
    z=b.k; b.on(z[0]); band(b,cx,y,.15,h,.035,'25252c',edge='565866'); g=1 if cx>0 else -1; b.z('M').buckle(np.array([cx+g*(h+.045),y,.12]),frame((g,0,0)),.22,.21); b.on(*z)
def legs(b,col=BLK,seed=5,shoe='17171c'):
    b.on('LegU'); ys=rows(2.12,.95,10,.1,(1,0)); tubecloth(b,ys,.485+0*ys,.485+0*ys,.5,col,fold=creases(seed,.015,((1.9,.15,22),(1.15,.2,22))),edge=.5)
    b.on('LegL'); ys=rows(1.35,.20,11,.05,(0,0)); tubecloth(b,ys,.475+0*ys,.475+0*ys,.5,col,fold=creases(seed+2,.017,((1.12,.17,24),(.42,.18,22))),edge=.5); ys=np.linspace(.36,.17,4); tubecloth(b,ys,.505+0*ys,.505+0*ys,.5,BLK2,edge=.7); band(b,.5,.36,.025,.507,.018,EDGE)
    b.on('Foot')
    def lay(R,c):
        s=np.linspace(-HL,HL,37); x,z,_,_=rr(s,TL); P=np.stack([np.stack([.5+x/.5*sx,0*s+y,z/.5*sz+zc],-1) for y,sx,sz,zc in R]); b.grid(P,H(c),wrap=True,flip=True)
    lay([(.36,.44,.46,0),(.27,.47,.56,.06),(.15,.49,.64,.13),(.10,.49,.65,.14)],shoe); lay([(.10,.51,.67,.14),(.02,.51,.67,.14),(0,.48,.64,.14)],'3a3b46')
    P,N=loop(.5,.24,.485,hz=.60); P[:,2]+=.09; b.sweep(P,N,.05,.02,'33343e',closed=True)
def hips(b,col=BLK,seed=9,belt=True,by=2.43,metal=SILVER):
    b.on('Hips'); ys=np.linspace(2.52,1.93,8); tubecloth(b,ys,ease(ys,((1.93,.93),(2.05,.98),(2.52,.99))),ease(ys,((1.93,.47),(2.05,.52),(2.52,.53))),0,col,T=TB,fold=creases(seed,.012,((2.2,.2,18),)),edge=.3)
    if belt: belted(b,by,metal)
def belted(b,y=2.43,metal=SILVER,w=.2,col='25252c'):
    b.on('Hips'); band(b,0,y,w,1.035,.045,col,T=TB,hz=.585,edge='5a5c6a')
    for x in(-.62,.62): b.box((x,y,.64),(.07,w+.07,.05),'1b1b21')
    b.z('M').buckle(np.array([0,y,.63]),np.eye(3),.34,.30,metal,.05)
    for x in(-.42,-.32,.30,.40): b.ball((x,y,.632),(.018,.018,.01),metal,6)
# --- torso ---------------------------------------------------------------------------------------------
TOPV=((0,4.055),(.05,4.05),(.10,4.02),(.14,3.95),(1,2.34)); TOPK=((0,.45),(.05,.80),(.10,.955),(.14,1.0),(1,1.0))
def chest(b,hx=1.045,hz=.60,fold=None,flare=0,bottom=2.34):
    def f(u,v):
        y=np.interp(v,[a for a,_ in TOPV],[c if c!=2.34 else bottom for _,c in TOPV]); k=np.interp(v,[a for a,_ in TOPK],[c for _,c in TOPK]); x,z,_,_=rr(u,TB); nx,nz=nrm(u,TB); g=(fold(u,y) if fold else 0)+flare*np.clip((v-.5)*2,0,1)**2
        kz=.55+.45*k if True else k
        return np.stack([x*hx*k+nx*g,y,z/.55*hz*kz+nz*g],-1)
    return Surf(b,f,flip=True)
VY=lambda y:np.interp(y,[2.34,3.95],[1,.14]) # height -> v
VS=np.array([0,.05,.10,.12,.14,.22,.31,.40,.49,.58,.67,.76,.85,.93,1])
def shirt(b,col=WHITE,x=.62,buttons=None,seed=3,vest=None):
    b.on('Torso'); S=chest(b,.985,.555,creases(seed,.010,((3.0,.4,12),))); S.sheet(SEG(-x,x,12),VS,lambda u,v:H(col)*(1-.10*np.exp(-(u/.035)**2))[...,None]*(1-.10*np.cos(u*9)**8)[...,None])
    for y in(buttons or ()): p,n=S.at(.0,VY(y),.012); b.ball(p,(.024,.024,.014),SILVER,6)
    return S
def collar(b,col=WHITE,w=.42,drop=.36,edge=None): # shirt collar: two wings
    b.on('Torso')
    for g in(-1,1):
        P=np.array([[(g*.05,4.0,.60),(g*.10,3.98,.61),(g*w*.7,4.03,.56),(g*w,4.05,.34)],[(g*.10,3.88,.66),(g*.20,3.84,.68),(g*w*.85,3.93,.65),(g*(w+.10),4.02,.36)],[(g*.20,3.98-drop,.665),(g*.28,3.83,.69),(g*(w+.02),3.90,.665),(g*(w+.14),4.0,.36)]],float); b.grid(P,H(col),flip=g>0,back='9a9aa6',thick=.03)
def coat(b,o,col=BLK,trim=None,seed=11,fold=.014,lap=True,lapcol=None,tw=.055,hx=1.05,hz=.615,close=None,back=None,bot=2.34):
    """o: half opening in front by height ((y,x)...)"""
    b.on('Torso'); S=chest(b,hx,hz,creases(seed,fold,((3.1,.35,13),(2.6,.2,17))),bottom=bot); ed=lambda v:lerp(np.interp(v,[a for a,_ in TOPV],[c for _,c in TOPV]),o)
    n=46; q=np.linspace(0,1,n+1)
    def g(U,V): e=ed(V); return e+(2*HALF-2*e)*U
    T=Surf(b,lambda u,v:S.f(g(u,v),v),flip=True)
    def c(u,v): s=g(u,v); e=(corner(s,TB)*.45)[...,None]; y=np.interp(v,[a for a,_ in TOPV],[k for _,k in TOPV]); C=np.broadcast_to(H(col),s.shape+(3,))*(1+3*creases(seed,fold,((3.1,.35,13),(2.6,.2,17)))(s,y))[...,None]; return C*(1-e)+H(EDGE)*e
    T.sheet(q,VS,c)
    for sg in(0,1): T.sheet(q[:3] if sg==0 else q[-3:],VS,'0d0d11',off=-.03)
    vv=np.linspace(.13 if not lap else VY(2.95),1,22); 
    for sg in(0,1):
        if trim: T.line(np.stack([np.full(22,.006 if sg==0 else .994),vv],1),tw,trim,.022)
    if lap: # folded lapels with a notch
        for sg in(-1,1):
            y=np.array([4.03,3.92,3.72,3.55,3.54,3.35,3.15,2.95]); inn=lerp(y,o); w=np.array([.20,.27,.34,.40,.33,.27,.16,.01]); P=[];N=[]
            for i in range(len(y)):
                u=inn[i]+w[i]*np.array([0,.33,.72,1.]); p,nn=S.at(sg*u,VY(y[i]) if y[i]<3.95 else .10,np.array([.035,.075,.075,.03])); P.append(p)
            P=np.array(P); b.grid(P,mix(lapcol or col,EDGE,.10) if not lapcol else H(lapcol),flip=sg>0,back='0f0f13',thick=.02)
            if trim: E=P[1:,-1]; q2=np.concatenate([[P[0,-1]],E]); b.sweep(q2,S.at(np.full(len(q2),sg*.6),.4)[1],tw*.75,.02,trim)
    return S,T
# --- fur ----------------------------------------------------------------------------------------------
def leaf(b,p,d,out,L,w,cols,droop=.12,th=.42):
    d=unit(d); sd=unit(np.cross(d,out)); up=np.cross(sd,d); t=np.array([0,.34,.66,1.]); W=np.array([.70,1,.56,0])*w; c=p+d*L*t[:,None]-np.array([0,1,0])*droop*L*(t**2)[:,None]+up*(-.05*L*(t*(1-t))[:,None]); cc=[H(q) for q in cols]
    for sg in(1,-1):
        P=np.stack([c-sd*W[:,None],c+up*sg*W[:,None]*th,c+sd*W[:,None]],1); C=np.stack([np.stack([mix(cc[0],cc[2],.12),cc[0],mix(cc[0],cc[2],.12)]),np.stack([mix(cc[1],cc[2],.32),cc[1],mix(cc[1],cc[2],.32)]),np.stack([mix(cc[1],cc[2],.85),mix(cc[1],cc[2],.42),mix(cc[1],cc[2],.85)]),np.stack([cc[2]]*3)]); b.grid(P,C*(1 if sg>0 else .8),flip=sg>0)
FUR=('0d0d11','1b1b22','c3c6d4'); FURW=('c4c2c9','e4e2e8','ffffff')
def furcollar(b,cols=FUR,seed=4,L=1.02,slot='Neck',front=3.42,w=.25,rows_=((19,4,.62),(18,30,.86),(17,54,1.02),(15,74,1.08)),K=None,low=.6):
    b.on(slot,'S'); r=np.random.default_rng(seed); K=spline(K or [(.27,front,.66),(.44,3.70,.67),(.66,3.96,.55),(.84,4.08,.16),(.78,4.12,-.30),(.34,4.14,-.60),(-.34,4.14,-.60),(-.78,4.12,-.30),(-.84,4.08,.16),(-.66,3.96,.55),(-.44,3.70,.67),(-.27,front,.66)],90)
    b.tube(K-[0,.04,0],np.interp(np.linspace(0,1,90),[0,.12,.88,1],[.07,.17,.17,.07]),cols[0],6)
    for row,(m,al,ll) in enumerate(rows_):
        for i in range(m):
            t=(i+.5+r.uniform(-.28,.28))/m; p=np.array([np.interp(t*89,range(90),K[:,j]) for j in range(3)]); o=unit(np.array([p[0]*1.05,0,p[2]*.9-.10])); e=np.clip(min(t,1-t)/.24,0,1); a=math.radians(al+r.uniform(-8,8)-(1-e)*16); tn=np.cross([0,1,0],o); tn=tn*np.sign(tn[1]*0+1); d=o*math.cos(a)+np.array([0,1,0])*math.sin(a)+tn*r.uniform(-.22,.22); leaf(b,p+[0,.03*row,0]-o*.06*row,d,np.array([0,1,0])*math.cos(a)-o*math.sin(a),L*ll*(low+(1-low)*e)*r.uniform(.8,1.2),w*r.uniform(.85,1.2),cols,droop=.10)
# --- skirts, ribbons -------------------------------------------------------------------------------------
def panel(b,s0,s1,L,flare=.35,seed=1,rag=.35,n=5,cols=(BLK,BLK),gp=1.6,g0=0.,trim=None,tw=.05,pleat=(2.5,.05),lean=0.,lin='121217',y0=2.44,off=0.,kv=9,holes=0,edge=EDGE,hx=1.055,hz=.60,wl=None,zb=0.,ends=(1,1)):
    """one hanging piece of the coat. rag: how torn, wl: length factor per u"""
    r=np.random.default_rng(seed); tu,tl=teeth(seed,n,0,rag); us=np.unique(np.concatenate([tu,(tu[1:]+tu[:-1])/2,np.linspace(0,1,max(6,int((s1-s0)*9)))])); ph=r.uniform(0,6,3); pn,pa=pleat
    wave=lambda u,v:pa*(np.sin(2*np.pi*pn*u+ph[0]+.8*np.sin(3*u+ph[1]))+.35*np.sin(2*np.pi*pn*2.3*u+ph[2]))*(.25+v)
    def f(u,v):
        s=s0+(s1-s0)*u; x,z,_,_=rr(s,TB); nx,nz=nrm(s,TB); g=flare*np.clip(v,0,None)**1.35+wave(u,v); q=np.interp(u,tu,tl); l=L*(wl(u) if wl else 1)*(1-q); mid=lean*np.clip(v,0,None)**1.3
        return np.stack([x*hx+nx*(g+off)+mid,y0-l*v,z/.55*hz+nz*(g*.85+off)+zb*np.clip(v,0,None)**1.4],-1)
    S=Surf(b,f,flip=True); vs=np.unique(np.concatenate([np.linspace(0,1,kv),[.965]]))
    def c(u,v):
        m=np.clip((v-g0)/(1-g0),0,1)**gp; C=H(cols[0])*(1-m[...,None])+H(cols[1])*m[...,None]; C=C*np.clip(1+wave(u,v)*5.5,.55,1.35)[...,None]; e=np.clip((v-.95)/.05,0,1)*.75; e=np.maximum(e,(np.minimum(u,1-u)<1e-6)*.5); return C*(1-e[...,None])+H(edge)*e[...,None]
    mask=None
    if holes:
        mm=np.ones((len(vs)-1,len(us)-1),bool)
        for _ in range(holes): i,j=r.integers(int(len(vs)*.45),len(vs)-3),r.integers(1,len(us)-2); mm[i,j]=False
        mask=mm
    S.sheet(us,vs,c,back=lambda C:np.broadcast_to(H(lin),C.shape)*np.clip(C.mean(-1,keepdims=True)*2.2+.55,.7,1.5),thick=.035,mask=mask)
    if trim:
        vv=np.linspace(.0,.985,16)
        for e,u in((ends[0],.012),(ends[1],.988)):
            if e: S.line(np.stack([0*vv+u,vv],1),tw,trim,.02)
        S.line(np.stack([us*.976+.012,0*us+.975],1),tw,trim,.02)
    return S
def ribbon(b,pts,w,cols,seed=1,side=None,tear=.35,wavy=.05,back='15151a',edge=None,k=22,m=5,g=1.3,thick=.025,fork=2):
    """a free strip of cloth along a curve; torn at its end"""
    C=spline(pts,k); T=unit(np.gradient(C,axis=0)); sd=np.array(side if side is not None else (1,0,0),float); r=np.random.default_rng(seed); ph=r.uniform(0,6,3); W=np.asarray([np.interp(i/(k-1),np.linspace(0,1,len(np.atleast_1d(w))),np.atleast_1d(w)) for i in range(k)])
    B_=unit(np.repeat([sd],k,0)-T*(T@sd)[:,None]); N=np.cross(T,B_); m=max(m,2*fork+1); u=np.linspace(-1,1,m); tl=np.where(np.arange(m)%2==0,r.uniform(0,tear*.4,m),r.uniform(tear*.6,tear,m)); v=np.linspace(0,1,k)
    q=np.clip(v[:,None]*(1-tl[None]),0,1)*(k-1); at=lambda A:np.stack([np.interp(q,range(k),A[:,j]) for j in range(3)],-1); ww=np.interp(q,range(k),W); wv=wavy*np.sin(6*v[:,None]+2.2*u[None]+ph[0])+wavy*.7*np.sin(3.1*u[None]+ph[1])
    P=at(C)+at(B_)*(u[None]*ww/2)[...,None]+at(N)*(wv*(.3+v[:,None]))[...,None]; mm=v[:,None]**g; c=(H(cols[0])*(1-mm[...,None])+H(cols[1])*mm[...,None])*np.clip(1+wv*5,.6,1.35)[...,None]*(1-.12*(1-np.abs(u))[None,:,None])
    if edge: e=np.maximum((np.abs(u)>.99)[None]*1.*(v[:,None]>.12),np.clip((v[:,None]-.94)/.06,0,1))[...,None]*.8; c=c*(1-e)+H(edge)*e
    o=C-np.stack([C[:,0]*.35,C[:,1]-.25,0*C[:,2]],1); b.grid(P,c,flip=(N*o).sum()>0,back=back,thick=thick); return C
# --- ornaments -------------------------------------------------------------------------------------------
def vine(S,u,v,du,dv,col,w=.028,g=1,size=1.,off=None): # embroidery: a stem with curls on a cloth
    def curl(cu,cv,a0,turn,r): t=np.linspace(0,1,14); a=a0+turn*t; q=r*(1-.78*t); return np.stack([cu+np.cos(a)*q*du,cv+np.sin(a)*q*dv],1)
    st=np.array([[u,v],[u+.18*g*du*size,v-.45*dv*size],[u+.02*g*du,v-.9*dv*size],[u+.22*g*du*size,v-1.35*dv*size]]); S.line(spline(np.c_[st,0*st[:,:1]],16)[:,:2],w,col,.02)
    for cu,cv,a,t,r in((.30,-.35,2.6,-4.6,.24),(-.10,-.62,.4,4.4,.2),(.26,-1.05,2.8,-4.4,.18),(.42,-.02,3.4,-4.8,.2)): S.line(curl(u+cu*g*du*size,v+cv*dv*size,a if g>0 else math.pi-a,t*g,r*size),w*.85,col,.018)
def brooch(b,c,n,r,col=GOLD,gem=None,up=(0,1,0),rays=8):
    z=b.k; M=frame(n,up); b.z('M'); b.lathe(np.asarray(c),M,[(r*.95,0),(r,.03),(r*.8,.06),(r*.72,.035),(r*.30,.045),(r*.26,.09),(0,.11)],col,14); b.star(np.asarray(c)+M[:,2]*.02,n,r*1.5,r*.6,.05,col,up,rays//2)
    if gem: b.z('G').ball(np.asarray(c)+M[:,2]*.10,(r*.28,r*.28,r*.2),gem,8,M)
    b.on(*z)
def pauldron(b,cx,col='25262e',trim=BRONZE,spikes=False,big=1.,slot=None,emblem=True):
    """three metal plates over the shoulder"""
    g=1 if cx>0 else -1; b.on(slot,'M')
    for i,(x0,x1,y0,dy,dz) in enumerate(((-.62,.58,4.17,.40,.60),(-.30,.66,4.06,.62,.58),(.10,.70,3.93,.78,.56))[:3 if big>.9 else 2][::-1]):
        def f(u,v,x0=x0,x1=x1,y0=y0,dy=dy,dz=dz):
            t=np.clip(v,1e-6,1.02); x=x0+(x1-x0)*np.sin(np.minimum(t,1)*np.pi/2)**.9; y=y0-dy*(1-np.cos(t*np.pi/2))**1.15; q=np.abs(2*u-1); y=y-.20*q**2.6-(.12*(1-q)*np.clip(t-.6,0,1)*2.5)*-1*0; z=(2*u-1)*dz*(1.04-.10*q**4)*(1+.06*t); return np.stack([cx+g*x*big,y+.0*x,z*big],-1)
        S=Surf(b,f,flip=g<0); S.sheet(SEG(0,1,12),SEG(0,1,8),lambda u,v:H(col)*(1+.55*np.exp(-((u-.5)/.10)**2)+.25*v)[...,None],back='0e0e12',thick=.05)
        t=np.linspace(0,1,14); rim=np.concatenate([np.stack([0*t+.01,t],1),np.stack([t[1:]*.98+.01,0*t[1:]+.99],1),np.stack([0*t[1:]+.99,1-t[1:]],1)]); S.line(rim,.07,trim,.035)
        if i==0: last=S
        if i==(2 if big>.9 else 1) and emblem: p,n=S.at(.5,.52,.02); b.star(p,n,.20,.06,.05,trim,(0,1,0)); [S.line(np.stack([np.linspace(.5+k*.10,.5+k*.36,8),.52+.28*np.sin(np.linspace(0,3,8))*-1],1),.03,trim,.02) for k in(-1,1)]
        top=S
    if spikes:
        for u,l in((.18,.30),(.5,.46),(.82,.30)): p,n=top.at(u,.16,.0); b.cone(p,p+unit(n*[.5,1,1]+[g*.35,.9,0])*l,.075,trim,6)
def watch(b,c,M=np.eye(3),r=.21,gold=GOLD):
    b.z('M'); c=np.asarray(c,float); b.lathe(c,M,[(0,-.06),(r*.8,-.05),(r,0),(r*1.02,.04),(r*.92,.075),(r*.86,.06)],gold,20); b.torus(c+M[:,1]*(r+.07),M,.05,.014,gold,n=12,k=4); b.box(c+M[:,1]*(r+.02),(.05,.06,.05),gold,M,.01); b.z('S').lathe(c,M,[(r*.88,.055),(0,.058)],'f1ecdf',20)
    for i in range(12): a=i*np.pi/6; q=r*.72; b.box(c+M@np.array([math.sin(a)*q,math.cos(a)*q,.062]),(.012 if i%3 else .02,.035 if i%3 else .055,.006),'2a2420',M@rot((0,0,1),-math.degrees(a)),.002)
    for a,l in((-52,.10),(62,.145)): R=M@rot((0,0,1),-a); b.box(c+M[:,2]*.07+R[:,1]*l*.45,(.014,l,.006),'2a2420',R,.002)
def paper(b,c,M,w,h,col='d8c7a4',ink='6d1a1c',seed=3,bend=.05,slotz='S'):
    r=np.random.default_rng(seed); b.z(slotz); f=lambda u,v:np.asarray(c)+np.stack([(u-.5)*w,-(v)*h,bend*np.sin(v*3.0)*1+0*u],-1)@np.asarray(M).T; S=Surf(b,f,flip=True); S.sheet(SEG(0,1,3),SEG(0,1,7),lambda u,v:H(col)*(1-.18*np.clip(np.abs(u-.5)*2-.7,0,1)-.12*(v>.93))[...,None],back='8d8168',thick=.012)
    S.line(np.array([(.08,.04),(.92,.04),(.92,.96),(.08,.96),(.08,.04)]),.018,ink,.006)
    y=.13
    while y<.82: # brush marks, no real writing
        for _ in range(3): a=r.uniform(.2,.45),y+r.uniform(0,.09); d=(r.uniform(.2,.38),r.uniform(-.02,.03)) if r.random()<.6 else (r.uniform(-.05,.12),r.uniform(.05,.11)); S.line(spline([(a[0],a[1],0),(a[0]+d[0]*.5,a[1]+d[1]*.5+r.uniform(-.015,.015),0),(a[0]+d[0],a[1]+d[1],0)],5)[:,:2],[.03,.045,.04,.03,.012],ink,.008)
        y+=.165
def charm(b,p,l=.32,kind=0,col=DSILV): # hanging silver ornament
    p=np.asarray(p,float); b.z('M').chain([p,p-[0,l*.45,0]],.055,.010,col); c=p-[0,l*.45+.09,0]
    if kind==0: b.torus(c,np.eye(3),.085,.014,col,n=16,k=5); b.star(c,(0,0,1),.075,.02,.02,col); b.cone(c-[0,.085,0],c-[0,.22,0],.025,col,5)
    elif kind==1: b.gem(c-[0,.02,0],(0,-1,0),.24,.05,col,5)
    else: b.torus(c,np.eye(3),(.05,.09),.013,col,n=14,k=5); b.star(c-[0,.14,0],(0,0,1),.10,.025,.025,col)
def arc(a,b_,sag,n=16): t=np.linspace(0,1,n)[:,None]; return np.asarray(a)*(1-t)+np.asarray(b_)*t-np.array([0,1,0])*sag*4*t*(1-t)
