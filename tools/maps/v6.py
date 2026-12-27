"""Version 6: everything new per map sits in /root/v6/<map>/edit.py and models.pkl (shared: /root/v6/shared). Hooks, all optional:
edit(m)      right after the old layout function: remove / move / add objects (m.P is one flat list of dicts), change m.hides, m.smokes, m.water ...
late(m)      after nature was scattered (natural.more), before the pieces are finished
nature=False in edit.py: natural.more is not used for this map
ground(m)    returns terra.Ground, called last: m.G
SOLID={name:[shapes]}  what you bump into (box(x,y,z,w,h,d,R) / cyl(y0,y1,r,x,z) from here). A model without entry gets boxes automatically, a list [] = automatic boxes only.
Names of new models: 'Mesh...' = collides with its own exact shape (rocks, cliffs, compact things), 'Soft...' = never solid (grass, wires, smoke stains, papers), all others = boxes.
models.pkl: {name: {zone: (V, N, F, C)}}, V points, N normals, F triangles, C colours 0..1 per point, max 20000 triangles per zone. Zone letters give the material in the game:
K rock, S snow, D sand, N grass/needles, O leaves, B brick, T clay tiles, H shingles, W wood, C concrete, A asphalt, X rusty metal, V glass, G glows, M metal, F fabric, L plaster, Q diamond plate, Y corrugated metal, I ice, E earth, U cobblestone, P paint (colour of the piece, smooth), R everything else (smooth plastic).
A digit behind the letter is allowed (K1, K2 ...)."""
import os, sys, pickle, importlib.util, numpy as np, math
ROOT=os.environ.get('V6','/root/v6'); KEY={'Oil Rig':'oil_rig','Hydro Dam':'hydro_dam','Airport':'airport','Rocket Base':'rocket_base','Rail Yard':'rail_yard','Cargo Ship':'cargo_ship','Frost Valley':'frost_valley'}
_M={}; SOLID={}; NAMES=set()
def box(x,y,z,w,h,d,R=np.eye(3)): return (1,np.array([x,y+h/2,z],float),np.asarray(R,float),np.array([w,h,d],float))
def cyl(y0,y1,r,x=0,z=0): return (2,np.array([x,(y0+y1)/2,z],float),np.eye(3),np.array([2*r,y1-y0,2*r],float))
def load(key):
    if key in _M: return _M[key]
    d=f'{ROOT}/{key}'; m=None; import natural, props2 as P2
    if os.path.exists(d+'/models.pkl'):
        new=pickle.load(open(d+'/models.pkl','rb'))
        for n,z in new.items():
            natural.NEW[n]=z; NAMES.add(n); P2.REG[n]=lambda:P2.M().box(0,0,0,1,1,1)
    if os.path.exists(d+'/edit.py'):
        sp=importlib.util.spec_from_file_location('v6_'+key,d+'/edit.py'); m=importlib.util.module_from_spec(sp); sys.modules['v6_'+key]=m; sp.loader.exec_module(m); SOLID.update(getattr(m,'SOLID',{}))
    _M[key]=m; return m
def auto(n): return n in NAMES and not n.startswith(('Mesh','Soft'))
def stand(m,x,z,y,far=3.):
    """height of the ground or of the floor part under a point near y"""
    G=getattr(m,'G',None); best=None
    from core import foot,top
    for p in m.P:
        if p['s'] in('box','cyl','ramp') and not p.get('deco') and not p.get('soft') and p['c'] not in('clear','water','riverw') and bool(foot(p,x,z,0)):
            t=float(top(p,np.array(x,float),np.array(z,float)))
            if t<y+far*.5 and t>y-far and (best is None or t>best): best=t
    if G is not None:
        g=float(G.at(x,z))
        if not math.isnan(g) and abs(g-y)<far and (best is None or g>best): best=g
    return y if best is None else best
