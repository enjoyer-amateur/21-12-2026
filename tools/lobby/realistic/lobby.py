"""The lobby: a calm outdoor base. x east, z south, spawn in the south looking north. Building front = local +z."""
import math, random
from kit import *
from pal import BASE
BASE.update(pave="#c8c3b6",pave2="#a7a297",curb="#8b877e",slate="#3f464f",wood="#94704e",woodd="#6d513a",plaster="#e4dfd3",roofd="#383e46",steel="#707983",pane="#a9c6cf",lamp="#ffeccb",
 aArm="#54789a",aLab="#bd7d46",aStu="#7d6c9b",aBank="#5f8d6c",aGift="#ae636c",aRange="#a5574b",aHall="#bf9d4d",gold="#d8aa41",gem="#7fb9d6",grass="#7d9b62",hill="#748f5b",cliff="#8b8d8a",leaf="#5f8452",leaf2="#76955a",pine="#4a6d50",
 trunk="#6e5138",water="#5f93a8",hedge="#5a7a4c",paper="#ece4cd",asphalt="#555b62",line="#e9e5da",stoneb="#b3aea3",target="#c9544a",targetw="#efeae0",fire="#e8974a",flag="#a5574b",heli1="#59675c",skin="#e2b48b",cloth="#46586b")
P=[];T=[];S=[];STANDS=dict(Rifles=[],Bullets=[],Players=[]);SPOTS=[];TARGETS=[];RINGS=[]
def add(*L):
    for l in L:
        if isinstance(l,dict): P.append(l)
        else: add(*l)
def pt(x,z,r,lx,lz): dx,dz=turn(lx,lz,r); return x+dx,z+dz
def sign(x,z,r,y,lx,lz,w,h,text,col="slate",acc=None,ly=0):
    q=[box(0,0,w,.7,h,col)]+([box(0,.05,w,.72,.5,acc,-.5,deco=True)] if acc else [])
    add(at(*pt(x,z,r,lx,lz),r,y+ly,q)); a,b=pt(x,z,r,lx,lz+.36); S.append((a,y+ly+h/2,b,w,h,r,text))
def deco(L):
    for q in L: q["deco"]=True
    return L
def spot(x,z,r,y,lx,ly,lz,obj,act,win,pane=""): a,b=pt(x,z,r,lx,lz); SPOTS.append((a,y+ly,b,obj,act,win,pane))
def stand(k,x,z,r,y,lx,ly,lz,lr=0): a,b=pt(x,z,r,lx,lz); STANDS[k].append((a,y+ly,b,(r+lr)%360))
def shop(x,z,r,w,d,h,title,acc,wall="plaster",roof="flat",y=0):
    """open front, glass at the front half of the sides, wide flat roof with wooden underside"""
    L=[box(0,-d/2+1.5,w+3,d+5,1.4,"stoneb",-.8),box(0,-d/2,w-1,d-1,.12,"wood",.6,deco=True)]
    L+=[box(0,-d+.6,w,1.2,h,wall,.6),box(0,-d+1.35,w-3,.3,h-3,"woodd",.6)]
    for s in(-1,1):
        L+=[box(s*(w/2-.6),-d*.7,1.2,d*.6,h,wall,.6),box(s*(w/2-.4),-d*.22,.4,d*.36,h-1.4,"pane",1.4),box(s*(w/2-.4),-d*.22,.9,d*.38,.8,"slate",.6),box(s*(w/2-.6),-.7,1.4,1.4,h,"slate",.6)]
    L+=[box(0,-d/2+1.5,w+7,d+9,.35,"wood",h+.6),box(0,-d/2+1.5,w+8,d+10,1.3,"roofd",h+.95,roof=True)]
    L+=deco([box(i*w/3.4,-d/2,1,d-8,.25,"lamp",h+.4) for i in(-1,0,1)])
    if roof=="saw": L+=[ramp(0,-d/2+1.5+(i-1)*(d+6)/3,w+2,(d+6)/3,5,"roofd",h+2.25) for i in range(3)]
    if roof=="tall": L+=[box(0,-d/2-2,w-10,d-8,3.2,"pane",h+2.25,roof=True),box(0,-d/2-2,w-7,d-5,.9,"roofd",h+5.4,roof=True)]
    if roof=="gable": L+=[*at(-(w+6)/4,-d/2+1.5,-90,h+2.2,[ramp(0,0,d+8,(w+6)/2,8,"roofd")]),*at((w+6)/4,-d/2+1.5,90,h+2.2,[ramp(0,0,d+8,(w+6)/2,8,"roofd")])]
    add(at(x,z,r,y,L)); sw=len(title)*1.75+6
    sign(x,z,r,y,0,6.6 if roof=="gable" else 5.4,sw,4.4,title,"wood" if roof=="gable" else "slate",acc,h+.9)
def plinth(x,z,r,y,lx,lz,w=8,d=3,h=2.4,lr=0): add(at(*pt(x,z,r,lx,lz),r+lr,y,[box(0,0,w,d,h,"slate"),box(0,0,w+.5,d+.5,.35,"plaster",h)]))
def planter(x,z,l,r=0): add(at(x,z,r,0,[box(0,0,l,4,1.6,"stoneb"),box(0,0,l-1,3,1.7,"hedge",1.2,soft=True)]))
def bench(x,z,r): add(at(x,z,r,0,[box(-3,0,.7,2,1.4,"slate"),box(3,0,.7,2,1.4,"slate"),box(0,0,8,2.4,.4,"wood",1.4),box(0,-1.1,8,.4,1.8,"wood",2)]))
def lampp(x,z): add(cyl(x,z,1.8,.7,"slate"),cyl(x,z,.6,12,"slate"),cyl(x,z,2.2,.35,"slate",13.3),deco([cyl(x,z,1.5,1.3,"lamp",12)]))
def tree(x,z,h,k="leaf"):
    add(cyl(x,z,h*.075+.6,h*.55,"trunk"),[dict(ball(x+a*h,z+b*h,s*h,k if i%2 else("leaf2" if k=="leaf" else k),c*h),soft=True) for i,(a,b,c,s) in enumerate(((0,0,.42,.52),(.17,.08,.36,.36),(-.15,.13,.38,.38),(.02,-.17,.4,.36)))])
def pine(x,z,h): add(cyl(x,z,h*.06+.4,h*.3,"trunk"),[dict(cyl(x,z,h*w,h*.2,"pine",h*y),soft=True) for w,y in((.44,.2),(.34,.38),(.24,.56),(.13,.74))])
def path(x0,z0,x1,z1,w):
    L=math.hypot(x1-x0,z1-z0); r=math.degrees(math.atan2(x1-x0,z1-z0)); add(at((x0+x1)/2,(z0+z1)/2,r,0,[box(0,0,w,L,1.2,"pave",-.8)]+[box(s*(w/2+.3),0,.8,L,1.35,"curb",-.8) for s in(-1,1)]))
def build():
    # ground ------------------------------------------------------------------
    T.append(("box",0,-6,10,480,12,430,"grass"))
    # walking areas
    add(cyl(0,0,104,1.3,"curb",-.85),cyl(0,0,102,1.3,"pave",-.8),deco([cyl(0,0,76,.1,"pave2",.46),cyl(0,0,72,.12,"pave",.46)]))
    path(0,50,0,139.5,26); path(0,-49,0,-84,26); path(-49,0,-160,0,26); path(49,0,70,0,26)
    path(-14,138,-88,128,9); path(14,136,84,140,9); path(84,140,82,96,9); path(150,112,166,112,8); path(30,-40,68,-88,9); path(-30,-40,-78,-92,9)
    add(cyl(0,166,56,1.3,"curb",-.85),cyl(0,166,54,1.3,"pave",-.78),cyl(-82,-98,36,1.2,"pave",-.8))
    # platform: a landing pad ----------------------------------------------------
    add(cyl(0,0,54,.9,"curb",.1),cyl(0,0,52,.9,"asphalt",.45),deco([cyl(0,0,47,.06,"line",1.33),cyl(0,0,45,.08,"asphalt",1.33)]))
    for i in range(8): a=math.radians(22.5+i*45); lampp(44*math.sin(a),44*math.cos(a)) if i%2 else planter(45*math.sin(a),45*math.cos(a),12,math.degrees(a))
    for a in(45,135,225,315): q=math.radians(a); bench(37*math.sin(q),37*math.cos(q),a+180)
    # avenue ------------------------------------------------------------------------
    for z in(64,84,112,132):
        for s in(-1,1): lampp(s*15.5,z)
    for s in(-1,1): tree(s*24,62,19)
    for s in(-1,1):
        for z in(80,116): planter(s*19.5,z,10,90)
    # fingerpost
    add(cyl(-17,54,.9,13,"slate"))
    sign(-17,54,0,0,-3.4,.9,11,2,"SHOPS","slate","aArm",10.4); sign(-17,54,0,0,4.4,.9,13,2,"TRAINING","slate","aRange",7.8); sign(-17,54,0,0,0,.9,16,2,"HALL OF FAME","slate","aHall",5.2)
    # shops --------------------------------------------------------------------------
    A=(-104,-22,0); shop(*A,66,40,15,"ARMORY","aArm")
    for i in range(4): lx=(i-1.5)*14.5; plinth(*A,.6,lx,-33); stand("Rifles",*A,0,lx,3.35,-33)
    for s,l in((-1,90),(1,-90)):
        for lz in(-22,-9): plinth(*A,.6,s*26,lz,lr=l); stand("Rifles",*A,0,s*26,3.35,lz,l)
    add(at(*A,0,[box(0,-15,16,5,2.6,"woodd",.6),box(0,-15,17,6,.4,"wood",3.2)])+at(*A,0,deco([box(i*14.5-21.75,-38.3,11,.3,7,"aArm",5) for i in range(4)])))
    B=(-104,22,180); shop(*B,66,40,15,"BULLET LAB","aLab","stoneb","saw")
    for i in range(4): lx=(i-1.5)*14.5; plinth(*B,.6,lx,-33,5,5); stand("Bullets",*B,0,lx,3.35,-33)
    for s,l in((-1,90),(1,-90)):
        for lz in(-22,-9): plinth(*B,.6,s*26,lz,5,5,lr=l); stand("Bullets",*B,0,s*26,3.35,lz,l)
    add(at(*B,0,[box(0,-15,18,6,3,"steel",.6),box(0,-15,19,7,.4,"slate",3.6),cyl(-5,-15,2,3,"pane",4),cyl(0,-15,2.4,2.2,"aLab",4),cyl(5,-15,1.6,3.6,"pane",4)]+[cyl(39,-12-i*11,9,17,"steel",-.2) for i in range(2)]+[cyl(39,-12-i*11,9.6,.8,"slate",12) for i in range(2)]+[hc(36,-17,10,1.6,"aLab",13)]))
    C=(-166,0,90); shop(*C,70,38,17,"SKIN STUDIO","aStu","plaster","tall")
    add(at(*C,0,[box(0,-28,60,9,1,"slate",.6),box(0,-28,58,8,.15,"plaster",1.6)]+deco([box((i-2.5)*9.6,-36.2,8,.3,11,"aStu" if i%2 else "cloth",1.8) for i in range(6)])+[box(s*29,-10,.6,9,9,"pane",1.4) for s in(-1,1)]+[cyl(0,-11,9,1.5,"cloth",.6),cyl(0,-11,3,3,"aStu",.6)]))
    for i in range(6): stand("Players",*C,0,(i-2.5)*9.6,1.75,-28)
    spot(*C,0,0,3.4,-17,"Your collection","Look inside","Collection","Players")
    # avenue: bank and gifts -----------------------------------------------------------
    D=(-27,98,90); shop(*D,44,30,14,"COIN BANK","aBank","stoneb")
    add(at(*D,0,[cyl(s*x,.6,2.2,14,"plaster",.6) for s in(-1,1) for x in(10,20)]+deco([q for q in [*at(0,-27.6,0,0,[dict(hc(0,0,1.4,13,"steel",1.4),r=90),dict(hc(0,.9,1.2,11,"stoneb",2.4),r=90),dict(hc(0,1.7,1,3.4,"gold",6.2),r=90)])]])+[box(-13,-15,9,4.5,3,"woodd",.6),box(13,-15,9,4.5,3,"woodd",.6)]))
    add(at(*D,0,[box(-15.4+(i%3)*2.4,-15,2,3.2,.9,"gold",3.6+(i//3)*.95) for i in range(5)]+[box(11+i*2,-15+(i%2)*1.2-.6,1.3,1.3,2+i%3*.8,"gem",3.6,20*i) for i in range(4)]))
    spot(*D,0,-13,4,-10.5,"Coins","Get coins","Shop","coins"); spot(*D,0,13,4,-10.5,"Gems","Get gems","Shop","coins")
    E=(27,98,-90); shop(*E,44,28,12,"DAILY","aGift","wood","gable")
    add(at(*E,0,[box(-11,-15,11,11,8,"plaster",.6),box(-11,-15,11.8,11.8,1.6,"aGift",8.6),box(-11,-15,2,11.3,8.1,"aGift",.6),box(-11,-15,11.3,2,8.1,"aGift",.6),box(-13,-15,3.4,1.4,1.6,"aGift",10.2,0),box(-9,-15,3.4,1.4,1.6,"aGift",10.2,0),box(11,-26,17,.5,9,"woodd",2)]+deco([box(6+i*5,-25.6,3.8,.2,5.4,"paper",3.6+(i%2)*.8) for i in range(3)])))
    spot(*E,0,-11,4,-7,"Daily gift","Open","Daily"); spot(*E,0,11,4,-21,"Quest board","Read","Quests")
    # hall of fame ---------------------------------------------------------------------
    add(box(0,-124,124,64,4.6,"stoneb",-.8),[box(0,-91+i*2.4,52,2.6,4.6-.8*i,"pave",-.8) for i in range(1,5)])
    H=(0,-104,0); 
    add(at(0,-104,0,3.8,[box(0,-20,92,38,.5,"pave",0),box(0,-38,92,1.4,19,"plaster",.5),box(-45,-28,1.4,20,19,"plaster",.5),box(45,-28,1.4,20,19,"plaster",.5)]+[cyl((i-3.5)*12.4,-2,2.8,18.4,"plaster",1.1) for i in range(8)]+[box((i-3.5)*12.4,-2,4,4,.8,"stoneb",.4) for i in range(8)]+[box(0,-19,102,46,2,"stoneb",19.5),box(0,-19,106,50,1.2,"roofd",21.5,roof=True),box(0,-22,70,28,3,"roofd",22.7,roof=True)]
       +deco([box(i*22,-20,1,28,.3,"lamp",19.2) for i in(-1.5,-.5,.5,1.5)]+[box(i*18,-37.1,12,.3,11,"slate",4) for i in(-2,-1,1,2)])
       +[box(0,-29,9,8,5,"gold",.5),box(-9.5,-29,9,8,3.4,"stoneb",.5),box(9.5,-29,9,8,2.4,"aLab",.5)]))
    sign(0,-104,0,3.8,0,4.3,40,4.6,"HALL OF FAME","slate","aHall",18.2)
    spot(0,-104,0,3.8,0,4,-22,"Hall of fame","See ranks","Ranks")
    for s in(-1,1): planter(s*40,-88.5,26); lampp(s*28,-84); add(cyl(s*34,-98,.6,24,"steel",3.8),deco([box(s*34+3.4,-98,6.4,.25,4,"aHall",22.6)]))
    # training: long range to the east --------------------------------------------------
    R=(70,0,-90); w=96
    add(at(*R,0,[box(0,-12,w,26,1.4,"stoneb",-.8),box(0,-12,w+6,32,.35,"wood",13.6),box(0,-12,w+7,33,1.2,"roofd",13.95,roof=True)]+[cyl(i*(w/2-2)/2,q,1.6,13,"slate",.6) for i in range(-2,3) for q in(-1,-23)]+[box((i-1.5)*23,-21.5,15,2.6,3.2,"woodd",.6) for i in range(4)]+[box((i-1.5)*23,-21.5,16,3.4,.35,"wood",3.8) for i in range(4)]+[box(i*23-46,-19,.5,9,6,"pane",.6) for i in range(5)]))
    sign(*R,0,0,3.4,38,4.4,"TRAINING RANGE","slate","aRange",13.6)
    spot(*R,0,-11.5,4,-17,"Practice","Fly a bullet","Fly"); spot(*R,0,11.5,4,-17,"Practice","Fly a bullet","Fly")
    add(at(*R,0,[box(57,1,13,.7,9,"woodd",1),box(52,1,.7,.7,2,"woodd",-.6),box(62,1,.7,.7,2,"woodd",-.6)]+deco([box(57,1.5,11.6,.3,7.6,"paper",1.7),box(54,1.7,3,.2,2.4,"aArm",5.4),box(59,1.7,4,.2,2,"aBank",3),box(57.4,1.7,2.4,.2,1.8,"aLab",6.4)])))
    spot(*R,0,57,4,4,"Map board","Visit a map","Play")
    for lx,lz,y in((-30,-48,0),(24,-58,0),(-10,-74,4),(36,-90,8),(-34,-104,5),(6,-122,0)):
        a,b=pt(70,0,-90,lx,lz); TARGETS.append((a,y,b,-90))
        if y: add(box(a,b,5,5,y-.4,"woodd"),box(a,b,6,6,.4,"wood",y-.4))
    for lx,lz,y,rr in((-14,-46,9,0),(10,-66,13,20),(30,-74,18,-20),(-18,-92,14,15),(-2,-110,10,0)):
        a,b=pt(70,0,-90,lx,lz); RINGS.append((a,y,b,-90+rr))
        add(at(a,b,-90+rr,0,[box(0,0,.7,.7,y-5.6,"slate")]))
    add(at(*R,0,[box(-20,-60,14,1.4,7,"wood",-.4),box(12,-84,16,1.4,9,"wood",-.4),box(-28,-84,1.4,16,8,"wood",-.4),box(26,-112,14,1.4,8,"wood",-.4),box(2,-54,5,5,5,"woodd",-.4,20),box(-6,-100,6,6,6,"woodd",-.4,40)]+[box(s*52,-82,3,112,7,"hedge",-.6,soft=False) for s in(-1,1)]+[box(0,-139,107,4,14,"woodd",-.6)]))
    # lake, lookout, fire ------------------------------------------------------------------
    T.append(("hole",118,-4,122,58,9,0,"water"))
    add(at(118,112,90,0,[box(0,0,8,66,.7,"wood",.3)]+[box(s*3.8,t*11,.5,.5,3,"woodd",.9) for s in(-1,1) for t in range(-3,4)]+[box(s*3.8,0,.4,66,.4,"woodd",3.7) for s in(-1,1)]))
    add(tower_legs(182,112,18,30,"woodd",0,10,1.8),box(182,112,24,24,1,"wood",30),box(182,112,28,28,1.2,"roofd",41,roof=True),[box(182+a*11,112+b*11,1,1,10,"woodd",31) for a in(-1,1) for b in(-1,1)],[box(182+s*11.6,112,.5,24,.6,"woodd",34) for s in(1,)],[box(182,112+s*11.6,24,.5,.6,"woodd",34) for s in(-1,1)])
    # stairs round the tower
    x,y=182,0
    seg=[((168,96),(196,96)),((198,98),(198,126)),((196,128),(168,128)),((166,126),(166,98))]
    for i,((a,b),(c,d)) in enumerate(seg): add(up(a,b,i*7.6+.2,c,d,(i+1)*7.6+(0 if i<3 else .4),5,"wood"),[box(c,d,1.2,1.2,(i+1)*7.6-1.2,"woodd")] ,box(*((198,96),(198,128),(166,128),(168,99))[i],6,6,1,"wood",(i+1)*7.6-1+(.4 if i==3 else 0)))
    add(box(173,100,8,8,1,"wood",30))
    spot_t=(182,112)
    add([box(74+9*math.cos(a),160+9*math.sin(a),6.5,2.2,1.8,"woodd",-.1,90-math.degrees(a)) for a in(0,1.05,2.1,3.15,4.2,5.25)],cyl(74,160,7,.8,"cliff",-.1),deco([cyl(74,160,4.6,.9,"slate",0)]),[at(74,160,r,0,[box(0,0,4,.8,.8,"trunk",.7)]) for r in(0,60,120)],deco([dict(ball(74,160,2.2,"fire",1.2))]))
    # climbing course ------------------------------------------------------------------------
    n=15
    for i in range(n):
        a=math.radians(100+i*21.5); r=33-(i%3)*2.2; h=2+i*2; xx,zz=-122+r*math.sin(a),124+r*math.cos(a)
        add(box(xx,zz,6.4,6.4,.9,"wood",h-.9,i*21.5),box(xx,zz,1.6,1.6,h-.9,"woodd",0))
    add(cyl(-122,124,18,1,"wood",31),cyl(-122,124,3,31,"woodd"),cyl(-122,124,.5,12,"steel",32),deco([box(-118.6,124,6.4,.25,4,"flag",39.6)]))
    sign(-93,132,45,0,0,0,18,3.6,"CLIMB","slate","aRange",5); add(at(-93,132,45,0,[box(s*7,0,.7,.7,5,"woodd") for s in(-1,1)]))
    # helicopter and quiet corner
    add(cyl(84,-106,46,1.2,"asphalt",-.8),deco([cyl(84,-106,40,.08,"line",.38),cyl(84,-106,38,.1,"asphalt",.38)])); q=heli(84,-106,-140,.4)
    for p in q: p["c"]={"cargo2":"heli1","dark":"slate","glass":"pane"}.get(p["c"],p["c"])
    add(q,crates(108,-86,20)); 
    for a in(0,72,144,216,288): t=math.radians(a); bench(-82+12*math.sin(t),-98+12*math.cos(t),a+180)
    tree(-82,-98,26)
    # edges: hedge line, hills and woods -------------------------------------------------------
    rng=random.Random(5)
    W=[(-226,-178,452),( 0,0,0)]
    for x,z,a,b in((-218,10,8,400),(222,10,8,400),(0,-186,450,8),(0,206,450,8)): add(box(x,z,a,b,60,"clear",-1))
    for i in range(64):
        a=i/64*2*math.pi; x,z=236*math.cos(a)*1.02,212*math.sin(a)+10; k=max(abs(x)/230,abs(z-10)/206); x,z=x/k*1.08,(z-10)/k*1.1+10
        r=rng.uniform(34,52); T.append(("ball",x*1.03,-r*rng.uniform(.52,.7),(z-10)*1.03+10,r*2,0,0,"cliff" if i%7==3 else "hill"))
    keep=[(0,0,60),(0,100,34),(0,166,34),(0,-120,76),(-104,-42,46),(-104,42,46),(-184,0,46),(-40,98,32),(42,98,32),(118,120,36),(182,112,30),(74,160,16),(-122,124,44),(84,-106,34),(-82,-98,26),(108,-86,10),(-52,-68,12),(50,-66,10),(-50,132,12),(50,138,12)]
    n=0
    for _ in range(4000):
        x,z=rng.uniform(-208,212),rng.uniform(-176,196)
        if any(math.hypot(x-a,z-b)<c for a,b,c in keep) or(54<x and abs(z)<58): continue
        if any(p["c"]=="trunk" and math.hypot(x-p["x"],z-p["z"])<15 for p in P): continue
        (pine if abs(x)>165 or z<-140 else tree)(x,z,rng.uniform(18,28)); n+=1
        if n>62: break
    for i in range(70):
        a=rng.uniform(0,2*math.pi); k=max(abs(math.cos(a)),abs(math.sin(a))); x,z=math.cos(a)/k*(238+rng.uniform(0,26)),math.sin(a)/k*(218+rng.uniform(0,22))+10
        y=max([t[2]+math.sqrt(max(0,(t[4]/2)**2-(x-t[1])**2-(z-t[3])**2)) for t in T if t[0]=="ball" and math.hypot(x-t[1],z-t[3])<t[4]/2]+[0]); i0=len(P); pine(x,z,rng.uniform(22,34))
        for q in P[i0:]: q["y"]+=y-1.5
build()
def terrain_mesh():
    o=[]
    for k,x,y,z,a,b,c,m in T:
        if k=="box": o.append(box(x,z,a,c,b,m,y-b/2))
        elif k=="ball": o.append(ball(x,z,a,m,y-a/2))
        else: o+=[cyl(x,z,a,.3,"water",-.25)]
    return o
