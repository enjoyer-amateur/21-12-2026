"""walkable places of every map (from the collision): walk.pkl {key: array x,y,z on a 2 stud grid}"""
import sys; sys.path[:0]=['/root/mp','/root/v6/doors']
import pickle,numpy as np,doors,maps2 as MM,chk
[chk.ready(F) for F in MM.MAPS]
MS,SOL=pickle.load(open('/tmp/new.pkl','rb')); KEYS=['OilRig','HydroDam','Airport','RocketBase','RailYard','CargoShip','FrostValley']; O={}
for k,m in zip(KEYS,MS):
    g,V=doors.voxels(m,SOL); F,n=doors.flood(g,V,m,1); P=[]
    print(k,m.name,F.shape,F.min(),F.max(),n)
    for i in range(0,g.nx,4):
        for j in range(0,g.nz,4):
            for l in F[i,j]:
                if l>0: P.append((g.x0+(i+.5)*.5,g.y0+l*.5,g.z0+(j+.5)*.5))
    O[k]=np.array(P); print(len(P),O[k].min(0),O[k].max(0))
pickle.dump(O,open('walk.pkl','wb'))
