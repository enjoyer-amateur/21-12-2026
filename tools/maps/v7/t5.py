import sys; sys.path[:0]=['/root/v7','/root/lod']
import pickle,t3,cat_,numpy as np,cv2
o,_,_=pickle.load(open('/root/v7/furn.pkl','rb')); I=[]; names=sys.argv[2:] or list(o)
for n in names:
    D=o[n]; D={z:(v[0]+[0,2.5 if n=='SoftInLamp' else 0,0],*v[1:]) for z,v in D.items()}
    m=max(np.ptp(np.concatenate([v[0] for v in D.values()]),0)); im=cat_.shot(t3.T(D),420,340,28,18,.5,2,min(40/m,8)*5.2/6); im=(np.clip(im,0,1)**(1/1.15)*255).astype(np.uint8)[:,:,::-1].copy(); cv2.putText(im,n,(6,16),0,.5,(0,0,0),1,cv2.LINE_AA); I.append(im)
k=int(sys.argv[1]) if len(sys.argv)>1 else 5
while len(I)%k: I.append(I[0]*0)
cv2.imwrite('/root/v7/furn.jpg',np.vstack([np.hstack(I[i:i+k]) for i in range(0,len(I),k)]))
