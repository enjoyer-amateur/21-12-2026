import sys; sys.path.insert(0,'/root/lo'); import solid
import sys; sys.path.insert(0,'/root/lb'); import pickle,re,math,numpy as np,repack,lib,zstandard,base64,hands,build2
from forge import finish
O='/mnt/user-data/outputs/gm/'; L=[]; SOL={}
def group(n,D,B):
    for z,(v,nn,f,c) in D.items(): L.append((f'{n}_{z}',v,nn,f,c))
    B=list(B)+(solid.more(n,D,B) if n.startswith(('House','LandLane','LandStage')) else [])
    if B: SOL[n]=[(x,y,z,w,h,d,0 if T is None else math.atan2(T[0][2],T[0][0])) for x,y,z,w,h,d,T in B]
for f,n in(('armory','HouseArmory'),('lab','HouseLab'),('studio','HouseStudio'),('practice2','HouseRange'),('fame','HouseRanks'),('daily','HouseDaily'),('bank2','HouseBank'),('front','LandFront'),('pad','LandPad'),('edge','LandEdge'),('slot','LandSlot'),('tower','LandTower'),('famecup','LandCup'),('fence','LandFence'),('lamp2','LandLamp'),('bench2','LandBench'),('fountain2','LandFountain'),('ground','LandGround')): group(n,*pickle.load(open(f'b_{f}.pkl','rb')))
for n,(D,B) in pickle.load(open('b_land.pkl','rb')).items(): group('Land'+n,D,B)
for n,f in(('LandCoin','coin'),('LandStar','bigstar'),('LandBalloon','balloon'),('LandButterfly','bfly'),('LandBird','bird'),('LandBirdBody','birdbody'),('LandPlinth','plinth'),('LandStage','stage')): p=getattr(build2,f)(); group(n,finish(p,floor=n in('LandPlinth','LandStage')),p.B)
import fixer; fixer.GAP=.06
for i in range(1,7):
    for k,(v,n,f,c) in pickle.load(open(f'/root/cr/c{i}.pkl','rb')).items(): repack.add(k.replace('|Stone','').replace('|',''),v,n,f,c)
for k,(v,n,i,c) in hands.make().items(): repack.add(k,v,n,i,c)
for k,v,n,f,c in L: assert len(f)<20000,(k,len(f)); repack.add(k,v,n,f,c)
GONE=('Wheel','Awning','Pillar','Back','Wall','Gate','Sign','Flag','Vault','Podium','Trophy','Island','Rock','Board','Pad','Pylon','Fountain','Lamp','Bench','Coins','Gems')
R=[r for r in repack.moved() if r[0].split('_')[0] not in GONE]+repack.NEW
# only what is still used
raw=repack.raw; new=bytearray(); R2=[]
order=sorted(set(r[1] for r in lib.rows)|set(r[1] for r in repack.NEW)|{len(raw)}); nxt=dict(zip(order[:-1],order[1:])); at={}
for r in R:
    if r[1] not in at: at[r[1]]=len(new); new+=raw[r[1]:nxt[r[1]]]
    R2.append((r[0],at[r[1]],*r[2:]))
z=base64.b64encode(zstandard.ZstdCompressor(level=19).compress(bytes(new))).decode(); C=190000; parts=[z[i:i+C] for i in range(0,len(z),C)]
import os,shutil; shutil.rmtree(O+'ModelData',ignore_errors=True); os.makedirs(O+'ModelData')
for i,p in enumerate(parts,1): open(f'{O}ModelData/Data{i}.luau','w').write('-- Made by tools/models (pack.py, then lobby/pack.py)\nreturn "'+p+'"\n')
f=lambda a:', '.join('%.4f'%x for x in a)
open(O+'ModelData/Index.luau','w').write('-- Made by tools/models/lobby/pack.py. name, start, points, normals, triangles, middle, size\nreturn {\n\tFiles = %d,\n\tMeshes = {\n'%len(parts)+''.join('\t\t{ "%s", %d, %d, %d, %d, Vector3.new(%s), Vector3.new(%s) },\n'%(n,o,a,b,c,f(m),f(s)) for n,o,a,b,c,m,s in R2)+'\t},\n}\n')
n,m=pickle.load(open('mask.pkl','rb'))
open(O+'LobbyData.luau','w').write('--!strict\n-- Made by tools/models/lobby (pack.py). Solids: what you bump into, per building: x, y, z, width, height, depth, turn (front is +Z)\n-- Grass: a map of the lawn, 4 studs per letter, row after row along x. 0 = paved or built, 1 = grass, 2 = grass right next to a path\nreturn {\n\tHalf = %d,\n\tGrass = "%s",\n\tSolids = {\n'%(n,m)+''.join('\t\t%s = {\n%s\t\t},\n'%(k,''.join('\t\t\t{ %s },\n'%', '.join('%g'%round(float(q),3) for q in s) for s in v)) for k,v in SOL.items())+'\t} :: { [string]: { { number } } },\n}\n')
print(len(R2),len(z),len(parts),sum(r[4] for r in R2 if r[0].startswith(('House','Land'))))
