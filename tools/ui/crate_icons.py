"""Adds the six crate pictures to the packed icons (three fruits nobody uses make room)."""
import base64,re,zstandard,numpy as np,cv2,sys
from PIL import Image
U='/mnt/user-data/uploads/21-12-2026/src/shared/UIArt/'; O='/root/ui/new6/'; import os; os.makedirs(O,exist_ok=True); N=128; ST=96+N*N
ix=open(U+'Index.luau').read(); names=re.findall(r'"(\w+)"',ix[ix.index('Icons'):ix.index('IconSize')]); n=int(re.search(r'IconFiles = (\d+)',ix)[1])
raw=zstandard.ZstdDecompressor().decompress(base64.b64decode(''.join(re.search(r'return "([^"]+)"',open(f'{U}Icons{i}.luau').read())[1] for i in range(1,n+1)))); assert len(raw)==ST*len(names)
D={k:raw[i*ST:(i+1)*ST] for i,k in enumerate(names)}
def icon(p):
    a=cv2.imread(p,cv2.IMREAD_UNCHANGED).astype(np.float32); al=a[...,3]; ys,xs=np.nonzero(al>40); a=a[ys.min():ys.max()+1,xs.min():xs.max()+1]; h,w=a.shape[:2]; S=512; m=S*.86/max(h,w); a=cv2.resize(a,(int(w*m),int(h*m)),interpolation=cv2.INTER_AREA); h,w=a.shape[:2]; c=np.zeros((S,S,4),np.float32); y,x=(S-h)//2,(S-w)//2; c[y:y+h,x:x+w]=a
    al=c[...,3]/255; rgb=c[...,2::-1]/255; rgb=np.clip((rgb**.82)*1.12,0,1); g=rgb.mean(2,keepdims=True); rgb=np.clip(g+(rgb-g)*1.18,0,1)
    k=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(43,43)); o=cv2.GaussianBlur(cv2.dilate((al>.5).astype(np.float32),k),(0,0),2); out=np.maximum(o,al); col=rgb*al[...,None]+np.array([.05,.04,.09])*(1-al[...,None])
    pm=np.dstack([col*out[...,None],out]); pm=cv2.resize(pm,(N,N),interpolation=cv2.INTER_AREA); A=pm[...,3]*255; rgb=np.clip(pm[...,:3]/np.maximum(pm[...,3:],1e-3)*255,0,255).astype(np.uint8)
    q=Image.fromarray(rgb).quantize(32,method=Image.Quantize.MEDIANCUT,dither=0); pal=(q.getpalette()+[0]*96)[:96]; idx=np.asarray(q); lv=np.round(A/255*7).astype(np.uint8); idx=np.where(lv==0,0,idx); return bytes(pal)+(idx+lv*32).astype(np.uint8).tobytes()
for k in('banana','carrot','pencil'): D.pop(k,None)
for i,k in enumerate(('crate1','crate2','crate3','crate4','crate5','crate6'),1): D[k]=icon(f'/root/cr/i{i}.png')
assert len(D)<=64; z=base64.b64encode(zstandard.ZstdCompressor(level=22).compress(b''.join(D.values()))).decode(); P=[z[i:i+90000] for i in range(0,len(z),90000)]
for i,p in enumerate(P,1): open(f'{O}Icons{i}.luau','w').write(f'-- Made by tools/ui/pack_art.py\nreturn "{p}"\n')
s=ix[:ix.index('Icons')]+'Icons = { '+', '.join(f'"{k}"' for k in D)+' },\n\t'+ix[ix.index('IconSize'):]; s=re.sub(r'IconFiles = \d+',f'IconFiles = {len(P)}',s); open(O+'Index.luau','w').write(s); print(len(D),len(P))
W=np.full((150,820,3),(60,46,43),np.uint8)
for j,k in enumerate([f'crate{i}' for i in range(1,7)]):
    d=np.frombuffer(D[k],np.uint8); p=d[:96].reshape(32,3); v=d[96:]; c=p[v%32].reshape(N,N,3)[...,::-1].astype(float); al=(v//32/7.).reshape(N,N,1); W[11:139,6+j*135:134+j*135]=W[11:139,6+j*135:134+j*135]*(1-al)+c*al
cv2.imwrite('/root/ui/crates.png',W)
