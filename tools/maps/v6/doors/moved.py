import sys; sys.path[:0]=['/root/mp']; import pickle,chk,maps2 as MM,close,clear
for F in MM.MAPS:
    m=chk.ready(F); T=[(n,x+t[0],z+t[1]) for n,x,z,t in clear.MOVE.get(m.name,[]) if t]
    for k,a,b,c in close.near(m,.5):
        for n,x,z in T:
            for o in(a,b):
                if o['n']==n and abs(o['q']['x']-x)<3 and abs(o['q']['z']-z)<3: print(m.name,k,a['n'],b['n'],c.astype(int).tolist())
