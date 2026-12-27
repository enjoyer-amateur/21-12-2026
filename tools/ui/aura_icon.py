"""Adds the picture 'aura' (a person in purple flames, both from the icon pack) to the packed icons."""
import base64,re,os,zstandard,numpy as np,cv2
from PIL import Image
U='/root/ui/new6/'; O='/root/ui/new7/'; os.makedirs(O,exist_ok=True); N=128; ST=96+N*N; R='/mnt/user-data/uploads/21-12-2026/tools/ui/parts/'
ix=open(U+'Index.luau').read(); names=re.findall(r'"(\w+)"',ix[ix.index('Icons'):ix.index('IconSize')]); n=int(re.search(r'IconFiles = (\d+)',ix)[1])
raw=zstandard.ZstdDecompressor().decompress(base64.b64decode(''.join(re.search(r'return "([^"]+)"',open(f'{U}Icons{i}.luau').read())[1] for i in range(1,n+1)))); D={k:raw[i*ST:(i+1)*ST] for i,k in enumerate(names)}
def trim(p): a=Image.open(p).convert('RGBA'); return a.crop(a.getchannel('A').getbbox())
S=512; c=Image.new('RGBA',(S,S)); f=trim(R+'fire_purple.png'); m=S*.98/max(f.size); f=f.resize((int(f.width*m*1.06),int(f.height*m)),Image.LANCZOS); c.alpha_composite(f.crop((0,0,min(S,f.width),f.height)),((S-min(S,f.width))//2,(S-f.height)//2))
b=trim(R+'body.png'); m=S*.60/b.height; b=b.resize((int(b.width*m),int(b.height*m)),Image.LANCZOS); c.alpha_composite(b,((S-b.width)//2,int(S*.985)-b.height))
a=np.asarray(c).astype(np.float32); al=a[...,3:]/255; pm=np.dstack([a[...,:3]/255*al,al]); pm=cv2.resize(pm,(N,N),interpolation=cv2.INTER_AREA); A=pm[...,3]*255; rgb=np.clip(pm[...,:3]/np.maximum(pm[...,3:],1e-3)*255,0,255).astype(np.uint8)
q=Image.fromarray(rgb).quantize(32,method=Image.Quantize.MEDIANCUT,dither=0); pal=(q.getpalette()+[0]*96)[:96]; idx=np.asarray(q); lv=np.round(A/255*7).astype(np.uint8); idx=np.where(lv==0,0,idx); D['aura']=bytes(pal)+(idx+lv*32).astype(np.uint8).tobytes()
assert len(D)<=64; z=base64.b64encode(zstandard.ZstdCompressor(level=22).compress(b''.join(D.values()))).decode(); P=[z[i:i+90000] for i in range(0,len(z),90000)]
for i,p in enumerate(P,1): open(f'{O}Icons{i}.luau','w').write(f'-- Made by tools/ui/pack_art.py\nreturn "{p}"\n')
s=ix[:ix.index('Icons')]+'Icons = { '+', '.join(f'"{k}"' for k in D)+' },\n\t'+ix[ix.index('IconSize'):]; s=re.sub(r'IconFiles = \d+',f'IconFiles = {len(P)}',s); open(O+'Index.luau','w').write(s); print(len(D),len(P))
W=np.full((150,560,3),(150,170,120),np.uint8)
for j,k in enumerate(('aura','crate5','fire','player')):
    d=np.frombuffer(D[k],np.uint8); p=d[:96].reshape(32,3); v=d[96:]; x=p[v%32].reshape(N,N,3)[...,::-1].astype(float); al=(v//32/7.).reshape(N,N,1); W[11:139,6+j*135:134+j*135]=W[11:139,6+j*135:134+j*135]*(1-al)+x*al
cv2.imwrite('/root/ui/aura.png',W)
