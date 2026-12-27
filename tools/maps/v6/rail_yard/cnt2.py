"""pieces and parts like the export counts them: mesh pieces (zones) and collision"""
import sys,pickle,collections; sys.path.insert(0,'/root/mp'); import natural
ms,S=pickle.load(open('/root/v6/rail_yard/out/sol.pkl','rb')); import chk,maps2 as MM,props2 as P2,fixer,solids as SO
chk.ready(MM.rail_yard); m=ms[0]; C=collections.Counter(q['m'] for q in m.X if q['s']=='mod'); Z={};T={}
for n in C: o=natural.NEW[n] if n in natural.NEW else fixer.more(n,P2.REG[n]().done(**SO.DONE(n))); Z[n]=len(o); T[n]=sum(len(a[2]) for a in o.values())
p=[q for q in m.P if not q.get('nav')]; print('models',sum(C.values()),'mesh pieces',sum(Z[n]*C[n] for n in C),'triangles',sum(T[n]*C[n] for n in C),'parts',len(p),'shapes',sum(len(S.get(n,()))*C[n] for n in C))
k=int(sys.argv[1]) if len(sys.argv)>1 else 25
print('zones',[(n,Z[n],C[n]) for n in sorted(C,key=lambda n:-Z[n]*C[n])[:k]]); print('shapes',[(n,len(S.get(n,())),C[n]) for n in sorted(C,key=lambda n:-len(S.get(n,()))*C[n])[:k]]); print('tris',[(n,T[n],C[n]) for n in sorted(C,key=lambda n:-T[n]*C[n])[:k]])
print('parts by colour',collections.Counter(q['c'] for q in p).most_common(20))
