"""python3 look.py name "ex,ey,ez,tx,ty,tz" ... : like eyes.py, any number of views, also height above the ground: eye y 'g4.5' = ground + 4.5. top = view from above"""
import sys, os; sys.path.insert(0,'/root/mp'); import chk, maps2 as MM, view, cv2, numpy as np
m=chk.ready(MM.rail_yard); S=view.scene(m); sk=view.SKY[m.name]; O='/root/v6/rail_yard/out/'; I=[]; n=0
print('triangles in all',len(S[0]))
for i,a in enumerate(sys.argv[2:]):
    if a=='top': e,t,f=(0,470,14),(0,0,2),58
    else:
        v=a.split(','); y=float(v[1][1:])+max(0,float(np.nan_to_num(m.G.at(float(v[0]),float(v[2]))))) if v[1][0]=='g' else float(v[1]); e,t,f=(float(v[0]),y,float(v[2])),tuple(map(float,v[3:6])),float(v[6]) if len(v)>6 else 70
    p=f'/tmp/_rl{os.getpid()}.png'; view.pic(S,e,t,f,960,560,p,sky=sk[0],hor=sk[1],light=sk[2],R=330); im=cv2.imread(p); cv2.putText(im,str(i)+' '+a,(6,20),0,.5,(255,255,255),1); I.append(im)
if len(I)%2 and len(I)>1: I.append(I[0]*0)
cv2.imwrite(O+sys.argv[1]+'.png',np.vstack([np.hstack(I[i:i+2]) for i in range(0,len(I),2)]) if len(I)>1 else I[0])
