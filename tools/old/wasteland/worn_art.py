"""Draws the worn pictures of the HUD (metal, chipped paint, tape, bolts, cracked glass) and packs them into Shared/UIArt/Worn*.luau.
Run: OUT=<folder of UIArt> python3 worn_art.py   Every picture: 64 colours, then one byte colour number for every pixel, then one byte opacity for every pixel."""
import base64,os
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
from scipy import ndimage as nd
import zstandard as zs
O=os.environ.get("OUT","out"); os.makedirs(O,exist_ok=True)
R=np.random.default_rng(30)
def noise(h,w,cell,seed,octs=4,gain=.5): # seamless
    r=np.random.default_rng(seed); s=np.zeros((h,w)); a=1; t=0
    for o in range(octs):
        gy,gx=max(2,round(h/cell*2**o)),max(2,round(w/cell*2**o)); g=r.random((gy,gx))
        s+=a*nd.zoom(np.tile(g,(3,3)),(h/gy,w/gx),order=3,mode="grid-wrap",grid_mode=True)[h:2*h,w:2*w]; t+=a; a*=gain
    s/=t; return (s-s.min())/(s.max()-s.min())
def smooth(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def layer(h,w): return np.zeros((h,w,4))
def over(dst,rgb,al): # rgb 0..255, straight alpha
    rgb=np.array(rgb,float); rgb=np.broadcast_to(rgb,dst.shape[:2]+(3,)); a0=dst[...,3]; a=al+a0*(1-al)
    dst[...,:3]=np.where(a[...,None]>1e-4,(rgb*al[...,None]+dst[...,:3]*(a0*(1-al))[...,None])/np.maximum(a,1e-4)[...,None],dst[...,:3]); dst[...,3]=a; return dst
def lines(h,w,n,seed,lo,hi,ang,spread,width=1): # seamless scratches
    r=np.random.default_rng(seed); S=3; im=Image.new("L",(w*S,h*S),0); d=ImageDraw.Draw(im)
    for _ in range(n):
        x,y=r.random()*w,r.random()*h; L=r.uniform(lo,hi); a=np.radians(ang+r.normal()*spread); q=int(r.integers(70,255)); dx,dy=np.cos(a)*L,np.sin(a)*L
        for ox in(-w,0,w):
            for oy in(-h,0,h): d.line([((x+ox)*S,(y+oy)*S),((x+dx+ox)*S,(y+dy+oy)*S)],fill=q,width=max(1,int(width*S*r.uniform(.5,1.2))))
    return np.asarray(im.resize((w,h),Image.LANCZOS))/255
RUST=(122,58,24); RUST2=(168,88,36); DARK=(10,10,8); PALE=(214,204,182)
T={}
def metal(n=256): # over dark plates: stains, fine scratches, a breath of rust
    L=layer(n,n); a,b=noise(n,n,90,1),noise(n,n,22,2,3); over(L,DARK,.42*smooth(.45,.85,a)); over(L,PALE,.10*smooth(.55,.9,1-a)*b)
    ru=smooth(.62,.78,noise(n,n,64,3,5,.62)); over(L,np.where((b>.5)[...,None],RUST,(84,42,22)),.5*ru*(.4+.6*b))
    over(L,PALE,.26*lines(n,n,46,4,14,80,-24,16,.7)); over(L,DARK,.5*lines(n,n,26,5,10,60,-30,40,.8)); over(L,PALE,.06*noise(n,n,3,6,2)); return L
def chips(n=256,s0=0): # over painted plates: flaked paint with dark steel and rust below. Three of them, so cards next to each other differ
    L=layer(n,n); a=noise(n,n,56,11+s0,6,.62); a+=.735-np.quantile(a,.955); f=noise(n,n,120,12+s0,3); over(L,DARK,.30*smooth(.5,.95,f)); over(L,PALE,.14*smooth(.6,.95,1-f))
    m=a+.04*(f-.5); hole=smooth(.735,.755,m); rim=smooth(.70,.74,m)*(1-hole); over(L,(236,226,204),.34*rim); over(L,np.where((noise(n,n,14,13+s0,2)>.52)[...,None],(70,40,24),(38,33,28)),.93*hole)
    s=noise(n,n,9,14+s0,2); over(L,(52,40,30),.85*smooth(.86,.9,s)*smooth(.35,.6,a)); over(L,PALE,.30*lines(n,n,30,15+s0,14,90,-18,20,.8)); over(L,DARK,.45*lines(n,n,26,16+s0,12,70,-28,30,.8))
    over(L,DARK,.12*noise(n,n,3,17,2)); return L
def edge(n=128): # 9-slice frame (54 px corners): bent rim, worn bright where hands touched it, rust creeping in from the edge
    y,x=np.mgrid[0:n,0:n]+.5; d=np.minimum(np.minimum(x,n-x),np.minimum(y,n-y)); L=layer(n,n)
    k=np.clip((np.maximum(abs(x-n/2),abs(y-n/2))*0+np.minimum(abs(x-n/2),abs(y-n/2))-9)/14,0,1) # 0 in the stretched part: there only the distance counts
    w1,w2=noise(n,n,30,21,5,.6),noise(n,n,10,22,3); w1=.5+(w1-.5)*k; w2=.5+(w2-.5)*k
    over(L,DARK,.60*np.clip(1-d/(24+18*(w1-.5)),0,1)**1.5)
    over(L,RUST,.62*smooth(.0,.35,.62-d/(18+44*np.clip(w1-.5,0,1)))*(.35+.65*w2)*(.5+.5*k))
    over(L,DARK,.75*smooth(9,7.5,d)*(d>4.5))
    over(L,(112,104,88),.80*smooth(5.0,4.0,d)*(d>.9)); over(L,(206,192,162),.85*smooth(.56,.72,w1)*k*smooth(5.0,3.6,d)*(d>.9)); over(L,(18,15,12),.95*smooth(.60,.68,w2+.25*(w1-.5))*(d<6.5)*k); return L
def bolt(n=48):
    S=6; m=n*S; y,x=(np.mgrid[0:m,0:m]+.5)/S-n/2; r=np.hypot(x,y); L=layer(m,m)
    over(L,DARK,.75*np.clip(1-(np.hypot(x,y-1.5)-13)/7,0,1)*(r>0)); lit=np.clip(.5-(x+y*1.4)/34,0,1); g=70+110*lit; over(L,np.stack([g*1.02,g*.95,g*.82],-1),smooth(14.5,13.8,r)*1.)
    over(L,DARK,.5*smooth(10.2,11,r)*smooth(12.4,11.6,r)); a=np.radians(-34); u,v=x*np.cos(a)+y*np.sin(a),-x*np.sin(a)+y*np.cos(a); over(L,(16,14,11),.95*smooth(2.1,1.5,abs(v))*smooth(10.5,10,abs(u))); over(L,PALE,.4*smooth(1,.4,abs(v-2.6))*smooth(9.5,9,abs(u)))
    ru=noise(m,m,60,31,4); over(L,RUST2,.55*smooth(.55,.75,ru)*smooth(14.5,13.8,r)); return down(L,S)
def down(L,S):
    h,w=L.shape[0]//S,L.shape[1]//S; p=np.concatenate([L[...,:3]*L[...,3:],L[...,3:]],-1).reshape(h,S,w,S,4).mean((1,3)); p[...,:3]/=np.maximum(p[...,3:],1e-4); return p
def tape(w=256,h=64): # masking tape, torn at both ends. 9-slice: 40 px left and right
    r=np.random.default_rng(41); y,x=np.mgrid[0:h,0:w]+.5; l=nd.gaussian_filter1d(r.uniform(0,1,h),.8); e=nd.gaussian_filter1d(r.uniform(0,1,h),.8); l=4+16*(l-l.min())/np.ptp(l); e=4+16*(e-e.min())/np.ptp(e)
    body=smooth(-.6,.6,x-l[:,None])*smooth(-.6,.6,(w-x)-e[:,None])*smooth(3,4.2,y)*smooth(3,4.2,h-y); n1,n2=noise(h,w,50,42,4),noise(h,w,7,43,2); k=np.clip((40-np.minimum(x,w-x))/26,0,1)
    n1=n1*k+np.mean(n1,1,keepdims=True)*(1-k); n2=n2*k+np.mean(n2,1,keepdims=True)*(1-k); sh=.80+.16*n1+.06*n2; col=np.stack([206*sh,190*sh,150*sh],-1); L=layer(h,w); over(L,DARK,.45*nd.gaussian_filter(np.roll(body,2,0),1.8)); over(L,col,body*.97)
    over(L,(92,66,40),body*.45*smooth(.55,.9,n1)); over(L,(70,56,40),body*.5*np.clip(1-np.minimum(y-3,h-3-y)/6,0,1)); return L
def hazard(n=64):
    S=4; m=n*S; y,x=np.mgrid[0:m,0:m]/S; s=((x+y)%(n/2))/(n/2); t=smooth(.0,.03,s)*smooth(.52,.49,s); L=layer(m,m); over(L,(14,13,11),np.full((m,m),.94)); over(L,(214,150,42),t); L=down(L,S)
    a=noise(n,n,20,51,5,.65); over(L,(26,22,18),.9*smooth(.6,.66,a)); over(L,DARK,.35*noise(n,n,30,52,3)); return L
def glass(n=256): # over the minimap: dirt at the rim, cracks from one corner, marks like a compass
    S=3; m=n*S; r=np.random.default_rng(64); im=Image.new("L",(m,m),0); d=ImageDraw.Draw(im); sh=Image.new("L",(m,m),0); e=ImageDraw.Draw(sh); cx,cy=n*.865,n*.80
    rays=[]; 
    for i in range(9):
        a=i/9*2*np.pi+r.normal()*.18; L=r.uniform(26,62) if i not in(4,5,6) else r.uniform(84,132); p=[(cx,cy)]; t=0
        while t<L: s=r.uniform(7,15); t+=s; a+=r.normal()*.13; p.append((p[-1][0]+np.cos(a)*s,p[-1][1]+np.sin(a)*s))
        rays.append(p)
        for j in range(len(p)-1):
            q=int(255*(1-j/len(p))**.7); d.line([tuple(np.array(p[j])*S),tuple(np.array(p[j+1])*S)],fill=max(q,60),width=max(2,int(S*(1.25-.7*j/len(p))))); e.line([(p[j][0]*S+S,p[j][1]*S+S),(p[j+1][0]*S+S,p[j+1][1]*S+S)],fill=max(q,60),width=S)
    for ring in(1,):
        for i in range(9):
            A,B=rays[i],rays[(i+1)%9]
            if len(A)>ring and len(B)>ring and i in(0,2,3,7): d.line([tuple(np.array(A[ring])*S),tuple(np.array(B[ring])*S)],fill=170,width=2)
    g=lambda i:np.asarray(i.resize((n,n),Image.LANCZOS))/255
    y,x=np.mgrid[0:n,0:n]+.5; D=np.minimum(np.minimum(x,n-x),np.minimum(y,n-y)); L=layer(n,n); w=noise(n,n,70,61,4); over(L,DARK,.78*np.clip(1-D/(30+34*w),0,1)**1.35); over(L,PALE,.07*smooth(.5,.9,noise(n,n,90,62,4)))
    over(L,PALE,.13*lines(n,n,16,63,20,90,-40,14,.6)); over(L,DARK,.55*g(sh)); over(L,(226,226,206),.80*g(im))
    for i in range(1,16):
        p=i*n/16; big=i%4==0; ln=9 if big else 5
        for o in((abs(x-p)<.8)&(y>3)&(y<3+ln),(abs(x-p)<.8)&(n-y>3)&(n-y<3+ln),(abs(y-p)<.8)&(x>3)&(x<3+ln),(abs(y-p)<.8)&(n-x>3)&(n-x<3+ln)): over(L,(226,196,120),o*(.75 if big else .45))
    return L
def shell(w=32,h=64): # a cartridge, white: the UI gives it the colour of the team
    S=6; H,W=h*S,w*S; y,x=np.mgrid[0:H,0:W]/S; u=abs(x-w/2); L=layer(H,W); half=np.where(y<24,8.2*np.sqrt(np.clip((y-3)/21,0,1))*.92,np.where(y<30,7.5+(y-24)/6*2.2,np.where(y<54,9.8,np.where(y<56.5,8,10.8)))); half=np.where((y<3)|(y>61),-9,half)
    o=smooth(-.4,.4,half+2.1-u)*((y>0)); o=nd.grey_dilation(smooth(-.2,.2,half-u),size=(int(3*S),1)); o=np.maximum(o,smooth(-.3,.3,half+1.8-u)*(half>0)); over(L,(8,8,7),o*.95)
    g=.62+.38*np.clip(1-((x-w/2+3.2)/8)**2,0,1)-.3*np.clip((x-w/2)/10,0,1); g=np.where((y>23.4)&(y<24.6)|(y>54)&(y<56.5),g*.45,g); g=np.where(y<24,g*.86,g); over(L,np.stack([255*g]*3,-1),smooth(-.3,.3,half-u)); return down(L,S)
def wear(n=256): # scratches and flakes in the colour of the plate, lies over letters painted on it
    a=noise(n,n,34,71,6,.68); al=np.maximum(smooth(.66,.70,a),.9*lines(n,n,60,72,10,60,-20,24,1.0)); al=np.maximum(al,.8*smooth(.80,.84,noise(n,n,7,73,2))); L=layer(n,n); over(L,(255,255,255),al); return L
for k,f in dict(metal=metal,chips=chips,chips2=lambda:chips(s0=100),chips3=lambda:chips(s0=203),edge=edge,bolt=bolt,tape=tape,hazard=hazard,glass=glass,shell=shell,wear=wear).items(): T[k]=f()
blob=bytearray(); meta=[]
for k,L in T.items():
    h,w=L.shape[:2]; A=np.clip(L[...,3],0,1); rgb=np.clip(L[...,:3],0,255).astype("uint8"); lv=(np.round(A*42)*6).clip(0,255); lv=np.where(A>.985,255,lv).astype("uint8")
    vis=rgb[lv>0].reshape(1,-1,3); pal=Image.fromarray(vis).quantize(64,method=Image.Quantize.MEDIANCUT); q=np.asarray(Image.fromarray(rgb).quantize(palette=pal,dither=0)); P=(pal.getpalette()+[0]*192)[:192]; q=np.where(lv==0,0,q)
    blob+=bytes(P)+q.astype("uint8").tobytes()+lv.tobytes(); meta.append((k,w,h)); c=np.array(P,"uint8").reshape(64,3)[q]; Image.fromarray(np.dstack([c,lv]),"RGBA").save(f"{O}/w_{k}.png") if os.environ.get("PNG") else None
b=base64.b64encode(zs.ZstdCompressor(level=22).compress(bytes(blob))).decode(); parts=[b[i:i+90000] for i in range(0,len(b),90000)]
for i,p in enumerate(parts): open(f"{O}/Worn{i+1}.luau","w").write(f'-- Made by tools/ui/worn_art.py\nreturn "{p}"\n')
open(f"{O}/WornIndex.luau","w").write("-- Made by tools/ui/worn_art.py\nreturn {\n\tFiles = %d,\n\tPictures = { "%len(parts)+", ".join(f'{{ "{k}", {w}, {h} }}' for k,w,h in meta)+" },\n}\n")
print(len(b),"chars",len(parts),"files",meta)
