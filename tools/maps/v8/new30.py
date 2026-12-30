"""New pieces of 2026-12-30: chain-link fences (posts only, the net is a texture), crashed meteors, tank trap and broken wall (Sculta, tools/models/ruins.glb).
Reads the packed models of the maps and writes them again with these in it. Run after packreal.py."""
import sys,os,re,base64,zstandard,shutil,math,json,struct
sys.path[:0]=['/root/ar','/root/mp','/root/lb','/root/lod','/root/v6/shared']
import numpy as np, repack; from pack import weld
import importlib.util
def load(p,n): s=importlib.util.spec_from_file_location(n,p); m=importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
un=lambda v:v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9)
L6=load('/root/v6/shared/lib.py','lib6'); Part=L6.Part; A=lambda *a:np.array(a,float)
def fence(L=20,h=8):
    p=Part(); n=2; GA='#9aa5ac'
    for i in range(n+1): x=-L/2+L*i/n; p.cyl(x,-.6,0,.2,h+.7,'M',GA,12); p.cyl(x,h+.1,0,.25,.12,'M','#c3cacd',12); p.lathe([(.55,-.3),(.55,.12),(.2,.3)],'C','#a9aaa6',12,(x,0,0)); p.bar((x,h+.05,0),(x,h+1.15,.75),.12,'M',GA)
    for y in(.42,h-.1): p.tube([(-L/2,y,0),(L/2,y,0)],.1,'M',GA,8,False)
    [p.tube([(-L/2,h+.05+1.1*t,.75*t),(L/2,h+.05+1.1*t,.75*t)],.045,'M','#8a949a',4,False) for t in(.35,.68,1)]
    for j in range(1,int(L/2),1):
        for t in(.35,.68,1): p.box(-L/2+1+j*2+(t-.35)*1.3,h+.05+1.1*t-.1,.75*t,.05,.2,.05,'M','#c3cacd',T=L6.Rz(35))
    return L6.finish(p,back=False)
def fence_r(): # the one of the rocket base: posts at one end only, wires lean to -z
    p=Part(); ST='#8f999f'
    for x in(-10,0): p.tube([(x,-1.5,0),(x,8.3,0),(x,9.6,-1.0)],.17,'M',ST,8,False); p.box(x,-1.4,0,1.3,1.85,1.3,'C','#a9aaa6',.06)
    for y in(.5,8.1): p.tube([(-10,y,0),(10,y,0)],.11,'M',ST,8,False)
    for i in range(3): p.tube([(-10,8.6+i*.45,-.3-i*.32),(10,8.6+i*.45,-.3-i*.32)],.05,'M','#6f787e',4,False)
    return L6.finish(p,back=False)
# --- meteor
def ico(k):
    t=(1+5**.5)/2; V=un(A([-1,t,0],[1,t,0],[-1,-t,0],[1,-t,0],[0,-1,t],[0,1,t],[0,-1,-t],[0,1,-t],[t,0,-1],[t,0,1],[-t,0,-1],[-t,0,1])); F=np.array([[0,11,5],[0,5,1],[0,1,7],[0,7,10],[0,10,11],[1,5,9],[5,11,4],[11,10,2],[10,7,6],[7,1,8],[3,9,4],[3,4,2],[3,2,6],[3,6,8],[3,8,9],[4,9,5],[2,4,11],[6,2,10],[8,6,7],[9,8,1]])
    for _ in range(k):
        E=np.sort(np.concatenate([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]),1); u,i=np.unique(E,axis=0,return_inverse=True); i=i.reshape(-1); n=len(F); m=un(V[u].mean(1)); a,b,c=(i[j*n:(j+1)*n]+len(V) for j in range(3)); V=np.concatenate([V,m]); F=np.concatenate([np.stack([F[:,0],a,c],1),np.stack([F[:,1],b,a],1),np.stack([F[:,2],c,b],1),np.stack([a,b,c],1)])
    return V,F
def noise(P,f,seed):
    from scipy.ndimage import map_coordinates; g=np.random.default_rng(seed).random((20,20,20))*2-1; return map_coordinates(g,((P/f)%20).T,order=3,mode='grid-wrap')
def normals(V,F):
    n=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); N=np.zeros_like(V); [np.add.at(N,F[:,i],n) for i in range(3)]; return un(N)
def blob(seed,size,at,k=2,rough=.3,flat=.5):
    V,F=ico(k); r=np.random.default_rng(seed); 
    for _ in range(9): d=un(r.normal(size=3)); h=r.uniform(.62,.9); q=V@d; V=V-np.outer(np.maximum(q-h,0),d) # cut faces
    V=V*(1+rough*.35*noise(V+seed,.6,seed)[:,None]); a=r.uniform(0,6.28); R=A([math.cos(a),0,math.sin(a)],[0,1,0],[-math.sin(a),0,math.cos(a)]); return (V*size)@R.T+at,F
def dec(V,F,n):
    import bpy; bpy.ops.wm.read_factory_settings(use_empty=True); m=bpy.data.meshes.new('a'); m.from_pydata([tuple(v) for v in V],[],[tuple(int(i) for i in f) for f in F]); m.update(); o=bpy.data.objects.new('a',m); bpy.context.collection.objects.link(o); d=o.modifiers.new('d','DECIMATE'); d.ratio=n/len(F); bpy.context.view_layer.update(); e=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); e.calc_loop_triangles(); X=np.zeros(len(e.vertices)*3); e.vertices.foreach_get('co',X); G=np.zeros(len(e.loop_triangles)*3,int); e.loop_triangles.foreach_get('vertices',G); return X.reshape(-1,3),G.reshape(-1,3)
def meteor(seed,rad=4.3):
    r=np.random.default_rng(seed); V,F=ico(5); D=V.copy(); S=un(r.normal(size=(20,3))); W=D+.16*np.stack([noise(D,.5,seed+i) for i in(1,2,3)],1); d=np.sort(np.linalg.norm(W[:,None]-S[None],axis=2),1); e=d[:,1]-d[:,0]
    for _ in range(12): n=un(r.normal(size=3)); h=r.uniform(.78,.95); q=V@n; V=V-np.outer(np.maximum(q-h,0),n)*.85
    b=.13*noise(D,.55,seed+5)+.05*noise(D,.22,seed+6)+.02*noise(D,.09,seed+7); pits=un(r.normal(size=(16,3))); 
    for p,s in zip(pits,r.uniform(.12,.3,16)): q=np.linalg.norm(D-p,axis=1)/s; b-=.09*s/.2*np.clip(1-q*q,0,1)
    w=.055; c=np.clip(1-e/w,0,1); R=rad*(1+b-.05*c); V=V*R[:,None]*A(1.12,.92,1.0); V[:,1]+=rad*.42
    N=normals(V,F); hot=(c[F].min(1)>.12); y=V[:,1]
    g=np.clip(.30+.10*noise(D,.3,seed+8)+.07*noise(D,.1,seed+9)-.18*np.clip(1-e/(w*3),0,1),.08,.6); C=np.stack([g*1.02,g*.95,g*.93],1); burn=np.clip(1-e/(w*2.4),0,1)[:,None]; C=C*(1-burn*.6)+A(.55,.16,.04)*burn*.6
    keep=y[F].max(1)>-1.2; out={}; t=np.clip(c,0,1)[:,None]; out['G']=[(V+N*.10,N,F[keep&hot],A(.95,.30,.05)*(1-t)+A(1.0,.62,.20)*t)]
    from scipy.spatial import cKDTree; P,G_=dec(V,F[keep],5200); q=cKDTree(V).query(P)[1]; out['K']=[(P,normals(P,G_),G_,C[q])]
    # wall of the crater: a low ring of earth and broken stone, open enough to walk through
    k=0
    for i in range(26):
        a=i/26*6.283+r.uniform(-.1,.1); q=r.uniform(5.6,8.6); s=r.uniform(.35,1.15)*(1.25-.09*(q-5.6)); P,G=blob(seed*50+i,A(s*1.3,s,s*1.1),A(math.cos(a)*q,s*.22,math.sin(a)*q),2 if s>.7 else 1); n=normals(P,G); g=r.uniform(.22,.36); up=np.clip(n[:,1]*.25+.85,.5,1.1)[:,None]; out['K'].append((P,n,G,np.repeat(A([g*1.03,g*.96,g*.92]),len(P),0)*up))
    ang=np.linspace(0,2*np.pi,49)[:-1]; prof=[(1.6,.05),(5.2,.34),(6.6,.62),(8.0,.26),(9.6,.03)]; X=[]; 
    for j,(q,h) in enumerate(prof):
        z=1+.12*noise(np.stack([np.cos(ang)*2,0*ang+j,np.sin(ang)*2],1),.7,seed+20); X.append(np.stack([np.cos(ang)*q*z,(h*(1+.5*noise(np.stack([np.cos(ang)*2,0*ang+j*3,np.sin(ang)*2],1),.6,seed+21)) if 0<j<4 else h+0*ang),np.sin(ang)*q*z],1))
    X=np.concatenate(X); G=[]
    for j in range(4):
        for i in range(48): a,b_=j*48+i,j*48+(i+1)%48; G+=[(a,b_,b_+48),(a,b_+48,a+48)]
    G=np.array(G); n=normals(X,G); 
    if n[:,1].mean()<0: G=G[:,::-1]; n=-n
    g=.20+.05*noise(X,1.1,seed+22); out['E']=[(X,n,G,np.stack([g*1.1,g*.95,g*.85],1))]
    o={}
    for z,l in out.items():
        VV,NN,FF,CC=[],[],[],[]; b0=0
        for v,n,f,c_ in l: VV.append(v);NN.append(n);FF.append(f+b0);CC.append(c_);b0+=len(v)
        o[z]=tuple(np.concatenate(x) for x in(VV,NN,FF,CC))
    return o
# --- Sculta
def glb(path):
    b=open(path,'rb').read(); n=struct.unpack('<I',b[12:16])[0]; J=json.loads(b[20:20+n]); B=b[28+n:]; T={5120:'i1',5121:'u1',5122:'<i2',5123:'<u2',5125:'<u4',5126:'<f4'}; K={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}
    def acc(i): a=J['accessors'][i]; v=J['bufferViews'][a['bufferView']]; return np.frombuffer(B,T[a['componentType']],a['count']*K[a['type']],v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(a['count'],-1).astype(float)
    out={}
    for nd in J['nodes']:
        if 'mesh' not in nd: continue
        M=np.eye(4)
        if 'matrix' in nd: M=np.array(nd['matrix'],float).reshape(4,4).T
        for pr in J['meshes'][nd['mesh']]['primitives']:
            V=acc(pr['attributes']['POSITION']); N=acc(pr['attributes']['NORMAL']); F=acc(pr['indices']).astype(int).reshape(-1,3); out.setdefault(nd.get('name','x'),[]).append((V@M[:3,:3].T+M[:3,3],N@M[:3,:3].T,F))
    return out
def cut(V,N,F,L): # triangles smaller than L, so that dirt and shadows can be painted on the points
    P,Q=V[F],N[F]
    for _ in range(9):
        e=np.linalg.norm(P-np.roll(P,-1,1),axis=2); m=e.max(1)>L
        if not m.any(): break
        a=P[m];b=Q[m];k=e[m].argmax(1); i=np.arange(len(a)); r=lambda X,s:X[i,(k+s)%3]; pm=(r(a,0)+r(a,1))/2; qm=un(r(b,0)+r(b,1)); P=np.concatenate([P[~m],np.stack([r(a,0),pm,r(a,2)],1),np.stack([pm,r(a,1),r(a,2)],1)]); Q=np.concatenate([Q[~m],np.stack([r(b,0),qm,r(b,2)],1),np.stack([qm,r(b,1),r(b,2)],1)])
    return P.reshape(-1,3),Q.reshape(-1,3),np.arange(len(P)*3).reshape(-1,3)
def ruins(path):
    G=glb(path); o={}; 
    for n,l in G.items():
        k='hedge' if 'hedge' in n else 'wall' if 'wall' in n else 'rebar'; V,N,F=cut(*l[0],1.1); c=dict(hedge=A(.36,.27,.23),wall=A(.60,.59,.57),rebar=A(.33,.2,.15))[k]; s=(1+.16*noise(V,1.3,5)+.08*noise(V,.4,6))[:,None]; o[k]=(V,N,F,np.clip(c*s,0,1))
    lo=min(v[0][:,1].min() for v in o.values()); print({k:(v[0].min(0).round(2),v[0].max(0).round(2),len(v[2])) for k,v in o.items()})
    return {'MeshTankTrap':{'X':o['hedge']},'MeshRuinWall':{'C':o['wall'],'X':o['rebar']}}
ALL={'Fence20':fence(),'SoftFence20':fence_r(),'MeshMeteorA':meteor(3),'MeshMeteorB':meteor(11,3.5),**ruins('/mnt/user-data/uploads/21-12-2026/tools/models/ruins.glb')}
if __name__=='__main__':
    D='/root/v7/out/Models/'; O='/root/v8/Models/'
    ix=open(D+'Index.luau').read(); n=int(re.search(r'Files = (\d+)',ix)[1]); raw=zstandard.ZstdDecompressor().decompress(base64.b64decode(''.join(re.search(r'return "(.*)"',open(f'{D}Data{i}.luau').read(),re.S)[1] for i in range(1,n+1))),max_output_size=10**9)
    v=lambda s:np.array(list(map(float,s.split(',')))); rows=[(a,int(b),int(c),int(d),int(e),v(f),v(g)) for a,b,c,d,e,f,g in re.findall(r'\{ "([^"]+)", (-?\d+), (-?\d+), (-?\d+), (-?\d+), Vector3.new\(([^)]*)\), Vector3.new\(([^)]*)\) \}',ix)]
    order=sorted(set(r[1] for r in rows)|{len(raw)}); nxt=dict(zip(order[:-1],order[1:])); repack.raw=bytearray(raw); repack.NEW.clear()
    for k,o in ALL.items():
        for z,(V,N,F,C) in o.items(): repack.add(f'{k}|{z}',*weld(np.asarray(V,float),np.asarray(N,float),np.asarray(F),np.asarray(C,float))); print(k,z,len(F),V.min(0).round(1),V.max(0).round(1))
    nxt.update(dict(zip([r[1] for r in repack.NEW],[r[1] for r in repack.NEW[1:]]+[len(repack.raw)])))
    R=[r for r in rows if r[0].split('|')[0] not in ALL]+repack.NEW; new=bytearray(); R2=[]
    for r in R: R2.append((r[0],len(new),*r[2:])); new+=repack.raw[r[1]:nxt[r[1]]]
    z=base64.b64encode(zstandard.ZstdCompressor(level=19).compress(bytes(new))).decode(); C=190000; parts=[z[i:i+C] for i in range(0,len(z),C)]; shutil.rmtree(O,ignore_errors=True); os.makedirs(O); f=lambda a:', '.join('%.4f'%x for x in a)
    for i,p in enumerate(parts,1): open(f'{O}Data{i}.luau','w').write('-- Made by tools/maps/export.py, real/packreal.py and v8/new30.py\nreturn "'+p+'"\n')
    open(O+'Index.luau','w').write('-- Made by tools/maps/export.py, real/packreal.py and v8/new30.py. name|zone (P paint, R rest, G glow), start, points, -1 = colours inside, triangles, middle, size\nreturn {\n\tFiles = %d,\n\tMeshes = {\n'%len(parts)+''.join('\t\t{ "%s", %d, %d, %d, %d, Vector3.new(%s), Vector3.new(%s) },\n'%(n,o,a,b,c,f(m),f(s)) for n,o,a,b,c,m,s in R2)+'\t},\n}\n')
    print(len(rows),'->',len(R2),n,'->',len(parts),'files; triangles',sum(r[4] for r in rows),'->',sum(r[4] for r in R2))
