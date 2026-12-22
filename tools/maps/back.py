"""Landscapes round the maps: rings of hills, dunes, mountains, a far town. Only to look at."""
from ml import *
def fbm(x,z,seed=0,o=5,f=1/130.):
    r=np.random.default_rng(seed); h=0;a=1;t=0
    for k in range(o):
        for _ in range(3): q=r.uniform(0,6.28); d=np.array([math.cos(q),math.sin(q)]); p=r.uniform(0,6.28); h=h+a*np.sin((x*d[0]+z*d[1])*f*2*math.pi*.6+p+1.3*np.sin((x*d[1]-z*d[0])*f*2.1+p*2)); t+=a
        a*=.5; f*=2.03
    return h/t*1.9
def ring(W,D,R,height,colour,n=112,k=15,y0=-.6,p=1.7,open_=None):
    """grid from the edge of the map (W x D) out to radius R"""
    a=np.linspace(0,2*np.pi,n+1); c,s=np.cos(a),np.sin(a); e=np.minimum((W/2)/np.maximum(abs(c),1e-6),(D/2)/np.maximum(abs(s),1e-6)); t=np.linspace(0,1,k)[:,None]**p; r=e+(R-e)*t; X,Z=c*r,s*r; q=r-e; Y=height(X,Z,q)+y0; Y[0]=y0-.6
    gx=np.gradient(Y,axis=1)/np.maximum(np.hypot(np.gradient(X,axis=1),np.gradient(Z,axis=1)),1); gr=np.gradient(Y,axis=0)/np.maximum(np.hypot(np.gradient(X,axis=0),np.gradient(Z,axis=0)),1); sl=np.hypot(gx,gr); C=colour(X,Z,Y,sl,q); m=M(ao=False); P=np.stack([X,Y,Z],-1); m.sheet(P[::-1],C[::-1]); return m
S=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def mix(a,b,t): return H(a)*(1-t[...,None])+H(b)*t[...,None] if isinstance(a,str) else a*(1-t[...,None])+H(b)*t[...,None]
def tint(C,X,Z,k=.07): return np.clip(C*(1+k*fbm(X,Z,99,4,1/60.))[...,None],0,1)
def desert():
    def h(X,Z,q): d=fbm(X,Z,3,3,1/210.); me=S(fbm(X,Z,8,2,1/420.),.35,.5)*S(q,240,330); return S(q,0,140)*(9+15*d)+me*(95+14*fbm(X,Z,5,3,1/60.))+S(q,430,700)*30
    def c(X,Z,Y,s,q): C=mix('#dcb57e','#c98f58',np.clip(.5+.5*fbm(X,Z,4,3,1/150.),0,1)); return tint(mix(C,'#a4603c',S(s,.45,1.1)),X,Z)
    return ring(500,360,860,h,c,120,18)
def alps(): # dam: valley in the south, lake in the north, mountains left and right
    def side(X,Z): return S(abs(X)/(1+np.maximum(Z,0)*.0009),200,330)
    def h(X,Z,q):
        w=side(X,Z); m=w*(70+S(q,20,420)*190*(.65+.5*fbm(X,Z,7,5,1/330.))+16*fbm(X,Z,3,3,1/70.)); lake=S(-Z,-10,30)*(1-w); up=34*S(abs(X),232,242)*S(-Z,-160,-60)*0; return m+lake*(-30)+(1-w)*S(Z,150,420)*(14+12*fbm(X,Z,2,3,1/120.))*S(q,10,160)
    def c(X,Z,Y,s,q): C=mix('#5f8f50','#4c7a48',np.clip(.5+.5*fbm(X,Z,4,4,1/60.),0,1)); C=mix(C,'#868d90',S(s,.75,1.15)); C=mix(C,'#7d868c',S(Y,150,205)); return tint(mix(C,'#f2f6fa',S(Y+18*fbm(X,Z,12,3,1/50.),205,235)*(1-S(s,1.3,2.))),X,Z)
    return ring(484,324,880,h,c,140,20,-4.2)
def plain():
    def h(X,Z,q): return S(q,60,420)*(6+9*fbm(X,Z,3,3,1/260.))+S(q,380,640)*(46+44*fbm(X,Z,6,4,1/300.))
    def c(X,Z,Y,s,q): C=mix('#7fa65c','#94ab5e',np.clip(.5+.6*fbm(X,Z,4,3,1/110.),0,1)); f=S(fbm(X,Z,14,2,1/160.),.1,.2)*S(q,90,140)*(1-S(q,360,420)); C=mix(C,'#c9b368',f*.8); return tint(mix(C,'#4f7f4e',S(q,380,520)),X,Z)
    return ring(500,340,860,h,c,112,16,-.4)
def quad(m,V,n,c): m.add(V,np.repeat(np.asarray(n,float)[None],4,0),[(0,1,2),(0,2,3)],c)
def town():
    m=plain0(); r=np.random.default_rng(6); W=['#d8cbb4','#c98f6b','#b7a58c','#e3dccb','#a9b4b8','#c46f52']; RF=['#8a4a38','#6b4c40','#59626e','#9c5a42']
    for i in range(230):
        a=r.uniform(0,6.283); q=r.uniform(24,250); c,s=math.cos(a),math.sin(a); e=min(260/max(abs(c),1e-6),160/max(abs(s),1e-6)); x,z=c*(e+q),s*(e+q); w,d,h=r.uniform(16,30),r.uniform(14,22),r.uniform(12,20)+(r.random()<.2)*r.uniform(8,26); y=house_y(x,z,q); T=Ry(round(r.uniform(0,4))*90+r.uniform(-6,6)); rot=T; m.box(x,y-3,z,w,h+3,d,W[r.integers(6)],.2,T)
        if h<22: g=d*.32; V=[(-w/2-.8,0,-d/2-1),(w/2+.8,0,-d/2-1),(w/2+.8,0,d/2+1),(-w/2-.8,0,d/2+1),(-w/2-.8,g,0),(w/2+.8,g,0)]; V=np.array(V)@T.T+[x,y+h,z]; F=[(0,1,5),(0,5,4),(2,3,4),(2,4,5),(0,4,3),(1,2,5)]; VV=np.concatenate([V[list(f)] for f in F]); N=np.concatenate([np.repeat((lambda n:n/np.linalg.norm(n))(np.cross(V[f[1]]-V[f[0]],V[f[2]]-V[f[0]]))[None],3,0) for f in F]); ce=V.mean(0); N=np.where(((VV-ce)*N).sum(1,keepdims=True)<0,-N,N); m.add(VV,N,np.arange(18).reshape(-1,3),RF[r.integers(4)])
        else: m.box(x,y+h,z,w*.4,2.4,d*.4,'#6e7986',.2,T)
        n=max(2,int(w/5)); 
        for fl in range(int(h/6)):
            for sd in(-1,1): p=np.array([0,0,sd*(d/2+.03)])@T.T; quad(m,np.array([[-w*.4,0,sd*.12],[w*.4,0,sd*.12],[w*.4,2.4,sd*.12],[-w*.4,2.4,sd*.12]])@T.T+[x+p[0],y+2.4+fl*6,z+p[2]],np.array([0,0,sd])@T.T,'#33485c' if r.random()<.72 else '#ffdf9a')
    return m
def house_y(x,z,q): return float(S(np.array(q),0,300)*6)
def plain0():
    def h(X,Z,q): return S(q,0,300)*6+S(q,330,640)*(60+55*fbm(X,Z,6,4,1/300.))
    def c(X,Z,Y,s,q): C=mix('#8d9a72','#7f9465',np.clip(.5+.6*fbm(X,Z,4,3,1/90.),0,1)); return tint(mix(C,'#527a50',S(q,330,460)),X,Z)
    return ring(520,320,860,h,c,112,15,-.4)
def snowy():
    def h(X,Z,q): return S(q,0,120)*(12+9*fbm(X,Z,3,3,1/120.))+S(q,70,430)*(170+95*fbm(X,Z,7,5,1/280.))*(1-.75*np.exp(-(X/46)**2))+S(q,20,200)*14*fbm(X,Z,5,3,1/60.)
    def c(X,Z,Y,s,q): C=mix('#eef3f8','#dbe6f1',np.clip(.5+.5*fbm(X,Z,4,4,1/70.),0,1)); return tint(mix(C,'#77869a',S(s+.12*fbm(X,Z,9,3,1/30.),.8,1.25)),X,Z,.04)
    return ring(480,360,880,h,c,140,20,-.3)
BACK={'Rocket Base':desert,'Hydro Dam':alps,'Airport':plain,'Rail Yard':town,'Frost Valley':snowy}
