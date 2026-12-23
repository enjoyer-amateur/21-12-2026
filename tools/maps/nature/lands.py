"""Landscapes round the maps, made like real ones: noise, then water that cuts gullies, then falling earth; then only as many triangles as needed.
Zones: K rock, S snow, N meadow, D sand, O forest floor."""
import sys; sys.path.insert(0,'/root/lo'); sys.path.insert(0,'/root/mp')
import numpy as np, ctypes, math, cv2, bpy, bmesh, pickle
E_=ctypes.CDLL('/root/nat/erode.so'); fp=lambda a:a.ctypes.data_as(ctypes.c_void_p); H=lambda h:np.array([int(h[i:i+2],16)/255 for i in(1,3,5)])
R,N=900,520; ST=2*R/(N-1); ax=np.linspace(-R,R,N); X,Z=np.meshgrid(ax,ax) # [row=z][col=x]
def perlin(x,z,seed):
    g=np.random.default_rng(seed); p=g.permutation(512); a=g.uniform(0,2*np.pi,512); G=np.stack([np.cos(a),np.sin(a)],1); i,j=np.floor(x).astype(int),np.floor(z).astype(int); u,v=x-i,z-j; f=lambda t:t*t*t*(t*(t*6-15)+10); 
    def c(a_,b_): q=G[p[(p[(i+a_)&511]+j+b_)&511]]; return q[...,0]*(u-a_)+q[...,1]*(v-b_)
    U_,V=f(u),f(v); return ((c(0,0)*(1-U_)+c(1,0)*U_)*(1-V)+(c(0,1)*(1-U_)+c(1,1)*U_)*V)*1.5
def fbm(f,o=5,seed=0,x=None,z=None,ridge=False,gain=.5):
    x=X if x is None else x; z=Z if z is None else z; h=0;a=1;t=0;w=1
    for k in range(o):
        n=perlin(x*f*2.03**k+k*17.3,z*f*2.03**k-k*9.1,seed+k)
        if ridge: n=(1-np.abs(n)*1.35).clip(0)**2; h=h+a*n*w; w=np.clip(n*1.6,0,1)
        else: h=h+a*n
        t+=a; a*=gain
    return h/t
S=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def edge(W,D): dx,dz=np.abs(X)-W/2,np.abs(Z)-D/2; return np.where((dx>0)&(dz>0),np.hypot(dx,dz),np.maximum(dx,dz)) # distance from the edge of the map
def erode(h,drops,scale,hard=None,slope=None,it=12):
    h=np.ascontiguousarray(h,np.float32).copy(); fl=np.zeros_like(h); hard=np.ones_like(h) if hard is None else np.ascontiguousarray(hard,np.float32); E_.erode(fp(h),fp(fl),fp(hard),N,drops,ctypes.c_float(scale))
    if slope is not None: E_.slide(fp(h),fp(np.ascontiguousarray(np.broadcast_to(slope*ST,h.shape),np.float32)),N,it)
    return h.astype(float),fl.astype(float)
def shade(h):
    """soft shadow in valleys, light on ridges"""
    o=0
    for s,w in((3,.5),(9,.35),(26,.25)): o=o+w*np.clip((h-cv2.GaussianBlur(h.astype(np.float32),(0,0),s))/(s*ST*.35),-1,1)
    return o
def mix(a,b,t): a=H(a) if isinstance(a,str) else a; b=H(b) if isinstance(b,str) else b; return a*(1-t[...,None])+b*t[...,None]
def build(h,zone,col,W,D,tris,inner=16,cut=R-6,crisp=26):
    """height map -> few triangles, zones, colours, exact normals"""
    q=edge(W,D); r=np.hypot(X,Z); idx=-np.ones((N,N),int); P=np.stack([X,h,Z],-1).reshape(-1,3)
    c=(q[:-1,:-1]>-inner)&(r[:-1,:-1]<cut)&(r[1:,1:]<cut); i,j=np.nonzero(c); A_=i*N+j; F=np.concatenate([np.stack([A_,A_+N,A_+N+1],1),np.stack([A_,A_+N+1,A_+1],1)]); u,inv=np.unique(F,return_inverse=True); me=bpy.data.meshes.new('l'); me.from_pydata(P[u].tolist(),[],inv.reshape(-1,3).tolist()); ob=bpy.data.objects.new('l',me); bpy.context.collection.objects.link(ob)
    vg=ob.vertex_groups.new(name='w'); w=1-.75*np.clip((250-q.reshape(-1)[u])/250,0,1) # finer near the map
    for lv in range(11): k=np.nonzero(np.round(w*10)==lv)[0]; (vg.add(k.tolist(),lv/10,'REPLACE') if len(k) else None)
    m=ob.modifiers.new('d','DECIMATE'); m.ratio=tris/len(F); m.vertex_group='w'; m.vertex_group_factor=.6; e=ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); e.calc_loop_triangles(); e.polygons.foreach_set('use_smooth',[True]*len(e.polygons)); e.set_sharp_from_angle(angle=math.radians(crisp)); LN=np.empty(len(e.loops)*3); e.corner_normals.foreach_get('vector',LN); LN=LN.reshape(-1,3); TL=np.empty(len(e.loop_triangles)*3,int); e.loop_triangles.foreach_get('loops',TL); V=np.empty(len(e.vertices)*3); e.vertices.foreach_get('co',V); V=V.reshape(-1,3); T=np.empty(len(e.loop_triangles)*3,int); e.loop_triangles.foreach_get('vertices',T); T=T.reshape(-1,3); bpy.data.objects.remove(ob)
    hs=cv2.GaussianBlur(h.astype(np.float32),(0,0),.8); gz,gx=np.gradient(hs,ST); n=np.stack([-gx,np.ones_like(h),-gz],-1); n/=np.linalg.norm(n,axis=-1,keepdims=True)
    sm=lambda a:cv2.remap(a.astype(np.float32),((V[:,0]+R)/ST).astype(np.float32)[None],((V[:,2]+R)/ST).astype(np.float32)[None],cv2.INTER_LINEAR)[0]
    NN,CC=sm(n),np.clip(sm(col),0,1); NN/=np.linalg.norm(NN,axis=1,keepdims=True); f=np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]); b=f[:,1]<0; LN=LN[TL].reshape(-1,3,3); LN=LN*np.where(b,-1,1)[:,None,None] if 0 else LN*np.sign(LN[:,:,1:2]+1e-9); LN[b]=LN[b][:,::-1]; T[b]=T[b][:,::-1]
    m_=V[T].mean(1); zi=zone[np.clip(((m_[:,2]+R)/ST).round().astype(int),0,N-1),np.clip(((m_[:,0]+R)/ST).round().astype(int),0,N-1)]; out={}
    for z in np.unique(zi):
        t=T[zi==z]; ln=LN[zi==z]
        for part in range(math.ceil(len(t)/19000)):
            a=np.argsort(np.arctan2(V[t[:,0],2],V[t[:,0],0])); k_=a[part*19000:(part+1)*19000]; s=t[k_].reshape(-1); n_=(ln[k_].reshape(-1,3)*(.75 if z in 'KS' else .45)+NN[s]*(.25 if z in 'KS' else .55)); n_/=np.linalg.norm(n_,axis=1,keepdims=True); key=np.c_[s,np.round(n_*24)].astype(int); _,u,inv=np.unique(key,axis=0,return_index=True,return_inverse=True); out[z+(str(part) if part else '')]=(V[s[u]],n_[u],inv.reshape(-1,3),CC[s[u]])
    return out,sm,h
def slopeof(h): gz,gx=np.gradient(cv2.GaussianBlur(h.astype(np.float32),(0,0),1.0),ST); return np.hypot(gx,gz)
def at(h,x,z): return cv2.remap(h.astype(np.float32),np.float32([[(x+R)/ST]]),np.float32([[(z+R)/ST]]),cv2.INTER_LINEAR)[0,0]
# ---------------------------------------------------------------------------------------------------------------
def snowy():
    W,D=480,360; q=edge(W,D); wx,wz=X+60*fbm(1/300,3,50),Z+60*fbm(1/300,3,60); m=S(q,70,330)*(1-.8*np.exp(-(X/60)**2)*(1-S(q,320,420)))
    h=S(q,6,110)*(10+12*fbm(1/120,4,3))+m*(40+265*fbm(1/420,7,7,wx,wz,True,.48))+S(q,30,200)*10*fbm(1/45,3,9); h,fl=erode(h,260000,60,slope=1.25,it=45)
    sl=slopeof(h); n=fbm(1/36,4,11); rock=S(sl+.55*n+.25*fbm(1/13,2,77),.86,1.0); sh=shade(h); c=mix('#f4f8fc','#d5e2f0',np.clip(.5+.7*fbm(1/80,3,4)-.5*sh,0,1)); c=mix(c,mix('#7d8898','#5d6779',np.clip(.5+n,0,1)),rock)*(1+.20*np.clip(sh,-1,.6))[...,None]
    return build(h-.4,np.where(rock>.5,'K','S'),c,W,D,46000)
def alps():
    W,D=484,324; q=edge(W,D); wx,wz=X+70*fbm(1/300,3,50),Z+70*fbm(1/300,3,60); side=S(np.abs(X)+40*fbm(1/160,3,21),205,330); lake=S(-Z,-10,30)*(1-side)
    h=side*(60+S(q,10,380)*(40+270*fbm(1/400,7,5,wx,wz,True,.48))+14*fbm(1/60,4,3))+(1-side)*S(Z,150,420)*(14+12*fbm(1/120,3,2))*S(q,10,160)
    e,fl=erode(h,240000,60,slope=1.15,it=40); l2=lake**2*(3-2*lake); h=np.where(q>10,e,h)*(1-l2)-30*l2
    sl=slopeof(h); n=fbm(1/34,4,11); sh=shade(h); rock=S(sl+.5*n+.2*fbm(1/13,2,77),.88,1.05); snow=S(h+40*n+20*fbm(1/14,2,78),190,215)*(1-S(sl,1.2,1.6)); wood=S(fbm(1/110,4,31)+.25,0,.25)*(1-S(h,150,200))*(1-rock)*S(q,25,60)
    c=mix('#6f9a55','#86a45c',np.clip(.5+.8*fbm(1/70,3,4),0,1)); c=mix(c,mix('#3f6a40','#355a3a',np.clip(.5+n*1.4,0,1)),wood*.9); c=mix(c,mix('#8d9292','#6c7378',np.clip(.5+n,0,1)),rock); c=mix(c,'#f3f7fb',snow)*(1+.24*np.clip(sh,-1,.6))[...,None]
    zo=np.where(snow>.5,'S',np.where(rock>.5,'K',np.where(wood>.5,'O','N'))); return build(h-4.2,zo,c,W,D,44000)
def desert():
    W,D=500,360; q=edge(W,D); warp=lambda f,s:fbm(f,4,s); f0=fbm(1/330,3,8,X+50*warp(1/90,70),Z+50*warp(1/90,80))+.10*fbm(1/40,4,90)+.05*fbm(1/14,2,95); a=S(q,130,230)
    far=S(q,380,640)*.35; t=f0+far; step=lambda a0,w:S(t,a0,a0+w); H1=a*(46*step(.13,.045)+44*step(.215,.04)+26*step(.31,.05)); 
    dune=S(q,4,90)*(5+12*(1-np.abs(fbm(1/120,2,3))*2)+5*fbm(1/50,3,5)); talus=a*26*S(t,.02,.15); h=dune+H1+talus
    h,fl=erode(h,150000,34,hard=np.clip(.25+S(t,.13,.2)*.9,0,1),slope=np.where(t>.12,9,.62),it=14); sl=slopeof(h); n=fbm(1/30,4,11); rock=S(sl+.14*n,.68,.9); sh=shade(h)
    y=h+7*fbm(1/90,3,40)+2.2*fbm(1/16,2,44); bands=np.stack([H(k) for k in('#b4623c','#c97c4c','#a4522f','#d99a63','#b96a40','#c98757','#9c4d2e','#e0b07c')]); i=(np.floor(y/7.5).astype(int))%8; fr=np.clip(((y/7.5)%1-.8)/.2,0,1); rc=bands[i]*(1-fr[...,None])+bands[(i+1)%8]*fr[...,None]; rc=rc*(1+.10*fbm(1/9,2,47))[...,None]
    rip=.5+.5*np.sin((X*.8+Z*.35)*.28+3*fbm(1/40,2,51)); c=mix('#e3bd86','#d3a068',np.clip(.5+.8*fbm(1/110,3,4),0,1))*(1+.035*(rip-.5))[...,None]; top=S(t,.33,.36)*(1-rock); c=mix(c,'#d39a66',top); c=c*(1-rock[...,None])+rc*rock[...,None]; c=c*(1+.26*np.clip(sh,-1,.6))[...,None]
    return build(h-.5,np.where(rock>.5,'K','D'),c,W,D,46000)
def fields(W,D,hills,seed,flat=260,road=None):
    """meadows, fields with hedges, forest, blue hills far away"""
    q=edge(W,D); h=S(q,10,flat)*(5+9*fbm(1/230,4,seed)+2*fbm(1/60,3,seed+3))+S(q,340,640)*hills*(.35+1.1*fbm(1/300,6,seed+6,ridge=True)); h,_=erode(h,120000,40,slope=.9,it=6); sl=slopeof(h); n=fbm(1/34,4,11); sh=shade(h)
    a=.35; u,v=X*math.cos(a)+Z*math.sin(a)+18*fbm(1/170,2,61),-X*math.sin(a)+Z*math.cos(a)+18*fbm(1/170,2,66); cx,cz=np.floor(u/92).astype(int),np.floor(v/70).astype(int); g=np.random.default_rng(5); pal=np.stack([H(k) for k in('#8fae57','#7da04f','#c9b161','#a8b65f','#6f9550','#d2bd74','#93a95c')]); f=pal[g.integers(0,7,(64,64))[cx&63,cz&63]]; bd=np.minimum(np.minimum((u/92)%1,1-(u/92)%1)*92,np.minimum((v/70)%1,1-(v/70)%1)*70); hed=1-S(bd,2.4,5.0); rows_=.5+.5*np.sin(u*1.5); inn=S(q,55 if not road else 200,95 if not road else 240)*(1-S(q,360,430))
    c=mix('#83a558','#94ad62',np.clip(.5+.8*fbm(1/60,3,4),0,1)); c=c*(1-inn[...,None])+f*(1+.05*(rows_-.5))[...,None]*inn[...,None]; hd=hed*inn; c=mix(c,'#4f7a40',hd); wood=S(fbm(1/130,4,31)+.55*S(q,330,480),.12,.24)*(S(q,60,110) if not road else S(q,190,250)); h=h+3.6*hd*(1-wood)+7*wood*(.7+.6*fbm(1/14,2,71)); c=mix(c,mix('#3f6b3f','#4a7845',np.clip(.5+n*1.6,0,1)),wood); c=c*(1+.22*np.clip(sh,-1,.6))[...,None]
    if road:
        m=np.exp(-((q-road)/26)**4); h=h*(1-m)+cv2.GaussianBlur(h.astype(np.float32),(0,0),11)*m; c=mix(c,'#7f9b58',S(1-np.abs(q-road)/70,0,.4)*.6); h=h-.9*(np.abs(q-road)<11)
    o,sm,h2=build(h-.5,np.where((wood>.5)|(hd>.5),'O','N'),c,W,D,30000 if not road else 34000)
    if road: # a street round the yard: asphalt, kerbs, pavements
        a,b=W/2+road,D/2+road; r=road; P=[]
        for sx,sz,t0 in((1,1,0),(-1,1,90),(-1,-1,180),(1,-1,270)): P+=[(sx*(a-r)+r*math.cos(math.radians(t0+t)),sz*(b-r)+r*math.sin(math.radians(t0+t))) for t in range(0,91,9)]
        P=np.array(P); P2=np.r_[P,P[:1]]; L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P2,axis=0),axis=1))]; t=np.linspace(0,L[-1],int(L[-1]/9)+1); Q=np.stack([np.interp(t,L,P2[:,k]) for k in(0,1)],1); e=np.gradient(Q,axis=0); e/=np.linalg.norm(e,axis=1,keepdims=True); no=np.stack([e[:,1],-e[:,0]],1); hh=np.array([at(h2,x,z) for x,z in Q]); hh=np.convolve(np.r_[hh[-6:],hh,hh[:6]],np.ones(7)/7,'same')[6:-6]
        for (u0,y0,u1,y1,k,z) in((-10.2,-1.2,-10,1.5,'#9d9a92','C'),(-10,1.5,-7,1.5,'#b1aea6','C'),(-7,1.5,-6.9,1.05,'#8c8982','C'),(-6.9,1.05,6.9,1.05,'#55585d','A'),(6.9,1.05,7,1.5,'#8c8982','C'),(7,1.5,10,1.5,'#b1aea6','C'),(10,1.5,10.2,-1.2,'#9d9a92','C')):
            A_=np.c_[Q[:,0]+no[:,0]*u0,hh+y0,Q[:,1]+no[:,1]*u0]; B_=np.c_[Q[:,0]+no[:,0]*u1,hh+y1,Q[:,1]+no[:,1]*u1]; n=len(Q); i=np.arange(n-1); V=np.r_[A_,B_]; F=np.r_[np.c_[i,i+1,n+i+1],np.c_[i,n+i+1,n+i]]; f=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); want=np.array([0,1.,0]) if abs(y1-y0)<.01 else None
            up=f[:,1]<0 if want is not None else (f[:,0]*np.r_[no[:-1,0],no[:-1,0]]+f[:,2]*np.r_[no[:-1,1],no[:-1,1]])*(1 if (u1>u0)==(y1<y0) else -1)*(1)<0; F[up]=F[up][:,::-1]; f[up]*=-1
            nn=np.zeros_like(V); [np.add.at(nn,F[:,j],f) for j in range(3)]; nn/=np.maximum(np.linalg.norm(nn,axis=1,keepdims=True),1e-9); C=np.broadcast_to(H(k),V.shape).copy()
            if z in o: v0=o[z]; o[z]=(np.r_[v0[0],V],np.r_[v0[1],nn],np.r_[v0[2],F+len(v0[0])],np.r_[v0[3],C])
            else: o[z]=(V,nn,F,C)
        dash=[]; 
        for k in range(0,len(Q)-1,2): p,d,s_=Q[k],e[k],no[k]; y=hh[k]+1.12; y2=hh[k+1]+1.12; dash.append([(p[0]-s_[0]*.2,y,p[1]-s_[1]*.2),(p[0]+s_[0]*.2,y,p[1]+s_[1]*.2),(p[0]+s_[0]*.2+d[0]*5,(y+y2)/2,p[1]+s_[1]*.2+d[1]*5),(p[0]-s_[0]*.2+d[0]*5,(y+y2)/2,p[1]-s_[1]*.2+d[1]*5)])
        V=np.array(dash).reshape(-1,3); i=np.arange(len(dash))*4; F=np.r_[np.c_[i,i+1,i+2],np.c_[i,i+2,i+3]]; f=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); F[f[:,1]<0]=F[f[:,1]<0][:,::-1]; o['R']=(V,np.tile([0,1.,0],(len(V),1)),F,np.broadcast_to(H('#e9e6dc'),V.shape).copy())
    return o,sm,h2
def plain(): return fields(500,340,110,3)
def town(): return fields(520,320,120,13,300,62)
LAND={'BackRocketBase':desert,'BackHydroDam':alps,'BackAirport':plain,'BackRailYard':town,'BackFrostValley':snowy}
if __name__=='__main__':
    import lview as view,time
    view.MATS.update(K=(0,.95),S=(0,.7),N=(0,1),D=(0,1),O=(0,1)); CAM={'BackRocketBase':((-60,14,150),(120,60,-400)),'BackHydroDam':((40,60,60),(-300,120,-500)),'BackAirport':((0,30,120),(100,20,-500)),'BackRailYard':((0,30,120),(100,20,-500)),'BackFrostValley':((-30,12,120),(60,100,-400))}
    for k in sys.argv[1:] or LAND:
        t=time.time(); out,_,h=LAND[k](); pickle.dump((out,h.astype(np.float32)),open(f'/root/nat/{k}.pkl','wb')); print(k,{z:len(v[2]) for z,v in out.items()},round(time.time()-t),'s',round(h.max()),flush=True); view.clear(); view.add({z[0]+'|'+z[0]:v for z,v in out.items()} if 0 else {f'{z}|{z[0]}':v for z,v in out.items()}); e,to=CAM[k]
        view.shot(e,to,62,1100,500,f'/root/nat/{k}.png',12,sky=(.45,.66,.95) if 'Rocket' not in k else (.5,.72,.98),ground=(.88,.72,.5) if 'Rocket' in k else (.93,.95,.98) if 'Frost' in k else (.55,.6,.5))
