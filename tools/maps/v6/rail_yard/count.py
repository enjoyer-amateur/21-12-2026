"""triangles per model on the map (all copies)"""
import sys; sys.path.insert(0,'/root/mp'); import chk,maps2 as MM,props2 as P2,natural,fixer,solids as SO,collections
m=chk.ready(MM.rail_yard); C=collections.Counter(q['m'] for q in m.X if q['s']=='mod'); T={}
for n in C: o=natural.NEW[n] if n in natural.NEW else fixer.more(n,P2.REG[n]().done(**SO.DONE(n))); T[n]=sum(len(a[2]) for a in o.values())
print('models',sum(C.values()),'different',len(C),'triangles',sum(T[n]*C[n] for n in C),'houses',sum(T[n]*C[n] for n in C if n.startswith('House')),'parts',len(m.P),'visible',sum(1 for q in m.P if not q.get('hull')),'trees',collections.Counter(q['k'] for q in m.X if q['s']=='tree'),'lights',sum(q['s']=='light' for q in m.X))
for n in sorted(C,key=lambda n:-T[n]*C[n])[:int(sys.argv[1]) if len(sys.argv)>1 else 45]: print(n,T[n],'x',C[n],'=',T[n]*C[n],'old' if n not in natural.NEW else '')
