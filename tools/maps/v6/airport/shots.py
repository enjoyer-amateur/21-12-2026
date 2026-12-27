"""python3 shots.py <map> <prefix> : reads views 'name ex ey ez tx ty tz [fov]' from stdin; caches the scene; writes pics + contact sheet"""
import sys,os,pickle; sys.path.insert(0,'/root/mp'); os.chdir('/root/mp')
import numpy as np, cv2
from view import *
n,pre=sys.argv[1:3]; out=f'/root/v6/{n}/pics/'; c=f'/tmp/v6scene_{n}.npz'
F=[f for f in MM.MAPS if f.__name__==n][0]
if not os.path.exists(c):
    m=chk.ready(F); S=scene(m); np.savez(c,a=S[0],b=S[1],c=S[2]); print('tris',len(S[0]))
z=np.load(c); S=(z['a'],z['b'],z['c']); nm={'airport':'Airport','rocket_base':'Rocket Base'}[n]; sk=SKY[nm]; I=[]
for l in sys.stdin:
    w=l.split()
    if len(w)<7: continue
    v=list(map(float,w[1:])); f=out+pre+'_'+w[0]+'.png'
    pic(S,v[:3],v[3:6],v[6] if len(v)>6 else 75,900,480,f,sky=sk[0],hor=sk[1],light=sk[2],R=330)
    i=cv2.imread(f); cv2.putText(i,w[0]+' '+' '.join(w[1:7]),(8,22),0,.6,(0,0,255),2); I.append(i)
for k in range(0,len(I),4):
    q=I[k:k+4]; q+=[np.zeros_like(I[0])]*(4-len(q)); cv2.imwrite(f'{out}S_{pre}{k//4}.png',np.vstack([np.hstack(q[:2]),np.hstack(q[2:])]))
