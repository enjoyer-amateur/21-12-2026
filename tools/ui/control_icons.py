"""Draws the icons of the controls (same look as the icon pack: thick black edge, two tones, light on top) and adds them to the packed icons.
in: IN folder with Icons1/2 + Index, out: OUT folder"""
import cairocffi as C, math, os, re, base64, zstandard, numpy as np
from PIL import Image
IN=os.environ.get('IN','.'); OUT=os.environ.get('OUT','out'); os.makedirs(OUT,exist_ok=True); N=128; S=256
h=lambda c:[int(c[i:i+2],16)/255 for i in(0,2,4)]
class D:
    def __init__(s): s.s=C.ImageSurface(C.FORMAT_ARGB32,S,S); s.c=C.Context(s.s); s.c.scale(S/100); s.c.set_line_join(C.LINE_JOIN_ROUND); s.c.set_line_cap(C.LINE_CAP_ROUND)
    def shape(s,f,a,b=None,w=6,y0=10,y1=90):
        c=s.c; c.new_path(); f(c); c.set_source_rgb(0,0,0); c.set_line_width(w*2); c.stroke_preserve(); g=C.LinearGradient(0,y0,0,y1); g.add_color_stop_rgb(0,*h(a)); g.add_color_stop_rgb(1,*h(b or a)); c.set_source(g); c.fill()
    def shade(s,f,col,al):
        c=s.c; c.new_path(); f(c); c.set_source_rgba(*h(col),al); c.fill()
    def line(s,f,col,w,edge=5):
        c=s.c; c.new_path(); f(c); c.set_source_rgb(0,0,0); c.set_line_width(w+2*edge); c.stroke_preserve(); c.set_source_rgb(*h(col)); c.set_line_width(w); c.stroke()
    def img(s): a=np.frombuffer(s.s.get_data(),np.uint8).reshape(S,S,4)[...,[2,1,0,3]].copy(); al=np.maximum(a[...,3:],1)/255; a[...,:3]=np.clip(a[...,:3]/al,0,255); return Image.fromarray(a,'RGBA')
def rr(x,y,w,hh,r): return lambda c:(c.new_sub_path(),c.arc(x+w-r,y+r,r,-math.pi/2,0),c.arc(x+w-r,y+hh-r,r,0,math.pi/2),c.arc(x+r,y+hh-r,r,math.pi/2,math.pi),c.arc(x+r,y+r,r,math.pi,1.5*math.pi),c.close_path())
def poly(*p): return lambda c:([ (c.move_to if i==0 else c.line_to)(*q) for i,q in enumerate(p)],c.close_path())
def circ(x,y,r): return lambda c:(c.new_sub_path(),c.arc(x,y,r,0,2*math.pi),c.close_path())
def seg(*p): return lambda c:[(c.move_to if i==0 else c.line_to)(*q) for i,q in enumerate(p)]
def mouse(side):
    d=D(); b=rr(24,9,52,82,26); d.shape(b,'ffffff','b9c2dc'); c=d.c; c.save(); c.new_path(); b(c); c.clip()
    for q,x in(('l',20),('r',50)):
        if side==q: c.rectangle(x,0,30,44); g=C.LinearGradient(0,9,0,44); g.add_color_stop_rgb(0,*h('ffe45c')); g.add_color_stop_rgb(1,*h('ff9a00')); c.set_source(g); c.fill()
    c.set_source_rgb(0,0,0); c.set_line_width(5); c.move_to(20,44); c.line_to(80,44); c.move_to(50,0); c.line_to(50,44); c.stroke(); c.restore(); d.shape(rr(45,20,10,18,5),'ffe45c' if side=='move' else '5b6480',w=3)
    if side=='move':
        d=D(); d.shape(rr(33,24,34,52,17),'ffffff','b9c2dc',5); d.line(seg((50,30),(50,42)),'5b6480',4,0)
        for p in(((50,2),(61,15),(39,15)),((50,98),(61,85),(39,85)),((2,50),(18,39),(18,61)),((98,50),(82,39),(82,61))): d.shape(poly(*p),'ffe45c','ff9a00',4)
    return d.img()
def scope():
    d=D(); d.shape(circ(50,50,40),'5b6480','2b3145'); d.shape(circ(50,50,28),'9be8ff','2f9be0',4); d.shade(lambda c:(c.arc(50,50,26,math.pi*1.05,math.pi*1.62),c.line_to(50,50)),'ffffff',.35)
    for a in range(4): q=a*math.pi/2; d.line(seg((50+math.cos(q)*9,50+math.sin(q)*9),(50+math.cos(q)*40,50+math.sin(q)*40)),'ffffff',4,2.5)
    d.shape(circ(50,50,4),'ff3b4e',w=2.5); return d.img()
def mapi():
    d=D(); P=[(8,24),(36,12),(64,24),(92,12),(92,76),(64,88),(36,76),(8,88)]; d.shape(poly(*P),'fff3c9','f0cf86')
    d.shade(poly((36,12),(64,24),(64,88),(36,76)),'d99c3c',.38); d.shade(poly((10,62),(36,50),(36,75),(10,86)),'5fb45a',.9); d.shade(poly((64,60),(91,44),(91,75),(64,86)),'5fb45a',.9); d.shade(poly((36,34),(64,44),(64,56),(36,46)),'3c9be0',.95); d.shade(poly((10,40),(36,34),(36,46),(10,52)),'5cb6f0',.95)
    d.line(seg((36,14),(36,75)),'000000',2.2,0); d.line(seg((64,25),(64,87)),'000000',2.2,0); c=d.c
    d.shape(lambda c:(c.move_to(62,58),c.curve_to(44,36,44,14,62,14),c.curve_to(80,14,80,36,62,58),c.close_path()),'ff6b7d','e0173f',4,14,58); d.shape(circ(62,31,6),'ffffff',w=0.1); return d.img()
def exiti():
    d=D(); d.shape(rr(12,10,46,80,5),'c98b52','8a5526'); d.shade(rr(20,18,30,28,3),'6d3f18',.45); d.shade(rr(20,53,30,28,3),'6d3f18',.45); d.shape(circ(49,51,3.5),'ffe45c',w=2)
    d.shape(poly((52,40),(70,40),(70,25),(95,50),(70,75),(70,60),(52,60)),'8cff6b','1fb52e',5,25,75); return d.img()
def chev(up,a,b):
    d=D(); f=(lambda p:p) if up else (lambda p:[(x,100-y) for x,y in p])
    for y in(38,0): d.shape(poly(*[(50+(x-50)*.9,50+(v-53)*.86) for x,v in f([(50,8+y),(90,42+y),(90,60+y),(50,28+y),(10,60+y),(10,42+y)])]),a,b,6)
    return d.img()
def turn(left):
    d=D(); m=(lambda x:x) if left else (lambda x:100-x)
    P=[(m(6),46),(m(38),14),(m(38),32)]
    def f(c):
        c.move_to(m(6),44); c.line_to(m(40),12); c.line_to(m(40),30); c.curve_to(m(76),30,m(94),52,m(92),90); c.curve_to(m(80),64,m(62),58,m(40),58); c.line_to(m(40),76); c.close_path()
    d.shape(f,'6fd2ff','1d5fe0'); return d.img()
def eye():
    d=D(); d.shape(lambda c:(c.move_to(4,50),c.curve_to(26,12,74,12,96,50),c.curve_to(74,88,26,88,4,50),c.close_path()),'ffffff','d5dbee'); d.shape(circ(50,50,20),'5ce1ff','1f7bff',4,30,70); d.shape(circ(50,50,8),'14151c',w=1); d.shape(circ(57,42,4.5),'ffffff',w=.1); return d.img()
def swap():
    d=D(); d.shape(poly((36,12),(36,26),(92,26),(92,42),(36,42),(36,56),(8,34)),'8cff6b','1fb52e',5,10,56); d.shape(poly((64,46),(64,60),(8,60),(8,76),(64,76),(64,90),(92,68)),'6fd2ff','1d5fe0',5,46,90); return d.img()
def hand():
    d=D(); d.shape(lambda c:(c.move_to(34,58),c.line_to(34,16),c.curve_to(34,6,48,6,48,16),c.line_to(48,42),c.curve_to(50,34,61,35,61,44),c.curve_to(64,37,74,39,74,48),c.curve_to(78,43,87,45,87,54),c.line_to(87,68),c.curve_to(87,88,74,94,60,94),c.curve_to(44,94,38,88,30,76),c.line_to(14,56),c.curve_to(10,46,20,42,26,49),c.close_path()),'ffe0b8','f0b070')
    for x,y in((48,42),(61,46),(74,50)): d.line(seg((x,y),(x,y+14)),'000000',3.5,0)
    return d.img()
def jump():
    d=D(); d.shape(poly((50,6),(80,38),(62,38),(62,62),(38,62),(38,38),(20,38)),'ffe45c','ff9a00',6,6,62); d.shape(rr(14,74,72,14,7),'d6d9e6','7d8298',5,74,88); return d.img()
def walk():
    d=D()
    for a in range(4):
        q=math.radians(a*90); R=lambda x,y:(50+(x-50)*math.cos(q)-(y-50)*math.sin(q),50+(x-50)*math.sin(q)+(y-50)*math.cos(q)); d.shape(poly(*[R(*p) for p in((50,5),(69,27),(57,27),(57,42),(43,42),(43,27),(31,27))]),'ffffff','b9c2dc',5)
    d.shape(circ(50,50,8),'ffe45c','ff9a00',4); return d.img()
def split():
    d=D()
    for p in(((50,60),(18,26)),((50,60),(82,26)),((50,92),(50,22))): d.line(seg(*p),'ffb52e',9,5)
    for x,y,q in((16,22,-42),(84,22,42),(50,16,0)):
        c=d.c; c.save(); c.translate(x,y); c.rotate(math.radians(q)); d.shape(lambda c:(c.move_to(0,-15),c.curve_to(10,-6,10,4,10,13),c.line_to(-10,13),c.curve_to(-10,4,-10,-6,0,-15),c.close_path()),'fff3b0','ff9a00',4.5,-15,13); c.restore()
    return d.img()
def ghost():
    d=D(); d.shape(lambda c:(c.move_to(16,90),c.line_to(16,46),c.curve_to(16,0,84,0,84,46),c.line_to(84,90),c.line_to(70,78),c.line_to(59,91),c.line_to(50,79),c.line_to(41,91),c.line_to(30,78),c.close_path()),'ffffff','b4bfe6'); d.shape(circ(37,44,7),'1b1e2a',w=.1); d.shape(circ(63,44,7),'1b1e2a',w=.1); d.shape(circ(39.5,41,2.4),'ffffff',w=.1); d.shape(circ(65.5,41,2.4),'ffffff',w=.1); return d.img()
def bounce():
    d=D(); d.shape(rr(6,76,88,16,6),'d6d9e6','7d8298',5,76,92); d.line(seg((12,20),(44,68)),'5fe04a',10,5); d.shape(poly((94,10),(94,44),(83,35),(54,72),(41,62),(70,25),(60,16)),'b6ff9a','1fa32e',5,10,72); return d.img()
def scan():
    d=D(); d.shape(circ(50,50,42),'2f7fe0','14357a'); 
    for r in(28,14): c=d.c; c.new_path(); c.arc(50,50,r,0,7); c.set_source_rgba(*h('8be8ff'),.75); c.set_line_width(3.5); c.stroke()
    d.shade(lambda c:(c.move_to(50,50),c.arc(50,50,41,-1.45,-.55),c.close_path()),'9ff6ff',.85); d.line(seg((50,50),(50+41*math.cos(-.55),50+41*math.sin(-.55))),'ffffff',3.5,0); d.shape(circ(32,38,6.5),'ff5a6b',w=3); d.shape(circ(64,68,6.5),'ff5a6b',w=3); d.shape(circ(50,50,4),'ffffff',w=.1); return d.img()
def shock():
    d=D(); 
    for a in range(3): q=a*2.094+.5; c=d.c; c.new_path(); c.arc(50,50,42,q,q+1.35); c.set_source_rgb(0,0,0); c.set_line_width(17); c.stroke_preserve(); c.set_source_rgb(*h('b56bff')); c.set_line_width(7); c.stroke()
    d.shape(poly((58,8),(28,54),(47,54),(40,92),(74,42),(54,42)),'fff6a8','ffb400',5.5,8,92); return d.img()
def best(rgb,A,k=32):
    """32 colours that keep the bright ones: k-means, rare strong colours count more"""
    import cv2; f=rgb.reshape(-1,3).astype(np.float32); m=A.reshape(-1)>100; p=f[m]; w=np.unique((p//10).astype(int),axis=0,return_index=True)[1]; t=np.concatenate([p[::4],np.repeat(p[w],4,0)]); cv2.setRNGSeed(3); _,_,c=cv2.kmeans(t,k,None,(3,60,.3),4,cv2.KMEANS_PP_CENTERS); d=((f[:,None]-c[None])**2).sum(2).argmin(1); return [int(v) for v in np.clip(np.round(c),0,255).reshape(-1)],d.reshape(rgb.shape[:2]).astype('uint8')
DROP=('walk','jump','hand','turn_left','turn_right','mouse_move')
NEW=dict(mouse_left=mouse('l'),mouse_right=mouse('r'),exit=exiti(),boost=chev(True,'8cff6b','1fb52e'),brake=chev(False,'ff9b7a','e0173f'),eye=eye(),swap=swap())
import skill_icons; NEW.update(skill_icons.NEW)
rd=lambda f:re.search(r'return "(.*)"',open(f'{IN}/{f}.luau').read(),re.S)[1]; ix=open(IN+'/Index.luau').read(); names=re.findall(r'"([^"]+)"',re.search(r'Icons = \{(.*?)\}',ix)[1]); k=int(re.search(r'IconFiles = (\d+)',ix)[1])
raw=bytearray(zstandard.ZstdDecompressor().decompress(base64.b64decode(''.join(rd(f'Icons{i+1}') for i in range(k))),max_output_size=10**8)); L=96+N*N; assert len(raw)==L*len(names)
keep=[(n,bytes(raw[i*L:(i+1)*L])) for i,n in enumerate(names) if n not in NEW and n not in DROP]; blob=bytearray(b''.join(b for _,b in keep)); names=[n for n,_ in keep]
for n,im in NEW.items():
    a=np.asarray(im).astype(float); al=a[...,3:]/255; a[...,:3]*=al; p=np.stack([np.asarray(Image.fromarray(a[...,c].astype('float32')).resize((N,N),Image.LANCZOS)) for c in range(4)],-1); A=np.clip(p[...,3],0,255); rgb=np.where(A[...,None]>1,p[...,:3]/np.maximum(A[...,None]/255,1e-3),0).clip(0,255).astype('uint8')
    pal,idx=best(rgb,A); lv=np.round(A/255*7).astype('uint8'); idx=np.where(lv==0,0,idx); blob+=bytes(pal)+(idx+lv*32).astype('uint8').tobytes(); names.append(n)
assert len(names)<=64; b=base64.b64encode(zstandard.ZstdCompressor(level=22).compress(bytes(blob))).decode(); P=[b[i:i+90000] for i in range(0,len(b),90000)]
for i,p in enumerate(P): open(f'{OUT}/Icons{i+1}.luau','w').write(f'-- Made by tools/ui/pack_art.py and control_icons.py\nreturn "{p}"\n')
ix=re.sub(r'Icons = \{.*?\}','Icons = { '+', '.join(f'"{n}"' for n in names)+' }',ix,count=1); ix=re.sub(r'IconFiles = \d+',f'IconFiles = {len(P)}',ix); open(OUT+'/Index.luau','w').write(ix); print(len(names),len(P))
W=Image.new('RGB',(8*120,2*120),'#2b3a55')
for i,im in enumerate(NEW.values()): t=im.resize((100,100),Image.LANCZOS); W.paste(t,(10+i%8*120,10+i//8*120),t)
W.save('sheet.png')
