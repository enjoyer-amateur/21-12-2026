import sys,time
from pv import *
import wear
NOFUR=('Pilgrim','Judge','Regent','Reaper')
def dressed(n,noir):
    b=wear.OUT[n](); D=finish(b); own={k[0] for k in D}
    for (s,z),v in noir.items():
        if s in own and s in('ArmU','ArmL'): continue
        if s=='Neck' and n in NOFUR: continue
        if (s,z) not in D: D[(s,z)]=v
        else: a=D[(s,z)]; D[(s,z)]=(np.concatenate([a[0],v[0]]),np.concatenate([a[1],v[1]]),np.concatenate([a[2],v[2]+len(a[0])]),np.concatenate([a[3],v[3]]))
    return b,D
if __name__=='__main__':
    noir=finish(wear.Noir())
    for n in(sys.argv[1:] or [k for k in wear.OUT if k!='Noir']):
        t=time.time(); b,D=dressed(n,noir); own=tris(finish(b,rays=1)); print(n,sum(own.values()),{k[0]+k[1]:v for k,v in own.items()},round(time.time()-t,1)); hoody=any(k[0]=='Hood' for k in D); sheet(D,f'/root/ar/o_{n}.png',(0,38,180),W=460,H=600,hair=None if hoody else True,to=(0,3.05,0),fov=25)
