import re,numpy as np,cv2,math,sys
from core import mesh,shot
D='/mnt/user-data/uploads/21-12-2026/src/shared/Maps/Data/'
def read(n):
    s=open(D+n+'.luau').read()
    col=re.findall(r'"(\w+)"',re.search(r'Colors = \{(.*?)\}',s)[1]); kin=re.findall(r'"(\w+)"',re.search(r'Kinds = \{(.*?)\}',s)[1])
    body=s[s.index('Parts = {'):]; P=[]
    for m in re.finditer(r'\{\s*([-\d., ]+?),?\s*\}',body):
        v=[float(x) for x in m[1].split(',') if x.strip()]
        if len(v)<9: continue
        sh,x,y,z,w,h,d,r,c=v[:9]; k=v[9] if len(v)>9 else 0
        if k==3 or kin[int(c)-1]=='clear': continue
        P.append(dict(s={1:'box',2:'cyl',3:'ramp',4:'hcyl',5:'ball'}[int(sh)],x=x,y=y-h/2,z=z,w=w,h=h,d=d,r=r,c=int(c)-1))
    return P,col
V={'OilRig':(38,28),'HydroDam':(215,30),'Airport':(140,24),'RocketBase':(35,24),'RailYard':(125,24),'CargoShip':(60,24),'FrostValley':(35,30)}
out={}
for n,(a,e) in V.items():
    P,col=read(n); M=mesh(P,lambda c:'#'+col[c])
    big=[p for p in P if p['w']*p['d']<9000]; X=np.array([[p['x'],p['z']] for p in big]); lo,hi=np.percentile(X,4,0),np.percentile(X,96,0); c=(lo+hi)/2; R=np.hypot(*(hi-lo))/2
    A,E=math.radians(a),math.radians(e); dist=R*1.55; eye=(c[0]+dist*math.cos(E)*math.sin(A),dist*math.sin(E),c[1]+dist*math.cos(E)*math.cos(A))
    im,_,_=shot(M,eye,(c[0],6,c[1]),52,480,270,R=max(330,R*1.3),fog=.0003,sky='#4d97e6',hor='#d8ecfb'); im=np.clip((im-.5)*1.08+.52,0,1); out[n]=(im*255).astype(np.uint8)
    print(n,len(P),round(R))
np.savez('maps.npz',**out)
k=list(out); s=[out[x][:,:,::-1] for x in k]+[np.zeros((270,480,3),np.uint8)]
cv2.imwrite('maps.png',np.vstack([np.hstack(s[:4]),np.hstack(s[4:])]))
