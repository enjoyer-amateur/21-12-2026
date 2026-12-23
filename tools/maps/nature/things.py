"""Real things for the maps: houses, log cabins, cliffs, boulders, firs, desert plants. Made with Blender, saved to things.pkl.
Zones (materials in the game): P paint, A plaster, B brick, T roof tiles, H shingles, W wood, C concrete, K rock, S snow, D sand, N leaves, V window glass, G glow, R rest."""
import sys; sys.path.insert(0,'/root/lo'); sys.path.insert(0,'/root/mp')
import forge; forge.LIT=tuple('PABTHWCKSDNR'); forge.CELL=9.0
from forge import *; from land import sculpt,fbm; import pickle
def noise3(P,f,o=3,s=0): return fbm(np.asarray(P),f,o,s)
WHITE='#f1efe9'; DARK='#33383f'
class B(Part):
    def b(s,x,y,z,w,h,d,zone,col,bevel=0,T=None,**k): return s.box(x,y,z,w,h,d,zone,col,bevel,T,grid=zone in 'PB' or (zone=='C' and w*h>100),**k)
    def onwall(s,x,y,side,depth,w,h,t,zone,col,out=0,bevel=0,u=0): # side: 0 front +z, 1 right +x, 2 back, 3 left. x along the wall, seen from outside
        T=Ry([0,90,180,270][side]); p=T@A(x,0,depth+out+t/2); return s.box(p[0],y,p[2],w,h,t,zone,col,bevel,T,grid=False)
def window(p,x,y,side,dep,w=3,h=4,shut=None,cross=True,frame=WHITE,sill='#cfcac0'):
    o=p.onwall; o(x,y,side,dep,w,h,.12,'V','#3d5468',.02); f=.32
    o(x,y-.1,side,dep,w+2*f,f,.3,'R',frame); o(x,y+h-f+.1,side,dep,w+2*f,f,.3,'R',frame); [o(x+s*(w/2+f/2-.05),y,side,dep,f,h,.3,'R',frame) for s in(-1,1)]
    if cross: o(x,y,side,dep,.16,h,.2,'R',frame); o(x,y+h*.6,side,dep,w,.16,.2,'R',frame)
    o(x,y-.42,side,dep,w+1.1,.32,.62,'C',sill)
    if shut: [o(x+s*(w/2+.95),y-.1,side,dep,1.25,h+.2,.22,'W',shut) for s in(-1,1)]
def door(p,x,side,dep,col,w=3.4,h=7.2,step=True,y=1.2):
    o=p.onwall; o(x,y,side,dep,w,h,.2,'W',col,.02); [o(x+q*.75,y+h*k,side,dep,1.1,h*.34,.1,'W',tuple(H(col)*.8) if 0 else col,.2) for q in(-1,1) for k in(.1,.52)]; o(x,y+h,side,dep,w+.9,.5,.5,'R',WHITE); [o(x+s*(w/2+.2),y,side,dep,.45,h,.42,'R',WHITE) for s in(-1,1)]; o(x+1.2,y+h*.45,side,dep,.25,.25,.3,'R','#d8b04a',.2)
    if step: o(x,0,side,dep,w+2,y*.5,3.0,'C','#b8b5ad'); o(x,0,side,dep,w+1.4,y,1.7,'C','#c4c1b9')
def gable(p,w,d,y,rise,over=1.6,zone='T',col='#a4503a',wall=('A','#ffffff'),x=0,z=0,turn=0,rows=6,th=.5,fill=True):
    """roof with the ridge along x; tiles lie in rows"""
    T0=Ry(turn); W2=w/2+over*.8; run=d/2+over; r2=rise*(run/(d/2)); L=math.hypot(run,r2); an=math.degrees(math.atan2(r2,run)); y1=y+rise
    P=lambda q:T0@q+A(x,0,z)
    for s in(-1,1):
        for i in range(rows):
            a,b=i/rows,(i+1)/rows; mid=(a+b)/2; c=A(0,y1-r2*mid+.12+.10,s*run*mid); T=T0@Rx(s*an); g=.93+.1*((i*5)%3)/2; q=P(c); p.box(q[0],q[1]-th/2,q[2],2*W2,th,L/rows+.35,zone,H(col)*g,0,T@Rx(s*-2.2),grid=False,edge=1)
        for e in(-1,1): # board at the gable end
            c=P(A(e*(W2+.05),y1-r2*.5-.25,s*run*.5)); p.box(c[0],c[1]-.4,c[2],.3,.85,L,'W',WHITE,0,T0@Rx(s*an),grid=False)
        c=P(A(0,y-(r2-rise)-.35,s*(run+.12))); p.box(c[0],c[1]-.25,c[2],2*W2,.45,.45,'R','#8f969c',0,T0,grid=False)
    c=P(A(0,y1+.38,0)); p.box(c[0],c[1]-.25,c[2],2*W2+.1,.5,1.0,zone,H(col)*.85,.1,T0,grid=False)
    if fill:
        for e in(-1,1): c=P(A(e*(w/2-.2),0,0)); p.slab([(-d/2,y-.1),(d/2,y-.1),(0,y1)],-.2,.2,wall[0],wall[1],T=T0@Ry(90),at=(c[0],0,c[2]),bevel=0,grid=False)
def chimney(p,x,z,y,h,w=2.6,d=2.0,col='#9a5240'): p.b(x,y,z,w,h,d,'B',col); p.b(x,y+h,z,w+.6,.5,d+.6,'C','#b9b4aa'); [p.lathe([(0,0),(.42,0),(.34,1.3),(.5,1.4),(.5,1.7),(0,1.7)],'R','#b5613f',8,at=(x+q*.62,y+h+.5,z),closed=False,cap=(0,0),grid=False) for q in(-1,1)]
def drain(p,x,z,y): p.lathe([(0,0),(.16,0),(.16,y),(0,y)],'R','#8f969c',6,at=(x,0,z),closed=False,cap=(0,0),grid=False)
def cottage():
    p=B(); w,d=24,17; p.b(0,-3,0,w+.5,4.2,d+.5,'C','#a7a39b'); p.b(0,1.2,0,w,9,d,'P','#ffffff'); gable(p,w,d,10.2,8,zone='T',col='#a85a40',wall=('P','#ffffff'))
    door(p,-1,0,d/2,'#5b7f6a'); [window(p,x,3.8,0,d/2,shut='#5b7f6a') for x in(-8,7)]; [window(p,x,3.8,2,d/2) for x in(-7.5,0,7.5)]; [window(p,q,3.8,s,w/2) for s in(1,3) for q in(-4,4)]; [window(p,0,12,s,w/2,2.6,3) for s in(1,3)]
    p.b(-1,9.2,d/2+1.4,6,.35,3.2,'T','#a85a40',0,Rx(16)); [p.b(-1+s*2.6,1,d/2+2.6,.35,8,.35,'W',WHITE) for s in(-1,1)]; p.b(-1,0,d/2+2,6.6,.9,3.6,'C','#c4c1b9')
    chimney(p,6,-2.6,13,8.4); drain(p,w/2+.2,d/2+.2,10); return p
def villa():
    p=B(); w,d=27,18; p.b(0,-3,0,w+.5,4.2,d+.5,'C','#a7a39b'); p.b(0,1.2,0,w,17.4,d,'P','#ffffff'); p.b(0,9.6,0,w+.3,.6,d+.3,'R','#e8e4da'); gable(p,w,d,18.6,7.6,zone='T',col='#6e4338',wall=('P','#ffffff'))
    door(p,0,0,d/2,'#7a3b34'); [window(p,x,3.4,0,d/2,3.2,4.6) for x in(-9,-4.9,4.9,9)] ; [window(p,x,12,0,d/2,3,4.4,shut='#64707c') for x in(-9,0,9)]; [window(p,x,y,2,d/2) for x in(-9,-3,3,9) for y in(3.6,12)]; [window(p,q,y,s,w/2) for s in(1,3) for q in(-4.4,4.4) for y in(3.6,12)]; [window(p,0,19.4,s,w/2,2.4,2.8) for s in(1,3)]
    for x in(-7.5,7.5): p.b(x,20.4,5.2,4.6,3.8,4.6,'P','#ffffff'); gable(p,4.6,4.6,24.2,1.9,.5,'T','#6e4338',('P','#ffffff'),x,5.2,90,2,.35); window(p,x,21,0,7.5,2.4,2.6)
    p.b(0,9.2,d/2+1.7,7,.5,3.6,'C','#cfcac0'); [p.lathe([(0,0),(.45,0),(.36,8),(0,8)],'R',WHITE,8,at=(s*2.9,1.1,d/2+2.9),closed=False,cap=(0,0),grid=False) for s in(-1,1)]; p.b(0,0,d/2+2,7.6,1.1,4,'C','#c4c1b9'); chimney(p,-8,-3,21,8.6); drain(p,w/2+.2,d/2+.2,18.4); return p
def rowhouses():
    p=B(); d=17
    for i,c in enumerate(('#a5563f','#b3694a','#95493a')):
        x=(i-1)*15.6; p.b(x,-3,0,15.6,4,d+.3,'C','#8f8b84'); p.b(x,1,0,15.6-.02,18+i%2*1.0,d-.1*i,'B',c); door(p,x-4.4,0,d/2,('#2f4f6b','#3f6b4c','#7a3b34')[i],3.2,7); [window(p,x+q,y,0,d/2,3,h) for q,y,h in((2.6,3.4,5),(-4.4,11.4,4.6),(2.6,11.4,4.6))]; [window(p,x+q,y,2,d/2) for q in(-4,3) for y in(3.6,11.4)]
        o=p.onwall; o(x-4.4,8.9,0,d/2,5,.45,1.5,'C','#d8d2c4'); o(x,10.1,0,d/2,15.6,.5,.35,'C','#d8d2c4'); o(x,18+i%2,0,d/2,15.8,.8,.8,'C','#d8d2c4'); gable(p,15.6,d,19+i%2,6.2,.7,'H','#4c525b',('B',c),x,0,0,5,.4,True); chimney(p,x+6.2,0,22,7,2.2,3.2,'#8a4636')
        o(x+2.6,8.6,0,d/2,3.6,.4,.5,'C','#d8d2c4')
    return p
def flats():
    p=B(); w,d,n=40,19,5; p.b(0,-3,0,w+.6,4.2,d+.6,'C','#8f8b84'); p.b(0,1.2,0,w,n*8.4,d,'P','#ffffff')
    for f in range(n):
        y=1.2+f*8.4; p.b(0,y+7.9,0,w+.4,.5,d+.4,'C','#cfcac0')
        for x in(-15,-9.4,9.4,15): window(p,x,y+2.4,0,d/2,3.4,4.4,cross=False)
        for x in(-15,-7.5,0,7.5,15): window(p,x,y+2.4,2,d/2,3.4,4.4,cross=False)
        [window(p,0,y+2.4,s,w/2,3,4.4,cross=False) for s in(1,3)]
        if f: # balconies
            for s in(-1,1): p.b(s*3.4,y-.2,d/2+2.1,6,.5,4.2,'C','#b8b5ad'); p.b(s*3.4,y+.3,d/2+4.1,6,2.7,.16,'V','#8fb0c2'); [p.b(s*3.4+q*2.9,y+.3,d/2+2.1,.16,2.7,4,'R','#6d757d') for q in(-1,1)]; p.b(s*3.4,y+3,d/2+4.1,6.2,.25,.3,'R','#6d757d'); p.onwall(s*3.4,y+.4,0,d/2,4.6,6,.12,'V','#3d5468',.02); p.onwall(s*3.4,y+.4,0,d/2,.2,6,.22,'R',WHITE); p.onwall(s*3.4,y+6.4,0,d/2,5,.3,.3,'R',WHITE)
    door(p,0,0,d/2,'#2f4f6b',5,7); p.b(0,9,d/2+2,9,.6,5,'C','#8f8b84'); y=1.2+n*8.4; p.b(0,y,0,w+1,1.6,d+1,'C','#b8b5ad'); p.b(0,y+.6,0,w-1,.9,d-1,'C','#5d6066'); p.b(-9,y+1,0,8,5,8,'C','#a8a59d'); p.b(7,y+1.3,2,4,2.4,4,'R','#8f969c'); p.b(13,y+1.3,-3,4,2.4,4,'R','#8f969c'); p.b(-9,y+6,0,.18,9,.18,'R','#6d757d'); return p
def church():
    p=B(); w,d=18,38; ST_='#c9bda4'; p.b(0,-3,0,w+1,4,d+1,'C','#9a958b'); p.b(0,1,0,w,17,d,'C',ST_); gable(p,d,w,18,11,1.4,'H','#4f5862',('C',ST_),0,0,90,7,.5)
    for s in(1,3):
        for z in(-12,-4,4,12):
            o=p.onwall; o(z,6,s,w/2,2.6,8,.2,'V','#4d5f86',.02); [o(z+q*1.5,5.8,s,w/2,.5,8.4,.45,'C','#e0d6c0') for q in(-1,1)]; o(z,14.2,s,w/2,3.6,.6,.5,'C','#e0d6c0'); o(z,5.4,s,w/2,3.6,.5,.7,'C','#e0d6c0'); o(z,6,s,w/2,.16,8,.3,'R',DARK)
        for z in(-16,-8,0,8,16): o(z,0,s,w/2,1.6,12,1.5,'C','#b8ac94')
    p.b(0,-3,d/2+5,12,41,11,'C',ST_); 
    for y in(16,30): p.b(0,y,d/2+5,12.7,.7,11.7,'C','#e0d6c0')
    for s in(0,1,3):
        T=Ry([0,90,180,270][s]); q=T@A(0,0,(5.5 if s==0 else 6)); p.box(q[0],31.6,q[2]+d/2+5,3.6,5.6,.3,'V','#2a2f38',0,T,grid=False)
        q=T@A(0,0,(5.7 if s==0 else 6.2)); p.lathe([(0,-.1),(2,-.1),(2,.2),(0,.2)],'R','#f3efe2',20,T=T@Rx(90),at=(q[0],25,q[2]+d/2+5),closed=False,cap=(0,0),grid=False)
    p.loft([[A(x*q,y,z*q+d/2+5) for x,z in((-6.6,-6.1),(6.6,-6.1),(6.6,6.1),(-6.6,6.1))] for q,y in((1,38),(.8,41),(.03,64))],'H','#4f5862',0,grid=False); p.b(0,64,d/2+5,.3,5,.3,'R','#d8b04a'); p.b(0,66.6,d/2+5,2.2,.3,.3,'R','#d8b04a')
    door(p,0,0,d/2+10.5,'#5e3b28',5,9); return p
def works():
    p=B(); w,d=52,26; c='#8f4a38'; p.b(0,-3,0,w+.4,4,d+.4,'C','#8f8b84'); p.b(0,1,0,w,16,d,'B',c)
    for i in range(4):
        x=(i-1.5)*13; p.slab([(-6.5,17),(6.5,17),(6.5,24),(-6.5,17.6)],-d/2,d/2,'B',c,at=(x,0,0),bevel=0,grid=False); L=math.hypot(13,6.6); p.box(x,20.6,0,L+.3,.5,d+1,'H','#5a626b',0,Rz(math.degrees(math.atan2(6.4,13))),grid=False); p.b(x+6.55,18,0,.2,5,d-2,'V','#7f97a6')
        for s in(0,2): o=p.onwall; o(x*(1 if s==0 else -1),4,s,d/2,7,9,.2,'V','#4b6072',.02); [o(x*(1 if s==0 else -1)+q,4,s,d/2,.25,9,.3,'R',DARK) for q in(-3.5,-1.2,1.2,3.5)]; [o(x*(1 if s==0 else -1),4+q,s,d/2,7.2,.25,.3,'R',DARK) for q in(0,3,6,9)]; o(x*(1 if s==0 else -1),13.2,s,d/2,8,.8,.4,'C','#cfcac0')
    n=16; p.lathe([(0,0),(3.4,0),(3.4,3),(2.9,3.4),(2.2,48),(2.6,48.4),(2.6,50),(0,50)],'B','#9a5240',n,at=(-19,0,-d/2-6),closed=False,cap=(0,0),grid=False); [p.lathe([(r,y),(r+.12,y),(r+.12,y+1.6),(r,y+1.6)],'R','#e8e4da',n,at=(-19,0,-d/2-6),grid=False) for r,y in((2.36,42),(2.45,36))]; return p
# --- rocks and cliffs ----------------------------------------------------------------------------------------------
from land import rockcol
def boulders(L,th):
    base,moss={'grey':('#969a9f','#738f55'),'sand':('#bd8354','#d9ad74'),'snow':('#7f8b9b','#f2f6fb')}[th]; p=B()
    for i,(x,z,w,h,d,y) in enumerate(L):
        big=w*h>30; bm=sculpt((w*1.06,h*1.28,d*1.06),31+i*7+len(L),cuts=17,div=4,strata=.035 if th=='sand' else 0,rough=.05,tris=520 if big else 160,flatb=.3); n=np.array([v.co[:] for v in bm.verts]); p.put(bm,'K',base,0,edge=1,ang=24,grid=False,tint=(lambda f:(lambda P,C:f(P,C)))(cap(base,moss,i,th)),at=(x,y-n[:,1].min()-.15,z))
    return p
def cap(base,moss,seed,th):
    b=H(base); lo,hi={'snow':(.6,.8),'grey':(.74,.95),'sand':(.8,.98)}[th]
    def f(P,C):
        Q=P.reshape(-1,3); n=noise3(Q,.4,3,seed+3)[:,None]; c=b*(1+.2*n); 
        if th=='sand': c=c*(1+.13*np.sin(Q[:,1:2]*2.6+2*n))
        q=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]); q/=np.maximum(np.linalg.norm(q,axis=1,keepdims=True),1e-9); up=np.repeat(q[:,1],3)[:,None]; w=np.clip((up+.2*n-lo)/(hi-lo),0,1)*(1 if th!='grey' else .75); return np.clip(c*(1-w)+H(moss)*(1+.1*n)*w,0,1).reshape(P.shape)
    return f
R0=[(0,0,13,9.4,9,0),(3.4,3.6,10,5.8,9,0),(-4.4,-1,8,7.6,12,0),(6.4,-3,3.4,2,3,0),(-6,6,2.6,1.6,3,0)]; R1=[(-5.6,0,6.4,7.4,9.4,0),(5.6,0,6.4,6.8,9.4,0),(0,-4,8.4,3.6,3.6,0),(0,-.6,15,2.4,8,6),(8,5,3,1.8,3,0)]
def cliff(P_,y0,y1,th,relief=2.0,step=1.5,seed=0,hole=None,lip=True,closed=True,out=None,crisp=30,lean=.10):
    """rock wall round an outline (x,z): blocks, cracks, ledges. Only grows outwards, so what you bump into stays inside"""
    base,moss={'grey':('#8d9297','#6f9550'),'sand':('#bb7e50','#dcb27a'),'snow':('#77839a','#f3f7fb')}[th]; P_=np.array(P_,float); P2=np.r_[P_,P_[:1]] if closed else P_; L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P2,axis=0),axis=1))]; n=max(8,int(L[-1]/step)); t=np.linspace(0,L[-1],n+1)[:-1] if closed else np.linspace(0,L[-1],n+1); Q=np.stack([np.interp(t,L,P2[:,k]) for k in(0,1)],1); m=len(Q)
    ar=.5*np.sum(P_[:,0]*np.roll(P_[:,1],-1)-np.roll(P_[:,0],-1)*P_[:,1]); e=np.roll(Q,-1,0)-np.roll(Q,1,0) if closed else np.gradient(Q,axis=0); e/=np.maximum(np.linalg.norm(e,axis=1,keepdims=True),1e-9); no=np.stack([e[:,1],-e[:,0]],1)*(1 if ar>0 or not closed else -1); no=no if out is None else no*np.sign(no@np.array(out))[:,None]
    ys=np.linspace(y0-.6,y1,max(4,int((y1-y0)/step)+1)); V=[]; g=np.random.default_rng(seed); Hh=y1-y0
    pts=np.array([(q[0],y,q[1]) for y in ys for q in Q]); block=noise3(pts*A(1,.55,1),.16,1,seed)*.9+noise3(pts*A(1,.8,1),.4,2,seed+5)*.55; cell=np.floor((block+1)*3.2)/3.2-1; crack=np.minimum(0,np.abs(noise3(pts*A(1,.3,1),.22,1,seed+9))-.09)*9; led=.25*np.sin(pts[:,1]*(1.5 if th!='sand' else 2.2)+noise3(pts,.1,1,seed+2)*3); o=(.55+.62*cell+.38*block+crack*.6+led*(1.4 if th=='sand' else .7)).clip(-.05,None)*relief+(y1-pts[:,1])*lean; fade=np.clip((y1-pts[:,1])/2.2,.12,1); o=np.maximum(o*fade,.17)
    V=pts.copy(); V[:,[0,2]]+=np.tile(no,(len(ys),1))*o[:,None]; F=[]; mm=m if closed else m-1
    for r in range(len(ys)-1):
        for c in range(mm):
            a,b=r*m+c,r*m+(c+1)%m; ce=(pts[a]+pts[b])/2
            if hole and hole(ce[0],(ys[r]+ys[r+1])/2,ce[2]): continue
            F.append((a,b,b+m,a+m))
    bm=bmesh.new(); vv=[bm.verts.new(v) for v in V]; [bm.faces.new([vv[i] for i in f]) for f in F]; bm.normal_update(); f0=max(bm.faces,key=lambda f:f.calc_area()); 
    return bm,Q,no,(base,moss)
def putcliff(p,args,th,**k):
    bm,Q,no,(base,moss)=cliff(*args,th,**k); me=bpy.data.meshes.new('c'); [bm.verts.remove(v) for v in list(bm.verts) if not v.link_faces]; bm.to_mesh(me); bm.free(); ob=bpy.data.objects.new('c',me); bpy.context.collection.objects.link(ob); m=ob.modifiers.new('d','DECIMATE'); m.ratio=k.get('keep',.5) if 0 else .55; e=ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); e.calc_loop_triangles(); V=np.empty(len(e.vertices)*3); e.vertices.foreach_get('co',V); V=V.reshape(-1,3); T=np.empty(len(e.loop_triangles)*3,int); e.loop_triangles.foreach_get('vertices',T); T=T.reshape(-1,3); bpy.data.objects.remove(ob)
    P=V[T]; f=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]); f/=np.maximum(np.linalg.norm(f,axis=1,keepdims=True),1e-9); c=P.mean(1); d2=((c[:,None,[0,2]]-Q[None])**2).sum(2).argmin(1); w=(f[:,0]*no[d2,0]+f[:,2]*no[d2,1])<0; P[w]=P[w][:,::-1]; f[w]*=-1
    # normals: neighbours within 34 degrees melt together
    acc={}; key=np.round(P*50).astype(int)
    for i in range(len(P)):
        for j in range(3): acc.setdefault(tuple(key[i,j]),[]).append(i)
    N=np.empty_like(P)
    for i in range(len(P)):
        for j in range(3): q=acc[tuple(key[i,j])]; g=f[q]; g=g[g@f[i]>.83]; s=g.sum(0); N[i,j]=s/np.linalg.norm(s)
    C=np.clip(cap(base,moss,3,th)(P,None),0,1); p.L.append(('K',P,N,C))
def hill(rings,th,top,lipc=None):
    """round hill in steps, a cliff round each step"""
    p=B(); tcol={'snow':'#f0f5fb','sand':'#dcb27a','grey':'#7d9b58'}[th]; tz={'snow':'S','sand':'D','grey':'N'}[th]
    for k,(cx,cz,r,y0,y1,inner) in enumerate(rings):
        a=np.linspace(0,2*np.pi,73)[:-1]; P_=[(cx+r*math.cos(t),cz+r*math.sin(t)) for t in a]; putcliff(p,(P_,y0,y1),th,relief=1.5,step=1.35,seed=3+k,lean=.05)
        n=72; w=lambda q,y,b=0:[A(cx+(q+b*.5*math.sin(5*t+k)+b*.35*math.sin(11*t))*math.cos(t),y,cz+(q+b*.5*math.sin(5*t+k)+b*.35*math.sin(11*t))*math.sin(t)) for t in np.linspace(0,2*np.pi,n+1)[:-1]]
        L_=[w(r-.4,y1-.9,.6),w(r+.9,y1-.75,1),w(r+1.2,y1-.3,1),w(r+.7,y1-.0,.8),w(r-.8,y1+.06),w((r+inner)/2,y1+.07),w(max(inner-1,.0),y1+.07)]; p.loft(L_,tz,tcol,0,ang=60,grid=False,edge=1,tint=lambda P,C:C*(1+.05*noise3(P.reshape(-1,3),.12,2,4).reshape(P.shape[:2])[...,None]))
    return p
def hillw(): return hill([(0,0,46,0,7,28),(0,0,29,7,14,0)],'snow','S')
def hillr(): return hill([(0,0,48,0,7,31),(2,-4,33,7,14,0)],'sand','D') # radar hill, place at 150,-108
LOG,LOG2='#8a5c38','#9c6b43'
def hille():
    p=B(); th='snow'; pr=[(-48,-40),(48,-40),(48,40),(-48,40)]; hole=lambda x,y,z:abs(x)>47.5 and abs(z)<14 and y<13
    putcliff(p,(pr,0,18),th,relief=1.5,step=1.6,seed=8,hole=hole,lean=.04)
    q=off(np.array(pr,float),0); L_=[]; m=36
    def rr(o,y,b=0):
        out=[]; P2=np.r_[np.array(pr,float),[pr[0]]]; L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P2,axis=0),axis=1))]; 
        for t in np.linspace(0,L[-1],4*m+1)[:-1]: x,z=np.interp(t,L,P2[:,0]),np.interp(t,L,P2[:,1]); s=(1+(o+b*(.5*math.sin(t*.35)+.35*math.sin(t*.81)))/45); out.append(A(x*s,y,z*(1+(o+b*(.5*math.sin(t*.35)+.35*math.sin(t*.81)))/38)))
        return out
    p.loft([rr(-.4,17.1,.6),rr(.9,17.25,1),rr(1.2,17.7,1),rr(.7,18.0,.8),rr(-.8,18.06),rr(-14,18.07),rr(-36,18.07)],'S','#f0f5fb',0,ang=60,grid=False,edge=1,cap=(0,1))
    # tunnel: rock inside, timber frames, rails
    u=np.linspace(-48.6,48.6,40); pro=[(14.2,-.2),(13.7,3),(13.8,7),(13.2,11),(11,12.9),(5,13.1),(-5,13.1),(-11,12.9),(-13.2,11),(-13.8,7),(-13.7,3),(-14.2,-.2)]
    G=np.array([[A(x,y-abs(.35*noise3(np.array([[x,y,z]]),.3,2,4)[0]),z-np.sign(z)*abs(.5*noise3(np.array([[x,y,z]]),.35,2,9)[0])) for z,y in pro] for x in u]); P=[]
    for i in range(len(u)-1):
        for j in range(len(pro)-1): a,b,c,d=G[i,j],G[i,j+1],G[i+1,j+1],G[i+1,j]; P+=[(a,b,c),(a,c,d)]
    P=np.array(P); f=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]); f/=np.linalg.norm(f,axis=1,keepdims=True); c=P.mean(1); w=(f[:,1]*(5-c[:,1])+f[:,2]*(-c[:,2]))<0; P[w]=P[w][:,::-1]; f[w]*=-1; p.L.append(('K',P,np.repeat(f[:,None],3,1),np.clip(H('#66707f')*(1+.25*noise3(P.reshape(-1,3),.3,3,2))[:,None],0,1).reshape(P.shape)))
    for x in(-47.6,-32,-16,0,16,32,47.6):
        for z in(-1,1): p.b(x,0,z*12.7,1.5,12.2,1.5,'W',LOG,.12); p.box(x,9.6,z*11.2,1,3.8,1,'W',LOG2,.1,Rx(z*42),grid=False)
        p.b(x,11.6,0,1.6,1.4,27,'W',LOG,.12)
    for s in(-1,1): p.b(s*49.4,14.4,0,.6,2.8,11,'W','#b98552',.1); p.b(s*49.2,0,-12.9,2.2,13,2.2,'W',LOG,.2); p.b(s*49.2,0,12.9,2.2,13,2.2,'W',LOG,.2); p.b(s*49.2,12.4,0,2.4,1.9,30,'W',LOG,.2); p.b(s*49.9,10.6,0,1,1.2,1,'G','#ffcf7a'); p.b(s*49.4,13.9,0,3.2,.5,31,'S','#f0f5fb',.2)
    for z in(-1.8,1.8): p.b(0,.12,z,98,.22,.3,'R','#8b97a5')
    [p.b(-47+i*3.2,.02,0,.9,.16,5.4,'W','#5c3f28') for i in range(30)]
    return p
def cliffbox(w,d,h,th,relief,sides='nesw'):
    p=B(); putcliff(p,([(-w/2,-d/2),(w/2,-d/2),(w/2,d/2),(-w/2,d/2)],0,h),th,relief=relief,step=1.5 if h>12 else .9,seed=int(w+d),lean=.045); return p
def bankwall(d,h): # river bank, 1.2 thick, looks to -x and +x
    p=B(); [putcliff(p,([(s*.6,-d/2),(s*.6,d/2)],0,h),'snow',relief=.55,step=.8,seed=int(d)+s,closed=False,out=(s,0),lean=.03) for s in(-1,1)]; p.loft([[A(x+.25*math.sin(z*.6+x),y,z) for x,y in((-1.5,h-.5),(-1.6,h+.02),(-1.0,h+.3),(1.0,h+.3),(1.6,h+.02),(1.5,h-.5))] for z in np.linspace(-d/2,d/2,max(4,int(d/2.2)))],'S','#f0f5fb',0,ang=60,grid=False,edge=1); return p
# --- winter --------------------------------------------------------------------------------------------------------
def fir(seed=3,snow=True):
    """branches in whorls, every branch a drooping fan with snow on it. 25 high"""
    p=B(); g=np.random.default_rng(seed); p.lathe([(0,-.5),(.85,-.5),(.6,6),(.3,17),(.05,25),(0,25)],'W','#5c4330',8,closed=False,cap=(0,0),grid=False); tri=[];sn=[]
    y=2.6; k=0
    while y<23.6:
        t=(y-2.6)/21; R_=6.6*(1-t)**.85+.5; n=int(8-3*t); a0=g.uniform(0,6.28)
        for i in range(n):
            a=a0+2*math.pi*i/n+g.uniform(-.2,.2); r=R_*g.uniform(.82,1.12); dr=.34+.25*(1-t); wd=r*.40*(1.15-.2*t)+.25; D=A(math.cos(a),0,math.sin(a)); Sx=A(-math.sin(a),0,math.cos(a)); c0=A(0,y+.4,0)
            tip=c0+D*r+A(0,-dr*r,0); m1=c0+D*r*.38+A(0,-dr*r*.18,0); m2=c0+D*r*.72+A(0,-dr*r*.55,0); s1,s2=Sx*wd*.8,Sx*wd; dn=A(0,-.42*wd,0)
            L_=[(c0,m1,m1+s1+dn),(c0,m1-s1+dn,m1),(m1,m2,m2+s2+dn),(m1,m2+s2+dn,m1+s1+dn),(m1,m2-s2+dn,m2),(m1,m1-s1+dn,m2-s2+dn),(m2,tip,m2+s2+dn),(m2,m2-s2+dn,tip)]
            tri+=[(np.array(q),t,j) for j,q in enumerate(L_)]
            if snow: u=A(0,.13,0); f=.62; sn+=[np.array(q)+u for q in((c0+D*r*.15,m1,m1+s1*f+dn*f),(c0+D*r*.15,m1-s1*f+dn*f,m1),(m1,m2,m2+s2*f+dn*f),(m1,m2+s2*f+dn*f,m1+s1*f+dn*f),(m1,m2-s2*f+dn*f,m2),(m1,m1-s1*f+dn*f,m2-s2*f+dn*f),(m2,tip+(m2-tip)*.12,m2+s2*f+dn*f),(m2,m2-s2*f+dn*f,tip+(m2-tip)*.12))]
        y+=1.95*(1-.42*t); k+=1
    def add(Ts,zone,col):
        P=np.array(Ts); f=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]); f/=np.maximum(np.linalg.norm(f,axis=1,keepdims=True),1e-9); w=f[:,1]<0; P[w]=P[w][:,::-1]; f[w]*=-1; c=P.mean(1); o=c*A(1,0,1); o/=np.maximum(np.linalg.norm(o,axis=1,keepdims=True),1e-9); N=f*.55+o*.35+A(0,.35,0); N/=np.linalg.norm(N,axis=1,keepdims=True); p.L.append((zone,P,np.repeat(N[:,None],3,1),col)); return P
    P=np.array([q[0] for q in tri]); rr=np.hypot(P[:,:,0],P[:,:,2])/(6.6*(1-np.clip((P[:,:,1]-2)/23,0,.97))**.85+.5); C=H('#2f5a3f')*(.62+.55*np.clip(rr,0,1))[...,None]*np.array([.94+.12*((q[2]*7+int(q[1]*40))%5)/4 for q in tri])[:,None,None]; add([q[0] for q in tri],'N',np.clip(C,0,1))
    if snow: add(sn,'S',np.broadcast_to(H('#eef4fb'),(len(sn),3,3)).copy())
    return p
def snowbush():
    p=B()
    for x,z,r,h,s in((0,0,3.2,4.8,5),(1.8,1.4,2.2,3.4,8),(-1.7,1.1,2.0,3.1,11)):
        bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=3,radius=1); V=np.array([v.co[:] for v in bm.verts]); d=1+.22*noise3(V,2.4,2,s); V=V*d[:,None]*A(r,h*.62,r)+A(0,h*.42,0); V[:,1]=np.maximum(V[:,1],-.2)
        for v,q in zip(bm.verts,V): v.co=q
        def tn(P,C):
            f=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]); f/=np.maximum(np.linalg.norm(f,axis=1,keepdims=True),1e-9); w=np.clip((f[:,1]-.45+.4*noise3(P.mean(1),1.2,2,s))/.12,0,1)[:,None,None]; return H('#3c7350')*(.8+.3*np.clip(P[:,:,1:2]/h,0,1))*(1-w)+H('#f0f5fb')*w
        p.put(bm,'N','#3c7350',0,edge=1,ang=50,grid=False,at=(x,0,z),tint=tn)
    return p
def snowbank():
    p=B(); n,k=26,12; G=[[None]*n for _ in range(k)]
    for j,v in enumerate(np.linspace(-1,1,k)):
        for i,u in enumerate(np.linspace(-1,1,n)): e=(abs(u)**4+abs(v)**2.2); y=3.9*max(0,1-e)**.7*(1+.10*math.sin(u*6+1)+.08*math.sin(u*13+v*3)); G[j][i]=A(u*9.8*(1+.05*math.sin(v*4)),y-.25,v*3.7*(1+.08*math.sin(u*5)))
    bm=bmesh.new(); vv=[[bm.verts.new(q) for q in r] for r in G]; [bm.faces.new((vv[j][i],vv[j+1][i],vv[j+1][i+1],vv[j][i+1])) for j in range(k-1) for i in range(n-1)]; p.put(bm,'S','#f2f6fb',0,edge=1,ang=80,grid=False,tint=lambda P,C:C*(.88+.12*np.clip(P[:,:,1:2]/2.5,0,1))); 
    P=p.L[-1]; f=np.cross(P[1][:,1]-P[1][:,0],P[1][:,2]-P[1][:,0]); w=f[:,1]<0; P[1][w]=P[1][w][:,::-1]; P[2][P[2][:,:,1]<0]*=-1; return p
def cabin(w,d,h,sides,parts,seed=1):
    p=B(); g=d*.36; r_=np.random.default_rng(int(seed)); GR='#5f7f6a'
    def log(at,T,l,r,c): p.lathe([(0,-l/2),(r*.96,-l/2),(r*1.05,-l/2+.12),(r*1.05,l/2-.12),(r*.96,l/2),(0,l/2)],'W',c,9,T=T@Rz(90),at=at,closed=False,cap=(0,0),grid=False)
    for q in parts:
        if q.get('roof'): continue
        T=Ry(q['r']); 
        if q['w']>1.6:
            n=max(1,round(q['h']/1.2)); r=q['h']/n/2
            for i in range(n): log((q['x'],q['y']+r+2*r*i,q['z']),T,q['w'],r,H(LOG)*(.86+.2*r_.random()))
        else: p.b(q['x'],q['y'],q['z'],q['w']+.1,q['h'],q['d'],'W',H(LOG)*.75,0,T)
    n=round(h/1.2); r=h/n/2 # log ends cross at the corners
    for a in(-1,1):
        for b in(-1,1):
            for i in range(n): c=(a*(w/2-.7),r+2*r*i,b*(d/2-.7)); log((c[0]+a*.35,c[1],c[2]),np.eye(3),4.0,r*1.03,H(LOG2)*(.9+.2*r_.random())) if i%2 else log((c[0],c[1],c[2]+b*.35),Ry(90),4.0,r*1.03,H(LOG)*(.9+.2*r_.random()))
            bm=sculpt((4.4,2.0,4.4),int(50+a*3+b),cuts=12,div=3,tris=90,flatb=.4); p.put(bm,'K','#7d8794',0,edge=1,ang=28,grid=False,at=(a*(w/2-.4),.35,b*(d/2-.4)))
    for i,(k,(px,pz,ln)) in enumerate(zip(sides,((0,-d/2+.7,w),(w/2-.7,0,d-2.8),(0,d/2-.7,w),(-w/2+.7,0,d-2.8)))):
        T=Ry({0:0,1:-90,2:180,3:90}[i])
        def Bx(x,y,z,W,Hh,D,c,zone='W',b=.08): q=T@A(x,0,z)+A(px,0,pz); p.box(q[0],y,q[2],W,Hh,D,zone,c,b,T,grid=False)
        if k=='D': [Bx(s*5.4,0,0,1,min(10,h-1),2.2,GR) for s in(-1,1)]; Bx(0,min(10,h-1),0,12.4,1,2.3,GR); Bx(0,0,-1.8,10.6,.35,3,'#8b97a8','C'); Bx(0,min(11,h-.6),-1.9,13,.35,2.6,LOG2); Bx(0,min(11.3,h-.3),-2.0,13.4,.45,3,'#f2f6fb','S',.18); Bx(3.9,min(8,h-3),-1.4,.8,1.2,.8,'#ffcf7a','G',0)
        if k=='W': Bx(0,3.1,0,ln,.5,2.3,GR); Bx(0,3.55,-1.05,ln,.35,.8,'#f2f6fb','S',.14); Bx(0,7.7,0,ln,.5,2.3,GR); [Bx(-ln/2+ln*j/4,3.4,0,.45,4.5,1.7,GR) for j in range(1,4)]
        if k=='B': [Bx(s*1.55,2.9,0,.5,3.4,2.2,GR) for s in(-1,1)]; Bx(0,2.7,0,4,.5,2.3,GR); Bx(0,5.9,0,4,.5,2.3,GR); Bx(0,3.18,-1.05,3.6,.3,.8,'#f2f6fb','S',.1)
    p.b(0,h,0,w+.5,.6,d+.5,'W',H(LOG)*.8,.08)
    for s in(-1,1): # gable: upright boards cut along the roof, round attic window
        m=round((d+.2)/1.45); bw=(d+.2)/m
        for i in range(m):
            z0=-d/2-.1+i*bw; z1=z0+bw-.07; hh=lambda z:max(.05,(g+.55)*(1-abs(z)/(d/2+.35))); L_=[(z0,0),(z1,0),(z1,hh(z1))]+([(0,hh(0))] if z0<0<z1 else [])+[(z0,hh(z0))]; p.slab(L_,-.32,.32,'W',H(LOG2)*(.86+.22*r_.random()),T=Ry(90),at=(s*(w/2-.55),h+.55,0),bevel=0,grid=False)
        p.lathe([(1.05,-.2),(1.5,-.2),(1.5,.35),(1.05,.35)],'W',GR,18,T=Ry(90*s)@Rx(90),at=(s*(w/2-.2),h+g*.42,0),grid=False); p.lathe([(0,.05),(1.1,.05)],'G','#ffd58a',18,T=Ry(90*s)@Rx(90),at=(s*(w/2-.2),h+g*.42,0),closed=False,cap=(0,0),grid=False)
    run,ri=d/2+2.2,g+.9; an=math.degrees(math.atan2(ri,run)); L=math.hypot(run,ri); top=h+.5+g+.45
    for s in(-1,1):
        T=Rx(s*an); c=A(0,top-ri/2-.2,s*run/2); p.b(c[0],c[1]-.3,c[2],w+3.6,.6,L+.2,'W',H(LOG)*.62,0,T)
        for e in(-1,1): q=A(e*(w/2+1.85),0,0)+c; p.b(q[0],q[1]-.75,q[2],.45,1.3,L+.3,'W',LOG2,.06,T)
        for k in range(5): q=A(-w/2-.9+(w+1.8)*k/4,-.75,s*(run-.7)*1.0)+A(0,top-ri+.35,0); p.lathe([(0,-1.2),(.42,-1.2),(.42,1.2),(0,1.2)],'W',LOG2,8,T=T@Rx(90),at=tuple(q),closed=False,cap=(0,0),grid=False)
    # one blanket of snow over the ridge, thick, round at the edges
    def section(x,q):
        o=[];i_=[]
        for t in np.linspace(-1,1,17): z=t*(run+.25); y=top-ri*abs(t)*1.02+.12; e=1-abs(t)**9; th=(1.25*q*(.35+.65*e))+.16*q*math.sin(x*.5+t*5+seed); nz,ny=(math.sin(math.radians(an))*np.sign(t) if abs(t)>.02 else 0),math.cos(math.radians(an)) if abs(t)>.02 else 1; o.append(A(x,y+th*ny,z+th*nz*.9+(.35*q*np.sign(t) if abs(t)==1 else 0))); i_.append(A(x,y,z))
        o[0][1]-=.45*q; o[-1][1]-=.45*q; return o+i_[::-1]
    xs=np.linspace(-w/2-2,w/2+2,13); p.loft([section(x,.25 if k in(0,12) else 1) for k,x in enumerate(xs)],'S','#f3f7fc',0,ang=65,grid=False,edge=1)
    for s in(-1,1):
        for k in range(9): x=-w/2+w*(k+.5)/9+r_.uniform(-1,1); l=r_.uniform(.8,2.3); p.lathe([(0,-l),(.17,0),(0,0)],'V','#cfe6f5',6,at=(x,top-ri-.15,s*(run+.1)),closed=False,cap=(0,0),grid=False)
    # chimney of field stones
    cx,cz=w*.28,-d*.18; H0=h+.3
    for i in range(int((g+3)/1.05)):
        for a,(x,z) in enumerate(((-.8,-.8),(.8,-.8),(.8,.8),(-.8,.8))): q=r_.uniform(.92,1.08); p.b(cx+x+(.12 if i%2 else -.12)*(1 if a%2 else -1),H0+i*1.05,cz+z,1.62*q,1.0,1.62,'K',H(('#8d8f96','#7d828c','#9a9893')[(i+a)%3])*r_.uniform(.9,1.08),.14)
    y=H0+int((g+3)/1.05)*1.05; p.b(cx,y,cz,4,.55,4,'K','#70737b',.12); p.b(cx,y+.5,cz,3.9,.55,3.9,'S','#f3f7fc',.22); p.b(0,-.02,0,w-1.4,.12,d-1.4,'W','#7a5636'); return p
# --- desert ---------------------------------------------------------------------------------------------------------
def cactus(seed=1):
    p=B(); g=np.random.default_rng(seed)
    def arm(P,r):
        P=curve(P,4); n=20; t=np.gradient(P,axis=0); t/=np.linalg.norm(t,axis=1,keepdims=True); R_=[]
        for i,(q,d) in enumerate(zip(P,t)):
            u=A(0,0,1) if abs(d[2])<.9 else A(1,0,0); e=np.cross(d,u); e/=np.linalg.norm(e); f=np.cross(d,e); k=i/(len(P)-1); s=r*(1 if k<.86 else math.sqrt(max(.02,1-((k-.86)/.145)**2))); R_.append([q+s*(1-.17*(j%2))*(math.cos(2*math.pi*j/n)*e+math.sin(2*math.pi*j/n)*f) for j in range(n)])
        p.loft(R_,'N','#5f8a52',0,ang=20,grid=False,edge=1,cap=(0,1),tint=lambda P_,C:C*(.88+.2*noise3(P_.reshape(-1,3),.5,2,seed).reshape(P_.shape[:2])[...,None]))
    arm([(0,-.5,0),(0,6,0),(.1,12,0),(0,20,0)],1.5); arm([(1,7,0),(3.6,7.4,.2),(4.5,9.4,.3),(4.5,14.5,.3)],1.0); arm([(-1,9.4,0),(-3.3,9.8,-.3),(-4.1,11.6,-.3),(-4,15.6,-.3)],.95); return p
def drybush():
    p=B(); g=np.random.default_rng(6); tri=[]
    for i in range(46):
        a,e=g.uniform(0,6.28),g.uniform(.25,1.35); l=g.uniform(1.8,3.6); D=A(math.cos(a)*math.cos(e),math.sin(e),math.sin(a)*math.cos(e)); Sx=np.cross(D,A(0,1,0)); Sx/=np.linalg.norm(Sx); b=A(g.uniform(-.5,.5),0,g.uniform(-.5,.5))
        for q in(-1,1): m=b+D*l*.55; tri.append((b,m+Sx*.28*q,b+D*l+A(0,-.2,0)))
        for k in range(3): o=b+D*l*(.45+.2*k); D2=D+g.normal(size=3)*.6; D2/=np.linalg.norm(D2); tri.append((o,o+D2*1.0+Sx*.16,o+D2*1.0-Sx*.16))
    P=np.array(tri); f=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]); f/=np.maximum(np.linalg.norm(f,axis=1,keepdims=True),1e-9); N=f*.4+A(0,.7,0); N/=np.linalg.norm(N,axis=1,keepdims=True); p.L.append(('N',P,np.repeat(N[:,None],3,1),np.clip(H('#a89355')*(.7+.4*np.clip(P[:,:,1:2]/3,0,1)),0,1)*np.ones((1,1,3)))); return p
def pebbles(th): return boulders([(0,0,1.9,1.2,1.5,0),(1.9,.7,1.1,.7,1.0,0),(-1.5,1.0,1.3,.8,1.1,0),(.5,-1.7,.9,.55,.8,0),(-1.9,-1.1,.7,.45,.7,0)],th)

def pvbroad(): # only for the pictures of the maps
    p=B(); g=np.random.default_rng(2); p.lathe([(0,0),(.9,0),(.6,8),(.4,14),(0,14)],'W','#6b4e37',8,closed=False,cap=(0,0),grid=False)
    for i in range(11):
        a=i*2.4; r=0 if i==0 else g.uniform(3.4,5.6); y=17 if i==0 else g.uniform(10,17); q=g.uniform(3.2,4.6); bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=2,radius=1); V=np.array([v.co[:] for v in bm.verts]); V*=(1+.3*noise3(V,2.2,2,i))[:,None]*q
        for v,w in zip(bm.verts,V): v.co=w
        p.put(bm,'N',H('#5f9446')*g.uniform(.86,1.12),0,edge=1,ang=30,grid=False,at=(r*math.cos(a),y,r*math.sin(a)))
    return p
