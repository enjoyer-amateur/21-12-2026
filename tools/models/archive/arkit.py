"""Tailor's tools for the dark archive outfits. Studs, y up, front = +Z, +X = the left arm of the player.
Everything is made in the place where it sits on a standing figure, then stored relative to its body part (slot).
Zones = material in the game: '' cloth, M metal, S smooth (fur, paper, leather), G glows, C crystal."""
import numpy as np, math, ctypes
L_=ctypes.CDLL('/root/mp/ao.so'); fp=lambda a:a.ctypes.data_as(ctypes.c_void_p)
def H(h): return np.array(h,float) if not isinstance(h,str) else np.array([int(h[i:i+2],16)/255 for i in(0,2,4)])
def mix(a,b,t): return H(a)*(1-t)+H(b)*t
def unit(v): v=np.asarray(v,float); return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9)
def spow(v,p): return np.sign(v)*np.abs(v)**p
def ring(th,hx,hz,n): return spow(np.sin(th),2/n)*hx,spow(np.cos(th),2/n)*hz
def lerp(x,k):
    k=sorted(k); return np.interp(x,[a for a,_ in k],[b for _,b in k])
def ease(x,k): # like lerp, but soft
    k=sorted(k); ys=[a for a,_ in k]; v=np.array([b for _,b in k],float); q=np.interp(x,ys,range(len(ys))); i=np.clip(np.floor(q).astype(int),0,len(ys)-2); f=q-i; f=f*f*(3-2*f); return v[i]*(1-f)+v[i+1]*f
def rot(axis,deg):
    a=unit(axis); t=math.radians(deg); K=np.array([[0,-a[2],a[1]],[a[2],0,-a[0]],[-a[1],a[0],0]]); return np.eye(3)+math.sin(t)*K+(1-math.cos(t))*K@K
def frame(n,up=(0,1,0)): # matrix with columns right, up, normal
    n=unit(n); u=np.array(up,float); u=u-n*(u@n)
    if np.linalg.norm(u)<1e-4: u=np.array([0,0,1.])-n*n[2]
    u=unit(u); return np.stack([np.cross(u,n),u,n],1)
from ml import BP,BA,BN,BF,BM
# where the middle of a slot is on the standing figure
AT=dict(Torso=(0,3.2,0),Neck=(0,3.2,0),Cape=(0,3.2,0),Ring=(0,3.2,0),Float=(0,3.2,0),Hips=(0,2.2,0),Tail=(0,2.2,0),Hang=(0,2.2,0),Hood=(0,4.6,0),Halo=(0,4.6,0),Crown=(0,4.6,0),
 ArmU=(1.45,3.42,0),ArmL=(1.45,2.4,0),ArmUL=(1.45,3.42,0),ArmLL=(1.45,2.4,0),ArmUR=(-1.45,3.42,0),ArmLR=(-1.45,2.4,0),LegU=(.5,1.45,0),LegL=(.5,.75,0),Foot=(.5,0,0))
class B:
    def __init__(s): s.P={}; s.k=('Torso','')
    def on(s,slot,z=''): s.k=(slot,z); return s
    def z(s,z): s.k=(s.k[0],z); return s
    def add(s,V,N,C,F):
        if len(F)==0: return
        o=s.P.setdefault(s.k,[[],[],[],[],0]); V=np.asarray(V,float); N=np.asarray(N,float); F=np.asarray(F).copy(); C=np.broadcast_to(C,V.shape); w=(np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]])*N[F].sum(1)).sum(1)<0; F[w]=F[w][:,::-1]
        o[0].append(V);o[1].append(np.asarray(N,float));o[2].append(np.clip(C,0,1).copy());o[3].append(np.asarray(F)+o[4]);o[4]+=len(V)
    # --- surfaces
    def grid(s,P,C,flip=False,wrap=False,back=None,thick=.03,mask=None):
        r,c,_=P.shape; C=np.broadcast_to(C,(r,c,3)); Q=np.concatenate([P[:,-2:-1],P,P[:,1:2]],1) if wrap else P
        du,dv=np.gradient(Q,axis=1),np.gradient(Q,axis=0)
        if wrap: du,dv=du[:,1:-1],dv[:,1:-1]
        n=np.cross(du,dv); l=np.linalg.norm(n,axis=2,keepdims=True); bad=l[...,0]<1e-9; n=n/np.maximum(l,1e-9)
        if bad.any(): d=unit(P-P.mean((0,1))); n[bad]=d[bad]
        if flip: n=-n
        i=np.arange(r*c).reshape(r,c); a,b,d,e=i[:-1,:-1],i[:-1,1:],i[1:,:-1],i[1:,1:]
        if mask is not None: a,b,d,e=(q[mask] for q in(a,b,d,e))
        F=np.concatenate([np.stack([a,b,e],-1).reshape(-1,3),np.stack([a,e,d],-1).reshape(-1,3)])
        if flip: F=F[:,::-1]
        s.add(P.reshape(-1,3),n.reshape(-1,3),C.reshape(-1,3),F)
        if back is not None:
            B_=np.broadcast_to(back(C) if callable(back) else H(back),(r,c,3)); s.add((P-n*thick).reshape(-1,3),-n.reshape(-1,3),B_.reshape(-1,3),F[:,::-1])
        return n
    def tube(s,pts,r,col,k=6,closed=False,cap=True):
        pts=np.asarray(pts,float)
        if closed: pts=np.concatenate([pts,pts[:1]])
        r=np.broadcast_to(r,len(pts)); T=np.gradient(pts,axis=0)
        if closed: T[0]=T[-1]=pts[1]-pts[-2]
        T=unit(T); A=np.zeros_like(pts); a=np.cross(T[0],[0,0,1.] if abs(T[0][2])<.8 else [1.,0,0]); 
        for i in range(len(pts)): a=unit(a-T[i]*(a@T[i])); A[i]=a
        if closed: # untwist
            q=math.atan2(np.cross(A[-1],A[0])@T[0],A[-1]@A[0]); B0=np.cross(T,A); w=np.linspace(0,q,len(pts))[:,None]; A=A*np.cos(w)+B0*np.sin(w)
        B_=np.cross(T,A); t=np.linspace(0,2*np.pi,k+1); P=pts[:,None]+(A[:,None]*np.cos(t)[None,:,None]+B_[:,None]*np.sin(t)[None,:,None])*r[:,None,None]
        C=np.broadcast_to(np.asarray(H(col)),(len(pts),3))[:,None] if np.ndim(H(col))<2 else np.asarray(col)[:,None]; s.grid(P,np.broadcast_to(C,P.shape),wrap=True)
        if cap and not closed:
            for e,sg in((0,-1),(-1,1)):
                if r[e]>1e-3: m=P[e,:-1]; V=np.concatenate([m,[pts[e]]]); i=np.arange(k); F=np.stack([i,(i+1)%k,np.full(k,k)],1); s.add(V,np.repeat([T[e]*sg],k+1,0),C[e,0] if C.shape[1]>0 else H(col),F if sg>0 else F[:,::-1])
    def sweep(s,pts,nor,w,t,col,closed=False,edge=None):
        """flat band: nor = away from the body, w wide, t thick"""
        pts=np.asarray(pts,float); nor=np.broadcast_to(nor,pts.shape)
        if closed: pts=np.concatenate([pts,pts[:1]]); nor=np.concatenate([nor,nor[:1]])
        T=np.gradient(pts,axis=0)
        if closed: T[0]=T[-1]=pts[1]-pts[-2]
        T=unit(T); n=unit(nor-T*(nor*T).sum(1,keepdims=True)); b=np.cross(T,n); w=np.broadcast_to(w,len(pts))[:,None]/2; e=min(t*.6,.02)
        q=[(-w,0),(-w,t-e),(-w+e,t),(w-e,t),(w,t-e),(w,0)]; c=H(col); g=H(edge) if edge else c*1.35
        for (x0,z0),(x1,z1),cc in((q[0],q[1],c*.8),(q[1],q[2],g),(q[2],q[3],c),(q[3],q[4],g),(q[4],q[5],c*.8)):
            s.grid(np.stack([pts+b*x0+n*z0,pts+b*x1+n*z1],1),cc,flip=False)
        if not closed:
            for i,sg in((0,-1),(-1,1)):
                V=np.array([pts[i]+b[i]*x[i] +n[i]*zz for x,zz in q]); F=np.array([[0,1,2],[0,2,3],[0,3,4],[0,4,5]]); s.add(V,np.repeat([T[i]*sg],6,0),c*.85,F if sg>0 else F[:,::-1])
    def box(s,c,size,col,R=np.eye(3),bev=.02):
        h=np.asarray(size,float)/2; b=min(bev,h.min()*.6); V=BP*(h-b*BM); s.add(V@np.asarray(R).T+c,BN@np.asarray(R).T,H(col),BF)
    def ball(s,c,r,col,k=8,R=np.eye(3)):
        r=np.broadcast_to(r,3).astype(float); t=np.linspace(0,2*np.pi,k+1); f=np.linspace(np.pi/2,-np.pi/2,k//2+2)[:,None]; U=np.stack([np.sin(t)*np.cos(f),np.broadcast_to(np.sin(f),(len(f),k+1)),np.cos(t)*np.cos(f)],-1)
        P=(U*r)@R.T+c; i=np.arange(P.shape[0]*(k+1)).reshape(P.shape[0],k+1); a,b,d,e=i[:-1,:-1],i[:-1,1:],i[1:,:-1],i[1:,1:]; F=np.concatenate([np.stack([a,d,e],-1).reshape(-1,3),np.stack([a,e,b],-1).reshape(-1,3)]); s.add(P.reshape(-1,3),unit((U/r)@R.T).reshape(-1,3),H(col),F)
    def lathe(s,c,R,prof,col,k=14): # prof: (radius, height along the third column of R)
        prof=np.array(prof,float); t=np.linspace(0,2*np.pi,k+1)
        for i in range(len(prof)-1):
            p=prof[i:i+2]; P=np.stack([np.cos(t)[None]*p[:,:1],np.sin(t)[None]*p[:,:1],np.broadcast_to(p[:,1:],(2,k+1))],-1)@R.T+c; d=p[1]-p[0]; nn=np.stack([np.cos(t)*d[1],np.sin(t)*d[1],np.full(k+1,-d[0])],-1); nn=unit(nn)@R.T
            j=np.arange(k); F=np.concatenate([np.stack([j,j+1,j+k+2],1),np.stack([j,j+k+2,j+k+1],1)]); cc=H(col[i]) if isinstance(col,(list,tuple)) else H(col); s.add(P.reshape(-1,3),np.concatenate([nn,nn]),cc,F)
    def cone(s,a,b,r,col,k=5,col2=None):
        a,b=np.asarray(a,float),np.asarray(b,float); M=frame(b-a); t=np.linspace(0,2*np.pi,k+1); l=np.linalg.norm(b-a); P=a+(np.stack([np.cos(t),np.sin(t),0*t],-1)*r)@M.T; n=unit(np.stack([np.cos(t)*l,np.sin(t)*l,0*t+r],-1))@M.T; V=np.concatenate([P,np.repeat([b],k+1,0)]); j=np.arange(k); c=np.concatenate([np.repeat([H(col)],k+1,0),np.repeat([H(col2 or col)],k+1,0)]); s.add(V,np.concatenate([n,n]),c,np.stack([j,j+1,j+k+1],1))
    def gem(s,c,axis,l,r,col,k=6,tip=None,low=1.): # crystal: two points, flat faces
        M=frame(axis,(0,0,1) if abs(unit(axis)[2])<.9 else (0,1,0)); t=np.linspace(0,2*np.pi,k+1); c=np.asarray(c,float); up,dn=c+M[:,2]*l*.62,c-M[:,2]*l*.38*low; W=c+(np.stack([np.cos(t),np.sin(t)*.8,0*t],-1)*r)@M.T
        for i in range(k):
            for q,sg in((up,1),(dn,-1)):
                T=np.array([W[i],W[i+1],q] if sg>0 else [W[i+1],W[i],q]); n=unit(np.cross(T[1]-T[0],T[2]-T[0])); sh=.78+.34*((i*37)%5)/4; s.add(T,np.repeat([n],3,0),np.array([H(col)*sh,H(col)*sh,H(tip or col)*sh]),[[0,1,2]])
    def star(s,c,n,R,r,t,col,up=(0,1,0),rays=4,long=None): # sparkle with 4 rays, thick in the middle
        M=frame(n,up); c=np.asarray(c,float); m=rays*2; P=[]
        for i in range(m): a=i*np.pi/rays+np.pi/2; q=(R if i%2==0 else r)*(long if long and i%rays==0 and i%2==0 else 1); P.append([math.cos(a)*q,math.sin(a)*q,0])
        P=np.array(P)@M.T+c
        for sg in(1,-1):
            for i in range(m): T=np.array([P[i],P[(i+1)%m],c+M[:,2]*t*sg]); T=T if sg>0 else T[[1,0,2]]; n_=unit(np.cross(T[1]-T[0],T[2]-T[0])); s.add(T,np.repeat([n_],3,0),H(col)*(1.08 if i%2 else .86),[[0,1,2]])
    def chain(s,pts,l=.075,r=.013,col='b9bcc8',k=6):
        pts=np.asarray(pts,float); d=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(pts,axis=0),axis=1))]); n=max(2,int(d[-1]/(l*.80))); u=np.linspace(0,d[-1],n); C=np.stack([np.interp(u,d,pts[:,i]) for i in range(3)],1); T=unit(np.gradient(C,axis=0)); t=np.linspace(0,2*np.pi,k,endpoint=False)
        for i in range(n):
            M=frame(T[i],(0,0,1) if i%2 else unit(np.cross(T[i],[0,0,1.])+1e-6)); q=np.stack([0*t,np.sin(t)*l*.33,np.cos(t)*l*.56],-1)@M.T+C[i]; s.tube(q,r*1.1,col,3,closed=True)
    def torus(s,c,M,R,r,col,a0=0,a1=360,n=48,k=6,flat=1.):
        full=abs(a1-a0-360)<1e-6; t=np.radians(np.linspace(a0,a1,n,endpoint=not full)); R=np.broadcast_to(R,2); p=np.stack([np.cos(t)*R[0],np.sin(t)*R[1],0*t],-1)@np.asarray(M).T+c; s.tube(p,r,col,k,closed=full); return p
    def buckle(s,c,M,w,h,col='c3c6d0',t=.04):
        q=np.array([(-1,-1),(-.6,-1),(.6,-1),(1,-1),(1,-.6),(1,.6),(1,1),(.6,1),(-.6,1),(-1,1),(-1,.6),(-1,-.6)],float)*[w/2,h/2]; q[[0,3,6,9]]*=.93; P=np.concatenate([q,0*q[:,:1]],1)@M.T+c; s.sweep(P,np.repeat([M[:,2]],len(P),0),t,t*.9,col,closed=True); s.box(c+M[:,2]*t*.7+M[:,0]*w*.1,(w*.78,t*.62,t*.55),col,M,.008)
class Surf:
    """a piece of cloth: f(u,v) -> points, u across, v down. Front of the cloth = away from the body"""
    def __init__(s,b,f,flip=False): s.b,s.f,s.flip=b,f,flip
    def at(s,u,v,off=0.):
        u,v=np.broadcast_arrays(np.asarray(u,float),np.asarray(v,float)); e=2e-3; P=s.f(u,v); a=s.f(u+e,v)-s.f(u-e,v); d=s.f(u,v+e)-s.f(u,v-e); n=unit(np.cross(a,d)); n=-n if s.flip else n; return P+n*np.asarray(off)[...,None] if np.ndim(off) else P+n*off,n
    def sheet(s,us,vs,col,off=0.,back=None,thick=.03,mask=None):
        U,V=np.meshgrid(np.asarray(us,float),np.asarray(vs,float)); P,_=s.at(U,V,off) if off else (s.f(U,V),0); C=col(U,V) if callable(col) else H(col); s.b.grid(P,C,flip=s.flip,back=back,thick=thick,mask=mask)
    def line(s,uv,w,col,lift=.018,k=None): # raised braid along a curve
        uv=np.asarray(uv,float)
        if k: 
            d=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(uv,axis=0),axis=1))]); q=np.linspace(0,d[-1],k); uv=np.stack([np.interp(q,d,uv[:,0]),np.interp(q,d,uv[:,1])],1)
        P,n=s.at(uv[:,0],uv[:,1],.006); T=unit(np.gradient(P,axis=0)); b=np.cross(T,n); w=np.broadcast_to(w,len(P))[:,None]/2; c=H(col); G=np.stack([P-b*w,P-b*w*.4+n*lift,P+b*w*.4+n*lift,P+b*w],1); s.b.grid(G,np.array([c*.62,c*1.05,c*1.05,c*.62])[None],flip=False)
        
def spline(p,n=24):
    p=np.asarray(p,float); m=len(p); t=np.linspace(0,m-1,n); i=np.clip(t.astype(int),0,m-2); f=(t-i)[:,None]; g=lambda j:p[np.clip(j,0,m-1)]; a,b,c,d=g(i-1),g(i),g(i+1),g(i+2); return .5*(2*b+(c-a)*f+(2*a-5*b+4*c-d)*f**2+(3*b-a-3*c+d)*f**3)
def teeth(seed,n,lo,hi,jit=.35): # torn hem: u positions and how much shorter the cloth is there
    r=np.random.default_rng(seed); u=np.linspace(0,1,2*n+1); u[1:-1]+=r.uniform(-jit,jit,2*n-1)/(2*n); L=np.where(np.arange(2*n+1)%2==0,r.uniform(lo,(lo+hi)/2,2*n+1),r.uniform((lo+hi)/2,hi,2*n+1)); return u,L
def finish(b,ao=.85,rays=48,far=1.3,body=True,fur=.38):
    """soft shadows into the colours, then every slot on its own. -> {(slot,zone): V,N,F,C} relative to its body part"""
    D={k:[np.concatenate(o[0]),np.concatenate(o[1]),np.concatenate(o[3]),np.concatenate(o[2])] for k,o in b.P.items()}
    T=[]
    for (sl,z),d in D.items():
        if z=='G': continue
        t=d[0][d[2]]; T.append(t)
        if sl in('ArmU','ArmL','LegU','LegL','Foot'): T.append((d[0]*([-1,1,-1] if sl[0]=='A' else [-1,1,1]))[d[2][:,::-1]] if sl[0]!='A' else (d[0]*[-1,1,-1])[d[2]])
    if body: T.append(dummy())
    T=np.ascontiguousarray(np.concatenate(T).reshape(-1,3),np.float32)
    for (sl,z),d in D.items():
        if z=='G': continue
        P,N=np.ascontiguousarray(d[0],np.float32),np.ascontiguousarray(d[1],np.float32); q=np.zeros(len(P),np.float32); L_.ao(fp(T),len(T)//3,fp(P),fp(N),len(P),ctypes.c_float(far),ctypes.c_float(-1e4),rays,fp(q)); d[3]=np.clip(d[3]*(1-(fur if z=='S' and sl in('Neck','ArmUL','ArmUR') else ao)*np.clip(q,0,1))[:,None]**1.1,0,1)
    return {k:(d[0]-AT[k[0]],d[1],d[2],d[3]) for k,d in D.items()}
def dummy():
    o=[]
    for x,y,z,w,h,d in((0,4.6,0,1.15,1.15,1.15),(0,3.2,0,1.9,1.56,.92),(0,2.2,0,1.9,.4,.92),(1.45,2.95,0,.86,2.1,.86),(-1.45,2.95,0,.86,2.1,.86),(.5,1.1,0,.86,2.1,.86),(-.5,1.1,0,.86,2.1,.86)):
        V=BP*np.array([w,h,d])/2+[x,y,z]; o.append(V[BF])
    return np.concatenate(o)
def tris(D): return {k:len(v[2]) for k,v in D.items()}
