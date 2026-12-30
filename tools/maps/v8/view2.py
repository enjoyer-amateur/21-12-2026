import os,sys; os.environ['MAPMODELS']='/root/v8/Models/'; sys.path[:0]=['/root/v7']
from gv import *; import pickle
OUT=pickle.load(open('extras.pkl','rb')); NAME=dict(OilRig='Oil Rig',HydroDam='Hydro Dam',Airport='Airport',RocketBase='Rocket Base',RailYard='Rail Yard',CargoShip='Cargo Ship',FrostValley='Frost Valley')
OWN=dict(MeteorA='MeshMeteorA',MeteorB='MeshMeteorB',TankTrap='MeshTankTrap',RuinWall='MeshRuinWall'); BOX=dict(WreckA=(19,6,7.5,'#7a4a34'),WreckB=(19,6,7.5,'#6b5a52'),Sandbags=(10.6,4.6,2.4,'#9c8c62'),Rubble=(17,3.5,17,'#77706a'))
class X(Scene):
    def finish(s):
        for k,x,y,z,a,sc in OUT[NAME[s.key]]:
            if k in OWN: s.model(OWN[k],x,y,z,a,None,(sc,)*3)
            else: b=BOX[k]; s.part(1,x,y+b[1]*sc/2,z,b[0]*sc,b[1]*sc,b[2]*sc,a,'x',b[3].strip('#'),0)
        super().finish()
I=[];N=[]; J=[];M=[]
for k in sys.argv[1:]:
    S=X(k); w,d=S.size; f=2*math.degrees(math.atan(w/2/900)); im=S.pic((0.01,900,0.02),(0,0,0),f+1,1000,int(1000*d/w)+20,1,fog=0)
    fl=500/math.tan(math.radians((f+1)/2)); h=im.shape[0]
    for e in OUT[NAME[k]]:
        # find by direction: camera right vector
        import core; V=core.look(np.array([0.01,900,0.02]),np.array([0,0,0.])); p=V@(np.array([e[1],e[2],e[3]])-[0.01,900,.02]); x,y=int(500+p[0]*fl/p[2]),int(h/2-p[1]*fl/p[2]); cv2.circle(im,(x,y),13,(1,0,0) if e[0][0]=='M' else (1,1,0) if e[0][0]=='W' else (0,1,1) if e[0][0]=='T' else (1,0,1),2)
    im=cv2.resize(im,(1000,700)); I.append(im); N.append(k)
    for e in [e for e in OUT[NAME[k]] if e[0][:3] in('Met','Tan')][:2]+[e for e in OUT[NAME[k]] if e[0]=='RuinWall'][:1]:
        q_=np.array(e[1:4]); a=.7+len(J); J.append(S.pic(q_+[22*math.cos(a),7,22*math.sin(a)],q_+[0,2,0],72,800,450,1)); M.append(k+' '+e[0])
gv_save=save; save(I,'top.jpg',2,N); save(J,'near.jpg',3,M)
