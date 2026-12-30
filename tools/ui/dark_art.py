"""Textures of the dark brick look (Kyrylo's picture, 2026-12-30): studs in the colour of the plate, small studs in shifted rows for cards, grain for windows, bricks.
OUT=<Shared/UIArt> python3 dark_art.py   Icons stay as they are (pack_art.py)."""
import base64,os,re
import numpy as np
from PIL import Image
from scipy import ndimage as nd
import zstandard as zs
O=os.environ["OUT"]; S=4; idx=open(O+"/Index.luau").read(); old=re.findall(r'\{ "(\w+)", (\d+) \}',idx)
raw=zs.ZstdDecompressor().decompressobj().decompress(base64.b64decode("".join(open(f"{O}/Textures{i+1}.luau").read().split('return "')[1].split('"')[0] for i in range(int(re.search(r"TextureFiles = (\d+)",idx)[1]))))); T={}; o=0
for n,s in old: s=int(s); T[n]=np.frombuffer(raw[o:o+s*s*4],"uint8").reshape(s,s,4).copy(); o+=s*s*4
def mix(n): return np.zeros((n,n,4))
def over(d,c,a):
    a0=d[...,3]; k=a+a0*(1-a); d[...,:3]=np.where(k[...,None]>1e-4,(np.array(c,float)*a[...,None]+d[...,:3]*(a0*(1-a))[...,None])/np.maximum(k,1e-4)[...,None],d[...,:3]); d[...,3]=k
def down(L):
    n=L.shape[0]//S; p=np.concatenate([L[...,:3]*L[...,3:],L[...,3:]],-1).reshape(n,S,n,S,4).mean((1,3)); p[...,:3]/=np.maximum(p[...,3:],1e-4); return np.dstack([p[...,:3].clip(0,255),p[...,3:]*255]).round().clip(0,255).astype("uint8")
def stud(L,cx,cy,r,k=1): # raised disc, same colour as the plate: light from above, soft shadow below
    m=L.shape[0]; n=m//S; y,x=(np.mgrid[0:m,0:m]+.5)/S; dx=(x-cx+n/2)%n-n/2; dy=(y-cy+n/2)%n-n/2; d=np.hypot(dx,dy); up=np.clip(-dy/np.maximum(d,1e-3),-1,1); ss=lambda a,b,v:np.clip((v-a)/(b-a),0,1)
    over(L,(0,0,0),.50*k*ss(r+5.5,r-1,np.hypot(dx,dy-r*.22))*(d>r-.6)); body=ss(r+.6,r-.6,d); over(L,(255,255,255),.09*k*body); ring=np.clip(1-abs(d-(r-1.5))/2.1,0,1); over(L,(255,255,255),.50*k*ring*np.clip(up*.9+.25,0,1)); over(L,(0,0,0),.34*k*ring*np.clip(-up,0,1))
L=mix(64*S); stud(L,32,32,17.5); T["stud"]=down(L)
L=mix(64*S); stud(L,16,16,8.5,.8); stud(L,48,48,8.5,.8); T["halftone"]=down(L)
r=np.random.default_rng(3); g=nd.gaussian_filter(r.random((128,128)),(.7,1.1),mode="wrap"); g=(g-g.mean())/g.std(); a=np.clip(abs(g)*.045,0,.16); T["weld"]=np.dstack([np.where(g>0,255,0)]*3+[a*255]).astype("uint8")
L=mix(128*S); m=128*S; y,x=(np.mgrid[0:m,0:m]+.5)/S; row=(y//16).astype(int); X=(x+(row%2)*16)%32; Y=y%16; e=np.minimum(np.minimum(X,32-X),np.minimum(Y,16-Y)); over(L,(0,0,0),.34*np.clip(1.6-e,0,1)); hi=np.clip(1-abs(np.minimum(Y,X)-2.2)/1.0,0,1)*(e>1.6); over(L,(255,255,255),.12*hi); tone=np.random.default_rng(5).random((8,4))[row%8,(((x+(row%2)*16)//32)%4).astype(int)]; over(L,(255,255,255),.05*tone); T["brick"]=down(L)
order=["stud","halftone","weld","brick","rays","glow","glint"]; b=base64.b64encode(zs.ZstdCompressor(level=22).compress(b"".join(T[k].tobytes() for k in order))).decode(); parts=[b[i:i+90000] for i in range(0,len(b),90000)]
for i,p in enumerate(parts): open(f"{O}/Textures{i+1}.luau","w").write(f'-- Made by tools/ui/dark_art.py\nreturn "{p}"\n')
idx=re.sub(r"Textures = \{.*\},","Textures = { "+", ".join(f'{{ "{k}", {T[k].shape[0]} }}' for k in order)+" },",idx); idx=re.sub(r"TextureFiles = \d+",f"TextureFiles = {len(parts)}",idx); open(O+"/Index.luau","w").write(idx); print(len(b),len(parts),idx[-260:])
