"""Rocks (Blender): broken blocks, stacked where the rock is layered, edges worn, one closed body with a root 3 studs deep. Snow = own soft body on the flat parts. -> rocks.pkl {name:{zone:(V,N,F,C)}}"""
import sys; sys.path[:0]=['/root/v7','/root/ar','/root/mp']
import bpy, bmesh, numpy as np, math, pickle
from rocks import noise,S,unit,ao,LOOK,normals; from ml import H as hx
from scipy.spatial import ConvexHull
def clear():
    bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(); [bpy.data.meshes.remove(m) for m in list(bpy.data.meshes)]
def obj(V,F,n='a'):
    m=bpy.data.meshes.new(n); m.from_pydata([tuple(v) for v in V],[],[tuple(int(i) for i in f) for f in F]); m.update(); o=bpy.data.objects.new(n,m); bpy.context.collection.objects.link(o); bpy.context.view_layer.objects.active=o; o.select_set(True); return o
def data(o):
    dg=bpy.context.evaluated_depsgraph_get(); m=o.evaluated_get(dg).to_mesh(); m.calc_loop_triangles(); V=np.zeros(len(m.vertices)*3); m.vertices.foreach_get('co',V); F=np.zeros(len(m.loop_triangles)*3,int); m.loop_triangles.foreach_get('vertices',F); return V.reshape(-1,3),F.reshape(-1,3)
def block(r,size,at=(0,0,0),turn=0,root=0.,rough=.22,taper=.80,tilt=(0,0)):
    """a broken block: box with cut corners. Hull of points on two or three rings"""
    w,h,d=size; P=[]
    levels=[(0,1.0),(h*.45,1.0),(h*.86,taper),(h,taper*.80)]
    if root: levels=[(-root,1.04)]+levels
    ph=r.uniform(0,6.28); k=7; R=1+r.uniform(-rough,rough*.55,k); A=ph+np.arange(k)*2*np.pi/k+r.uniform(-.25,.25,k)
    for y,s in levels:
        q=R*(1+r.uniform(-.06,.06,k)) if y>0 else R
        for a,f in zip(A,q): c,s_=math.cos(a),math.sin(a); e=(abs(c)**3.2+abs(s_)**3.2)**(-1/3.2); P.append([c*e*f*s*w/2,y+r.uniform(-.06,.06)*h*(y>0),s_*e*f*s*d/2])
    P=np.array(P); P[:,1]+=np.where(P[:,1]>h*.2,tilt[0]*P[:,0]+tilt[1]*P[:,2],0); a=math.radians(turn); Rm=np.array([[math.cos(a),0,math.sin(a)],[0,1,0],[-math.sin(a),0,math.cos(a)]]); return P@Rm.T+at
def solid(blocks,seed,look,tris,snow=0.,vox=None,bump=1.,lo=.45):
    clear(); allV=[];allF=[];o=0
    for P in blocks:
        h=ConvexHull(P); F=h.simplices.copy(); c=P[h.vertices].mean(0); n=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]]); f=(n*(P[F].mean(1)-c)).sum(1)<0; F[f]=F[f][:,::-1]; allV.append(P); allF.append(F+o); o+=len(P)
    V=np.concatenate(allV); s=np.ptp(V,0); s=min(s[0],s[2],s[1]); O=obj(V[:,[0,2,1]]*[1,-1,1],np.concatenate(allF)); vox=vox or max(.16,np.ptp(V,0).max()/85)
    m=O.modifiers.new('r','REMESH'); m.mode='VOXEL'; m.voxel_size=vox; bpy.context.view_layer.update(); V,F=data(O); V=V[:,[0,2,1]]*[1,1,-1]; clear()
    N=normals(V,F)
    # worn edges: a few rounds of smoothing, then grain
    from scipy.sparse import coo_matrix; E=np.concatenate([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]); A=coo_matrix((np.ones(len(E)),(E[:,0],E[:,1])),(len(V),)*2).tocsr(); A=((A+A.T)>0).astype(float); dg=np.asarray(A.sum(1)).ravel()[:,None]
    flat=V.copy()
    for _ in range(3): V=V+.5*(A@V/dg-V)
    n1=noise(V,s*.55,seed+2); n2=noise(V*[1,1.7,1],s*.22,seed+3); n3=noise(V,s*.09,seed+4); cr=np.abs(noise(V*[1,.45,1],s*.5,seed+6)); up=S(V[:,1],-1.5,.3)
    V=V+N*((.045*s*n1+.028*s*n2+.010*s*n3-.05*s*(1-S(cr,.0,.07)))*bump*np.where(V[:,1]<0,.4,1))[:,None]; N=normals(V,F)
    K=LOOK[look]; a,b,l=(hx('#'+K[k]) for k in('a','b','light'))
    def dec(V,F,t):
        clear(); O=obj(V[:,[0,2,1]]*[1,-1,1],F); m=O.modifiers.new('d','DECIMATE'); m.ratio=min(1,t/len(F)); bpy.context.view_layer.update(); P,G=data(O); return P[:,[0,2,1]]*[1,1,-1],G
    def near(P,V): from scipy.spatial import cKDTree; return cKDTree(V).query(P)[1]
    P,G=dec(V,F,tris); 
    keep=~(P[G][:,:,1].max(1)<-2.5) # the underside deep in the ground is never seen
    G=G[keep]; u,i=np.unique(G,return_inverse=True); G=i.reshape(-1,3); P=P[u]; j=near(P,V); Nn=unit(.65*normals(P,G)+.35*N[j])
    lap=((V-A@V/dg)*N).sum(1)/vox; e=S(lap,.03,.16)[j][:,None]; ca=S(-lap,.03,.16)[j][:,None]
    q=np.clip(.5+.45*noise(P,s*.5,seed+7)+.25*noise(P*[1,3.5,1],s*.6,seed+8),0,1)[:,None]; C=(a*(1-q)+b*q); C=C*(1-.45*e)+l*.45*e; C=C*(1-.35*ca)
    if K['moss']: g=(S(Nn[:,1],.5,.88)*S(noise(P,s*.45,seed+9),-.25,.45)*S(P[:,1],.3,1.5))[:,None]*.8; C=C*(1-g)+hx('#'+K['moss'])*g
    Z={'K':(P,Nn,G,C)}
    if snow:
        w=S(N[:,1]+.20*noise(V,s*.45,seed+5),lo,lo+.30)*S(V[:,1],.06*V[:,1].max(),.2*V[:,1].max()); 
        for _ in range(6): w=np.maximum(w*.5,0)+.5*(A@w[:,None]/dg).ravel()
        w=S(w,.25,.8); Q=V+N*(snow*w-.16)[:,None]+np.array([0,1,0])*(.45*snow*w)[:,None]
        for _ in range(4): Q=Q+.5*(A@Q/dg-Q)
        k=w[F].max(1)>.05
        if k.sum()<20: return ao(Z,.7)
        f=F[k]; u,i=np.unique(f,return_inverse=True); f=i.reshape(-1,3); Q=Q[u]; w=w[u]; q_,g=dec(Q,f,max(160,int(tris*1.9*k.mean()))); Z['S']=(q_,normals(q_,g),g,np.broadcast_to(hx('#f0f4fb'),q_.shape).copy())
    return ao(Z,.7)
def make():
    o={}; R=np.random.default_rng
    def boulder(seed,w,h,d,look,tris,snow=0.,extra=0,**k):
        r=R(seed); B=[block(r,(w,h,d),root=3.2,tilt=(r.uniform(-.12,.12),r.uniform(-.12,.12)))]
        for i in range(extra): a=r.uniform(0,6.28); B.append(block(r,(w*r.uniform(.4,.6),h*r.uniform(.35,.65),d*r.uniform(.45,.65)),(math.cos(a)*w*.42,0,math.sin(a)*d*.42),r.uniform(0,360),3.2,tilt=(r.uniform(-.2,.2),r.uniform(-.2,.2))))
        return solid(B,seed,look,tris,snow,**k)
    def layered(seed,w,h,d,look,tris,n,snow=0.,jit=.10,**k): # sandstone and cliffs: slabs on slabs
        r=R(seed); B=[]; y=0; H=np.array([r.uniform(.7,1.4) for _ in range(n)]); H=H/H.sum()*h
        for i,t in enumerate(H): q=1-.32*(i/max(n-1,1))**1.3+r.uniform(-jit,jit); B.append(block(r,(w*q,t+.5,d*q),(r.uniform(-.05,.05)*w,y-.25 if i else 0,r.uniform(-.05,.05)*d),0,3.2 if i==0 else 0,rough=.14,taper=.93)); y+=t
        return solid(B,seed,look,tris,snow,**k)
    # grey rock of the dam
    o['MeshHyRockA']=boulder(11,13,8,11,'grey',900,extra=2); o['MeshHyRockB']=boulder(12,9,5.6,7,'grey',620,extra=1); o['MeshHyRockC']=layered(13,7.5,10.5,7,'grey',760,4)
    # red sandstone of the desert
    o['MeshRbRockA']=layered(21,13,9,9.5,'sand',900,4); o['MeshRbRockB']=boulder(22,9.4,5.8,7,'sand',560,extra=1)
    o['MeshRbCragA']=layered(23,27,14,13,'sand',1500,6); o['MeshRbCragB']=layered(24,21,19,13,'sand',1500,7); o['MeshRbCragC']=layered(25,37,8.6,14,'sand',1400,4)
    r=R(26); B=[]; y=0
    for w,t in((11,5),(8.4,4),(6.4,3.6),(7.6,3),(5.4,4),(7.0,3.4),(8.0,3.2)): B.append(block(r,(w,t+.6,w*.92),(r.uniform(-.5,.5),y-.3 if y else 0,r.uniform(-.5,.5)),r.uniform(0,90),3.2 if y==0 else 0,rough=.12,taper=.95)); y+=t
    o['MeshRbSpire']=solid(B,26,'sand',1300)
    # faces of the cliffs: stand in front of the steep ground, half inside it
    o['MeshHyCliffA']=layered(61,25,16,11,'grey',1300,5,bump=1.3,jit=.04); o['MeshHyCliffB']=layered(62,17,13,10,'grey',900,4,bump=1.3,jit=.04)
    o['MeshFvCliffA']=layered(63,25,16,11,'frost',1300,5,.5,bump=1.3,jit=.04); o['MeshFvCliffB']=layered(64,17,13,10,'frost',900,4,.5,bump=1.3,jit=.04)
    # frost valley
    o['MeshFvRockA']=boulder(31,17,8,12,'frost',900,.6,2); o['MeshFvRockB']=boulder(32,12.5,9.5,8.5,'frost',820,.6,1); o['MeshFvRockC']=boulder(33,15,4.4,11,'frost',700,.6,1)
    o['MeshRockFsnow']=solid([block(R(34),(12,8.2,6.4),(-5.6,0,0),4,3.2),block(R(35),(12.5,7.2,6.8),(5,0,.5),-6,3.2),block(R(36),(7,4,5),(10.2,0,-1),30,3.2)],34,'frost',1100,.6)
    o['MeshRockAsnow']=boulder(37,13,8,10,'frost',860,.6,1)
    for n,look,sn,sd in(('MeshFvStones','frost',.28,41),('MeshHyStones','grey',0,42),('MeshRbStones','sand',0,43)): # small stones, each one stuck in the ground
        r=R(sd); Z=[]
        for i in range(6): a=i*1.05+r.uniform(-.3,.3); q=r.uniform(.3,2.6) if i else 0; s=r.uniform(.7,1.5)*(1.5 if i==0 else 1); Z.append(solid([block(r,(1.5*s,.85*s,1.2*s),(math.cos(a)*q,0,math.sin(a)*q),r.uniform(0,360),1.0)],sd*10+i,look,90,sn*.5,vox=.09))
        o[n]=join(Z)
    # dens: two leaning blocks and a roof slab, you crouch inside. Same inner room as before: 6.4 wide, 6.4 high, open at +z
    for n,look,sn,sd in(('MeshFvRockDen','frost',.6,51),('MeshHyDen','grey',0,52),('MeshRbDen','sand',0,53)):
        r=R(sd); B=[block(r,(5.2,7.6,8.4),(-6.0,0,-.4),0,3.2,rough=.12,taper=.92),block(r,(5.2,7.2,8.0),(6.1,0,-.6),0,3.2,rough=.12,taper=.92),block(r,(8.5,5.2,3.4),(0,0,-5.2),0,3.2,rough=.10),block(r,(15.4,3.3,9.8),(.1,6.6,-.7),3,0,rough=.12,tilt=(.03,-.04))]; o[n]=solid(B,sd,look,1500,sn)
    # the avalanche stones at the ends of the mine
    r=R(61); B=[block(r,(8,11,8),(-4,0,-4),20,3.2),block(r,(9,8,7),(3.5,0,-5.5),-15,3.2),block(r,(7,5,7),(1.5,0,1),40,3.2),block(r,(5,3,5),(-4.5,0,3.2),10,3.2)]; o['MeshFvRockfall']=solid(B,61,'frost',1500,.4)
    return o
def join(L):
    o={}
    for z in L[0]:
        P=[l[z] for l in L if z in l]; k=0; Fs=[]
        for p in P: Fs.append(p[2]+k); k+=len(p[0])
        o[z]=(np.concatenate([p[0] for p in P]),np.concatenate([p[1] for p in P]),np.concatenate(Fs),np.concatenate([p[3] for p in P]))
    return o
if __name__=='__main__':
    o=make(); pickle.dump(o,open('/root/v7/rocks.pkl','wb')); print({n:({z:len(v[2]) for z,v in d.items()},np.round(np.concatenate([v[0] for v in d.values()]).min(0),1).tolist(),np.round(np.concatenate([v[0] for v in d.values()]).max(0),1).tolist()) for n,d in o.items()})
