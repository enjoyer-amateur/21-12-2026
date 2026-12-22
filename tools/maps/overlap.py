"""Finds objects that stand inside each other, and objects that hang in the air. An object = one model or one visible part."""
import sys; sys.path.insert(0,'/root/mp')
import numpy as np, collections, chk, maps2 as MM, solids as SO, core, pal
from scipy.spatial import cKDTree
from ml import Ry
SKIPN=('Back','ShipHull','LiftCable')
_S={}
def shp(n):
    if n not in _S:
        L=SO.shapes(n); T=SO.geo(n)[1]; _S[n]=(L,SO.samples(T,.7),T)
    return _S[n]
def objs(m):
    O=[]
    for q in m.X:
        if q['s']!='mod' or q['m'].startswith(SKIPN): continue
        L,P,_=shp(q['m']); sc=np.array([q['sx'],q['sy'],q['sz']]); R=Ry(q['r']); t=np.array([q['x'],q['y'],q['z']])
        W=[(k,(a*sc)@R.T+t,R@r,s*(abs(r.T)@sc if tuple(sc)!=(1,1,1) else 1)) for k,a,r,s in L]
        if q['m'].startswith('Rock') : lo,hi=P.min(0),P.max(0); W=[(5,(lo+hi)/2*sc@R.T+t,R,(hi-lo)*sc*.82)]
        O.append(dict(n=q['m'],p=(P*sc)@R.T+t,s=W,q=q))
    for q in m.X:
        if q['s']=='ladder': b=dict(q,s='box',w=2,d=2,c='ladder'); T=core.mesh([b],lambda c:'#ffffff')[0].astype(float); O.append(dict(n='Ladder',p=SO.samples(T,.5),s=[SO.obb(b)],q=q))
        if q['s']=='tree':
            h=q['h']; k=q['k']; P=[]
            S_=[(2,np.array([q['x'],q['y']+h*.15,q['z']]),np.eye(3),np.array([h*.07,h*.3,h*.07]))] if k!='Bush' else [(4,np.array([q['x'],q['y']+h*.35,q['z']]),np.eye(3),np.array([h*.8]*3))]
            if k=='Broad': S_.append((4,np.array([q['x'],q['y']+h*.66,q['z']]),np.eye(3),np.array([h*.52]*3)))
            if k=='Fir': S_+=[(2,np.array([q['x'],q['y']+h*(y+.1),q['z']]),np.eye(3),np.array([h*w*1.35,h*.2,h*w*1.35])) for w,y in((.24,.17),(.19,.38),(.13,.6))]
            g=np.random.default_rng(0).normal(size=(160,3)); g/=np.linalg.norm(g,axis=1,keepdims=True); P=np.concatenate([g*s_/2*(.98 if k_==4 else .8)+c_ for k_,c_,_,s_ in S_]); O.append(dict(n='Tree'+k,p=P,s=S_,q=q))
    for q in m.P:
        if q.get('hull') or q.get('deco') or q.get('soft') or q.get('nav') or q['c'] in('clear','water','riverw','trunk'): continue
        T=core.mesh([q],pal.pal)[0].astype(float); O.append(dict(n='part:'+q['c'],p=SO.samples(T,.7),s=[SO.obb(q)],q=q))
    for o in O: o['lo'],o['hi']=o['p'].min(0),o['p'].max(0)
    return O
OWN=('part:','Deck','Helideck','Hold','Hatch','Track','Station','Hall','Cabin','StoneBridge','Walk','Footbridge','SignalBase','GateHouse')
def fine(a,b,e):
    A,B=a['n'],b['n']
    if A.startswith('part:') and B.startswith('part:'): return True
    for x,y in((a,b),(b,a)):
        n,k=x['n'],y['n']
        if n.startswith(('Deck','Helideck','Hall','Hold','Hatch','Cabin','StoneBridge','Hill','SignalBase')) and k.startswith('part:'): return True
        if n.startswith(('Stair','Plank','AirStair','StairTruck','Walk','Rock')) and k in('part:apron','part:gravel','part:sand','part:hold','part:deck','part:deck2','part:snow','part:grass','part:grass2','part:stairs','part:grate','part:rock','part:path') and sorted(e)[1]<8 and min(e)<1.8: return True
        if n.startswith('Track') and k.startswith('part:'): return True
        if n.startswith('Walk') and k.startswith('part:'): return True
        if n.startswith('Hatch') : return True
    return False
def ins(P,o,g):
    k,c,R,s=o; L=(P-c)@R; h=s/2-g
    if (h<=0).any(): return np.zeros(len(P),bool)
    if k==1: return (abs(L)<h).all(1)
    if k==2: return (abs(L[:,1])<h[1])&(L[:,0]**2+L[:,2]**2<h[0]**2)
    if k in(4,5): return ((L/h)**2).sum(1)<1
    return (abs(L)<h).all(1)&(L[:,1]<-h[1]+2*h[1]*(.5-L[:,2]/s[2]))
def depth(P,S,g):
    """points of P that are more than g inside one of the shapes"""
    b=np.zeros(len(P),bool)
    for o in S:
        near=np.flatnonzero(((P-o[1])**2).sum(1)<(np.linalg.norm(o[3])/2)**2)
        if len(near): b[near]|=ins(P[near],o,g)
    return b
def pairs(m,g=.3):
    O=objs(m); out=[]
    for i,a in enumerate(O):
        for j in range(i+1,len(O)):
            b=O[j]
            if (a['lo']>b['hi']-g).any() or (b['lo']>a['hi']-g).any(): continue
            x=depth(a['p'],b['s'],g); y=depth(b['p'],a['s'],g); n=x.sum()+y.sum()
            if n<4: continue
            P=np.concatenate([a['p'][x],b['p'][y]]); e=P.max(0)-P.min(0)
            if fine(a,b,e): continue
            out.append((round(float(np.sort(e)[1]),1),int(n),a,b,P.mean(0).round(0),e.round(1)))
    return O,sorted(out,key=lambda o:-o[0]*o[1]**.5)
if __name__=='__main__':
    for F in MM.MAPS:
        if len(sys.argv)>1 and F.__name__ not in sys.argv[1:]: continue
        m=chk.ready(F)
        O,L=pairs(m); print('##',m.name,len(O),'objects',len(L),'pairs')
        for s,n,a,b,c,e in L[:70]: print(f"{n:5d} {a['n']} ({a['q']['x']:.0f},{a['q']['z']:.0f},{a['q']['y']:.0f}) X {b['n']} ({b['q']['x']:.0f},{b['q']['z']:.0f},{b['q']['y']:.0f}) at {c.astype(int).tolist()} size {e.tolist()}")
