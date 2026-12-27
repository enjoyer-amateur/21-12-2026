from pv import *; from rk import *
line=[(0,0),(20,3),(45,-2),(60,0)]; P=cliff(line,-9.5,0,seed=4); o=model(P,seed=4).done(dist=5,k=.6); print(len(P),{k:len(v[2]) for k,v in o.items()})
P2=cliff([(0,-40),(30,-42),(60,-40)],0,18,seed=8,step=1.8,relief=2.2,block=(6,3.6)); o2=model(P2,seed=8).done(dist=6,k=.6); print(len(P2))
o3=model(np.concatenate([boulder((9,8,8),3),boulder((13,7,9),5)+[15,1,0],boulder((6,11,6),9)+[28,3,0]]),seed=2).done(dist=5,k=.6)
show([tri(o),tri(o2),tri(o3,(4,-8,16))],'/root/v6/frost_valley/out/rk.png',[30,2,52],[30,2,0],snow=-8.5)
