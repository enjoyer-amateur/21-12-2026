import sys; sys.path.insert(0,'/root/mp'); import chk,maps2 as MM,natural,props2 as P2,collections
m=chk.ready([f for f in MM.MAPS if f.__name__==sys.argv[1]][0]); W,D=m.size; T=collections.Counter(); N=collections.Counter(); c={}
for q in m.X:
    if q['s']!='mod': continue
    n=q['m']
    if n not in c: c[n]=sum(len(v[2]) for v in (natural.NEW.get(n) or P2.REG[n]().done()).values())
    T[n]+=c[n]; N[n]+=1
print('triangles',sum(T.values()),'pieces',sum(N.values()),'models',len(N),'parts',len(m.P),'not mine/shared',[n for n in N if n not in natural.NEW]); print([(n,N[n],t) for n,t in T.most_common(24)])
