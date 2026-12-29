"""Puts THE ARCHIVE together: list of placements (also for the game) and pictures of it. python3 scene.py <view>..."""
import sys; sys.path[:0]=["/root/ax","/root/lo","/root/mp","/root/lb"]
from ax import *; import layout as Y, houses, axv as view, look, pv
from layout import ring,loc,yaw
from shapely.geometry import Point
O='/root/ax/out/'
def load(n): return pickle.load(open(O+('DebrisB' if n=='Rubble' else n)+'.pkl','rb'))
G,RAILS=load('ground'); DK=Y.deck()
FLAGS=[]; IVY=[]
def shapely_line(r):
    from shapely.geometry import LineString; return LineString(r.coords)
def things():
    FLAGS.clear(); IVY.clear()
    return _things()
def _things():
    """name, x,y,z, turn, sx,sy,sz"""
    L=[]; add=lambda n,x,y,z,t=0,s=1,sy=None,sz=None:L.append((n,round(float(x),3),round(float(y),3),round(float(z),3),round(float(t),2),*(round(float(q),4) for q in((s,sy or s,sz or s)))))
    for n in Y.ANG: x,z=ring(Y.ANG[n],Y.R_SEC); add(n,x,0,z,yaw(n))
    for x,z,t,w,o in RAILS:
        if o: add('RailB' if hsh(x,z)<.2 else 'Rail',x,0,z,t,w,1,1)
        add('Arcade',x,0,z,t,w,1,1)
    add('Pad',0,0,0); 
    for i in range(4): a=i*90+45; x,z=ring(a,46.5); add('Claw',x,0,z,math.degrees(math.atan2(-x,-z)))
    for a in(-28,0,28): x,z=ring(a,43 if a else 45); add('Screen',x,17.5,z,math.degrees(math.atan2(-x,-z)))
    add('Heart',0,57,0); add('Orbit',0,57,0)
    ax_,az=Y.AUR; add('Monolith',ax_,0,az); add('Heart',ax_,15.5,az,20,.72); add('Orbit',ax_,15.5,az,0,.78)
    for i in range(8): x,z=ring(i*45+22.5,20.4); add('Capsule',ax_+x,0,az+z,math.degrees(math.atan2(x,z)))
    ox,oz=Y.OFF; add('Stage',ox,0,oz,math.degrees(math.atan2(-(ox-6),(150-oz)*.9)))
    for x,z in Y.BAYS: add('Plinth',x,0,z)
    for s in(-1,1):
        for z in(70,86,101.2,159.8): add('Post',s*11.9,0,z)
        for z in(108,121.5,139.5,153): add('Post',s*30.2,0,z)
    for n,a in Y.ANG.items():
        for s in(-1,1): d=math.radians(a); h=10.6 if n=='Range' else 8.6; x,z=ring(a,97.6 if 1 else 0); x2,z2=ring(a,64.5); 
        for s in(-1,1): d=math.radians(a); h=10.3 if n=='Range' else 8.3; None
    for a in(16.5,50,83.5,-16.5,-50,-83.5,112,-112): x,z=ring(a,63.4); add('Lamp',x,0,z,-a); x,z=ring(a,101.6); add('Lamp',x,0,z,-a) if abs(a)<100 else None
    for c in(Y.AUR,Y.OFF):
        for a in(25,80,200,260) if c is Y.OFF else(-25,-80,160,100): x,z=ring(a,30.8); add('Lamp',c[0]+x,0,c[1]+z,-a)
    for a in(60,120,-60,-120): x,z=ring(a,21.8); add('Lamp',x,0,Y.TERR[1]+z,-a)
    for n in Y.ANG:
        for s in(-1,1): x,z=loc(n,s*(15.4 if n=='Range' else 16),10.5 if n=='Range' else 17.6); add('Brazier',x,0,z,yaw(n))
    for s in(-1,1): add('Brazier',s*10.4,0,164.5); add('Brazier',s*17,0,40.5)
    # trees
    g=np.random.default_rng(12); used=[]
    def tree(k,x,z,h,on): used.append((x,z)); add('Pillar' if on else 'Planter',x,-1.2 if on else 0,z,g.uniform(0,360),1 if on else 1); dead=k=='Cherry' and hsh(x,z)<.62; add(('Dead'+'ABC'[len(used)%3]) if dead else k,x,-1.6 if on else 1.0,z,g.uniform(0,360),h*(1.12 if dead else 1))
    for a in(-276.5+360,-50,50,-83.5): pass
    for a in(16.6,49.9,83.4,-16.6,-49.9,-83.4): x,z=ring(a,113.2); tree('Cherry',x,z,14.5,False)
    for a in(16.5,50,83.5,-16.5,-50,-83.5): x,z=ring(a,82.5); tree('Cypress' if abs(a)!=50 else 'Cherry',x,z,24 if abs(a)!=50 else 17,True); 
    pts=[]
    for _ in range(9000):
        x,z=g.uniform(-150,150),g.uniform(40,225); d=DK.distance(Point(x,z))
        if 7.6<d<10.5 and all(math.hypot(x-u,z-v)>17 for u,v in used) and abs(x)>18: i=len(pts); pts.append((x,z)); tree('Cherry' if i%5 in(0,2,3) else 'Cypress',x,z,g.uniform(15,19) if i%5 in(0,2,3) else g.uniform(22,31),True)
    # skyline
    for i,a in enumerate((17,50.5,83,-17,-50.5,-83,113,-113)): r=176 if abs(a)>20 else 186; x,z=ring(a,r); add('TowerA' if i%2 else 'TowerB',x,0,z,-a+180*0+math.degrees(0),(.72+.1*(i%3)))
    for i,a in enumerate((28,41,60,74,95,-28,-41,-60,-74,-95,126,-126,150,-150)): r=236+(i*37)%44; x,z=ring(a,r); add('TowerB' if i%2 else 'TowerA',x,-6,z,-a,1.05+.2*((i*3)%4))
    for a,r,h,s in((-34,360,92,2.3),(-63,420,128,1.9),(22,430,134,2.0),(42,350,88,2.5),(74,410,112,2.1),(-112,360,96,1.8),(112,370,100,2.0),(170,380,90,2.3)): x,z=ring(a,r); add('Isle',x,h,z,-a+(12 if a>0 else -10),s)
    add('RingA',60,-40,-560,-8,2.9); add('RingB',-330,-30,-470,24,2.6); add('RingB',420,-60,-380,-52,2.2); add('RingA',-560,-70,60,82,2.4)
    for i,(a,r,h,s) in enumerate(((-22,420,165,1.5),(-12,520,190,1.8),(11,500,178,1.7),(31,480,190,1.6),(56,440,170,1.4),(-48,470,185,1.7),(-80,430,165,1.4),(88,450,175,1.6),(140,400,160,1.4),(-140,400,165,1.5))): x,z=ring(a,r); add('Slab',x,h,z,i*40,s)
    for i in range(46): # broken pieces that float
        a=i*2.399; r=g.uniform(52,100) if i<26 else g.uniform(120,200); x=r*math.sin(a); x+=math.copysign(26,x); z=-abs(r*math.cos(a))*(1 if i%3 else -.5)+(0 if i<26 else -80); y=g.uniform(56,92) if i<26 else g.uniform(44,80); add('Rock'+'ABC'[i%3],x,y,z,g.uniform(0,360),g.uniform(.7,2.1) if i<26 else g.uniform(1.5,4))
    add('Words',0,99,-64)
    # practice range: lane and the ruins in it (same places as LobbyConfig)
    rx,rz=ring(0,Y.R_SEC); add('Lane',0,0,rz-24.3)
    for i,(k,x,d) in enumerate((('LaneD',12.8,51),('LaneA',0,78),('LaneB',-15,92),('LaneC',14,112),('LaneB',10,132),('LaneD',-13,64))): add(k,x*1.35 if k!='LaneA' else 0,0,rz-d*1.0-10,i*50 if k=='LaneD' else 0,1.1)
    # worn and abandoned: fallen blocks along the edges, ruins in the abyss, torn flags, chains, ivy, dead trees
    import pathlib
    P0=lambda n:[f for f in (pickle.load(open(O+n+'.flags','rb')) if os.path.exists(O+n+'.flags') else [])]
    for n in Y.ANG:
        for fx,fy,fz,w,h,cl,mk,t in P0(n):
            q=loc(n,fx,fz)
            FLAGS.append((round(q[0],3),fy,round(q[1],3),round(yaw(n)+t,2),w,h,cl))
    for s in(-1,1): # on the four front posts of the bridge
        for z in(86,101.2): FLAGS.append((s*11.9,5.6,z+1.75,0,1.9,4.4,'#5a4a78'))
    g=np.random.default_rng(77); busy=[(q[1],q[3],7.5 if q[0] in('Pad','Claw','Monolith','Stage','Capsule') else 4.2) for q in L if q[0] in('Pad','Claw','Monolith','Capsule','Plinth','Post','Lamp','Brazier','Planter','Pillar','Stage')]; got=[]
    door=[loc(n,x,z) for n in Y.ANG for x in(-14,-7,0,7,14) for z in(20,10,30)]
    for _ in range(60000):
        if len(got)>=54: break
        x,z=g.uniform(-160,160),g.uniform(-150,215); q=Point(x,z)
        if not DK.contains(q): continue
        d=DK.exterior.distance(q); d=min([d]+[Point(x,z).distance(r) for r in [shapely_line(r) for r in DK.interiors]])
        if not 2.2<d<3.6 or math.hypot(x,z-182)<17 or any(math.hypot(x-a,z-b)<c+1.6 for a,b,c in busy) or any(math.hypot(x-a,z-b)<9 for a,b in door) or any(math.hypot(x-a,z-b)<11 for a,b in got): continue
        r=math.hypot(x,z); inside=any(abs((np.array((x,z))-np.array(loc(n,0,0)))@(np.array(loc(n,1,0))-np.array(loc(n,0,0))))<(44 if n=='Range' else 33) and -30<(np.array((x,z))-np.array(loc(n,0,0)))@(np.array(loc(n,0,1))-np.array(loc(n,0,0)))<6 for n in Y.ANG)
        if inside or 66<r<99 or abs(x)<13 and z>40 or z>104 and abs(x)<24: continue
        i=len(got); got.append((x,z)); k='ABACADAB'[i%8]; near=[(math.hypot(a[0]-x,a[1]-z),a[2]) for a in RAILS if a[4]]; a=min(near)[1]; add('Rubble' if i%5==2 else 'Debris'+k,x,0,z,a+g.uniform(-30,30),g.uniform(.75,1.1) if k!='A' else g.uniform(.8,1.3))
    g=np.random.default_rng(31); done=[(u,v) for u,v in used]; c=0
    for _ in range(20000): # ruins in the abyss, near ones low, far ones high
        if c>=30: break
        x,z=g.uniform(-190,190),g.uniform(-150,250); d=DK.distance(Point(x,z))
        if not 15<d<62 or any(math.hypot(x-u,z-v)<(20 if d<30 else 26) for u,v in done) or (abs(x)<48 and z<-95): continue
        done.append((x,z)); k='ABC'[c%3]; add('Ruin'+k,x,g.uniform(-16,-5) if d<32 else g.uniform(-6,9),z,g.uniform(0,360),g.uniform(.85,1.25)); c+=1
    IV=dict(Armory=[(-27.4,26.4,12.6,1),(27.4,26,12.6,.8),(-17,29.6,12.9,.7),(29.9,24,-3,1.1,90),(-29.9,24,-13,1.1,-90)],Lab=[(29,20,10.6,.85),(-20,19.6,10.6,.8),(-29.2,20,-6,1.1,-90),(29.2,20,-14,1,90)],Studio=[(-27.6,28,13.6,1.1),(20.5,25.6,13.2,.85),(28.9,26,-2,1.2,90),(-28.9,26,-10,1.2,-90)],Range=[(-33,14.6,4.6,.8),(38.6,10,4.6,.6),(20.5,18.6,5.1,.7)],Ranks=[(29,23.4,9.6,1.0),(-23.4,21.6,8.6,.8),(29.9,18.6,-6,1,90),(-29.9,18.6,-9,1,-90)],Daily=[(-27.4,23.4,6.9,.95),(27.4,23,6.9,.8),(9,27.4,15.4,.7)],Bank=[(-28.4,29,-2.2,1.1),(28.4,29,-2.2,.9),(27.4,27,-13,1.2,90),(-27.4,27,-13,1.2,-90),(16,33.6,-5,.6)])
    for n,V in IV.items():
        for q in V: a=loc(n,q[0],q[2]); IVY.append((round(a[0],2),q[1],round(a[1],2),round(yaw(n)+(q[4] if len(q)>4 else 0),1),q[3]))
    R1=[r for r in RAILS if r[4]]
    for i in range(0,len(R1),9): x,z,t,w,o=R1[i]; IVY.append((round(x+math.sin(math.radians(t))*.35,2),.35,round(z+math.cos(math.radians(t))*.35,2),round(t,1),round(.7+.5*hsh(x,z),2)))
    for n,V in dict(Armory=[(-8,24.4,-1),(9,24.4,3)],Lab=[(-14,19,3)],Studio=[(-7,26,4),(12,26,-8)],Ranks=[(12,30,-6),(-13,30,-9)],Daily=[(-9,29.4,-4),(12,29.4,-14)],Bank=[(-12,33,-3)]).items():
        for x,y,z in V: q=loc(n,x,z); add('Chain',q[0],y,q[1],yaw(n)+40*x,1.0)
    for i,(a,b) in enumerate(((-46.5,45),(46.5,-45),(46.5,135),(-46.5,-135))): q=ring(b,45.2); 
    add('Clouds',0,0,0); add('Dome',0,-60,0); add('Stars',0,-60,0)
    # moving things (made by the client in the game)
    bx,bz=loc('Daily',0,-10); add('Book',bx,18.5,bz,yaw('Daily')+18); 
    for i in range(9): a=i*.7; r=5+i%3*1.6; q=loc('Daily',r*math.sin(a),-10+r*math.cos(a)); add('Page',q[0],12+i*1.35,q[1],i*77,1.0)
    q=loc('Ranks',0,-3); add('Cup',q[0],22.6,q[1],yaw('Ranks'),.78); add('CupRing',q[0],26,q[1],0,.66)
    for x,z,t in houses.STUDIO: q=loc('Studio',x,z); add('Halo',q[0],10.3,q[1],0,1)
    return L
def planter():
    p=Part(); p.lathe([(0,0),(3.6,0),(3.6,.35),(3.2,.5),(3.2,1.1),(3.5,1.25),(3.5,1.5),(2.8,1.5),(2.8,1.1),(0,1.15)],'Stone',S0,8,closed=False,cap=(0,0),bevel=.08); p.lathe([(0,1.13),(2.8,1.13)][::-1],'Leaf','#4a3a63',8,closed=False,cap=(0,0)); p.lathe([(3.21,.68),(3.27,.68),(3.27,.82),(3.21,.82)],'Glow',VI,8); p.block(0,0,0,6.2,1.5,6.2); return p
def cherry(): # only for the pictures: the game uses a mesh from the store
    g=np.random.default_rng(1); p=Part(); tubeline(p,[(0,0,0),(.02,.18,.02),(-.03,.36,0),(.02,.55,.03)],.035,'Wood','#3b2c3c',6,4,lambda t:1-.6*t); [tubeline(p,[(0,.3+.03*i,0),(.2*math.sin(i*1.3),.48,.2*math.cos(i*1.3)),(.34*math.sin(i*1.3),.62,.34*math.cos(i*1.3))],.016,'Wood','#3b2c3c',5,3) for i in range(5)]
    n=2600; k=g.integers(0,14,n); c=np.array([[.36*math.sin(i*2.4)*(.35+.65*(i%3)/2),.62+.2*((i*5)%7)/7,.36*math.cos(i*2.4)*(.35+.65*(i%3)/2)] for i in range(14)]); q=c[k]+g.normal(size=(n,3))*[.085,.055,.085]; d=g.normal(size=(n,3)); d/=np.linalg.norm(d,axis=1,keepdims=True); u=np.cross(d,g.normal(size=(n,3))); u/=np.linalg.norm(u,axis=1,keepdims=True); v=np.cross(d,u); s=.018+.012*g.random((n,1)); T=np.concatenate([np.stack([q+u*s,q+v*s,q-u*s],1),np.stack([q+u*s,q-u*s,q-v*s],1)]); C=np.array([H(c) for c in('#d9b0ff','#c792ff','#efd6ff','#b47cf0')])[g.integers(0,4,n)]; C=np.concatenate([C,C]); p.L.append(('Leaf',T,np.repeat(np.broadcast_to([0,1.,0],(2*n,3))[:,None],3,1),np.repeat(C[:,None],3,1))); return p
def man():
    p=Part(); b=lambda x,y,z,w,h,d,c:p.box(x,y,z,w,h,d,'Cloth',c,.06); [b(s*.5,0,0,.9,2,1,'#1c1826') for s in(-1,1)]; b(0,2,0,2,2,1,'#272038'); [b(s*1.5,2,0,.95,2,1,'#1c1826') for s in(-1,1)]; b(0,4.05,0,1.15,1.15,1.15,'#e8e2f5'); return p
LIGHT=(.62*.62,1.9,(.36,.35,.44))
VIEWS=dict(main=((0,21,212),(0,18,0),62),spawn=((0,8.5,190),(0,15,60),70),pad=((-14,9,60),(4,17,-10),70),left=((-40,10,120),(-110,12,30),70),right=((30,10,130),(90,10,60),70),back=((60,16,-40),(-60,12,-90),70),top=((0,330,230),(0,0,20),50),range=((0,7,-136),(0,10,-220),70),aur=((-52,9,128),(-80,11,92),70),off=((44,9,128),(84,9,92),70),daily=((62,9,-34),(118,14,-52),62),bank=((70,9,10),(124,16,22),62),fame=((40,9,-60),(68,18,-106),66),studio=((-40,8,-60),(-68,14,-106),66),lab=((-70,9,-28),(-116,15,-50),62),arm=((-72,9,10),(-124,14,22),62))
class Inst:
    """every model once, then copies"""
    def __init__(s): s.M={}
    def mesh(s,n):
        if n not in s.M:
            n0='Ground' if n=='ground' else n; D=G if n=='ground' else load({'DeadA':'Dead','DeadB':'Dead','DeadC':'Dead'}.get(n,n))[0]; b=set(bpy.data.objects); view.L.add({('Glow|' if 0 else '')+('Glow' if z=='Sign' else z)+('' if z!='Sign' else ''):(v[0],v[1],v[2],look.grade(n0,z,v[3],v[0])) for z,v in D.items() if z!='Sign'}); 'Sign' in D and view.L.add({'Glow':(*D['Sign'][:3],D['Sign'][3]*.95)}); s.M[n]=[o.data for o in bpy.data.objects if o not in b]; [me.materials.__setitem__(0,pv.texmat(look.tex(n0,z))) for me,z in zip(s.M[n],[z for z in D if z!='Sign']) if look.tex(n0,z)]; [bpy.data.objects.remove(o) for o in list(bpy.data.objects) if o not in b]
        return s.M[n]
def render(names,W=1280,Hh=720,sp=20):
    I=Inst(); view.L.clear(); view.L.MATS.update(Cloud=(0,1),Floor=(0,.16))
    def mats():
        for o in bpy.data.objects:
            if o.type=='MESH' and o.data.materials and o.data.materials[0].name=='vSky': o.visible_diffuse=False; o.visible_shadow=False; o.visible_transmission=False
        for z,st in(('Sky',1.0),('Cloud',None),('Strip',.7),('Glow',.75),('Gem',.5),('Liquid',.7)):
            m=view.L.mat(z); b=m.node_tree.nodes['Principled BSDF']; v=[n for n in m.node_tree.nodes if n.type=='VERTEX_COLOR'][0]
            if st:
                m.node_tree.links.new(v.outputs[0],b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value=st; [m.node_tree.links.remove(l) for l in list(b.inputs['Base Color'].links)]; b.inputs['Base Color'].default_value=(0,0,0,1); b.inputs['Roughness'].default_value=1; b.inputs['Specular IOR Level'].default_value=0
        m=view.L.mat('Strip'); b=m.node_tree.nodes['Principled BSDF']; [m.node_tree.links.remove(l) for l in list(b.inputs['Emission Color'].links)]; b.inputs['Emission Color'].default_value=(.36,.09,1,1); b.inputs['Emission Strength'].default_value=1.6
    def put(n,x,y,z,t,sx,sy,sz):
        for me in I.mesh(n):
            o=bpy.data.objects.new('i',me); T=np.eye(4); T[:3,:3]=Ry(t)@np.diag([sx,sy,sz]); T[:3,3]=(x,y,z); o.matrix_world=view.L.Matrix(T.tolist()); bpy.context.collection.objects.link(o)
    put('ground',0,0,0,0,1,1,1)
    def tint(c0,ns,k=1):
        for o in ns: o.color=(*[(v*k)**2.2 for v in H(c0)],1)
    for q in things(): put(*q)
    for x,y,z,t,w,h,cl in FLAGS: [put('Flag'+k,x,y,z,t,w,h,2.2) for k in 'ABCD']
    for x,z,t in houses.STUDIO: a=loc('Studio',x,z); put('Man',a[0],2.2,a[1],yaw('Studio')+t,1.5,1.5,1.5)
    for i in range(8): x,z=ring(i*45+22.5,20.4); put('Man',Y.AUR[0]+x,2.6,Y.AUR[1]+z,math.degrees(math.atan2(x,z)),1.2,1.2,1.2)
    T0=math.degrees(math.atan2(-(Y.OFF[0]-6),(150-Y.OFF[1])*.9))
    for i in range(5): a=math.radians((i-2)*25); p=Ry(T0)@A(22*math.sin(a),3.1,-22*math.cos(a)); put('Man',Y.OFF[0]+p[0],p[1],Y.OFF[1]+p[2],T0-(i-2)*25,1.5,1.5,1.5)
    put('Man',0,0,172,180,1,1,1); put('Man',-6,0,118,160,1,1,1); put('Man',34,0,30,100,1,1,1)
    for name in names: e,to,f=VIEWS[name]; view_shot(e,to,f,f'/root/ax/pic_{name}.png',W,Hh,sp,mats); [bpy.data.objects.remove(o) for o in list(bpy.data.objects) if o.type in('LIGHT','CAMERA')]
def view_shot(e,to,f,out,W,Hh,sp,mats):
    c=view.L.clear; view.L.clear=lambda:None
    try: view.shot([],e,to,f,out,W,Hh,sp,LIGHT[0],LIGHT[1],LIGHT[2],(lambda:(mats and mats(),pv.fog())))
    finally: view.L.clear=c
def dead(): # only for the pictures
    p=Part(); g=np.random.default_rng(3)
    def br(a,d,l,r,k):
        b=a+d*l; tubeline(p,[a,(a+b)/2+g.normal(size=3)*l*.06,b],r,'Wood','#6b5c52',5,3,lambda t:1-.45*t)
        if k:
            for i in range(3 if k>2 else 2): e=d+g.normal(size=3)*.62; e[1]=abs(e[1])*.7+.25; e/=np.linalg.norm(e); br(b,e,l*g.uniform(.6,.85),r*.55,k-1)
    br(A(0,0,0),A(.03,1,0),.34,.035,4); return p
if __name__=='__main__':
    if not os.path.exists(O+'Planter.pkl'): save('Planter',planter())
    if not os.path.exists(O+'Cherry.pkl'): save('Cherry',cherry(),ao=0); save('Man',man())
    q=things(); print(len(q)); T={}
    for t in q: T[t[0]]=T.get(t[0],0)+1
    nt=lambda n:sum(len(v[2]) for v in load(n)[0].values()); print('triangles',sum(nt(n)*c for n,c in T.items()),{n:(c,nt(n)*c) for n,c in T.items() if nt(n)*c>9000})
    if len(sys.argv)>2: render(sys.argv[2:],*map(int,sys.argv[1].split(':')))
