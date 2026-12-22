"""Adds crates and hands to the packed models and moves pieces that flicker. Reads ModelData_old, writes ModelData."""
import lib; lib.D='/root/lb/ModelData_old/'; import zstandard,base64,numpy as np
from lib import unpack
raw,rows=unpack(); raw=bytearray(raw)
MOVE={ # name: (add to middle), (times size)
 'Board_Cork':((0,0,.22),(1,1,1)),'Board_Paper':((0,0,.26),(1,1,1)),'Board_Pin':((0,0,.26),(1,1,1)),'Back_Inset':((0,0,.14),(1,1,1)),'Flag_Mark':((0,0,0),(1,1,2.1)),
 'Pad_Rays':((0,.07,0),(1,1,1)),'Table_Panel':((0,0,0),(1.035,1,1.035)),'Pillar_Band':((0,0,0),(1.035,1,1.035)),'Bench_Wood':((0,.1,.18),(1,1,1)),'Screen_Glow':((0,0,0),(1.012,1.012,1.14)),
 'Gift_Ribbon':((0,0,0),(1.012,1.004,1.012)),'Fountain_Water':((0,.12,0),(1,1,1)),'Lamp_Glow':((0,0,0),(1.03,1.02,1.03)),
 'Bullet5_Tip':((0,0,0),(1,1.09,1.09)),'Bullet10_Tip':((0,0,0),(1,1.1,1.1)),'Bullet12_Glow':((0,0,0),(1.0,1.05,1.05))}
def moved():
    out=[]
    for r in rows:
        if r[0] in MOVE: a,b=MOVE[r[0]]; r=(*r[:5],r[5]+np.array(a),r[6]*np.array(b))
        out.append(r)
    return out
def add(k,v,n,I,c):
    global raw
    lo,hi=v.min(0),v.max(0); m=(lo+hi)/2; s=np.maximum(hi-lo,1e-4); P=np.round((v-lo)/s*65535).astype(np.int64); I=np.asarray(I); ar=np.linalg.norm(np.cross((P[I[:,1]]-P[I[:,0]])*s,(P[I[:,2]]-P[I[:,0]])*s),axis=1); I=I[ar>1]; assert len(P)<65536
    NEW.append((k,len(raw),len(P),-1,len(I),m,s)); d=lambda a,t,q:(np.diff(a,prepend=0)%q).astype(t).tobytes()
    raw+=b''.join(d(P[:,j],'<u2',65536) for j in range(3))+b''.join(d(np.round(np.clip(n[:,j],-1,1)*127).astype(np.int64),'u1',256) for j in range(3))+b''.join(d(np.round(np.clip(c[:,j],0,1)*255).astype(np.int64),'u1',256) for j in range(3))+b''.join(d(I[:,j].astype(np.int64),'<u2',65536) for j in range(3))
NEW=[]
if __name__=='__main__':
    import fixer; fixer.GAP=.06
    import hands,pickle
    for i in range(1,7): # crates come from tools/models/crates (Blender), saved by show.py
        for k,(v,n,f,c) in pickle.load(open(f'/root/cr/c{i}.pkl','rb')).items(): add(k.replace('|Stone','').replace('|',''),v,n,f,c)
    for k,(v,n,i,c) in hands.make().items(): add(k,v,n,i,c)
    R=[r for r in moved() if not r[0].startswith('Wheel_')]+NEW
    z=base64.b64encode(zstandard.ZstdCompressor(level=19).compress(bytes(raw))).decode(); C=190000; parts=[z[i:i+C] for i in range(0,len(z),C)]; O='/mnt/user-data/outputs/gm/ModelData/'
    for i,p in enumerate(parts,1): open(f'{O}Data{i}.luau','w').write('-- Made by tools/models (pack.py, then repack.py)\nreturn "'+p+'"\n')
    f=lambda a:', '.join('%.4f'%x for x in a)
    open(O+'Index.luau','w').write('-- Made by tools/models (pack.py, then repack.py). name, start, points, normals, triangles, middle, size\nreturn {\n\tFiles = %d,\n\tMeshes = {\n'%len(parts)+''.join('\t\t{ "%s", %d, %d, %d, %d, Vector3.new(%s), Vector3.new(%s) },\n'%(n,o,a,b,c,f(m),f(s)) for n,o,a,b,c,m,s in R)+'\t},\n}\n')
    print(len(R),len(z),len(parts),[(r[0],r[4]) for r in NEW])
