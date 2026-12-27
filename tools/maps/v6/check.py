"""All checks and pictures for ONE map with its v6 edit. Usage: nice -n 5 python3 /root/v6/check.py <map> [walk|solid|audit|overlap|top|all ...]
walk: routes, hides, smokes, ladders. solid: collision shapes, still reachable with them. audit: flicker, see-through, walk-through, invisible walls (needs solid first). overlap: things in each other / too close.
top: picture from above + hero view -> /root/v6/<map>/out/top.png hero.png. Everything is written to /root/v6/<map>/out."""
import sys, os, pickle, math; sys.path.insert(0,'/root/mp'); key=sys.argv[1]; want=sys.argv[2:] or ['walk']; O=f'/root/v6/{key}/out/'; os.makedirs(O,exist_ok=True); os.chdir(O)
import chk, maps2 as MM, core, solids as SO, cover; F=[f for f in MM.MAPS if f.__name__==key][0]
if 'all' in want: want=['walk','solid','audit','overlap','top']
m=chk.ready(F); print(m.name,'pieces',len(m.P),'models',sum(q['s']=='mod' for q in m.X),'ground',None if m.G is None else m.G.h.shape)
if 'walk' in want:
    N,r=core.check(m); D=r.pop('D',None) or {}; print(r); print('ladders',len(m.L),'bad',N.badlad,'unreachable',[(round(l['x']),round(l['z'])) for l in m.L if not any(k in D for k in [N.near(l['x']-math.sin(math.radians(l['r']))*3.4,l['z']-math.cos(math.radians(l['r']))*3.4,l['y']+l['h'],3.6)])])
    if m.G is None: pass
if 'solid' in want: S=cover.run([m],SO.run([m],False),True); SO.walk(m,S); pickle.dump(([m],S),open('sol.pkl','wb')); print('own shapes',sum(len(S.get(q['m'],())) for q in m.X if q['s']=='mod'))
if 'audit' in want:
    import audit; ms,S=pickle.load(open('sol.pkl','rb')); audit.SOL.clear() if isinstance(audit.SOL,dict) else 0; audit.SOL.update(S); o=audit.audit(ms[0])
    for kind in('see-through','flicker','walk-through','invisible wall'): L=sorted(((v[0],k[1],v[1]) for k,v in o.items() if k[0]==kind and v[0]>(2 if kind!='flicker' else 0)),reverse=True); print(kind,sum(x[0] for x in L),[f'{b}:{a}@{c}' for a,b,c in L[:30]])
if 'overlap' in want:
    import overlap, close; print('close:'); [print(k,a['n'],tuple(int(a['q'][v]) for v in 'xzy'),'|',b['n'],tuple(int(b['q'][v]) for v in 'xzy'),c.astype(int).tolist()) for k,a,b,c in close.near(m)[:60]]
if 'top' in want:
    import view; S=view.scene(m); sk=view.SKY[m.name]; k=dict(sky=sk[0],hor=sk[1],light=sk[2],R=330); view.pic(S,(0,560,30),(0,0,0),50,1600,1100,'top.png',**k); e,t,f=m.hero; view.pic(S,e,t,f,1500,820,'hero.png',**k)
