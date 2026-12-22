import sys; sys.path.insert(0,'/root/mp')
from see import *; import chk, maps2 as MM, props2 as P2, core, pal, back, pickle, os, time
YEL_='#f2b632'
SKY={'Oil Rig':('#5f8fc4','#f4c79a',(.55,.45,.5)),'Hydro Dam':('#6fb0e8','#dcecf4',(.5,.8,.4)),'Airport':('#7fa6d6','#f2dcc0',(-.6,.5,.45)),'Rocket Base':('#5fa0dc','#f3dcb8',(.5,.7,.5)),'Rail Yard':('#8ea2b4','#d8dcda',(.4,.7,.5)),'Cargo Ship':('#4f8fd0','#cfe4f2',(.5,.8,-.4)),'Frost Valley':('#7fb2e6','#e6f0fa',(-.5,.6,.5))}
def scene(m):
    L=[tuple(np.asarray(a,float) for a in core.mesh([q for q in m.P if not q.get('hull') and q['c']!='clear'],pal.pal))]; L=[(L[0][0],L[0][1],L[0][2])]
    for q in m.X:
        if q['s']=='mod': L.append(place(geo(q['m'],pal.BASE.get(q['c'],q['c']) if q['c']!='white' else '#ffffff',P2.REG),q['x'],q['y'],q['z'],q['r'],(q['sx'],q['sy'],q['sz'])))
        elif q['s']=='ladder':
            t=M(ao=False); h=q['h']; [t.box(a*.85,0,b*.85,.3,h,.3,YEL_) for a in(-1,1) for b in(-1,1)]; [t.box(0,i*1.0+.4,b*.85,1.7,.22,.22,YEL_) for i in range(int(h)) for b in(-1,1)]; [t.box(a*.85,i*1.0+.4,0,.22,.22,1.7,YEL_) for i in range(int(h)) for a in(-1,1)]
            o=t.done()['R']; L.append(place((o[0][o[2]],o[1][o[2]].mean(1),o[3][o[2]].mean(1)),q['x'],q['y'],q['z'],q['r']))
        elif q['s']=='tree':
            t=M(ao=False); h=q['h']
            if q['k']=='Fir': t.cyl(0,0,0,h*.03,h*.3,'#6b4a33',8); [t.lathe([(h*w,h*y),(0,h*(y+.36))],c,10) for w,y,c in((.24,.16,'#3f7a55'),(.19,.36,'#478760'),(.13,.58,'#52966b'))]
            elif q['k']=='Broad': t.cyl(0,0,0,h*.03,h*.5,'#6b4a33',8); t.rock(0,h*.35,0,h*.6,h*.62,h*.6,'#5f9a4c',3,2,.2,.6)
            else: t.rock(0,0,0,h,h*.75,h,'#5f9a4c',5,1)
            o=t.done()['R']; g=(o[0][o[2]],o[1][o[2]].mean(1),o[3][o[2]].mean(1)); L.append(place(g,q['x'],q['y'],q['z'],q['r']))
    for x,z,w,d,t,dep in getattr(m,'water',[]): L.append(((lambda a:a)(np.array([[[x-w/2,t,z-d/2],[x+w/2,t,z-d/2],[x+w/2,t,z+d/2]],[[x-w/2,t,z-d/2],[x+w/2,t,z+d/2],[x-w/2,t,z+d/2]]],float)),np.array([[0,1.,0]]*2),np.repeat(H('#2f7f9e' if m.name!='Cargo Ship' else '#2470a0')[None],2,0)))
    if m.name in back.BACK:
        o=back.BACK[m.name]().done(); [L.append((v[0][v[2]],(lambda n:n/np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9))(v[1][v[2]].mean(1)),v[3][v[2]].mean(1))) for v in o.values()]
    return cat(L)
def frames(name): 
    F=[f for f in MM.MAPS if f.__name__==name][0]; m=chk.ready(F); S=scene(m); print(m.name,len(S[0])); sk=SKY[m.name]; e,t,f=m.hero; k=dict(sky=sk[0],hor=sk[1],light=sk[2],R=330)
    pic(S,e,t,f,1500,820,f'v_{name}0.png',**k)
    for i,(_,e,t,f) in enumerate(m.views[:2]): pic(S,e,t,f,1200,660,f'v_{name}{i+1}.png',**k)
if __name__=='__main__':
    for n in sys.argv[1:]: frames(n)
