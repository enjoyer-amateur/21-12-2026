"""Rocks: 6 shapes x 3 themes (grey, sand, snow) as MeshRockA..F + theme, and new versions of Rock0/Rock1 (same footprint, same cave). Foot below y 0, so they stand IN the ground."""
from lib import *
import bpy, bmesh; from mathutils import noise, Vector
def fbm(P,f,o=4,s=0,ridged=False):
    out=np.zeros(len(P)); a=1
    for k in range(o): v=np.array([noise.noise(Vector((p*f*2**k+s*7.3+k*3.1).tolist())) for p in P]); out+=a*((1-2*np.abs(v)) if ridged else v); a*=.5
    return out
TH=dict(grey=('#8f9498','#6d747b','#7c9458'),sand=('#c58f5e','#a06a42','#dcb27c'),snow=('#7d8896','#5b6675','#f2f6fb'))
def stone(size,seed,th,tris=700,cuts=20,ledge=.05,crack=.05,rough=.022,at=(0,0,0),low=.32,turn=0,div=4,top=None):
    """-> Part. size w,h,d, at = where its foot is; low = part of the ball that is cut off below"""
    g=np.random.default_rng(seed); bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=div,radius=1); V=np.array([v.co[:] for v in bm.verts])
    for _ in range(cuts): # chisel: big flat breaks
        n=g.normal(size=3); n[1]*=.45; n/=np.linalg.norm(n); d=g.uniform(.5,.84); h=V@n-d; V-=np.where(h>0,h,0)[:,None]*n
    for d,t in((g.uniform(.55,.75),.22),(g.uniform(.7,.85),.5)): n=un(A(g.normal()*t,1,g.normal()*t)); h=V@n-d; V-=np.where(h>0,h,0)[:,None]*n # flat tops
    U=un(V); w=V[:,1]*A(1)+.22*fbm(U,1.1,2,seed+4); k=w*(4.2 if th!='sand' else 6.5); st=np.abs((k%1)-.5)*2; V[:,[0,2]]*=(1+ledge*(np.clip(st*2.2-.6,0,1)-.5))[:,None] # ledges
    c=np.minimum(0,np.abs(fbm(U*A(1,.35,1),1.6,2,seed+9))-.07)*14; V*=(1+crack*np.maximum(c,-1))[:,None]; V+=U*(rough*fbm(U,2.6,4,seed))[:,None]
    V[:,[0,2]]*=(1+.26*np.clip(.25-V[:,1],0,1))[:,None]; V=V*A(*size)/2; V[:,1]=np.maximum(V[:,1],-low*size[1])
    for v,q in zip(bm.verts,V): v.co=q
    me=bpy.data.meshes.new('r'); bm.to_mesh(me); bm.free(); ob=bpy.data.objects.new('r',me); bpy.context.collection.objects.link(ob); m=ob.modifiers.new('d','DECIMATE'); m.ratio=min(1,tris/len(me.polygons)); e=ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); e.calc_loop_triangles(); P=np.array([v.co[:] for v in e.vertices]); F=np.array([t.vertices[:] for t in e.loop_triangles]); bpy.data.objects.remove(ob)
    P=P@Ry(turn).T; P[:,1]-=P[:,1].min(); T=P[F]; f=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); s=np.sign((f*(T.mean(1)-P.mean(0))).sum()); f*=s; fn=un(f)
    ok=~((T[:,:,1]<.02).all(1)); own=[[] for _ in P]; [own[v].append(i) for i,t in enumerate(F) for v in t]; N=np.empty_like(T)
    for i,t in enumerate(F):
        for j,v in enumerate(t): L=np.array(own[v]); q=f[L][fn[L]@fn[i]>.8]; N[i,j]=un(q.sum(0))
    base,dark,mo=map(H,TH[th]); vn=un(np.array([f[o].sum(0) for o in own])); Q=P/np.array(size).max(); n1=fbm(P,.32,3,seed+3); n2=fbm(P,1.1,2,seed+5); cav=np.zeros(len(P)); nb=[set() for _ in P]; [nb[a].update((b,c)) for t in F for a,b,c in(t,(t[1],t[2],t[0]),(t[2],t[0],t[1]))]
    for i,o in enumerate(nb): m=P[list(o)].mean(0)-P[i]; cav[i]=(m@vn[i])/max(np.linalg.norm(P[list(o)]-P[i],axis=1).mean(),1e-6) # >0 hollow, <0 edge
    mix=np.clip(.5+.75*n1,0,1)[:,None]; c=dark*(1-mix)+base*mix; c=c*(1+.10*n2)[:,None]
    if th=='sand': c=c*(1+.12*np.sin(P[:,1]*2.1+2.5*n1))[:,None]
    cav=np.array([(cav[i]+cav[list(o)].mean())/2 for i,o in enumerate(nb)]); c=c*np.clip(1-cav*1.3,.7,1.3)[:,None]*(.8+.2*np.clip(P[:,1]/3.5,0,1))[:,None]
    lo,hi={'snow':(.52,.72),'grey':(.80,.97),'sand':(.80,.97)}[th]; w=np.clip((vn[:,1]+.16*n2-lo)/(hi-lo),0,1)*(1 if th=='snow' else .8 if top is None else top); w=(w*np.clip(P[:,1]/1.6,0,1))[:,None]; c=c*(1-w)+mo*(1+.08*n2)[:,None]*w; c=np.clip(c,0,1)
    p=Part()
    if th=='snow': # thick snow gets its own material
        sn=(w[F].mean(1)[:,0]>.55); p.raw('K',(T+A(*at))[ok&~sn],N[ok&~sn],c[F][ok&~sn]); p.raw('S',(T+A(*at))[ok&sn],N[ok&sn],np.maximum(c[F][ok&sn],H('#dfe7f0')))
    else: p.raw('K',(T+A(*at))[ok],N[ok],c[F][ok])
    return p
def group(L,th,s0):
    p=Part()
    for i,(size,at,t,tr) in enumerate(L): p.add(stone(size,s0+i*7,th,tr,at=(at[0],at[1],at[2]),turn=t,div=4 if tr>250 else 3))
    return p
def rocks(th):
    o={}
    o['MeshRockA']=group([((15,12.5,12),(0,-1.2,0),0,820),((6,4,5),(7.4,-.8,4),30,200)],th,11)                       # boulder, 9.4 high
    o['MeshRockB']=group([((9.5,20,8.5),(0,-1.5,0),0,760),((7,10,6.5),(3.9,-1.2,2.2),40,340),((4,3.6,4),(-4.4,-.8,3),10,160)],th,31) # crag, 15 high
    o['MeshRockC']=group([((18,7,13),(0,-1.2,0),0,720),((6,3.4,5),(-9,-.8,4),50,180)],th,52)                         # flat slab, 4 high, one can stand on it
    o['MeshRockD']=group([((8.6,12,11),(-4.1,-1.2,0),8,620),((7.6,10.5,10),(4.6,-1.2,.6),-14,560),((3.4,2.6,3),(.6,-.6,5.6),0,140)],th,73) # split boulder
    o['MeshRockE']=group([((5.4,4.4,4.8),(-1.6,-.7,0),0,240),((4,3.4,3.8),(2.6,-.6,1.4),40,200),((3,2.4,2.8),(.8,-.5,-3),80,140),((2.2,1.8,2),(-4.6,-.4,2.6),20,110),((1.6,1.3,1.5),(4.9,-.3,-1.5),60,80)],th,95) # loose stones
    o['MeshRockF']=group([((14,13,8),(-6,-1.4,0),6,640),((13,11,8.4),(5.6,-1.4,.5),-9,600),((7,5,5),(-.4,-1,4),20,240)],th,117)   # wall of rock, 24 long
    o['Rock0']=group([((13.4,12.6,9.6),(0,-1.2,0),0,620),((10.4,7.8,9.4),(3.4,-1,3.6),30,420),((8.2,10.4,12.2),(-4.4,-1.2,-1),0,460),((3.4,2.6,3),(6.6,-.5,-3.4),0,110),((2.6,2.2,3),(-6,-.5,6),0,90)],th,140)
    c=group([((6.4,12.6,9.4),(-5.6,-1,0),0,420),((6.4,12.4,9.4),(5.6,-1,0),0,400),((8.4,5.4,3.6),(0,-1,-4),0,220),((3,2.4,3),(8,-.5,5),0,90)],th,161); c.add(stone((15.4,3.4,8.6),190,th,420,at=(0,5.85,-.5),low=.42,cuts=10,ledge=.03)); o['Rock1']=c
    return {n+th:p for n,p in o.items()}
if __name__=='__main__':
    N={}; [N.update(rocks(t)) for t in(sys.argv[1:] or TH)]; save(N,ao=.55,far=3,off=.05,floor=True,back=False)
