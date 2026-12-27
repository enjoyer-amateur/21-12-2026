"""python3 sheet.py out name[:turn[:colour[:dist]]] ... : pictures of single models with a 5.2 high figure"""
import sys, pickle; sys.path.insert(0,'/root/mp'); from see import *; import natural
D='/root/v6/rail_yard/'; O=pickle.load(open(D+'models.pkl','rb')); natural.NEW.update(O); I=[]
fig=M(ao=False); fig.box(0,0,0,2,4,1.2,'#e8a33a',.2); fig.box(0,4,0,1.2,1.2,1.2,'#f2d3ae',.3); F=fig.done()
from props2 import REG
for a in sys.argv[2:]:
    q=a.split(':'); n=q[0]; r=float(q[1]) if len(q)>1 and q[1] else 30; c=q[2] if len(q)>2 and q[2] else '#ffffff'; k=float(q[3]) if len(q)>3 else 1
    g=geo(n,c,REG); T=place(g,0,0,0,r)[0]; lo,hi=T.min((0,1)),T.max((0,1)); s=np.linalg.norm(hi-lo); m=(lo+hi)/2; S=[ground(400,'#8a7a62'),place(g,0,0,0,r)]
    for z,(V,N_,f,C) in F.items(): S.append((V[f]+[hi[0]*.55+1,0,hi[2]+2],N_[f].mean(1),C[f].mean(1)))
    pic(cat(S),(m[0]+s*.12*k,max(m[1]+s*.22*k,5),m[2]+s*.98*k),(m[0],m[1],m[2]),52,800,450,'/tmp/_ry.png',sky='#8ea2b4',hor='#d8dcda',light=(.4,.7,.5),R=max(s,30)); im=cv2.imread('/tmp/_ry.png'); cv2.putText(im,f'{n} {len(g[0])}t',(8,22),0,.6,(0,0,0),3); cv2.putText(im,f'{n} {len(g[0])}t',(8,22),0,.6,(255,255,255),1); I.append(im)
if len(I)%2: I.append(I[0]*0)
cv2.imwrite(D+'out/'+sys.argv[1]+'.png',np.vstack([np.hstack(I[i:i+2]) for i in range(0,len(I),2)]))
