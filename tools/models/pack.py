import numpy as np,struct,base64,zstandard,re
from look2 import R,B,L,BASE_X
raw=b''; rows=[]
def put(name,V,N,I):
    global raw
    lo,hi=V.min(0),V.max(0); c=(lo+hi)/2; s=np.maximum(hi-lo,1e-4)
    # drop unused vertices, weld identical ones
    q=np.round((V-lo)/s*65535).astype(np.uint16); n=np.round(np.clip(N,-1,1)*127).astype(np.int8)
    k=np.concatenate([q.astype(np.int32),n.astype(np.int32)],1); u,inv=np.unique(k,axis=0,return_inverse=True); I=inv.reshape(-1)[I]
    P,pi=np.unique(u[:,:3],axis=0,return_inverse=True); NN,ni=np.unique(u[:,3:],axis=0,return_inverse=True); pi,ni=pi.reshape(-1),ni.reshape(-1)
    F=pi[I]; ok=(F[:,0]!=F[:,1])&(F[:,1]!=F[:,2])&(F[:,0]!=F[:,2]); F=F[ok]; G=ni[I][ok]
    _,first=np.unique(np.sort(F,1),axis=0,return_index=True); first=np.sort(first); F,G=F[first],G[first]
    rows.append((name,len(raw),len(P),len(NN),len(F),c,s)); raw+=P.astype('<u2').tobytes()+NN.astype(np.int8).tobytes()+F.astype('<u2').tobytes()+G.astype('<u2').tobytes()
def flat(V,I):
    return
for k,(v,n,i,_) in R.items(): put('Rifle_'+k.replace('R_','Base_') if k.startswith('R_') else 'Rifle_'+k,v,n,i)
for k,(v,n,i,_) in B.items(): put('Bullet'+k[1:],v+[0,0,5*(int(k[1])-1)],n,i)
for k,(v,n,i,_) in L.items():
    if k[:3]=='Hat' or k[:5]=='Stand': continue
    v=v-[BASE_X[k.split('_')[0]],0,0]
    if k=='Target_Red': v=v.copy(); r=np.hypot(v[:,0],v[:,1]-5.2); v[r>1.3,2]+=0.55
    if k=='Trophy_Star': v=v+[0,0,.45]
    if k.startswith('Ring'): v=v-[0,8,0]
    put(k,v,n,i)
# --- second set: special skins, props2, outfits (outfits are stored relative to the body part they sit on)
from fit import F,S,P2,PX
for k,(v,n,i,_) in S.items():
    if k[0]!='B': put('Rifle_'+k,v,n,i)
for b in (9,10,11,12):
    for q in ('Case','Tip','Glow'):
        k=f'B{b}_{q}'; v,n,i,_=(P2 if b in (9,11) else S)[k]; put(f'Bullet{b}_{q}',v+[0,0,5*(b-9)],n,i)
for k,(v,n,i,_) in P2.items():
    if k[0]!='B': put(k,v-[PX[k.split('_')[0]],0,0],n,i)
REF=dict(Head=(0,4.6,0),Chest=(0,3.2,0),Back=(0,3.2,0))
KEEP={'Ranger_Head_A','Ranger_Head_B','Polar_Head_A','Polar_Head_B','Polar_Head_G','Polar_Back_B','Ronin_Head_A','Ronin_Head_B','Ronin_Back_B','Astro_Head_A','Astro_Head_G','Astro_Back_A','Astro_Back_B','Shadow_Head_B','Dragon_Head_B','Dragon_Head_G','Dragon_Back_A','Dragon_Back_G'}
for k,(v,n,i,_) in F.items():
    if k in KEEP: put('Fit_'+k,v-np.array(REF[k.split('_')[1]]),n,i)
# clothes: one index for point, normal and colour (normals = -1 marks them)
import cloth
for k,(v,n,i,c) in cloth.make().items():
    lo,hi=v.min(0),v.max(0); m=(lo+hi)/2; s=np.maximum(hi-lo,1e-4)
    P=np.round((v-lo)/s*65535).astype(np.int64); I=np.asarray(i); ar=np.linalg.norm(np.cross((P[I[:,1]]-P[I[:,0]])*s,(P[I[:,2]]-P[I[:,0]])*s),axis=1); I=I[ar>1]
    assert len(P)<65536; rows.append((k,len(raw),len(P),-1,len(I),m,s))
    # differences to the number before pack much better; every channel on its own
    d=lambda a,t,q:(np.diff(a,prepend=0)%q).astype(t).tobytes()
    raw+=b''.join(d(P[:,j],'<u2',65536) for j in range(3))+b''.join(d(np.round(np.clip(n[:,j],-1,1)*127).astype(np.int64),'u1',256) for j in range(3))+b''.join(d(np.round(c[:,j]*255).astype(np.int64),'u1',256) for j in range(3))+b''.join(d(I[:,j].astype(np.int64),'<u2',65536) for j in range(3))
z=base64.b64encode(zstandard.ZstdCompressor(level=19).compress(raw)).decode(); C=190000; parts=[z[i:i+C] for i in range(0,len(z),C)]
O='/mnt/user-data/outputs/gm/ModelData/'
for i,p in enumerate(parts,1): open(f'{O}Data{i}.luau','w').write('-- Made by tools/models/pack.py\nreturn "'+p+'"\n')
f=lambda a:', '.join('%.4f'%x for x in a)
open(O+'Index.luau','w').write('-- Made by tools/models/pack.py. name, start, points, normals, triangles, middle, size\nreturn {\n\tFiles = %d,\n\tMeshes = {\n'%len(parts)+''.join('\t\t{ "%s", %d, %d, %d, %d, Vector3.new(%s), Vector3.new(%s) },\n'%(n,o,a,b,c,f(m),f(s)) for n,o,a,b,c,m,s in rows)+'\t},\n}\n')
print(len(rows),'raw',len(raw),'b64',len(z),len(parts),'tris',sum(r[4] for r in rows),'normals up?',R['R_Body'][1][:2])
