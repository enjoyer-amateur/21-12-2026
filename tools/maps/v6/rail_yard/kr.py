"""Building kit of the Rail Yard: walls with real window openings and arches, roofs, windows, few triangles, soft shadows baked in.
B collects the picture (zones) and, in P, the hull parts (kit.py boxes) for walking; build.py writes both (models.pkl, hull.pkl)."""
import sys; sys.path.insert(0,'/root/mp')
import numpy as np, math, ctypes
from ml import M, H, Rx, Ry, Rz, L as LIB, fp, tri2, ico
import kit as K
from terra import value
A=lambda *p:np.array(p,float)
def sh(c,f): return np.clip(H(c)*f,0,1)
def mixc(a,b,t): return H(a)*(1-t)+H(b)*t
rng=np.random.default_rng
class B(M):
    fix=False
    def __init__(s,ground=True,ao=True): super().__init__(ground,ao); s.P=[]; s.soft=None
    def soften(s):
        """geometry added to this one is never solid (braces, trusses, plants)"""
        if s.soft is None: s.soft=B()
        return s.soft
    # --- hull -------------------------------------------------------------------------------------------
    def hp(s,x,y,z,w,h,d,r=0,c='brick'): s.P.append(K.box(x,z,w,d,h,c,y,r)); return s
    # --- few triangle shapes ----------------------------------------------------------------------------
    def quad(s,p,c,zone='R',two=False,n=None):
        """four corners in a row, colour one or four"""
        p=np.array(p,float); q=np.cross(p[1]-p[0],p[2]-p[0]); q/=max(np.linalg.norm(q),1e-9); q=q if n is None or q@A(*n)>0 else -q; c=np.array(c) if isinstance(c,(list,np.ndarray)) and np.ndim(c)==2 else c; s.add(p,np.repeat(q[None],4,0),[(0,1,2),(0,2,3)],c,zone)
        if two: s.add(p-q*.02,np.repeat(-q[None],4,0),[(0,1,2),(0,2,3)],c,zone)
        return s
    def b(s,x,y,z,w,h,d,c,zone='R',T=None,r=0,skip='',top=None):
        """plain box, 12 triangles or less. skip: letters of the sides that nobody sees (b bottom t top n -z s +z w -x e +x); top: other colour above"""
        T=Ry(r) if T is None else T; at=A(x,y+h/2,z); h2=A(w,h,d)/2; c=H(c) if isinstance(c,str) else np.asarray(c,float)
        for k,a,sg in(('b',1,-1),('t',1,1),('n',2,-1),('s',2,1),('w',0,-1),('e',0,1)):
            if k in skip: continue
            u,v=(a+1)%3,(a+2)%3; P=[]
            for i,j in((-1,-1),(1,-1),(1,1),(-1,1)): q=np.zeros(3); q[a]=sg; q[u]=i; q[v]=j; P.append(T@(q*h2)+at)
            n=np.zeros(3); n[a]=sg; s.add(P,np.repeat((T@n)[None],4,0),[(0,1,2),(0,2,3)],H(top) if k=='t' and top is not None else c,zone)
        return s
    def beam4(s,a,b,w,h,c,zone='R',ends=False,up=None):
        """square bar between two points without ends: 8 triangles"""
        a,b=A(*a),A(*b); d=b-a; l=np.linalg.norm(d); d/=l; u=A(0,1,0) if up is None else A(*up); u=u if abs(d@u)<.95 else A(1,0,0); e=np.cross(u,d); e/=np.linalg.norm(e); f=np.cross(d,e); T=np.stack([e,f,d],1); m=(a+b)/2; return s.b(m[0],m[1]-h/2,m[2],w,h,l,c,zone,T,skip='' if ends else 'ns')
    def rod(s,pts,r,c,n=6,zone='R',cap=False):
        p=[A(*q) for q in pts]; return s.tube(p,r,c,n,zone,cap)
    def prof(s,poly,z0,z1,c,zone='R',ax='z',at=(0,0,0),T=None,caps=True,nz=1,cc=None):
        """extruded outline (x,y) counter clockwise from z0 to z1, flat sides; ax x: along x (outline is z,y)"""
        p=np.array(poly,float); ar=.5*np.sum(p[:,0]*np.roll(p[:,1],-1)-np.roll(p[:,0],-1)*p[:,1]); p=p if ar>0 else p[::-1]; R=np.eye(3) if ax=='z' else np.array([[0,0,1.],[0,1,0],[-1,0,0]]).T if 0 else (np.array([[0,0,1.],[0,1,0],[1,0,0]]) if ax=='x' else np.eye(3)); R=R if T is None else np.asarray(T)@R; Z=np.linspace(z0,z1,nz+1)
        for i in range(len(p)):
            a,b=p[i],p[(i+1)%len(p)]; d=b-a; n=A(d[1],-d[0],0); l=np.linalg.norm(n)
            if l<1e-6: continue
            V=np.array([[a[0],a[1],z] for z in Z]+[[b[0],b[1],z] for z in Z]); F=[]
            for k in range(nz): F+=[(k,k+1,k+nz+2),(k,k+nz+2,k+nz+1)]
            s.add(V,np.repeat((n/l)[None],len(V),0),F,c if cc is None else cc[i%len(cc)],zone,R,at)
        if caps:
            t=tri2(p)
            for z,g in((z0,-1),(z1,1)): s.add(np.c_[p,np.full(len(p),z)],np.tile([0,0,g],(len(p),1)),t,c,zone,R,at)
        return s
    def face(s,o,U,V,lu,lv,c,zone='R',step=5,holes=(),dirt=.0,noise=.05,seed=1,cell=None,n=None,topc=None,cut=()):
        """gridded wall plane from corner o along U and V with rectangular holes (u0,u1,v0,v1). cell=(cu,cv): own tone for every cell (stones, planks)"""
        o,U,V=A(*o),A(*U),A(*V); n=np.cross(U,V) if n is None else A(*n); n=n/np.linalg.norm(n); c=H(c) if isinstance(c,str) else np.asarray(c,float)
        su,sv=cell if cell else (step,step)
        gu=set(np.round(np.linspace(0,lu,max(1,round(lu/su))+1),3))|{round(v,3) for h in holes for v in h[:2]}; gv=set(np.round(np.linspace(0,lv,max(1,round(lv/sv))+1),3))|{round(v,3) for h in holes for v in h[2:4]}|set(cut)
        def thin(g,keep): # no slivers beside the edges of openings
            g=sorted(v for v in g if -1e-6<=v<=max(keep)+2e-3); return [v for v in g if v in keep or min(abs(v-k) for k in keep)>.34*min(step,3)] if not cell else g
        gu=thin(gu,{0.,round(float(lu),3)}|{round(v,3) for h in holes for v in h[:2]}); gv=thin(gv,{0.,round(float(lv),3)}|{round(v,3) for h in holes for v in h[2:4]}|set(cut)); gu,gv=np.array([min(v,lu) for v in gu if v<=lu+2e-3]),np.array([min(v,lv) for v in gv if v<=lv+2e-3]); r=rng(seed)
        inh=lambda a,b:any(h[0]<a<h[1] and h[2]<b<h[3] for h in holes)
        if cell:
            P=[];C=[];F=[]
            for j in range(len(gv)-1):
                for i in range(len(gu)-1):
                    if inh((gu[i]+gu[i+1])/2,(gv[j]+gv[j+1])/2): continue
                    k=len(P); P+=[o+U*a+V*b for a,b in((gu[i],gv[j]),(gu[i+1],gv[j]),(gu[i+1],gv[j+1]),(gu[i],gv[j+1]))]; t=1+r.uniform(-1,1)*noise*2.2; q=c*t*(1+r.uniform(-.02,.02,3)); C+=[q*(1-dirt*math.exp(-gv[j]/1.6))]*2+[q*(1-dirt*math.exp(-gv[j+1]/1.6))]*2; F+=[(k,k+1,k+2),(k,k+2,k+3)]
            if P: s.add(np.array(P),np.repeat(n[None],len(P),0),F,np.clip(np.array(C),0,1),zone)
            return s
        a,b=np.meshgrid(gu,gv); P=o+a[...,None]*U+b[...,None]*V; w=1+noise*value(a+seed*31,b*1.0+seed*17,9,seed)+noise*.8*value(a+seed*7,b*.5,3.1,seed+1); w=w*(1-dirt*np.exp(-b/1.8)); C=np.clip(c*w[...,None],0,1); m=len(gu); F=[]
        if topc is not None: t=np.clip((b/lv-.0),0,1)[...,None]; C=C*(1-t)+np.clip(H(topc)*w[...,None],0,1)*t
        for j in range(len(gv)-1):
            for i in range(m-1):
                if not inh((gu[i]+gu[i+1])/2,(gv[j]+gv[j+1])/2): k=j*m+i; F+=[(k,k+1,k+m+1),(k,k+m+1,k+m)]
        if F: used,inv=np.unique(np.array(F),return_inverse=True); s.add(P.reshape(-1,3)[used],np.repeat(n[None],len(used),0),inv.reshape(-1,3),C.reshape(-1,3)[used],zone)
        return s
    def floor(s,x0,z0,x1,z1,y,c,zone='R',step=6,holes=(),**k):
        """floor/roof plane looking up; holes in x,z"""
        return s.face((x0,y,z0),(1,0,0),(0,0,1),x1-x0,z1-z0,c,zone,step,[(a-x0,b-x0,e-z0,f-z0) for a,b,e,f in holes],n=(0,1,0),**k)
    # --- walls ------------------------------------------------------------------------------------------
    def wall(s,x,z,r,w,h,t,holes=(),c='#a55f48',zone='B',ci=None,zi=None,y=0,step=5,dirt=.22,noise=.06,seed=1,hull=True,ends=False,top=True,solid=(),lower=None,inner=True,rc=None,cell=None):
        """wall along local x, outside = local +z, middle at (x,z), turned by r. holes (u0,u1,v0,v1[,arch 0..1]) u from the middle; solid: numbers of the holes that stay closed for people and bullets (glass). lower=(height,colour) painted base inside"""
        T=Ry(r); at=A(x,y,z); W=lambda u,v,q:T@A(u,v,q)+at; ex,ey,ez=T@A(1,0,0),A(0,1,0),T@A(0,0,1); ci=ci or c; zi=zi or zone; rc=rc or c; hs=[(a[0]+w/2,a[1]+w/2,a[2],a[3]) for a in holes]
        s.face(W(-w/2,0,t/2),ex,ey,w,h,c,zone,step,hs,dirt,noise,seed,n=ez,cell=cell)
        if inner:
            if lower: q=lower[0]; s.face(W(-w/2,0,-t/2),ex,ey,w,q,lower[1],zi,step,[a[:3]+(min(a[3],q),) for a in hs if a[2]<q],dirt*.6,noise,seed+3,n=-ez); s.face(W(-w/2,q,-t/2),ex,ey,w,h-q,ci,zi,step,[(a[0],a[1],max(a[2]-q,0),a[3]-q) for a in hs if a[3]>q],0,noise,seed+4,n=-ez)
            else: s.face(W(-w/2,0,-t/2),ex,ey,w,h,ci,zi,step,hs,dirt*.6,noise,seed+3,n=-ez)
        for a in holes:
            u0,u1,v0,v1=a[:4]; ar=a[4] if len(a)>4 else 0; m=(u0+u1)/2; hw=(u1-u0)/2; rise=hw*ar; vs=v1-rise; q=t/2
            for u,nn in((u0,ex),(u1,-ex)): s.quad([W(u,v0,-q),W(u,v0,q),W(u,vs,q),W(u,vs,-q)],rc,zone,n=nn)
            if v0>.05: s.quad([W(u0,v0,-q),W(u1,v0,-q),W(u1,v0,q),W(u0,v0,q)],sh(rc,1.12) if not isinstance(rc,str) else sh(rc,1.12),'C',n=(0,1,0))
            if not ar: s.quad([W(u0,v1,-q),W(u1,v1,-q),W(u1,v1,q),W(u0,v1,q)],sh(rc,.7),zone,n=(0,-1,0)); continue
            k=8 if hw>3 else 6; E=[(m-hw*math.cos(math.pi*i/k),vs+rise*math.sin(math.pi*i/k)) for i in range(k+1)]; cl=sh(c,.98)
            for (a0,b0),(a1,b1) in zip(E,E[1:]):
                s.quad([W(a0,b0,q),W(a1,b1,q),W(a1,v1,q),W(a0,v1,q)],cl,zone,n=ez); s.quad([W(a0,b0,-q),W(a1,b1,-q),W(a1,v1,-q),W(a0,v1,-q)],sh(ci,.98),zi,n=-ez)
                g=T@A(m-(a0+a1)/2,vs-(b0+b1)/2,0); s.quad([W(a0,b0,-q),W(a1,b1,-q),W(a1,b1,q),W(a0,b0,q)],sh(rc,.8),zone,n=g)
        if top: s.quad([W(-w/2,h,-t/2),W(w/2,h,-t/2),W(w/2,h,t/2),W(-w/2,h,t/2)],c,zone,n=(0,1,0))
        if ends:
            for e in(-1,1): s.face(W(e*w/2,0,-t/2),ez,ey,t,h,c,zone,step,(),dirt,noise,seed+5,n=ex*e)
        if hull:
            H_=[a for i,a in enumerate(holes) if i not in solid]; cu=sorted({-w/2,w/2,*[v for a in H_ for v in a[:2]]}); run=None
            for a,b in zip(cu,cu[1:]):
                m=(a+b)/2; hh=sorted((q[2],q[3]) for q in H_ if q[0]<m<q[1]); v=0
                for v0,v1 in hh+[(h,h)]:
                    if v0-v>.05: p=W(m,v,0); s.hp(p[0],p[1],p[2],b-a,v0-v,t,r)
                    v=v1
        return s
    def window(s,x,z,r,hole,t,y=0,c='#3e4a4c',nu=3,nv=4,glass='#5d7d8c',open_=0,back=.0,w=.2,sill=True,sc='#c9bfae'):
        """steel or wooden frame in a hole; open_: lowest part without glass, up to this height over the sill"""
        T=Ry(r); at=A(x,y,z); W=lambda u,v,q:T@A(u,v,q-back)+at; u0,u1,v0,v1=hole[:4]; ar=hole[4] if len(hole)>4 else 0; rise=(u1-u0)/2*ar; g0=v0+open_
        for u in(u0+.12,u1-.12): s.beam4(W(u,v0,0),W(u,v1-rise,0),.28,.34,c,'M')
        for v in(v0+.12,v1-.12): s.beam4(W(u0,v,0),W(u1,v,0),.34,.28,c,'M')
        for i in range(1,nu): u=u0+(u1-u0)*i/nu; s.beam4(W(u,g0,0),W(u,v1,0),w,.22,c,'M')
        for i in range(0 if open_ else 1,nv): v=g0+(v1-g0)*i/nv; s.beam4(W(u0,v,0),W(u1,v,0),.22,w if i or not open_ else .3,c,'M')
        if glass:
            for g in(-1,1): s.quad([W(u0,g0,g*.05),W(u1,g0,g*.05),W(u1,v1,g*.05),W(u0,v1,g*.05)],glass,'V',n=T@A(0,0,g))
        if glass and open_: p=W((u0+u1)/2,g0,0); s.hp(p[0],p[1],p[2],u1-u0,v1-g0,t,r)
        if sill: p=W((u0+u1)/2,v0-.4,t/2+.15+back); s.b(*p,u1-u0+.7,.42,.75,sc,'C',T)
        return s
    def archring(s,x,z,r,hole,t,c,zone='C',y=0,wd=.8,out=.12,n=9,key=True):
        """stones round an arch, standing out"""
        T=Ry(r); at=A(x,y,z); u0,u1,v0,v1=hole[:4]; ar=hole[4]; hw=(u1-u0)/2; m=(u0+u1)/2; rise=hw*ar; vs=v1-rise; q=t/2+out
        for i in range(n):
            a0,a1=math.pi*i/n,math.pi*(i+1)/n; k=1.35 if key and i==n//2 else 1; f=lambda a,e:(m-(hw+e)*math.cos(a),vs+(rise+e)*math.sin(a)); p=[f(a0,0),f(a1,0),f(a1,wd*k),f(a0,wd*k)]; V=[T@A(u,v,q+(.08 if k>1 else 0))+at for u,v in p]; cc=sh(c,.94+.12*((i*5)%3)/2); s.quad(V,cc,zone,n=T@A(0,0,1))
            for (i0,i1),nn in zip(((3,2),(0,1)),(1,-1)):
                e=[V[i0],V[i1],V[i1]-T@A(0,0,out),V[i0]-T@A(0,0,out)]; am=(a0+a1)/2; s.quad(e,sh(cc,.8),zone,n=T@A(-math.cos(am)*nn,math.sin(am)*nn,0))
        return s
    # --- roofs ------------------------------------------------------------------------------------------
    def gable(s,x,z,y,w,d,rise,over=1.2,th=.5,c='#6b4a40',zone='H',r=0,wallc=None,wz='B',t=.9,trim='#e8e0cf',rows=6,end=1.0):
        """pitched roof, ridge along local x. w,d = walls; wallc: gable walls too"""
        T=Ry(r); at=A(x,y,z); W=lambda a,b,q:T@A(a,b,q)+at; k=rise/(d/2); L_=w/2+end; e=d/2+over; ye=-over*k
        for g in(-1,1):
            U=T@A(1,0,0); V=T@A(0,rise-ye,-g*e); l=np.linalg.norm(V); n=T@A(0,e,g*(rise-ye)); s.face(W(-L_,ye+th,g*e),U,V/l,2*L_,l,c,zone,n=n,cell=(7,l/rows),noise=.05,seed=int(3+g+x)&7); s.quad([W(-L_,ye,g*e),W(L_,ye,g*e),W(L_,rise,0),W(-L_,rise,0)],sh(trim,.62),'W',n=-n)
            s.quad([W(-L_,ye,g*e),W(L_,ye,g*e),W(L_,ye+th,g*e),W(-L_,ye+th,g*e)],trim,'R',n=T@A(0,0,g))
            for q in(-1,1): s.beam4(W(q*(L_-.12),ye+th*.35,g*e),W(q*(L_-.12),rise+th*.35,0),.34,th*1.7,trim,'R')
            s.rod([W(-L_,ye+th*.4,g*(e+.28)),W(L_,ye+th*.4,g*(e+.28))],.24,'#59626e',6,'M')
        s.b(*W(0,rise+th-.12,0),2*L_,.34,.8,sh(c,.8),zone,T)
        if wallc:
            for q in(-1,1):
                P=[W(q*w/2,0,-d/2),W(q*w/2,0,d/2),W(q*w/2,rise,0)]; s.add(np.array(P),np.repeat((T@A(q,0,0))[None],3,0),[(0,1,2)],wallc,wz); P=[p-T@A(q*t,0,0) for p in P]; s.add(np.array(P),np.repeat((T@A(-q,0,0))[None],3,0),[(0,1,2)],wallc,wz)
        return s
    def hip(s,x,z,y,w,d,rise,over=2,th=.45,c='#5a5f6b',zone='H',trim='#e8e0cf',rows=5,soff='#8d7a62'):
        a,b=w/2+over,d/2+over; rd=max(a-b,0); rz=max(b-a,0); y0=y; R=[(-rd,-rz),(rd,rz)] if rd or rz else [(0,0),(0,0)]; E=[(-a,-b),(a,-b),(a,b),(-a,b)]; tp={0:((-rd,-rz),(rd,-rz)),1:((rd,-rz),(rd,rz)),2:((rd,rz),(-rd,rz)),3:((-rd,rz),(-rd,-rz))}
        for i in range(4):
            p,q=E[i],E[(i+1)%4]; u,v=tp[i]; P0,P1=A(x+p[0],y0+th,z+p[1]),A(x+q[0],y0+th,z+q[1]); Q0,Q1=A(x+u[0],y0+th+rise,z+u[1]),A(x+v[0],y0+th+rise,z+v[1])
            for k in range(rows):
                t0,t1=k/rows,(k+1)/rows; cc=sh(c,1+.07*((k*2+i)%3-1)); pr=[P0+(Q0-P0)*t0,P1+(Q1-P1)*t0,P1+(Q1-P1)*t1,P0+(Q0-P0)*t1]; m=(p[0]+q[0])/2,(p[1]+q[1])/2; s.quad(pr,cc,zone,n=(m[0],3,m[1]))
            s.quad([P0,P1,P1-A(0,th,0),P0-A(0,th,0)],trim,'R',n=(p[0]+q[0],0,p[1]+q[1])); s.beam4(P0,Q0,.45,.3,sh(c,.75),zone)
        s.quad([(x-a,y0,z-b),(x+a,y0,z-b),(x+a,y0,z+b),(x-a,y0,z+b)],soff,'W',n=(0,-1,0)); s.b(x,y0+th+rise-.1,z,2*rd+.6,.4,2*rz+.6,sh(c,.75),zone); return s
    # --- finish -----------------------------------------------------------------------------------------
    def bake(s,floor=0.,dist=4.6,k=.52,rays=40,lo=.0):
        out={}
        for z,l in s.z.items():
            o=0; V=[];N=[];F=[];C=[]
            for v,n,f,c in l: V.append(v);N.append(n);F.append(np.asarray(f)+o);C.append(c);o+=len(v)
            V,N,F,C=map(np.concatenate,(V,N,F,C)); a=np.linalg.norm(np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]),axis=1)>1e-5; F=F[a]; key=np.c_[np.round(V*200),np.round(N*60),np.round(C*120)].astype(np.int64); _,a,b=np.unique(key,axis=0,return_index=True,return_inverse=True); F=b.reshape(-1)[F]; u,i=np.unique(F,return_inverse=True); out[z]=[V[a][u],N[a][u],i.reshape(-1,3),C[a][u].copy()]
        if s.ao:
            T=np.ascontiguousarray(np.concatenate([o[0][o[2]].reshape(-1,3) for o in out.values()]),np.float32)
            for z,o in out.items():
                if z=='G': continue
                q=np.zeros(len(o[0]),np.float32); P,N=np.ascontiguousarray(o[0],np.float32),np.ascontiguousarray(o[1],np.float32); LIB.ao(fp(T),len(T)//3,fp(P),fp(N),len(P),ctypes.c_float(dist),ctypes.c_float(floor if floor is not None else -1e5),rays,fp(q)); o[3]=np.clip(o[3]*np.maximum(1-k*np.clip(q,0,1),lo)[:,None]**1.15,0,1)
        return {z:tuple(o) for z,o in out.items()}
def smooth(t): t=np.clip(t,0,1); return t*t*(3-2*t)
