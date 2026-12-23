"""Mesh library: smooth game models from code. Studs, y up. Rounded boxes, turned shapes, tubes, sheets, rocks, soft baked shadows."""
import numpy as np, math, ctypes, glb, fixer
L=ctypes.CDLL('/root/mp/ao.so'); fp=lambda a:a.ctypes.data_as(ctypes.c_void_p)
def H(h):
    if not isinstance(h,str): return np.array(h,float)
    h=h.lstrip('#'); return np.array([int(h[i:i+2],16)/255 for i in(0,2,4)])
def Ry(d): a=math.radians(d); c,s=math.cos(a),math.sin(a); return np.array([[c,0,s],[0,1,0],[-s,0,c]])
def Rx(d): a=math.radians(d); c,s=math.cos(a),math.sin(a); return np.array([[1,0,0],[0,c,-s],[0,s,c]])
def Rz(d): a=math.radians(d); c,s=math.cos(a),math.sin(a); return np.array([[c,-s,0],[s,c,0],[0,0,1]])
AX={'y':np.eye(3),'x':np.array([[0,1,0],[1,0,0],[0,0,-1.]]).T,'z':np.array([[1,0,0],[0,0,1],[0,-1,0.]]).T}
def _cb():
    P=[];N=[];F=[];id={}
    for a in range(3):
        for s in(-1,1):
            for u in(-1,1):
                for v in(-1,1):
                    k=[0,0,0]; k[a]=s; k[(a+1)%3]=u; k[(a+2)%3]=v; id[a,tuple(k)]=len(P); P.append((k,a)); n=[0,0,0]; n[a]=s; N.append(n)
    q=lambda *v:F.extend([(v[0],v[1],v[2]),(v[0],v[2],v[3])])
    def g(a,*k): return id[a,k]
    for a in range(3):
        b,c=(a+1)%3,(a+2)%3
        for s in(-1,1):
            k=lambda u,v:(lambda t:(t.__setitem__(a,s),t.__setitem__(b,u),t.__setitem__(c,v),tuple(t))[-1])([0,0,0]); q(*[id[a,k(u,v)] for u,v in((-1,-1),(1,-1),(1,1),(-1,1))])
        for s in(-1,1):
            for t in(-1,1): # edge between faces a and b along c
                k=lambda v:(lambda w:(w.__setitem__(a,s),w.__setitem__(b,t),w.__setitem__(c,v),tuple(w))[-1])([0,0,0]); q(id[a,k(-1)],id[a,k(1)],id[b,k(1)],id[b,k(-1)])
    for k in [(i,j,l) for i in(-1,1) for j in(-1,1) for l in(-1,1)]: F.append((id[0,k],id[1,k],id[2,k]))
    return np.array([p for p,_ in P],float),np.array([a for _,a in P]),np.array(N,float),np.array(F)
BP,BA,BN,BF=_cb(); BM=(np.arange(3)[None]!=BA[:,None]).astype(float)
import colorsys
def stuff(c):
    h,l,v=colorsys.rgb_to_hsv(*np.clip(c,0,1)); h*=360
    if 17<h<40 and .28<l<.66 and .22<v<.86: return 'W'
    if 8<h<19 and .5<l<.8 and .3<v<.7: return 'X'
    return 'R'
class M:
    """zones: P = paint (gets its colour in the game), R = own colours, G = glows"""
    fix=True; far=False
    def __init__(s,ground=True,ao=True): s.z={}; s.S=[]; s.ground=ground; s.ao=ao
    def solid(s,k,at,R,size): s.S.append((k,np.asarray(at,float),np.asarray(R,float),np.asarray(size,float))); return s   # what you bump into: 1 box, 2 cylinder (along its y)
    def add(s,V,N,F,c,z='R',T=None,at=None):
        V,N,F=np.asarray(V,float),np.asarray(N,float),np.asarray(F)
        if T is not None: V,N=V@np.asarray(T).T,N@np.asarray(T).T
        if at is not None: V=V+np.asarray(at,float)
        f=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); bad=(f*N[F].sum(1)).sum(1)<0; F=F.copy(); F[bad]=F[bad][:,::-1]
        c=np.broadcast_to(H(c) if not isinstance(c,np.ndarray) else c,V.shape)
        if z=='R' and len(c) and np.ptp(c,axis=0).max()<.2: z=stuff(c.mean(0))
        s.z.setdefault(z,[]).append((V,N,F,c)); return s
    def box(s,x,y,z,w,h,d,c='#ffffff',b=.12,T=None,zone='R'):
        """x,z middle, y bottom (like the maps)"""
        h2=np.array([w,h,d])/2; b=min(b,*(h2*.9)); V=BP*(h2-b*BM); s.solid(1,(x,y+h/2,z),np.eye(3) if T is None else T,(w,h,d))
        return s.add(V,BN,BF,c,zone,T,(x,y+h/2,z))
    def lathe(s,prof,c,n=20,at=(0,0,0),ax='y',zone='R',ang=40,T=None,a0=0,a1=360):
        """prof: (radius, height)"""
        p=np.array(prof,float); a=np.radians(np.linspace(a0,a1,n+1)); ca,sa=np.cos(a),np.sin(a); d=np.diff(p,axis=0); nn=np.stack([d[:,1],-d[:,0]],1); l=np.linalg.norm(nn,axis=1,keepdims=True); ok=l[:,0]>1e-9; nn=nn/np.maximum(l,1e-9)
        R=AX[ax] if T is None else np.asarray(T)@AX[ax]; s.turned(p,R,at,a0,a1)
        for i in range(len(d)):
            if not ok[i]: continue
            n0=n1=nn[i]
            if i and ok[i-1] and nn[i]@nn[i-1]>math.cos(math.radians(ang)): n0=nn[i]+nn[i-1]; n0=n0/np.linalg.norm(n0)
            if i+1<len(d) and ok[i+1] and nn[i]@nn[i+1]>math.cos(math.radians(ang)): n1=nn[i]+nn[i+1]; n1=n1/np.linalg.norm(n1)
            V=np.concatenate([np.stack([p[j,0]*ca,0*ca+p[j,1],p[j,0]*sa],1) for j in(i,i+1)]); N=np.concatenate([np.stack([q[0]*ca,0*ca+q[1],q[0]*sa],1) for q in(n0,n1)])
            k=np.arange(n); m=n+1; F=[]
            if p[i,0]>1e-6: F.append(np.stack([k,k+1,k+m],1))
            if p[i+1,0]>1e-6: F.append(np.stack([k+1,k+1+m,k+m],1))
            s.add(V,N,np.concatenate(F),c[i] if isinstance(c,list) else c,zone,R,at)
        return s
    def turned(s,p,R,at,a0,a1):
        r1=p[:,0].max(); r0=p[:,0].min(); h0,h1=p[:,1].min(),p[:,1].max(); at=np.asarray(at,float)
        if h1-h0<1e-4: return
        if a1-a0<350 or (r0>.55*r1 and r1>1.6): # ring -> boxes around
            k=max(3,round((a1-a0)/30)); n=max(1,min(6,int((h1-h0)/1.4))); C=list(zip(p,p[1:]))+[(p[-1],p[0])]
            for q in range(n):
                ya,yb=h0+(h1-h0)*q/n,h0+(h1-h0)*(q+1)/n; X=[]
                for y in(ya+1e-3,(ya+yb)/2,yb-1e-3): X+=[u[0]+(v[0]-u[0])*(y-u[1])/(v[1]-u[1]) for u,v in C if (u[1]-y)*(v[1]-y)<=0 and u[1]!=v[1]]
                if not X: continue
                x0,x1=min(X),max(X); th=max(x1-x0,.12)
                for i in range(k): a=math.radians(a0+(a1-a0)*(i+.5)/k); u=np.array([math.cos(a),0,math.sin(a)]); s.solid(1,R@(u*(x1-th/2)+[0,(ya+yb)/2,0])+at,R@np.stack([u,[0,1,0],np.cross(u,[0,1,0])],1),(th,yb-ya,2*x1*math.tan(math.pi/360*(a1-a0)/k)))
            return
        n=max(1,min(26,int((h1-h0)/.9))); L=[]
        for i in range(n):
            a,b=h0+(h1-h0)*i/n,h0+(h1-h0)*(i+1)/n; q=(a+b)/2; r=max([max(u[0]+(v[0]-u[0])*(q-u[1])/(v[1]-u[1]),0) for u,v in zip(p,p[1:]) if (u[1]-q)*(v[1]-q)<=0 and u[1]!=v[1]] or [0])
            if L and abs(L[-1][2]-r)<min(.07*r1,.45): L[-1]=(L[-1][0],b,max(r,L[-1][2]))
            else: L.append((a,b,r))
        for a,b,r in L:
            if r>.05: s.solid(2,R@np.array([0,(a+b)/2,0])+at,R,(2*r,b-a,2*r))
    def cyl(s,x,y,z,r,h,c,n=16,ax='y',zone='R',b=.1,r2=None,T=None):
        """along ax, starting at (x,y,z)"""
        r2=r if r2 is None else r2; b=min(b,h*.4,r*.4,max(r2,.05)*.4)
        return s.lathe([(0,0),(r-b,0),(r,b),(r2,h-b),(r2-b,h),(0,h)],c,n,(x,y,z),ax,zone,50,T)
    def hcyl(s,x,y,z,r,l,c,n=16,zone='R',b=.1,ax='x'): # middle at x, bottom at y
        return s.cyl(x-(l/2 if ax=='x' else 0),y+r,z-(l/2 if ax=='z' else 0),r,l,c,n,ax,zone,b)
    def tube(s,pts,r,c,n=8,zone='R',cap=True):
        p=np.array(pts,float); t=np.gradient(p,axis=0) if len(p)>2 else np.repeat(p[1:]-p[:1],2,0); t/=np.linalg.norm(t,axis=1,keepdims=True); u=np.array([0,1.,0]) if abs(t[0,1])<.9 else np.array([1.,0,0]); a=np.linspace(0,2*np.pi,n+1); V=[];N=[]
        for q,d in zip(p,t):
            e=np.cross(d,u) if not V else E-(E@d)*d; e/=np.linalg.norm(e); E=e; f=np.cross(d,e); w=np.cos(a)[:,None]*e+np.sin(a)[:,None]*f; V.append(q+w*r); N.append(w)
        i=0
        while i<len(p)-1: # straight runs become one
            j=i+1; g=(p[j]-p[i])/max(np.linalg.norm(p[j]-p[i]),1e-9)
            while j<len(p)-1 and all(np.linalg.norm(np.cross(p[q]-p[i],(p[j+1]-p[i])/max(np.linalg.norm(p[j+1]-p[i]),1e-9)))<.25 for q in range(i+1,j+1)): j+=1
            s.beam(p[i],p[j],2*r,2*r); i=j
        k=np.arange(n); m=n+1; F=np.concatenate([np.concatenate([np.stack([k,k+1,k+m],1),np.stack([k+1,k+1+m,k+m],1)])+i*m for i in range(len(p)-1)]); s.add(np.concatenate(V),np.concatenate(N),F,c,zone)
        if cap:
            for q,d in((V[0],-t[0]),(V[-1],t[-1])): s.add(np.concatenate([q[:-1],q[:-1].mean(0,keepdims=True)]),np.repeat(d[None],n+1,0),np.stack([k,(k+1)%n,k*0+n],1),c,zone)
        return s
    def beam(s,a,b,w,h):
        d=b-a; l=np.linalg.norm(d)
        if l<1e-6: return
        d=d/l; u=np.array([0,1.,0]) if abs(d[1])<.95 else np.array([1.,0,0]); e=np.cross(u,d); e/=np.linalg.norm(e); s.solid(1,(a+b)/2,np.stack([e,np.cross(d,e),d],1),(w,h,l))
    def bar(s,a,b,w,c,zone='R',h=None,bev=.06):
        """square beam from a to b"""
        a,b=np.array(a,float),np.array(b,float); d=b-a; l=np.linalg.norm(d); d/=l; u=np.array([0,1.,0]) if abs(d[1])<.95 else np.array([1.,0,0]); e=np.cross(u,d); e/=np.linalg.norm(e); f=np.cross(d,e); h=h or w; s.beam(a,b,w,h); h2=np.array([w,h,l])/2; bb=min(bev,w*.3,h*.3)
        return s.add(BP*(h2-bb*BM),BN,BF,c,zone,np.stack([e,f,d],1),(a+b)/2)
    def ext(s,poly,t,c,ax='z',b=.1,at=(0,0,0),zone='R',T=None):
        """polygon (x,y), counter clockwise or not, thickness t, small bevel; polygon must be star shaped from its middle or convex"""
        p=np.array(poly,float); A=.5*np.sum(p[:,0]*np.roll(p[:,1],-1)-np.roll(p[:,0],-1)*p[:,1]); p=p if A>0 else p[::-1]; n=len(p); d=np.roll(p,-1,0)-p; d/=np.linalg.norm(d,axis=1,keepdims=True); no=np.stack([d[:,1],-d[:,0]],1); m=no+np.roll(no,1,0); m/=np.maximum((m*no).sum(1,keepdims=True),.3); q=p-m*b; R={'z':np.eye(3),'x':np.array([[0,0,1],[0,1,0],[-1,0,0.]]).T if False else np.array([[0,0,1.],[0,1,0],[1,0,0]]),'y':np.array([[1,0,0],[0,0,1],[0,1,0.]])}[ax]; R=R if T is None else np.asarray(T)@R; lo,hi=p.min(0),p.max(0); s.solid(1,R@np.r_[(lo+hi)/2,0]+np.asarray(at,float),R*[1,1,np.linalg.det(R)],np.r_[hi-lo,t])
        k=np.arange(n); j=(k+1)%n
        for sg in(-1,1):
            V=np.c_[q,np.full(n,sg*t/2)]; tr=tri2(q); s.add(V,np.tile([0,0,sg],(n,1)),tr,c,zone,R,at)
            for i in range(n):
                i2=(i+1)%n; V=[(*q[i],sg*t/2),(*q[i2],sg*t/2),(*p[i],sg*(t/2-b)),(*p[i2],sg*(t/2-b))]; s.add(V,[(0,0,sg)]*2+[(*no[i],0)]*2,[(0,1,3),(0,3,2)],c,zone,R,at)
        V=np.concatenate([np.stack([np.r_[p[i],-(t/2-b)],np.r_[p[(i+1)%n],-(t/2-b)],np.r_[p[(i+1)%n],t/2-b],np.r_[p[i],t/2-b]]) for i in range(n)]); s.add(V,np.repeat(np.c_[no,0*k],4,0),np.concatenate([[(4*i,4*i+1,4*i+2),(4*i,4*i+2,4*i+3)] for i in range(n)]),c,zone,R,at); return s
    def sheet(s,P,c,zone='R',double=False):
        """grid of points rows x cols x 3"""
        r,k,_=P.shape; du=np.gradient(P,axis=1); dv=np.gradient(P,axis=0); n=np.cross(dv,du); n/=np.maximum(np.linalg.norm(n,axis=2,keepdims=True),1e-9); i=np.arange(r*k).reshape(r,k); a,b,d,e=i[:-1,:-1].ravel(),i[:-1,1:].ravel(),i[1:,:-1].ravel(),i[1:,1:].ravel(); F=np.concatenate([np.stack([a,b,e],1),np.stack([a,e,d],1)]); c=c.reshape(-1,3) if isinstance(c,np.ndarray) and c.ndim==3 else c
        s.add(P.reshape(-1,3),n.reshape(-1,3),F,c,zone)
        if double: s.add(P.reshape(-1,3)-n.reshape(-1,3)*.02,-n.reshape(-1,3),F,c,zone)
        return s
    def rock(s,x,y,z,sx,sy,sz,c,seed=0,sub=2,rough=.22,flat=.25,zone='R',snow=None):
        V,F=ico(sub); r=np.random.default_rng(seed); q=1+0*V[:,0]
        for k in range(9): d=r.normal(size=3); d/=np.linalg.norm(d); h=r.uniform(.62,.95); p=V@d; q=np.minimum(q,np.where(p>h*.9,h/np.maximum(p,.01)*1.0,9)) # cut planes
        for k in range(5): d=r.normal(size=3)*1.6; q=q+rough*.22*np.sin(V@d*2.2+r.uniform(0,6))
        P=V*q[:,None]; P[:,1]=np.maximum(P[:,1],-flat); P=P*[sx/2,sy/(1+flat),sz/2]; P[:,1]-=P[:,1].min()
        n=np.zeros_like(P); f=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]])
        for i in range(3): np.add.at(n,F[:,i],f)
        n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9); n=n if (n*(P-P.mean(0))).sum(1).mean()>0 else -n; base=H(c)*(.86+.2*np.clip(P[:,1]/sy,0,1)+.05*np.sin(P@[1.1,2.3,1.7]))[:,None]
        if snow: k=np.clip((n[:,1]-.45)/.25,0,1)[:,None]; base=base*(1-k)+H(snow)*k
        s.solid(3,(x,y+sy/2,z),np.eye(3),(sx,sy,sz)); return s.add(P,n,F,np.clip(base,0,1),zone,None,(x,y,z))
    def merge(s,o,at=(0,0,0),r=0,zone=None):
        T=Ry(r); s.S+=[(k,T@a+at,T@R,q) for k,a,R,q in o.S]
        for z,l in o.z.items():
            for V,N,F,c in l: s.z.setdefault(zone or z,[]).append((V@T.T+at,N@T.T,F,c))
        return s
    def load(s,file,name,off=(0,0,0),only=None):
        glb.D='/root/mp/glb/'; o,j=glb.load(file); mats={n.get('name'):j['meshes'][n['mesh']]['primitives'][0].get('material') for n in j['nodes'] if 'mesh' in n}
        for k,(v,n,f,_) in o.items():
            if not k.startswith(name+'_') or(only and k.split('_')[1] not in only): continue
            q=k.split('_')[1]; m=mats[k]; c=j['materials'][m]['pbrMetallicRoughness'].get('baseColorFactor',[1,1,1,1])[:3] if m is not None else [1,1,1]; s.add(v,n,f,np.array(c,float)**(1/2.2),'P' if q=='Paint' else 'G' if q=='Lamp' else 'R',None,off); z_='P' if q=='Paint' else 'G' if q=='Lamp' else 'R'; s.z[z_]+=[(a,b,e,g) for a,b,e,g in fixer.split(*s.z[z_].pop())]; s.loaded=True
        return s
    def tris(s): return sum(len(f) for l in s.z.values() for _,_,f,_ in l)
    def done(s,dist=4.2,k=.5,rays=48):
        """zones -> (points, normals, triangles, colours), welded, with soft shadows baked in"""
        s.moved=fixer.apart(s.z) if s.fix else 0; out={}
        for z,l in s.z.items():
            o=0; V=[];N=[];F=[];C=[]
            for v,n,f,c in l: V.append(v);N.append(n);F.append(f+o);C.append(c);o+=len(v)
            V,N,F,C=map(np.concatenate,(V,N,F,C)); key=np.c_[np.round(V*200),np.round(N*60),np.round(C*120)].astype(np.int64); _,a,b=np.unique(key,axis=0,return_index=True,return_inverse=True); out[z]=[V[a],N[a],b.reshape(-1)[F],C[a].copy()]
        if s.ao:
            T=np.ascontiguousarray(np.concatenate([o[0][o[2]].reshape(-1,3) for o in out.values()]),np.float32); lo=min(o[0][:,1].min() for o in out.values())
            for z,o in out.items():
                if z=='G': continue
                q=np.zeros(len(o[0]),np.float32); P,N=np.ascontiguousarray(o[0],np.float32),np.ascontiguousarray(o[1],np.float32); L.ao(fp(T),len(T)//3,fp(P),fp(N),len(P),ctypes.c_float(dist),ctypes.c_float(lo-.02 if s.ground else -1e5),rays,fp(q)); o[3]=np.clip(o[3]*(1-k*np.clip(q,0,1))[:,None]**1.15,0,1)
        s.back=fixer.backs(out,far=s.far) if s.fix else 0; return out
def ico(n):
    t=(1+5**.5)/2; V=[(-1,t,0),(1,t,0),(-1,-t,0),(1,-t,0),(0,-1,t),(0,1,t),(0,-1,-t),(0,1,-t),(t,0,-1),(t,0,1),(-t,0,-1),(-t,0,1)]; F=[(0,11,5),(0,5,1),(0,1,7),(0,7,10),(0,10,11),(1,5,9),(5,11,4),(11,10,2),(10,7,6),(7,1,8),(3,9,4),(3,4,2),(3,2,6),(3,6,8),(3,8,9),(4,9,5),(2,4,11),(6,2,10),(8,6,7),(9,8,1)]
    V=[np.array(v)/np.linalg.norm(v) for v in V]
    for _ in range(n):
        d={}; G=[]
        def mid(a,b):
            k=(min(a,b),max(a,b))
            if k not in d: v=V[a]+V[b]; V.append(v/np.linalg.norm(v)); d[k]=len(V)-1
            return d[k]
        for a,b,c in F: x,y,z=mid(a,b),mid(b,c),mid(c,a); G+=[(a,x,z),(b,y,x),(c,z,y),(x,y,z)]
        F=G
    return np.array(V),np.array(F)
def tri2(p):
    """ear clipping, counter clockwise"""
    p=np.asarray(p); I=list(range(len(p))); T=[]; cr=lambda a,b,c:(p[b][0]-p[a][0])*(p[c][1]-p[a][1])-(p[b][1]-p[a][1])*(p[c][0]-p[a][0]); g=0
    while len(I)>3 and g<9999:
        g+=1
        for i in range(len(I)):
            a,b,c=I[i-1],I[i],I[(i+1)%len(I)]
            if cr(a,b,c)<=1e-12: continue
            if any(cr(a,b,q)>=-1e-12 and cr(b,c,q)>=-1e-12 and cr(c,a,q)>=-1e-12 for q in I if q not in(a,b,c)): continue
            T.append((a,b,c)); I.pop(i); break
        else: T.append((I[0],I[1],I[2])); I.pop(1)
    T.append(tuple(I)); return np.array(T)
