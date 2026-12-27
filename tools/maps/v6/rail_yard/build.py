"""python3 build.py [names or m_file ...]: makes models.pkl + hull.pkl. sheet.py shows them."""
import sys, os, pickle, time, importlib; D='/root/v6/rail_yard/'; sys.path.insert(0,D); from kr import *
FILES=('m_old','m_track','m_house','m_train','m_yard'); f,g=D+'models.pkl',D+'hull.pkl'
O=pickle.load(open(f,'rb')) if os.path.exists(f) else {}; P=pickle.load(open(g,'rb')) if os.path.exists(g) else {}
want=sys.argv[1:]; ALL={}
for q in FILES:
    if os.path.exists(D+q+'.py'): m=importlib.import_module(q); ALL.update({k:(v,q) for k,v in m.MODELS.items()})
MESH={'TurnPit','Derailed'} # collide with their exact shape; all others: only the hull parts are solid ('Soft' = no automatic boxes)
KEEP={'Coach':'PG','CoachOld':'PG','YardEngine':'PG','MainEngine':'PG','TankMilk':'P','TankOil':'P','TankGas':'P','OpenWagon':'P','Derailed':'PK','DwarfSignal':'G','SignalMast':'G','MailDock':'BGY','WorkCamp':'G','RelayHut':'BH','GreenHouse':'VO','GardenShed':'WT','Kiosk':'WH','CoalBunker':'WK','YardGate':'B','YardWall':'B','YardWall2':'B','Hedge':'O','VegBed':'E','BeanBed':'E','FlowerBed':'E','BundWall':'B','ArchWing':'U','StreetArch':'UA','TurnPit':'CW','Tank22x20':'P','Tank16x16':'P','Portal':'G','HouseCottageM':'P','HouseVillaM':'P','HouseRowM':'P','HouseWorksM':'B'}
BIG={'EngineShed','Workshop','TicketHall','SignalBox','Footbridge2','Canopy','Platform','Underpass'}
def merge(n,o):
    """fewer mesh pieces: small things become one piece with their own colours"""
    n=n.replace('Mesh','').replace('Soft',''); 
    if n in BIG: return o
    keep=KEEP.get(n,'K' if n.startswith('Track') else ''); d={}; one=keep[0] if n.startswith('YardWall') else 'R'
    for z,v in o.items(): d.setdefault(z if z[0] in keep else one,[]).append(v)
    out={}
    for z,l in d.items():
        k=0; F=[]
        for v in l: F.append(v[2]+k); k+=len(v[0])
        out[z]=(np.concatenate([v[0] for v in l]),np.concatenate([v[1] for v in l]),np.concatenate(F),np.concatenate([v[3] for v in l]))
    return out
SEEN=pickle.load(open(D+'seen.pkl','rb')) if os.path.exists(D+'seen.pkl') else {}
def twosided(n,o):
    """triangles whose back was seen from the map (seen.py) get a second side"""
    if n not in SEEN: return o
    out={}
    for z,(V,N,F,C) in o.items():
        q=np.round(V[F].mean(1)*10).astype(int); f=np.array([i for i,k in enumerate(map(tuple,q)) if (z,k) in SEEN[n] or ('',k) in SEEN[n]],int)
        if len(f): u,r=np.unique(F[f],return_inverse=True); out[z]=(np.concatenate([V,V[u]]),np.concatenate([N,-N[u]]),np.concatenate([F,r.reshape(-1,3)[:,::-1]+len(V)]),np.concatenate([C,C[u]*.92]))
        else: out[z]=(V,N,F,C)
    return out
NAME=lambda k:k if k.startswith(('House','Track')) else ('Mesh' if k in MESH else 'Soft')+k
OK={NAME(k) for k in ALL}|{'SoftX'+k for k in ALL}
for k in list(O):
    if k not in OK: O.pop(k)
P['_name']={k:NAME(k) for k in ALL}
for k,(v,q) in ALL.items():
    if want and k not in want and q not in want: continue
    t=time.time(); m=v(); r=getattr(m,'done_',None); nm=NAME(k); O[nm]=merge(k,twosided(k,m.bake() if hasattr(m,'bake') else m.done())); P[k]=getattr(m,'P',[]); n=sum(len(z[2]) for z in O[nm].values()); O.pop('SoftX'+k,None)
    if getattr(m,'soft',None) is not None: O['SoftX'+k]=merge(k,twosided('Soft'+k,m.soft.bake(floor=None)))
    k=nm
    print(k,n,sorted(O[k]),'hull',len(m.P),round(time.time()-t,1),flush=True)
P['_soft']={k for k in ALL if 'SoftX'+k in O}
pickle.dump(O,open(f+'.t','wb')); os.replace(f+'.t',f); pickle.dump(P,open(g+'.t','wb')); os.replace(g+'.t',g)
