"""Rocks with a root: closed bodies whose widest part is at the ground and goes 3 studs into it, so they can't float. Real rock shape: flat broken faces with worn edges, layers, cracks; snow lies on top as its own soft body.
make(kind, size, seed, look) -> {zone: (V,N,F,C)}"""
import sys; sys.path[:0]=['/root/ar','/root/mp']
import numpy as np, math, ctypes
from ml import H as hx
L_=ctypes.CDLL('/root/mp/ao.so'); fp=lambda a:a.ctypes.data_as(ctypes.c_void_p)
def unit(v): return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9)
S=lambda a,lo,hi:(lambda t:t*t*(3-2*t))(np.clip((np.asarray(a,float)-lo)/(hi-lo),0,1))
_G={}
def geo(n):
    """ball made of 20 n^2 equal triangles"""
    if n in _G: return _G[n]
    t=(1+5**.5)/2; P=unit(np.array([(-1,t,0),(1,t,0),(-1,-t,0),(1,-t,0),(0,-1,t),(0,1,t),(0,-1,-t),(0,1,-t),(t,0,-1),(t,0,1),(-t,0,-1),(-t,0,1)],float)); T=[(0,11,5),(0,5,1),(0,1,7),(0,7,10),(0,10,11),(1,5,9),(5,11,4),(11,10,2),(10,7,6),(7,1,8),(3,9,4),(3,4,2),(3,2,6),(3,6,8),(3,8,9),(4,9,5),(2,4,11),(6,2,10),(8,6,7),(9,8,1)]; V=[];F=[]
    for a,b,c in T:
        o=len(V); ix={}
        for i in range(n+1):
            for j in range(n+1-i): ix[i,j]=o+len(ix); V.append(P[a]*(n-i-j)+P[b]*i+P[c]*j)
        for i in range(n):
            for j in range(n-i):
                F.append((ix[i,j],ix[i+1,j],ix[i,j+1]))
                if i+j<n-1: F.append((ix[i+1,j],ix[i+1,j+1],ix[i,j+1]))
    V=unit(np.array(V)); k,i,inv=np.unique(np.round(V*1e5).astype(np.int64),axis=0,return_index=True,return_inverse=True); V=V[i]; F=inv.reshape(-1)[np.array(F)]; f=(np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]])*V[F].mean(1)).sum(1)<0; F[f]=F[f][:,::-1]; _G[n]=(V,F); return _G[n]
def noise(P,scale,seed): # smooth 3d noise -1..1
    r=np.random.default_rng(seed); T=r.uniform(-1,1,4096); q=P/scale+31.7; i=np.floor(q).astype(int); f=q-i; f=f*f*(3-2*f); h=lambda a,b,c:T[(a*73856093^b*19349663^c*83492791)&4095]; o=0
    for dx in(0,1):
        for dy in(0,1):
            for dz in(0,1): o=o+h(i[:,0]+dx,i[:,1]+dy,i[:,2]+dz)*np.where(dx,f[:,0],1-f[:,0])*np.where(dy,f[:,1],1-f[:,1])*np.where(dz,f[:,2],1-f[:,2])
    return o
def normals(V,F):
    n=np.zeros_like(V); c=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); [np.add.at(n,F[:,i],c) for i in range(3)]; return unit(n)
LOOK=dict(grey=dict(a='8d9088',b='6c6f69',light='b4b6ab',moss='6f8a48',strata=.05,layer=2.4),
 sand=dict(a='c47e4c',b='9c5731',light='e3a873',moss=None,strata=.10,layer=1.7),
 frost=dict(a='7c848f',b='555d69',light='a5aeb9',moss=None,strata=.05,layer=2.2))
def body(size,seed,look,n=8,planes=15,root=3.,lean=0.,flat=.0,cut=1.):
    """one rock, foot in the middle at y 0"""
    w,h,d=size; r=np.random.default_rng(seed); D,F=geo(n); half=np.array([w/2,h*.62,d/2]); K=LOOK[look]
    # broken faces: the ball is cut by planes, edges are worn (soft minimum)
    N=unit(np.concatenate([r.normal(0,1,(planes,3))*[1,.55,1],[[0,1,0]],unit(r.normal(0,1,(3,3)))*[1,.1,1]])); dist=np.concatenate([r.uniform(.70,1.0,planes),[r.uniform(.78,.92)],r.uniform(.72,.95,3)])*cut
    q=D@N.T; k=16.; inv=np.where(q>.02,q/dist,0); R=1/np.maximum((np.sum(np.maximum(inv,0)**k,1)+1.02**-k)**(1/k),1e-3); P=D*R[:,None]*half; P=P+[0,h*.42,0]
    P[:,1]=np.where(P[:,1]>h,h+(P[:,1]-h)*.25,P[:,1]); s=min(w,h,d)
    # layers and cracks
    lay=K['layer']*(.8+.4*r.random()); y=P[:,1]+.5*noise(P,s*.9,seed+1)+lean*P[:,0]; ph=(y/lay)%1; step=np.where(ph<.18,-1,0)*(1-abs(ph-.09)/.09)+.45*S(ph,.18,1); out=unit(D*[1,.15,1])
    P=P+out*(s*K['strata']*step+.035*s*noise(P,s*.45,seed+2)+.018*s*noise(P,s*.2,seed+3))[:,None]*(1 if 1 else 0)
    # the root: below the widest place it never gets smaller
    az=np.arctan2(P[:,2]/d,P[:,0]/w); rad=np.hypot(P[:,0],P[:,2]); lo=P[:,1]<h*.30; bins=np.linspace(-np.pi,np.pi,49); ring=np.array([rad[(np.abs((az-b+np.pi)%(2*np.pi)-np.pi)<.22)&(P[:,1]>0)&(P[:,1]<h*.6)].max(initial=s*.3) for b in bins]); want=np.interp(az,bins,ring)*(1.02+.05*S(-P[:,1],0,root))
    t=S(h*.30-P[:,1],0,h*.30); nr=np.where(lo,np.maximum(rad,rad*(1-t)+want*t),rad); bot=D[:,1]<-.80; g=nr/np.maximum(rad,1e-6); P[:,0]*=np.where(bot,np.minimum(g,3),g); P[:,2]*=np.where(bot,np.minimum(g,3),g); P[:,1]=np.where(lo,np.where(P[:,1]<0,-root*S(-P[:,1],0,h*.2),P[:,1]),P[:,1])
    return P,F
def paint(P,F,seed,look,snow=0.):
    K=LOOK[look]; N=normals(P,F); s=np.ptp(P,0).min(); a,b,l=hx('#'+K['a']),hx('#'+K['b']),hx('#'+K['light']); m=.5+.5*noise(P,s*.35,seed+7); lay=.5+.5*np.sin(P[:,1]*2*np.pi/K['layer']+1.5*noise(P,s*.6,seed+1)); q=np.clip(.55*m+.45*lay,0,1)[:,None]; C=a*(1-q)+b*q
    nb=np.zeros_like(P); cn=np.zeros(len(P)); [ (np.add.at(nb,F[:,i],P[F[:,(i+1)%3]]),np.add.at(cn,F[:,i],1)) for i in range(3)]; cur=((P-nb/np.maximum(cn,1)[:,None])*N).sum(1)/s; e=S(cur,.004,.022)[:,None]; C=C*(1-.55*e)+l*.55*e; C=C*(1-.35*S(-cur,.003,.02))[:,None]
    if K['moss']: g=(S(N[:,1],.55,.9)*S(noise(P,s*.5,seed+9),-.1,.5))[:,None]*.75; C=C*(1-g)+hx('#'+K['moss'])*g
    return N,C
def cap(P,F,N,seed,thick,lo=.42):
    """snow that lies on the flat parts: rises softly out of the rock"""
    s=np.ptp(P,0).min(); w=S(N[:,1]+.16*noise(P,s*.5,seed+5),lo,lo+.32)*S(P[:,1],.2,1.4); Q=P+N*(thick*w-.10)[:,None]+np.array([0,1,0])*(.35*thick*w)[:,None]; k=(w[F].max(1)>.12)
    f=F[k]; u,i=np.unique(f,return_inverse=True); f=i.reshape(-1,3); Q=Q[u]; n=normals(Q,f); return Q,n,f,np.broadcast_to(hx('#eef3fb'),Q.shape)*(1-.10*(1-S(w[u],.2,.9)))[:,None]
def ao(Z,k=.75,far=3.5,ground=0.): 
    T=np.ascontiguousarray(np.concatenate([v[0][v[2]] for v in Z.values()]).reshape(-1,3),np.float32); o={}
    for z,(V,N,F,C) in Z.items(): a,b=np.ascontiguousarray(V,np.float32),np.ascontiguousarray(N,np.float32); q=np.zeros(len(V),np.float32); L_.ao(fp(T),len(T)//3,fp(a),fp(b),len(V),ctypes.c_float(far),ctypes.c_float(ground),40,fp(q)); o[z]=(V,N,F,np.clip(np.asarray(C)*(1-k*np.clip(q,0,1)*(V[:,1]>-.4))[:,None],0,1))
    return o
def rock(parts,look,snow=0.,seed=1,zone='K'):
    """parts = [(size,(x,y,z),turn,n,{more})]"""
    A=[];B=[]
    for i,(size,at,turn,n,kw) in enumerate(parts):
        P,F=body(size,seed*31+i*7,look,n,**kw); N,C=paint(P,F,seed*31+i*7,look); a=math.radians(turn); R=np.array([[math.cos(a),0,math.sin(a)],[0,1,0],[-math.sin(a),0,math.cos(a)]]); tilt=kw.get('_',0); A.append((P@R.T+at,N@R.T,F,C))
        if snow: q=cap(P,F,N,seed*31+i*7,snow); B.append((q[0]@R.T+at,q[1]@R.T,q[2],q[3]))
    def join(L):
        Fs=[];o=0
        for v,_,f,_ in L: Fs.append(f+o); o+=len(v)
        return np.concatenate([l[0] for l in L]),np.concatenate([l[1] for l in L]),np.concatenate(Fs),np.concatenate([l[3] for l in L])
    Z={zone:join(A)}
    if B: Z['S']=join(B)
    return ao(Z)
