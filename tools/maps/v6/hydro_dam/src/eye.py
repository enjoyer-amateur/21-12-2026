"""python3 eye.py <map> <sheet> name:ex,ey,ez:tx,ty,tz[:fov] ... ; eye y as '+4.5' = above the ground there. -f fresh scene"""
import sys, os, pickle; sys.dont_write_bytecode=True; sys.path.insert(0,'/root/mp'); key,name=sys.argv[1:3]; from view import *
O=f'/root/v6/{key}/pics/'; F=[f for f in MM.MAPS if f.__name__==key][0]; c=f'/tmp/scene_{key}.pkl'
if '-f' in sys.argv or not os.path.exists(c): m=chk.ready(F); S=scene(m); pickle.dump((S,m.name,m.G),open(c,'wb'))
else: S,nm,G=pickle.load(open(c,'rb'))
S,nm,G=pickle.load(open(c,'rb')); sk=SKY[nm]; I=[]
for a in [a for a in sys.argv[3:] if a!='-f']:
    p=a.split(':'); e=p[1].split(','); x,z=float(e[0]),float(e[2]); y=float(G.at(x,z))+float(e[1][1:]) if e[1][0]=='+' and G is not None else float(e[1]); t=list(map(float,p[2].split(','))); f=float(p[3]) if len(p)>3 else 72
    pic(S,(x,y,z),t,f,760,430,f'/tmp/_e{os.getpid()}.png',sky=sk[0],hor=sk[1],light=sk[2],R=330); im=cv2.imread(f'/tmp/_e{os.getpid()}.png'); cv2.putText(im,p[0],(8,20),0,.6,(0,0,0),3); cv2.putText(im,p[0],(8,20),0,.6,(255,255,255),1); I.append(im)
if len(I)%2: I.append(I[0]*0)
cv2.imwrite(O+name+'.png',np.vstack([np.hstack(I[i:i+2]) for i in range(0,len(I),2)]) if len(I)>1 else I[0]); print(O+name+'.png',len(S[0]))
