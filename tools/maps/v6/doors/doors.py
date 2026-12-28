"""Finds every doorway / narrow passage of a map (from the walls alone) and says which loose things stand in it.
python3 doors.py [map ...] -> list; doors.pkl"""
import sys; sys.path[:0]=['/root/mp']
import re, math, numpy as np, ctypes as C, pickle, collections, os
import chk, maps2 as MM, solids as SO, cover, core
L=C.CDLL('/root/v6/doors/v.so')
class G(C.Structure): _fields_=[(a,C.c_int) for a in('nx','ny','nz')]+[(a,C.c_float) for a in('x0','y0','z0','s')]
PR=re.compile(r'^(In[A-Z]|MeshHy(Rock|Stones)|MeshRb(Rock|Stones|Crag|Spire)|Mesh(Fv|Hy)Cliff|Bunk|Chiller|Container|Crates|Generator|Good|Heli$|Hide|Kitchen|Lamp|Nook|OpenBox|Rack|Desk|Counter|Table|Bench|Vending|Switchgear|Work|Barrier|Pump|Vessel|Truck|Fueler|StairTruck|AirStair|BagTrain|SpareEngine|Cactus|MeshBoulder|MeshStones|MeshFvRock[ABC]|MeshFvStones|MeshRock|Rock1|tree|Pipes|Windsock|'
 r'Soft(Ri(Cooler|FireMon|FuelSkid|Manifold|Module|Rafts|Separator|Shaker|Sling|Tote|DrillPipes|Basket|HeatShield|Davit|WindSock)|Hy(Bench|Boat|Breaker|Camp|Canoe|Coach|CraneTruck|Drum|Generator2|Infoboard|LogPile|Manifold|Picnic|Runner|StopLogs|Telescope|Tent|Transformer2|PipeSeg|RakeGantry|GatePart|FireWall)|'
 r'Belt|Bus|Car|Cone|Chocks|FireEngine|Gpu|Mower|Pickup|Pumps|Shelter|StopSign|TaxiSign|Tug|Uld|Van|EdgeLight|Mast44|CampSet|Console4|FairingTrailer|FireDrum|ValveSkid|Vaporiser|CryoTank|Basket|Agave|Dry|Grass|Sage|EquipHut|'
 r'BikeRack|CableSpool|CoalBunker|Flat|Flower|Forklift|HandCar|Kiosk|LuggageCart|OpenWagon|ParcelCage|PointLever|RailStack|SleeperStack|StationBench|SignalMast|DwarfSignal|WorkCamp|PostBox|Picket|Hedge|ReachStacker|OilPump|Coach|TankGas|TankMilk|TankOil|YardEngine|MainEngine|BufferStop|WaterCrane|XBean|XFlower|XVeg|XTicket|XWorkshop|XEngineShed|XSignal|LoadGauge|'
 r'Cs(Bollard|LashBox|HoseBox|Locker|Tipped|Vent|Yacht|Windlass|Shield|Panels|Lifeboat)|Fv(BoardStack|Boat|Bush|CargoSled|DeadTree|FallenTree|Fir|FirePit|Hearth|IceHole|Lantern|LogDeck|OreCart|Pew|SawLine|SeatLog|SignPost|SnowCat|Snowman|Stove|Table8|Tent|Well|WoodStack|Fence8|Altar|FishHut|LiftMast)))')
def things(m,SOL):
    """[(shape, owner)] owner = index in m.X or -1 (wall)"""
    W=[]
    for i,q in enumerate(m.X):
        if q['s']!='mod': continue
        T=SO.geo(q['m'])[1]*[q['sx'],q['sy'],q['sz']]@SO.Ry(q['r']).T+[q['x'],q['y'],q['z']]; lo,hi=T.min((0,1)),T.max((0,1)); W.append((i,q['m'],lo,hi,np.prod(hi-lo)))
    lo=np.array([w[2] for w in W])-.4; hi=np.array([w[3] for w in W])+.4; vol=np.array([w[4] for w in W]); prop=np.array([bool(PR.match(w[1])) for w in W]); out=[]
    for q in m.P:
        if q.get('deco') or q.get('soft') or q['c'] in('water','riverw') or q.get('nav'): continue
        k,c,R,s=SO.obb(q); ow=-1
        if q.get('hull') or q['c']=='clear':
            f=((c>lo)&(c<hi)).all(1)
            if f.any():
                j=np.flatnonzero(f); j=j[np.argmin(vol[j])]; ow=W[j][0] if prop[j] else -1
        elif s.max()<13 and s[1]>1.2 and q['s']!='ramp' and 0: ow=-2
        out.append((k,c,R,s,ow))
    for i,q in enumerate(m.X):
        if q['s']=='mod':
            sc=np.array([q['sx'],q['sy'],q['sz']]); Rq=SO.Ry(q['r']); ow=i if PR.match(q['m']) else -1
            for k,a,R,s in SOL.get(q['m'],()): out.append((k,(a*sc)@Rq.T+[q['x'],q['y'],q['z']],Rq@R,s*(abs(R.T)@sc),ow))
        elif q['s']=='tree' and q['k']!='Tuft' and not q['k'].startswith('Hide') and 'Bush' not in q['k'] and 'Grass' not in q['k'] and 'Flower' not in q['k']: out.append((2,np.array([q['x'],q['y']+4,q['z']]),np.eye(3),np.array([1.8,8.,1.8]),i))
    return out,prop
def voxels(m,SOL,T=None):
    T=T or things(m,SOL)[0]; g=G(int(m.size[0]*2+20),220,int(m.size[1]*2+20),-m.size[0]/2-5,-35,-m.size[1]/2-5,.5); V=np.zeros((g.nx,g.nz,g.ny),np.int16)
    if m.G is not None:
        X=g.x0+(np.arange(g.nx)+.5)*.5; Z=g.z0+(np.arange(g.nz)+.5)*.5; XX,ZZ=np.meshgrid(X,Z,indexing='ij'); h=np.nan_to_num(m.G.at(XX,ZZ),nan=-99); j=np.clip(np.round((h-g.y0)/.5),0,g.ny).astype(int); V[np.arange(g.ny)[None,None]<j[...,None]]=1
    f=lambda a:np.ascontiguousarray(a,np.float32).ctypes.data_as(C.c_void_p); p=V.ctypes.data_as(C.c_void_p)
    for k,c,R,s,o in T: L.rast(C.byref(g),p,int(k),f(c),f(R),f(s),1 if o==-1 else o+2)
    for i,q in enumerate(m.X): # exact shapes
        if q['s']=='mod' and (q['m'].startswith('Mesh') or SO.ROCKS(q['m'])):
            t=SO.geo(q['m'])[1]*[q['sx'],q['sy'],q['sz']]@SO.Ry(q['r']).T+[q['x'],q['y'],q['z']]; P=SO.samples(t.astype(float),.45); I=((P-[g.x0,g.y0,g.z0])/.5).astype(int); ok=((I>=0)&(I<[g.nx,g.ny,g.nz])).all(1); I=I[ok]; o=i+2 if PR.match(q['m']) else 1; v=V[I[:,0],I[:,2],I[:,1]]; w=(v==0)|(o==1); V[I[w,0],I[w,2],I[w,1]]=o
    return g,V
def seed(g,V,p,mode):
    i,k=int((p[0]-g.x0)/.5),int((p[1]-g.z0)/.5); c=V[i,k]; s=(c==1) if mode==0 else c>0; j=int((p[2]-g.y0)/.5)+3
    while j>0 and not s[j]: j-=1
    return i,j,k
def flood(g,V,m,mode):
    F=np.zeros((g.nx,g.nz,8),np.int16); S=[seed(g,V,p,mode) for p in(m.blue,m.red)]
    for l in m.L: a=math.radians(l['r']); S+=[seed(g,V,(l['x']-math.sin(a)*3.6,l['z']-math.cos(a)*3.6,l['y']+l['h']),mode)]
    s=np.array(S,np.int32); n=L.flood(C.byref(g),V.ctypes.data_as(C.c_void_p),mode,len(s),s.ctypes.data_as(C.c_void_p),F.ctypes.data_as(C.c_void_p)); return F,n
def find(m,SOL):
    g,V=voxels(m,SOL); p=V.ctypes.data_as(C.c_void_p); F,n=flood(g,V,m,0); F1,n1=flood(g,V,m,1); B=np.zeros((400000,5),np.float32); k=L.doors(C.byref(g),p,F.ctypes.data_as(C.c_void_p),B.ctypes.data_as(C.c_void_p),len(B)); B=B[:k]; B=B[np.argsort(B[:,4])]; D=[]; used=np.zeros(len(B),bool)
    for i in range(len(B)):
        if used[i]: continue
        d=B[:,:3]-B[i,:3]; near=(np.hypot(d[:,0],d[:,2])<max(4,B[i,4]*.6))&(abs(d[:,1])<4); used|=near
        if near.sum()>=3: D.append(B[i])
    out=[]
    for x,y,z,a,w in D:
        t=math.radians(a); u=np.array([math.cos(t),math.sin(t)]); nn=np.array([-u[1],u[0]]); cols=np.arange(-w/2+.35,w/2-.2,.35); by=collections.Counter(); free=[]
        for c in cols:
            bad=0
            for q in np.arange(-5.5,5.6,.4):
                r=L.bodyat(C.byref(g),p,C.c_float(x+u[0]*c+nn[0]*q),C.c_float(y),C.c_float(z+u[1]*c+nn[1]*q),1)
                if r>1: by[r-2]+=1; bad=1
            free.append(not bad)
        best=run=0
        for f in free: run=run+1 if f else 0; best=max(best,run)
        out.append(dict(x=float(x),y=float(y),z=float(z),a=float(a),w=float(w),clear=best*.35/max(len(cols)*.35,.1)*float(w),by=by))
    return out,(g,V,F,F1,n,n1)
if __name__=='__main__':
    MS,SOL=pickle.load(open(os.environ.get('SOLP','/tmp/new.pkl'),'rb')); keys=[F.__name__ for F in MM.MAPS]; R={}
    [chk.ready(F) for F in MM.MAPS]
    for key,m in zip(keys,MS):
        if len(sys.argv)>1 and key not in sys.argv[1:]: continue
        D,(g,V,F,F1,n,n1)=find(m,SOL); bad=[d for d in D if d['clear']<min(d['w']*.75,7)]; R[key]=D
        print(f"## {key} walkable {n} with things {n1} doors {len(D)} blocked {len(bad)}")
        for d in sorted(bad,key=lambda d:d['clear']): print(f"  ({d['x']:.0f},{d['y']:.0f},{d['z']:.0f}) a{d['a']:.0f} w{d['w']:.1f} clear {d['clear']:.1f}:",', '.join(f"{m.X[i].get('m',m.X[i].get('k'))}#{i}@({m.X[i]['x']:.0f},{m.X[i]['z']:.0f})" for i,c in d['by'].most_common(4)))
    pickle.dump(R,open('doors.pkl','wb'))
