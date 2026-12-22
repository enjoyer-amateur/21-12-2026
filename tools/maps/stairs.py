import sys; sys.path.insert(0,'/root/mp'); import chk,maps2 as MM,core,math,numpy as np
for F in MM.MAPS:
    m=chk.ready(F); N=core.Nav(m); D,_=N.walk(N.near(*m.blue)); b=[]; n=0
    for q in m.P:
        if q['s']!='ramp' or q['c']=='roof' or q['h']<2: continue
        a=math.radians(q['r']); u=np.array([math.sin(a),math.cos(a)]); lo=np.array([q['x'],q['z']])+u*(q['d']/2+1.5); hi=np.array([q['x'],q['z']])-u*(q['d']/2+1.5); A,B=N.near(*lo,q['y'],4),N.near(*hi,q['y']+q['h'],4); n+=1
        if not A or not B: b.append(('no floor',q['c'],q['x'],q['z'],q['y'],bool(A),bool(B))); continue
        D2,_=N.walk(A,goal=B); l=D2.get(B,9e9)
        if l>q['d']*1.5+14: b.append(('detour',q['c'],q['x'],q['z'],q['y'],round(l) if l<9e8 else 'never'))
        if A not in D or B not in D: b.append(('cut off',q['c'],q['x'],q['z'],q['y']))
    print(m.name,n,b)
