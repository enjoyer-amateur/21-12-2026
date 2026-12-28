import sys; sys.path[:0]=['/root/mp','/root/v7']
import chk,maps2 as MM,v7,numpy as np,math
for F in MM.MAPS:
    if F.__name__ not in('hydro_dam','rocket_base','frost_valley'): continue
    m=chk.ready(F); bad=[]; k=0
    for q in m.X:
        if q['s']!='mod' or q['m'] not in v7.RK: continue
        k+=1; P=v7.pts(q['m'])*[q['sx'],q['sy'],q['sz']]; P=P[P[:,1]<P[:,1].min()+.3]; a=math.radians(q['r']); X=q['x']+P[:,0]*math.cos(a)+P[:,2]*math.sin(a); Z=q['z']-P[:,0]*math.sin(a)+P[:,2]*math.cos(a); g=np.nan_to_num(m.G.at(X,Z),nan=-99); d=(P[:,1]+q['y']-g)[g>-90]
        if len(d) and d.max()>-.1: bad.append((q['m'],round(q['x']),round(q['z']),round(float(d.max()),2),round(q['sx'],2),round(q['sy'],2),round(q['y'],1)))
    print(m.name,'rocks',k,'not in the ground',bad)
