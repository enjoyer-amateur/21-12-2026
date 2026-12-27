import sys; from doors import *; import cv2
MS,SOL=pickle.load(open(os.environ.get('SOLP','/tmp/new.pkl'),'rb')); keys=[F.__name__ for F in MM.MAPS]; [chk.ready(F) for F in MM.MAPS]; key=sys.argv[1]; m=MS[keys.index(key)]
D,(g,V,F,F1,n,n1)=find(m,SOL); bad=sorted([d for d in D if d['clear']<min(d['w']*.75,7)],key=lambda d:(round(d['x']/12),d['z'])); keep=[]
for d in bad:
    if not any(abs(d['x']-k['x'])<9 and abs(d['z']-k['z'])<9 and abs(d['y']-k['y'])<4 for k in keep): keep.append(d)
H=26; px=5; I=[]
for d in keep:
    i0,k0=int((d['x']-H-g.x0)/.5),int((d['z']-H-g.z0)/.5); j=int(round((d['y']-g.y0)/.5)); im=np.full((H*4,H*4,3),235,np.uint8); lab={}
    for a in range(H*4):
        for b in range(H*4):
            i,k=i0+a,k0+b
            if not(0<=i<g.nx and 0<=k<g.nz): im[b,a]=90; continue
            c=V[i,k,j+3:j+9]; s=c[c>0]
            if len(s):
                o=s[0]; 
                if o==1: im[b,a]=(60,60,60)
                else: im[b,a]=((o*67)%120+90,(o*131)%120+90,(o*37)%120+120); lab.setdefault(o-2,[]).append((a,b))
            else:
                f=F[i,k]; im[b,a]=(235,245,235) if (abs(f-j+1)<6).any() else (200,190,190)
    im=cv2.resize(im,None,fx=px/2,fy=px/2,interpolation=cv2.INTER_NEAREST); t=math.radians(d['a']); c=np.array([H*px]*2); u=np.array([math.cos(t),math.sin(t)])*d['w']/2*px; cv2.line(im,tuple((c-u).astype(int).tolist()),tuple((c+u).astype(int).tolist()),(0,0,255),2)
    for o,p in lab.items():
        q=m.X[o]; x,y=np.mean(p,0)*px/2; cv2.putText(im,q.get('m',q.get('k')).replace('Soft','')[:13]+f" {q['x']:.0f},{q['z']:.0f}",(int(max(0,min(x-40,H*2*px-120))),int(y)),0,.32,(0,0,0),1,16)
    cv2.putText(im,f"({d['x']:.0f},{d['y']:.0f},{d['z']:.0f}) w{d['w']:.0f} c{d['clear']:.0f}",(4,12),0,.42,(200,0,0),1,16); I.append(cv2.copyMakeBorder(im,2,2,2,2,cv2.BORDER_CONSTANT))
while len(I)%6: I.append(I[0]*0)
cv2.imwrite(f'c_{key}.png',np.vstack([np.hstack(I[i:i+6]) for i in range(0,len(I),6)])); print(key,len(keep))
