"""Draws the pictures of the HUD in the style of the lobby THE ARCHIVE (thin lines of light, gothic arch, astrolabe, crystals, stone) -> Shared/UIArt/Night*.luau
and the symbols -> Shared/UIArt/Icons*.luau. Run: OUT=<UIArt> OLD=<UIArt with the old Icons> ICONS=<game-icons icons.json> python3 archive_art.py
Symbols: game-icons.net (CC BY 3.0, the names must stay in the credits). Crates, mouse and Robux: old pictures."""
import base64,os,json,re,subprocess,io,math
import numpy as np
from PIL import Image,ImageDraw,ImageFilter,ImageChops
from scipy import ndimage as nd
import zstandard as zs
O=os.environ.get("OUT","out"); OLD=os.environ.get("OLD",O); SVG=os.environ.get("ICONS","icons.json"); os.makedirs(O,exist_ok=True); S=4
def noise(h,w,cell,seed,octs=4,gain=.5):
    r=np.random.default_rng(seed); s=np.zeros((h,w)); a=1
    for o in range(octs):
        gy,gx=max(2,round(h/cell*2**o)),max(2,round(w/cell*2**o)); g=r.random((gy,gx)); s+=a*nd.zoom(np.tile(g,(3,3)),(h/gy,w/gx),order=3,mode="grid-wrap",grid_mode=True)[h:2*h,w:2*w]; a*=gain
    return (s-s.min())/(s.max()-s.min())
def smooth(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def layer(h,w): return np.zeros((h,w,4))
def over(dst,rgb,al):
    rgb=np.broadcast_to(np.array(rgb,float),dst.shape[:2]+(3,)); al=np.clip(al,0,1); a0=dst[...,3]; a=al+a0*(1-al); dst[...,:3]=np.where(a[...,None]>1e-4,(rgb*al[...,None]+dst[...,:3]*(a0*(1-al))[...,None])/np.maximum(a,1e-4)[...,None],dst[...,:3]); dst[...,3]=a; return dst
class Pen: # draws lines four times as large, gives back 0..1
    def __init__(s,w,h): s.w,s.h=w,h; s.im=Image.new("L",(w*S,h*S),0); s.d=ImageDraw.Draw(s.im)
    def line(s,p,t=1.5,q=255,close=False):
        p=[(x*S,y*S) for x,y in p]+([(p[0][0]*S,p[0][1]*S)] if close else []); s.d.line(p,fill=q,width=max(1,round(t*S)),joint="curve"); return s
    def poly(s,p,q=255): s.d.polygon([(x*S,y*S) for x,y in p],fill=q); return s
    def ring(s,x,y,r,t=1.5,q=255): s.d.ellipse([(x-r)*S,(y-r)*S,(x+r)*S,(y+r)*S],outline=q,width=max(1,round(t*S))); return s
    def arr(s): return np.asarray(s.im.resize((s.w,s.h),Image.LANCZOS)).astype(float)/255
def dia(x,y,r,k=1): return [(x,y-r),(x+r*k,y),(x,y+r),(x-r*k,y)]
def star(x,y,r,n=4,inner=.13,turn=0): return [(x+math.sin(turn+i*math.pi/n)*(r if i%2==0 else r*inner),y-math.cos(turn+i*math.pi/n)*(r if i%2==0 else r*inner)) for i in range(n*2)]
W=(255,255,255); T={}
def frame(n=160,c=60): # 9-slice: fine line outside, second line inside with hollow corners and a diamond in each
    p=Pen(n,n); o,i,r=2.5,13,17; p.line([(o,o),(n-o,o),(n-o,n-o),(o,n-o)],3,150,True)
    pts=[]
    for cx,cy,a0 in((i,i,90),(n-i,i,180),(n-i,n-i,270),(i,n-i,0)): pts+=[(cx+r*math.cos(math.radians(a0-t)),cy+r*math.sin(math.radians(a0-t))) for t in range(0,91,6)]
    p.line(pts,2.6,255,True)
    for cx,cy in((i,i),(n-i,i),(n-i,n-i),(i,n-i)): p.poly(dia(cx,cy,7.5))
    a=p.arr(); return over(layer(n,n),W,a)
def stone(n=256): # dark slab: clouds, cold veins, a few fine cracks
    L=layer(n,n); a,b=noise(n,n,110,1,5),noise(n,n,30,2,4); over(L,(6,5,12),.55*smooth(.35,.85,a)); over(L,(150,132,205),.16*smooth(.45,.95,1-a)*(.4+.6*b)); v=abs(noise(n,n,84,5,5,.6)-.5); over(L,(176,158,226),.17*smooth(.018,.0,v)*smooth(.3,.7,b)); over(L,(5,4,10),.35*smooth(.02,.0,abs(noise(n,n,120,9,5,.6)-.47))); return L
def arch_path(w,h,m,foot,spring): # pointed gothic arch
    l,r=m,w-m; top=m; half=(r-l)/2; H=spring-top; R=(half**2+H**2)/(2*half); L_=[(l,h-foot)]
    a=math.asin(min(1,H/R)); cxr=l+R; L_+=[(cxr-R*math.cos(t),spring-R*math.sin(t)) for t in np.linspace(0,a,26)]; cxl=r-R; L_+=[(cxl+R*math.cos(t),spring-R*math.sin(t)) for t in np.linspace(a,0,26)]; return L_+[(r,h-foot)]
AW,AH=256,292
def arch(): # stone niche, dark in the depth
    L=layer(AH,AW); body=Pen(AW,AH).poly(arch_path(AW,AH,16,16,150)).arr(); y,x=np.mgrid[0:AH,0:AW]/AH; n=noise(AH,AW,90,21,5); over(L,(5,4,9),nd.gaussian_filter(body,7)*.55); g=smooth(.1,1,y); base=np.stack([20+20*g+16*n,17+15*g+13*n,31+32*g+24*n],-1); over(L,base,body*.97)
    inner=Pen(AW,AH).poly(arch_path(AW,AH,35,34,150)).arr(); gi=smooth(.15,.95,y); over(L,np.stack([10+10*gi+7*n,8+8*gi+5*n,18+20*gi+10*n],-1),inner); 
    p=Pen(AW,AH) # joints of the stones round the niche
    for t in np.linspace(.12,.88,8): a=arch_path(AW,AH,16,16,150); b=arch_path(AW,AH,35,34,150); i=int(t*(len(a)-1)); p.line([a[i],b[i]],1.6)
    for yy in(178,212,246): p.line([(16,yy),(35,yy)],1.6).line([(AW-35,yy),(AW-16,yy)],1.6)
    over(L,(4,3,8),p.arr()*.8*(1-inner)); return L
def archrim(): # the light in it: white, gets the colour of the button
    p=Pen(AW,AH).line(arch_path(AW,AH,35,34,150),3.4,255,True).line(arch_path(AW,AH,16,16,150),1.8,120,True); a=p.arr(); inner=Pen(AW,AH).poly(arch_path(AW,AH,35,34,150)).arr(); y,x=np.mgrid[0:AH,0:AW]; L=layer(AH,AW)
    line=Pen(AW,AH).line(arch_path(AW,AH,35,34,150),5,255,True).arr(); over(L,W,.55*nd.gaussian_filter(line,7)); over(L,W,.30*inner*smooth(.45,1.0,y/AH)**1.4); fog=noise(AH,AW,80,33,4); over(L,W,.13*inner*fog*smooth(.3,.9,y/AH)); over(L,W,a)
    d=Pen(AW,AH).poly(dia(AW/2,20,15,.62)).arr(); over(L,W,.5*nd.gaussian_filter(d,5)); over(L,(8,7,14),Pen(AW,AH).poly(dia(AW/2,20,19,.62)).arr()); over(L,W,d); return L
def ring(n=192): # circle like the signs on the floor of the bridge
    c=n/2; p=Pen(n,n).ring(c,c,c-11,2.6).ring(c,c,c-20,1.6,150)
    for i in range(24): a=i*math.pi/12; p.line([(c+math.cos(a)*(c-20),c+math.sin(a)*(c-20)),(c+math.cos(a)*(c-(25 if i%6 else 30)),c+math.sin(a)*(c-(25 if i%6 else 30)))],1.6,150)
    for i in range(4): a=i*math.pi/2; p.poly(dia(c+math.cos(a)*(c-12),c+math.sin(a)*(c-12),9))
    a=p.arr(); L=layer(n,n); over(L,W,.42*nd.gaussian_filter(a,4)); return over(L,W,a)
def disc(n=128): # dark round plate behind a sign, soft edge
    y,x=np.mgrid[0:n,0:n]+.5; d=np.hypot(x-n/2,y-n/2)/(n/2); L=layer(n,n); u=smooth(1.0,.1,d); return over(L,np.stack([13+18*u,11+13*u,22+34*u],-1),.86*smooth(.99,.86,d))
def blade(): # PLAY: long plate, cut like a crystal at both ends
    w,h=420,208; o=[(8,h/2),(66,10),(w-66,10),(w-8,h/2),(w-66,h-10),(66,h-10)]; L=layer(h,w); b=Pen(w,h).poly(o).arr(); y,x=np.mgrid[0:h,0:w]/h; over(L,(4,3,9),nd.gaussian_filter(b,5)*.6); k=smooth(0,1,y); over(L,np.stack([26+42*k,18+26*k,52+92*k],-1),b*.97)
    n=noise(h,w,90,41,4); mid=np.where((x*h>120)&(x*h<w-120),0,1); mid=np.clip((np.abs(x*h-w/2)-60)/50,0,1); over(L,(170,140,255),.10*b*(n*mid+.5*(1-mid))); p=Pen(w,h)
    for s in(0,1):
        X=lambda v:v if s==0 else w-v
        over(L,(190,165,255),.16*Pen(w,h).poly([(X(8),h/2),(X(66),10),(X(98),h/2)]).arr()); over(L,(6,4,16),.30*Pen(w,h).poly([(X(8),h/2),(X(66),h-10),(X(98),h/2)]).arr())
    return L
def bladerim():
    w,h=420,208; o=[(8,h/2),(66,10),(w-66,10),(w-8,h/2),(w-66,h-10),(66,h-10)]; i=[(36,h/2),(76,25),(w-76,25),(w-36,h/2),(w-76,h-25),(76,h-25)]; p=Pen(w,h).line(o,4.4,255,True).line(i,2.2,140,True); g=Pen(w,h).line(o,8,255,True).arr(); L=layer(h,w); over(L,W,.5*nd.gaussian_filter(g,6)); return over(L,W,p.arr())
def astro(n=320): # over the minimap: a stone plate with a round window, like an astrolabe
    y,x=np.mgrid[0:n,0:n]+.5; c=n/2; d=np.hypot(x-c,y-c); R=n*.452; L=layer(n,n); st=noise(n,n,120,51,5); out=smooth(R-.7,R+.7,d); over(L,(16,10,34),.72*smooth(R-46,R,d)**1.6); over(L,np.stack([22+17*st,18+14*st,34+28*st],-1),out)
    over(L,(5,4,10),.55*out*smooth(R+16,R,d)); p=Pen(n,n).ring(c,c,R+1.5,3.2).ring(c,c,R+8,1.5,120).ring(c,c,R-7,1.2,90); q=Pen(n,n)
    for i in range(72):
        a=i*math.pi/36; l=5 if i%6 else 9; p.line([(c+math.cos(a)*(R-7),c+math.sin(a)*(R-7)),(c+math.cos(a)*(R-7-l),c+math.sin(a)*(R-7-l))],1.5 if i%6 else 2,130 if i%6 else 220)
    for sx in(0,1):
        for sy in(0,1): X,Y=(23 if sx==0 else n-23),(23 if sy==0 else n-23); p.poly(star(X,Y,17)); p.ring(X,Y,9,1.4,170)
    p.line([(3,3),(n-3,3),(n-3,n-3),(3,n-3)],2.6,150,True); a=p.arr(); over(L,(168,140,255),.40*nd.gaussian_filter(a,4)); return over(L,(222,212,250),a)
def crystal(w=40,h=72): # life of a player: facets, white
    c=w/2; t,m,b=(c,3),h*.40,(c,h-3); l,r=5,w-5; il,ir=c-6,c+5; L=layer(h,w); over(L,(6,5,12),.9*Pen(w,h).poly([(c,0),(w-2,m),(c,h),(2,m)]).arr())
    for q,g in(([t,(il,m+2),(l,m)],205),([t,(il,m+2),(ir,m+2)],255),([t,(ir,m+2),(r,m)],160),([b,(il,m+2),(l,m)],150),([b,(il,m+2),(ir,m+2)],215),([b,(ir,m+2),(r,m)],96)): over(L,(g,g,g),Pen(w,h).poly(q).arr())
    return L
def starpic(n=96):
    c=n/2; a=Pen(n,n).poly(star(c,c,42,4,.10)).poly(star(c,c,20,4,.16,math.pi/4)).arr(); L=layer(n,n); over(L,W,.5*nd.gaussian_filter(a,5)); return over(L,W,a)
def glow(n=96):
    im=Image.new("L",(n*S,n*S),0); ImageDraw.Draw(im).rounded_rectangle([30*S,30*S,(n-30)*S,(n-30)*S],12*S,fill=255); return over(layer(n,n),W,np.asarray(im.filter(ImageFilter.GaussianBlur(9*S)).resize((n,n),Image.LANCZOS))/255)
def rays(n=256): # weak moonlight behind things on show
    y,x=np.mgrid[0:n,0:n]-n/2; d=np.hypot(x,y)/(n/2); return over(layer(n,n),W,np.clip(1-d,0,1)**1.8)
for k,f in dict(frame=frame,stone=stone,arch=arch,archrim=archrim,ring=ring,disc=disc,blade=blade,bladerim=bladerim,astro=astro,crystal=crystal,star=starpic,glow=glow,rays=rays,glint=starpic).items(): T[k]=f()
def b64(name,data):
    b=base64.b64encode(zs.ZstdCompressor(level=22).compress(bytes(data))).decode(); parts=[b[i:i+90000] for i in range(0,len(b),90000)]
    for i,p in enumerate(parts): open(f"{O}/{name}{i+1}.luau","w").write(f'-- Made by tools/ui/archive_art.py\nreturn "{p}"\n')
    return len(parts),len(b)
blob=bytearray(); meta=[]
for k,L in T.items():
    h,w=L.shape[:2]; A=np.clip(L[...,3],0,1); rgb=np.clip(L[...,:3],0,255).astype("uint8"); lv=(np.round(A*63)*4).clip(0,255); lv=np.where(A>.985,255,lv).astype("uint8")
    vis=rgb[lv>0].reshape(1,-1,3); pal=Image.fromarray(vis).quantize(64,method=Image.Quantize.MEDIANCUT); q=np.asarray(Image.fromarray(rgb).quantize(palette=pal,dither=0)); P=(pal.getpalette()+[0]*192)[:192]; q=np.where(lv==0,0,q); blob+=bytes(P)+q.astype("uint8").tobytes()+lv.tobytes(); meta.append((k,w,h)); Image.fromarray(np.dstack([np.array(P,"uint8").reshape(64,3)[q],lv]),"RGBA").save(f"{O}/w_{k}.png") if os.environ.get("PNG") else None
nf,size=b64("Night",blob); open(f"{O}/NightIndex.luau","w").write("-- Made by tools/ui/archive_art.py\nreturn {\n\tFiles = %d,\n\tPictures = { "%nf+", ".join(f'{{ "{k}", {w}, {h} }}' for k,w,h in meta)+" },\n}\n"); print("pictures",size,"chars",nf,"files")
# --- symbols
idx=open(OLD+"/Index.luau").read(); names=re.findall(r'"([^"]+)"',idx.split("Icons = {")[1].split("}")[0]); n0=int(re.search(r"IconFiles = (\d+)",idx)[1]); raw=zs.ZstdDecompressor().decompressobj().decompress(base64.b64decode("".join(open(f"{OLD}/Icons{i+1}.luau").read().split('return "')[1].split('"')[0] for i in range(n0))))
M,Au,Ic,Gr,Re,Or,Vi,Br=[(250,248,255),(190,178,226)],[(255,240,200),(214,166,92)],[(224,246,255),(120,170,240)],[(214,255,234),(96,200,156)],[(255,214,214),(222,88,112)],[(255,232,190),(238,128,70)],[(238,224,255),(160,112,246)],[(250,214,184),(176,112,78)]
P={"coin":("crown-coin",Au),"gem":("floating-crystal",Ic),"shop":("swap-bag",M),"collection":("battle-gear",M),"quests":("scroll-unfurled",M),"gift":("present",M),"trophy":("laurels-trophy",Au),"settings":("cog",M),"check":("check-mark",Gr),"lock":("padlock",M),"star":("polar-star",Au),"crown":("jewel-crown",Au),"target":("crosshair",M),"rocket":("silver-bullet",M),"bomb":("fire-bomb",Or),"bolt":("power-lightning",Au),"skull":("crowned-skull",M),"player":("hooded-figure",M),"cloud":("fog",M),"fire":("small-fire",Or),"heart":("mineral-heart",Re),"pin":("position-marker",Vi),"music":("lyre",M),"sound":("hunting-horn",M),"medal1":("star-medal",Br),"medal2":("star-medal",M),"medal3":("star-medal",Au),"house":("castle",M),"friends":("three-friends",M),"clock":("hourglass",M),"chest":("locked-chest",Au),"dice":("rolling-dices",M),"exit":("open-gate",M),"boost":("feathered-wing",Gr),"brake":("anchor",Re),"eye":("third-eye",M),"swap":("cycle",M),"blast":("bright-explosion",Or),"split":("split-arrows",Au),"ghost":("spectre",M),"bounce":("shield-bounces",Gr),"scan":("all-seeing-eye",Ic),"shock":("lightning-storm",Vi),"smoke":("smoke-bomb",M),"scope":("spyglass",Ic),"map":("treasure-map",M),"aura":("aura",Vi),"calendar":("sundial",M),"shield":("shield",M),"cash":("coins",Au),"stats":("tarot-17-the-star",M),"excl":("falling-star",Au),"plus":("star-swirl",M),"info":("open-book",M)}
I=json.load(open(SVG))["icons"]; N=128; html='<body style="margin:0;background:#000;width:%dpx;font-size:0">'%(10*256)
for k,(g,_) in P.items(): html+=f'<svg width=256 height=256 viewBox="-34 -34 580 580" style="color:#fff">{I[g]["body"]}</svg>'
open(O+"/s.html","w").write(html); subprocess.run(["google-chrome","--headless","--no-sandbox","--hide-scrollbars",f"--window-size={2560},{256*((len(P)+9)//10)}",f"--screenshot={O}/s.png",O+"/s.html"],capture_output=True); sheet=np.asarray(Image.open(O+"/s.png").convert("L")).astype(float)/255
out=bytearray(); prev=[]
for i,k in enumerate(names):
    if k in P:
        j=list(P).index(k); a=sheet[j//10*256:j//10*256+256,j%10*256:j%10*256+256]; ol=smooth(.12,.5,nd.gaussian_filter(nd.grey_dilation(a,footprint=np.hypot(*np.mgrid[-9:10,-9:10])<=9),1.5)); y=np.mgrid[0:256,0:256][0]/255; c0,c1=[np.array(c,float) for c in P[k][1]]; rgb=c0+(c1-c0)*smooth(.1,.95,y)[...,None]; L=layer(256,256); over(L,(9,7,16),ol*.92); over(L,rgb,a); pm=np.concatenate([L[...,:3]*L[...,3:],L[...,3:]],-1).reshape(N,2,N,2,4).mean((1,3)); A=pm[...,3]*255; c=np.clip(pm[...,:3]/np.maximum(pm[...,3:],1e-3),0,255)
    else:
        o=i*(96+N*N); p=np.frombuffer(raw[o:o+96],"uint8").reshape(32,3).astype(float); q=np.frombuffer(raw[o+96:o+96+N*N],"uint8").astype(int).reshape(N,N); c=p[q%32]; A=(q//32)*255/7
        if not k.startswith("crate"): g=c@[.3,.59,.11]; t=(g/255)[...,None]; c=np.where(t<.5,np.array([9,7,16])+(np.array([140,124,190])-[9,7,16])*t*2,np.array([140,124,190])+(np.array([250,248,255])-[140,124,190])*(t-.5)*2)
        if k.startswith("mouse"): hot=(p.max(1)-p.min(1)>90)[q%32]; c=np.where(hot[...,None],np.array([255,196,104]),c) # the button that is meant
    rgb=np.where(A[...,None]>1,c,0).clip(0,255).astype("uint8"); q=Image.fromarray(rgb).quantize(32,method=Image.Quantize.MEDIANCUT,dither=0); pal=(q.getpalette()+[0]*96)[:96]; ix=np.asarray(q); lv=np.round(A/255*7).astype("uint8"); ix=np.where(lv==0,0,ix); out+=bytes(pal)+(ix+lv*32).astype("uint8").tobytes(); prev.append(Image.fromarray(np.dstack([np.array(pal,"uint8").reshape(32,3)[ix],(lv.astype(int)*255//7).astype("uint8")]),"RGBA"))
ni,size=b64("Icons",out); open(O+"/Index.luau","w").write(re.sub(r"IconFiles = \d+",f"IconFiles = {ni}",idx).replace("pack_art.py","archive_art.py")); print("icons",size,"chars",ni,"files")
if os.environ.get("PNG"):
    B=Image.new("RGB",(16*90,4*90+10),"#1a1628"); [B.paste(p.resize((80,80),Image.LANCZOS),(i%16*90+5,i//16*90+5),p.resize((80,80),Image.LANCZOS)) for i,p in enumerate(prev)]; B.save(O+"/icons.png")
