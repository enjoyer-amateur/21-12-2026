"""jump flood: where can a player get with walking + jumping 7 + dropping; leaves map? traps?"""
import sys,os; sys.path.insert(0,'/root/mp'); os.chdir('/root/mp'); sys.setrecursionlimit(9999)
import chk,maps2 as MM,core,collections
for n in sys.argv[1:]:
    F=[f for f in MM.MAPS if f.__name__==n][0]; m=chk.ready(F); N=core.Nav(m); N.walk(N.near(*m.blue)); ND=N.nodes
    def nb(r,c,y):
        for dr in(-2,-1,0,1,2):
            for dc in(-2,-1,0,1,2):
                if dr or dc:
                    for a in ND.get((r+dr,c+dc),()):
                        lim=7.0 if max(abs(dr),abs(dc))==1 else 5.5
                        if a-y<=lim: yield (r+dr,c+dc,a)
        for k,w in N.lad.get((r,c,y),()): yield k
    S=N.near(*m.blue); seen={S}; q=collections.deque([S]); rev=collections.defaultdict(list)
    while q:
        a=q.popleft()
        for b in nb(*a):
            rev[b].append(a)
            if b not in seen: seen.add(b); q.append(b)
    back={S}; q=collections.deque([S])
    while q:
        b=q.popleft()
        for a in rev[b]:
            if a not in back: back.add(a); q.append(a)
    trap=seen-back; W,D=m.size
    print(n,'reach',len(seen),'traps',len(trap),sorted({(round(N.xs[c]/6)*6,round(N.zs[r]/6)*6,round(y)) for r,c,y in trap})[:40])
    out=[(N.xs[c],N.zs[r],y) for r,c,y in seen if abs(N.xs[c])>W/2-1.5 or abs(N.zs[r])>D/2-1.5]; print('outside',len(out),out[:10])
    hi=collections.Counter((round(N.xs[c]/20)*20,round(N.zs[r]/20)*20,round(y)) for r,c,y in seen if y>19); print('high',sorted(hi,key=lambda k:-k[2])[:30])
    walk,_=N.walk(S); jo=collections.Counter((round(N.xs[c]/20)*20,round(N.zs[r]/20)*20,round(y)) for r,c,y in seen if (r,c,y) not in walk and y>3); print('jump-only',len(jo),jo.most_common(30))
    # empty area: distance to nearest object > 22
    import numpy as np
    L=np.array([(p['x'],p['z'],core.rad(p)) for p in m.P if not p.get('deco') and p['c'] not in('clear','apron','sand','road','burnt') and p['h']>1.4 and p['y']<6 and p['y']>-3])
    E=[]
    for x in range(-int(W/2)+15,int(W/2),15):
        for z in range(-int(D/2)+15,int(D/2),15):
            d=(np.hypot(L[:,0]-x,L[:,1]-z)-np.minimum(L[:,2],8)).min()
            if d>20: E.append((x,z,round(float(d))))
    print('empty',sorted(E,key=lambda e:-e[2])[:40])
