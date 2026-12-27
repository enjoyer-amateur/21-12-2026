"""Ground of a map as a height map for Roblox Terrain. Grid of 4 studs, cell (i,k) has its middle at x0+(i+.5)*4, z0+(k+.5)*4.
g=Ground(W,D,margin=64,y=0,mat='snow'); all methods take studs. None (nan) = no ground here (open air, sea, holes under a deck).
The surface in the game goes through the middles of the cells exactly and is smooth between them. Steeper than about 60 degrees looks blocky: use rock models there.
Terrain is solid by itself: what you see is what you stand on. Walk checks (core.Nav), pictures (view) and export know it as m.G."""
import numpy as np, math
MATS=['none','snow','ice','glacier','sand','sandstone','grass','leafygrass','ground','mud','rock','slate','asphalt','concrete','pavement','cobblestone','basalt','limestone','salt','brick','woodplanks']
COL=dict(snow='#eef3fb',ice='#a9cbe0',glacier='#c9e0ee',sand='#e2bf86',sandstone='#c98d57',grass='#6fb04a',leafygrass='#5f8f3c',ground='#8c7a5c',mud='#6f5f4c',rock='#7a7c80',slate='#66696c',asphalt='#53575b',concrete='#a4a7aa',pavement='#a3a49c',cobblestone='#86867a',basalt='#4b4a4a',limestone='#dccf9f',salt='#e8e8ec',brick='#8f5a44',woodplanks='#8d6b45',none='#000000')
def smooth(t): t=np.clip(t,0,1); return t*t*(3-2*t)
def value(x,z,scale,seed):
    """smooth noise -1..1"""
    r=np.random.default_rng(seed); T=r.uniform(-1,1,(257,257)); u,v=x/scale+97.3,z/scale+51.7; i,j=np.floor(u).astype(int),np.floor(v).astype(int); a,b=u-i,v-j; a,b=a*a*(3-2*a),b*b*(3-2*b); t=lambda p,q:T[p%257,q%257]
    return (t(i,j)*(1-a)+t(i+1,j)*a)*(1-b)+(t(i,j+1)*(1-a)+t(i+1,j+1)*a)*b
class Ground:
    def __init__(s,W,D,margin=64,y=0.,mat='grass'):
        s.W,s.D=W,D; s.nx=2*math.ceil((W/2+margin)/4); s.nz=2*math.ceil((D/2+margin)/4); s.x0,s.z0=-s.nx*2.,-s.nz*2.
        s.X,s.Z=np.meshgrid(s.x0+4*np.arange(s.nx)+2,s.z0+4*np.arange(s.nz)+2,indexing='ij'); s.h=np.full((s.nx,s.nz),float(y)); s.m=np.full((s.nx,s.nz),MATS.index(mat))
    # masks: arrays 0..1, soft = studs over which they fade
    def rect(s,x,z,w,d,r=0,soft=6):
        a=math.radians(r); dx,dz=s.X-x,s.Z-z; u,v=dx*math.cos(a)-dz*math.sin(a),dx*math.sin(a)+dz*math.cos(a); e=np.hypot(np.maximum(abs(u)-w/2,0),np.maximum(abs(v)-d/2,0)); return smooth(1-e/max(soft,.01)) if soft else (e<=0).astype(float)
    def disc(s,x,z,r,soft=6): return smooth(1-(np.hypot(s.X-x,s.Z-z)-r)/max(soft,.01))
    def line(s,pts,w,soft=6):
        """band of width w along points (x,z)"""
        e=np.full(s.h.shape,1e9)
        for a,b in zip(pts,pts[1:]):
            a,b=np.array(a[:2],float),np.array(b[:2],float); d=b-a; t=np.clip(((s.X-a[0])*d[0]+(s.Z-a[1])*d[1])/max(d@d,1e-9),0,1); e=np.minimum(e,np.hypot(s.X-a[0]-t*d[0],s.Z-a[1]-t*d[1]))
        return smooth(1-(e-w/2)/max(soft,.01))
    def noise(s,scale,seed=1,octaves=3): return sum(value(s.X,s.Z,scale/2**i,seed+i)*.5**i for i in range(octaves))/1.6
    # changes
    def add(s,dh,mask=1): s.h=s.h+np.asarray(dh)*mask; return s
    def to(s,y,mask): s.h=np.where(mask>0,s.h*(1-mask)+np.asarray(y)*mask,s.h); return s     # blend to height y
    def atleast(s,y,mask=1): s.h=np.maximum(s.h,np.asarray(y)-(1-mask)*999*(mask<=0)); return s
    def paint(s,mat,mask,limit=.5): s.m=np.where(mask>=limit,MATS.index(mat),s.m); return s
    def hole(s,mask,limit=.5): s.h=np.where(mask>=limit,np.nan,s.h); return s
    def hill(s,x,z,r,height,top=0,seed=3,rough=.12):
        """natural hill: flat top of radius top, uneven outline, height over what is there"""
        n=value(np.arctan2(s.Z-z,s.X-x)*6,0*s.X+seed,1.3,seed); d=np.hypot(s.X-x,s.Z-z)*(1+rough*n); return s.add(height,smooth(1-(d-top)/max(r-top,1)))
    def slope(s): a,b=np.gradient(np.nan_to_num(s.h),4.); return np.hypot(a,b)
    def steep(s,mat,limit=.8): return s.paint(mat,(s.slope()>limit).astype(float))
    def blur(s,n=1,mask=1):
        for _ in range(n): p=np.pad(s.h,1,mode='edge'); q=(p[:-2,1:-1]+p[2:,1:-1]+p[1:-1,:-2]+p[1:-1,2:]+4*s.h)/8; s.h=np.where(np.isnan(q),s.h,s.h*(1-mask)+q*mask)
        return s
    def at(s,x,z):
        """height at a point (nan = none). Works with arrays"""
        u,v=(np.asarray(x,float)-s.x0-2)/4,(np.asarray(z,float)-s.z0-2)/4; u,v=np.clip(u,0,s.nx-1.001),np.clip(v,0,s.nz-1.001); i,j=np.floor(u).astype(int),np.floor(v).astype(int); a,b=u-i,v-j; h=s.h
        return (h[i,j]*(1-a)+h[i+1,j]*a)*(1-b)+(h[i,j+1]*(1-a)+h[i+1,j+1]*a)*b
    def mat(s,x,z): return MATS[s.m[int(np.clip((x-s.x0)//4,0,s.nx-1)),int(np.clip((z-s.z0)//4,0,s.nz-1))]]
    def under(s,things,sink=.12,soft=7):
        """levels the ground under objects: things = [(x,z,w,d,r,y)], y = height they stand on. Call it last."""
        for x,z,w,d,r,y in things: s.to(y-sink,s.rect(x,z,w+3,d+3,r,soft))
        return s
    def meet(s,name,lift=.25,inner=4,outer=40):
        """outside of the play area: follow the landscape mesh of this map (natural.back), so there is no gap or step"""
        import natural; H=natural._b(name)[1]; N=H.shape[0]; q=1800/(N-1); u,v=(s.X+900)/q,(s.Z+900)/q; i,j=u.astype(int),v.astype(int); a,b=u-i,v-j; L=(H[j,i]*(1-a)+H[j,i+1]*a)*(1-b)+(H[j+1,i]*(1-a)+H[j+1,i+1]*a)*b
        out=np.maximum(abs(s.X)-s.W/2,abs(s.Z)-s.D/2); t=smooth((out-inner)/max(outer-inner,1)); s.h=s.h*(1-t)+(L+lift)*t; s.h=np.where(out>outer+8,s.h-(out-outer-8)*.25,s.h); return s
    def tris(s,skip=1):
        """for the previews"""
        from ml import H as hexc
        P=np.stack([s.X,s.h,s.Z],-1); a,b,c,d=P[:-1,:-1],P[1:,:-1],P[1:,1:],P[:-1,1:]; T=np.concatenate([np.stack([a,c,b],2).reshape(-1,3,3),np.stack([a,d,c],2).reshape(-1,3,3)]); pal=np.array([hexc(COL[m]) for m in MATS]); C=np.tile(pal[s.m[:-1,:-1]].reshape(-1,3),(2,1)); ok=~np.isnan(T).any((1,2)); T,C=T[ok],C[ok]; n=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9); f=n[:,1]<0; T[f]=T[f][:,::-1]; n[f]*=-1
        return T,n,C
    def pack(s):
        """for the game: heights as two letters (step 1/50 stud from -60), material as one letter, run length packed"""
        A="ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789!#$%&()*+,-./:;<=>?@[]^_`{|}~"; n=len(A); o=[]; hh=np.where(np.isnan(s.h),-1,np.clip(np.round((np.nan_to_num(s.h)+60)*50),0,n*n-2)).astype(int); t=[]; 
        for i in range(s.nx):
            for k in range(s.nz):
                v=hh[i,k]; t.append(A[n-1]*2+A[0] if v<0 else A[v//n]+A[v%n]+A[s.m[i,k]])
        i=0
        while i<len(t):
            j=i
            while j<len(t) and t[j]==t[i] and j-i<n: j+=1
            o.append(t[i]+A[j-i-1]); i=j
        return ''.join(o)
def surface(m):
    """what stands on the ground: (x,z,w,d,r,y) of every part and model whose foot is near the ground, for Ground.under"""
    out=[]
    for p in m.P:
        if p['s'] in('box','cyl','ramp') and not p.get('deco') and p['c'] not in('clear','water','riverw') and max(p['w'],p['d'])<60: out.append((p['x'],p['z'],p['w'],p['d'],p['r'],p['y']))
    return out
