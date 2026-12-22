"""First person arms: gloves that really hold the rifle, sleeves with folds. In the space of the rifle (barrel +X, up +Y, right +Z)."""
from fpv import *; from ml import M,H,Rx,Ry,Rz
M.fix=True
def cat(p,n):
    p=np.array(p,float); q=np.concatenate([2*p[:1]-p[1:2],p,2*p[-1:]-p[-2:-1]]); out=[]
    for i in range(1,len(q)-2):
        for t in np.linspace(0,1,n,endpoint=False): a,b,c,d=q[i-1:i+3]; out.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return np.array(out+[p[-1]])
def sweep(m,pts,rad,c,zone,up=(0,1,0),n=16,k=4,cap=(1,1),sq=2.0,mod=None):
    """soft body along points. rad: (wide, high) at every point, sq: 2 round .. 4 boxy"""
    P=cat(pts,k); R=cat(np.array([r if np.ndim(r) else (r,r) for r in rad],float),k); 
    ends=[]
    def dome(p,d,r): # round end
        return [(p+d*max(r)*math.sin(a),r*math.cos(a)) for a in (.45,.85,1.2,1.45)]
    d0=P[0]-P[1]; d0/=np.linalg.norm(d0); d1=P[-1]-P[-2]; d1/=np.linalg.norm(d1); A_=dome(P[0],d0,R[0])[::-1] if cap[0] else []; B_=dome(P[-1],d1,R[-1]) if cap[1] else []
    P=np.array([a for a,_ in A_]+list(P)+[a for a,_ in B_]); R=np.array([b for _,b in A_]+list(R)+[b for _,b in B_]); T=np.gradient(P,axis=0); T/=np.linalg.norm(T,axis=1,keepdims=True); u=np.array(up,float); a=np.linspace(0,2*np.pi,n+1); G=[]
    for i,(p,t,r) in enumerate(zip(P,T,R)):
        v=u-(u@t)*t; v/=np.linalg.norm(v); w=np.cross(t,v); x,y=np.cos(a),np.sin(a); l=(abs(x)**sq+abs(y)**sq)**(-1/sq); f=1 if mod is None else mod(i/(len(P)-1),a); G.append(p+(x*l*r[0]*f)[:,None]*w+(y*l*r[1]*f)[:,None]*v)
    G=np.array(G); du=np.gradient(G,axis=1); du[:,0]=du[:,-1]=(G[:,1]-G[:,-2])/2; dv=np.gradient(G,axis=0); N=np.cross(dv,du); N/=np.maximum(np.linalg.norm(N,axis=2,keepdims=True),1e-9); o=G-P[:,None]; N*=np.sign((N*o).sum(2).mean())
    q=np.arange(G.shape[0]*G.shape[1]).reshape(G.shape[:2]); b,c_,d,e=q[:-1,:-1].ravel(),q[:-1,1:].ravel(),q[1:,:-1].ravel(),q[1:,1:].ravel(); m.add(G.reshape(-1,3),N.reshape(-1,3),np.concatenate([np.stack([b,c_,e],1),np.stack([b,e,d],1)]),c,zone)
    if cap: # close the tips
        for j,s in((0,-1),(-1,1)):
            r=G[j][:-1]; m.add(np.concatenate([r,r.mean(0,keepdims=True)]),np.repeat((T[j]*s)[None],n+1,0),np.stack([np.arange(n),(np.arange(n)+1)%n,np.full(n,n)],1),c,zone)
W_='#ffffff'
def finger(m,p,r=.135,up=(1,0,0),tip=True):
    sweep(m,p,np.linspace(r,r*.84,len(p)),W_,'Glove',up,12,4)
    P=cat(p,6); k=len(P)
    for f in (.30,.62): # seams over the joints
        i=int(f*k); sweep(m,[P[i-1],P[i],P[i+1]],[r*1.03,r*1.07,r*1.03],'#c9ccd4','Glove',up,12,2,cap=(0,0))
def folds(s,deep=.05):
    g=np.random.default_rng(s); L=[(g.uniform(9,20),g.uniform(-1.6,1.6),g.uniform(0,6.3),g.uniform(.4,1)) for _ in range(5)]
    return lambda t,a:1+deep*(1-.35*t)*sum(w*np.maximum(np.sin(t*f*2.2+np.sin(a+p)*k+p),-.3) for f,k,p,w in L)/2.2
def sleeve(m,a,b,r0,r1,seed,up=(0,1,0)):
    a,b=np.array(a,float),np.array(b,float); d=(b-a)/np.linalg.norm(b-a); L=np.linalg.norm(b-a)
    sweep(m,[a+d*L*t+np.array([0,.05*math.sin(t*3.1),0]) for t in np.linspace(0,1,9)],[r0+(r1-r0)*t for t in np.linspace(0,1,9)],W_,'Sleeve',up,26,5,(1,1),2.2,folds(seed))
    for o,w in((.02,1.09),(.17,1.07)): sweep(m,[a+d*o,a+d*(o+.05),a+d*(o+.10)],[r0*w*.98,r0*w,r0*w*.98],'#d6d6d6','Sleeve',up,24,2,(0,0),2.2) # hem
    return d
def strap(m,p,d,r,up): # glove cuff with a strap and a buckle
    p=np.array(p,float); sweep(m,[p-d*.02,p+d*.16,p+d*.42],[r*.98,r*1.05,r*1.12],'#d9dce4','Glove',up,22,3,(1,1),2.2); sweep(m,[p+d*.12,p+d*.2,p+d*.28],[r*1.12,r*1.13,r*1.12],W_,'Trim',up,22,2,(0,0),2.2)
def left():
    m=M(False,True)
    # palm under the fore-end, heel towards the wrist
    sweep(m,[(1.16,-.74,-.34),(1.42,-.66,-.20),(1.8,-.60,-.06),(2.2,-.585,-.02),(2.46,-.575,0)],[(.34,.24),(.40,.25),(.42,.21),(.41,.185),(.33,.16)],W_,'Glove',(0,1,0),20,5,sq=2.6)
    for i in range(4): x=1.52+.275*i; l=(.0,.05,.03,-.05)[i]; finger(m,[(x,-.62,.1),(x+.02,-.55,.36),(x+.04,-.30,.455),(x+.05,-.02+l*.6,.43),(x+.03,.10+l,.35)],(.142,.148,.142,.128)[i])
    finger(m,[(1.40,-.66,-.36),(1.60,-.46,-.47),(1.88,-.22,-.44),(2.12,-.06,-.39),(2.28,.0,-.355)],.158,(0,0,1))
    sweep(m,[(1.30,-.72,-.40),(1.55,-.52,-.44),(1.72,-.37,-.42)],[.17,.2,.15],W_,'Glove',(0,0,1),14,4) # ball of the thumb
    # knuckle guard on the back of the hand (below), stitched pad on the thumb side
    for i in range(4): m.box(1.53+.275*i,-.88,.02,.23,.1,.34,W_,.05,Rx(8),'Trim')
    w=np.array([1.12,-.77,-.37]); e=np.array([-4.6,-2.7,-3.7]); d=(e-w)/np.linalg.norm(e-w)
    strap(m,w,d,.35,(0,1,0)); strap(m,w+d*.42,d,.37,(0,1,0)); sleeve(m,w+d*.8,e,.45,.62,3)
    return m
def right():
    m=M(False,True)
    # palm on the right side of the grip, fingers round its front edge, thumb through the hole
    sweep(m,[(-2.28,-.98,.52),(-2.08,-.86,.50),(-1.86,-.78,.47),(-1.62,-.74,.45)],[(.40,.17),(.46,.19),(.47,.18),(.42,.15)],W_,'Glove',(0,0,1),20,5,sq=2.6)
    for i in range(3): y=-.52-.235*i; b=-1.36-.055*i; finger(m,[(-1.62,y-.02,.47),(b+.04,y,.40),(b+.17,y+.01,.12),(b+.13,y+.01,-.22),(b-.10,y,-.40),(b-.36,y-.02,-.385)],.128,(0,1,0))
    finger(m,[(-1.60,-.38,.47),(-1.30,-.36,.42),(-1.0,-.38,.30),(-.84,-.42,.12),(-.86,-.44,-.05)],.122,(0,1,0)) # trigger finger
    finger(m,[(-2.2,-.72,.46),(-2.16,-.52,.36),(-2.02,-.47,.05),(-1.93,-.44,-.26),(-1.78,-.36,-.42),(-1.60,-.30,-.42)],.14,(0,1,0))
    for i in range(4): m.box(-1.60,-.52-.215*i,.60,.2,.17,.1,W_,.045,Ry(-8),'Trim')
    w=np.array([-2.36,-1.02,.54]); e=np.array([-7.4,-2.9,2.3]); d=(e-w)/np.linalg.norm(e-w); strap(m,w,d,.32,(0,1,0)); sleeve(m,w+d*.36,e,.43,.64,8); return m
HANDS={}
def make():
    if not HANDS:
        for n,f in(('HandL',left),('HandR',right)):
            for z,(V,N,F,C) in f().done(dist=.9,k=.55).items(): HANDS[f'{n}_{z}']=(V,N,F,C)
    return HANDS
COL=dict(Sleeve='4c5a3c',Glove='3d424e',Trim='c9802f')
def show(col=COL,f=lambda P:P): return [fl(f(V)[F],C[F].mean(1)*H('#'+col[k.split('_')[1]])) for k,(V,N,F,C) in make().items()]
if __name__=='__main__':
    print({k:len(v[2]) for k,v in make().items()}); f=2*math.degrees(math.atan(math.tan(math.radians(35))*16/9))
    pic([rifle('classic',hip)]+show(f=hip),(0,0,0),(0,0,-1),f,1280,720,'fp1.png'); S=[rifle('classic')]+show()
    pic(S,(2,.6,-5),(1.6,-.4,0),50,900,600,'h1.png'); pic(S,(2.2,.4,5),(1.8,-.4,0),40,900,600,'h2.png'); pic(S,(-1.6,.3,-4.2),(-1.8,-.6,0),40,900,600,'h3.png'); pic(S,(-1.4,.2,4.5),(-1.8,-.6,0),40,900,600,'h4.png')
    cv2.imwrite('h.png',np.vstack([np.hstack([cv2.imread(f'h{a}.png'),cv2.imread(f'h{b}.png')]) for a,b in((1,2),(3,4))]))
