import sys; sys.path.insert(0,'/root/mp')
import re,base64,zstandard,numpy as np,math,glob,ctypes,collections
D='/root/lb/ModelData_old/'
def unpack():
    ix=open(D+'Index.luau').read(); n=int(re.search(r'Files = (\d+)',ix)[1]); raw=zstandard.ZstdDecompressor().decompress(base64.b64decode(''.join(re.search(r'return "(.*)"',open(f'{D}Data{i}.luau').read(),re.S)[1] for i in range(1,n+1))),max_output_size=10**9)
    v=lambda s:tuple(map(float,s.split(',')))
    rows=[(a,int(b),int(c),int(d),int(e),np.array(v(f)),np.array(v(g))) for a,b,c,d,e,f,g in re.findall(r'\{ "([^"]+)", (-?\d+), (-?\d+), (-?\d+), (-?\d+), Vector3.new\(([^)]*)\), Vector3.new\(([^)]*)\) \}',ix)]
    return raw,rows
def mesh(raw,r):
    """points, triangles (index), corner normals, colours or None"""
    n,at,p,q,f,m,s=r
    if q>=0:
        V=np.frombuffer(raw,'<u2',p*3,at).reshape(-1,3)/65535-.5; at+=p*6; N=np.frombuffer(raw,np.int8,q*3,at).reshape(-1,3)/127; at+=q*3; F=np.frombuffer(raw,'<u2',f*3,at).reshape(-1,3).astype(int); at+=f*6; G=np.frombuffer(raw,'<u2',f*3,at).reshape(-1,3).astype(int); return V,F,N[G],None
    def u(t,w,c):
        nonlocal at; a=np.cumsum(np.frombuffer(raw,t,c,at).astype(np.int64))%w; at+=c*np.dtype(t).itemsize; return a
    V=np.stack([u('<u2',65536,p) for _ in range(3)],1)/65535-.5; N=np.stack([u('u1',256,p) for _ in range(3)],1); N=np.where(N>127,N-256,N)/127; C=np.stack([u('u1',256,p) for _ in range(3)],1)/255; F=np.stack([u('<u2',65536,f) for _ in range(3)],1); return V,F,N[F],C
raw,rows=unpack(); ROW={r[0]:r for r in rows}
def prim(k):
    import core
    if k=='1': return (core._u-[0,.5,0])[np.array(core._box)]
    n=32; t=np.linspace(0,2*np.pi,n+1); c=np.stack([0*t,np.cos(t)/2,np.sin(t)/2],1); lo,hi=c-[.5,0,0],c+[.5,0,0]
    if k=='2': return np.concatenate([np.stack([lo[:-1],lo[1:],hi[1:]],1),np.stack([lo[:-1],hi[1:],hi[:-1]],1),np.stack([hi[:-1],hi[1:],0*hi[1:]+[.5,0,0]],1),np.stack([lo[1:],lo[:-1],0*lo[1:]-[.5,0,0]],1)])
    from ml import ico; V,F=ico(2); return V[F]/2
def scene():
    f=glob.glob('/tmp/claude-tool-results/*/*566861cf.txt')[0]; T=[];W=[];C=[];nm=[]; ch={}
    for l in open(f):
        a=l.split()
        if len(a)<18: continue
        k,n=a[0],a[1]; c=np.array(a[2:14],float); s=np.array(a[14:17],float); R=c[3:].reshape(3,3)
        if k=='M':
            if n not in ch: V,F,_,_=mesh(raw,ROW[n]); ch[n]=V[F]
            t=ch[n]
        else: t=prim(k[1]); 
        t=(t*s)@R.T+c[:3]; o=t.reshape(-1,3).mean(0); T.append(t); W.append(np.full(len(t),len(nm))); C.append(np.broadcast_to([int(a[17][i:i+2],16)/255 for i in(0,2,4)],(len(t),3))); nm.append((k,n,a[18],c[:3],s))
    return np.concatenate(T),np.concatenate(W),np.concatenate(C),nm
