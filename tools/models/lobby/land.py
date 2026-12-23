"""Rocks, floating islands, hedge wall, things on the practice lane, garden pieces."""
from build1 import *; from mathutils import noise
def fbm(P,f,o=4,s=0,ridged=False):
    out=np.zeros(len(P)); a=1
    for k in range(o): v=np.array([noise.noise(Vector((p*f*2**k+s*7.3+k*3.1).tolist())) for p in P]); out+=a*((1-2*np.abs(v)) if ridged else v); a*=.5
    return out
def sculpt(size,seed,cuts=15,div=4,strata=0,rough=.055,down=0,tris=700,flatb=.35):
    """boulder: ball, chiselled by planes, cracks and layers, then thinned out"""
    g=np.random.default_rng(seed); bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=div,radius=1); V=np.array([v.co[:] for v in bm.verts])
    for _ in range(cuts): n=g.normal(size=3); n[1]=abs(n[1])*.8 if g.random()<.6 else n[1]; n/=np.linalg.norm(n); d=g.uniform(.55,.86); h=V@n-d; V-=np.where(h>0,h*.985,0)[:,None]*n
    r=np.linalg.norm(V,axis=1,keepdims=True); U_=V/r; V+=U_*(rough*fbm(U_,2.2,5,seed)[:,None]+rough*.9*np.minimum(0,fbm(U_,2.4,3,seed+9,True)-.35)[:,None])
    if strata: y=V[:,1]+.1*fbm(U_,1.2,2,seed); V[:,[0,2]]*=(1+strata*np.sin(y*13))[:,None]
    V*=np.array(size)/2; V[:,1]=np.maximum(V[:,1],-flatb*size[1])
    for v,c in zip(bm.verts,V): v.co=c
    me=bpy.data.meshes.new('r'); bm.to_mesh(me); bm.free(); ob=bpy.data.objects.new('r',me); bpy.context.collection.objects.link(ob); m=ob.modifiers.new('d','DECIMATE'); m.ratio=min(1,tris/len(me.polygons)); e=ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); bm=bmesh.new(); bm.from_mesh(e); bpy.data.objects.remove(ob); return bm
def rockcol(base,moss=None,seed=0,top=.0):
    b=H(base)
    def f(P,C):
        Q=P.reshape(-1,3); n=fbm(Q,.35,3,seed+3)[:,None]; c=b*(1+.16*n)
        if moss is not None:
            q=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]); q/=np.maximum(np.linalg.norm(q,axis=1,keepdims=True),1e-9); up=np.repeat(q[:,1],3)[:,None]; w=np.clip((up-.72+.25*n)/.2,0,1); c=c*(1-w)+H(moss)*(1+.15*n)*w
        return c.reshape(P.shape)
    return f
def rock(size,seed,base='#a3a6ad',moss='#7da05a',**k):
    p=Part(); bm=sculpt(size,seed,**k); p.put(bm,'Rock',base,0,edge=1,ang=24,grid=False,tint=rockcol(base,moss,seed),at=(0,.35*size[1]*.9,0)); return p
def island():
    p=Part(); g=np.random.default_rng(8)
    spikes=[(0,0,11,17)]+[(5.2*math.cos(k*1.05+.3),5.2*math.sin(k*1.05+.3),g.uniform(7,9),g.uniform(8,13)) for k in range(6)]+[(8*math.cos(k*.7+.1),8*math.sin(k*.7+.1),g.uniform(4.6,6),g.uniform(4.5,8)) for k in range(9)]
    for i,(x,z,w,h) in enumerate(spikes):
        bm=sculpt((w,h*2,w*g.uniform(.85,1.1)),20+i,cuts=16,div=4,strata=.05,rough=.09,tris=520 if i<7 else 300,flatb=9)
        for v in bm.verts: t=min(1,max(0,-v.co.y/h)); k=1-.62*t**1.2; v.co.x*=k; v.co.z*=k; v.co.y=min(v.co.y,.6+.2*math.sin(v.co.x))
        p.put(bm,'Rock','#94836e',0,ang=30,edge=1,grid=False,tint=rockcol('#94836e',None,i),at=(x,-.3,z))
    n=44; a=np.arange(n)*2*math.pi/n; q=np.c_[np.cos(a),np.zeros(n),np.sin(a)]; k=10.6*(1+.09*fbm(q,1.5,3,2)); L_=lambda m,y,w=0:[A(k[i]*m*math.cos(t),y-w*(.4+.6*abs(math.sin(i*1.9))),k[i]*m*math.sin(t)) for i,t in enumerate(a)]
    p.loft([L_(.97,-.3,1.4),L_(1.03,-.2,.9),L_(1.05,.35),L_(.98,.85),L_(.8,1.05),L_(.4,1.12)],'Leaf','#6fb04a',0,cap=(0,1),ang=60,grid=False); return p
def hedge():
    p=Part(); w=19.7; p.box(0,-.4,0,w,1.8,3,'Stone','#d9d3c4',.18); p.box(0,1.4,0,w,.5,3.5,'Stone','#f0ebdd',.12)
    bm=bmesh.new(); bmesh.ops.create_grid(bm,x_segments=1,y_segments=1,size=1); bm.free(); bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1); bmesh.ops.subdivide_edges(bm,edges=bm.edges[:],cuts=7,use_grid_fill=True)
    V=np.array([v.co[:] for v in bm.verts]); r=np.maximum(1,(np.abs(V[:,1:])**6).sum(1)**(1/6)*2/1.0)[:,None]; Q=V*A(w,5.6,2.6); d=.42*fbm(Q,.45,3,3); nn=V/np.maximum(np.linalg.norm(V[:,1:],axis=1),.05)[:,None]*A(0,1,1); edge=np.clip((w/2-np.abs(Q[:,0]))/1.0,0,1)
    Q+=nn*(d*edge)[:,None]; c=(np.abs(V[:,1])>.42)&(np.abs(V[:,2])>.42); Q[c]*=A(1,.93,.8)
    for v,q in zip(bm.verts,Q): v.co=q
    p.put(bm,'Leaf','#5f9e41',0,ang=70,edge=1,grid=False,at=(0,4.6,0),tint=lambda P,C:C*(.72+.34*np.clip((P[:,:,1:2]-1.9)/5.4,0,1)))
    p.box(w/2,-.4,0,2.7,9.4,4,'Stone','#ece6d6',.25); p.box(w/2,8.9,0,3.5,.8,4.8,'Stone','#f7f3e8',.2); p.lathe([(0,0),(1.1,0),(.6,.5),(1.15,1.5),(.9,2.5),(0,2.9)],'Gold','#ffd05a',16,at=(w/2,9.7,0),closed=False,cap=(0,0)); return p
def hay(p,x,y,z,turn=0): # square bale with strings
    T=Ry(turn); p.box(x,y,z,5.2,2.7,2.9,'Cloth','#d9b65a',.3,T,tint=lambda P,C:C*(1+.1*np.sin(P[:,:,1:2]*9))); 
    for q in(-1.3,1.3): o=T@A(q,0,0); p.box(x+o[0],y-.02,z+o[2],.16,2.78,2.98,'Plain','#9c3f36',.03,T)
def cover1():
    p=Part(); [hay(p,(i-1)*5.35,0,0) for i in range(3)]; [hay(p,(i-.5)*5.35,2.72,.1,2) for i in range(2)]; hay(p,0,5.44,0,-3); p.block(0,0,0,16,2.7,3); p.block(0,2.7,0,10.6,2.7,3); p.block(0,5.4,0,5.2,2.7,3); return p
def cover2(): # wall of planks with a window to fly through
    p=Part()
    for i in range(9):
        x=(i-4)*1.65; c=('#b98652','#a97643','#c69560')[i%3]
        if 2<i<6: p.box(x,0,0,1.6,4.2,.5,'Wood',c,.08); p.box(x,9.4,0,1.6,3.2+.4*(i%2),.5,'Wood',c,.08)
        else: p.box(x,0,0,1.6,12.4+.5*(i%2),.5,'Wood',c,.08)
    for y in(1.4,3.4,9.9,11.6): p.box(0,y,-.5,14.8,.8,.45,'Wood','#8a5a30',.08)
    for s in(-1,1): p.box(s*6.6,0,-.9,.9,13.4,.9,'Wood','#7a4c27',.1); p.box(s*6.6,0,-3,.7,8.6,.7,'Wood','#7a4c27',.1,Rx(24)); p.block(s*4.95,0,-.2,5,13,1)
    p.band([(-2.45,4.2),(2.45,4.2),(2.45,9.4),(-2.45,9.4)],-.1,.45,-.5,.45,'Plain','#ffc93c',.08,closed=True); p.block(0,0,-.2,4.9,4.2,1); p.block(0,9.4,-.2,4.9,3.4,1); return p
def cover3(): # tyres and barrels
    p=Part()
    for x,z,n in((-3.4,0,4),(0,.2,5),(3.4,0,4),(-1.7,2.6,2)):
        for k in range(n): p.lathe([(1.0,0),(1.5,0),(1.85,.3),(1.85,.95),(1.5,1.25),(1.0,1.25),(.85,1.0),(.85,.25)],'Plain','#34373f' if k%2 else '#3d414b',18,at=(x,k*1.27,z),bevel=.08); p.lathe([(1.86,.5),(1.9,.55),(1.9,.7),(1.86,.75)],'Plain',('#ef4352','#f4f6fb')[k%2],18,at=(x,k*1.27,z))
        p.block(x,0,z,3.2,1.27*n,3.2)
    barrel(p,6.8,.4,'#2f80f5'); barrel(p,-6.6,.6,'#ffb52e'); return p
MAKE={'Boulder1':lambda:rock((9,6,7.5),1),'Boulder2':lambda:rock((6,4.4,5),2,tris=450),'Boulder3':lambda:rock((7,9.5,6.4),3,strata=.03),'Isle':island,'Hedge':hedge,'LaneHay':cover1,'LaneWall':cover2,'LaneTyres':cover3}
if __name__=='__main__':
    import lview as view,pickle; out={}; view.clear(); x=-52; view.MATS['Rock']=(0,.9)
    for n,f in MAKE.items(): p=f(); D=finish(p,floor=n!='Isle',ao=.8 if 'Bould' in n else .62); out[n]=(D,p.B); print(n,{k:len(v[2]) for k,v in D.items()}); view.add(D,(x,20 if n=='Isle' else 0,0 if n!='Isle' else -10),25 if 'Bould' in n else 0); x+=15 if 'Bould' in n else 20
    pickle.dump(out,open('b_land.pkl','wb')); view.shot((0,30,95),(14,6,0),56,1500,560,'v_land.png',16)
