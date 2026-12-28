"""The maps as the game draws them, from the game's own files: back sides of single sided meshes are not drawn (debug = magenta).
S=load('FrostValley'); S.pic(eye,to) ; everything in map coordinates"""
import sys; sys.path[:0]=['/root/mp','/root/lb']
import re,math,ctypes,base64,zstandard,numpy as np,cv2,collections,os
LB=ctypes.CDLL('/root/v7/libgv.so'); q=lambda v,t=np.float32:np.ascontiguousarray(v,t).ctypes.data_as(ctypes.c_void_p); cf=ctypes.c_float
DATA=os.environ.get('MAPDATA','/root/v7/out/Data/'); MODELS=os.environ.get('MAPMODELS','/root/v7/out/Models/')
KEYS=['OilRig','HydroDam','Airport','RocketBase','RailYard','CargoShip','FrostValley']
LET="ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789!#$%&()*+,-./:;<=>?@[]^_`{|}~"; LV={c:i for i,c in enumerate(LET)}
MATS=['none','snow','ice','glacier','sand','sandstone','grass','leafygrass','ground','mud','rock','slate','asphalt','concrete','pavement','cobblestone','basalt','limestone','salt','brick','woodplanks']
import terra; from ml import H as hexc
from terra import COL
class Models:
    def __init__(s,d=MODELS):
        ix=open(d+'Index.luau').read(); n=int(re.search(r'Files = (\d+)',ix)[1]); s.raw=zstandard.ZstdDecompressor().decompress(base64.b64decode(''.join(re.search(r'return "(.*)"',open(f'{d}Data{i}.luau').read(),re.S)[1] for i in range(1,n+1))),max_output_size=10**9); v=lambda t:np.array(list(map(float,t.split(',')))); s.by=collections.defaultdict(list); s.c={}
        for a,b,c,d_,e,f,g in re.findall(r'\{ "([^"]+)", (-?\d+), (-?\d+), (-?\d+), (-?\d+), Vector3.new\(([^)]*)\), Vector3.new\(([^)]*)\) \}',ix): s.by[a.split('|')[0]].append((a,int(b),int(c),int(d_),int(e),v(f),v(g)))
    def get(s,n):
        if n in s.c: return s.c[n]
        o=[]
        for a,at,p,_,f,m,sz in s.by[n]:
            def u(t,w,c):
                nonlocal at; x=np.cumsum(np.frombuffer(s.raw,t,c,at).astype(np.int64))%w; at+=c*np.dtype(t).itemsize; return x
            V=(np.stack([u('<u2',65536,p) for _ in range(3)],1)/65535-.5)*sz+m; N=np.stack([u('u1',256,p) for _ in range(3)],1); N=np.where(N>127,N-256,N)/127; C=np.stack([u('u1',256,p) for _ in range(3)],1)/255; F=np.stack([u('<u2',65536,f) for _ in range(3)],1); o.append((a.split('|')[1],V,N,C,F))
        s.c[n]=o; return o
_M=None
def models():
    global _M
    if _M is None: _M=Models()
    return _M
def table(t,name):
    i=t.index(f'\n\t{name} = {{'); j=t.index('\n\t}',i); k=t.index('\n',i+2); 
    if t[i:k].rstrip().endswith('},') and not t[i:k].rstrip().endswith('{'): return t[i:k]
    return t[i:j]
def nums(s): return [[a.strip() for a in r.split(',')] for r in re.findall(r'\{([^{}]*)\}',s)]
SKY={'OilRig':('#e9b98f','#7f8fc0'),'HydroDam':('#cfe3ee','#6fa9d8'),'Airport':('#f2cda6','#8aa0cf'),'RocketBase':('#efd6b0','#7fb4e6'),'RailYard':('#c4ccd2','#9fb0bd'),'CargoShip':('#c4e0f4','#5b9fe0'),'FrostValley':('#c8d4ec','#7f8fd0')}
SUN={'OilRig':(.55,.42,.3),'HydroDam':(-.5,.6,.35),'Airport':(.6,.4,.3),'RocketBase':(.5,.65,.3),'RailYard':(.2,.8,.3),'CargoShip':(.3,.8,.3),'FrostValley':(.55,.5,.35)}
class Scene:
    def __init__(s,key,skip=(),only=None,extra=None):
        t=open(DATA+key+'.luau').read(); s.key=key; s.text=t; s.size=tuple(float(re.search(k+r' = ([\d.]+)',t)[1]) for k in('Wide','Deep')); names=re.findall(r'"([^"]*)"',re.search(r'\n\tNames = \{(.*?)\},\n',t,re.S)[1]); col=re.findall(r'"([^"]*)"',re.search(r'Colors = \{(.*?)\}',t)[1]); kinds=re.findall(r'"([^"]*)"',re.search(r'Kinds = \{(.*?)\}',t)[1])
        s.T=[];s.N=[];s.C=[];s.O=[];s.F=[];s.obj=[]; s.inst=[]
        for a in nums(table(t,'Models')):
            n=names[int(a[0])-1]; x,y,z,r=map(float,a[1:5]); p=a[5].strip('"'); sc=tuple(float(a[i]) if len(a)>i else 1. for i in(6,7,8)); s.inst.append((n,x,y,z,r,None if p=='0' else p,sc))
        s.parts=[(int(float(a[0])),*map(float,a[1:8]),kinds[int(float(a[8]))-1],col[int(float(a[8]))-1],int(float(a[9]))) for a in nums(table(t,'Parts'))]
        g=DATA+key+'Ground.luau'; s.G=None
        if os.path.exists(g):
            w=open(g).read(); X,Z,W,Dd=(int(float(re.search(k+r' = (-?[\d.]+)',w)[1])) for k in('X','Z','Wide','Deep')); d=re.search(r'Data = "(.*)"',w,re.S)[1]; hh=[];mm=[]
            for i in range(0,len(d),4):
                a,b,c,e=(LV[ch] for ch in d[i:i+4]); h=np.nan if a==len(LET)-1 else (a*len(LET)+b)/50-60; hh+=[h]*(e+1); mm+=[c]*(e+1)
            G=terra.Ground.__new__(terra.Ground); G.W,G.D=s.size; G.nx,G.nz,G.x0,G.z0=W,Dd,X,Z; G.X,G.Z=np.meshgrid(X+4*np.arange(W)+2,Z+4*np.arange(Dd)+2,indexing='ij'); G.h=np.array(hh).reshape(W,Dd); G.m=np.array(mm).reshape(W,Dd); s.G=G
        s.water=[list(map(float,a)) for a in nums(re.search(r'\n\tWater = \{(.*?)\},\n',t,re.S)[1]) if len(a)>4]
        for i in s.inst:
            if (only and not re.match(only,i[0])) or i[0] in skip: s.obj.append(i[0]); continue
            s.model(*i)
        if s.G is not None: s.ground()
        for p in s.parts: s.part(*p)
        for w in nums(re.search(r'\n\tFills = \{(.*?)\},',t,re.S)[1]) if '\n\tFills' in t else []:
            if len(w)<8: continue
            w=list(map(float,w)); w[1],w[4]=18.,3.2; X_,Y_,Z_=w[3]/2,w[4]/2,w[5]/2; P=np.array([[a,b,c] for a in(-X_,X_) for b in(-Y_,Y_) for c in(-Z_,Z_)])+w[:3]; Fq=np.array([[0,1,3],[0,3,2],[4,6,7],[4,7,5],[0,4,5],[0,5,1],[2,3,7],[2,7,6],[0,2,6],[0,6,4],[1,5,7],[1,7,3]]); Vq=P[Fq].reshape(-1,3); nq=np.cross(Vq[1::3]-Vq[::3],Vq[2::3]-Vq[::3]); nq=np.repeat(nq/np.linalg.norm(nq,axis=1,keepdims=True),3,0); s.add('fill',Vq,nq,np.broadcast_to(hexc(COL[MATS[int(w[7])-1]]) if isinstance(COL[MATS[int(w[7])-1]],str) else np.array(COL[MATS[int(w[7])-1]]),Vq.shape).copy(),np.arange(36).reshape(-1,3),0)
        for w in s.water: s.add('water',np.array([[w[0]+a*w[2]/2,w[4]-.05,w[1]+b*w[3]/2] for a,b in((-1,-1),(-1,1),(1,1),(1,-1))]),np.array([[0,1,0]]*4),np.array([hexc('#2f7f92')]*4),np.array([[0,1,2],[0,2,3]]),1)
        s.finish()
    def add(s,name,V,N,C,F,flag):
        s.T.append(V[F]);s.N.append(N[F]);s.C.append(np.broadcast_to(C,V.shape)[F] if C.ndim>1 else np.broadcast_to(C,(len(F),3,3)));s.O.append(np.full(len(F),len(s.obj)));s.F.append(np.full(len(F),flag)); s.obj.append(name)
    def model(s,n,x,y,z,r,p,sc,zones=None):
        a=math.radians(r); R=np.array([[math.cos(a),0,math.sin(a)],[0,1,0],[-math.sin(a),0,math.cos(a)]]); k=len(s.obj); sc=np.array(sc)
        for z_,V,N,C,F in models().get(n):
            c=C*(hexc('#'+p) if z_[0]=='P' and p else 1); s.T.append(((V*sc)@R.T+[x,y,z])[F]); s.N.append((N/sc@R.T)[F]); s.C.append(c[F]); s.O.append(np.full(len(F),k)); s.F.append(np.full(len(F),(0 if n[:4] in('Back','Mesh') or z_[0]=='V' else 1)|(2 if z_[0]=='G' else 0)))
        s.obj.append(n)
    def part(s,sh,x,y,z,w,h,d,r,kind,c,k):
        if k in(3,5) or kind=='clear': return
        import core; a=math.radians(r); R=np.array([[math.cos(a),0,math.sin(a)],[0,1,0],[-math.sin(a),0,math.cos(a)]])
        if sh==6: return
        v,t=core.SH[{1:'box',2:'cyl',3:'ramp',4:'hcyl',5:'ball'}[sh]]; v=np.array(v,float)
        if sh==4: v=np.stack([(v[:,1]-.5),v[:,0]+.5,v[:,2]],1)
        P=(v*[w,h,d]-[0,h/2,0])@R.T+[x,y,z]; T=P[np.array(t)]; m=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); m/=np.maximum(np.linalg.norm(m,axis=1,keepdims=True),1e-9); o=((T.mean(1)-[x,y,z])*m).sum(1)<0; T[o]=T[o][:,::-1]; m[o]*=-1
        s.T.append(T); s.N.append(np.repeat(m[:,None],3,1)); s.C.append(np.broadcast_to(hexc('#'+c),T.shape)); s.O.append(np.full(len(T),len(s.obj))); s.F.append(np.zeros(len(T),int)); s.obj.append('part:'+kind)
    def ground(s):
        G=s.G; P=np.stack([G.X,G.h,G.Z],-1); gx,gz=np.gradient(np.nan_to_num(G.h),4.); n=np.stack([-gx,np.ones_like(gx),-gz],-1); n/=np.linalg.norm(n,axis=2,keepdims=True); pal=np.array([hexc(COL[m]) for m in MATS]); c=pal[G.m]; I=lambda A:np.stack([A[:-1,:-1],A[1:,:-1],A[1:,1:],A[:-1,1:]],2); p,nn,cc=I(P),I(n),I(c); T=np.concatenate([p[...,[0,2,1],:].reshape(-1,3,3),p[...,[0,3,2],:].reshape(-1,3,3)]); Nn=np.concatenate([nn[...,[0,2,1],:].reshape(-1,3,3),nn[...,[0,3,2],:].reshape(-1,3,3)]); C=np.concatenate([cc[...,[0,2,1],:].reshape(-1,3,3),cc[...,[0,3,2],:].reshape(-1,3,3)]); ok=~np.isnan(T).any((1,2)); T,Nn,C=T[ok],Nn[ok],C[ok]; f=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0])[:,1]<0; T[f]=T[f][:,::-1]
        s.T.append(T); s.N.append(Nn); s.C.append(C); s.O.append(np.full(len(T),len(s.obj))); s.F.append(np.ones(len(T),int)); s.ground_id=len(s.obj); s.obj.append('ground')
    def finish(s):
        cat=lambda a,t:np.ascontiguousarray(np.concatenate(a),t); s.t,s.n,s.c,s.o,s.f=cat(s.T,np.float32),cat(s.N,np.float32),cat(s.C,np.float32),cat(s.O,np.int32),cat(s.F,np.int32); s.T=s.N=s.C=s.O=s.F=None; import core
        l=np.array(SUN[s.key],float); l/=np.linalg.norm(l); s.S=core.look(l,(0,0,0)); s.SW=7000; R=max(s.size)/2+40; s.ps=s.SW/2/R; s.sz=np.zeros(s.SW*s.SW,np.float32); k=np.array([not s.obj[i].startswith('Back') for i in range(len(s.obj))])[s.o]&((s.f&2)==0); LB.sun(q(s.t[k]),q(s.o[k],np.int32),int(k.sum()),q(s.S),cf(0),cf(0),cf(s.ps),s.SW,s.sz.ctypes.data_as(ctypes.c_void_p))
    def pic(s,e,to,fov=70,W=800,H=450,ss=1,debug=0,amb=.62,sun=.62,fog=.0011,ids=False,rel=False):
        import core; e,to=np.array(e,float),np.array(to,float)
        if rel and s.G is not None: e[1]+=float(s.G.at(e[0],e[2])); to[1]+=float(s.G.at(to[0],to[2]))
        V=core.look(e,to); w,h=W*ss,H*ss; hor,top=(hexc(a) for a in SKY[s.key]); yy=(np.arange(h)+.5-h/2)/(w/2/math.tan(math.radians(fov/2))); up=np.clip((V[2][1]-yy*V[1][1])*1.6,0,1)[:,None,None]; o=np.broadcast_to(np.array(hor)*(1-up)+np.array(top)*up,(h,w,3)).astype(np.float32).copy(); z=np.zeros(w*h,np.float32); d=np.zeros(w*h,np.int32)
        LB.gv(q(s.t),q(s.n),q(s.c),q(s.o,np.int32),q(s.f,np.int32),len(s.t),q(V),q(e),cf(w/2/math.tan(math.radians(fov/2))),w,h,q(s.S),cf(0),cf(0),cf(s.ps),s.SW,q(s.sz),q(np.array(hor)),cf(fog),o.ctypes.data_as(ctypes.c_void_p),z.ctypes.data_as(ctypes.c_void_p),d.ctypes.data_as(ctypes.c_void_p),debug,cf(amb),cf(sun))
        im=cv2.resize(o,(W,H),interpolation=cv2.INTER_AREA) if ss>1 else o
        return (im,d.reshape(h,w),z.reshape(h,w)) if ids else im
def save(I,path,cols=2,names=None):
    I=[(np.clip(i,0,1)**(1/1.15)*255).astype(np.uint8)[:,:,::-1].copy() for i in I]
    if names: [cv2.putText(cv2.putText(i,n,(8,20),0,.55,(255,255,255),3,cv2.LINE_AA),n,(8,20),0,.55,(0,0,0),1,cv2.LINE_AA) for i,n in zip(I,names)]
    while len(I)%cols: I.append(I[0]*0)
    cv2.imwrite(path,np.vstack([np.hstack(I[i:i+cols]) for i in range(0,len(I),cols)]),[cv2.IMWRITE_JPEG_QUALITY,88])
