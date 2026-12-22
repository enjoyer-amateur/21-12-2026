import json,struct,numpy as np
D='/mnt/user-data/uploads/21-12-2026/tools/models/'
def load(n):
    b=open(D+n,'rb').read(); L=struct.unpack('<I',b[12:16])[0]; j=json.loads(b[20:20+L]); bin_=b[28+L:]
    T={5126:'<f4',5125:'<u4',5123:'<u2',5121:'u1'}; W={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}
    def acc(i):
        a=j['accessors'][i]; v=j['bufferViews'][a['bufferView']]; o=v.get('byteOffset',0)+a.get('byteOffset',0); t=np.dtype(T[a['componentType']]); w=W[a['type']]; st=v.get('byteStride',0)
        if st and st!=t.itemsize*w: return np.array([np.frombuffer(bin_,t,w,o+k*st) for k in range(a['count'])])
        return np.frombuffer(bin_,t,a['count']*w,o).reshape(-1,w)
    out={}
    for nd in j['nodes']:
        if 'mesh' not in nd: continue
        m=j['meshes'][nd['mesh']]; V=[];N=[];I=[];o=0
        for p in m['primitives']:
            v=acc(p['attributes']['POSITION']).astype(float); V.append(v); N.append(acc(p['attributes']['NORMAL']).astype(float) if 'NORMAL' in p['attributes'] else np.zeros_like(v)); I.append(acc(p['indices']).reshape(-1,3).astype(int)+o); o+=len(v)
        out[nd.get('name') or m['name']]=(np.concatenate(V)+np.array(nd.get('translation',[0,0,0])),np.concatenate(N),np.concatenate(I),{k:nd[k] for k in nd if k in('rotation','scale','matrix','translation')})
    return out,j
if __name__=='__main__':
    for n in ('rifles','bullets','lobby1','lobby2'):
        o,j=load(n+'.glb'); print(n,len(o),'tris',sum(len(a[2]) for a in o.values()),'max',max((len(a[2]),k) for k,a in o.items()),[x[3] for x in o.values() if x[3]][:2]); k=list(o)[0]; print(k,o[k][0].min(0),o[k][0].max(0))
