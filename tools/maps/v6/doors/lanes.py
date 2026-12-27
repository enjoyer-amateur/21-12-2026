"""narrow places on the three routes and in front of open containers"""
from doors import *
MS,SOL=pickle.load(open(sys.argv[1],'rb')); keys=[F.__name__ for F in MM.MAPS]; [chk.ready(F) for F in MM.MAPS] if sys.argv[1].startswith('/root/snap') else 0
for key,m in zip(keys,MS):
    g,V=voxels(m,SOL); p=V.ctypes.data_as(C.c_void_p); N=core.Nav(m); print('##',key)
    b=lambda x,y,z:L.bodyat(C.byref(g),p,C.c_float(x),C.c_float(y),C.c_float(z),1)
    for n,pts in m.routes:
        t,P=N.path([m.blue]+pts+[m.red])
        if t is None: print(n,'none',P); continue
        out=[]
        for q in P[::2]:
            x,z,y=q[:3]; best=0; w=99; wh=None
            for a in range(12):
                ux,uz=math.cos(a*math.pi/12),math.sin(a*math.pi/12); s=0; o=[]
                for sg in(1,-1):
                    k=0
                    while k<9 and not b(x+ux*k*sg,y,z+uz*k*sg): k+=.35
                    s+=k; o.append(b(x+ux*k*sg,y,z+uz*k*sg))
                if s<w: w=s; wh=o
            if w<5 and wh and max(wh)>1: out.append((round(w,1),round(x),round(z),round(y),[m.X[i-2].get('m','tree')+f"@{m.X[i-2]['x']:.0f},{m.X[i-2]['z']:.0f}" for i in wh if i>1]))
        k=[]; [k.append(o) for o in out if not any(abs(o[1]-e[1])+abs(o[2]-e[2])<9 for e in k)]; print(' ',n,round(t),k)
    for q in m.X:
        if q['s']=='mod' and q['m'].startswith(('OpenBox','Truck')):
            a=math.radians(q['r']); e=1 if q['m'][0]=='O' else -1; bad=collections.Counter(); 
            for d in np.arange(18 if e>0 else 14.5,23,.5):
                for s in np.arange(-3,3.1,.5):
                    x=q['x']+(d*e)*math.cos(a)+s*math.sin(a); z=q['z']-(d*e)*math.sin(a)+s*math.cos(a); r=b(x,q['y']+.4,z)
                    if r: bad[r]+=1
            if sum(bad.values())>20: print('  end blocked',q['m'],round(q['x']),round(q['z']),round(q['r']),[(m.X[i-2].get('m','tree') if i>1 else 'wall',c) for i,c in bad.items()])
