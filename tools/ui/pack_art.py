"""Packs vault icons (one 1024 atlas) and drawn UI textures into Luau modules, so nothing has to be uploaded."""
import base64,glob,math,os,sys
from PIL import Image,ImageDraw,ImageFilter
import numpy as np
try: import zstandard as zs
except ImportError: os.system("pip install -q --break-system-packages zstandard"); import zstandard as zs
V=os.environ["VAULT"]; O=os.environ["OUT"]; os.makedirs(O,exist_ok=True)
I={"coin":"Golden Coin 1st","gem":"Blue Diamond 1st","shop":"Red Shopping Cart 1st","collection":"Backpack 1st","quests":"Scroll 1st","gift":"Red Gift 1st","trophy":"Golden Trophy 1st","settings":"Settings 1 1st","close":"Close Button 1st","plus":"Plus 1st","check":"Checkmark 1st","lock":"Lock 1st","robux":"Green Robux 1st","star":"Golden Star 1st","crown":"Crown 1st","target":"Target 1st","rocket":"Rocket 1st","bomb":"Bomb 1st","bolt":"Lighting 1st","banana":"Banana 1st","carrot":"Carrot 1st","pencil":"Yellow Pencil 1st","skull":"Skull 1st","player":"Full Body 1st","cloud":"Cloud 1st","fire":"Fire 1st","heart":"Red Heart","pin":"Location Pin 1st","music":"Music ON 1st","sound":"Sound ON","medal1":"Bronze Medal 1st","medal2":"Silver Medal 1st","medal3":"Golden Medal 1st","house":"Blue House 1st","excl":"Exclamation Mark 1st","friends":"4 Players 1st","clock":"Clock 1st","stats":"Stats 1st","chest":"Chest 1st","cash":"Green Cash 1st","calendar":"Calendar 1st","info":"Info 1st","dice":"Dice 1st","shield":"Shield 1st"}
ALL=[l.strip() for l in open("list.txt",encoding="utf-8")]
N=128; blob=bytearray(); names=[]
for k,n in I.items():
    f=[p for p in ALL if p.rsplit("/",1)[-1].startswith(n+" Outline 256") ]
    if not f: print("MISSING",k,n); continue
    im=Image.open(sorted(f,key=len)[0]).convert("RGBA"); a=np.asarray(im).astype(float); al=a[...,3:]/255; a[...,:3]*=al  # premultiply so edges stay clean
    pm=np.stack([np.asarray(Image.fromarray(a[...,c].astype("float32")).resize((N,N),Image.LANCZOS)) for c in range(4)],-1); A=np.clip(pm[...,3],0,255); rgb=np.where(A[...,None]>1,pm[...,:3]/np.maximum(A[...,None]/255,1e-3),0); rgb=np.clip(rgb,0,255).astype("uint8")
    q=Image.fromarray(rgb).quantize(32,method=Image.Quantize.MEDIANCUT,dither=0); pal=(q.getpalette()+[0]*96)[:96]; idx=np.asarray(q); lv=np.round(A/255*7).astype("uint8"); idx=np.where(lv==0,0,idx)
    blob+=bytes(pal)+(idx+lv*32).astype("uint8").tobytes(); names.append(k)
def save(name,data,extra):
    b=base64.b64encode(zs.ZstdCompressor(level=22).compress(bytes(data))).decode(); parts=[b[i:i+90000] for i in range(0,len(b),90000)]
    for i,p in enumerate(parts): open(f"{O}/{name}{i+1}.luau","w").write(f'-- Made by tools/ui/pack_art.py\nreturn "{p}"\n')
    print(name,len(b),"chars",len(parts),"files",extra)
    return len(parts)
ni=save("Icons",blob,len(names))
# --- drawn textures, white so the UI can tint them
S=4
def lego(n=64):  # one round stud per tile: soft shadow below, bright rim on top
    m=n*S; im=np.zeros((m,m,4),"float32"); y,x=np.mgrid[0:m,0:m]/S; d=np.hypot(x-n/2,y-n/2); r=n*.31
    ds=np.hypot(x-n/2-1.5,y-n/2-n*.085); sh=np.clip((r+3-ds)/4,0,1)*(d>r)*.42; body=np.clip(r-d,0,1); lum=np.where(d<r,1,0.); ring=np.clip(1-abs(d-(r-2.2))/2.2,0,1); top=np.clip((n/2-y)/r,-1,1)
    al=np.maximum(sh,body*(.16+.62*ring*np.clip(top,0,1)+.34*ring*np.clip(-top,0,1))); col=np.where((d<r)&~((ring>.05)&(top<0)),1.,0.)
    im[...,:3]=col[...,None]*255; im[...,3]=al*255; return im
def down(a,n):
    al=a[...,3:]/255; p=np.concatenate([a[...,:3]*al,a[...,3:]],-1).reshape(n,S,n,S,4).mean((1,3)); return np.concatenate([np.where(p[...,3:]>.5,p[...,:3]/np.maximum(p[...,3:]/255,1e-3),255),p[...,3:]],-1).clip(0,255).astype("uint8")
def white(al): a=np.full(al.shape+(4,),255,"float32"); a[...,3]=al*255; return a
def halftone(n=32): m=n*S; y,x=np.mgrid[0:m,0:m]/S; h=n/2; d=np.minimum(np.hypot(x%n-h/2,y%n-h/2),np.hypot(x%n-3*h/2,y%n-3*h/2)); return white(np.clip(h*.27-d,0,1)*.9)
def weld(n=32): m=n*S; y,x=np.mgrid[0:m,0:m]/S; return white((((x+y)%16)<3).astype("float32"))
def rays(n=256): m=n*S; y,x=np.mgrid[0:m,0:m]/S-n/2; r=np.hypot(x,y)/(n/2); t=(np.degrees(np.arctan2(y,x))%30)/30; w=np.clip((.27-abs(t-.5))*r*60,0,1); return white(w*np.clip(1-r,0,1)**.8*np.clip(r*6,0,1))
def glow(n=96): # soft rounded square for 9-slice
    m=n*S; im=Image.new("L",(m,m),0); ImageDraw.Draw(im).rounded_rectangle([30*S,30*S,m-30*S,m-30*S],12*S,fill=255); return white(np.asarray(im.filter(ImageFilter.GaussianBlur(9*S))).astype("float32")/255)
def glint(n=64): m=n*S; y,x=np.mgrid[0:m,0:m]/S-n/2; x,y=abs(x)/(n/2),abs(y)/(n/2); return white(np.clip(1-(x**.5+y**.5),0,1)**.7+np.clip(.25-np.hypot(x,y),0,1)*1.2)
T={"stud":(lego(),64),"halftone":(halftone(),32),"weld":(weld(),32),"rays":(rays(),256),"glow":(glow(),96),"glint":(np.clip(glint(),0,255),64)}
data=bytearray(); meta=[]
for k,(a,n) in T.items(): d=down(a.astype("float32"),n); meta.append((k,n)); data+=d.tobytes(); Image.fromarray(d).save(f"tex_{k}.png")
nt=save("Textures",data,meta)
open(O+"/Index.luau","w").write("-- Made by tools/ui/pack_art.py\nreturn {\n\tIcons = { "+", ".join(f'"{n}"' for n in names)+" },\n\tIconSize = %d,\n\tIconFiles = %d,\n\tTextures = { "%(N,ni)+", ".join(f'{{ "{k}", {n} }}' for k,n in meta)+f" }},\n\tTextureFiles = {nt},\n}}\n")
# contact sheet for checking
W=Image.new("RGB",(1100,560),"#2f7fd8"); 
for i,k in enumerate(names):
    o=i*(96+N*N); p=np.frombuffer(bytes(blob[o:o+96]),"uint8").reshape(32,3); d=np.frombuffer(bytes(blob[o+96:o+96+N*N]),"uint8"); im=np.dstack([p[d%32].reshape(N,N,3),(d//32*255//7).reshape(N,N).astype("uint8")]); im=Image.fromarray(im,"RGBA").resize((72,72)); W.paste(im,(8+i%14*77,8+i//14*77),im)
for j,(c1,k) in enumerate((("#1f7bff","stud"),("#ff8a00","halftone"),("#2b2e3b","weld"),("#ff2e9a","rays"),("#222222","glow"),("#8a2be2","glint"))):
    t=Image.open(f"tex_{k}.png"); b=Image.new("RGB",(170,200),c1)
    if k in("stud","halftone","weld"):
        t=t.resize((26,26) if k=="stud" else (16,16) if k=="halftone" else (22,22),Image.LANCZOS)
        for x in range(0,170,t.width):
            for y in range(0,200,t.height): b.paste(t,(x,y),t)
    else: t=t.resize((160,160)); b.paste(t,(5,20),t)
    W.paste(b,(8+j*180,340))
W.save("check.png")
