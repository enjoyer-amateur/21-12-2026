"""Packs THE ARCHIVE: takes the old lobby out of ModelData, puts the new one in, writes LobbyData.luau. python3 pack.py"""
import sys; sys.path[:0]=['/root/ax','/root/lo','/root/mp','/root/lb']
import scene, layout as Y, houses; from ax import *; import lib,repack,base64,zstandard,shutil,solid
O='/mnt/user-data/outputs/gm/'
if not os.path.exists(O+'ModelData_prearc'): shutil.copytree(O+'ModelData',O+'ModelData_prearc')
lib.D=O+'ModelData_prearc/'; raw,rows=lib.unpack(); lib.rows=rows; repack.raw=bytearray(raw); repack.NEW.clear(); order=sorted(set(r[1] for r in rows)|{len(raw)}); nxt=dict(zip(order[:-1],order[1:]))
NAMES=list(houses.ALL)+'Rail Post Lamp Brazier Arcade Plinth PlinthR Capsule Monolith Heart Orbit Pad Edge Slot Claw Screen Stage Pillar Planter Cypress TowerA TowerB Isle Slab RockA RockB RockC RingA RingB LaneA LaneB LaneC LaneD Lane Words Book Page Halo Cup CupRing Clouds Dome Stars'.split()
SOL={}; big={}
for n in NAMES:
    D,B=scene.load(n); big[n]=sum(len(v[2]) for v in D.values())
    for z,(V,N,F,C) in D.items():
        if not len(F): continue
        assert len(F)<20000 and len(V)<65536,(n,z,len(F)); repack.add(f'Arc{n}_{z}',V,N,F,C)
    if n in houses.ALL: 
        try: B=list(B)+solid.more('Arc'+n,D,B,top=26,cells=(1.2,1.8,2.6,3.6),cap=70)
        except Exception as e: print('solid',n,e)
    if B: SOL['Arc'+n]=[(x,y,z,w,h,d,0 if T is None else math.atan2(T[0][2],T[0][0])) for x,y,z,w,h,d,T in B]
G,R=scene.load('ground')
for z,(V,N,F,C) in G.items(): repack.add(f'ArcGround_{z}',V,N,F,C)
GONE=('House','Land','Screen','Crystal','Fountain')
K=[r for r in rows if not r[0].startswith(GONE)]+repack.NEW; nxt.update(dict(zip([r[1] for r in repack.NEW],[r[1] for r in repack.NEW[1:]]+[len(repack.raw)]))); new=bytearray(); at={}; R2=[]
for r in K:
    if r[1] not in at: at[r[1]]=len(new); new+=repack.raw[r[1]:nxt[r[1]]]
    R2.append((r[0],at[r[1]],*r[2:]))
z=base64.b64encode(zstandard.ZstdCompressor(level=19).compress(bytes(new))).decode(); C_=190000; parts=[z[i:i+C_] for i in range(0,len(z),C_)]
shutil.rmtree(O+'ModelData',ignore_errors=True); os.makedirs(O+'ModelData'); f=lambda a:', '.join('%.4f'%x for x in a)
for i,p in enumerate(parts,1): open(f'{O}ModelData/Data{i}.luau','w').write('-- Made by tools/models/lobby5/pack.py\nreturn "'+p+'"\n')
open(O+'ModelData/Index.luau','w').write('-- Made by tools/models/lobby5/pack.py. name, start, points, normals, triangles, middle, size\nreturn {\n\tFiles = %d,\n\tMeshes = {\n'%len(parts)+''.join('\t\t{ "%s", %d, %d, %d, %d, Vector3.new(%s), Vector3.new(%s) },\n'%(n,o,a,b,c,f(m),f(s)) for n,o,a,b,c,m,s in R2)+'\t},\n}\n')
T=scene.things(); MOVE={'Heart','Orbit','Isle','Slab','RockA','RockB','RockC','RingA','RingB','TowerA','TowerB','Words','Book','Page','Halo','Cup','CupRing','Clouds','Dome','Stars'}; SKIP={'Rail','Arcade'}|set(houses.ALL)
g=lambda v:'%g'%round(float(v),3); row=lambda t:'\t\t{ "%s", %s },\n'%(t[0],', '.join(map(g,t[1:])))
B,D=Y.solids()
E=[(round(x,2),round(z,2),round(t,2),round(w,4),1 if o else 0) for x,z,t,w,o in R]
open(O+'LobbyData.luau','w').write('--!strict\n-- Made by tools/models/lobby5 (pack.py). x to the right, z to the arrival, seen from the middle of the start platform.\n-- Things / Moving: name, x, y, z, turn, size x, y, z. Moving ones are made by the client (LobbyLife)\n-- Edges: x, z, turn, stretch (10 studs = 1), 1 = with balustrade. Walk: boxes x, z, width, depth, turn. Discs: x, z, radius\n-- Solids: what you bump into, per model: x, y, z, width, height, depth, turn (front is +Z)\nreturn {\n\tThings = {\n'+''.join(row(t) for t in T if t[0] not in MOVE|SKIP)+'\t} :: { { any } },\n\tMoving = {\n'+''.join(row(t) for t in T if t[0] in MOVE)+'\t} :: { { any } },\n\tEdges = {\n'+''.join('\t\t{ %s },\n'%', '.join(map(g,e)) for e in E)+'\t} :: { { number } },\n\tWalk = {\n'+''.join('\t\t{ %s },\n'%', '.join(map(g,e)) for e in B)+'\t} :: { { number } },\n\tDiscs = {\n'+''.join('\t\t{ %s },\n'%', '.join(map(g,e)) for e in D)+'\t} :: { { number } },\n\tSolids = {\n'+''.join('\t\t%s = {\n%s\t\t},\n'%(k,''.join('\t\t\t{ %s },\n'%', '.join(map(g,s)) for s in v)) for k,v in SOL.items())+'\t} :: { [string]: { { number } } },\n}\n')
from collections import Counter; c=Counter(t[0] for t in T); st=sum(big.get(n,0)*k for n,k in c.items() if n in big); print('meshes',len(rows),'->',len(R2),'new',len(repack.NEW),'KB',len(new)//1000,'files',len(parts)); print('triangles without trees',st, 'static things',sum(1 for t in T if t[0] not in MOVE|SKIP),'moving',sum(1 for t in T if t[0] in MOVE),'edges',len(E),'solids',sum(map(len,SOL.values())),{k:len(v) for k,v in SOL.items()}); print(sorted(set(r[0].split('_')[0] for r in K if not r[0].startswith(('Arc','Wear','Rifle','Bullet','Crate','Hand')))))
print('data',os.path.getsize(O+'LobbyData.luau'))
