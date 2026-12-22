"""Objects that are closer than gap to each other but are not a floor/wall/stair touching on purpose."""
from overlap import *
from scipy.spatial import cKDTree
BIG=('Ladder','Deck','Hall','Stair','Walk','Hold','Hatch','Track','part:','Helideck','Plank','Footbridge','Post','Cabin','StoneBridge','Hill','Station','Portal','GateHouse','SignalBase','Pylon')
def near(m,gap=1.6):
    O=[o for o in objs(m)]; out=[]
    T=[cKDTree(o['p']) for o in O]
    for i,a in enumerate(O):
        for j in range(i+1,len(O)):
            b=O[j]
            A,B=a['n'].startswith(BIG),b['n'].startswith(BIG)
            if A and B: continue
            if (a['lo']>b['hi']+gap).any() or (b['lo']>a['hi']+gap).any(): continue
            if min(a['hi'][1],b['hi'][1])-max(a['lo'][1],b['lo'][1])<.6: 
                continue
            d,_=T[i].query(b['p'],distance_upper_bound=gap+1); k=d.min()
            if k<gap: 
                if (A or B) and k>.0 and (a['n'].startswith(('Good','Nook','Rack','Bench','Desk','Work','Vend','Switch','Counter','Kitchen','Bunk','Hide','Fire','Table')) or b['n'].startswith(('Good','Nook','Rack','Bench','Desk','Work','Vend','Switch','Counter','Kitchen','Bunk','Hide','Fire','Table'))): continue
                P=b['p'][d.argmin()]; out.append((round(float(k),2),a,b,P.round(0)))
    return sorted(out,key=lambda o:o[0])
if __name__=='__main__':
    for F in MM.MAPS:
        if len(sys.argv)>1 and F.__name__ not in sys.argv[1:]: continue
        m=chk.ready(F); print('##',m.name)
        for k,a,b,c in near(m): print(k,a['n'],tuple(int(a['q'][v]) for v in 'xzy'),'|',b['n'],tuple(int(b['q'][v]) for v in 'xzy'),c.astype(int).tolist())
