"""Everything solid. run(): SOL of solids.py + boxes for what was still open (residual.py) + firs, bushes and cabins by hand."""
import residual as R, solids as SO, numpy as np, re, math
from ml import Rx
cyl=lambda y0,y1,r:(2,np.array([0,(y0+y1)/2,0.]),np.eye(3),np.array([2*r,y1-y0,2*r],float)); box=lambda x,y,z,w,h,d,T=np.eye(3):(1,np.array([x,y+h/2,z],float),T,np.array([w,h,d],float))
FIR=[cyl(1.6,6,4.6),cyl(6,11,3.8),cyl(11,17,2.6),cyl(17,24,1.2)]
def cabin(n):
    w,d,h=map(int,re.match(r'Cabin(\d+)x(\d+)x(\d+)',n).groups()); g=d*.36; o=[]
    for a in(-1,1):
        for b in(-1,1): x,z=a*(w/2-.7),b*(d/2-.7); o+=[box(x+a*.35,0,z,4,h,1.25),box(x,0,z+b*.35,1.25,h,4),box(a*(w/2-.4),0,b*(d/2-.4),4,1.1,4)]
    run,ri=d/2+2.3,g+.9; an=math.atan2(ri,run); L=math.hypot(run,ri); top=h+.5+g+.45
    for s in(-1,1): T=Rx(s*math.degrees(an)); c=np.array([0,top-ri/2+.35,s*run/2]); o.append((1,c,T,np.array([w+3.8,1.9,L+.3])))
    o.append(box(w*.28,h,-d*.18,3.6,g+4.6,3.6)); return o
def run(ms,SOL,verbose=True):
    S={k:list(v) for k,v in SOL.items()}; names={q['m'] for m in ms for q in m.X if q['s']=='mod'}
    for n in names:
        if n.startswith('Cabin'): S[n]=S.get(n,[])+cabin(n)
    S['SnowFir']=FIR; S['DryBush']=[cyl(0,4.4,1.7)]; S['SnowBush']=[cyl(0,4.2,2.8)]; S['SnowBank']=[box(0,0,0,17.2,4.2,5)]
    import v6
    for n,b in v6.SOLID.items():
        if n in names: S[n]=list(b)
    A=R.run(ms,S,verbose)
    for n,b in A.items(): S[n]=S.get(n,[])+b
    return S
if __name__=='__main__':
    import pickle,chk,maps2 as MM; ms=[chk.ready(F) for F in MM.MAPS]; SOL=SO.run(ms,False); S=run(ms,SOL); pickle.dump((ms,S),open('cov.pkl','wb')); W=dict(S); [SO.walk(m,W) for m in ms]; print('per map',[(m.name,sum(len(S.get(q['m'],())) for q in m.X if q['s']=='mod')) for m in ms])
