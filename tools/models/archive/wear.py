"""The eleven outfits of the picture. Every function returns {(slot, zone): mesh}."""
from sew import *
OUT={}
def outfit(f): OUT[f.__name__]=f; return f
def pt(S,s,y,off=.05): p,n=S.at(s,VY(y),off); return p
def vest(b,col='1c1c22',v=3.0,buttons=(2.95,2.75,2.55),bcol=SILVER,trim=None): # inner waistcoat with a V
    b.on('Torso'); S=chest(b,1.005,.575,creases(6,.008,((2.7,.3,14),))); ys=np.array([4.03,3.8,3.55,3.3,v,v-.02,2.34]); xs=np.array([.40,.34,.26,.15,.012,0,0])
    for g in(-1,1):
        T=Surf(b,lambda u,w,g=g:S.f(g*(lerp(np.interp(w,[a for a,_ in TOPV],[c for _,c in TOPV]),list(zip(ys,xs)))*(1-u)+.98*u),w),flip=g>0); T.sheet(SEG(0,1,5),VS,lambda u,w:H(col)*(1.5-.5*np.clip(u*6,0,1))[...,None],back='0c0c0f',thick=.02)
        if trim: T.line(np.stack([np.full(16,.02),np.linspace(.12,1,16)],1),.035,trim,.012)
    for y in buttons: p,n=S.at(.045,VY(y),.014); b.z('M').ball(p,(.03,.03,.016),bcol,6)
    b.z(''); return S
def cravat(b,col=WHITE,gem=None,long=0.,metal=SILVER):
    b.on('Torso')
    for i,(w0,w1,y0,y1,z0) in enumerate(((.10,.34,3.78,3.05-long,.70),(.09,.27,3.80,3.22-long*.8,.74),(.08,.20,3.80,3.42-long*.4,.775))):
        def f(u,v): x=(w0+(w1-w0)*v)*(u-.5)*2*.62; return np.stack([x+.0*v,y0+(y1-y0)*v-.10*(1-np.abs(2*u-1))*v,z0+.035*np.cos(u*np.pi*5+i)*(.3+v)-.02*(2*u-1)**2],-1)
        Surf(b,f,flip=True).sheet(SEG(0,1,12),SEG(0,1,5),lambda u,v:H(col)*(1.0-.22*(np.cos(u*np.pi*5+i)<0))[...,None],back='8f909c',thick=.02)
    P,N=loop(0,3.93,.44,hz=.44); b.on('Neck'); b.sweep(P,N,.24,.05,mix(col,'8c8e9a',.12),closed=True); b.on('Torso'); b.ball((0,3.80,.74),(.13,.10,.08),col,8)
    brooch(b,(0,3.80,.80),(0,.1,1),.085,metal,gem,rays=8)
def lace(b,S,y0,y1,x=.10,n=4,col=DSILV,w=.022): # crossed laces with little pearls
    b.z('M'); ys=np.linspace(y0,y1,n+1)
    for i in range(n):
        for g in(-1,1): S.line([(g*x,VY(ys[i])),(-g*x,VY(ys[i+1]))],w,col,.015,k=5)
        for g in(-1,1): p,n_=S.at(g*x,VY(ys[i]),.02); b.ball(p,.026,col,6)
    b.z('')
def tie(b,col='1b1b20',y0=3.80,y1=3.10,w=.07,z=.70):
    b.on('Torso'); b.box((0,y0,z),(.13,.11,.08),col); 
    for g in(-1,1): ribbon(b,[(g*.03,y0-.04,z),(g*(.05+w*.4),(y0+y1)/2,z+.015),(g*w,y1,z)],[.05,.08,.09],(col,col),seed=3+g,tear=.12,wavy=.01,k=6)
def straps(b,pts,w,col='202026',edge='5a5c6a',t=.045,closed=False,k=40,buck=None,studs=0):
    C=spline(pts,k) if not closed else np.asarray(pts); n=unit(C-np.stack([C[:,0]*.62,np.minimum(C[:,1],3.6),0*C[:,2]],1)); b.sweep(C,n,w,t,col,closed=closed,edge=edge)
    if buck is not None:
        z=b.k
        for q,(bw,bh,m) in buck: i=int(q*(k-1)); T=unit(C[min(i+1,k-1)]-C[max(i-1,0)]); M=np.stack([T,unit(np.cross(n[i],T)),n[i]],1); M[:,0]=np.cross(M[:,1],M[:,2]); b.z('M').buckle(C[i]+n[i]*t,M,bw,bh,m,.045)
        b.on(*z)
    if studs:
        z=b.k; b.z('M')
        for q in np.linspace(.12,.88,studs): i=int(q*(k-1)); b.ball(C[i]+n[i]*(t+.004),.02,DSILV,5)
        b.on(*z)
def corner_piece(S,b,u,v,du,dv,col=SILVER,w=.05): # metal frame on the corner of a panel
    z=b.k; b.z('M'); S.line([(u,v-dv),(u,v),(u-du,v)],w*1.4,col,.035,k=14); S.line([(u-du*.32,v-dv*.75),(u-du*.32,v-dv*.36),(u-du*.75,v-dv*.36)],w*.7,col,.025,k=12); S.line([(u,v-dv),(u-du*.3,v-dv*.75)],w*.7,col,.025,k=4); S.line([(u-du,v),(u-du*.75,v-dv*.36)],w*.7,col,.025,k=4); p,n=S.at(u-du*.16,v-dv*.16,.03); b.star(p,n,.06,.02,.02,col); b.on(*z)
def star_clasp(b,S,y,col=SILVER,R=.13):
    z=b.k; b.z('M'); p,n=S.at(0,VY(y),.03); b.star(p,n,R,R*.28,.035,col,long=1.25)
    for g in(-1,1): S.line(spline([(g*.10,VY(y),0),(g*.17,VY(y+.05),0),(g*.24,VY(y),0),(g*.18,VY(y-.03),0)],8)[:,:2],.022,col,.018); p,n=S.at(g*.26,VY(y),.02); b.ball(p,.024,col,6)
    b.on(*z)
def halo(b,z_='G',R=1.05,r=.038,col='a45cff',tilt=0,c=(0,4.95,-.62),spikes=(),a0=0,a1=360,k=6,n=56,M=None,inner=None):
    b.on('Halo',z_); M=np.eye(3) if M is None else M; c=np.asarray(c,float); b.torus(c,M,R,r,col,a0,a1,n,k)
    if inner: b.torus(c,M,R-inner,r*.5,col,a0,a1,n,4)
    for a,l,w in spikes: t=math.radians(a); d=M@np.array([math.cos(t),math.sin(t),0]); p=c+d*(R if np.ndim(R)==0 else 1); b.star(p+d*l*.18,M[:,2],l*.62,w,w*.8,col,up=d,long=1.45)
def card(b,c,M,col='9a56f2',w=.36,h=.52):
    c=np.asarray(c,float); z=b.k; b.z('S').box(c,(w,h,.03),'221733',M,.01); b.z('G')
    for sg in(1,-1):
        q=np.array([(-w/2,-h/2,0),(w/2,-h/2,0),(w/2,h/2,0),(-w/2,h/2,0)])@M.T+c+M[:,2]*.012*sg; b.sweep(np.concatenate([np.linspace(q[i],q[(i+1)%4],4)[:-1] for i in range(4)]),M[:,2]*sg,.035,.012,col,closed=True); b.star(c+M[:,2]*.018*sg,M[:,2]*sg,h*.27,h*.07,.02,'d9b8ff',up=M[:,1])
    b.on(*z)
NOIR_ALL=('ArmU','ArmL','LegU','LegL','Foot','Hips','Neck')
@outfit
def Noir():
    b=B(); sleeve(b); legs(b); hips(b); furcollar(b); return b
@outfit
def Blazer():
    b=B(); S=shirt(b,'dcdce4',buttons=(3.35,3.05,2.75)); collar(b,'dcdce4'); tie(b,'26262d',y1=3.25)
    S,T=coat(b,((4.05,.20),(3.6,.31),(2.95,.36),(2.34,.42))); b.on('Torso')
    straps(b,[(-.62,3.4,-.68),(-.60,4.02,-.50),(-.58,4.14,0),(-.50,3.98,.52),(-.30,3.62,.72),(.10,3.15,.72),(.62,2.62,.70),(1.02,2.36,.46),(1.14,2.30,-.05)],.22,buck=((.55,(.30,.30,SILVER)),),studs=9)
    straps(b,[(1.12,2.32,-.05),(1.0,2.36,-.55),(.45,2.65,-.70),(-.2,3.1,-.72),(-.62,3.42,-.70)],.22)
    for y,x in((3.02,-.74),): straps(b,[(x-.30,y+.02,.60),(x-.02,y+.05,.70),(x+.26,y+.0,.71)],.12,buck=((.5,(.20,.17,SILVER)),),k=8)
    b.on('Hips'); P,N=loop(0,2.27,1.09,TB,53,.66,lambda s:.17*rr(s)[0]*1.0); b.sweep(P,N,.17,.045,'202026',closed=True,edge='5a5c6a'); b.z('M').buckle(np.array([-.66,2.17,.72]),rot((0,0,1),12),.36,.32,SILVER,.055); b.z('')
    b.on('Tail'); panel(b,-1.02,-.40,1.52,.34,seed=31,rag=.10,n=2,lean=-.22,pleat=(1.2,.04)); panel(b,-2.25,-.95,1.75,.62,seed=32,rag=.16,n=4,lean=-.28,pleat=(3.1,.08)); panel(b,-2.96,-2.15,1.8,.45,seed=33,rag=.14,n=2,pleat=(1.6,.06)); panel(b,2.1,2.96,1.8,.45,seed=34,rag=.14,n=2,pleat=(1.6,.06)); panel(b,1.0,2.2,1.72,.55,seed=35,rag=.16,n=4,lean=.24,pleat=(2.6,.08))
    R=panel(b,.42,1.06,1.45,.16,seed=36,rag=.03,n=1,pleat=(.7,.02)); corner_piece(R,b,.10,.93,-.42,.20)
    b.on('Tail'); straps(b,[(-1.12,1.86,.62),(-.86,1.80,.86),(-.60,1.84,.84)],.10,buck=((.5,(.16,.14,SILVER)),),k=8)
    return b
@outfit
def Vest():
    b=B()
    b.on('ArmU'); W='e2e2ea'; ys=rows(4.03,2.80,11,.13,(1,0)); q=ease(ys,((2.8,.60),(3.2,.545),(3.8,.505),(4.03,.40))); f=lambda S,Y:.022*np.sin(6.63*S+1.2*np.sin(2*Y))*np.clip((4.0-Y)*1.1,0,1); tubecloth(b,ys,q,q,1.45,W,fold=f,edge=0); cap(b,1.45,4.03,.40,W)
    b.on('ArmL'); ys=np.array([3.0,2.85,2.7,2.55,2.42,2.32,2.25,2.20]); q=np.array([.565,.60,.635,.655,.645,.59,.53,.50]); g=lambda S,Y:.024*np.sin(6.63*S+1.2*np.sin(2*Y))+.03*np.sin(16.58*S)*np.clip((2.5-Y)*4,0,1); tubecloth(b,ys,q,q,1.45,W,fold=g); band(b,1.45,2.18,.07,.50,.03,'b9bac6'); ys=np.array([2.16,2.08,2.0,1.94]); tubecloth(b,ys,np.array([.50,.53,.56,.58]),np.array([.50,.53,.56,.58]),1.45,W,fold=lambda S,Y:.035*np.sin(16.58*S+.6)*np.clip((2.2-Y)*4,0,1)); under(b,1.45,1.97,.5,'77788a')
    shirt(b,W,x=.5); vest(b,buttons=(3.0,2.82,2.64)); collar(b,W); cravat(b,W)
    S,T=coat(b,((4.05,.36),(3.6,.42),(2.95,.50),(2.34,.56)),trim='a7a9b6',tw=.045)
    b.on('Tail'); a=dict(trim='a7a9b6',tw=.045)
    P1=panel(b,-1.16,-.56,1.62,.24,seed=41,rag=.05,n=1,lean=-.10,pleat=(.8,.03),**a); P2=panel(b,.56,1.16,1.62,.24,seed=42,rag=.05,n=1,lean=.10,pleat=(.8,.03),**a)
    for s0,s1,sd,ln in((-2.2,-1.1,43,-.22),(1.1,2.2,44,.22)): panel(b,s0,s1,1.68,.50,seed=sd,rag=.42,n=6,lean=ln,pleat=(2.6,.07))
    panel(b,-2.96,-2.1,1.75,.38,seed=45,rag=.4,n=5,pleat=(1.8,.06)); panel(b,2.1,2.96,1.75,.38,seed=46,rag=.4,n=5,pleat=(1.8,.06))
    b.z('M'); vine(P1,.42,.86,.55,.16,SILVER,.035,-1); vine(P2,.58,.86,.55,.16,SILVER,.035,1); b.on('Torso','M')
    for g in(-1,1): vine(S,g*.66,VY(2.62),.32,.10,SILVER,.028,g)
    b.on('Tail','M')
    for sg,z in((.42,.76),(.62,.80)): b.chain(arc((-.42,2.34,.66),(.86,2.34,.66),sg,22)+np.array([0,0,1])*(z-.66)*np.sin(np.linspace(0,np.pi,22))[:,None],.085,.014,SILVER)
    charm(b,(-.42,2.34,.70),.42,1,SILVER); return b
def hood(b,col,tint,rag=.10,seed=2,tip=.12,wide=1.,void=True,rim=None,front=.74,top=5.52,low=3.86,deep=.98):
    r=np.random.default_rng(seed); b.on('Hood'); ph=r.uniform(0,6,4)
    tu,tl=teeth(seed,11,0,rag)
    def f(u,v): # u: left neck, over the head, right neck. v: rim to back
        a=np.pi*u; c,s_=np.cos(a),np.sin(a); w=np.interp(v,[0,.25,.5,.72,.86,1],[.68,.78,.82,.80,.70,.56])*wide; h=np.interp(v,[0,.2,.42,.60,.74,.86,.94,1],[top-.16,top,top-.01,top-.07,top-.26,top-.66,top-1.15,3.95]); z=np.interp(v,[0,.28,.50,.66,.80,.9,1],[front,.34,-.16,-.56,-deep+.10,-deep,-deep-.04]); z=z-np.interp(u,tu,tl)*(1-np.clip(v*6,0,1))-.16*(1-s_)**2*(1-v)+.10*(np.abs(c)<.25)*0
        x=w*spow(c,.62)*(1+.30*(1-s_)**3); y=low+(h-low)*spow(s_,.52)+tip*np.exp(-((u-.5)/.07)**2)*np.exp(-((v-.10)/.18)**2); fo=.028*np.sin(9*v+3.5*np.cos(a)+ph[0])*np.clip(1.3-s_*.6,0,1)+.014*np.sin(17*v+2*c+ph[1]); return np.stack([x+fo*c*1.2,y+fo*s_,z+fo*.5],-1)
    us=np.unique(np.concatenate([tu,np.linspace(0,1,27)])); S=Surf(b,f,flip=True); S.sheet(us,np.array([0,.03,.08,.16,.25,.35,.46,.57,.68,.79,.9,1]),lambda u,v:mix(col,tint,.0)*(1-.10*np.sin(9*v+3.5*np.cos(np.pi*u)+ph[0]))[...,None],back=lambda C:C*.16,thick=.05)
    if rim: S.line(np.stack([np.linspace(.02,.98,40),0*np.linspace(0,1,40)+.035],1),.055,rim,.03)
    if void: b.box((0,4.60,-.02),(1.27,1.25,1.24),'050506',bev=.16)
    return S
def scarf(b,col,layers=((3.97,.80,.62,.17,.0),(4.10,.74,.60,.15,.10),(4.22,.68,.60,.13,-.08)),seed=5):
    b.on('Neck'); r=np.random.default_rng(seed)
    for y,hx,hz,th,ti in layers:
        t=np.linspace(0,2*np.pi,41); ph=r.uniform(0,6); a=np.linspace(0,2*np.pi,9); P=[]
        for tt in t: o=np.array([math.sin(tt),0,math.cos(tt)]); c=np.array([math.sin(tt)*hx,y+ti*math.sin(tt)-.10*math.cos(tt),math.cos(tt)*hz+.02]); q=th*(1+.16*math.sin(3*tt+ph)); P.append([c+o*math.cos(k)*q*(.62+.10*math.sin(5*k+4*tt+ph))+np.array([0,1,0])*math.sin(k)*q*(.95+.12*math.sin(3*k+5*tt)) for k in a])
        P=np.array(P); P[-1]=P[0]; tt,k=np.meshgrid(t,a,indexing='ij'); b.grid(P,H(col)*(1+.10*np.sin(5*k+4*tt+ph))[...,None],flip=True)
@outfit
def Pilgrim():
    b=B(); C,D='d9d4d0','b9b2b0'
    b.on('Torso'); S=chest(b,1.0,.565,creases(5,.012,((3.0,.4,14),))); S.sheet(np.linspace(-HALF,HALF,41),VS,H(BLK)); b.z('M')
    for y in(3.0,2.8,2.6): p,n=S.at(.16,VY(y),.015); b.ball(p,.026,DSILV,6)
    hood(b,C,D,.14,seed=7,tip=.16); scarf(b,C); cc=(C,'c4bdba')
    b.on('Neck') # shawl over the shoulders
    for g,sd in((-1,21),(1,22)):
        tu,tl=teeth(sd,7,0,.34)
        def f(u,v,g=g,tu=tu,tl=tl): x=g*(.55+1.42*np.clip(v,0,1)*(1-np.interp(u,tu,tl)*.55)); t=np.clip(v,0,1)*(1-np.interp(u,tu,tl)*.55); zz=(1-2*u)*(.50+.12*t); y=4.10-.02*t+.03*np.cos(8*u+3*v)-np.maximum(np.abs(zz)-.46,0)*1.5-.62*np.clip(t-.72,0,1)**1.2*1.6; return np.stack([x,y+.05,zz],-1)
        Surf(b,f,flip=g>0).sheet(np.unique(np.concatenate([tu,np.linspace(0,1,9)])),SEG(0,1,9),lambda u,v:H(C)*(1-.12*np.sin(9*u+4*v))[...,None],back=D,thick=.05)
    Q=lambda *p,**k:ribbon(b,*p,**k); b.on('Cape')
    Q([(.95,3.95,.40),(.35,3.70,.80),(-.15,3.52,.82),(-.55,3.62,.74)],[.55,.62,.5,.3],cc,seed=4,side=(0,1,0),tear=.05,wavy=.06,back=D,k=12)
    Q([(-.10,3.86,.70),(.45,3.45,.86),(.95,2.95,.84),(1.35,2.45,.76)],[.5,.85,.80,.45],cc,seed=6,side=(-.55,-.8,0),tear=.40,wavy=.06,back=D,k=14,fork=4)
    Q([(-1.55,4.14,.22),(-1.98,3.80,.10),(-2.08,2.9,.0),(-2.12,1.8,-.05),(-2.2,.55,-.10)],[.8,.95,.9,.95,.95],cc,seed=9,side=(0,0,1),tear=.36,wavy=.08,back=D,k=22,fork=4)
    Q([(.62,3.60,.74),(.66,2.9,.80),(.72,2.0,.84),(.80,.95,.90)],[.42,.46,.50,.55],cc,seed=12,tear=.34,wavy=.05,back=D,k=20,fork=4)
    Q([(-.30,3.60,.78),(-.36,3.2,.78),(-.42,2.72,.76)],[.30,.32,.30],cc,seed=14,tear=.5,wavy=.03,back=D,k=10,fork=3)
    Q([(-.9,3.95,-.62),(-.95,3.0,-.82),(-.95,2.0,-.98),(-1.0,.7,-1.16)],[1.0,1.1,1.15,1.2],cc,seed=16,side=(-1,0,0),tear=.3,wavy=.09,back=D,k=20,fork=6); Q([(.5,4.0,-.62),(.55,3.0,-.80),(.6,2.0,-.92),(.65,1.05,-1.02)],[1.2,1.25,1.2,1.1],cc,seed=17,side=(-1,0,0),tear=.36,wavy=.09,back=D,k=20,fork=6)
    b.on('Torso'); charm(b,(-.62,3.45,.76),.55,1); b.on('Hang'); charm(b,(-.50,2.34,.70),.5,0,SILVER); charm(b,(-.10,2.34,.70),.34,1,SILVER); charm(b,(.78,2.34,.92),.5,2,SILVER); b.on('Hips'); band(b,0,2.12,.10,1.03,.035,'1d1d22',T=TB,hz=.60,tilt=lambda s:.06*rr(s)[0],edge='4c4d58'); return b
@outfit
def Arcane():
    b=B(); T0='8f8178'; b.on('Torso'); S=chest(b,1.0,.565,creases(5,.010,((3.0,.4,14),))); S.sheet(SEG(-.62,.62,12),VS,lambda u,v:H('1b1b21')*(1-.35*np.exp(-(u/.03)**2))[...,None]); collar(b,'24242b')
    for y in(3.42,3.10,2.80): star_clasp(b,S,y)
    b.z('M').star((0,3.74,.72),(0,.1,1),.10,.03,.04,SILVER); b.z('G').ball((0,3.74,.77),(.045,.05,.03),'b478ff',8); 
    K,T=coat(b,((4.05,.30),(3.6,.38),(2.95,.44),(2.34,.50)),trim=T0,tw=.04)
    b.on('Tail'); a=dict(trim=T0,tw=.045); P1=panel(b,-1.18,-.50,2.02,.26,seed=51,rag=.03,n=1,lean=-.10,pleat=(.8,.03),wl=lambda u:.86+.14*u,**a); P2=panel(b,.50,1.18,2.02,.26,seed=52,rag=.03,n=1,lean=.10,pleat=(.8,.03),wl=lambda u:1-.14*u,**a)
    for s0,s1,sd in((-2.1,-1.14,53),(1.14,2.1,54),(-2.96,-2.06,55),(2.06,2.96,56)): panel(b,s0,s1,1.9,.34,seed=sd,rag=.06,n=2,pleat=(1.8,.06),trim=T0,tw=.035,ends=(0,0))
    b.z('M'); vine(P1,.60,.90,.62,.26,'b9a79a',.032,-1,1.1); vine(P2,.40,.90,.62,.26,'b9a79a',.032,1,1.1); b.on('Torso','M'); vine(K,-.74,VY(3.05),.3,.10,'b9a79a',.026,-1)
    pc=('1a1424','a566ff'); b.on('Tail')
    for g,sd in((-1,61),(1,62)):
        ribbon(b,[(g*.98,2.40,.10),(g*1.30,1.75,.16),(g*1.72,1.05,.22),(g*2.12,.42,.30)],[.42,.52,.58,.5],pc,seed=sd,tear=.34,wavy=.07,back='6b3fc0',edge='c79bff',k=16,fork=2,g=1.15); ribbon(b,[(g*.98,2.40,-.20),(g*1.16,1.8,-.06),(g*1.38,1.15,.16),(g*1.52,.45,.40)],[.40,.46,.5,.42],pc,seed=sd+9,tear=.34,wavy=.07,back='6b3fc0',edge='c79bff',k=16,fork=2,g=1.15)
    b.on('Hang','S'); M=rot((0,0,1),-7)@rot((0,1,0),14); c=np.array([.86,2.36,.98]); bz='8a7668'; b.box(c,(.62,.80,.22),'3a3230',M,.03); b.box(c+M[:,2]*.0,(.58,.74,.19),'d8cfc0',M@rot((0,1,0),0),.01); b.z('M')
    for sx in(-1,1):
        b.box(c+M@[sx*.31,0,.12],(.07,.84,.05),bz,M,.015); b.box(c+M@[0,sx*.40,.12],(.66,.07,.05),bz,M,.015); b.box(c+M@[sx*.31,0,-.12],(.07,.84,.05),bz,M,.015); b.box(c+M@[0,sx*.40,-.12],(.66,.07,.05),bz,M,.015)
        for sy in(-1,1): b.box(c+M@[sx*.29,sy*.38,.125],(.13,.13,.075),'b39a86',M,.02)
    b.star(c+M@[0,0,.115],M[:,2],.24,.07,.05,'c9b09a',M[:,1]); b.torus(c+M@[0,0,.115],M,.17,.012,bz,n=20,k=4); b.chain([c+M@[-.25,.42,0],np.array([.62,2.5,.68])],.07,.012,DSILV); b.chain([c+M@[.25,.42,0],np.array([1.0,2.5,.55])],.07,.012,DSILV)
    halo(b,'G',1.08,.045,'8a45ee',c=(0,4.98,-.70),spikes=((90,.95,.09),(35,.52,.055),(62,.40,.05),(118,.40,.05),(145,.52,.055),(5,.30,.04),(175,.30,.04)))
    b.on('Float'); card(b,(-1.95,4.52,.35),rot((0,0,1),24)@rot((0,1,0),18)); card(b,(1.88,4.66,.15),rot((0,0,1),-16)@rot((0,1,0),-20)); card(b,(-2.30,3.12,.45),rot((0,0,1),-10)@rot((0,1,0),22),w=.31,h=.45); return b
RINGM=rot((0,0,1),20)@rot((1,0,0),8)
def orbit(b,M,R=2.30,r=.062,col='d9dbe4',spikes=8,c=(0,3.38,0),flat=None,seed=3,big=2):
    b.on('Ring','M'); r_=np.random.default_rng(seed); c=np.asarray(c,float); E=M@rot((1,0,0),90); n=72; t=np.linspace(0,2*np.pi,n,endpoint=False)
    for dr,rr_ in((0,r),(-r*1.5,r*.55),(r*1.5,r*.5)): p=np.stack([np.cos(t)*(R+dr),np.sin(t)*(R+dr),0*t+dr*.4],-1)@E.T+c; b.tube(p,rr_,col if dr==0 else 'aeb1bf',5,closed=True)
    for i in range(spikes):
        a=(i+r_.uniform(-.2,.2))/spikes*2*np.pi; d=E@np.array([math.cos(a),math.sin(a),0]); k=E@np.array([-math.sin(a),math.cos(a),0]); p=c+d*R
        if i%(spikes//big)==0: b.star(p,d,.24,.06,.09,'f1f2f8',up=E[:,2],long=1.5)
        else: b.cone(p,p+unit(E[:,2]*(1 if i%2 else -1)*.8+k*.5+d*.35)*r_.uniform(.22,.34),.05,col,5,'f4f5fa')
@outfit
def Ringwarden():
    b=B(); S=shirt(b,'cfcfd9',x=.45); vest(b,v=2.62,buttons=()); lace(b,S,3.5,2.7,.10,4); collar(b,'24242b')
    K,T=coat(b,((4.05,.28),(3.6,.36),(2.95,.44),(2.34,.52)),trim='6d6a70',tw=.035); b.on('Torso','M'); [vine(K,g*.78,VY(3.2),.3,.10,DSILV,.024,g) for g in(-1,1)]
    pauldron(b,1.45,slot='ArmUL',big=1.); pauldron(b,-1.45,slot='ArmUR',big=1.)
    for g,sl in((1,'ArmUL'),(-1,'ArmUR')): b.on(sl); band(b,g*1.45,3.16,.10,.51,.03,'25252c',edge='565866'); b.z('M').chain(arc((g*1.05,3.42,.55),(g*1.92,3.42,.50),.22,10),.07,.012,DSILV)
    b.on('Tail')
    for g,sd in((-1,71),(1,72)):
        panel(b,*sorted((g*.50,g*1.08)),1.5,.26,seed=sd,rag=.34,n=3,lean=g*.10,pleat=(.8,.03)); panel(b,*sorted((g*.72,g*1.40)),1.92,.20,seed=sd+4,rag=.34,n=4,lean=g*.10,pleat=(1.2,.05),cols=('b9bac4','dcdde4'),edge='f4f4f8',lin='7c7d88',off=-.05); panel(b,*sorted((g*1.1,g*2.2)),1.65,.60,seed=sd+8,rag=.36,n=5,lean=g*.30,pleat=(2.6,.08)); panel(b,*sorted((g*2.1,g*2.96)),1.75,.38,seed=sd+12,rag=.34,n=4,pleat=(1.8,.06))
    b.z('M')
    for g in(-1,1): b.chain([(g*1.05,2.36,.52),(g*1.42,1.72,.50)],.08,.013,SILVER); b.star((g*1.46,1.52,.52),(g*.2,0,1),.17,.05,.05,SILVER); b.chain(arc((g*1.05,2.36,.52),(g*1.40,2.10,-.3),.2,8),.08,.013,SILVER)
    orbit(b,RINGM); return b
@outfit
def Bloodletter():
    b=B(); S=shirt(b,'d2d2da',x=.4,buttons=(3.25,2.95)); collar(b,'8f2029'); tie(b,'7d1a22',y1=3.30); R_,DR=('121014','781722'),'3f0d13'
    b.on('Torso'); b.z('M'); b.star((0,3.80,.76),(0,0,1),.08,.03,.03,SILVER)
    K,T=coat(b,((4.05,.20),(3.6,.30),(2.95,.32),(2.34,.30))); b.on('Torso'); paper(b,(-.64,3.76,.72),rot((0,0,1),9)@rot((1,0,0),0),.27,.50,'a02a30','2a0a0c',5,.03)
    b.on('Hips'); 
    for y,ti,w in((2.62,.03,.20),(2.48,-.03,.22)): band(b,0,y,w,1.09,.05,'8d2229',T=TB,hz=.66,tilt=lambda s,ti=ti:ti*np.sin(2*s)+.02*np.sin(5*s),edge='c94a50')
    b.ball((.40,2.52,.80),(.15,.13,.10),'a02a31',8); b.ball((.27,2.58,.80),(.13,.10,.08),'8d2229',8,rot((0,0,1),30)); b.ball((.55,2.60,.78),(.13,.10,.08),'8d2229',8,rot((0,0,1),-30))
    b.on('Hang'); ribbon(b,[(.42,2.48,.80),(.50,2.0,.92),(.60,1.45,.96),(.62,.95,.98)],[.16,.24,.30,.30],('8d2229','b8343b'),seed=81,tear=.45,back=DR,k=12,fork=3); ribbon(b,[(.36,2.48,.80),(.28,2.1,.90),(.22,1.7,.92)],[.14,.20,.22],('8d2229','b8343b'),seed=82,tear=.5,back=DR,k=9,fork=2)
    paper(b,(-.72,2.60,.80),rot((0,0,1),-6)@rot((1,0,0),4),.40,1.06,seed=8)
    for g,sl in((1,'ArmLL'),(-1,'ArmLR')):
        b.on(sl); band(b,g*1.45,2.66,.17,.505,.04,'8d2229',tilt=lambda s:.05*np.sin(1.65*s),edge='c94a50'); band(b,g*1.45,2.58,.12,.51,.05,'76191f',tilt=lambda s:-.04*np.sin(1.65*s+1),edge='b8343b'); ribbon(b,[(g*1.98,2.68,.25),(g*2.12,2.45,.32),(g*2.10,2.05,.36)],[.13,.17,.15],('8d2229','b8343b'),seed=83+g,side=(0,0,1),tear=.4,back=DR,k=9,fork=2)
    b.on('Tail'); q=dict(cols=R_,edge='a2323a',lin=DR,gp=1.35)
    for g,sd in((-1,91),(1,95)):
        panel(b,*sorted((g*.36,g*1.06)),1.55,.24,seed=sd,rag=.42,n=4,lean=g*.12,pleat=(.9,.04),**q); panel(b,*sorted((g*.95,g*2.1)),1.7,.55,seed=sd+1,rag=.40,n=5,lean=g*.26,pleat=(2.6,.08),holes=2,**q); panel(b,*sorted((g*2.0,g*2.96)),1.75,.38,seed=sd+2,rag=.38,n=5,pleat=(1.8,.06),**q)
        ribbon(b,[(g*1.0,2.36,.25),(g*1.42,1.75,.32),(g*1.85,1.1,.36),(g*2.35,.62,.40)],[.34,.44,.46,.40],('2a0f14','a3252f'),seed=sd+3,tear=.36,wavy=.08,back=DR,edge='c04850',k=15,fork=3,g=.8)
    return b
@outfit
def Clockwork():
    b=B(); G=GOLD
    b.on('ArmL'); ys=rows(2.98,2.42,6,.05,(0,0)); tubecloth(b,ys,.50+0*ys,.50+0*ys,1.45,BLK,fold=creases(4,.016,((2.75,.18,24),)),edge=.55); band(b,1.45,2.47,.11,.525,.03,'2a2622'); b.z('M'); band(b,1.45,2.55,.035,.53,.035,G); band(b,1.45,2.39,.035,.53,.035,G); b.z(''); ys=rows(2.42,1.93,7,.05,(0,1)); q=ease(ys,((1.93,.52),(2.1,.535),(2.42,.515))); tubecloth(b,ys,q,q,1.45,'d6d6de',fold=creases(8,.014,((2.15,.18,20),))); under(b,1.45,1.93,.52,'8a8b98')
    shirt(b,'d6d6de',x=.5); vest(b,v=2.95,buttons=(2.88,2.72,2.56),bcol=G); collar(b,'d6d6de'); cravat(b,'b9bac6',long=.10,metal=G)
    K,T=coat(b,((4.05,.36),(3.6,.42),(2.95,.48),(2.34,.52)),trim=G,tw=.05); b.on('Torso','M'); vine(K,-.80,VY(3.3),.3,.12,G,.028,-1); vine(K,.86,VY(2.9),.26,.12,G,.026,1)
    for y in(3.2,2.9,2.6): p,n=K.at(-.60,VY(y),.03); b.ball(p,(.045,.045,.025),G,8)
    pauldron(b,-1.45,'1d1d23',G,True,1.08,'ArmUR'); b.on('ArmUR','M').chain(arc((-1.02,3.42,.58),(-1.95,3.40,.48),.26,10),.08,.014,G)
    b.on('Tail'); a=dict(trim=G,tw=.055,rag=.03,n=1); P1=panel(b,-1.12,-.52,1.98,.20,seed=101,lean=-.06,pleat=(.8,.03),wl=lambda u:.92+.08*u,**a); P2=panel(b,.52,1.12,1.98,.20,seed=102,lean=.06,pleat=(.8,.03),wl=lambda u:1-.08*u,**a)
    wv=lambda k:(lambda u:.93+.07*np.cos(u*k))
    P3=panel(b,-2.25,-1.05,1.98,.66,seed=103,rag=.02,n=6,lean=-.30,pleat=(3.0,.11),wl=wv(19),trim=G,tw=.055,ends=(1,0)); P4=panel(b,1.05,2.25,1.98,.66,seed=104,rag=.02,n=6,lean=.30,pleat=(3.0,.11),wl=wv(19),trim=G,tw=.055,ends=(0,1)); panel(b,-2.96,-2.15,1.98,.46,seed=105,rag=.02,n=4,pleat=(2.0,.09),wl=wv(14),trim=G,tw=.05,ends=(0,0)); panel(b,2.15,2.96,1.98,.46,seed=106,rag=.02,n=4,pleat=(2.0,.09),wl=wv(14),trim=G,tw=.05,ends=(0,0))
    b.z('M'); vine(P1,.55,.90,.6,.22,G,.034,-1,1.1); vine(P2,.45,.90,.6,.22,G,.034,1,1.1); vine(P3,.62,.88,.24,.18,G,.034,-1); vine(P4,.38,.88,.24,.18,G,.034,1)
    for y in(2.25,1.95,1.65): p,n=P1.at(.80,(2.44-y)/2.0,.03); b.ball(p,(.04,.04,.022),G,8)
    b.on('Torso','M'); b.chain(spline([(.50,3.62,.74),(.62,3.0,.80),(.54,2.5,.84),(.50,2.12,.92)],30),.085,.015,G); watch(b,(.50,1.72,.98),rot((1,0,0),-3),.25,G)
    M=np.eye(3); c=np.array([0,4.75,-.66]); b.on('Halo','M'); b.torus(c,M,1.12,.05,G,-14,194,44,6); b.torus(c,M,.98,.025,G,-14,194,40,5); b.torus(c,M,.30,.03,G,0,180,16,5)
    for a in np.linspace(0,180,9): t=math.radians(a); d=np.array([math.cos(t),math.sin(t),0]); b.tube([c+d*.30,c+d*1.0],.022,G,5); L=.58 if a==90 else .42 if a%45<1 else .26; b.gem(c+d*(1.12+L*.30),d,L,.06 if L>.3 else .045,G,5)
    return b
@outfit
def Cascade():
    b=B(); S=shirt(b,'c2c2ce',x=.42,buttons=(3.1,2.85)); vest(b,v=2.72,buttons=()); collar(b,'c2c2ce'); tie(b,'1f1a2a',y1=3.1); E,pc='c9a4ff',('121016','7d41dc')
    K,T=coat(b,((4.05,.28),(3.6,.36),(2.95,.44),(2.34,.52))); b.on('Neck','M')
    for sg,z in((.30,.10),(.44,.13),(.60,.16)): b.chain(arc((-.46,3.84,.66),(.46,3.84,.66),sg,18)+np.array([0,0,1])*z*np.sin(np.linspace(0,np.pi,18))[:,None],.085,.015,SILVER)
    charm(b,(0,3.28,.82),.20,2,SILVER)
    for g,sl,sd in((1,'ArmUL',111),(-1,'ArmUR',121)):
        b.on(sl); r=lambda p,w,i,**k:ribbon(b,[(g*x,y,z) for x,y,z in p],w,k.pop('c',('24183a','9a5cf5')),seed=sd+i,back='5a34a8',edge=E,g=.7,**k)
        r([(.80,4.08,.30),(1.40,4.16,.36),(1.95,4.22,.40),(2.42,4.48,.42)],[.30,.42,.36,.20],0,side=(0,.3,1),tear=.3,k=11); r([(.80,4.02,.45),(1.35,3.95,.62),(1.90,3.65,.66),(2.30,3.05,.70)],[.30,.36,.34,.24],1,side=(0,1,.2),tear=.4,k=12); r([(1.0,4.02,.52),(1.30,3.55,.64),(1.40,3.1,.66),(1.42,2.7,.68)],[.22,.28,.24,.2],2,tear=.5,k=10); r([(.85,4.10,-.30),(1.45,4.14,-.36),(2.05,3.92,-.40),(2.40,3.5,-.42)],[.3,.4,.34,.2],3,side=(0,.3,1),tear=.4,k=11)
    b.on('Tail'); q=dict(cols=pc,edge=E,lin='4a2c86',gp=1.7)
    for g,sd in((-1,131),(1,141)):
        panel(b,*sorted((g*.50,g*1.12)),1.75,.24,seed=sd,rag=.48,n=4,lean=g*.10,pleat=(.9,.04),**q); panel(b,*sorted((g*1.0,g*2.1)),1.85,.50,seed=sd+1,rag=.46,n=5,lean=g*.24,pleat=(2.6,.08),holes=2,**q); panel(b,*sorted((g*2.0,g*2.96)),1.85,.36,seed=sd+2,rag=.42,n=5,pleat=(1.8,.06),**q)
        b.on('Cape'); ribbon(b,[(g*.42,3.55,.72),(g*.58,2.8,.80),(g*.82,1.8,.98),(g*1.05,.62,1.10)],[.22,.34,.44,.36],('121016','7d41dc'),seed=sd+4,tear=.40,back='4a2c86',edge=E,k=20,fork=2,g=1.9); ribbon(b,[(g*.75,3.60,.70),(g*.95,2.8,.76),(g*1.30,1.8,.80),(g*1.72,.75,.82)],[.2,.32,.38,.3],('121016','7d41dc'),seed=sd+5,tear=.42,back='4a2c86',edge=E,k=20,fork=2,g=1.9); b.on('Tail')
        ribbon(b,[(g*1.0,2.36,-.1),(g*1.40,1.7,-.05),(g*1.80,1.1,.05),(g*2.2,.35,.1)],[.32,.40,.4,.3],pc,seed=sd+6,tear=.42,wavy=.08,back='4a2c86',edge=E,k=15,fork=2,g=.9)
    b.on('Float','G'); cs=(((-2.05,4.75,.2),(.10,1,0),.98,.17),((1.15,5.75,-.2),(.35,1,.1),.52,.13),((-2.42,2.85,.35),(-.18,1,0),.80,.15),((2.38,2.75,.35),(.16,1,0),.72,.13),((2.2,5.0,-.1),(.5,1,0),.24,.07),((-1.5,5.6,-.2),(-.3,1,0),.22,.06))
    for c,a,l,w in cs: b.gem(c,a,l,w,'9a5cf5',5,'d9bcff')
    return b
def drape(b,g,col,back,seed,slot,front=.62,out=.62,y=4.14,rag=.10,down=.34,n=6): # cloth over one shoulder
    b.on(slot); tu,tl=teeth(seed,n,0,rag)
    def f(u,v): t=v*(1-np.interp(u,tu,tl)); x=1.45-.75+t*(.75+out*1.0); zz=(1-2*u)*(front+.05*np.sin(7*t+seed)); yy=y-.03*np.cos(7*u+2*v)-np.maximum(np.abs(zz)-.44,0)*1.9-down*np.clip((x-1.86)/.25,0,1.6)**1.3; xx=np.minimum(x,1.86+.10*np.clip(x-1.86,0,1)+np.clip(x-1.86,0,.13)); return np.stack([g*xx,yy+.018*np.sin(15*u+4*v+seed),zz],-1)
    S=Surf(b,f,flip=g>0); S.sheet(np.unique(np.concatenate([tu,np.linspace(0,1,13)])),SEG(0,1,12),lambda u,v:H(col)*(1-.10*np.sin(15*u+4*v+seed))[...,None],back=back,thick=.05); return S
def scales(b,g,G):
    c=np.array([g*2.32,3.32,.42]); b.on('Float','M'); b.cone(c-[0,.10,0],c+[0,.52,0],.035,G,6); b.ball(c+[0,-.02,0],.06,G,8); b.gem(c+[0,.56,0],(0,1,0),.18,.045,G,5)
    for sg in(-1,1):
        P=spline([c+[0,0,0],c+[sg*.16,.10,0],c+[sg*.34,.05,0],c+[sg*.46,.14,0]],10); b.tube(P,np.linspace(.035,.012,10),G,6)
        for i in range(3): b.cone(P[4+i*2],P[4+i*2]+[sg*.05,.20-.03*i,0],.028,G,4)
    p=c-[0,.98,0]
    for a in(20,140,260): t=math.radians(a); b.tube([c-[0,.06,0],p+[math.cos(t)*.36,.04,math.sin(t)*.36]],.010,G,4)
    b.lathe(p,np.stack([[1,0,0],[0,0,-1],[0,1,0]],1).astype(float),[(.0,-.12),(.20,-.09),(.33,-.02),(.39,.05),(.36,.055),(.28,.0),(0,-.05)],G,18)
@outfit
def Judge():
    b=B(); W,W2,G='e9e6e6','bfbabd','dcb271'; S=shirt(b,'b9b8c2',x=.45); lace(b,S,3.55,2.72,.13,5,G,.026)
    K,T=coat(b,((4.05,.32),(3.6,.36),(2.95,.36),(2.34,.38)),trim=G,tw=.045); b.on('Torso','M'); vine(K,.62,VY(2.9),.26,.12,G,.026,1); vine(K,-.62,VY(2.9),.26,.12,G,.026,-1)
    hood(b,W,W2,.05,seed=17,tip=.05,rim=None,top=5.56,wide=1.04,front=.70); 
    for y,ti in((4.86,.02),(4.99,-.02),(5.09,.03)): b.on('Hood'); s_=np.linspace(-1.05,1.05,19); x_,z_,_,_=rr(s_,TL); nx_,nz_=nrm(s_,TL); b.sweep(np.stack([x_/.5*.655,y+ti*np.sin(1.65*s_),z_/.5*.645],1),np.stack([nx_,0*nx_,nz_],1),.13,.03,W)
    scarf(b,W,((3.95,.74,.60,.17,.03),(4.10,.70,.60,.16,-.04),(4.24,.66,.60,.13,.05)),seed=8)
    for g,sl in((1,'ArmUL'),(-1,'ArmUR')): drape(b,g,W,W2,150+g,sl); b.on(sl,'M').chain(arc((g*1.0,3.62,.56),(g*1.95,3.62,.5),.20,10),.08,.013,G)
    b.on('Cape'); q=dict(back='a59fa3',edge='d9bf95',wavy=.07)
    for g,sd in((-1,161),(1,171)):
        brooch(b,(g*.66,3.70,.78),(g*.15,.05,1),.16,G,None); b.z(''); ribbon(b,[(g*.66,3.70,.74),(g*.70,2.9,.82),(g*.84,1.9,.96),(g*.98,.85,1.08)],[.20,.46,.58,.5],(W,W),seed=sd,tear=.26,k=20,fork=3,**q); ribbon(b,[(g*.80,3.75,.66),(g*1.05,2.8,.66),(g*1.42,1.5,.86),(g*1.72,.25,1.0)],[.20,.5,.72,.7],(W,W),seed=sd+1,tear=.30,k=22,fork=3,**q); ribbon(b,[(g*1.0,3.7,-.35),(g*1.15,2.7,-.30),(g*1.75,1.4,-.15),(g*2.45,.55,.0)],[.3,.6,.72,.55],(W,W),seed=sd+2,side=(1,0,.5),tear=.26,k=20,fork=2,**q); ribbon(b,[(g*.45,4.02,-.62),(g*.5,2.8,-.80),(g*.62,1.6,-.98),(g*.72,.3,-1.16)],[.95,1.05,1.15,1.2],(W,W),seed=sd+3,side=(-1,0,0),tear=.26,k=20,fork=5,**q)
    b.on('Hang'); ribbon(b,[(0,2.36,.70),(.02,1.7,.74),(0,1.0,.76),(.02,.18,.78)],[.24,.30,.34,.36],(W,W),seed=181,tear=.2,k=16,fork=2,**q)
    b.on('Hips','M'); band(b,0,2.53,.035,1.045,.06,G,T=TB,hz=.60); band(b,0,2.33,.035,1.045,.06,G,T=TB,hz=.60); brooch(b,(0,2.43,.70),(0,0,1),.17,G)
    b.on('Tail'); a=dict(trim=G,tw=.05,rag=.03,n=1); P1=panel(b,-1.05,-.40,1.75,.12,seed=191,pleat=(.8,.02),**a); P2=panel(b,.40,1.05,1.75,.12,seed=192,pleat=(.8,.02),**a); corner_piece(P1,b,.93,.93,.45,.18,G); corner_piece(P2,b,.07,.93,-.45,.18,G); b.z('')
    for s0,s1,sd in((-2.1,-1.0,193),(1.0,2.1,194),(-2.96,-2.0,195),(2.0,2.96,196)): panel(b,s0,s1,1.75,.26,seed=sd,rag=.05,n=2,pleat=(1.8,.05))
    for g in(-1,1): scales(b,g,G)
    M=rot((1,0,0),-68); c=np.array([0,5.62,-.30]); b.on('Halo','G'); g2='e2b465'; b.torus(c,M,1.12,.042,g2,n=56,k=6)
    for a,l in((90,.95),(55,.62),(125,.62),(22,.5),(158,.5),(-12,.42),(192,.42),(-60,.3),(240,.3)): t=math.radians(a); p=c+M@np.array([math.cos(t),math.sin(t),0])*1.12; b.star(p+[0,l*.12,0],unit([p[0]*.6,0,1]),l*.5,.055,.05,g2,up=(0,1,0),long=1.4)
    return b
def furband(b,slot,K,cols,seed,rows_,L,w,ctr): # fur along a line, falls outwards and down
    b.on(slot,'S'); r=np.random.default_rng(seed); K=spline(K,60)
    for m,al,ll,li in rows_:
        for i in range(m): t=(i+.5+r.uniform(-.3,.3))/m*59; p=np.array([np.interp(t,range(60),K[:,j]) for j in range(3)]); o=unit((p-ctr)*[1,0,1]); a=math.radians(al+r.uniform(-9,9)); d=o*math.cos(a)+np.array([0,1,0])*math.sin(a)+np.cross([0,1,0],o)*r.uniform(-.25,.25); leaf(b,p+[0,li,0]-o*li*.8,d,np.array([0,1,0])*math.cos(a)-o*math.sin(a),L*ll*r.uniform(.8,1.2),w*r.uniform(.85,1.2),cols,droop=.22)
@outfit
def Regent():
    b=B(); RD,LN='a82232','8c1826'; S=shirt(b,'c9c9d3',x=.42); collar(b,'7d1a26'); lace(b,S,3.62,2.72,.09,5,'a82a35',.028)
    b.z('M'); b.star((0,3.74,.74),(0,0,1),.10,.03,.04,'c23a45'); K,T=coat(b,((4.05,.26),(3.6,.32),(2.95,.34),(2.34,.36)),trim='4d2026',tw=.03)
    furcollar(b,FUR,14,.62,rows_=((15,28,.8),(15,58,1.),(12,78,1.05)),front=3.72,w=.15)
    furband(b,'Neck',[(.50,3.72,.62),(.74,4.0,.50),(.92,4.13,.16),(.94,4.15,-.30),(.55,4.15,-.58),(0,4.15,-.64),(-.55,4.15,-.58),(-.94,4.15,-.30),(-.92,4.13,.16),(-.74,4.0,.50),(-.50,3.72,.62)],FURW,15,((26,-30,.95,0),(24,0,1.05,.05),(22,24,.95,.09)),.62,.15,np.array([0,0,-.02]))
    for g,sl in((1,'ArmUL'),(-1,'ArmUR')):
        furband(b,sl,[(g*.95,4.08,.50),(g*1.4,4.10,.52),(g*1.82,4.08,.44),(g*1.95,4.06,0),(g*1.82,4.08,-.44),(g*1.4,4.10,-.52),(g*.95,4.08,-.50)],FURW,16+g,((17,-52,.95,0),(16,-22,1.0,.05),(13,6,.9,.10),(9,28,.75,.13)),.62,.16,np.array([g*1.30,0,0]))
        b.box((g*1.42,4.06,0),(.95,.10,.92),'a9a7ad',bev=.04)
        b.on('Cape'); brooch(b,(g*.68,3.56,.82),(g*.2,.05,1),.15,DSILV); b.z('M').torus((g*.68,3.56,.84),frame((g*.2,.05,1)),.20,.02,SILVER,n=20,k=5); b.chain(arc((g*.72,3.40,.86),(g*1.98,2.92,.66),.30,20),.09,.016,SILVER); b.chain(arc((g*.66,3.38,.86),(g*1.0,2.55,.80),-.02,12),.08,.014,SILVER); charm(b,(g*.60,3.40,.88),.36,1,SILVER)
        def f(u,v,g=g): # one half of the cape, from the brooch over the arm to the middle of the back
            v=np.clip(v,0,None); a=np.interp(u,[0,.22,.5,.75,1],[.42,1.35,2.2,2.75,np.pi]); q=np.interp(u,tu,tl); vv=v*(1-q); y=3.94-3.62*vv*(1 if True else 1); rx=np.interp(u,[0,.22,.4,1],[1.0,2.0,2.02,1.9])*(.96+.30*vv**1.4); rz=np.interp(u,[0,.22,.5,1],[.86,.74,.74,.72])*(1+.62*vv**1.4); w=.07*np.sin(u*30+2*v)*(.25+vv); return np.stack([g*(np.sin(a)*rx*np.interp(u,[0,.1],[.95,1])+np.sin(a)*w+.10*vv),y,np.cos(a)*rz+np.cos(a)*w+.02],-1)
        tu,tl=teeth(200+g,11,0,.30); C=Surf(b,f,flip=g>0); b.on('Cape'); us=np.unique(np.concatenate([tu,(tu[1:]+tu[:-1])/2])); col=lambda u,v:(H('17151b')*(1-np.clip((v-.62)/.38,0,1)[...,None]**1.5)+H('8c1a28')*np.clip((v-.62)/.38,0,1)[...,None]**1.5)*np.clip(1+.42*np.sin(u*30+2*v)*(.25+v),.6,1.5)[...,None]
        C.sheet(us,np.linspace(0,1,14),col,back=lambda c_:np.broadcast_to(H(LN),c_.shape)*np.clip(.55+c_.mean(-1,keepdims=True)*1.5,.6,1.2),thick=.05); C.line(np.stack([0*np.linspace(0,1,16)+.012,np.linspace(0,.985,16)],1),.07,RD,.02)
        # folded edge that shows the lining
        ribbon(b,[(g*.60,3.42,.88),(g*.56,2.6,.92),(g*.72,1.5,1.06),(g*.92,.55,1.22)],[.10,.26,.44,.55],(LN,RD),seed=211+g,tear=.28,wavy=.06,back='1a1218',edge='e8606a',k=18,fork=3)
    b.on('Hang','M'); b.chain(arc((-.45,2.34,.70),(.85,2.32,.68),.46,22)+np.array([0,0,1])*.08*np.sin(np.linspace(0,np.pi,22))[:,None],.09,.015,SILVER); charm(b,(-.45,2.34,.72),.50,1,SILVER)
    # crown
    b.on('Crown','M'); c=np.array([0,5.18,0]); n=33; t=np.linspace(0,2*np.pi,n); R=.70
    for r_,sg in((R,1),(R-.05,-1)): P=np.stack([np.stack([np.sin(t)*r_*k,0*t+y,np.cos(t)*r_*k],-1) for y,k in((5.10,1),(5.34,1.03))]); b.grid(P,H('2c2530'),flip=sg<0)
    for y,k in((5.10,1.),(5.33,1.03)): b.torus((0,y,0),rot((1,0,0),90),R*k,.03,'5c4a54',n=32,k=5)
    for i in range(12):
        a=i/12*2*np.pi; d=np.array([math.sin(a),0,math.cos(a)]); h=.80 if i==0 else (.52 if i%2==0 else .30); p=d*R*1.02+[0,5.32,0]; b.gem(p+[0,h*.38,0]+d*.02,(d[0]*.12,1,d[2]*.12),h,.085 if h>.4 else .06,'362c38',4)
        if i%2==0: b.on('Crown','G').ball(d*R*1.05+[0,5.22,0],(.045,.05,.045),'ff3b4a',6); b.on('Crown','M')
    b.on('Crown','G'); b.torus((0,5.345,0),rot((1,0,0),90),R*1.035,.012,'ff3040',n=32,k=4)
    halo(b,'G',1.42,.030,'ff2b3c',c=(0,4.85,-.86),spikes=((90,.34,.045),),n=64,inner=.07); return b
@outfit
def Reaper():
    b=B(); V,VD='9a5cf5','2a1c44'; S=shirt(b,'c2c2ce',x=.36,buttons=(3.2,2.95,2.7)); collar(b,'2a2a32'); b.z('M'); b.star((0,3.70,.75),(0,0,1),.12,.035,.04,SILVER); b.z('G').ball((0,3.70,.80),(.04,.045,.03),V,8); charm(b,(0,3.62,.76),.26,2,SILVER)
    K,T=coat(b,((4.05,.26),(3.6,.32),(2.95,.36),(2.34,.42)),trim='54555f',tw=.035)
    hood(b,'1b1b21','101014',.03,seed=27,tip=.10,rim='4b4c58',top=5.60,wide=1.12,front=.82)
    def layer(slot,y0,x1,dy,n,seed,side): # pointed cape over the shoulder
        b.on(slot); g=side
        def f(u,v): v=np.clip(v,0,None); k=np.abs(2*((u*n)%1)-1); t=v*(1+.30*np.clip(v-.55,0,1)*2*k**1.6); a=np.pi*(u); zz=np.cos(a)*(.60+.12*t); x=.50+(x1-.50)*np.minimum(t,1.2)*np.sin(a)**.35; return np.stack([g*x,y0-dy*np.clip(t-.35,0,2)**1.35*1.25-.05*np.cos(a)**2+.02*np.sin(20*u),zz],-1)
        us=np.unique(np.concatenate([np.linspace(0,1,2*n+1),np.linspace(0,1,4*n+1)])); Q=Surf(b,f,flip=g>0); Q.sheet(us,SEG(0,1,9),lambda u,v:H('1b1b21')*(1+.35*np.sin(20*u)*v+.9*np.clip(v-.93,0,1)*8)[...,None],back=VD,thick=.05)
    for g,sl in((1,'ArmUL'),(-1,'ArmUR')): layer(sl,4.13,2.16,1.25,5,1,g); layer(sl,4.20,2.02,.72,4,2,g)
    scarf(b,'1d1d24',((3.93,.80,.62,.20,.0),(4.08,.72,.58,.16,.03)),seed=31)
    b.on('Tail'); q=dict(cols=(BLK,'2a2036'),edge='7a5cb0',lin=VD)
    for g,sd in((-1,221),(1,231)):
        panel(b,*sorted((g*.42,g*1.10)),2.0,.22,seed=sd,rag=.16,n=2,lean=g*.10,pleat=(.9,.03),**q); panel(b,*sorted((g*1.0,g*2.1)),2.0,.50,seed=sd+1,rag=.22,n=4,lean=g*.22,pleat=(2.6,.08),**q); panel(b,*sorted((g*2.0,g*2.96)),2.05,.36,seed=sd+2,rag=.2,n=4,pleat=(1.8,.06),**q)
        ribbon(b,[(g*1.0,2.36,.1),(g*1.36,1.7,.16),(g*1.72,1.1,.22),(g*2.0,.4,.3)],[.3,.38,.4,.3],('1a1424',V),seed=sd+3,tear=.35,wavy=.07,back=VD,edge='c79bff',k=15,fork=2)
    orbit(b,rot((0,0,1),27)@rot((1,0,0),10),2.42,.055,'dfe1ea',6,(0,3.55,0),seed=9); return b
