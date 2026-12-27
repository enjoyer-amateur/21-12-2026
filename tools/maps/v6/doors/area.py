import sys; from doors import *; import cv2
MS,SOL=pickle.load(open(sys.argv[1],'rb')); keys=[F.__name__ for F in MM.MAPS]; [chk.ready(F) for F in MM.MAPS]
I=[]
for a in sys.argv[3:]:
    k,x,z,y,W,H=a.split(','); x,z,y,W,H=map(float,(x,z,y,W,H)); m=MS[keys.index(k)]; g,V=voxels(m,SOL); F,n=flood(g,V,m,1); px=8; im=np.full((int(H*2),int(W*2),3),255,np.uint8); lab={}; j=int(round((y-g.y0)/.5))
    for b in range(int(H*2)):
        for a_ in range(int(W*2)):
            i,q=int((x-W/2-g.x0)/.5)+a_,int((z-H/2-g.z0)/.5)+b
            if not(0<=i<g.nx and 0<=q<g.nz): continue
            c=V[i,q,j+3:j+9]; s=c[c>0]
            if len(s):
                o=s[0]; im[b,a_]=(60,60,60) if o==1 else ((o*67)%120+90,(o*131)%120+90,(o*37)%120+120); 
                if o>1: lab.setdefault(o-2,[]).append((a_,b))
            else: im[b,a_]=(235,245,235) if (abs(F[i,q]-j+1)<6).any() else (200,190,190)
    im=cv2.resize(im,None,fx=px/2,fy=px/2,interpolation=cv2.INTER_NEAREST)
    for o,p in lab.items(): q=m.X[o]; u,v=np.mean(p,0)*px/2; cv2.putText(im,q.get('m',q.get('k')).replace('Soft','')[:14]+f" {q['x']:.0f},{q['z']:.0f}",(int(max(0,u-50)),int(v)),0,.4,(0,0,200),1,16)
    I.append(im)
w=max(i.shape[1] for i in I); cv2.imwrite(sys.argv[2],np.vstack([cv2.copyMakeBorder(i,0,6,0,w-i.shape[1],cv2.BORDER_CONSTANT) for i in I]))
