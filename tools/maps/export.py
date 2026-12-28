import sys, os; sys.path.insert(0,'/root/mp')
import natural, cover, solids as SO, fixer, pickle; import chk, maps2 as MM, props2 as P2, back, pal, os, struct, base64, zstandard, numpy as np, shutil
from multiprocessing import Pool
O=os.environ.get('OUT','/mnt/user-data/outputs/gm/'); os.makedirs(O+'MapData',exist_ok=True); os.makedirs(O+'MapModelData',exist_ok=True)
f=lambda v:("%.2f"%(v+0.0)).rstrip("0").rstrip(".") if abs(v)>.004 else "0"
S=dict(box=1,cyl=2,ramp=3,hcyl=4,ball=5); FX=0
g4=lambda v:('%.4f'%(v+0.0)).rstrip('0').rstrip('.') if abs(v)>5e-5 else '0'
def quat(R):
    from scipy.spatial.transform import Rotation; return Rotation.from_matrix(R).as_quat()
def hexc(c): c=pal.BASE.get(c,c); return c.lstrip('#') if isinstance(c,str) else c
def lua(s): return '"'+s.replace('"','')+'"'
def one(m,back_):
    m.P=[q for q in m.P if not q.get('nav')]; vis=m.P; cs=sorted({q['c'] for q in vis}); L=["-- Made by tools/maps/export.py. Don't edit by hand.","-- Parts: shape (1 box, 2 cylinder, 3 ramp, 4 lying cylinder, 5 ball), x, y, z (centre), width, height, depth, turn, colour, kind (0 solid, 2 decoration, 3 invisible wall, 4 water, 5 invisible, a model stands there); shape 6 = tilted board under open stairs","-- Shapes: what you bump into, by model number: 1 box / 2 cylinder (along y), middle, size, turn (quaternion)","-- Models: name, x, y, z (ground), turn, colour (0 = none), scale x, y, z. Lights: x, y, z, turn, colour, range, brightness, kind (1 = lamp that shines down)","return {",f'\tName = "{m.name}", Fall = {m.fall}, Sea = {'true' if m.name in ('Oil Rig','Cargo Ship') else 'false'}, Wide = {m.size[0]}, Deep = {m.size[1]},',f"\tSpawn = Vector3.new({m.blue[0]}, {m.blue[2]}, {m.blue[1]}), SpawnRed = Vector3.new({m.red[0]}, {m.red[2]}, {m.red[1]}),"]
    L+=["\tColors = { "+", ".join(lua(hexc(c)) for c in cs)+" },","\tKinds = { "+", ".join(lua(c) for c in cs)+" },"]
    L.append("\tHides = {"); L+=[f'\t\t{{ {f(h["x"])}, {f(h["y"])}, {f(h["z"])}, {f(h["r"])}, {lua(h["note"])} }},' for h in m.hides]; L.append("\t},")
    L.append("\tSmokes = { "+", ".join(f"{{ {f(x)}, {f(y)}, {f(z)} }}" for x,z,y in m.smokes)+" },")
    import zones; L.append("\tZones = { "+", ".join(f"{{ {f(x)}, {f(y)}, {f(z)} }}" for x,y,z in zones.find(m))+" },")
    L.append("\tAreas = { "+", ".join(f"{{ {lua(n)}, {f(x)}, {f(z)} }}" for n,x,z in m.areas)+" },")
    L.append("\tRoutes = { "+", ".join(lua(r[0]) for r in m.routes)+" }, Tip = "+lua(m.text[0])+",")
    L.append("\tWater = { "+", ".join("{ "+", ".join(map(f,w))+" }" for w in getattr(m,'water',[]))+" },")
    import terra; L.append("\tFills = { "+", ".join("{ "+", ".join(map(f,(*w[:7],terra.MATS.index(w[7])+1)))+" }" for w in getattr(m,'fills',[]))+" }, -- ground over a tunnel: middle, size, turn, material")
    X=m.X; mo=[q for q in X if q['s']=='mod']; names=sorted({q['m'] for q in mo}|({back_} if back_ else set()))
    L.append("\tNames = { "+", ".join(map(lua,names))+" },"); row=[]
    for q in mo:
        c=hexc(q['c']) if q['c']!='white' else None; row.append("{"+",".join([str(names.index(q['m'])+1),f(q['x']),f(q['y']),f(q['z']),f(q['r']%360),lua(c) if c else '0']+([f(q[k]) for k in('sx','sy','sz')] if (q['sx'],q['sy'],q['sz'])!=(1,1,1) else []))+"}")
    if back_: row.append("{%d,0,0,0,0,0}"%(names.index(back_)+1))
    L.append("\tModels = {"); L+=["\t\t"+", ".join(row[i:i+6])+"," for i in range(0,len(row),6)]; L.append("\t},")
    for key,rows in (("Lights",["{"+",".join([f(q['x']),f(q['y']),f(q['z']),f(q['r']%360),lua(hexc(q['c'])),f(q['rng']),f(q['b']),str(q['k'])])+"}" for q in X if q['s']=='light']),("Trees",["{"+",".join([lua(q['k']),f(q['x']),f(q['y']),f(q['z']),f(q['h']),f(q['r'])])+"}" for q in X if q['s']=='tree']),("Signs",["{"+",".join([lua(q['t']),f(q['x']),f(q['y']),f(q['z']),f(q['r']),f(q['w']),f(q['h']),lua(hexc(q['c'])),lua(hexc(q['bg'])),'true' if q['flat'] else 'false'])+"}" for q in X if q['s']=='sign']),("Effects",["{"+",".join([lua(q['k']),f(q['x']),f(q['y']),f(q['z']),f(q['sc'])])+"}" for q in X if q['s']=='fx'])):
        L.append(f"\t{key} = {{"); L+=["\t\t"+", ".join(rows[i:i+6])+"," for i in range(0,len(rows),6)]; L.append("\t},")
    L.append("\tLadders = { "+", ".join("{"+",".join(map(f,(q['x'],q['y'],q['z'],q['h'],q['r']%360)))+"}" for q in m.L)+" }, -- x, y, z (foot), height, turn")
    if m.G is not None: L.append(f'\tGround = {{ X = {f(m.G.x0)}, Z = {f(m.G.z0)}, Wide = {m.G.nx}, Deep = {m.G.nz}, Data = "{m.G.pack()}" }},')
    L.append("\tShapes = {")
    for i,n in enumerate(names,1):
        if SOL.get(n): L.append(f"\t\t[{i}] = {{ "+", ".join("{"+",".join([str(k)]+[f(v) for v in a]+[f(max(v,.05)) for v in s]+[g4(v) for v in quat(R)])+"}" for k,a,R,s in SOL[n])+" },")
    L.append("\t},"); L.append("\tParts = {"); row=[]
    for q in m.P:
        k=5 if q.get('hull') else 3 if q["c"]=="clear" else 4 if q["c"] in("water","riverw") else 2 if q.get("deco") else 0
        row.append("{"+",".join(map(f,(6 if SO.isopen(q) else S[q["s"]],q["x"],q["y"]+q["h"]/2,q["z"],q["w"],q["h"],q["d"],q["r"]%360,cs.index(q["c"])+1,k)))+"}")
    L+=["\t\t"+", ".join(row[i:i+5])+"," for i in range(0,len(row),5)]+["\t},","}"]; return "\n".join(L)+"\n",names
def split(name,t):
    """a module may only have 200,000 letters: ground and shapes get their own files (MapData.luau puts them together)"""
    import re
    g=re.search(r'\tGround = (\{.*?\}),\n',t); H='-- Made by tools/maps/export.py. Do not edit by hand.\n'
    if g: t=t.replace(g[0],''); open(O+'MapData/'+name+'Ground.luau','w').write(H+'return '+g[1]+'\n')
    i,j=t.find('\tShapes = {'),t.find('\tParts = {'); sh=t[i:j]; t=t[:i]+t[j:]; open(O+'MapData/'+name+'Shapes.luau','w').write(H+'return '+sh.strip()[len('Shapes = '):].rstrip().rstrip(',')+'\n'); open(O+'MapData/'+name+'.luau','w').write(t); assert max(len(t),len(sh))<195000,(name,len(t),len(sh))
def mesh(n):
    if n.startswith('Back'): return n,natural.back(BK[n])
    if n in natural.NEW: return n,natural.NEW[n]
    return n,fixer.more(n,P2.REG[n]().done(**SO.DONE(n)))
BK={'Back'+k.replace(' ',''):k for k in back.BACK}
if __name__=='__main__':
    need=set(); order=[]; MS=[chk.ready(F) for F in MM.MAPS]; SOL=cover.run(MS,SO.run(MS,False),False); pickle.dump((MS,SOL),open('sol.pkl','wb')); [SO.walk(m,SOL) for m in MS]
    print('-')
    for m in MS:
        b='Back'+m.name.replace(' ',''); t,n=one(m,b if b in BK else None); need|=set(n); order.append(m.name.replace(' ','')); split(order[-1],t); print(m.name,len(t),len(n))
    with Pool(2) as p: G=dict(p.map(mesh,sorted(need),chunksize=2))
    raw=b''; rows=[]; tri=0
    for n in sorted(need):
        for z,(V,N,I,C) in G[n].items():
            lo,hi=V.min(0),V.max(0); mi=(lo+hi)/2; s=np.maximum(hi-lo,1e-3); P=np.round((V-lo)/s*65535).astype(np.int64); a=np.linalg.norm(np.cross(V[I[:,1]]-V[I[:,0]],V[I[:,2]]-V[I[:,0]]),axis=1); I=I[a>1e-5]; assert len(P)<60000 and len(I)<=20000,(n,len(P),len(I)); assert s.max()<2040,(n,s)
            # triangles in an order that packs well
            rows.append((n+'|'+z,len(raw),len(P),-1,len(I),mi,s)); tri+=len(I); d=lambda a,t,q:(np.diff(a,prepend=0)%q).astype(t).tobytes(); q=np.round(np.clip(C,0,1)*63)/63*255
            raw+=b''.join(d(P[:,j],'<u2',65536) for j in range(3))+b''.join(d(np.round(np.clip(N[:,j],-1,1)*30).astype(np.int64)*4,'u1',256) for j in range(3))+b''.join(d(np.round(q[:,j]).astype(np.int64),'u1',256) for j in range(3))+b''.join(d(I[:,j].astype(np.int64),'<u2',65536) for j in range(3))
    z=base64.b64encode(zstandard.ZstdCompressor(level=19).compress(raw)).decode(); K=190000; parts=[z[i:i+K] for i in range(0,len(z),K)]; D=O+'MapModelData/'; [os.remove(D+x) for x in os.listdir(D)]
    for i,p in enumerate(parts,1): open(f'{D}Data{i}.luau','w').write('-- Made by tools/maps/export.py\nreturn "'+p+'"\n')
    g=lambda a:', '.join('%.4f'%x for x in a)
    open(D+'Index.luau','w').write('-- Made by tools/maps/export.py. name|zone (P paint, R rest, G glow), start, points, -1 = colours inside, triangles, middle, size\nreturn {\n\tFiles = %d,\n\tMeshes = {\n'%len(parts)+''.join('\t\t{ "%s", %d, %d, %d, %d, Vector3.new(%s), Vector3.new(%s) },\n'%(n,o,a,b,c,g(m),g(s)) for n,o,a,b,c,m,s in rows)+'\t},\n}\n')
    print(len(rows),'meshes',tri,'tris raw',len(raw),'b64',len(z),'files',len(parts))
