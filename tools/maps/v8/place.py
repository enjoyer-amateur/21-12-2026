"""Where the new things stand: open flat ground, never in a passage, away from starts, hiding places and smoke spots. -> Extras.luau"""
import os,sys; os.environ['MAPMODELS']='/root/v8/Models/'; sys.path[:0]=['/root/v7']
from gv import *; import pickle,core
W=pickle.load(open('/root/v7/walk.pkl','rb')); NAME=dict(OilRig='Oil Rig',HydroDam='Hydro Dam',Airport='Airport',RocketBase='Rocket Base',RailYard='Rail Yard',CargoShip='Cargo Ship',FrostValley='Frost Valley')
# kind: half length, half width (what it covers), how many, distance to the next one of its kind
SZ=dict(Meteor=(5.6,5.2),Wreck=(10.2,4.1),TankTrap=(3.2,3.0),RuinWall=(4.9,1.2),Sandbags=(5.4,1.4),Rubble=(4.6,4.6))
PLAN=dict(OilRig=[('Meteor',2,60,.72),('Sandbags',5,30,1),('Rubble',2,40,.5)],CargoShip=[('Meteor',2,70,.62),('Sandbags',5,40,1),('Rubble',3,40,.5)],
 HydroDam=[('Meteor',3,70,1),('Wreck',2,70,1),('RuinWall',4,45,1),('TankTrap',4,30,1),('Sandbags',4,40,1),('Rubble',4,45,.6)],Airport=[('Meteor',4,90,1.1),('Wreck',3,80,1),('TankTrap',7,30,1),('RuinWall',4,60,1),('Sandbags',6,45,1),('Rubble',4,60,.6)],
 RocketBase=[('Meteor',4,90,1.1),('Wreck',2,90,1),('TankTrap',7,30,1),('RuinWall',4,60,1),('Sandbags',6,45,1),('Rubble',4,60,.6)],RailYard=[('Meteor',3,90,1),('Wreck',3,80,1),('TankTrap',4,40,1),('RuinWall',5,50,1),('Sandbags',5,45,1),('Rubble',5,50,.6)],
 FrostValley=[('Meteor',4,90,1),('TankTrap',4,40,1),('RuinWall',2,60,1),('Sandbags',4,50,1),('Rubble',2,60,.6)])
OUT={}; PIC=[]
def topmap(S):
    M=core.look(np.array([1e-4,1.,0]),(0,0,0)); n=3000; R=max(S.size)/2+30; ps=n/2/R; z=np.zeros(n*n,np.float32); k=((S.f&2)==0)&(~np.array([o.startswith('Back') for o in S.obj])[S.o]); LB.sun(q(S.t[k]),q(S.o[k],np.int32),int(k.sum()),q(M),cf(0),cf(0),cf(ps),n,z.ctypes.data_as(ctypes.c_void_p)); return M,ps,n,z.reshape(n,n)
for key in KEYS:
    S=Scene(key); P=np.asarray(W[key],float)
    if key not in('OilRig','CargoShip'): # nothing at the bottom of a lake
        for w in S.water: P=P[~((abs(P[:,0]-w[0])<w[2]/2)&(abs(P[:,2]-w[1])<w[3]/2)&(P[:,1]<w[4]+.4))]
    t=S.text; r=np.random.default_rng(7); g={}
    for i,p in enumerate(P): g.setdefault((round((p[0]+.75)/2),round((p[2]+.75)/2)),[]).append(p[1])
    # top of everything, seen from the sky: a coarse height map from the triangles themselves
    T=S.t.reshape(-1,3,3); cell=1.; X0=-S.size[0]/2-20; Z0=-S.size[1]/2-20; nx,nz=int(S.size[0]+40),int(S.size[1]+40); top=np.full((nx,nz),-99.)
    M,ps,n,zz=topmap(S)
    tri=T; keep=[not (o.startswith('Back') or o=='water') for o in S.obj]; keep=np.array(keep)[S.o]; T=T[keep]
    big=np.ptp(T[:,:,[0,2]],1).max(1)
    for lo,hi,k in((0,1.2,1),(1.2,4,4),(4,12,12),(12,60,50),(60,1e9,220)):
        Q=T[(big>=lo)&(big<hi)]
        if not len(Q): continue
        u=(np.arange(k)+.5)/k; a,b=np.meshgrid(u,u); m=(a+b)<=1.; a,b=a[m],b[m]
        if not len(a): a,b=np.array([1/3]),np.array([1/3])
        for c in range(0,len(Q),4000):
            q_=Q[c:c+4000]; pts=(q_[:,None,0]*(1-a-b)[None,:,None]+q_[:,None,1]*a[None,:,None]+q_[:,None,2]*b[None,:,None]).reshape(-1,3); i=((pts[:,0]-X0)/cell).astype(int); j=((pts[:,2]-Z0)/cell).astype(int); ok=(i>=0)&(i<nx)&(j>=0)&(j<nz); np.maximum.at(top,(i[ok],j[ok]),pts[ok,1])
    v3=lambda k:list(map(float,re.search(k+r' = Vector3.new\(([^)]*)\)',t)[1].split(','))); starts=[v3('Spawn'),v3('SpawnRed')]; hid=[list(map(float,a[:3])) for a in nums(re.search(r'\n\tHides = \{(.*?)\},\s*(--[^\n]*)?\n\t[A-Z]',t,re.S)[1])]; smk=[list(map(float,a[:3])) for a in nums(re.search(r'\n\tSmokes = \{(.*?)\},\s*(--[^\n]*)?\n',t,re.S)[1])]
    lad=[list(map(float,a[:3])) for a in nums(re.search(r'\n\tLadders = \{(.*?)\},\s*(--[^\n]*)?\n',t,re.S)[1]) if len(a)>3]
    sx,sz=S.size; used=[]; E=[]
    def free(p,a,hl,hw,m):
        c,s=math.cos(a),math.sin(a); R=hl+m+.5
        for i in range(math.floor((p[0]-R)/2),math.ceil((p[0]+R)/2)+1):
            for j in range(math.floor((p[2]-R)/2),math.ceil((p[2]+R)/2)+1):
                x,z=i*2-.75-p[0],j*2-.75-p[2]; u,w=x*c-z*s,x*s+z*c
                if abs(u)>hl+m or abs(w)>hw+m: continue
                l=g.get((i,j)); 
                if not l or min(abs(h-p[1]) for h in l)>.55: return False
                X,Z=int(x+p[0]-X0),int(z+p[2]-Z0)
                if top[X,Z]>p[1]+1.3: return False
        return True
    for kind,cnt,apart,sc in PLAN[key]:
        hl,hw=(v*sc for v in SZ[kind]); got=[]; order=r.permutation(len(P)); m={'Meteor':5.2,'Wreck':5.,'TankTrap':4.5,'RuinWall':5.,'Sandbags':4.6,'Rubble':3.4}[kind]
        if key in('OilRig','CargoShip'): m=min(m,3.7)
        for tr in range(2):
            for i in order[:26000]:
                if len(got)>=cnt: break
                p=P[i]
                if abs(p[0])>sx/2-14 or abs(p[2])>sz/2-14 and key!='CargoShip': continue
                D=lambda L:min((math.hypot(p[0]-q_[0],p[2]-q_[2]) for q_ in L),default=1e9)
                if D(starts)<(34 if key in('OilRig','CargoShip') else 44) or D([h for h in hid if abs(h[1]-p[1])<9])<hl+7 or D([h for h in smk if abs(h[1]-p[1])<9])<hl+4 or D(lad)<hl+6 or D(got)<apart*(1 if tr==0 else .6) or any(math.hypot(p[0]-u[0],p[2]-u[2])<u[3]+hl+5.5 for u in used): continue
                a=r.uniform(0,2*math.pi) if kind in('Meteor','TankTrap','Rubble') else r.choice(8)*math.pi/4+r.uniform(-.12,.12)
                if kind in('Wreck','Meteor') and S.G is not None and abs(float(S.G.at(p[0],p[2]))-p[1])>1.2: continue # not on a roof
                if not free(p,a,hl,hw,m*(1 if tr==0 else .85)): continue
                got.append(p); used.append((p[0],p[1],p[2],hl)); V=[x for x in ('Meteor','Wreck') if x==kind]; name=kind+(('A' if len(got)%2 else 'B') if V else ''); y=p[1]
                if S.G is not None: y=float(S.G.at(p[0],p[2])) if abs(float(S.G.at(p[0],p[2]))-p[1])<1.2 else p[1]
                tp=max(top[int(p[0]-X0),int(p[2]-Z0)],top[int(p[0]-X0)+1,int(p[2]-Z0)]); y=tp if 0<=tp-y<.75 else y
                E.append((name,round(p[0],1),round(y,2),round(p[2],1),round(math.degrees(a)),sc))
        print(key,kind,len(got),'/',cnt,flush=True)
    OUT[NAME[key]]=E
    # look at it
    I=[];N=[]
    for e in E: pass
    pickle.dump(OUT,open('extras.pkl','wb'))
f=open('Extras.luau','w'); f.write('--!strict\n-- What the storm left on the maps: crashed meteors, wrecks, tank traps, broken walls, sandbags, rubble. All of it is cover.\n-- Made by tools/maps/v8/place.py (open flat ground, never in a passage, away from starts and hiding places).\n-- kind, x, y, z, turn, size. MeteorA ... = own models (server/MapModelData), Wreck..., Sandbags, Rubble = free store models in ServerStorage.MapProps\nreturn {\n')
for k,E in OUT.items(): f.write('\t["%s"] = {\n'%k+''.join('\t\t{ "%s", %s, %s, %s, %s, %s },\n'%e for e in E)+'\t},\n')
f.write('} :: { [string]: { { any } } }\n'); f.close()
