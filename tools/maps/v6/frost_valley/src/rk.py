"""Rock faces: layers, blocks and cracks as a fine sheet with smooth light, snow on every ledge. Numpy only."""
import sys; sys.path.insert(0,'/root/mp')
import numpy as np, math
from ml import M,H
def vn(P,f,seed):
    """smooth value noise -1..1 in 3d"""
    r=np.random.default_rng(seed); T=r.uniform(-1,1,(64,64,64)) if seed not in _T else _T[seed]; _T[seed]=T; Q=np.asarray(P,float)*f+37.3; i=np.floor(Q).astype(int); a=Q-i; a=a*a*(3-2*a); o=0
    for x in(0,1):
        for y in(0,1):
            for z in(0,1): o=o+T[(i[...,0]+x)&63,(i[...,1]+y)&63,(i[...,2]+z)&63]*np.where(x,a[...,0],1-a[...,0])*np.where(y,a[...,1],1-a[...,1])*np.where(z,a[...,2],1-a[...,2])
    return o
_T={}
def fb(P,f,seed,o=3): return sum(vn(P,f*2.1**k,seed+k)*.5**k for k in range(o))/1.6
def cells(P,sx,sy,seed):
    """random value per block, blocks lie like a brick wall. P = (along, height)"""
    r=np.floor(P[...,1]/sy+.35*np.sin(P[...,0]*.07+seed)); rr=np.sin(r*127.1+seed*3.7)*43758.5; rr-=np.floor(rr); c=np.floor(P[...,0]/(sx*(.7+.7*rr))+rr*9); q=np.sin(c*311.7+r*74.7+seed)*43758.5; return q-np.floor(q)
def normals(P,crease=48):
    """corner normals of loose triangles: neighbours melt together unless the edge is sharp"""
    f=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]); a=np.linalg.norm(f,axis=1); u=f/np.maximum(a,1e-12)[:,None]; k=np.round(P.reshape(-1,3)*50).astype(np.int64); _,iv=np.unique(k,axis=0,return_inverse=True); iv=iv.reshape(-1); od=np.argsort(iv,kind='stable'); st=np.flatnonzero(np.r_[True,np.diff(iv[od])!=0,True]); N=np.empty((len(iv),3)); c=math.cos(math.radians(crease))
    for s,e in zip(st,st[1:]): i=od[s:e]; t=i//3; g=(u[t]@u[t].T>c).astype(float); n=g@f[t]; N[i]=n
    N/=np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-12); return N.reshape(-1,3,3),u
def cut(P,N,v,lim):
    """splits triangles along the line v = lim (v per corner): (P,N) below, (P,N) above"""
    k=(v>lim).sum(1); lo=[(P[k==0],N[k==0])]; hi=[(P[k==3],N[k==3])]
    for c in(1,2):
        m=k==c
        if not m.any(): continue
        p,n,w=P[m],N[m],v[m]; one=(w>lim) if c==1 else (w<=lim); i=one.argmax(1); r=np.arange(len(p)); q=lambda a,j:a[r,(i+j)%3]; A_,B_,C_=q(p,0),q(p,1),q(p,2); na,nb,nc=q(n,0),q(n,1),q(n,2); va,vb,vc=q(w,0),q(w,1),q(w,2); t1=np.clip((lim-va)/np.where(abs(vb-va)<1e-9,1e-9,vb-va),.03,.97)[:,None]; t2=np.clip((lim-va)/np.where(abs(vc-va)<1e-9,1e-9,vc-va),.03,.97)[:,None]; D=A_+(B_-A_)*t1; E=A_+(C_-A_)*t2; nd=na+(nb-na)*t1; ne=na+(nc-na)*t2
        solo=(np.stack([A_,D,E],1),np.stack([na,nd,ne],1)); rest=(np.concatenate([np.stack([D,B_,C_],1),np.stack([D,C_,E],1)]),np.concatenate([np.stack([nd,nb,nc],1),np.stack([nd,nc,ne],1)])); (hi if c==1 else lo).append(solo); (lo if c==1 else hi).append(rest)
    f=lambda L:tuple(np.concatenate(x) for x in zip(*L)); return f(lo),f(hi)
def put(m,P,base='#7c8798',snow='#f1f6fc',lim=.6,seed=0,crease=40,layers=.5,zone='K',snowzone='S',moss=None,dark=None):
    """triangles -> zones K and S with colours. Snow lies where the ground is flat enough, its edge is cut cleanly"""
    P=P[np.linalg.norm(np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]),axis=1)>1e-5]; N,u=normals(P,crease)
    if snow: sN,_=normals(P,180); lo,hi=cut(P,N,sN[...,1]+.13*vn(P,.45,seed+31),lim)
    else: lo,hi=(P,N),(P[:0],N[:0])
    for (p,n_),z,rock in((lo,zone,True),(hi,snowzone,False)):
        if not len(p): continue
        Q=p.reshape(-1,3); n=fb(Q,.16,seed+3)
        if rock: b=np.sin(Q[:,1]*2.1+3*vn(Q,.09,seed+8)); C=H(base)*(1+.22*n+.09*b*layers)[:,None]+np.array([.035,.012,-.03])*vn(Q,.13,seed+15)[:,None]; C=C*(dark(Q)[:,None] if dark is not None else 1)
        else: C=H(snow)*(1+.03*n)[:,None]
        nn=n_.reshape(-1,3); nn=nn/np.maximum(np.linalg.norm(nn,axis=1,keepdims=True),1e-9); m.z.setdefault(z,[]).append((Q,nn,np.arange(len(Q)).reshape(-1,3),np.clip(C,0,1)))
    return m
def quads(G):
    a,b,c,d=G[:-1,:-1],G[:-1,1:],G[1:,1:],G[1:,:-1]; i=(np.add.outer(np.arange(a.shape[0]),np.arange(a.shape[1]))%2==0).reshape(-1); a,b,c,d=[v.reshape(-1,3) for v in(a,b,c,d)]
    return np.concatenate([np.stack([a[i],b[i],c[i]],1),np.stack([a[i],c[i],d[i]],1),np.stack([a[~i],b[~i],d[~i]],1),np.stack([b[~i],c[~i],d[~i]],1)])
def face(P,want):
    f=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]); b=(f*want).sum(1)<0; P[b]=P[b][:,::-1]; return P
def cliff(line,y0,y1,seed=1,step=1.3,relief=1.6,lean=.12,lip=3.2,block=(4.2,2.6),fade=None,back=2.2,closed=False,ystep=None):
    """rock wall along a line of (x,z) points; outside = right hand of the walking direction (dx,dz)->( -dz, dx). y0,y1 = heights along the line (number or f(s,x,z)). The top bends back 'lip' studs and dives into the ground. fade(s 0..1) -> 0..1 lowers the wall at its ends."""
    L=np.array(line,float); d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(L,axis=0),axis=1))]; n=max(3,int(d[-1]/step)+1); s=np.linspace(0,d[-1],n); q=np.stack([np.interp(s,d,L[:,k]) for k in(0,1)],1)
    for _ in range(2): q[1:-1]=(q[:-2]+2*q[1:-1]+q[2:])/4
    t=np.gradient(q,axis=0); t/=np.maximum(np.linalg.norm(t,axis=1,keepdims=True),1e-9); no=np.stack([-t[:,1],t[:,0]],1); f=lambda v:np.broadcast_to(v(s/d[-1],q[:,0],q[:,1]) if callable(v) else v,(n,)).astype(float); a,b=f(y0),f(y1); g=np.random.default_rng(seed); th=[]; hmax=float((b-a).max()); u_=0
    while u_<1: k=g.uniform(.65,1.35)*block[1]/hmax; th.append((u_,min(1,u_+k))); u_+=k
    if len(th)>1 and th[-1][1]-th[-1][0]<.35*block[1]/hmax: th[-2]=(th[-2][0],1); th.pop()
    G=[]; e_=.16*block[1]/hmax
    for li,(v0,v1) in enumerate(th):
        big=block[0]*g.uniform(.8,1.7); ph=g.uniform(0,99); lay=g.uniform(-.25,.5); k=np.floor((s+1.2*vn(np.stack([s,0*s+li*7,0*s],-1),.12,seed+4)+ph)/big); q1=np.sin(k*127.1+li*311.7+seed*17.3)*43758.5; q1-=np.floor(q1); k2=np.floor((s+ph*2)/(big*.45)); q2=np.sin(k2*269.5+li*183.3+seed*5.1)*43758.5; q2-=np.floor(q2); tilt=(q1-.5)*.9
        tall=(v1-v0)*hmax; rows=[v0+(e_ if li else 0),v1-e_*.4] if tall<3.6 else [v0+(e_ if li else 0),(v0+v1)/2,v1-e_*.4]
        for v in rows:
            y=a+(b-a)*v; p3=np.stack([q[:,0],y,q[:,1]],-1); y=y+tilt*.5*(((s+ph)/big)%1-.5)*(0<v<1)
            o=relief*(lay+.95*q1+.35*q2+.35*fb(p3,.13,seed+2)-1.1*np.clip(.06-abs(vn(p3*[1,.18,1],.17,seed+9)),0,1)*10)+lean*(b-y); G.append(np.stack([q[:,0]+no[:,0]*o,y,q[:,1]+no[:,1]*o],-1))
    top=relief*.35; G[-1][:,0]=q[:,0]+no[:,0]*np.minimum((G[-1][:,0]-q[:,0])*no[:,0]+(G[-1][:,2]-q[:,1])*no[:,1],top+.6*relief); 
    # snowy lip
    for k,(u,dy) in enumerate(((.22*lip,.22),(.6*lip,.16),(lip,-.12),(lip+back,-1.5))): e=b+dy+(.45 if k<2 else .15)*vn(np.stack([q[:,0],0*s+u,q[:,1]],-1),.22,seed+21)*(k<3); G.append(np.stack([q[:,0]-no[:,0]*u,e,q[:,1]-no[:,1]*u],-1))
    G=np.array(G)
    P=quads(G); mid=P.mean(1); j=np.argmin(((mid[:,None,[0,2]]-q[None])**2).sum(2),1) if len(P)*n<6e7 else np.zeros(len(P),int); w=np.stack([no[j,0],np.full(len(P),.55),no[j,1]],1); return face(P,w)
def boulder(size,seed,tris=420,cuts=17,strata=.03,rough=.045,**k):
    """one rock, chiselled in Blender (land.sculpt): broken faces, cracks, triangles only where the shape needs them"""
    sys.path.insert(0,'/root/lo'); import importlib.util as iu
    if 'lo_land' not in sys.modules: sp=iu.spec_from_file_location('lo_land','/root/lo/land.py'); mm=iu.module_from_spec(sp); sys.modules['lo_land']=mm; sp.loader.exec_module(mm)
    bm=sys.modules['lo_land'].sculpt((size[0]*1.12,size[1]*1.2,size[2]*1.12),seed,cuts=cuts,div=4,strata=strata,rough=rough,tris=tris,flatb=.36); bm.verts.ensure_lookup_table(); import bmesh; bmesh.ops.triangulate(bm,faces=bm.faces[:]); V=np.array([v.co[:] for v in bm.verts]); F=np.array([[v.index for v in f.verts] for f in bm.faces]); bm.free(); P=V[F]; return face(P,P.mean(1)-V.mean(0))
def model(P=None,ao=.62,dist=5.5,ground=True,**k):
    m=M(ground=ground); m.fix=False; return put(m,P,**k) if P is not None else m
