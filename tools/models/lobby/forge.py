"""Modelling kit on Blender: panels and metal that wrap round corners and balls, lofts, frames, gems. y up, front +Z.
Zones: Stone, Metal, Glow, Gem, Pearl (shimmering)."""
import sys; sys.path.insert(0,'/root/mp'); sys.path.insert(0,'/root/lb')
import bpy, bmesh, numpy as np, math
from mathutils import Vector
from audit import tr
A=lambda *p:np.array(p,float)
def H(h): h=h.lstrip('#'); return np.array([int(h[i:i+2],16)/255 for i in(0,2,4)])
def Rx(d): a=math.radians(d); c,s=math.cos(a),math.sin(a); return np.array([[1,0,0],[0,c,-s],[0,s,c]])
def Ry(d): a=math.radians(d); c,s=math.cos(a),math.sin(a); return np.array([[c,0,s],[0,1,0],[-s,0,c]])
def Rz(d): a=math.radians(d); c,s=math.cos(a),math.sin(a); return np.array([[c,-s,0],[s,c,0],[0,0,1]])
CELL=5.0
LIT=('Ring','Stone','Metal','Wood','Plain','Cloth','Roof','Gold','Leaf')
HQ=False
class Part:
    def __init__(s): s.L=[]; s.B=[]
    def put(s,bm,zone,col,bevel=.05,seg=2,flat=False,T=None,at=None,edge=1.32,ang=28,tint=None,grid=True,nrm=None,inward=False):
        seg=1 if not HQ else seg
        """bmesh -> bevelled mesh, kept as triangles with corner normals. bevel faces get a lighter colour (worn edges)"""
        bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-4); bmesh.ops.dissolve_degenerate(bm,edges=bm.edges,dist=1e-4); bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
        if grid and zone in LIT and not flat: # a grid, so that the soft shadows are smooth
            co=np.array([v.co[:] for v in bm.verts]); lo,hi=co.min(0),co.max(0)
            for ax in range(3):
                no=[0,0,0]; no[ax]=1
                for q in np.arange(math.ceil((lo[ax]+.12)/CELL),math.floor((hi[ax]-.12)/CELL)+1)*CELL: bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=[q*(ax==k) for k in range(3)],plane_no=no,dist=.02)
        me=bpy.data.meshes.new('m'); bm.to_mesh(me); bm.free(); me.materials.append(MA); me.materials.append(MB); ob=bpy.data.objects.new('o',me); bpy.context.collection.objects.link(ob)
        me.polygons.foreach_set('use_smooth',[not flat]*len(me.polygons))
        if bevel:
            m=ob.modifiers.new('b','BEVEL'); m.width=bevel; m.segments=seg; m.limit_method='ANGLE'; m.angle_limit=math.radians(ang); m.material=1; m.use_clamp_overlap=True; m.miter_outer='MITER_ARC' if seg>1 else 'MITER_SHARP'
        if not flat:
            m=ob.modifiers.new('w','WEIGHTED_NORMAL'); m.weight=100; m.keep_sharp=False
        dg=bpy.context.evaluated_depsgraph_get(); e=ob.evaluated_get(dg).to_mesh(); e.calc_loop_triangles(); n=len(e.loop_triangles)
        V=np.empty(len(e.vertices)*3); e.vertices.foreach_get('co',V); V=V.reshape(-1,3); tv=np.empty(n*3,int); e.loop_triangles.foreach_get('vertices',tv); tl=np.empty(n*3,int); e.loop_triangles.foreach_get('loops',tl)
        N=np.empty(len(e.loops)*3); e.corner_normals.foreach_get('vector',N); N=N.reshape(-1,3); mi=np.empty(n,int); e.loop_triangles.foreach_get('material_index',mi); P=V[tv].reshape(-1,3,3); N=N[tl].reshape(-1,3,3)
        ob.evaluated_get(dg).to_mesh_clear(); bpy.data.objects.remove(ob); bpy.data.meshes.remove(me)
        if flat: q=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]); q/=np.maximum(np.linalg.norm(q,axis=1,keepdims=True),1e-12); N=np.repeat(q[:,None],3,1)
        if inward: # looks to the middle axis
            q=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]); m=P.mean(1); w=(q*m*[1,0,1]).sum(1)>0; P=P.copy(); P[w]=P[w][:,::-1]; q=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]); q/=np.maximum(np.linalg.norm(q,axis=1,keepdims=True),1e-12); N=np.repeat(q[:,None],3,1)
        if nrm is not None: # round things get the true normal of the round shape
            q=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]); q/=np.maximum(np.linalg.norm(q,axis=1,keepdims=True),1e-12); n_=nrm(P); f=(q[:,None]*n_).sum(2).mean(1); N=np.where((f>.9)[:,None,None],n_,np.where((f<-.9)[:,None,None],-n_,N))
        if T is not None: T=np.asarray(T); P=P@T.T; N=N@T.T
        if at is not None: P=P+np.asarray(at)
        C=np.broadcast_to(H(col) if isinstance(col,str) else col,P.shape).copy()
        if bevel and edge!=1: C[mi==1]=np.clip(C[mi==1]*edge+.02,0,1)
        if tint is not None: C=np.clip(tint(P,C),0,1)
        a=np.linalg.norm(np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]),axis=1)>1e-7
        s.L.append((zone,P[a],N[a],C[a])); return s
    def box(s,x,y,z,w,h,d,zone,col,bevel=.15,T=None,solid=False,**k):
        """x, z middle, y bottom"""
        bm=bmesh.new(); v=[bm.verts.new((sx*w/2,sy*h/2,sz*d/2)) for sx in(-1,1) for sy in(-1,1) for sz in(-1,1)]
        for f in((0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)): bm.faces.new([v[i] for i in f])
        if solid: s.block(x,y,z,w,h,d,T)
        return s.put(bm,zone,col,min(bevel,.45*min(w,h,d)),T=T,at=(x,y+h/2,z),**k)
    def block(s,x,y,z,w,h,d,T=None): s.B.append((x,y+h/2,z,w,h,d,T)); return s
    def band(s,P,n0,n1,z0,z1,zone,col,bevel=.12,closed=False,T=None,at=None,**k):
        """strip along a line (x,y): from n0 to n1 beside the line, from z0 to z1 deep. Arches, roofs, frames"""
        P=np.array(P,float); n=len(P); e=np.roll(P,-1,0)-P
        if not closed: e[-1]=e[-2]
        e/=np.linalg.norm(e,axis=1,keepdims=True); no=np.stack([-e[:,1],e[:,0]],1); pr=np.roll(no,1,0)
        if not closed: pr[0]=no[0]
        m=no+pr; m/=np.linalg.norm(m,axis=1,keepdims=True); m/=np.maximum((m*no).sum(1,keepdims=True),.35)
        R=[[A(*(p+q*n0),z0),A(*(p+q*n1),z0),A(*(p+q*n1),z1),A(*(p+q*n0),z1)] for p,q in zip(P,m)]
        return s.loft(R,zone,col,bevel,closed=closed,T=T,at=at,**k)
    def text(s,t,size,depth,zone,col,at=(0,0,0),T=None,bevel=.06,outline=None,space=1.06):
        """letters in the font of the HUD, standing, middle at 'at'"""
        def go(off_,ext,bv,z,c,zo):
            cu=bpy.data.curves.new('t','FONT'); cu.body=t; cu.font=FONT(); cu.size=size; cu.align_x='CENTER'; cu.align_y='CENTER'; cu.extrude=ext; cu.bevel_depth=bv; cu.bevel_resolution=0; cu.offset=off_; cu.resolution_u=3; cu.space_character=space; ob=bpy.data.objects.new('t',cu); bpy.context.collection.objects.link(ob)
            me=ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); bm=bmesh.new(); bm.from_mesh(me); bpy.data.objects.remove(ob); bpy.data.curves.remove(cu); bm.verts.ensure_lookup_table()
            for v in bm.verts: v.co.z+=z
            s.put(bm,zo,c,0,T=T,at=at,grid=False,edge=1)
        if outline: go(size*.045,depth*.34,0,-depth*.3,outline,'Plain')
        go(0,depth/2-bevel,bevel,0,col,zone); return s
    # shapes ------------------------------------------------------------------------------------
    def loft(s,rings,zone,col,bevel=.05,cap=(1,1),closed=False,ring=True,**k):
        bm=bmesh.new(); R=[[bm.verts.new(p) for p in r] for r in rings]; n=len(R[0]); m=len(R)
        for i in range(m if closed else m-1):
            for j in range(n if ring else n-1): bm.faces.new((R[i][j],R[i][(j+1)%n],R[(i+1)%m][(j+1)%n],R[(i+1)%m][j]))
        if not closed:
            if cap[0]: bm.faces.new(R[0])
            if cap[1]: bm.faces.new(R[-1])
        return s.put(bm,zone,col,bevel,**k)
    def slab(s,poly,t0,t1,zone,col,T=np.eye(3),at=(0,0,0),bevel=.05,**k):
        """any flat outline (x,y) from depth t0 to t1 along its z"""
        T=np.asarray(T); f=lambda z:[T@A(x,y,z)+A(*at) for x,y in poly]; return s.loft([f(t0),f(t1)],zone,col,bevel,**k)
    def wrap(s,poly,F,t,zone,col,o=0,bevel=.045,cs=(),ct=(),**k):
        """outline in surface coordinates (s,t) laid on the surface F(s,t,out), cut at every cs and ct so that it bends there; t thick"""
        bm=bmesh.new(); f=bm.faces.new([bm.verts.new((a,b,0)) for a,b in poly]); f.normal_update()
        for c in cs: bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=(c,0,0),plane_no=(1,0,0),dist=1e-5)
        for c in ct: bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=(0,c,0),plane_no=(0,1,0),dist=1e-5)
        V=[tuple(v.co) for v in bm.verts]; bm.verts.index_update(); fs=[[v.index for v in f.verts] for f in bm.faces]; bd=[(e.verts[0].index,e.verts[1].index) for e in bm.edges if e.is_boundary]; bm.free()
        bm=bmesh.new(); a=[bm.verts.new(F(x,y,o-.02)) for x,y,_ in V]; b=[bm.verts.new(F(x,y,o+t)) for x,y,_ in V]
        for q in fs: bm.faces.new([a[i] for i in q][::-1]); bm.faces.new([b[i] for i in q])
        for i,j in bd: bm.faces.new((a[i],a[j],b[j],b[i]))
        return s.put(bm,zone,col,bevel,**k)
    def rim(s,P,prof,zone,col,bevel=.05,**k):
        """profile (outwards, y) all round an outline of (x,z) points, mitred at the corners"""
        return s.loft([[A(x,y,z) for x,z in off(P,d)] for d,y in prof],zone,col,bevel,closed=True,**k)
    def lathe(s,prof,zone,col,n=40,bevel=.0,T=None,at=None,closed=True,a0=0,**k):
        R=[[A(r*math.sin(a0+2*math.pi*i/n),y,r*math.cos(a0+2*math.pi*i/n)) for i in range(n)] for r,y in prof]; return s.loft(R,zone,col,bevel,closed=closed,T=T,at=at,**{'grid':False,'ang':50,**k})
    def kite(s,out,ridge,inn,z0,z1,z2,col,T,at,zone='Metal',**k):
        """frame with a ridge: outside outline at depth z0, ridge at z1, inside outline at z2, then back"""
        T=np.asarray(T); f=lambda P,z:[T@A(x,y,z)+A(*at) for x,y in P]; return s.loft([f(out,z0-.15),f(out,z0),f(ridge,z1),f(inn,z2),f(inn,z0-.15)],zone,col,k.pop('bevel',.02),closed=True,**{'seg':1,'edge':1.25,**k})
    def gem(s,P,peak,z,T,at,cols,zone='Gem',deep=.05,table=0,split=True):
        """faceted stone in the outline P; peak (x,y) is its highest point at z. table>0: a flat middle"""
        T=np.asarray(T); n=len(P); c=A(*peak); tri=[]; g=lambda p,z:T@A(p[0],p[1],z)+A(*at); cc=[H(c) for c in cols]
        for i in range(n):
            a,b=A(*P[i]),A(*P[(i+1)%n]); m=(a+b)/2*.985
            if table:
                a2,b2=c+(a-c)*table,c+(b-c)*table; tri+=[(g(a,0),g(b,0),g(b2,z),2*i),(g(a,0),g(b2,z),g(a2,z),2*i),(g(a2,z),g(b2,z),g(c,z*1.02),2*i+1)]
            elif split: q=c+(m-c)*.5; w=z*.62; tri+=[(g(a,0),g(b,0),g(q,w),3*i),(g(b,0),g(c,z),g(q,w),3*i+1),(g(c,z),g(a,0),g(q,w),3*i+2)]
            else: tri+=[(g(a,0),g(b,0),g(c,z),i)]
        P_=np.array([t[:3] for t in tri]); N=np.cross(P_[:,1]-P_[:,0],P_[:,2]-P_[:,0]); N/=np.linalg.norm(N,axis=1,keepdims=True); w=N@T[:,2]<0; P_[w]=P_[w][:,::-1]; N[w]*=-1
        C=np.array([cc[t[3]%len(cc)] for t in tri]); C=np.repeat(C[:,None],3,1); h=((P_-A(*at))@T[:,2])/max(z,1e-6); C=np.clip(C*(.78+.4*np.clip(h,0,1))[:,:,None],0,1); s.L.append((zone,P_,np.repeat(N[:,None],3,1),C)); return s
    def crystal(s,r,h,cols,T=np.eye(3),at=(0,0,0),n=6,low=1.0,zone='Gem',belly=.0):
        T=np.asarray(T); at=A(*at); tri=[]; cc=[H(c) for c in cols]; ri=[[A(r*q*math.sin(2*math.pi*(i+w/2)/n),y,r*q*.8*math.cos(2*math.pi*(i+w/2)/n)) for i in range(n)] for q,y,w in((1,belly,0),(1,-belly,0))]; up,dn=A(0,h,0),A(0,-h*low,0)
        for i in range(n):
            j=(i+1)%n; tri+=[(ri[0][i],ri[0][j],up,i),(ri[1][i],ri[1][j],dn,i+2)]
            if belly: tri+=[(ri[0][i],ri[0][j],ri[1][j],i+1),(ri[0][i],ri[1][j],ri[1][i],i+1)]
        P=np.array([t[:3] for t in tri]); N=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]); N/=np.linalg.norm(N,axis=1,keepdims=True); w=(N*P.mean(1)).sum(1)<0; P[w]=P[w][:,::-1]; N[w]*=-1
        C=np.repeat(np.array([cc[t[3]%len(cc)] for t in tri])[:,None],3,1)*(.8+.35*np.abs(P[:,:,1:2])/h); s.L.append((zone,P@T.T+at,np.repeat((N@T.T)[:,None],3,1),np.clip(C,0,1))); return s
    def pearl(s,tris,mid,seed=0):
        """shimmering metal: every facet runs through silver, blue, pink, violet"""
        P=np.array(tris,float); P=fine(P,P+1,P,.7)[0]; N=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]); N/=np.linalg.norm(N,axis=1,keepdims=True); m=np.atleast_2d(mid); w=(N*(P.mean(1)-m)).sum(1)<0; P[w]=P[w][:,::-1]; N[w]*=-1; s.L.append(('Pearl',P,np.repeat(N[:,None],3,1),shimmer(P,N,seed))); return s
PAL=np.array([H(c) for c in('#ffffff','#9fd0ff','#c3b0ff','#ffb3dc','#f3f6ff','#7fb6f5','#b08cf5','#ffe0f2')])
def shimmer(P,N,seed=0):
    u=(P@A(.6,.5,.3))*1.7+(N@A(1.3,.7,.9))[:,None]*1.1+seed*.7; u=(u%8+8)%8; i=u.astype(int)%8; f=(u-np.floor(u))[...,None]; f=f*f*(3-2*f); return PAL[i]*(1-f)+PAL[(i+1)%8]*f
def off(P,d):
    """moves every side of an outline outwards by d (corners mitred)"""
    P=np.array(P,float); n=len(P); ar=sum(P[i][0]*P[(i+1)%n][1]-P[(i+1)%n][0]*P[i][1] for i in range(n)); sg=1 if ar>0 else -1; out=[]
    for i in range(n):
        a,b=P[i]-P[i-1],P[(i+1)%n]-P[i]; a/=np.linalg.norm(a); b/=np.linalg.norm(b); na,nb=A(a[1],-a[0])*sg,A(b[1],-b[0])*sg; h=na+nb; h/=np.linalg.norm(h); out.append(P[i]+h*d/max(h@na,.3))
    return np.array(out)
def prism(B,T,y0,y1):
    """surface of a tapered body. s = side number + part of the side, t = 0 bottom .. 1 top"""
    B,T=np.array(B,float),np.array(T,float); n=len(B)
    def F(s,t,o=0):
        i=int(math.floor(s+1e-9)); f=s-i; i%=n; j=(i+1)%n; bb,tt=off(B,o),off(T,o); p=(bb[i]*(1-f)+bb[j]*f)*(1-t)+(tt[i]*(1-f)+tt[j]*f)*t; return A(p[0],y0+(y1-y0)*t,p[1])
    F.w=[float(np.linalg.norm((B[(i+1)%n]+T[(i+1)%n]-B[i]-T[i])/2)) for i in range(n)]
    F.S=lambda i,d:i+(d/F.w[i%n] if d>=0 else d/F.w[(i-1)%n]) # d studs to the right of corner i
    F.M=lambda i,d:i+.5+d/F.w[i%n]                           # d studs from the middle of side i
    return F
def shell(p,B,T,y0,y1,th,col,inn=None,floor=.35,bevel=.04,zone='Stone',**k):
    if inn: # walls inside: dark at the top, light of the crate from below
        e=lambda t:off(np.array(B)*(1-t)+np.array(T)*t,-th-.05); H_=y1-y0; t0=inn[1]; ys=np.linspace(t0,1,5); c0,c1=H(col)*.8,H(inn[0]); p.loft([[A(x,y0+H_*t,z) for x,z in e(t)] for t in ys],zone,col,0,cap=(0,0),grid=True,edge=1,inward=True,tint=lambda P,C:c0+(c1-c0)*np.clip(1-(P[:,:,1:2]-y0-H_*t0)/(H_*(1-t0)),0,1)**1.3)
    """hollow body: outside, top edge, inside, floor"""
    pr=[(B,0,y0),(T,0,y1),(T,-th,y1),(B,-th,y0+floor)]; p.loft([[A(x,y,z) for x,z in off(q,d)] for q,d,y in pr],zone,col,bevel,cap=(1,1),**k)
MA=bpy.data.materials.new('a'); MB=bpy.data.materials.new('b')
def curve(p,n=8):
    p=np.array(p,float); q=np.concatenate([2*p[:1]-p[1:2],p,2*p[-1:]-p[-2:-1]]); o=[]
    for i in range(1,len(q)-2):
        for t in np.linspace(0,1,n,endpoint=False): a,b,c,d=q[i-1:i+3]; o.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return np.array(o+[p[-1]])
# finishing: finer triangles, soft shadows, welding -----------------------------------------------
def fine(P,N,C,L):
    for _ in range(5):
        l=np.linalg.norm(P-np.roll(P,-1,1),axis=2); w=l>L
        if not w.any(): break
        k=w.sum(1); out=[[],[],[]]; keep=k==0
        for a,o in zip((P,N,C),out): o.append(a[keep])
        for i in range(3): # one edge
            m=(k==1)&w[:,i]; j,h=(i+1)%3,(i+2)%3
            for a,o in zip((P,N,C),out): x=(a[m,i]+a[m,j])/2; o+= [np.stack([a[m,i],x,a[m,h]],1),np.stack([x,a[m,j],a[m,h]],1)]
        for i in range(3): # two edges: i and i+1
            j,h=(i+1)%3,(i+2)%3; m=(k==2)&w[:,i]&w[:,j]
            for a,o in zip((P,N,C),out): x=(a[m,i]+a[m,j])/2; y=(a[m,j]+a[m,h])/2; o+=[np.stack([x,a[m,j],y],1),np.stack([a[m,i],x,y],1),np.stack([a[m,i],y,a[m,h]],1)]
        m=k==3
        for a,o in zip((P,N,C),out): x,y,z=(a[m,0]+a[m,1])/2,(a[m,1]+a[m,2])/2,(a[m,2]+a[m,0])/2; o+=[np.stack([a[m,0],x,z],1),np.stack([x,a[m,1],y],1),np.stack([z,y,a[m,2]],1),np.stack([x,y,z],1)]
        P,N,C=[np.concatenate(o) for o in out]
    N=N/np.maximum(np.linalg.norm(N,axis=2,keepdims=True),1e-9); return P,N,C
def finish(part,L=9,ao=.62,rays=64,far=5.0,floor=True):
    Z={}
    for z,P,N,C in part.L:
        P,N,C=fine(P,N,C,99); Z.setdefault(z,[]).append((P,N,C))
    Z={z:[np.concatenate(x) for x in zip(*l)] for z,l in Z.items()}; T=np.concatenate([v[0] for v in Z.values()])
    g=np.random.default_rng(5); W=g.normal(size=(40,3)); W/=np.linalg.norm(W,axis=1,keepdims=True) # triangles nobody can ever see go away
    for z in list(Z):
        P,N,C=Z[z]; n=N.mean(1); see=np.zeros(len(P),bool)
        for w in((1/3,1/3,1/3),(.9,.05,.05),(.05,.9,.05),(.05,.05,.9),(.48,.48,.04),(.04,.48,.48),(.48,.04,.48)):
            o=P[:,0]*w[0]+P[:,1]*w[1]+P[:,2]*w[2]+n*.01; d=np.repeat(W[None],len(P),0); d=d*np.sign((d*n[:,None]).sum(2,keepdims=True)); t,i=tr(T,np.repeat(o,40,0),d.reshape(-1,3),1,9); see|=((i[:,0]<0)|(t[:,0]>.5)).reshape(-1,40).any(1)
        Z[z]=[P[see],N[see],C[see]]
    T=np.concatenate([v[0] for v in Z.values()]); G=np.array([[[-90,-.02,-90],[-90,-.02,90],[90,-.02,90]],[[-90,-.02,-90],[90,-.02,90],[90,-.02,-90]]],float); T=np.concatenate([T,G]) if floor else T; out={}; g=np.random.default_rng(3); D=g.normal(size=(rays,3)); D/=np.linalg.norm(D,axis=1,keepdims=True)
    for z,(P,N,C) in Z.items():
        key=np.c_[np.round(P.reshape(-1,3)*400),np.round(N.reshape(-1,3)*50),np.round(C.reshape(-1,3)*100)].astype(np.int64); _,a,b=np.unique(key,axis=0,return_index=True,return_inverse=True); V,n,c=P.reshape(-1,3)[a],N.reshape(-1,3)[a],C.reshape(-1,3)[a].copy(); F=b.reshape(-1,3); F=F[(F[:,0]!=F[:,1])&(F[:,1]!=F[:,2])&(F[:,0]!=F[:,2])]
        if z in LIT:
            d=np.repeat(D[None],len(V),0)+n[:,None]*1.02; d/=np.linalg.norm(d,axis=2,keepdims=True); t,i=tr(T,np.repeat(V+n*.012,rays,0),d.reshape(-1,3),1,far); h=(i[:,0]>=0)&(t[:,0]<far); s=np.where(h,1-t[:,0]/far,0).reshape(-1,rays).mean(1); c*=np.clip(1-ao*s*1.25,.18,1)[:,None]
        out[z]=(V,n,F,np.clip(c,0,1))
    return out

_F=[None]
def FONT():
    if _F[0] is None: _F[0]=bpy.data.fonts.load('/root/lo/lg.ttf')
    return _F[0]
def arc(r0,r1,a0,a1,n=16,cx=0,cy=0): return [(cx+r0*math.cos(math.radians(a)),cy+r1*math.sin(math.radians(a))) for a in np.linspace(a0,a1,n+1)]
def mulT(*a):
    o=np.eye(3)
    for x in a: o=o@x
    return o
