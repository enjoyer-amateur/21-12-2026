import sys; sys.path[:0]=['/root/ar','/root/mp','/root/lb','/root/lod']
import numpy as np,cv2,math,ctypes,collections,core,lib,cost
from pv import RAS
import re,base64,zstandard
D='/root/up9/src/server/MapModelData/'
ix=open(D+'Index.luau').read(); n=int(re.search(r'Files = (\d+)',ix)[1]); raw=zstandard.ZstdDecompressor().decompress(base64.b64decode(''.join(re.search(r'return "(.*)"',open(f'{D}Data{i}.luau').read(),re.S)[1] for i in range(1,n+1))),max_output_size=10**9)
v=lambda s:np.array(list(map(float,s.split(','))))
rows=[(a,int(b),int(c),int(d),int(e),v(f),v(g)) for a,b,c,d,e,f,g in re.findall(r'\{ "([^"]+)", (-?\d+), (-?\d+), (-?\d+), (-?\d+), Vector3.new\(([^)]*)\), Vector3.new\(([^)]*)\) \}',ix)]
BY=collections.defaultdict(list)
for r in rows: BY[r[0].split('|')[0]].append(r)
def tri(name,paint=(.75,.35,.25)):
    T=[];N=[];C=[];M=[]
    for r in BY[name]:
        z=r[0].split('|')[1][0]; V,F,Nn,c=lib.mesh(raw,r); V=V*r[6]+r[5]; T.append(V[F]); N.append(Nn); cc=np.ones_like(V[F])*.8 if c is None else c[F]; 
        if z=='P': cc=cc*np.array(paint)
        C.append(cc); M.append(np.full(len(F),2 if z=='G' else 1 if z=='M' else 0))
    return [np.ascontiguousarray(np.concatenate(a),np.float32) for a in(T,N,C)]+[np.ascontiguousarray(np.concatenate(M),np.int32)]
def shot(t,W=240,H=200,yaw=32,pitch=20,bg=.55,ss=2,zoom=1.):
    T,N,C,M=t; lo,hi=T.reshape(-1,3).min(0),T.reshape(-1,3).max(0); c=(lo+hi)/2; r=np.linalg.norm(hi-lo)/2; T=(T-c)/r*3; T=np.ascontiguousarray(T,np.float32); fov=24; a,p=math.radians(yaw),math.radians(pitch); e=3*1.02/math.sin(math.radians(fov/2))*np.array([math.sin(a)*math.cos(p),math.sin(p),math.cos(a)*math.cos(p)])/zoom
    q=lambda v:np.ascontiguousarray(v,np.float32).ctypes.data_as(ctypes.c_void_p); V_=core.look(e,np.zeros(3)); S=core.look(np.array([math.sin(a-.7)*.7,.9,math.cos(a-.7)]),(0,0,0)); w,h=W*ss,H*ss; o=np.full((h,w,3),bg,np.float32); g=np.zeros((h,w,3),np.float32); f=ctypes.c_float
    RAS.ras(q(T),q(N),q(C),M.ctypes.data_as(ctypes.c_void_p),len(T),q(V_),q(e),f(min(w,h)/2/math.tan(math.radians(fov/2))),w,h,q(S),f(900/7.),900,o.ctypes.data_as(ctypes.c_void_p),g.ctypes.data_as(ctypes.c_void_p)); return cv2.resize(o,(W,H),interpolation=cv2.INTER_AREA)
def sheet(names,path,cols=8,label=True,**k):
    I=[]
    for n in names:
        t=tri(n); im=np.clip(shot(t,**k),0,1)**(1/1.2); im=(im*255).astype(np.uint8)[:,:,::-1].copy(); cv2.putText(im,f'{n[:26]} {len(t[0])}',(4,12),0,.36,(0,0,0),1,cv2.LINE_AA); I.append(im)
    while len(I)%cols: I.append(np.zeros_like(I[0]))
    cv2.imwrite(path,np.concatenate([np.concatenate(I[i:i+cols],1) for i in range(0,len(I),cols)],0))
if __name__=='__main__':
    U=collections.Counter(); W=collections.defaultdict(set)
    for m in cost.MAPS:
        for r in cost.load(m)[0]: U[r[0]]+=1; W[r[0]].add(m[0]+m[1])
    names=[n for n,_ in U.most_common() if not n.startswith(('Back','Mesh'))]; print(len(names)); np.save('names.npy',np.array(names))
    for i in range(0,len(names),64): sheet(names[i:i+64],f'c{i//64}.png')
