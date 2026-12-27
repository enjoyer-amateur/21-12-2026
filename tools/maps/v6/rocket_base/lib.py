"""Tools for the models of Rocket Base and Airport: ml.M shapes + finer triangles, soft shadows, dirt (bake); layered desert rocks (crag). save() writes models.pkl"""
import sys; sys.path.insert(0,'/root/mp'); sys.path.insert(0,'/root/lo'); sys.path.insert(0,'/root/nat')
import numpy as np, math, pickle, ctypes, os, fixer
from ml import *; from ml import L as LIB
A=lambda *p:np.array(p,float)
_M0=M
_qp=np.array([[(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)],[(1,-1,-1),(-1,-1,-1),(-1,1,-1),(1,1,-1)],[(1,-1,1),(1,-1,-1),(1,1,-1),(1,1,1)],[(-1,-1,-1),(-1,-1,1),(-1,1,1),(-1,1,-1)],[(-1,1,1),(1,1,1),(1,1,-1),(-1,1,-1)],[(-1,-1,-1),(1,-1,-1),(1,-1,1),(-1,-1,1)]],float).reshape(-1,3); _qn=np.repeat(A((0,0,1),(0,0,-1),(1,0,0),(-1,0,0),(0,1,0),(0,-1,0)),4,0); _qf=np.concatenate([[(4*i,4*i+1,4*i+2),(4*i,4*i+2,4*i+3)] for i in range(6)])
class M(_M0):
    """like ml.M, but boxes with a bevel under .05 are plain boxes (12 triangles)"""
    def box(s,x,y,z,w,h,d,c='#ffffff',b=.12,T=None,zone='R'):
        if b>.05: return _M0.box(s,x,y,z,w,h,d,c,b,T,zone)
        return s.add(_qp*A(w/2,h/2,d/2),_qn,_qf,c,zone,T,(x,y+h/2,z))
    def bar(s,a,b,w,c,zone='R',h=None,bev=.06):
        if w>.75: return _M0.bar(s,a,b,w,c,zone,h,bev)
        a,b=A(*a),A(*b); d=b-a; l=np.linalg.norm(d); d/=l; u=A(0,1,0) if abs(d[1])<.95 else A(1,0,0); e=np.cross(u,d); e/=np.linalg.norm(e); return s.add(_qp*A(w/2,(h or w)/2,l/2),_qn,_qf,c,zone,np.stack([e,np.cross(d,e),d],1),(a+b)/2)
def n3(P,scale,seed=0,octaves=3):
    """smooth 3d noise -1..1"""
    g=np.random.default_rng(seed); T=g.uniform(-1,1,(33,33,33)); out=0; a=1; tot=0; P=np.asarray(P,float)/scale
    for k in range(octaves):
        Q=P*2**k+13.7*(k+1)+seed*3.1; i=np.floor(Q).astype(int); f=Q-i; f=f*f*(3-2*f); r=0
        for x in(0,1):
            for y in(0,1):
                for z in(0,1): r=r+T[(i[...,0]+x)%33,(i[...,1]+y)%33,(i[...,2]+z)%33]*np.abs(1-x-f[...,0])*np.abs(1-y-f[...,1])*np.abs(1-z-f[...,2])
        out=out+a*r; tot+=a; a*=.5
    return out/tot*1.5
THIN=1.6 # strips narrower than this are not cut
def fine(P,N,C,Lm):
    for _ in range(7):
        l=np.linalg.norm(P-np.roll(P,-1,1),axis=2); ar=np.linalg.norm(np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]),axis=1); w=(l>Lm)&(ar>THIN*l.max(1))[:,None]
        if not w.any(): break
        k=w.sum(1); keep=k==0; out=[[a[keep]] for a in(P,N,C)]
        for i in range(3):
            m=(k==1)&w[:,i]; j,h=(i+1)%3,(i+2)%3
            for a,o in zip((P,N,C),out): x=(a[m,i]+a[m,j])/2; o+=[np.stack([a[m,i],x,a[m,h]],1),np.stack([x,a[m,j],a[m,h]],1)]
            m=(k==2)&w[:,i]&w[:,j]
            for a,o in zip((P,N,C),out): x=(a[m,i]+a[m,j])/2; y=(a[m,j]+a[m,h])/2; o+=[np.stack([x,a[m,j],y],1),np.stack([a[m,i],x,y],1),np.stack([a[m,i],y,a[m,h]],1)]
        m=k==3
        for a,o in zip((P,N,C),out): x,y,z=(a[m,0]+a[m,1])/2,(a[m,1]+a[m,2])/2,(a[m,2]+a[m,0])/2; o+=[np.stack([a[m,0],x,z],1),np.stack([x,a[m,1],y],1),np.stack([z,y,a[m,2]],1),np.stack([x,y,z],1)]
        P,N,C=[np.concatenate(o) for o in out]
    return P,N/np.maximum(np.linalg.norm(N,axis=2,keepdims=True),1e-9),C
def weld(P,N,C):
    p,n,c=P.reshape(-1,3),N.reshape(-1,3),C.reshape(-1,3); key=np.c_[np.round(p*200),np.round(n*40),np.round(c*60)].astype(np.int64); _,a,b=np.unique(key,axis=0,return_index=True,return_inverse=True); F=b.reshape(-1,3); F=F[(F[:,0]!=F[:,1])&(F[:,1]!=F[:,2])&(F[:,0]!=F[:,2])]; return [p[a],n[a],F,c[a].copy()]
def ao(out,ground=True,dist=6.,k=.62,rays=56,skip='GV'):
    T=np.ascontiguousarray(np.concatenate([o[0][o[2]].reshape(-1,3) for o in out.values()]),np.float32); lo=min(o[0][:,1].min() for o in out.values())
    if ground is not True and ground is not False: lo=ground
    for z,o in out.items():
        if z[0] in skip: continue
        V,N,F,C=o; P=V[F]; c=P.mean(1,keepdims=True); d=c-P; l=np.maximum(np.linalg.norm(d,axis=2,keepdims=True),1e-6); Q=(P+d*np.minimum(.4,1.5/l)).reshape(-1,3); n=N[F].reshape(-1,3); q=np.zeros(len(Q),np.float32); P_,N_=np.ascontiguousarray(Q,np.float32),np.ascontiguousarray(n,np.float32); LIB.ao(fp(T),len(T)//3,fp(P_),fp(N_),len(Q),ctypes.c_float(dist),ctypes.c_float(lo-.02 if ground is not False else -1e5),rays,fp(q))
        w=np.zeros(len(V)); e=np.zeros(len(V)); f=F.reshape(-1); np.add.at(w,f,1.); np.add.at(e,f,np.clip(q,0,1)); o[3]=np.clip(C*(1-k*e/np.maximum(w,1))[:,None]**1.15,0,1)
    return out
def bake(m,L=9.,dist=6.,k=.62,ground=True,dirt=.0,dirth=3.,var=.04,scale=15.,seed=0,back=True):
    """finished model. L longest triangle side on big faces, dirt: darker foot, var: clouds in the colour"""
    fixer.apart(m.z); out={}
    for z,l in m.z.items():
        P=[];N=[];C=[]
        for v,n,f,c in l: P.append(v[f]);N.append(n[f]);C.append(np.asarray(c)[f])
        P,N,C=map(np.concatenate,(P,N,C)); a=np.linalg.norm(np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]),axis=1)>1e-6; P,N,C=fine(P[a],N[a],C[a],L)
        if z[0] not in 'GV':
            if var: C=C*(1+var*n3(P,scale,seed,2))[...,None]
            if dirt: C=C*(1-dirt*np.exp(-np.maximum(P[...,1:2],0)/dirth)*(1+.5*n3(P,4,seed+5,2)[...,None]).clip(0,1.5))
        out[z]=weld(P,N,np.clip(C,0,1))
    ao(out,ground,dist,k)
    if back: fixer.backs(out)
    return {z:tuple(o) for z,o in out.items()}
def tris(o): return sum(len(v[2]) for v in o.values())
# --- rocks ------------------------------------------------------------------------------------------
BANDS=['#c4794a','#d39360','#b5653c','#dfa871','#c07446','#cf8c58','#aa5c38','#d8a06a']
def crag(w,h,d,seed=1,n=900,strata=1.0,step=1.5,box=3.2,cuts=7,crack=.7,sink=2.,top=1.,flat=None,zone='K',dust=.8,lean=0.):
    """layered sandstone: rounded block, chiselled, with ledges and cracks. Foot sink studs under y 0. Smooth normals from a fine copy."""
    import bpy, bmesh; from scipy.spatial import cKDTree
    g=np.random.default_rng(seed); bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=6,radius=1); bm.verts.ensure_lookup_table(); U=np.array([v.co[:] for v in bm.verts]); F=np.array([[v.index for v in f.verts] for f in bm.faces]); H_=h+sink; S=A(w/2,H_/2,d/2)
    Uq=U.copy(); Uq[:,1]=np.maximum(Uq[:,1],0); V=U/np.maximum((np.abs(Uq)**box).sum(1)**(1/box),.45)[:,None]; V[:,1]=np.maximum(V[:,1],-1)
    lo=U[:,1]<0; V[lo,1]=np.maximum(U[lo,1]*2.4,-1); V[:,[0,2]]*=np.where(V[:,1]<0,1+.10*-V[:,1],1)[:,None]
    for _ in range(cuts): q=g.normal(size=3); q[1]*=.35; q/=np.linalg.norm(q); e=g.uniform(.66,.9); t=V@q-e; V-=np.where(t>0,t*.93,0)[:,None]*q
    P=V*S; hor=P*A(1,0,1); hl=np.maximum(np.linalg.norm(hor,axis=1,keepdims=True),1e-6); out=hor/np.maximum(hl,.25*min(w,d)); side=np.clip(1.25-np.maximum(U[:,1],0)*1.1,0,1)[:,None]
    big=n3(P,max(w,d)*.42,seed,3); P=P+out*side*(big*.085*min(w,d))[:,None]; P[:,1]+=big*.05*h*np.clip(U[:,1],0,1)
    y=P[:,1]+.9*n3(P*A(1,.4,1),9,seed+2,2); k=np.floor(y/step).astype(int); f=y/step-k; R=g.uniform(-1,1,400); f=np.clip((f-.72)/.28,0,1); lay=R[k%400]*(1-f)+R[(k+1)%400]*f
    cr=np.minimum(0,np.abs(n3(P*A(1,.18,1),6.5,seed+3,2))-.16)/.16; small=n3(P,1.8,seed+4,3)
    a=min(1.,min(w,d)/11); P=P+out*side*(a*(.62*strata*lay+1.15*crack*cr+.22*small))[:,None]; P[:,1]+=.12*small; P[:,0]+=lean*P[:,1]
    if flat is not None: P[:,1]=np.minimum(P[:,1],H_/2*flat+.12*small)
    P[:,1]-=P[:,1].min(); P[:,1]-=sink
    fn=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]]); N=np.zeros_like(P); [np.add.at(N,F[:,i],fn) for i in range(3)]; N/=np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-9)
    e=np.unique(np.sort(np.concatenate([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]),1),axis=0); M_=N.copy()
    for _ in range(4): q=M_.copy(); np.add.at(q,e[:,0],M_[e[:,1]]); np.add.at(q,e[:,1],M_[e[:,0]]); M_=q/np.maximum(np.linalg.norm(q,axis=1,keepdims=True),1e-9)
    B=np.array([H(c) for c in BANDS]); yy=P[:,1]+1.1*n3(P*A(1,.3,1),12,seed+7,2); i=np.floor(yy/2.3).astype(int); t=np.clip((yy/2.3-i-.7)/.3,0,1)[:,None]; C=B[(i+seed)%8]*(1-t)+B[(i+seed+1)%8]*t; C=C*(1+.16*cr+.10*lay+.09*n3(P,5,seed+8,3))[:,None]
    up=np.clip((M_[:,1]-.62+.2*small)/.25,0,1)[:,None]*dust; C=C*(1-up)+H('#e2bf86')*up; C=np.clip(C,0,1)
    me=bpy.data.meshes.new('r'); me.from_pydata(P.tolist(),[],F.tolist()); ob=bpy.data.objects.new('r',me); bpy.context.collection.objects.link(ob); mo=ob.modifiers.new('d','DECIMATE'); mo.ratio=min(1,n*1.12/len(F)); ev=ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); ev.calc_loop_triangles(); v=np.array([q.co[:] for q in ev.vertices]); t=np.array([q.vertices[:] for q in ev.loop_triangles]); bpy.data.objects.remove(ob); bm.free()
    t=t[v[t][:,:,1].max(1)>-sink+.05]; r=v[t]; fn=np.cross(r[:,1]-r[:,0],r[:,2]-r[:,0]); fn/=np.maximum(np.linalg.norm(fn,axis=1,keepdims=True),1e-9); T=cKDTree(P); _,j=T.query(v); nn=M_[j]; cc=C[j]
    Nn=np.repeat(fn[:,None],3,1)*.42+nn[t]*.58; Nn/=np.linalg.norm(Nn,axis=2,keepdims=True); o={zone:weld(r,Nn,cc[t])}; ao(o,0.,7.,.75,72); return {zone:tuple(o[zone])}
def merge(*L):
    """[(model dict, (x,y,z), turn, scale)] -> one model"""
    out={}
    for o,at,r,s in L:
        R=Ry(r)
        for z,(V,N,F,C) in o.items(): out.setdefault(z,[]).append(((V*s)@R.T+A(*at),N@R.T,F,C))
    return {z:(np.concatenate([q[0] for q in l]),np.concatenate([q[1] for q in l]),np.concatenate([q[2]+sum(len(p[0]) for p in l[:i]) for i,q in enumerate(l)]),np.concatenate([q[3] for q in l])) for z,l in out.items()}
def text(m,t,x,y,z,size,col,r=0,depth=.12,zone='R'):
    """raised letters (game font), middle at x,y,z, looking to +z before the turn r"""
    from forge import Part; p=Part(); p.text(t,size,depth,zone,col,bevel=0); T=Ry(r)
    for zz,P,N,C in p.L: m.add(P.reshape(-1,3)@T.T+A(x,y,z),N.reshape(-1,3)@T.T,np.arange(len(P)*3).reshape(-1,3),np.asarray(C).reshape(-1,3),zz)
def save(folder,make,want):
    f=f'{folder}/models.pkl'; O=pickle.load(open(f,'rb')) if os.path.exists(f) else {}; import time
    for n in [w for w in want if w in make] or [k for k in make if k not in O]:
        t=time.time(); O[n]=make[n](); print(n,{z:len(v[2]) for z,v in O[n].items()},tris(O[n]),round(time.time()-t,1),'s',flush=True); pickle.dump(O,open(f+'.tmp','wb')); os.replace(f+'.tmp',f)
