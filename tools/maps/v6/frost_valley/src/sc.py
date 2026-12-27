"""own shapes per model: sc.py <map>  (needs out/sol.pkl)"""
import sys,pickle,collections; sys.path.insert(0,'/root/mp'); ms,S=pickle.load(open(f'/root/v6/{sys.argv[1]}/out/sol.pkl','rb')); m=ms[0]; N=collections.Counter(q['m'] for q in m.X if q['s']=='mod')
L=sorted(((len(S.get(n,()))*k,n,k,len(S.get(n,()))) for n,k in N.items()),reverse=True); print('own',sum(l[0] for l in L),'hull parts',sum(1 for p in m.P if not p.get('nav'))); print([l[1:] for l in L if l[0]>4][:45])
