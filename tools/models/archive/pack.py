"""Packs the outfits of wear.py together with every other model of the game. Writes ModelData (Data files + Index)."""
import sys; sys.path[:0]=['/root/ar','/root/mp','/root/lb']
import numpy as np,base64,zstandard,os,shutil,math
import wear; from sew import finish
import lib,repack # its add() writes into repack.raw
lib.D='/mnt/user-data/outputs/gm/ModelData_before/'
MOVE={('Hang','S'):('Tail',''),('Hang','M'):('Tail','M'),('Hang',''):('Tail',''),('Cape','M'):('Torso','M'),('Neck','M'):('Torso','M'),('Neck',''):('Torso',''),('Torso','S'):('Torso',''),('Float','S'):('Float','')}
def merged(D):
    o={}
    for k,(V,N,F,C) in D.items():
        k=MOVE.get(k,k)
        if k in o: a=o[k]; o[k]=(np.concatenate([a[0],V]),np.concatenate([a[1],N]),np.concatenate([a[2],F+len(a[0])]),np.concatenate([a[3],C]))
        else: o[k]=(V,N,F,C)
    return o
def weld(V,N,F,C): # points that are the same are stored once
    q=np.concatenate([np.round(V*2000),np.round(N*40),np.round(C*120)],1).astype(np.int64); _,i,inv=np.unique(q,axis=0,return_index=True,return_inverse=True); inv=inv.reshape(-1); F=inv[F]; F=F[(F[:,0]!=F[:,1])&(F[:,1]!=F[:,2])&(F[:,0]!=F[:,2])]; u=np.unique(F); m=np.full(len(i),-1); order=u[np.argsort(i[u],kind='stable')]; m[order]=np.arange(len(order)); return V[i[order]],N[i[order]],m[F],C[i[order]]
FURS=dict(Regent=.12)
def meshes():
    L=[]
    for n,f in wear.OUT.items():
        for (sl,z),d in merged(finish(f(),fur=FURS.get(n,.38))).items(): L.append((f'Wear_{n}_{sl}'+(f'_{z}' if z else ''),)+weld(*d))
    k=128; t=np.linspace(0,2*np.pi,k+1); ys=np.array([-.5,-.25,0,.25,.5]); P=np.stack([np.cos(t)[None]*.5*np.ones((5,1)),np.repeat(ys[:,None],k+1,1),np.sin(t)[None]*.5*np.ones((5,1))],-1).reshape(-1,3); N=unit_(P*[1,0,1]); F=[]
    for r in range(4):
        for i in range(k): a=r*(k+1)+i; F+=[(a,a+k+1,a+k+2),(a,a+k+2,a+1)]
    F=np.array(F); L.append(('Zone_Wall',np.concatenate([P,P]),np.concatenate([N,-N]),np.concatenate([F,F[:,::-1]+len(P)]),np.ones((2*len(P),3)))); return L
unit_=lambda v:v/np.linalg.norm(v,axis=1,keepdims=True)
if __name__=='__main__':
    O='/mnt/user-data/outputs/gm/'
    assert os.path.exists(lib.D)
    raw,rows=lib.unpack(); lib.rows=rows; repack.raw=bytearray(raw); repack.NEW.clear(); order=sorted(set(r[1] for r in rows)|{len(raw)}); nxt=dict(zip(order[:-1],order[1:]))
    for m in meshes(): assert len(m[3])<20000,m[0]; repack.add(*m)
    R=[r for r in rows if not(r[0].startswith(('Wear_','Fit_','Zone_')) and not r[0].startswith('Wear_Man'))]+repack.NEW
    nxt.update(dict(zip([r[1] for r in repack.NEW],[r[1] for r in repack.NEW[1:]]+[len(repack.raw)]))); new=bytearray(); at={}; R2=[]
    for r in R:
        if r[1] not in at: at[r[1]]=len(new); new+=repack.raw[r[1]:nxt[r[1]]]
        R2.append((r[0],at[r[1]],*r[2:]))
    z=base64.b64encode(zstandard.ZstdCompressor(level=19).compress(bytes(new))).decode(); C=190000; parts=[z[i:i+C] for i in range(0,len(z),C)]
    shutil.rmtree(O+'ModelData',ignore_errors=True); os.makedirs(O+'ModelData'); f=lambda a:', '.join('%.4f'%x for x in a)
    for i,p in enumerate(parts,1): open(f'{O}ModelData/Data{i}.luau','w').write('-- Made by tools/models/archive/pack.py\nreturn "'+p+'"\n')
    open(O+'ModelData/Index.luau','w').write('-- Made by tools/models/archive/pack.py. name, start, points, normals, triangles, middle, size\nreturn {\n\tFiles = %d,\n\tMeshes = {\n'%len(parts)+''.join('\t\t{ "%s", %d, %d, %d, %d, Vector3.new(%s), Vector3.new(%s) },\n'%(n,o,a,b,c,f(m),f(s)) for n,o,a,b,c,m,s in R2)+'\t},\n}\n')
    from collections import Counter; c=Counter(); q=Counter()
    for r in repack.NEW: k=r[0].split('_')[1]; c[k]+=r[4]; q[k]+=1
    print(len(rows),'->',len(R2),len(new)//1000,'KB',len(z),len(parts)); print({k:(q[k],c[k]) for k in c}); print([r[0] for r in repack.NEW])
