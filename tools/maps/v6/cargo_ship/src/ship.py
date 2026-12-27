"""Models of the Cargo Ship. python3 ship.py [names] -> ../models.pkl. Names in the game: Cs..., MeshCs..., SoftCs..."""
import sys,pickle,os,time; sys.path.insert(0,'/root/mp'); sys.path.insert(0,'/root/v6/cargo_ship/src')
import numpy as np, math, form
from ml import M,H,Ry,Rx,Rz,ico
from form import S
OUT='/root/v6/cargo_ship/models.pkl'; MAKE={}
NAVY,RED,WHITE,DECK,HOLD='#28507c','#a33d2e','#eceff0','#5f8276','#93695a'; DK,IRON,ST,YEL='#2f353d','#4a525c','#8d99a5','#e3ac38'
sh=lambda c,k:np.clip(H(c)*k,0,1); hsh=lambda *a:(math.sin(sum(v*(12.9898+37.7*i) for i,v in enumerate(a)))*43758.5453)%1
def reg(n,dist=5,k=.6,**a):
    def d(f):
        def g(): m=M(**a); m.fix=False; f(m); m.S=[]; return m.done(dist=dist,k=k)
        MAKE[n]=g; return f
    return d
def grid(m,P,col,zone='M',want=None,N=None,seam=0):
    """sheet of plates: every field has its own colour (col(i,j,centre) -> rgb), light stays smooth. want = side it looks to"""
    P=np.asarray(P,float); du=np.gradient(P,axis=1); dv=np.gradient(P,axis=0); n=np.cross(dv,du) if N is None else N; n=n/np.maximum(np.linalg.norm(n,axis=2,keepdims=True),1e-9)
    if want is not None and (n*want).sum()<0: n=-n
    V=[];NN=[];C=[]
    for i in range(P.shape[0]-1):
        for j in range(P.shape[1]-1):
            q=[(i,j),(i,j+1),(i+1,j+1),(i+1,j)]; p=np.array([P[a] for a in q])
            if np.linalg.norm(np.cross(p[2]-p[0],p[3]-p[1]))<1e-6: continue
            c=np.asarray(col(i,j,p),float); V.append(p); NN.append(np.array([n[a] for a in q])); C.append(np.broadcast_to(c,(4,3)))
    k=np.arange(len(V))*4; F=np.concatenate([np.stack([k,k+1,k+2],1),np.stack([k,k+2,k+3],1)]); V,NN,C=[np.concatenate(a) for a in(V,NN,C)]
    f=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); b=(f*NN[F].sum(1)).sum(1)<0; F[b]=F[b][:,::-1]; m.z.setdefault(zone,[]).append((V,NN,F,np.clip(C,0,1))); return m
def tubes(m,L,r,c,n=5,z='M'): [m.tube(p,r,c,n,z) for p in L]
def rail(m,a,b,h=3.2,c=WHITE,step=6.,top=YEL,y=0):
    a,b=np.array(a,float),np.array(b,float); l=np.linalg.norm(b-a); n=max(1,round(l/step)); P=lambda t,q:(a[0]+(b[0]-a[0])*t,y+q,a[1]+(b[1]-a[1])*t)
    for i in range(n+1): p=P(i/n,0); m.box(p[0],y,p[2],.28,h,.28,c,.04,None,'M')
    for q,cc,r in((h,top,.17),(h*.66,c,.1),(h*.34,c,.1)): m.tube([P(0,q),P(1,q)],r,cc,6 if q==h else 4,'M')
# --- hull ----------------------------------------------------------------------------------------------------------------
@reg('MeshCsHull',dist=9,k=.45,ground=False)
def _(m):
    Q=[0,.045,.14,.27,.41,.56,.70,.80]
    for s in(-1,1):
        def side(qs,col,z='M'): G=np.array([form.shell(q)*[1,1,s] for q in qs]); grid(m,G,col,z,np.array([0,0,s]))
        def blue(i,j,p):
            k=.93+.12*hsh(i,j,s)+.05*math.sin(j*1.7); c=H(NAVY)*k; r=hsh(j,3.3,s); return c*(1-.25*(r>.82)*(i<3))+H('#7a4a34')*.25*(r>.82)*(i<3)
        side(Q,blue); side([.80,.825],lambda i,j,p:H(WHITE)*.96); side([.825,.93,1.02,1.2],lambda i,j,p:H(RED)*(.86+.14*hsh(i,j,s))*(1-.18*(i>0)))
        # bulwark inside, 0.55 thick
        X=np.linspace(148,237.6,28); T=form.top(X); base=np.where(X<158,-.3,5.8); base=np.minimum(base,T-.05); f=lambda x,y:max(0,form.at(x,y)) if x<237 else 0
        ob=np.array([f(x,y) for x,y in zip(X,base)]); ot=np.array([f(x,min(y,9.6)) for x,y in zip(X,T)]); th=.62; lo=np.stack([X,base,s*np.maximum(ob-th,0)],1); hi=np.stack([X,T,s*np.maximum(ot-th,0)],1); G=np.stack([lo,(lo+hi)/2,hi,np.stack([X,T,s*ot],1)]); grid(m,G[:3],lambda i,j,p:H('#dfe5e6')*(.93+.08*hsh(j,s))*(1-.12*(i==0)),'M',np.array([-.2,0,-s])); grid(m,G[2:],lambda i,j,p:H(YEL),'M',np.array([0,1.,0]))
        m.tube([(x,y+.08,s*max(b-.3,0)) for x,y,b in zip(X,T,ot)],.36,YEL,6,'M',False)
        for x in np.arange(170,232,6.2): # ribs of the bulwark
            b=form.at(x,7)-1.0; t=float(form.top(x))
            if b>2: a=math.degrees(math.atan2(form.half(x-2)-form.half(x+2),4)); m.ext([(0,5.9),(-1.9,5.9),(-.2,t-.3),(0,t-.3)],.22,'#cfd7d9',b=.02,at=(x,0,s*b),zone='M',T=Ry(-s*(90-0)+0) if 0 else Ry(-90*s))
        # rubbing strake and hawse pipe with anchor
        P=form.shell(.10); m.tube([(x,y,s*(b+.12)) for x,y,b in P[3:-3]],.34,sh(NAVY,.7),6,'M',False)
        ax,ay=209.,-3.; b=form.at(ax,ay); nn=np.array([.55,-.28,1*s]); nn/=np.linalg.norm(nn); c=np.array([ax,ay,s*b]); u=np.cross([0,1.,0],nn); u/=np.linalg.norm(u); v=np.cross(nn,u); R=np.stack([u,nn,v],1) # local y = outwards, z = up
        m.lathe([(1.1,-.6),(1.9,-.6),(2.1,.2),(1.9,.7),(1.4,.8),(1.1,.4)],'#1f2b38',14,c,'y','M',T=R); m.lathe([(1.25,.1),(0,.1)],'#12181f',14,c,'y','M',T=R)
        B=lambda x,y,z,w,h,d,cc=DK,T=np.eye(3):m.box(*(c+R@np.array([x,y,z],float)-np.array([0,h/2,0])),w,h,d,cc,.12,R@T,'M')
        B(0,1.0,-2.6,.8,.8,5.6); B(0,1.0,-5.4,2.6,1.1,1.5); [B(q*2.0,1.5,-3.9,.7,.8,3.6,DK,Ry(q*26)) for q in(-1,1)]; [B(q*1.6,1.1,-5.6,3.2,.9,1.1) for q in(-1,1)]
    # transom, bottom
    G=[]
    for q in Q+[.825,.93,1.02,1.2]: p=form.shell(q)[0]; G.append([(p[0]-.5*(1-(u*u))*1.2,p[1],u*p[2]) for u in np.linspace(-1,1,9)])
    G=np.array(G); grid(m,G[:8],lambda i,j,p:H(NAVY)*(.9+.12*hsh(i,j)),'M',np.array([-1.,0,0])); grid(m,G[7:9],lambda i,j,p:H(WHITE)*.95,'M',np.array([-1.,0,0])); grid(m,G[8:],lambda i,j,p:H(RED)*(.8+.12*hsh(i,j)),'M',np.array([-1.,0,0]))
    u=np.linspace(-1,1,17); w=float(form.BT[0]); xc=-226-.6*(1-u*u); grid(m,np.array([np.stack([xc,0*u-.05,u*w],1),np.stack([xc,0*u+.42,u*w],1),np.stack([xc+1.0,0*u+.42,u*(w+2)],1),np.stack([0*u-224.3,0*u-.02,u*(w+4.5)],1)]),lambda i,j,p:H('#d7dcdc')*(.94+.08*hsh(i,j)),'M',np.array([-.2,1.,0]))
    V,F=ico(2); m.add(V*[8,3.4,2.6]+[227,-33.0,0],V,F,sh(RED,.95),'M') # bulb
    # white edge of the deck
    X=np.linspace(-225.4,150,34); 
    for s in(-1,1): b=form.half(X); grid(m,np.stack([np.stack([X,0*X+.0,s*(b-1.5)],1),np.stack([X,0*X+.42,s*(b-.9)],1),np.stack([X,0*X+.42,s*(b-.02)],1),np.stack([X,0*X-.05,s*b],1)]),lambda i,j,p:H('#d7dcdc')*(.94+.08*hsh(i,j,s)),'M',np.array([0,1.,.1*s]))
HO=[(-96,-26,-12,26),(12,-26,96,26)]
def deckplates(m,xs,zs,y,edge,lines=True,holes=HO,x0=0):
    """plates with walkway and painted lines. edge(x) = half width"""
    for a,b in zip(xs,xs[1:]):
        for s in(-1,1):
            Z=[z for z in zs]
            for i,(u,v) in enumerate(zip(Z,Z[1:])):
                ea,eb=edge(a),edge(b)
                if any(h[0]<=a and b<=h[2] and v<=h[3] for h in holes): continue
                p=[(a,min(u,ea)),(b,min(u,eb)),(b,min(v,eb)),(a,min(v,ea))]
                if p[0][1]==p[3][1] and p[1][1]==p[2][1]: continue
                ln=lines and v-u<.6; wk=lines and 28<u<34 and not ln; c=H(YEL)*.95 if ln else H('#8b9995' if wk else DECK)*(.92+.13*hsh(a,u,s)); V=np.array([(q[0],y,s*q[1]) for q in p],float); C=np.repeat(c[None],4,0)
                if not ln: C=C*np.array([.9+.16*hsh(round(q[0]),round(q[1]),s) for q in p])[:,None]; C=C*(1-.22*np.array([S(q[1],44,50) for q in p]))[:,None]
                C=C+np.array([.10,.03,-.02])*np.array([(hsh(round(q[0]),round(q[1]),9)>.88)*1. for q in p])[:,None]*(not ln)
                F=[(0,1,2),(0,2,3)]; m.z.setdefault('Q' if wk else 'M',[]).append((V,np.repeat([[0,1.,0]],4,0),np.array([f if (np.cross(V[f[1]]-V[f[0]],V[f[2]]-V[f[0]])[1]>0) else f[::-1] for f in F]),np.clip(C,0,1)))
@reg('SoftCsDeck',dist=6,k=.3,ground=False)
def _(m):
    xs=sorted({-225.0,-222,-217,-208,*range(-196,-96,10),-96,*range(-84,-12,12),-12,-4,4,12,*range(24,96,12),96,*range(106,158,10),157.8}); deckplates(m,xs,[0,6,13,20,26,28.2,28.7,34,34.5,41,46,49.4],0,lambda x:form.half(x)-1.4)
@reg('SoftCsBowDeck',dist=6,k=.3,ground=False)
def _(m): deckplates(m,[158.4,166,174,182,190,198,206,213,219,225,230,234,236.4],[0,5,11,18,25,32,39,46,50.4],6,lambda x:max(0,form.at(x,6)-.55) if x<236 else 0.,False,())
# --- front wall of the raised bow deck: x 158, looks to -x, 6 high ---------------------------------------------------------
@reg('CsBreak',ground=True)
def _(m):
    n=22; Z=np.linspace(-50,50,n+1)
    for i in range(n): z=(Z[i]+Z[i+1])/2; m.box(.55,0,z,1.0,5.9,Z[i+1]-Z[i]-.05,sh(WHITE,.93+.07*hsh(i)),.06,None,'M'); m.box(-.02,0,Z[i],.3,5.6,.3,'#cdd5d7',.04,None,'M')
    m.box(.3,5.2,0,1.9,.62,100.4,YEL,.08,None,'M'); m.box(.1,0,0,.6,.7,100,NAVY,.06,None,'M')
    for z in(-6,24,-36): # doors
        m.box(-.02,.5,z,.4,5.0,3.4,'#5d7f9e',.12,None,'M'); m.box(-.12,.35,z,.3,5.3,3.9,'#b9c4c8',.1,None,'M'); m.box(-.2,.75,z,.35,4.5,2.9,'#4f7391',.2,None,'M'); [m.box(-.45,1.2+k*1.7,z+1.0,.25,.25,.9,ST,.04,None,'M') for k in range(3)]; m.lathe([(.3,0),(.55,0),(.55,.12),(.3,.12)],ST,10,(-.38,3.9,z),'x','M',T=np.diag([-1,1,-1.]))
    for z in(1.5,33): m.box(-.25,1.6,z,.6,2.4,2.0,'#c2352d',.1,None,'M'); m.box(-.58,2.0,z,.1,1.6,1.3,WHITE,.03)
    for z in(-14,-29,18): m.box(-.1,2.2,z,.4,2.4,3.4,ST,.06,None,'M'); [m.box(-.34,2.4+k*.44,z,.12,.2,3.0,IRON,.02,None,'M') for k in range(5)]
    tubes(m,[[(-.4,4.9,-48),(-.4,4.9,-24)],[(-.4,4.9,-20),(-.4,4.9,8)],[(-.4,4.9,12),(-.4,4.9,36)],[(-.7,4.3,-48),(-.7,4.3,-24)]],.16,ST); [m.box(-.35,5.05,z,.7,.35,1.3,'#ffe9b0',.05,None,'G') for z in(-42,-10,28)]
# --- hold ----------------------------------------------------------------------------------------------------------------------
@reg('SoftCsHold',dist=8,k=.55,ground=False)
def _(m): # floor -17, x +-110, z +-44, ceiling -2
    X=np.linspace(-110,110,19); Z=np.linspace(-44,44,9); grid(m,np.array([[(x,-17,z) for z in Z] for x in X]),lambda i,j,p:H(HOLD)*(.86+.2*hsh(i,j)),'M',np.array([0,1.,0]))
    # folded walls
    def fold(L,y0,y1):
        o=[]; 
        for k in range(int(L/6.1)+1): x=-L/2+k*6.111; o+=[(x,0),(x+2.1,0),(x+3.05,1.1),(x+5.15,1.1)]
        o=[(min(x,L/2),d) for x,d in o if x<=L/2+6]; return o
    for s in(-1,1):
        o=fold(220,0,0); G=np.array([[(x,y,s*(43.9-d)) for x,d in o] for y in(-17,-12.5,-7,-2)]); grid(m,G,lambda i,j,p:H('#a9765f')*(.88+.10*(j%4==2)+.08*hsh(j//4,i,s)-.1*(i==0)),'M',np.array([0,0,-s]),N=np.repeat(np.array([[(0,0,-s) if o[min(j,len(o)-1)][1]==o[min(j+1,len(o)-1)][1] else (0,0,-s) for j in range(len(o))]],float),4,0))
        o=fold(88,0,0); G=np.array([[(s*(109.9-d),y,z) for z,d in o] for y in(-17,-12.5,-7,-2)]); grid(m,G,lambda i,j,p:H('#a9765f')*(.88+.10*(j%4==2)+.08*hsh(j//4,i,s)-.1*(i==0)),'M',np.array([-s,0,0]),N=np.repeat(np.array([[(-s,0,0)]*len(o)],float),4,0))
        m.box(0,-8.4,s*42.4,219,.5,1.0,'#7d5342',.06,None,'M'); m.box(0,-17,s*42.7,219,1.5,1.2,'#6f4a3c',.1,None,'M'); tubes(m,[[(-108,-4.0,s*42.2),(108,-4.0,s*42.2)],[(-108,-4.9,s*42.2),(108,-4.9,s*42.2)]],.28,'#9aa5ad',6); tubes(m,[[(-108,-5.9,s*42.4),(108,-5.9,s*42.4)]],.2,'#b5402f',6)
        [m.box(x,-4.8,s*41.0,2.6,.5,1.2,IRON,.08,None,'M') for x in(-90,-54,-30,30,54,90)]; [m.box(x,-5.0,s*41.0,2.3,.25,.9,'#ffdf9c',.04,None,'G') for x in(-90,-54,-30,30,54,90)]
    # deck above: underside, girders
    for x0,x1,z0,z1 in((-110,-96.5,-44,44),(96.5,110,-44,44),(-11.5,11.5,-44,44),(-96.5,-11.5,-44,-26.5),(-96.5,-11.5,26.5,44),(11.5,96.5,-44,-26.5),(11.5,96.5,26.5,44)): grid(m,np.array([[(x,-2.05,z) for z in np.linspace(z0,z1,max(2,int((z1-z0)/14)+1))] for x in np.linspace(x0,x1,max(2,int((x1-x0)/14)+1))]),lambda i,j,p:H('#8f9a98')*(.8+.1*hsh(i,j,p[0][0])),'M',np.array([0,-1.,0]))
    for x in(-104,-90,-76,-62,-48,-34,-20,20,34,48,62,76,90,104): [m.box(x,-3.3,s*35.2,.6,1.3,17,'#7c8886',.05,None,'M') for s in(-1,1)]
    [m.box(x,-3.3,0,.6,1.3,52,'#7c8886',.05,None,'M') for x in(-104,104,-7,7)]
@reg('CsBulkhead',dist=6,ground=False)
def _(m): # middle wall x 0, doorways z 16..28 both sides, 10 high
    C_='#a9765f'
    for z0,z1 in((-44,-28),(-16,16),(28,44)):
        n=max(2,round((z1-z0)/4)); w=(z1-z0)/n
        for i in range(n): m.box(0,-17,z0+w*(i+.5),1.7,14.95,w-.06,sh(C_,.9+.12*hsh(i,z0)),.05,None,'M'); [m.box(s*1.0,-17,z0+w*(i+.5),.5,14.9,.45,'#8a5c4a',.05,None,'M') for s in(-1,1)]
    for s in(-1,1):
        m.box(0,-7,s*22,1.7,4.95,12,sh(C_,.95),.05,None,'M'); [m.box(0,-17,s*(22+q*6.0),2.6,10.4,.7,YEL,.08,None,'M') for q in(-1,1)]; m.box(0,-7.1,s*22,2.6,.7,12.6,YEL,.08,None,'M'); [m.box(e*1.32,-17+k*2.1,s*(22+q*6.0),.1,1.0,.72,DK,.01) for e in(-1,1) for q in(-1,1) for k in range(5)]
        for e in(-1,1): m.box(e*1.0,-9.5,s*8,.5,.9,13,'#7d5342',.05,None,'M'); m.box(e*1.2,-6.4,s*22,.6,.4,1.8,'#ff5a3c',.05,None,'G')
@reg('CsCoaming',ground=False)
def _(m): # edge round both hatches with gaps for stairs and ladders
    R='#c9502f'
    def run(x0,z0,x1,z1):
        L=max(abs(x1-x0),abs(z1-z0)); ax=abs(x1-x0)>abs(z1-z0); cx,cz=(x0+x1)/2,(z0+z1)/2; m.box(cx,-2.1,cz,L if ax else .9,3.3,.9 if ax else L,R,.08,None,'M'); m.box(cx,1.15,cz,L+.1 if ax else 1.5,.22,1.5 if ax else L+.1,YEL,.05,None,'M')
        for i in range(max(1,int(L//7))): t=(i+.5)/max(1,int(L//7)); p=(x0+(x1-x0)*t,z0+(z1-z0)*t); o=(0,1) if ax else (1,0); [m.box(p[0]+o[0]*.62*q,.0,p[1]+o[1]*.62*q,.3 if ax else .45,1.1,.45 if ax else .3,sh(R,.8),.03,None,'M') for q in(-1,1)]
    for s in(-1,1): # west hatch s=-1
        for z in(-26.4,26.4): run(s*96.4,z,s*11.6,z)
        g=s*21; E=[(-26,-0)]
        for x,gaps in((s*96.4,[(s*21-4.6,s*21+4.6)]),(s*11.6,[(-s*21-4.6,-s*21+4.6),(s*6-1.6,s*6+1.6)])):
            c=[-26.0]+[v for a in sorted(gaps) for v in a]+[26.0]; [run(x,a,x,b) for a,b in zip(c[::2],c[1::2]) if b-a>.4]; [m.box(x,-2.1,(a+b)/2,.9,2.03,b-a,R,.05,None,'M') for a,b in gaps]
@reg('CsPanels',dist=4)
def _(m): # hatch cover panels in a rack, 13 long along x, 2.8 deep, 3.7 high
    for i in range(3): m.box(.15*(-1)**i,.45+i*1.05,0,12.9,.8,2.5,('#c9502f','#b5472a','#c9502f')[i],.1,None,'M'); [m.box(x,.4+i*1.05,0,.35,.9,2.62,sh('#c9502f',.72),.05,None,'M') for x in(-5,-2.5,0,2.5,5)]
    [m.box(x,0,0,.6,.5,2.8,IRON,.06,None,'M') for x in(-4.6,4.6)]; [m.box(x,0,s*1.42,.45,3.9,.3,YEL,.05,None,'M') for x in(-6.0,6.0) for s in(-1,1)]
# --- superstructure --------------------------------------------------------------------------------------------------------------
def win(m,x,y,z,w,h,n,frame='#c3ccd0'):
    """window on a wall; n = outwards 'x+','x-','z+','z-'"""
    s=1 if n[1]=='+' else -1
    if n[0]=='x': m.box(x+s*.03,y-.18,z,.24,h+.36,w+.36,frame,.06,None,'M'); m.box(x+s*.12,y,z,.16,h,w,'#26384a',.04,None,'V')
    else: m.box(x,y-.18,z+s*.03,w+.36,h+.36,.24,frame,.06,None,'M'); m.box(x,y,z+s*.12,w,h,.16,'#26384a',.04,None,'V')
@reg('CsBridge',dist=8,k=.55)
def _(m): # y 0 = roof of the second floor. 30 x 42 at the foot
    W=WHITE
    m.box(0,0,0,30,.7,44,'#c5ced2',.12,None,'M'); m.box(-1,.7,0,25,8.3,37,W,.35,None,'M'); m.box(-1,.7,0,25.2,1.0,37.2,NAVY,.1,None,'M')
    for s in(-1,1):
        for x in(-10,-5,0,5,9): win(m,x-1,4.2,s*18.5,2.4,2.6,'z+' if s>0 else 'z-')
        for z in(-15,-10,-5,0,5,10,15): win(m,-1+s*12.5,4.2,z,2.4,2.6,'x+' if s>0 else 'x-')
    rail(m,(14.6,-21.6),(14.6,21.6),y=.7,top=WHITE); [rail(m,(-14.6,s*21.6),(14.6,s*21.6),y=.7,top=WHITE) for s in(-1,1)]
    # bridge deck with wings
    m.box(1,9,0,28,.8,40,'#c5ced2',.12,None,'M'); [m.box(4,9,s*31,14,.8,24,'#c5ced2',.12,None,'M') for s in(-1,1)]; [m.bar((4+q*5,9,s*40),(4+q*5,2.0,s*19),.9,W,'M') for s in(-1,1) for q in(-1,1)]
    m.box(2,9.8,0,20,3.0,35,W,.25,None,'M'); m.box(1.2,16.6,0,23,1.0,38,W,.2,None,'M'); m.box(1.2,17.5,0,21.5,.35,36.5,'#8b979c',.08,None,'M')
    # slanted windows round the wheelhouse
    lo=[(-8,-17.4),(12,-17.4),(12,17.4),(-8,17.4)]; hi=[(-8,-18.4),(13.4,-18.4),(13.4,18.4),(-8,18.4)]
    for i in range(4):
        a0,b0,a1,b1=[np.array(v,float) for v in(lo[i],lo[(i+1)%4],hi[i],hi[(i+1)%4])]; L=np.linalg.norm(b0-a0); n=max(3,round(L/4.2)); P=np.array([[(*(a+(b-a)*t)[:1],y,(a+(b-a)*t)[1]) for t in np.linspace(0,1,n+1)] for a,b,y in((a0,b0,12.8),(a1,b1,16.7))]); o=np.array([(a0+b0)[0]/2-2,0,(a0+b0)[1]/2]); grid(m,P,lambda i_,j,p:H('#2b4055')*(.85+.3*hsh(j,i)),'V',o)
        for t in np.linspace(0,1,n+1): p,q=a0+(b0-a0)*t,a1+(b1-a1)*t; m.bar((p[0],12.7,p[1]),(q[0],16.8,q[1]),.45,W,'M')
    for s in(-1,1): m.box(4,9.8,s*42.6,14,3.2,.35,W,.08,None,'M'); m.box(-2.9,9.8,s*31,.35,3.2,24,W,.08,None,'M'); m.box(10.9,9.8,s*31,.35,3.2,24,W,.08,None,'M'); m.box(4,13,s*42.6,14.2,.25,.6,YEL,.05,None,'M'); m.box(8.4,9.8,s*39.6,2.2,3.6,3.0,'#4a5a66',.15,None,'M'); m.box(4,8.7,s*42.9,2.6,.3,.5,'#ff5a4a' if s<0 else '#4dff9a',.05,None,'G')
    # mast, radars, domes
    for s in(-1,1): m.bar((-3,17.8,s*3.2),(0,31,s*.8),.7,W,'M'); 
    m.bar((4,17.8,0),(0.6,31,0),.7,W,'M'); m.box(.4,24,0,5,.35,6.5,'#c5ced2',.06,None,'M'); m.box(.4,30.6,0,3,.35,3,'#c5ced2',.06,None,'M'); m.cyl(.4,30.9,0,.2,7,W,6,zone='M'); [m.tube([(.4,35.5,-3),(.4,35.5,3)],.09,W,4,'M')]
    m.box(2,25.3,0,.7,1.0,8.2,W,.15,None,'M'); m.cyl(2,24.3,0,.5,1.1,ST,8,zone='M'); m.box(.6,32.0,0,.6,.8,5.4,W,.12,None,'M',) ; V,F=ico(2)
    for x,z,r in((-6,13,1.9),(-6,-13,1.9),(8,14,1.2)): m.cyl(x,17.8,z,.6,1.6,W,8,zone='M'); m.add(V*r+[x,19.3+r*.6,z],V,F,'#f4f6f6','M')
    rail(m,(-9.6,-17.6),(-9.6,17.6),2.8,y=17.8,top=WHITE); [m.box(12.6,17.9,z,1.2,1.2,1.6,'#fff1c4',.15,None,'G') for z in(-14,14)]
@reg('CsFunnel',dist=8,k=.55)
def _(m): # 0 = stern deck; passage 13 wide along x below, casing 13 x 27, funnel above
    for s in(-1,1):
        m.box(0,0,s*10.4,12.8,13,7.4,WHITE,.2,None,'M'); m.box(0,0,s*10.4,13.0,1.0,7.6,NAVY,.08,None,'M')
        m.box(-6.45,2.6,s*10.4,.35,6.6,4.8,IRON,.08,None,'M'); [m.box(-6.66,3.0+k*.62,s*10.4,.25,.3,4.4,ST,.04,None,'M') for k in range(10)]
        m.box(0,.6,s*14.15,3.2,6.6,.3,'#4f7391',.12,None,'M'); m.box(1.0,3.6,s*14.35,.8,.25,.2,ST,.04,None,'M'); m.box(3.9,3,s*14.2,1.8,2.6,.5,'#c2352d',.08,None,'M'); m.box(6.5,2,s*10.6,.25,7,2.2,'#dfe5e6',.05,None,'M')
        tubes(m,[[(-3.6,0,s*14.4),(-3.6,12.6,s*14.4)],[(-4.4,0,s*14.4),(-4.4,12.6,s*14.4)]],.24,('#b5402f','#9aa5ad')[s>0])
        for x in(-5.9,5.9): m.box(x,12.0,s*5.9,.8,1.0,1.8,'#c5ced2',.1,None,'M')
    m.box(0,12.4,0,13.6,1.6,29.6,'#d3dadc',.12,None,'M'); m.box(0,12.1,0,3.0,.35,1.6,IRON,.05,None,'M'); m.box(0,11.9,0,2.6,.25,1.2,'#ffe6b0',.04,None,'G')
    rail(m,(-6.5,-14.4),(-6.5,14.4),y=14,top=WHITE); [rail(m,(-6.5,s*14.4),(6.5,s*14.4),y=14,top=WHITE) for s in(-1,1)]
    m.box(0,14,0,12,10,18,WHITE,.4,None,'M'); [m.box(-6.05,16,z,.3,6,5,IRON,.06,None,'M') for z in(-5,5)]; [m.box(-6.24,16.3+k*.62,z,.2,.3,4.6,ST,.03,None,'M') for z in(-5,5) for k in range(9)]; [m.box(-3+i*3,16.5,s*9.05,1.7,4.6,.25,'#cdd5d7',.06,None,'M') for i in range(3) for s in(-1,1)]
    def ring(y,k,c0,c1,yy): pass
    def o(y,a,b,sh_): t=np.linspace(0,2*np.pi,25); c=np.sign(np.cos(t))*abs(np.cos(t))**.55; q=np.sign(np.sin(t))*abs(np.sin(t))**.55; return np.stack([c*a+sh_,0*t+y,q*b],1)
    L=[(24,4.9,7.6,0),(31,4.6,7.2,-.5),(37,4.4,6.9,-.9),(39,4.3,6.8,-1.1),(42.5,4.2,6.6,-1.4)]
    for i,c in((0,NAVY),(1,WHITE),(2,NAVY),(3,DK)): grid(m,np.array([o(*L[i]),o(*L[i+1])]),lambda a,b,p,c=c:H(c)*(.96+.05*hsh(b)),'M',None,N=np.array([o(*L[i])-[L[i][3],L[i][0],0]]*2)*[1,0,1])
    e=o(*L[4]); m.add(np.r_[e,[(-1.4,42.0,0)]],np.repeat([[0,1.,0]],26,0),[(j,(j+1)%25,25) for j in range(24)],'#22272d','M'); [m.lathe([(.95,0),(1.15,4.4),(1.0,4.4),(.8,3)],'#3a4148',10,(-1.4+x,41.2,z),zone='M') for x,z in((-1.4,-3),(1.4,-3),(-1.4,1),(1.4,1),(0,4.2))]
    for s in(-1,1): # star
        P=[]; 
        for i in range(10): r=2.0 if i%2==0 else .82; a=math.pi/2+i*math.pi/5; P.append((r*math.cos(a)*.95,r*math.sin(a)))
        m.ext(P,.3,YEL,b=.03,at=(-.7,34.0,s*7.12),zone='M')
@reg('CsWallPanel',dist=5)
def _(m): # wall inside the crew house, 13 long, 11 high, wood below
    m.box(0,0,0,13,11,.6,'#e6e2d6',.06,None,'L'); [m.box(0,0,s*.36,13,3.6,.2,'#a5774c',.04,None,'W') for s in(-1,1)]; [m.box(0,3.5,s*.42,13,.3,.34,'#7d5634',.05,None,'W') for s in(-1,1)]; [m.box(0,10.3,s*.4,13,.6,.3,'#cfcabb',.05,None,'L') for s in(-1,1)]; [m.box(e*6.45,0,0,.35,11,1.0,'#7d5634',.06,None,'W') for e in(-1,1)]
    for s in(-1,1): m.box(-3.2,5.0,s*.52,2.6,2.0,.12,'#4f7ea6',.03); m.box(-3.2,4.8,s*.37,3.0,2.4,.12,'#7d5634',.04,None,'W'); m.box(3.0,4.8,s*.4,1.6,2.4,.1,'#f1ead2',.02,None,'F')
# --- cranes: pedestal, boom to +x, 58 long -------------------------------------------------------------------------------------
@reg('CsCrane',dist=7,k=.5)
def _(m):
    Y=YEL; m.lathe([(0,0),(4.2,0),(4.2,.7),(3.3,1.4),(3.0,3),(3.0,18.6),(3.6,20),(3.6,21),(0,21)],WHITE,20,zone='M'); m.lathe([(3.03,.9),(3.36,.9),(3.36,2.6),(3.03,2.6)],NAVY,20,zone='M'); [m.box(3.05*math.cos(a),4,3.05*math.sin(a),.3,1,.3,ST,.03,Ry(-math.degrees(a)),'M') for a in(0,)]; m.box(0,1.3,3.0,2.4,5.6,.5,'#4f7391',.12,None,'M'); m.lathe([(0,21),(3.9,21),(3.9,21.8),(0,21.8)],IRON,20,zone='M')
    for i in range(16): m.box(-2.95,3+i*1.05,0,.5,.16,1.5,ST,.03,None,'M')
    m.box(-2.2,21.8,0,8.6,7.4,7.0,Y,.4,None,'M'); m.box(-2.2,21.8,0,8.8,.7,7.2,IRON,.08,None,'M'); [m.box(-6.55,23.5+k*.7,0,.2,.35,4.8,IRON,.03,None,'M') for k in range(6)]; m.box(3.8,22.2,4.4,4.2,5.0,3.2,WHITE,.2,None,'M'); win(m,5.9,23.6,4.4,2.6,3,'x+'); win(m,3.9,23.6,6.0,3.2,3,'z+'); m.box(-1,29.2,0,2.6,6.4,4.6,Y,.3,None,'M'); m.cyl(-1,35.2,-1.6,.8,3.2,IRON,10,'z','M')
    a,b=np.array([2.4,24.6,0]),np.array([58.,36.5,0]); d=(b-a)/np.linalg.norm(b-a); up=np.array([-d[1],d[0],0]); n=10; W=lambda t:1.9*(1-.62*t); HH=lambda t:1.5+1.6*math.sin(math.pi*min(1,t*1.05))**.8*(1-.3*t); P=lambda t,z,h:tuple(a+(b-a)*t+up*h*HH(t)+np.array([0,0,z*W(t)]))
    for z in(-1,1):
        for h in(0,1): [m.bar(P(i/n*1.0,z,h),P((i+1)/n,z,h),.5,Y,'M') for i in range(n)]
        for i in range(n): m.bar(P(i/n,z,i%2),P((i+1)/n,z,1-i%2),.26,Y,'M')
    for i in range(n+1): m.bar(P(i/n,-1,0),P(i/n,1,0),.26,Y,'M'); m.bar(P(i/n,-1,1),P(i/n,1,1),.26,Y,'M')
    m.cyl(57.6,35.7,-1.0,1.2,2.0,IRON,12,'z','M'); tubes(m,[[(-1,36.6,q),(57.8,38.6,q*.5)] for q in(-.9,.9)],.1,DK,4); tubes(m,[[(58.4,35.6,q),(58.4,25.4,q)] for q in(-.5,.5)],.09,DK,4); m.box(58.4,22.8,0,1.5,2.8,2.4,'#d9502e',.25,None,'M'); m.tube([(58.4,22.9,0),(58.4,21.6,0),(59.3,20.8,0),(59.0,19.8,0),(58.0,19.7,0),(57.5,20.5,0)],.3,DK,6,'M')
# --- deck gear --------------------------------------------------------------------------------------------------------------------
@reg('CsRail',dist=2.5,k=.4)
def _(m): rail(m,(-6,0),(6,0),3.2,WHITE,4.)
@reg('CsRailRing',dist=2.5,k=.4)
def _(m):
    rail(m,(-6,0),(6,0),3.2,WHITE,4.); m.lathe([(.95,-.25),(1.45,-.25),(1.6,0),(1.45,.25),(.95,.25),(.8,0)],'#e2552d',14,(0,1.9,-.42),'z','F'); [m.box(1.2*math.cos(q),1.55+1.2*math.sin(q),-.42,.5,.7,.62,WHITE,.05,Rz(math.degrees(q)),'F') for q in np.arange(4)*math.pi/2+.78]
@reg('CsBollard',dist=3)
def _(m):
    m.box(0,0,0,6.4,.4,2.8,IRON,.1,None,'M'); [m.lathe([(0,0),(.85,0),(.72,.6),(.72,2.0),(1.1,2.3),(1.1,2.6),(0,2.8)],'#363d46',14,(s*1.8,.35,0),zone='M') for s in(-1,1)]
    for i in range(5): m.lathe([(.74,0),(1.0,.05),(1.0,.27),(.74,.3)],('#d8c79a','#c9b685')[i%2],12,(-1.8,.9+i*.3,0),zone='F'); m.lathe([(.74,0),(1.0,.05),(1.0,.27),(.74,.3)],('#c9b685','#d8c79a')[i%2],12,(1.8,.9+i*.3,0),zone='F')
    m.tube([(-1.8,1.2,.95),(0,1.3,.3),(1.8,1.2,-.95)],.15,'#d8c79a',5,'F')
@reg('CsChock',dist=3)
def _(m): # fairlead in the rail
    m.box(0,0,0,5.6,.5,1.4,IRON,.1,None,'M'); [m.lathe([(0,0),(.7,0),(.5,.5),(.5,2.0),(.75,2.3),(0,2.4)],'#59636e',12,(s*1.9,.4,0),zone='M') for s in(-1,1)]; m.box(0,2.75,0,5.2,.4,1.2,IRON,.12,None,'M'); [m.lathe([(0,0),(.45,0),(.45,1.6),(0,1.6)],'#8d99a5',10,(s*.65,.6,0),zone='M') for s in(-1,1)]
@reg('CsWindlass',dist=5)
def _(m): # chain runs to +x into the pipe, 9.4 wide
    G_='#3f7f6c'; m.box(0,0,0,8.4,.7,9.6,IRON,.12,None,'M'); [m.box(q,.7,z,2.0,3.2,.8,G_,.15,None,'M') for z in(-4.2,-.6,4.2) for q in(-.2,)]; m.cyl(0,3.5,-4.9,.45,9.8,ST,10,'z','M'); m.lathe([(0,-1.5),(2.3,-1.5),(2.3,-1.1),(1.5,-.8),(1.5,.8),(2.3,1.1),(2.3,1.5),(0,1.5)],'#59636e',16,(0,3.5,-2.4),'z','M'); m.lathe([(0,-1.9),(2.6,-1.9),(2.6,-1.6),(1.3,-1.6),(1.3,1.6),(2.6,1.6),(2.6,1.9),(0,1.9)],G_,18,(0,3.5,1.9),'z','M'); [m.lathe([(1.3,0),(1.62,.05),(1.62,.36),(1.3,.4)],('#d8c79a','#c4b181')[i%2],14,(0,3.5,.4+i*.42),'z','F') for i in range(7)]
    m.lathe([(0,0),(.9,0),(.6,.5),(.6,1.1),(1.0,1.6),(0,1.6)],ST,12,(0,3.5,5.0),'z','M'); m.box(-3.2,.7,-2.4,2.2,2.2,3.0,'#4f7391',.2,None,'M'); m.box(-3.2,.7,2.4,1.0,3.6,1.0,'#4f7391',.15,None,'M'); m.lathe([(.5,0),(.7,.06),(.5,.12)],'#c2352d',12,(-3.2,4.1,2.95),'z','M')
    for i in range(14): # chain
        t=i/13; x=1.6+t*8.6; y=3.6*(1-t)**1.6+.45+1.2*0; m.box(x,y+(1.2 if t<.05 else .25)*1.0,-2.4,.95,.26 if i%2 else .75,.75 if i%2 else .26,DK,.1,Rz(-34*(1-t)),'M')
    m.lathe([(1.1,-.2),(1.9,-.2),(1.9,.5),(1.5,.8),(1.1,.4)],IRON,14,(11.4,0,-2.4),zone='M'); m.lathe([(1.15,.1),(0,.1)],'#12171d',14,(11.4,0,-2.4),zone='M'); m.box(7.0,0,-2.4,1.6,1.3,2.2,IRON,.12,None,'M')
@reg('CsMast',dist=5)
def _(m): # 32 high
    m.lathe([(0,0),(1.9,0),(1.9,.5),(1.25,1.0),(1.1,14),(.7,31),(0,31.4)],WHITE,14,zone='M'); m.lathe([(1.13,8),(1.3,8),(1.24,10),(1.07,10)],NAVY,14,zone='M'); 
    for y,w in((16,6.4),(24,5)): m.box(0,y,0,3.2,.35,w,'#c5ced2',.06,None,'M'); [m.bar((0,y-2.4,0),(0,y,s*w*.42),.3,WHITE,'M') for s in(-1,1)]; rail(m,(-1.5,-w/2+.2),(-1.5,w/2-.2),2.6,y=y+.35,top=WHITE,step=3); [m.box(1.3,y-.6,s*w*.32,.9,1.0,1.3,'#fff1c4',.12,None,'G') for s in(-1,1)]
    m.cyl(0,31,0,.45,1.0,'#fff4d0',8,zone='G'); m.box(0,28,0,.5,.5,6.4,WHITE,.08,None,'M'); [m.tube([(-1.25,y,-.55),(-1.25,y,.55)],.08,ST,4,'M') for y in range(2,24)]; tubes(m,[[(-1.25,1.6,s*.55),(-1.1,23.6,s*.55)] for s in(-1,1)],.1,ST,4); m.lathe([(.2,0),(.9,1.4),(1.0,1.5),(.8,1.5)],'#d8a63c',12,(1.2,19,0),'x','M')
@reg('CsLifeboat',dist=6)
def _(m): # closed boat 15 long along x in its frame
    X=np.linspace(-7.5,7.5,13); O='#e2622d'; R_=[];T_=[]
    for x in X: t=abs(x/7.5); w=2.9*(1-t**3.2)+.15; b=2.6+1.0*t**3; R_.append([(x,b+(5.0-b)*abs(u)**1.5,u*w) for u in np.linspace(-1,1,9)]); h=5.0+2.7*(1-t**4)*(1 if x>-6.5 else .8); T_.append([(x,5.0+(h-5.0)*(1-abs(u)**3.2),u*w*(1-.10*(1-abs(u)))) for u in np.linspace(1,-1,9)])
    grid(m,np.array(R_),lambda i,j,p:H(O)*(.95+.05*hsh(i,j)),'M',None,N=np.array(R_)*[.25,1,1]-[0,5.2,0]); grid(m,np.array(T_),lambda i,j,p:H('#e9763c'),'M',None,N=(np.array(T_)-[0,4,0])*[.2,1,.8]); [m.tube([(x,5.0,s*(2.9*(1-abs(x/7.5)**3.2)+.25)) for x in X],.2,WHITE,5,'M',False) for s in(-1,1)]
    m.box(-4.4,7.2,0,2.6,1.7,2.6,O,.35,None,'M'); m.box(-3.05,7.7,0,.12,.8,2.0,'#26384a',.03,None,'V'); [m.box(x,6.0,s*2.72,1.0,.8,.3,'#26384a',.08,None,'V') for x in(-1.4,1,3.4) for s in(-1,1)]; m.box(1,7.6,0,1.6,.3,1.6,'#c9502f',.08,None,'M')
    for x in(-4.6,4.6): m.box(x,0,0,1.1,.5,6.6,IRON,.08,None,'M'); [m.bar((x,.3,s*2.9),(x,3.6,s*2.3),.6,WHITE,'M') for s in(-1,1)]; m.box(x,1.9,0,.9,.8,4.6,WHITE,.08,None,'M'); m.tube([(x,.3,-3.2),(x,8.6,-3.4),(x,10.0,-2.4),(x,10.2,.6)],.36,WHITE,7,'M'); m.tube([(x,10.0,.4),(x,7.3,.4)],.08,DK,4,'M'); m.box(x,9.6,.4,.6,.8,.6,YEL,.08,None,'M')
@reg('CsVent',dist=3)
def _(m): m.lathe([(0,0),(1.5,0),(1.5,.4),(1.0,.6),(1.0,3.0),(1.1,3.2)],WHITE,14,zone='M'); m.lathe([(1.0,3.2),(2.0,3.3),(2.05,3.8),(1.4,4.6),(0,4.8)],['#55606a',WHITE,WHITE,WHITE],14,zone='M'); m.lathe([(1.02,.9),(1.08,.9),(1.08,1.5),(1.02,1.5)],NAVY,14,zone='M')
@reg('CsHoseBox',dist=3)
def _(m): m.box(0,0,0,2.8,4.4,1.6,'#c2352d',.14,None,'M'); m.box(0,.5,.82,2.3,3.4,.1,'#d9443a',.04,None,'M'); m.box(0,2.6,.9,1.4,1.0,.06,WHITE,.02); m.box(1.0,1.8,.92,.25,.7,.15,ST,.04,None,'M')
@reg('CsLocker',dist=4)
def _(m): # deck locker, 6.4 x 6.8 x 2.4, doors both sides
    m.box(0,.3,0,6.4,6.3,2.4,'#5f7f95',.14,None,'M'); m.box(0,6.5,0,6.8,.3,2.8,WHITE,.08,None,'M'); [m.box(x,0,0,.6,.4,2.2,IRON,.05,None,'M') for x in(-2.4,2.4)]
    for s in(-1,1):
        for q in(-1,1): m.box(q*1.55,.7,s*1.22,2.8,5.5,.12,'#6d8fa6',.05,None,'M'); m.box(q*.45,3.2,s*1.32,.2,1.0,.14,ST,.04,None,'M'); [m.box(q*1.7,4.9+k*.36,s*1.3,1.6,.16,.08,IRON,.02,None,'M') for k in range(3)]
@reg('CsLashBox',dist=3)
def _(m): # bin with lashing rods, 7 x 2.6
    m.box(0,.25,0,7,1.9,2.6,YEL,.1,None,'M'); m.box(0,2.1,0,6.5,.1,2.1,DK,.02); [m.box(s*2.6,0,0,.5,.3,2.6,IRON,.04,None,'M') for s in(-1,1)]; [m.bar((-3.4+.3*i,2.3+.16*(i%3),-.8+.28*i),(3.6-.2*i,2.5+.2*(i%2),-.6+.22*i),.16,('#8d99a5','#9b6a45')[i%2],'M') for i in range(7)]; [m.box(-3+i*1.0,.3,1.32,.16,1.8,.1,sh(YEL,.75),.02,None,'M') for i in range(7)]
@reg('CsShield',dist=3)
def _(m): # steel plate on the catwalk, 6.4 long, 3.6 high
    m.box(0,0,0,6.4,3.6,.3,'#5f7f95',.08,None,'M'); m.box(0,3.5,0,6.7,.3,.6,YEL,.05,None,'M'); [m.box(x,0,-.35,.3,3.4,.5,'#4a657a',.05,None,'M') for x in(-2.8,0,2.8)]; [m.bar((x,.1,-1.5),(x,2.4,-.3),.2,'#4a657a','M') for x in(-2.8,2.8)]
@reg('CsPropeller',dist=6)
def _(m): # spare propeller, 13 high, in its cradle, axis along x
    B='#c08a3f'; c=np.array([0,7.2,0]); m.lathe([(0,-2.0),(1.3,-2.0),(1.8,-1.2),(1.9,.8),(1.3,2.2),(0,2.6)],B,16,c,'x','M')
    for k in range(4):
        a=math.pi/4+k*math.pi/2; rad=np.array([0,math.sin(a),math.cos(a)]); tan=np.array([0,math.cos(a),-math.sin(a)]); G_=[]
        for i,t in enumerate(np.linspace(0,1,8)):
            r=1.5+5.0*t; w=(1.5+2.9*math.sin(math.pi*min(1,t*.82+.10)))*(1 if t<.98 else .35); pit=math.radians(62-34*t); G_.append([c+rad*(r+(1-abs(u)**2)*.25)+(tan*math.cos(pit)+np.array([1,0,0])*math.sin(pit))*u*w for u in np.linspace(-1,1,6)])
        G_=np.array(G_); n=np.cross(rad,tan*math.cos(math.radians(45))+np.array([1,0,0])*math.sin(math.radians(45))); col=lambda i,j,p:H(B)*(.92+.2*(j in(0,4))+.06*hsh(i,j)); grid(m,G_+n*.16,col,'M',n); grid(m,G_-n*.16,col,'M',-n)
        e=np.concatenate([G_[:,0],G_[-1,1:],G_[::-1,-1][1:]]); m.tube([tuple(p) for p in e],.17,sh(B,1.12),5,'M',False)
    for x in(-1.4,1.4): [m.bar((x,.3,s*6.4),(x,6.0,s*1.6),.9,'#8d6540','W') for s in(-1,1)]; m.box(x,0,0,1.0,.9,14.4,'#7d5838',.08,None,'W')
    [m.box(0,.9,z,4.6,.7,1.0,'#9b7046',.08,None,'W') for z in(-5.6,0,5.6)]; tubes(m,[[(s*1.9,.3,q*6.9),(0,9.0,q*1.2)] for s in(-1,1) for q in(-1,1)],.1,'#d9502e',4)
@reg('CsYacht',dist=6)
def _(m): # motor yacht on a cradle, 25 long along x
    X=np.array([-12,-11.6,-8,-3,2,6,9,11,12.4]); W=np.array([3.0,3.3,3.7,3.8,3.6,2.9,1.9,.9,.05]); SH=np.array([7.0,7.0,7.0,7.1,7.4,7.8,8.2,8.5,8.7]); K_=np.array([3.1,3.0,2.6,2.4,2.4,2.7,3.5,4.9,8.4]); C=WHITE
    for s in(-1,1): G_=np.array([[(x-(1-v)*.0,k+(h-k)*v,s*w*(v**.55 if v<.35 else .56+.44*((v-.35)/.65)**.7)) for v in(0,.12,.35,.62,.8,1)] for x,w,h,k in zip(X,W,SH,K_)]); grid(m,G_,lambda i,j,p:H('#b5402f') if j<2 else H(NAVY) if j==3 else H(C)*.98,'M',np.array([0,-.2,s])); m.tube([(x,h+.05,s*w) for x,w,h in zip(X,W,SH)],.16,'#c9ccd0',5,'M',False)
    G_=np.array([[(x,h-.35,u*w) for u in(-1,-.5,0,.5,1)] for x,w,h in zip(X,W,SH)]); grid(m,G_,lambda i,j,p:H('#c79a66')*(.92+.1*hsh(i,j)),'W',np.array([0,1.,0])); p=np.array([[(-12,k+(h-k)*v,u*3.0*(1 if v>.3 else .5)) for u in(-1,0,1)] for v,k,h in((0,3.1,7),(.35,3.1,7),(1,3.1,7))]); grid(m,p,lambda i,j,q:H(C)*.95,'M',np.array([-1.,0,0]))
    m.ext([(-6.4,6.8),(4.6,6.8),(1.6,10.4),(-6.4,10.4)],5.4,C,b=.2,zone='M'); m.ext([(-5.6,8.0),(3.2,8.0),(1.6,9.9),(-5.6,9.9)],5.5,'#1f3142',b=.05,zone='V'); m.box(-2.9,10.3,0,8.4,.5,6.0,C,.2,None,'M'); m.ext([(-4.2,10.8),(.6,10.8),(-.2,12.0),(-4.2,12.0)],3.6,'#1f3142',b=.05,zone='V'); m.bar((-5.2,10.8,0),(-6.0,14.2,0),.3,C,'M'); m.box(-5.7,13.4,0,.5,.4,3.2,C,.08,None,'M')
    rail(m,(6,-2.6),(11,-.7),1.7,y=7.7,top=WHITE,step=2); rail(m,(6,2.6),(11,.7),1.7,y=7.7,top=WHITE,step=2); [m.lathe([(0,-.1),(.75,-.1),(.75,.1),(0,.1)],B_,10,(-10.6,2.3,z),'x','M') for z in(-1.6,1.6) for B_ in('#c08a3f',)]
    for x in(-8.5,0,7): m.box(x,0,0,1.0,.8,8.4,'#7d5838',.08,None,'W'); [m.bar((x,.5,s*3.8),(x,4.6,s*3.3),.7,'#8d6540','W') for s in(-1,1)]; m.box(x,.8,0,.9,1.7,1.6,'#9b7046',.08,None,'W')
    [m.box(0,0,s*3.4,18,.7,.8,'#6f4c30',.06,None,'W') for s in(-1,1)]
@reg('CsTipped',dist=6)
def _(m): # container that broke loose, leans on its edge, sacks fell out
    D=pickle.load(open('/root/v6/shared/models.pkl','rb')); T=Ry(4)@Rx(17)@Rz(-3)
    for z,(V,N,F,C) in D['ContainerWorn'].items(): C=C*H('#d8a63c') if z[0]=='P' else C; m.z.setdefault('M' if z[0]=='P' else z,[]).append((V@T.T+[0,.75,0],N@T.T,F,C))
    o=T@np.array([0,.1,0.])+[0,.75,0]; m.box(o[0],o[1]-.15,o[2],22.8,.3,8.0,'#6b4a3a',.03,T,'M')
    for i,(x,z,r) in enumerate(((13.6,1.0,10),(15.2,-1.6,60),(14.4,3.4,100),(16.8,1.6,30),(13.8,-3.2,140))): m.box(x,0,z,3.0,1.15,1.9,('#c9b07c','#bda26d','#d3bb8a')[i%3],.42,Ry(r),'F')
    m.box(14.6,1.05,.2,3.0,1.1,1.9,'#c4aa74',.42,Ry(35),'F'); [m.box(x,0,4.4,1.2,.8,2.2,'#7d5838',.08,Ry(20),'W') for x in(-7,5)]
@reg('SoftCsFreighter',dist=20,ground=False,ao=False)
def _(m): # far away, 300 long
    m.ext([(-150,0),(140,0),(156,18),(150,24),(120,18),(-140,16),(-152,18)],42,'#7a3b36',b=1,zone='R'); m.box(-118,16,0,30,44,40,'#dfe5ea',1); m.box(-116,48,0,20,8,52,'#dfe5ea',1); m.box(-140,16,0,12,48,16,'#33485c',1); [m.box(-86+i*24,16,0,22,14+10*((i*5)%3),38,('#5f7f95','#a9604a','#6f8f7a','#b59a5f')[i%4],.6) for i in range(9)]; m.box(136,20,0,3,30,3,'#dfe5ea',.4)
def main():
    want=sys.argv[1:]; D=pickle.load(open(OUT,'rb')) if os.path.exists(OUT) else {}
    for n,f in MAKE.items():
        if want and not any(n.startswith(w) or n.endswith(w) for w in want): continue
        t=time.time(); k='Soft'+n if n.startswith('Cs') else n; D[k]={z:(np.asarray(V,np.float32),np.asarray(N,np.float32),np.asarray(F,np.int32),np.asarray(C,np.float32)) for z,(V,N,F,C) in f().items()}; print(n,sum(len(v[2]) for v in D[k].values()),round(time.time()-t,1),flush=True)
    pickle.dump(D,open(OUT+'.tmp','wb')); os.replace(OUT+'.tmp',OUT)
if __name__=='__main__': main()
