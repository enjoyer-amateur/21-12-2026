"""The pictures of the six skills, smoke, scope and map: glossy, a brass bullet is the hero of every skill. NEW = {name: image}"""
import cairocffi as C, math, numpy as np
from PIL import Image
S=512; EDGE=(.07,.05,.11); h=lambda c:[int(c[i:i+2],16)/255 for i in(0,2,4)]; pi=math.pi
class A:
    def __init__(s): s.s=C.ImageSurface(C.FORMAT_ARGB32,S,S); s.c=C.Context(s.s); s.c.scale(S/100); s.c.set_line_join(C.LINE_JOIN_ROUND); s.c.set_line_cap(C.LINE_CAP_ROUND)
    def grad(s,x0,y0,x1,y1,st): g=C.LinearGradient(x0,y0,x1,y1); [g.add_color_stop_rgba(o,*h(c),al) for o,c,al in[(q+(1,))[:3] for q in st]]; return g
    def rad(s,x,y,r,st): g=C.RadialGradient(x,y,0,x,y,r); [g.add_color_stop_rgba(o,*h(c),al) for o,c,al in[(q+(1,))[:3] for q in st]]; return g
    def edge(s,f,w=5): s.c.new_path(); f(s.c); s.c.set_source_rgb(*EDGE); s.c.set_line_width(w*2); s.c.stroke()
    def fill(s,f,src,al=1):
        s.c.new_path(); f(s.c); s.c.set_source(src) if not isinstance(src,str) else s.c.set_source_rgba(*h(src),al); s.c.fill()
    def body(s,f,src,edge=5,rim=.75,low=.28,rw=3):
        """edge, colour, light from the top left, shadow at the bottom right"""
        c=s.c
        if edge: s.edge(f,edge)
        s.fill(f,src); c.save(); c.new_path(); f(c); c.clip()
        if low: c.save(); c.translate(-2.2,-2.6); c.new_path(); f(c); c.restore(); c.set_source_rgba(.1,0,.15,low); c.set_line_width(rw*2.2); c.stroke()
        if rim: c.save(); c.translate(.9,1.2); c.new_path(); f(c); c.restore(); c.set_source_rgba(1,1,1,rim); c.set_line_width(rw); c.stroke()
        c.new_path(); c.restore()
        # clean outline on top
    def line(s,f,src,w,al=1): s.c.new_path(); f(s.c); s.c.set_source(src) if not isinstance(src,str) else s.c.set_source_rgba(*h(src),al); s.c.set_line_width(w); s.c.stroke()
    def at(s,x,y,deg,k=1): s.c.save(); s.c.translate(x,y); s.c.rotate(math.radians(deg)); s.c.scale(k)
    def out(s): s.c.restore()
    def img(s): a=np.frombuffer(s.s.get_data(),np.uint8).reshape(S,S,4)[...,[2,1,0,3]].copy(); al=np.maximum(a[...,3:],1)/255; a[...,:3]=np.clip(a[...,:3]/al,0,255); return Image.fromarray(a,'RGBA').resize((256,256),Image.LANCZOS)
def poly(*p): return lambda c:([(c.line_to if i else c.move_to)(*q) for i,q in enumerate(p)],c.close_path())
def circ(x,y,r): return lambda c:(c.new_sub_path(),c.arc(x,y,r,0,2*pi),c.close_path())
def rr(x,y,w,hh,r): return lambda c:(c.new_sub_path(),c.arc(x+w-r,y+r,r,-pi/2,0),c.arc(x+w-r,y+hh-r,r,0,pi/2),c.arc(x+r,y+hh-r,r,pi/2,pi),c.arc(x+r,y+r,r,pi,1.5*pi),c.close_path())
def star(x,y,r1,r2,n,rot=0,var=0,seed=0):
    g=np.random.default_rng(seed); P=[]
    for i in range(2*n): a=rot+pi*i/n; r=(r1*(1-var*g.random()) if i%2==0 else r2); P.append((x+r*math.cos(a),y+r*math.sin(a)))
    return poly(*P)
def whole(c): c.move_to(0,-31); c.curve_to(8,-22,11,-12,11,-3); c.line_to(11,20); c.line_to(13,22); c.line_to(13,28); c.line_to(-13,28); c.line_to(-13,22); c.line_to(-11,20); c.line_to(-11,-3); c.curve_to(-11,-12,-8,-22,0,-31); c.close_path()
def tip(c): c.move_to(0,-31); c.curve_to(8,-22,11,-12,11,-3); c.line_to(-11,-3); c.curve_to(-11,-12,-8,-22,0,-31); c.close_path()
BRASS=[(0,'8a4a08'),(.16,'e79a1c'),(.36,'fff2a6'),(.5,'ffd23c'),(.78,'e08a12'),(1,'7a3c06')]; COPPER=[(0,'7c2410'),(.18,'e0602a'),(.38,'ffd9b8'),(.52,'ff8a4a'),(.8,'c8431a'),(1,'6a1c0a')]
def bullet(a,x,y,deg,k=1,edge=5.5,b=BRASS,t=COPPER):
    a.at(x,y,deg,k); a.edge(whole,edge/k); a.fill(whole,a.grad(-12,0,12,0,b)); a.fill(tip,a.grad(-11,0,11,0,t))
    a.fill(rr(-11.2,-4.6,22.4,2.6,.6),'2a1206',.8); a.fill(rr(-11,15.5,22,2,.4),'2a1206',.55); a.fill(rr(-13,22,26,1.4,.3),'fff6c8',.6); a.line(lambda c:(c.move_to(-4.6,-1),c.line_to(-4.6,13)),'ffffff',2.4,.75); a.line(lambda c:(c.move_to(-3.6,-15),c.curve_to(-3.2,-19,-2,-22,-.8,-24.5)),'ffffff',2.2,.85); a.out()
def trail(a,x,y,deg,l,w,st):
    a.at(x,y,deg); a.fill(lambda c:(c.move_to(-w,0),c.curve_to(-w*.7,l*.4,-w*.2,l*.8,0,l),c.curve_to(w*.2,l*.8,w*.7,l*.4,w,0),c.close_path()),a.grad(0,0,0,l,st)); a.out()
def blast():
    a=A(); a.body(star(50,50,48,31,11,.2,.16,4),a.rad(50,50,48,[(0,'ff9a2a'),(.6,'f0431c'),(1,'b3160f')]),4.5,.35,.25)
    a.fill(star(50,50,38,25,11,.45,.2,7),a.rad(50,50,38,[(0,'fff0a0'),(.55,'ffc02c'),(1,'ff8416')])); a.fill(star(50,50,26,17,9,.1,.15,2),a.rad(50,50,26,[(0,'ffffff'),(.6,'fffbd0'),(1,'ffe45c')]))
    bullet(a,50,50,42,.92); 
    for x,y,r in((13,22,3.6),(88,76,4.2),(20,84,3),(84,16,2.8)): a.body(poly((x-r,y),(x,y-r*1.2),(x+r*1.1,y-.4),(x+.3,y+r)),'ffb23c',3,.5,0)
    return a.img()
def split():
    a=A()
    for x,y,d in((22,37,-34),(78,37,34),(50,30,0)): trail(a,x-math.sin(math.radians(d))*17,y+math.cos(math.radians(d))*17,d,52 if d==0 else 48,8,[(0,'fff2a0',.95),(.35,'ffb52e',.85),(1,'ff6a00',0)])
    bullet(a,22,37,-34,.82); bullet(a,78,37,34,.82); bullet(a,50,38,0,1.0)
    a.body(star(50,84,13,5,4,0),a.rad(50,84,13,[(0,'ffffff'),(1,'ffd23c')]),3.6,0,0); return a.img()
def ghost():
    a=A(); f=lambda c:(c.move_to(14,86),c.curve_to(20,70,17,58,17,45),c.curve_to(17,-7,83,-7,83,45),c.curve_to(83,58,80,70,88,88),c.curve_to(78,92,72,80,66,82),c.curve_to(60,84,58,96,50,96),c.curve_to(42,96,41,83,35,82),c.curve_to(28,81,22,92,14,86),c.close_path())
    a.body(f,a.grad(0,4,0,96,[(0,'ffffff'),(.45,'dbe6ff'),(1,'8ea2ee')]),5.5,.9,.22,4)
    c=a.c; c.save(); c.new_path(); f(c); c.clip(); a.fill(circ(50,62,30),a.rad(50,62,30,[(0,'7be0ff',.55),(1,'7be0ff',0)])); c.restore()
    c.push_group(); bullet(a,50,70,0,.62,4,[(0,'5470c8'),(.36,'ffffff'),(.6,'b9d2ff'),(1,'4a62b8')],[(0,'4a62c0'),(.38,'ffffff'),(.55,'a8c6ff'),(1,'4058ae')]); c.pop_group_to_source(); c.paint_with_alpha(.62)
    for x in(35,65): a.fill(lambda c:(c.save(),c.translate(x,37),c.scale(1,1.3),c.arc(0,0,7.6,0,7),c.restore()),'1a1c3a'); a.fill(circ(x+2.6,32.5,2.9),'ffffff'); a.fill(circ(x-2.2,42,1.5),'8fb4ff')
    a.fill(lambda c:(c.save(),c.translate(30,18),c.rotate(-.7),c.scale(1,.45),c.arc(0,0,8,0,7),c.restore()),'ffffff',.95); return a.img()
def bounce():
    a=A(); a.body(poly((4,72),(96,72),(96,90),(90,96),(10,96),(4,90)),a.grad(0,72,0,96,[(0,'c9d2e6'),(.3,'98a4c0'),(1,'56607e')]),5,.6,.25)
    for p in(((43,73),(38,81),(42,86)),((49,73),(52,83),(47,91)),((55,73),(62,79),(60,86))): a.line(lambda c,p=p:[(c.line_to if i else c.move_to)(*q) for i,q in enumerate(p)],'20243a',2.2,.85)
    a.line(lambda c:(c.move_to(10,16),c.line_to(46,66)),a.grad(10,16,46,66,[(0,'5bff7a',0),(.5,'5bff7a',.75),(1,'d6ffcf',1)]),9)
    for x0,y0,x1,y1 in((8,34,30,64),(26,14,40,34)): a.line(lambda c:(c.move_to(x0,y0),c.line_to(x1,y1)),a.grad(x0,y0,x1,y1,[(0,'aaffb0',0),(1,'aaffb0',.8)]),2.6)
    a.body(star(48,68,19,7.5,7,-.25,.2,3),a.rad(48,68,18,[(0,'ffffff'),(.5,'c8ff9a'),(1,'3fd84a')]),4,0,0)
    trail(a,58,54,38,20,8,[(0,'e6ffd8',1),(.4,'5fe86a',.9),(1,'1fa32e',0)]); bullet(a,70,37,38,1.05); return a.img()
def scan():
    a=A(); a.body(circ(50,50,45),a.rad(38,32,70,[(0,'3aa0ff'),(.6,'1550b8'),(1,'0a2560')]),5,.55,.3,3.4)
    for r in(33,21): a.line(circ(50,50,r),'8be8ff',2,.55)
    a.fill(lambda c:(c.move_to(50,50),c.arc(50,50,42,-2.5,-1.0),c.close_path()),a.rad(50,50,42,[(0,'d8ffff',.95),(1,'4be0ff',.35)])); a.line(lambda c:(c.move_to(50,50),c.line_to(50+42*math.cos(-1.0),50+42*math.sin(-1.0))),'ffffff',3)
    def man(c): c.arc(0,-11,7,0,7); c.close_path(); c.new_sub_path(); c.move_to(-12,16); c.curve_to(-13,2,-9,-2,0,-2); c.curve_to(9,-2,13,2,12,16); c.close_path()
    for x,y,k in((64,62,1.15),(27,58,.78)): a.fill(circ(x,y,19*k),a.rad(x,y,19*k,[(0,'ff3b4e',.75),(1,'ff3b4e',0)])); a.at(x,y,0,k); a.body(man,a.grad(0,-18,0,16,[(0,'ffb0a8'),(.4,'ff4a5c'),(1,'c4122e')]),3.2/k,.7,.2,2); a.out()
    a.fill(lambda c:(c.save(),c.translate(30,20),c.rotate(-.65),c.scale(1,.38),c.arc(0,0,11,0,7),c.restore()),'ffffff',.55); return a.img()
def shock():
    a=A(); B=poly((56,38),(27,63),(43,64),(33,91),(73,57),(55,56),(70,38))
    for x,k in((17,.55),(84,.55)): a.at(x,57,-6 if x<50 else 10,k); a.body(poly((6,0),(-9,22),(-1,22),(-8,42),(12,16),(3,16),(13,0)),a.grad(0,0,0,42,[(0,'f3d8ff'),(1,'a24bff')]),4.5/k,.6,0,2); a.out()
    a.edge(B,8); a.line(B,'c98bff',9,.9); a.body(B,a.grad(0,38,0,91,[(0,'ffffff'),(.35,'fff48a'),(1,'ffb200')]),2.6,.9,.15,2.6)
    cl=lambda c:(c.new_sub_path(),c.arc(27,36,15,pi*.5,pi*1.42),c.arc(43,23,16,pi*1.05,pi*1.75),c.arc(63,25,14,pi*1.3,pi*1.95),c.arc(77,36,14,pi*1.55,pi*.5),c.close_path())
    a.body(cl,a.grad(0,6,0,52,[(0,'d9b8ff'),(.4,'8a54e8'),(1,'3c1a94')]),5.5,.75,.35,3.6)
    for x,y,r in((40,20,6),(27,32,4.5),(64,22,4)): a.fill(circ(x,y,r),a.rad(x,y,r,[(0,'ffffff',.8),(1,'ffffff',0)]))
    return a.img()
def smoke():
    a=A()
    for x,y,r,c0,c1 in((26,34,17,'ffffff','b9c2d8'),(74,30,18,'ffffff','aeb8d2'),(50,20,18,'ffffff','c9d1e4'),(18,56,12,'ffffff','aab4cc'),(84,54,12,'ffffff','a4aec8')): a.edge(circ(x,y,r),4.5)
    for x,y,r,c0,c1 in((26,34,17,'ffffff','aeb8d2'),(74,30,18,'ffffff','9da8c6'),(18,56,12,'ffffff','aab4cc'),(84,54,12,'f4f6fc','98a3c0'),(50,20,18,'ffffff','b6c0da')): a.fill(circ(x,y,r),a.rad(x-r*.35,y-r*.4,r*1.5,[(0,c0),(1,c1)]))
    a.body(rr(33,46,34,46,8),a.grad(33,0,67,0,[(0,'1f4a30'),(.3,'8fd08a'),(.5,'4f9a58'),(1,'173a26')]),5.2,.5,.3); a.fill(rr(33,60,34,7,0),'ffd23c',.95); a.fill(rr(33,78,34,4,0),'0e2418',.5)
    a.body(rr(40,36,20,11,3),a.grad(40,0,60,0,[(0,'5b6480'),(.35,'eef2fb'),(1,'4a526c')]),4,.6,.2); a.body(poly((58,37),(72,41),(78,64),(73,66),(67,46),(58,44)),a.grad(58,37,78,66,[(0,'dfe5f3'),(1,'6b7590')]),3.6,.6,.2,2)
    a.line(circ(32,42,6),'14101c',7); a.line(circ(32,42,6),'ffd23c',3.2); return a.img()
def scope():
    a=A(); a.body(circ(50,50,45),a.grad(10,5,90,95,[(0,'8d99b8'),(.45,'39415a'),(1,'141826')]),4.8,.7,.35,3.4); a.fill(circ(50,50,35),'0b0e18'); a.fill(circ(50,50,32),a.rad(40,34,52,[(0,'d6f6ff'),(.45,'59bff2'),(1,'155fae')]))
    c=a.c; c.save(); c.new_path(); circ(50,50,32)(c); c.clip(); a.fill(poly((10,84),(38,56),(52,68),(66,52),(96,84),(96,100),(10,100)),'0f4a86',.7); a.fill(lambda c:(c.move_to(14,42),c.curve_to(22,16,56,10,74,24),c.curve_to(52,22,32,32,24,54),c.close_path()),'ffffff',.45); c.restore()
    for q in range(4): t=q*pi/2; a.line(lambda c:(c.move_to(50+10*math.cos(t),50+10*math.sin(t)),c.line_to(50+31*math.cos(t),50+31*math.sin(t))),'0b0e18',3.6)
    a.line(circ(50,50,10),'ff2f45',2.6); a.fill(circ(50,50,3.2),'ff2f45')
    for q in range(4): t=q*pi/2+pi/4; a.fill(circ(50+40*math.cos(t),50+40*math.sin(t),2),'0b0e18',.8)
    return a.img()
def mapi():
    a=A(); P=[(6,26),(35,13),(65,26),(94,13),(94,78),(65,91),(35,78),(6,91)]; a.body(poly(*P),a.grad(0,12,0,90,[(0,'fff7d8'),(1,'efc97e')]),5,0,0)
    c=a.c; c.save(); c.new_path(); poly(*P)(c); c.clip(); a.fill(lambda c:(c.move_to(6,70),c.curve_to(20,54,32,60,42,68),c.curve_to(54,78,70,62,94,56),c.line_to(94,95),c.line_to(6,95),c.close_path()),a.grad(0,55,0,92,[(0,'86d66a'),(1,'3f9a44')])); a.line(lambda c:(c.move_to(2,44),c.curve_to(24,30,38,56,58,44),c.curve_to(72,36,82,40,98,30)),'2f8fdc',11); a.line(lambda c:(c.move_to(2,42.5),c.curve_to(24,28.5,38,54.5,58,42.5),c.curve_to(72,34.5,82,38.5,98,28.5)),'8fdcff',4)
    a.fill(poly((35,13),(65,26),(65,91),(35,78)),'6b3a10',.2); a.line(lambda c:(c.move_to(35,13),c.line_to(35,78),c.move_to(65,26),c.line_to(65,91)),'5a3412',1.6,.7); c.restore()
    a.line(lambda c:(c.move_to(16,78),c.line_to(26,70),c.move_to(34,72),c.line_to(44,76),c.move_to(50,72),c.line_to(56,64)),'d8182f',3.6); a.fill(lambda c:(c.save(),c.translate(62,60),c.scale(1,.35),c.arc(0,0,11,0,7),c.restore()),'2a1a08',.4)
    a.body(lambda c:(c.move_to(62,60),c.curve_to(40,34,42,6,62,6),c.curve_to(82,6,84,34,62,60),c.close_path()),a.grad(44,6,82,56,[(0,'ff8f98'),(.4,'f5304a'),(1,'a80a26')]),4.4,.8,.25); a.fill(circ(62,26,8),'ffffff'); a.fill(circ(62,26,3.6),'a80a26'); return a.img()
NEW=dict(blast=blast(),split=split(),ghost=ghost(),bounce=bounce(),scan=scan(),shock=shock(),smoke=smoke(),scope=scope(),map=mapi())
if __name__=='__main__':
    W=Image.new('RGB',(9*150,250),'#2b3a55')
    for i,(n,im) in enumerate(NEW.items()): t=im.resize((136,136),Image.LANCZOS); W.paste(t,(7+i*150,7),t); t=im.resize((66,66),Image.LANCZOS); W.paste(t,(40+i*150,165),t)
    W.save('skills.png')
