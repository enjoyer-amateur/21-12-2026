"""Keeps doors, stairs and lanes free. Every line: model, where it is (x, z), then where it goes: (dx, dz, turn) or None = away.
Found with tools/maps/v6/doors/doors.py. The model takes its collision, its hiding place and its lamp with it."""
import math, numpy as np
MOVE={
'Oil Rig':[('Bunk4x6.4x9',-80,78,None),('Kitchen12x3.4x2.6',-80,59,(-4.5,0,0)),('Crates',12,55,(18,22,0)),('GoodReels',87,75,(4,9,0))],
'Hydro Dam':[('SoftHyManifold',44,18,None),('SoftHyManifold',84,18,None),('SoftHyBench',-212,21,None),('SoftHyBench',-196,21,None),('SoftHyRakeGantry',-21,-66,(2.5,0,0)),('SoftHyLogPile',-92,104,(0,17,0)),('HideVent',-84,24,(0,-1.6,0)),('NookPower',-46,64,(-7,0,0)),('SoftHyGenerator2',-36,48,(-6.5,0,0)),('NookPower',6,-65,(-3,-1.8,90)),('HideTarp',23,-66,(0,-4.4,0)),('MeshBoulderA',-33,101,(-7,-4,0)),('Desk10x4.6x3',214,-28,(-12.5,-10,90))],
'Airport':[('Bench14x3x3',-54,-134,(0,-24.5,0)),('Bench14x3x3',8,-134,(-88,-24.5,0)),('Bench14x3x3',8,-150,None),('Vending6.4x7.4x3',22,-160,(-38,0,0)),('HideBarrels',-96,138,(6,-2.5,0)),('Rack5x10x20',145,-128,(0,-22,0))],
'Rocket Base':[('GoodReels',-200,46,(-8,-4,0)),('MeshBoulder',134,-136,None),('MeshBoulder',186,-90,None)],
'Rail Yard':[('SoftCoalBunker',-184,55,(6,0,0)),('SoftHedge',53,140,None),('HideCrate',-212,-43,(-4,0,0)),('SoftLuggageCart',102,-126,(4,0,0))],
'Cargo Ship':[('SoftCsPanels',190,24,(5,0,0)),('SoftCsPanels',4,-18,None),('SoftCsPanels',-8,20,None),('ContainerRusty',134,14,(-5,0,0)),('ContainerWorn',135,-13,(-6,0,0)),('SoftCsLashBox',128,-24,None),('Crates',146,-42,(-30,-2,0)),('SoftCsVent',-140,46,None)],
'Frost Valley':[('SoftFvFence8',41,-100,None),('SoftFvPew',48,-94,None)],
}
def run(m):
    if m.name not in MOVE: return
    import solids as SO
    B=[]
    for i,q in enumerate(m.X):
        if q['s']!='mod': continue
        T=SO.geo(q['m'])[1]*[q['sx'],q['sy'],q['sz']]@SO.Ry(q['r']).T+[q['x'],q['y'],q['z']]; lo,hi=T.min((0,1))-.4,T.max((0,1))+.4; B.append((i,lo,hi,np.prod(hi-lo)))
    lo=np.array([b[1] for b in B]); hi=np.array([b[2] for b in B]); vol=np.array([b[3] for b in B]); ids=[b[0] for b in B]; own={}
    for k,q in enumerate(m.P):
        if not(q.get('hull') or q['c']=='clear'): continue
        c=np.array([q['x'],q['y']+q['h']/2,q['z']]); f=np.flatnonzero(((c>lo)&(c<hi)).all(1))
        if len(f): own.setdefault(ids[f[np.argmin(vol[f])]],[]).append(k)
    goneX=set(); goneP=set(); at=lambda x,z:(float(np.nan_to_num(m.G.at(x,z))) if m.G is not None else 0.)
    for n,x,z,to in MOVE[m.name]:
        c=[(math.hypot(q['x']-x,q['z']-z),i) for i,q in enumerate(m.X) if q['s']=='mod' and q['m']==n]; d,i=min(c); assert d<2.5,(m.name,n,x,z,d); q=m.X[i]; P=own.get(i,[])
        if to is None: goneX.add(i); goneP|=set(P); continue
        dx,dz,r=to; a=math.radians(r); ox,oz=q['x'],q['z']; b=[b for b in B if b[0]==i][0]
        dy=0 if m.G is None or abs(at(ox,oz)-q['y'])>1.6 else at(ox+dx,oz+dz)-at(ox,oz)
        def go(o):
            u,v=o['x']-ox,o['z']-oz; o['x'],o['z']=ox+dx+u*math.cos(a)+v*math.sin(a),oz+dz-u*math.sin(a)+v*math.cos(a); o['r']=o.get('r',0)+r; o['y']+=dy
        H=[h for h in m.hides if b[1][0]-1<h['x']<b[2][0]+1 and b[1][2]-1<h['z']<b[2][2]+1 and b[1][1]-2<h['y']<b[2][1]]
        if n.startswith(('Hide','Nook')) and not H: print('no hide at',n,x,z)
        for k in P: go(m.P[k])
        if n.startswith(('Hide','Nook','Bunk')): [go(h) for h in H]
        go(q)
    m.X=[q for i,q in enumerate(m.X) if i not in goneX]; m.P=[q for i,q in enumerate(m.P) if i not in goneP]
