import pickle,t3,cat_,numpy as np,cv2
o=pickle.load(open('/root/v7/rocks.pkl','rb')); I=[]
for n,D in o.items():
    if len(__import__('sys').argv)>1 and __import__('sys').argv[1] not in n: continue
    m=max(np.ptp(np.concatenate([v[0] for v in D.values()]),0)); im=cat_.shot(t3.T(D),420,300,35,16,.55,2,min(40/m,8)); im=(np.clip(im,0,1)**(1/1.15)*255).astype(np.uint8)[:,:,::-1].copy(); cv2.putText(im,n,(6,16),0,.5,(0,0,0),1,cv2.LINE_AA); I.append(im)
while len(I)%5: I.append(I[0]*0)
cv2.imwrite('/root/v7/rocks.jpg',np.vstack([np.hstack(I[i:i+5]) for i in range(0,len(I),5)]))
