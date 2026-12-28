"""Puts the models of real.py into MapModelData in place of the old ones with the same name."""
import sys; sys.path[:0]=['/root/ar','/root/mp','/root/lb','/root/lod']
import re,base64,zstandard,numpy as np,os,shutil,repack,real
from pack import weld
D=os.environ.get('MD','/root/up9/src/server/MapModelData/'); O=os.environ.get('MO','/mnt/user-data/outputs/gm/MapModelData_real/')
ix=open(D+'Index.luau').read(); n=int(re.search(r'Files = (\d+)',ix)[1]); raw=zstandard.ZstdDecompressor().decompress(base64.b64decode(''.join(re.search(r'return "(.*)"',open(f'{D}Data{i}.luau').read(),re.S)[1] for i in range(1,n+1))),max_output_size=10**9)
v=lambda s:np.array(list(map(float,s.split(','))))
rows=[(a,int(b),int(c),int(d),int(e),v(f),v(g)) for a,b,c,d,e,f,g in re.findall(r'\{ "([^"]+)", (-?\d+), (-?\d+), (-?\d+), (-?\d+), Vector3.new\(([^)]*)\), Vector3.new\(([^)]*)\) \}',ix)]
assert len(rows)==ix.count('{ "'),(len(rows),ix.count('{ "'))
order=sorted(set(r[1] for r in rows)|{len(raw)}); nxt=dict(zip(order[:-1],order[1:])); repack.raw=bytearray(raw); repack.NEW.clear(); old=sum(r[4] for r in rows if r[0].split('|')[0] in real.ALL)
for k,f in real.ALL.items():
    for z,d in f().items(): repack.add(f'{k}|{z}',*weld(*d))
RUST=re.compile(r'^(Container(Rusty|Worn)|OpenBoxRusty|.*[Dd]rum|HideBarrels|GoodDrums|SoftFvOreCart|SoftFvHeadframe|SoftFvBufferStop|Tank|Silo|SoftDerail|MeshDerail|SoftCoal|SoftYard|SoftCsTipped|SoftHyPipeSeg)')
CLOTH=re.compile(r'^(Bunk|BagTrain|SoftBag|Loft)'); PLAIN=re.compile(r'^(Counter|Barrier)')
rows=[(r[0] if '|X' not in r[0] or RUST.match(r[0]) else r[0].replace('|X','|F1' if CLOTH.match(r[0]) else '|R9' if PLAIN.match(r[0]) else '|M9'),*r[1:]) for r in rows]
nxt.update(dict(zip([r[1] for r in repack.NEW],[r[1] for r in repack.NEW[1:]]+[len(repack.raw)])))
R=[r for r in rows if r[0].split('|')[0] not in real.ALL]+repack.NEW; new=bytearray(); R2=[]
for r in R: R2.append((r[0],len(new),*r[2:])); new+=repack.raw[r[1]:nxt[r[1]]]
z=base64.b64encode(zstandard.ZstdCompressor(level=19).compress(bytes(new))).decode(); C=190000; parts=[z[i:i+C] for i in range(0,len(z),C)]; shutil.rmtree(O,ignore_errors=True); os.makedirs(O); f=lambda a:', '.join('%.4f'%x for x in a)
for i,p in enumerate(parts,1): open(f'{O}Data{i}.luau','w').write('-- Made by tools/maps/export.py and tools/maps/real/packreal.py\nreturn "'+p+'"\n')
open(O+'Index.luau','w').write('-- Made by tools/maps/export.py and tools/maps/real/packreal.py. name|zone (P paint, R rest, G glow), start, points, -1 = colours inside, triangles, middle, size\nreturn {\n\tFiles = %d,\n\tMeshes = {\n'%len(parts)+''.join('\t\t{ "%s", %d, %d, %d, %d, Vector3.new(%s), Vector3.new(%s) },\n'%(n,o,a,b,c,f(m),f(s)) for n,o,a,b,c,m,s in R2)+'\t},\n}\n')
print(len(rows),'->',len(R2),n,'->',len(parts),'files; triangles',old,'->',sum(r[4] for r in repack.NEW))
