"""Rock models: smooth rounded boulders and cliff faces with cracks and strata. Fine mesh -> few triangles, normals and colours from the fine one."""
from mk import *
import bpy, bmesh
from scipy.spatial import cKDTree
def few(V,F,Nf,Cf,tris,keep_y=None):
    me=bpy.data.meshes.new('r'); me.from_pydata(V.tolist(),[],F.tolist()); ob=bpy.data.objects.new('r',me); bpy.context.collection.objects.link(ob); m=ob.modifiers.new('d','DECIMATE'); m.ratio=tris/len(F); e=ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); e.calc_loop_triangles()
    v=np.empty(len(e.vertices)*3); e.vertices.foreach_get('co',v); v=v.reshape(-1,3); t=np.empty(len(e.loop_triangles)*3,int); e.loop_triangles.foreach_get('vertices',t); t=t.reshape(-1,3); bpy.data.objects.remove(ob); d,i=cKDTree(V).query(v,k=5); w=1/(d+.05); w/=w.sum(1,keepdims=True)
    n=(Nf[i]*w[...,None]).sum(1); n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9); c=(Cf[i]*w[...,None]).sum(1); f=np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]]); t=t[:,::-1] if (f*n[t].sum(1)).sum()<0 else t; return v,n,t,c
def vn(V,F):
    n=np.zeros_like(V); f=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); [np.add.at(n,F[:,i],f) for i in range(3)]; return n/np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-12)
def smoothv(V,F,q,it):
    from scipy.sparse import coo_matrix; e=np.concatenate([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]); e=np.concatenate([e,e[:,::-1]]); A_=coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),shape=(len(V),)*2).tocsr(); d=np.asarray(A_.sum(1))
    for _ in range(it): q=.5*q+.5*(A_@q)/d
    return q
BASE,MOSS,LICH=H('#8f8d86'),H('#67803f'),H('#a9a698')
def colour(V,N,cav,seed,top=.55):
    """grey rock, warm and cold patches, strata, dark cracks, moss on top"""
    q=1+.10*fb(V,6,3,seed)+.07*n3(V*[.35,1.6,.35],1.5,seed+3)+.9*np.clip(cav,-.35,.12); c=BASE*q[:,None]; w=np.clip(fb(V,5,2,seed+11)*1.5-.25,0,1)[:,None]*.5; c=c*(1-w)+LICH*w*q[:,None]; c=c*(1+np.array([.035,0,-.045])*fb(V,9,2,seed+21)[:,None])
    m=np.clip((N[:,1]+.35*fb(V,3.5,3,seed+5)-top)/.22,0,1)[:,None]*.85; g=MOSS*(1+.22*fb(V,2.2,2,seed+7))[:,None]; return np.clip(c*(1-m)+g*m,0,1)
def cavity(V,N,F,it=14): s=smoothv(V,F,V,it); return ((V-s)*N).sum(1)
def boulder(size,seed,tris,cuts=15,p=16,flat=.32,rough=.05,sub=6,strata=.02):
    D,F=ml.ico(sub); F=np.asarray(F); g=np.random.default_rng(seed); n=g.normal(size=(cuts,3)); n/=np.linalg.norm(n,axis=1,keepdims=True); h=g.uniform(.62,1.0,cuts); q=np.maximum(D@n.T/h,0); r=(q**p).sum(1)**(-1/p); r=np.minimum(r,1.5)
    V=D*r[:,None]; V=V*(1+rough*1.6*fb(V,.9,3,seed)[:,None]-rough*1.3*np.clip(.10-np.abs(n3(V,.75,seed+3)),0,1)[:,None]*6); V=V*(1+strata*np.sin(V[:,1:2]*17+3*n3(V,1,seed)[:,None])); V=V/np.abs(V).max(0)*np.array(size)/2; w=np.sqrt(np.clip(1-(np.clip(-V[:,1],0,None)/(size[1]/2))**2,.02,1)); V[:,[0,2]]*=np.clip(1/w,1,2.2)[:,None]**.85; V[:,1]=np.maximum(V[:,1],-size[1]*(.5-flat)); V=(V-(V.max(0)+V.min(0))/2)/np.ptp(V,axis=0)*np.array(size); V[:,1]-=V[:,1].min()
    N=smoothv(V,F,vn(V,F),2); N/=np.linalg.norm(N,axis=1,keepdims=True); c=colour(V,N,cavity(V,N,F)*3.2/max(1,size[1]/6),seed); c=c*(.62+.38*np.clip(V[:,1]/1.8,0,1))[:,None]
    return few(V,F,N,c,tris)
def face(w,h,seed,tris,lean=5.,relief=2.6,low=3.,back=7.,cell=7.5,res=.42):
    """cliff face, looks to +z. y from -low to h; sides and top bend back into the hill"""
    g=np.random.default_rng(seed); nx,ny=int((w+6)/res),int((h+low+8)/res); u=np.linspace(-w/2-3,w/2+3,nx); v=np.linspace(-low,h+8,ny); U,Vv=np.meshgrid(u,v); Pq=np.stack([U,Vv,0*U],-1)
    U2=U+1.6*fb(Pq,7,2,seed+40); V2=Vv+1.0*fb(Pq,6,2,seed+41)
    # blocks: cells of uneven size, each at its own depth and tilt, edges = cracks
    def cells(c,sd,sy=1.25):
        k=np.random.default_rng(sd); m=int((w+20)/c+2)*int((h+20)/c/sy+2); S=np.stack([k.uniform(-w/2-8,w/2+8,m),k.uniform(-low-6,h+10,m)],1); t=cKDTree(S*[1,1/sy]); d,i=t.query(np.stack([U2,V2/sy],-1).reshape(-1,2),k=2); z=k.uniform(-1,1,m); tx,ty=k.uniform(-.13,.13,m),k.uniform(-.10,.16,m); i0=i[:,0]; o=z[i0]+tx[i0]*(U2.ravel()-S[i0,0])+ty[i0]*(V2.ravel()-S[i0,1]); e=np.clip((d[:,1]-d[:,0])/1.1,0,1); return o.reshape(U.shape),e.reshape(U.shape)
    a,ea=cells(cell,seed); b,eb=cells(cell*.42,seed+1); z=relief*(.62*a*np.clip(ea*3,0,1)+.24*b)-relief*.42*(1-ea)**2-relief*.12*(1-eb)**2
    led=np.sin(V2*2*np.pi/6.3+1.7*fb(Pq,14,2,seed+8)); z=z+.38*relief*np.tanh(led*2.4)*.5+.16*fb(Pq,1.6,3,seed+13)*relief
    z=z+lean*(1-np.clip(Vv/h,0,1))**1.25; z=z+np.clip(-(Vv-1.5)/4.5,0,1)**2*2.4 # foot of rubble
    e=np.clip((abs(U)-(w/2-2.2))/5.2,0,1); z=z-back*e**1.6; t=np.clip((Vv-(h-1.8))/7.8,0,1); Y=np.where(Vv>h-1.8,h-1.8+2.3*np.sin(t*np.pi/2)+.35*fb(Pq,4,2,seed+5),Vv); z=z-(back+1.5)*t**1.25*(Vv>h-1.8); Y=Y-np.clip(Vv-(h+6),0,None)*2.2; Y=Y-np.clip(abs(U)-(w/2+1.4),0,None)*1.6*(Vv>h-1.8)
    V=np.stack([U,Y,z],-1).reshape(-1,3); i=np.arange(nx*ny).reshape(ny,nx); q=[x.ravel() for x in(i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1])]; F=np.concatenate([np.stack([q[0],q[1],q[2]],1),np.stack([q[0],q[2],q[3]],1)]); N=smoothv(V,F,vn(V,F),2); N/=np.linalg.norm(N,axis=1,keepdims=True)
    if N[:,2].mean()<0: N=-N
    c=colour(V,N,cavity(V,N,F,24)*.9,seed,.62); c=c*(.7+.3*np.clip((V[:,1])/2.5,0,1))[:,None]; return few(V,F,N,c,tris)
def den(seed=5):
    """boulders to hide in: two big ones, one behind, a slab on top; open to +z (hide 'rocks')"""
    L=[(boulder((6.0,7.6,9.4),seed,520),(-5.7,-.5,0),20),(boulder((6.0,7.2,9.4),seed+1,520),(5.7,-.5,.2),160),(boulder((8,4.2,3.4),seed+2,260),(0,-.4,-4),0),(boulder((15,3.2,9),seed+3,560,flat=.2),(0,5.8,-.5),6),(boulder((3.4,2.2,3),seed+4,140),(8.6,-.3,5),40)]
    return join(*[({'K':b},at,r,1) for b,at,r in L])
if __name__=='__main__':
    D={'MeshBoulderA':{'K':boulder((13,8,11),3,820)},'MeshBoulderB':{'K':boulder((9,6,11),8,620)},'MeshBoulderC':{'K':boulder((7,10,7),21,620,cuts=12)},'MeshStones':join(({'K':boulder((3.6,2.2,3),31,170)},(0,-.3,0),0,1),({'K':boulder((2.2,1.4,2),32,110)},(2.6,-.2,1.1),50,1),({'K':boulder((1.7,1.0,1.5),33,80)},(-2.2,-.15,1.6),110,1),({'K':boulder((1.3,.8,1.2),34,60)},(.9,-.1,-2.4),10,1)),
     'MeshDen':den(),'MeshCliffA':{'K':face(36,20,1,2300)},'MeshCliffB':{'K':face(26,20,7,1700,lean=6)},'MeshCliffC':{'K':face(18,14,12,1000,lean=4,relief=2.2,cell=6)},'MeshCliffD':{'K':face(44,30,19,2900,lean=7,relief=3.6,cell=10)}}
    save('hydro_dam',D)
    show([(D['MeshCliffA'],(-32,0,-10)),(D['MeshCliffB'],(4,0,-10)),(D['MeshCliffC'],(28,0,-8)),(D['MeshBoulderA'],(-28,0,14)),(D['MeshBoulderB'],(-13,0,16),30),(D['MeshBoulderC'],(0,0,14)),(D['MeshStones'],(9,0,16)),(D['MeshDen'],(22,0,14)),(D['MeshCliffD'],(66,0,-14))],'/root/v6/hydro_dam/pics/m_rocks.png',[((0,10,60),(0,7,0)),((-34,5,26),(-20,8,-10)),((26,5,34),(20,4,10)),((40,5,28),(64,14,-14))])
