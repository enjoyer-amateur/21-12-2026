"""JSON of the GUI -> picture. Same layout rules as Roblox (scale, anchor, UIScale, ZIndex Sibling, lists, grids)."""
import json,sys,os,math,base64,io
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageChops
S=float(os.environ.get('S',1.0)); TOP=int(58*S); W,H=int(1280*S),int(690*S)+TOP
sys.path.insert(0,'/root/hud')
import zstandard as zs
D='/root/w/src/shared/UIArt/'
def parts(n,c): return zs.ZstdDecompressor().decompressobj().decompress(base64.b64decode(''.join(open(f'{D}{n}{i+1}.luau').read().split('return "')[1].split('"')[0] for i in range(c))))
import re
idx=open(D+'Index.luau').read(); names=re.findall(r'"([^"]+)"',idx.split('Icons = {')[1].split('}')[0]); raw=parts('Icons',int(re.search(r'IconFiles = (\d+)',idx)[1])); ICON={}
for i,n in enumerate(names):
    o=i*(96+16384); p=np.frombuffer(raw[o:o+96],'uint8').reshape(32,3); q=np.frombuffer(raw[o+96:o+96+16384],'uint8').astype(int); ICON[n]=Image.fromarray(np.dstack([p[q%32].reshape(128,128,3),(q//32*255//7).reshape(128,128)]).astype('uint8'),'RGBA')
TEX={}; raw=parts('Textures',int(re.search(r'TextureFiles = (\d+)',idx)[1])); o=0
for n,s in re.findall(r'\{ "(\w+)", (\d+) \}',idx): s=int(s); TEX[n]=Image.fromarray(np.frombuffer(raw[o:o+s*s*4],'uint8').reshape(s,s,4).copy(),'RGBA'); o+=s*s*4
FONT={'LuckiestGuy':('/root/hud/fonts/luckiest-guy-400.ttf',),'FredokaOne':('/root/hud/fonts/luckiest-guy-400.ttf',),'12187366657':('/root/hud/fonts/lora-700.ttf',),'12187365769':('/root/hud/fonts/libre-baskerville-700.ttf',),'12187376174':('/root/hud/fonts/teko-700.ttf',),'PermanentMarker':('/root/hud/fonts/permanent-marker-400.ttf',),'Merri':('/root/hud/fonts/special-elite-400.ttf',)}
def font(fam,size):
    p=next((v[0] for k,v in FONT.items() if k in (fam or '')),'/root/hud/fonts/oswald-700.ttf'); from fontTools.ttLib import TTFont
    if p not in font.c: t=TTFont(p); font.c[p]=(t['head'].unitsPerEm/(t['hhea'].ascent-t['hhea'].descent))
    return ImageFont.truetype(p,max(1,size*font.c[p]))
font.c={}
def grad(size,keys,rot,off=(0,0)):
    w,h=size; y,x=np.mgrid[0:h,0:w]+.5; a=math.radians(rot or 0); u,v=(x/w-.5-off[0]),(y/h-.5-off[1]); c,s=math.cos(a),math.sin(a); L=abs(c)*w+abs(s)*h; t=((u*w*c+v*h*s)/L+.5).clip(0,1); k=np.array(keys,float); return [np.interp(t,k[:,0],k[:,i]) for i in range(1,k.shape[1])]
def tint(im,col,al):
    a=np.asarray(im).astype(float); a[...,:3]*=np.array(col)[None,None]; a[...,3]*=al; return Image.fromarray(a.clip(0,255).astype('uint8'),'RGBA')
def slice9(t,w,h,c,sc):
    W0,H0=t.size; l,tp,r,b=c[0],c[1],W0-c[2],H0-c[3]; L,T_,R,B=[max(1,round(v*sc)) for v in(l,tp,r,b)]
    if L+R>w: k=w/(L+R); L,R=int(L*k),int(R*k)
    if T_+B>h: k=h/(T_+B); T_,B=int(T_*k),int(B*k)
    out=Image.new('RGBA',(w,h)); xs=[(0,l,0,L),(l,W0-r,L,w-R),(W0-r,W0,w-R,w)]; ys=[(0,tp,0,T_),(tp,H0-b,T_,h-B),(H0-b,H0,h-B,h)]
    for a0,a1,x0,x1 in xs:
        for b0,b1,y0,y1 in ys:
            if x1>x0 and y1>y0: out.paste(t.crop((int(a0),int(b0),int(a1),int(b1))).resize((x1-x0,y1-y0),Image.LANCZOS),(x0,y0))
    return out
def comp(dst,src,x,y,clip):
    x0,y0,x1,y1=max(x,clip[0],0),max(y,clip[1],0),min(x+src.width,clip[2],W),min(y+src.height,clip[3],H)
    if x1>x0 and y1>y0: dst.alpha_composite(src.crop((x0-x,y0-y,x1-x,y1-y)),(x0,y0))
def rnd(w,h,r): 
    m=Image.new('L',(w*2,h*2),0); ImageDraw.Draw(m).rounded_rectangle([0,0,w*2-1,h*2-1],r*2,fill=255); return m.resize((w,h),Image.LANCZOS)
def kid(n,c): return next((k for k in n['kids'] if k['ClassName']==c),None)
def pos(n,px,py,pw,ph,sc):
    P,Z,A=n['Position'],n['Size'],n['AnchorPoint']; w=Z[0]*pw+Z[1]*sc; h=Z[2]*ph+Z[3]*sc; return px+P[0]*pw+P[1]*sc-A[0]*w,py+P[2]*ph+P[3]*sc-A[1]*h,w,h
def draw(dst,n,px,py,pw,ph,sc,clip,over=None):
    if n['ClassName'] not in('Frame','TextLabel','TextButton','ImageLabel','ScrollingFrame','CanvasGroup','ScreenGui'): return
    if n['ClassName']!='ScreenGui':
        if n.get('Visible') is False: return
        x,y,w,h=over or pos(n,px,py,pw,ph,sc); us=kid(n,'UIScale'); k=us['Scale'] if us else 1
        if k<=0: return
        A=n['AnchorPoint']; x-=A[0]*w*(k-1); y-=A[1]*h*(k-1); w*=k; h*=k; sc=sc*k
    else: x,y,w,h=0,TOP,W,H-TOP
    rot=n.get('Rotation') or 0
    if abs(rot)>.01 and n['ClassName']!='ScreenGui':
        lay=Image.new('RGBA',(W,H)); body(lay,n,x,y,w,h,sc,(0,0,W,H)); lay=lay.rotate(-rot,Image.BICUBIC,center=(x+w/2,y+h/2)); 
        c=Image.new('RGBA',(W,H)); comp(c,lay,0,0,clip); dst.alpha_composite(c); return
    body(dst,n,x,y,w,h,sc,clip)
def body(dst,n,x,y,w,h,sc,clip):
    X,Y,Wi,Hi=round(x),round(y),max(1,round(x+w)-round(x)),max(1,round(y+h)-round(y)); c=n['ClassName']; co=kid(n,'UICorner'); r=0
    if co: q=co['CornerRadius']; r=min(q[0]*min(w,h)+q[1]*sc,min(w,h)/2)
    g=kid(n,'UIGradient'); st=[k for k in n['kids'] if k['ClassName']=='UIStroke']; small=Wi<4000 and Hi<4000
    if c!='ScreenGui' and small:
        for s in st:
            if s.get('Enabled') is not False and s.get('ApplyStrokeMode')!='Contextual' and s.get('Transparency',0)<1:
                t=max(1,round(s['Thickness']*sc)); m=Image.new('L',(Wi+2*t,Hi+2*t),0); m.paste(rnd(Wi+2*t,Hi+2*t,r+t if r else 1),(0,0)); m=ImageChops.subtract(m,Image.fromarray(np.pad(np.asarray(rnd(Wi,Hi,r)),t))); sg=kid(s,'UIGradient'); mm=m.point(lambda v:int(v*(1-s.get('Transparency',0)))); C=grad(m.size,sg['Color'],sg.get('Rotation')) if sg else [np.ones((m.height,m.width))]*3; comp(dst,Image.merge('RGBA',[Image.fromarray((C[i]*s['Color'][i]*255).clip(0,255).astype('uint8')) for i in range(3)]+[mm]),X-t,Y-t,clip)
        ba=1-n.get('BackgroundTransparency',0)
        if ba>0:
            col=np.array(n['BackgroundColor3'],float); m=np.asarray(rnd(Wi,Hi,r)).astype(float)*ba
            if g and c in('Frame','TextButton','ImageLabel','CanvasGroup'):
                C=grad((Wi,Hi),g['Color'],g.get('Rotation'),g.get('Offset') or(0,0)) if g.get('Color') else [np.ones((Hi,Wi))]*3
                if g.get('Transparency'): m=m*(1-grad((Wi,Hi),g['Transparency'],g.get('Rotation'),g.get('Offset') or(0,0))[0])
                a=np.dstack([C[i]*col[i]*255 for i in range(3)]+[m])
            else: a=np.dstack([np.full((Hi,Wi),v*255) for v in col]+[m])
            comp(dst,Image.fromarray(a.clip(0,255).astype('uint8'),'RGBA'),X,Y,clip)
        pic=n.get('pic') or n.get('ImageContent')
        if c=='ImageLabel' and pic and n.get('ImageTransparency',0)<1:
            kind,name=pic.split(':',1); im=None
            if kind=='i': im=ICON.get(name)
            elif kind=='t': im=TEX.get(name)
            elif kind=='x': ww,hh=map(int,open(f'/root/hud/sim/{name}.txt').read().split()); im=Image.frombytes('RGBA',(ww,hh),open(f'/root/hud/sim/{name}.raw','rb').read())
            elif kind=='m': im=mapic(name)
            if im:
                if n.get('ScaleType')=='Tile':
                    ts=max(2,round(n['TileSize'][1]*sc)); t=im.resize((ts,ts),Image.LANCZOS); o=Image.new('RGBA',(Wi,Hi)); [o.paste(t,(a,b)) for a in range(0,Wi,ts) for b in range(0,Hi,ts)]; im=o
                elif n.get('ScaleType')=='Slice': im=slice9(im,Wi,Hi,n['SliceCenter'],n.get('SliceScale',1)*sc)
                elif n.get('ScaleType')=='Fit' : k=min(Wi/im.width,Hi/im.height); t=im.resize((max(1,round(im.width*k)),max(1,round(im.height*k))),Image.LANCZOS); im=Image.new('RGBA',(Wi,Hi)); im.paste(t,((Wi-t.width)//2,(Hi-t.height)//2))
                elif n.get('ScaleType')=='Crop': k=max(Wi/im.width,Hi/im.height); t=im.resize((round(im.width*k)+1,round(im.height*k)+1),Image.LANCZOS); im=t.crop(((t.width-Wi)//2,(t.height-Hi)//2,(t.width-Wi)//2+Wi,(t.height-Hi)//2+Hi))
                elif Wi<3000: im=im.resize((Wi,Hi),Image.LANCZOS)
                im=tint(im,n['ImageColor3'],1-n.get('ImageTransparency',0))
                if g and g.get('Color'): C=grad((Wi,Hi),g['Color'],g.get('Rotation')); a=np.asarray(im).astype(float); [a.__setitem__((...,i),a[...,i]*C[i]) for i in range(3)]; im=Image.fromarray(a.astype('uint8'),'RGBA')
                if r: im.putalpha(ImageChops.multiply(im.getchannel('A'),rnd(Wi,Hi,r)))
                comp(dst,im,X,Y,clip)
        if c in('TextLabel','TextButton') and n.get('Text'):
            text(dst,n,x,y,w,h,sc,clip,g,st)
    if n.get('ClipsDescendants'): clip=(max(clip[0],X),max(clip[1],Y),min(clip[2],X+Wi),min(clip[3],Y+Hi))
    pad=kid(n,'UIPadding'); cx,cy,cw,ch=x,y,w,h
    if pad: g_=lambda k:(pad.get(k) or[0,0])[1]*sc; cx+=g_('PaddingLeft'); cy+=g_('PaddingTop'); cw-=g_('PaddingLeft')+g_('PaddingRight'); ch-=g_('PaddingTop')+g_('PaddingBottom')
    ks=[k for k in n['kids'] if 'ZIndex' in k]; lst,grd=kid(n,'UIListLayout'),kid(n,'UIGridLayout'); places={}
    if lst or grd:
        vis=sorted([k for k in ks if k.get('Visible') is not False],key=lambda k:(k.get('LayoutOrder') or 0,k['serial']))
        if grd:
            cs,cp=grd['CellSize'],grd.get('CellPadding') or[0,5,0,5]; gx,gy=cx,cy
            for k in vis:
                if gx+cs[1]*sc>cx+cw+1: gx=cx; gy+=(cs[3]+cp[3])*sc
                places[k['serial']]=(gx,gy,cs[1]*sc,cs[3]*sc); gx+=(cs[1]+cp[1])*sc
        else:
            hor=lst.get('FillDirection')=='Horizontal'; gap=(lst.get('Padding') or[0,0])[1]*sc; sz=[(auto(k,cw,ch,sc)) for k in vis]; tot=sum(s[0 if hor else 1] for s in sz)+gap*(len(sz)-1); cen=lst.get('HorizontalAlignment')=='Center'; q=(cx+(cw-tot)/2 if cen else cx) if hor else cy
            for k,s in zip(vis,sz):
                if hor: places[k['serial']]=(q,cy+(ch-s[1])/2 if lst.get('VerticalAlignment')=='Center' else cy,*s); q+=s[0]+gap
                else: places[k['serial']]=(cx+(cw-s[0])/2 if cen else cx,q,*s); q+=s[1]+gap
    for k in sorted(ks,key=lambda k:k['ZIndex']): draw(dst,k,cx,cy,cw,ch,sc,clip,places.get(k['serial']))
def auto(k,cw,ch,sc):
    Z=k['Size']; w,h=Z[0]*cw+Z[1]*sc,Z[2]*ch+Z[3]*sc
    if k.get('AutomaticSize')=='X': l=[c for c in k['kids'] if 'ZIndex' in c]; w=sum(c['Size'][1]*sc for c in l)+20*sc*(len(l)-1)+26*sc
    return w,h
def text(dst,n,x,y,w,h,sc,clip,g,st):
    F=font(n.get('FontFace'),n['TextSize']*sc); s=n['Text']; s=s[0] if isinstance(s,list) else str(s); tw=F.getlength(s); ax=n.get('TextXAlignment') or 'Center'
    if n.get('TextTruncate')=='AtEnd' and tw>w:
        while s and F.getlength(s+'...')>w: s=s[:-1]
        s+='...'; tw=F.getlength(s)
    if n.get('TextWrapped') and tw>w: s=s
    tx=x if ax=='Left' else x+w-tw if ax=='Right' else x+(w-tw)/2; asc,desc=F.getmetrics(); ty=y+h/2-(asc+desc)/2
    sk=next((k for k in st if k.get('ApplyStrokeMode')=='Contextual'),None); t=sk['Thickness']*sc if sk else 0; sa=int(255*(1-(sk or {}).get('Transparency',0))); col=tuple(int(255*v) for v in n.get('TextColor3',[0,0,0])); P=8
    im=Image.new('RGBA',(int(tw)+2*P+8,int(asc+desc)+2*P)); d=ImageDraw.Draw(im); o=(P+(tx%1),P+(ty%1))
    if g and g.get('Color'):
        if t: d.text(o,s,font=F,fill=(7,6,12,sa),stroke_width=t,stroke_fill=(7,6,12,sa))
        m=Image.new('L',im.size,0); ImageDraw.Draw(m).text(o,s,font=F,fill=255); full=Image.new('L',(im.width,im.height)); hh=max(1,round(h)); C=grad((im.width,hh),g['Color'],g.get('Rotation')); off=int(y-ty)+P; a=np.zeros((im.height,im.width,4)); ys=np.clip(np.arange(im.height)-off,0,hh-1); 
        for i in range(3): a[...,i]=C[i][ys]*col[i]
        a[...,3]=np.asarray(m); im.alpha_composite(Image.fromarray(a.astype('uint8'),'RGBA'))
    else: d.text(o,s,font=F,fill=col+(255,),stroke_width=t,stroke_fill=(7,6,12,sa))
    comp(dst,im,int(tx)-P,int(ty)-P,clip)
MAPS={}
def mapic(n):
    im=Image.new('RGBA',(320,180),(70,74,66,255)); return im
def bg(kind):
    y,x=np.mgrid[0:H,0:W]; t=y/H; rng=np.random.default_rng(2); from scipy import ndimage as nd
    f=nd.gaussian_filter(rng.random((H,W)),40*S); f=(f-f.min())/np.ptp(f); a=np.dstack([(52+22*t+34*f),(48+20*t+30*f),(72+14*t+34*f)] if kind=='lobby' else [(66+20*t+40*f),(70+14*t+40*f),(76+42*f)]); return Image.fromarray(a.clip(0,255).astype('uint8')).convert('RGBA')
if __name__=='__main__':
    for sc in sys.argv[1:]:
        n=json.load(open(f'/root/hud/sim/{sc}.json')); im=bg('lobby' if sc.startswith(('lobby','vote','win')) else 'm'); draw(im,n,0,0,W,H,S,(0,0,W,H)); im.convert('RGB').save(f'/root/hud/sim/{sc}.png'); print(sc)
