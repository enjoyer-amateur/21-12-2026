"""foot and head of every stair and ladder: free?"""
from doors import *
MS,SOL=pickle.load(open(sys.argv[1],'rb')); keys=[F.__name__ for F in MM.MAPS]; [chk.ready(F) for F in MM.MAPS]
for key,m in zip(keys,MS):
    g,V=voxels(m,SOL); p=V.ctypes.data_as(C.c_void_p); print('##',key)
    b=lambda x,y,z:L.bodyat(C.byref(g),p,C.c_float(x),C.c_float(y),C.c_float(z),1)
    E=[]
    for q in m.X:
        k=re.match(r'Stair([\d.]+)x([\d.]+)x([\d.]+)',q.get('m','') if q['s']=='mod' else '')
        if k: w,d,h=map(float,k.groups()); E+=[(q['m']+' foot',q,q['y'],d/2,1,w),(q['m']+' head',q,q['y']+h,-d/2,-1,w)]
        if q['s']=='ladder': E+=[('ladder foot',q,q['y'],.6,1,3),('ladder head',q,q['y']+q['h'],-.8,-1,3)]
    for n,q,y,z0,sg,w in E:
        a=math.radians(q['r']); by=collections.Counter(); free=0; cols=np.arange(-w/2+.6,w/2-.5,.4)
        for s in cols:
            o=0
            for e in np.arange(.6,5,.4):
                l=z0+sg*e; x=q['x']+s*math.cos(a)+l*math.sin(a); z=q['z']-s*math.sin(a)+l*math.cos(a); r=b(x,y+.3,z)
                if r: by[r]+=1; o=1
            free+=not o
        if free<len(cols)*.6 and any(i>1 for i in by): print('  ',n,round(q['x']),round(q['z']),round(q['r']),f'free {free}/{len(cols)}',[(m.X[i-2].get('m','tree')+f"@{m.X[i-2]['x']:.0f},{m.X[i-2]['z']:.0f}" if i>1 else 'wall',c) for i,c in by.most_common(4)])
