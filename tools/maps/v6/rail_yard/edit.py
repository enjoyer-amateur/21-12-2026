"""Rail Yard v6: "Bullet Central", an old town station. Passengers north, goods in the middle, engines west, containers east.
The whole layout is built new here (old list thrown away); spawns, routes, smokes and hides are the old ones. Models: models.pkl, their hull parts for walking: hull.pkl (both from build.py)."""
import os, pickle, math, numpy as np
import kit as K, terra, props2 as P2, v6
import maps2 as MM
from maps2 import hall, crates, barrier, box_truck, fuel_truck, up, landing, ladder_at, box, cyl, hull, mod, light, sign, put, ladder
from props import tree, trees
from props2 import fx, sign as S
nature=False
# fewer collision parts for shared things: a container is one box, a lamp one post, a fence one thin wall
def container(x,z,r=0,c='cargo',y=0,open_=False): return MM.container(x,z,r,c,y,True) if open_ else hull(K.box(x,z,23.6,8.6,9,c,y,r))+[mod('Container',x,z,r,y,c)]
def lamp(x,z,h=22,r=0,y=0): return hull(K.box(x,z,.9,.9,h,'dark',y))+[p for p in MM.lamp(x,z,h,r,y) if p['s'] in('mod','light')]
def fence(x0,z0,x1,z1): return hull(K.box((x0+x1)/2,(z0+z1)/2,abs(x1-x0),.4,8,'dark'))+[p for p in MM.fence(x0,z0,x1,z1) if p['s']=='mod']
def tank(x,z,d,h,c='light',y=0,face=0): return [dict(p,m='Soft'+p['m']) if p['s']=='mod' else p for p in MM.tank(x,z,d,h,c,y,face)]
HERE=os.path.dirname(os.path.abspath(__file__)); HP=pickle.load(open(HERE+'/hull.pkl','rb')); SOLID={}
def pl(n,x,z,r=0,y=0,c='white',sx=1,sy=1,sz=1):
    """one of my models with its hull parts"""
    if n not in HP: return []
    q=[dict(p,x=p['x']*sx,z=p['z']*sz,w=p['w']*(sx if p['r']%180==0 else sz),d=p['d']*(sz if p['r']%180==0 else sx),y=p['y']*sy,h=p['h']*sy) for p in HP[n]]
    return hull(K.at(x,z,r,y,q))+[mod(HP['_name'][n],x,z,r,y,c,sx,sy,sz)]+([mod('SoftX'+n,x,z,r,y,c,sx,sy,sz)] if n in HP['_soft'] else [])
def line(x0,x1,z,n='TrackA',skip=()):
    """straight track of 43 stud pieces from x0 to x1, the last one stretched a little"""
    k=max(1,round((x1-x0)/43)); s=(x1-x0)/k; o=[]
    for i in range(k):
        x=x0+s*(i+.5); m=n if n!='TrackA' or (i*7+int(z))%3 else 'TrackB'; o+=pl(m,x,z,90,sz=s/43)
    return o
def cross(x,z0,z1,m):
    """crossover from line z0 at x to line z0+-24 at x+86"""
    g=1 if z1>z0 else -1; n='TrackSwL' if g<0 else 'TrackSwR'; return pl(n,x+21.5,z0,90)+pl(n,x+64.5,z1,270)
# --- where everything lies (also used by the ground) ------------------------------------------------------
LINES=[(-129,150,-102),(-215,156,-78),(-172,193.5,-54),(-248,215,-30),(-282,282,-6),(-172,215,18),(-172,215,42),(-141,172,66)]
BLD=[]  # floors that need level ground: x,z,w,d,r,y
def edit(m):
    m.P=[]; m.hides=[]; m.water=[]; A=m.add
    m.text=("The bridge sees every lane, so both teams want it, but nothing covers you up there. Down between the trains you only see your own lane.","The underpass and the station are the quiet ways round. The doors of the trains stand open: walk right through.")
    A(box(60,-119,1,1,1,'concrete',-1.2)) # one visible part inside the platform: view.py needs at least one
    edge(m); tracks(m); trains(m); west(m); station(m); tower(m); crane(m); south(m); small(m)
    m.areas=[("Engine shed",-222,-60),("Turntable",-170,140),("Footbridge",-44,-20),("Live line",80,-6),("Station",60,-92),("Signal box",204,-124),("Freight yard",186,108),("Underpass",0,103),("Warehouse",232,-60),("Mail yard",-150,-130),("Gardens",20,136)]
    m.routes=[("Live line",[(-150,-6,0),(0,-6,0),(150,-6,0)]),("Bridge and station",[(-180,-66,0),(-120,-90,0),(-44,-120,8),(-44,-90,18),(-44,-130,5),(-10,-114,2),(110,-114,2),(150,-90,0)]),("Underpass",[(-190,30,0),(-150,92,0),(-108,103,-4),(0,103,-8),(108,103,-4),(150,60,0)])]
def edge(m):
    A=m.add; W=257.4
    for g in(-1,1):
        A(pl('StreetArch',g*256,-6,0 if g<0 else 180),pl('ArchWing',g*W,-30.5,90),pl('ArchWing',g*W,18.5,-90))
    def run(x,z0,z1,n):
        s=(z1-z0)/n; A([pl('YardWall2' if i%3==1 else 'YardWall',x,z0+s*(i+.5),-90,sx=s/20) for i in range(n)])
    run(-W,-158,-144,1); run(-W,-120,-41.5,4); run(-W,29.5,158,6); run(W,-158,-41.5,6); run(W,29.5,50,1); run(W,74,158,4); A(pl('YardGate',-W,-132,90),pl('YardGate',W,62,90))
    A([pl('YardWall2' if i%2 else 'YardWall',16+19.6*(i+.5),-157.6,0,sx=.98) for i in range(5)],pl('YardGate',126,-157.6,0))
    def fen(x0,x1,z): n=round((x1-x0)/20); s=(x1-x0)/n; A([fence(x0+s*i,z,x0+s*(i+1),z) for i in range(n)])
    A([pl('YardWall2' if i%4==2 else 'YardWall',-256.6+20.9*(i+.5),-157.6,0,sx=1.045) for i in range(13)],[pl('YardWall',138.4+19.7*(i+.5),-157.6,0,sx=.985) for i in range(6)]); A([pl('YardWall',-256.6+20.4*(i+.5),157.6,0,sx=1.02) for i in range(6)],[pl('YardWall2' if i==2 else 'YardWall',154+20.5*(i+.5),157.6,0,sx=1.025) for i in range(5)]); fen(-134,153,158)
def tracks(m):
    A=m.add
    A(line(-282,282,-6,'TrackC'),line(-129,150,-102,'TrackC'))
    A(line(-172,-28,-78),line(15,156,-78),cross(-71,-54,-78,m),cross(-215,-78,-102,m))
    A(line(-172,-71,-54),line(-28,97,-54),line(140,193.5,-54),line(-203.4,54,-30),cross(54,-30,-54,m),line(97,215,-30))
    A(line(-172,65,18),line(108,215,18),cross(22,42,18,m),line(-98,22,42),line(65,215,42),line(-172,-141,42),line(-55,172,66),line(-141,-98,66))
    A(pl('TrackSwR',-119.5,42,90),pl('TrackSwR',-76.5,66,270)) # 42 -> 66 in the west
    A(pl('TrackBend',-141,66,0),pl('TrackAh',-200.2,127.7,90-14,sz=.86))
    for x,z,r in((152,-102,-90),(-217,-78,90),(158,-78,-90),(-174,-54,90),(195.5,-54,-90),(217,-30,-90),(-174,18,90),(217,18,-90),(-174,42,90),(217,42,-90),(174,66,-90)): A(pl('BufferStop',x,z,r))
    for x,z in((-192,-6),(-192,-30),(203,18),(203,-6),(203,-30),(203,42)): A(pl('Crossing',x,z,90))
def trains(m):
    A=m.add; GR,RD,BL,MA='#3a8f6c','#c4452f','#3f78b0','#8e2b2a'; lit=lambda x,z:light(x,11.2,z,'#fff0d0',22,.7); coach=lambda x,z,c,n='Coach':pl(n,x,z,0,0,c)+[lit(x,z)]
    # platform 1: the old express, doors level with the platform: walk through it
    A(coach(30,-102,MA,'CoachOld'),coach(79.4,-102,MA,'CoachOld'),pl('MainEngine',124,-102,0,0,MA))
    # -78: green local train with its engine, milk tanks, crates at the end of the line
    A(coach(-150,-78,GR),coach(-99,-78,GR),pl('YardEngine',-52,-78,0,0,BL),pl('TankMilk',40,-78,0,0,'#e9ecee'),pl('TankMilk',83,-78,180,0,'#e9ecee'),pl('FlatCrates',126,-78))
    # -54: open wagon, oil, red train, the derailed gravel wagon
    A(pl('OpenWagon',-140,-54,180,0,'#8d5a40'),pl('TankOil',-94,-54,0,0,'#d9a93a'),coach(20,-54,RD),coach(71,-54,RD),pl('Derailed',164,-52,0,0,'#7f6a55'))
    # -30: timber, gas, one green coach, main line engine
    A(pl('FlatLogs',-73,-30),pl('TankGas',-20,-30,0,0,'#eef0ee'),pl('HandCar',30,-30),coach(120,-30,GR),pl('MainEngine',172,-30,180,0,'#d2632f'))
    # 18: blue train, wagon under the bridge, oil
    A(coach(-147,18,BL),coach(-95.8,18,BL),pl('OpenWagon',-20,18,0,0,'#a5562f'),pl('TankOil',34,18,180,0,'#b04a30'),pl('OpenWagon',140,18,180,0,'#6f7f7a'))
    # 42: rusty wagon, crates, green train
    A(pl('OpenWagon',-84,42,180,0,'#9a4f33'),pl('FlatCrates',-4,42),coach(92,42,GR),coach(143,42,GR))
    # 66: yellow engine on its way to the turntable, water, container wagon, oil
    A(pl('YardEngine',-117,66,0,0,'#e0ac2c'),pl('TankGas',-30,66,0,0,'#9fd0c4'),pl('FlatBox',36,66),container(36,66,0,'cargo2',3.3),pl('TankOil',120,66,0,0,'#5f6f78'))
    # engines at home
    A(pl('YardEngine',-226,-30,0,0,'#3f6f5a'),pl('YardEngine',-170,118,20,0,BL))
    m.hide("spot",-99,-78,90,3.2,"In the green train",(-112,8,-60)); m.hide("spot",-140,-53,-90,3.1,"In the open wagon"); m.hide("spot",20,-54,0,3.2,"In the red train",(8,8,-36)); m.hide("spot",-22,18,90,3.1,"In the wagon under the bridge"); m.hide("spot",92,42,180,3.2,"In the last train",(104,8,24)); m.hide("spot",-84,43,-90,3.1,"In the rusty wagon"); m.hide("spot",140,19,-90,3.1,"In the eastern wagon")
def goods(n,x,z,r=0,y=0): return hull(K._crates0(x,z,r,y))+[mod(n,x,z,r,y)]
def rot(L,r): return L
def west(m):
    A=m.add
    # engine shed, containers beside each other, relay hut before the spawn
    A(pl('EngineShed',-226,-31),ladder_at(-226,-31,45.6,36,0,0,21,"W",10),[light(-226+x,13,-31+z,'#ffdca0',30,1.1) for x in(-11,10) for z in(-9,10)])
    A(container(-206,50,90,"cargo"),ladder_at(-206,50,23.4,8.4,90,0,9.1,"S",-6),container(-216,50,90,"cargo2"),pl('RelayHut',-207,11,0),fuel_truck(-235,51,90),pl('CoalBunker',-184,55),pl('WaterCrane',-147,77,90))
    A(pl('SleeperStack',-196,-64,8),pl('RailStack',-222,-62),pl('SleeperStack',-240,-66,-5),pl('CableSpool',-181,-16.5,4),pl('CableSpool',-176,-18,20))
    # oil corner: two tanks in a low wall with steps over it
    A(pl('BundWall',-219,88),tank(-231,86,22,20,"light",0,0),tank(-204,93,16,16,"light",0,90),pl('OilPump',-211,77),fx('vent',-206.8,6,77,.7))
    A(pl('TurnPit',-170,118,20),pl('Workshop',-226,130),ladder_at(-226,130,35.6,30,0,0,16,"W",9),[light(-226+x,9,130,'#ffdca0',28,1.1) for x in(-8,8)],fx('chimney',-236.9,21,120),fx('sparks',-217,4.4,141.4,.8))
    A(pl('WorkCamp',-137,122,200),fx('barrel',-137,3.6,122),pl('SleeperStack',-146,146,12),goods('GoodDrums',-196,146,15))
    m.hide("crate",-212,-43.4,-90,.3,"In the engine shed"); m.hide("barrels",-218,97,150,0,"Between the oil tanks"); m.hide("crate",-235,135,90,.3,"Crate in the workshop")
    A(S('ENGINE SHED',-203.2,17.5,-30,90,20,2.0,'#ffffff','#7a2320'),S('WORKSHOP',-208.2,13.4,130,90,13,1.5,'#ffffff','#7a2320'))
    # mail yard
    A(pl('MailDock',-146,-115),pl('ParcelCage',-155,-113,5,3),pl('ParcelCage',-150,-112.4,-4,3),pl('LuggageCart',-141.5,-112.6,0,3),pl('ParcelCage',-134,-117,90,3),pl('Forklift',-120,-128,200),box_truck(-94,-120,15,"light"),container(-214,-112,0,"cargo2"),container(-214,-102,0,"yellow"),lamp(-70,-112,26),lamp(-176,-112,26),goods('GoodBoxes',-122,-114,8))
    A(pl('SleeperStack',-240,-100,6),pl('CableSpool',-232,-86,75),pl('PostBox',-126.4,-124.5,0),S('MAIL',-146,13.2,-106.9,0,8,1.5,'#ffffff','#7a2320'))
    m.hide("spot",-91.5,-120.5,-75,2.8,"In the mail truck")
def station(m):
    A=m.add
    A(pl('Footbridge2',-44,-6,0,18),[light(-41,25.8,-6+q,'#ffdca0',26,1.2) for q in(-80,-48,40,76)],up(-44,130,0,-44,87,18,9,'stairs',False),up(-44,-142,0,-44,-99,18,9,'stairs',False),goods('GoodBoxes',-44,46,0,18) if 0 else [],pl('LuggageCart',-46.6,-52,90,18),pl('StationBench',-41.6,26,-90,18))
    A(pl('Platform',60,-119.4,0,2),pl('Canopy',60,-116,0,2),pl('TicketHall',70,-143),ladder_at(70,-143,71.6,24,0,0,18,"W",-7),ladder_at(60,-116,150.4,16.8,0,0,16.6,"W",5.2,.2),[light(x,12.6,-116,'#ffe2b0',26,1.1) for x in(9,77,111)],[light(70+x,11,-143,'#ffe2b0',32,1.2) for x in(-26,0,24)])
    A([pl('StationBench',x,-114.4,0,2) for x in(9,43,77)],[pl('StationBench',x,-118.4,180,2) for x in(9,77)],pl('Kiosk',20,-125.4,0,2),pl('LuggageCart',102,-126,180,2),pl('LuggageCart',-6,-124,80,2),pl('PostBox',34,-128.6,0,2),pl('ParcelCage',112,-127,0,2))
    A(pl('BikeRack',22,-149,0),pl('FlowerBed',12,-140,90),pl('FlowerBed',118,-138,90),pl('StationBench',4,-140,-90),hull(cyl(28,-140,2,8,'trunk')),tree('Broad',28,-140,21,0,40),trees(108,-153,17) if 0 else [],lamp(0,-146,26),lamp(138,-140,26,180),lamp(150,-91,26,180))
    A(S('BULLET CENTRAL',70,15.1,-130.55,0,26,2.2,'#ffffff','#1d3d66'),[S('PLATFORM 1',x,12.7,-107.4,0,9,1.5,'#ffffff','#1d5fbf') for x in(26,94)],S('TICKETS',50.7,11.2,-146.4,90,9,1.4,'#f1e2b8','#4a2f1c'))
    m.hide("vend",96,-148,-90,.3,"Snack machines in the ticket hall"); m.hide("tarp",120.4,-113.4,180,2,"Tarp on the platform")
def tower(m):
    A=m.add
    A(pl('SignalBox',196,-100),light(196,24.6,-100,'#ffe2b0',24,1),fx('chimney',190.5,38,-103,.8),up(172,-62,0,172,-86,9,8,"stairs",False),landing(168,-96,176,-86,9,[(168,-96,168,-86),(176,-96,176,-86)],[(169.4,-91),(174.6,-91)]),up(172,-96,9,172,-116,17.4,8,"stairs",False),landing(168,-124,192,-116,17.4,[(168,-124,168,-116),(168,-124,192,-124),(192,-124,192,-116)],[(169.4,-122.6),(190,-122.6)]))
    A(S('SIGNAL BOX 1',196,14.2,-90.1,0,12,1.5,'#ffffff','#1d3d66'),pl('RelayHut',232,-130,-90),pl('SleeperStack',236,-104,5),pl('RailStack',214,-142),pl('CableSpool',224,-90,30),pl('CableSpool',230,-91,75),pl('SleeperStack',158,-130,-8),pl('Hedge',222,-152,0),pl('Hedge',246,-146,90) if 0 else [],trees(244,-150,20),trees(160,-150,19),trees(200,-150,17))
    m.hide("power",193,-104,0,17.4,"Relay cabinets in the signal box")
def crane(m):
    A=m.add
    A(hull([box(x,z,4,4,44,"yellow") for x in(150,226) for z in(76,116)],[box(x,z,6,8.4,2.4,"yellow") for x in(150,226) for z in(76,116)],[box(x,96,2,38,2.6,"yellow",18) for x in(150,226)],box(188,76,82,4,5,"yellow",44),box(188,116,82,4,5,"yellow",44),box(176,96,8,46,4,"dark",49),box(176,96,8,8,4,"dark",40),box(176,96,.5,.5,16,"dark",24)),mod("SoftPortal",188,96),container(176,96,0,"cargo",15))
    A(container(166,128,0,"cargo2"),container(166,128,0,"light2",9.1),ladder_at(166,128,23.4,8.4,0,0,18.2,"S",0),container(192,128,0,"yellow"),container(218,128,0,"cargo"),container(218,128,0,"cargo2",9.1),container(208,96,90,"cargo",0,True),container(162,95,90,"yellow"),container(242,96,90,"light2"),container(242,122,90,"cargo2"))
    A(pl('ReachStacker',190,146,180),pl('Forklift',206,-72,60),box_truck(194,54,180,"cargo"),hall(232,-60,36,34,14,0,0,"WXWD","metal","roof"),ladder_at(232,-60,38,36,0,0,15,"E",8),pl('LoadGauge',154,66,90),lamp(140,88,26,0),lamp(246,146,26,180))
    A(barrier(224,8,90,2),pl('SleeperStack',214,-18,4),goods('Crates',226,-34,20),pl('CableSpool',226,30,10),goods('GoodBoxes',242,44,-10),S('WAREHOUSE',213.4,12.4,-60,-90,16,1.8,'#ffffff','#3f6d58'))
    m.hide("spot",208,96,180,0,"In the open container",(196,12,122)); m.hide("spot",197.4,54,90,2.8,"In the red truck"); m.hide("crate",240,-66,-90,0,"Crate in the warehouse")
def south(m):
    A=m.add
    A(pl('Underpass',0,103),up(-30.4,107.2,-8,-19.2,107.2,.1,4.4,'stairs',False),[light(x,-2.4,99,'#fff2d8',22,1) for x in(-51,-38,-10,14,38,58)],S('UNDERPASS',-59.2,2.2,103,-90,11,1.5,'#ffffff','#1d5fbf'),S('UNDERPASS',67.2,2.2,103,90,11,1.5,'#ffffff','#1d5fbf'))
    m.hide("crate",24,100.2,90,-8,"Works crate in the underpass"); m.hide("bush",-128,138,0,0,"Bush by the south fence"); m.hide("bush",96,152,0,0,"Bush behind the truck")
    A(box_truck(70,130,-8,"yellow"),barrier(-6,86,5,3),lamp(-90,86,26),lamp(80,86,26,180))
    # gardens of the railway people
    A(pl('Hedge',-31,138,90),pl('Hedge',53,140,90),pl('Hedge',-31,150.5,90,sx=.45) if 0 else [],pl('GardenShed',-18,148,0),pl('GreenHouse',4,149,0),pl('VegBed',-18,136,0),pl('BeanBed',-2,136,0),pl('FlowerBed',14,136,0),pl('VegBed',14,128,0),pl('BeanBed',-18,127,0),pl('GardenShed',42,149,0),pl('VegBed',40,137,0),pl('FlowerBed',40,128,0),pl('BeanBed',26,146,90),pl('StationBench',26,132,-90))
    A([pl('Picket',x,121.5,0) for x in(-24,-12,12,24,36,48)],pl('Picket',27,154.6,0) if 0 else [])
    A([trees(x,z,h) for x,z,h in((-100,140,21),(-84,148,19),(-113,150,23),(-62,146,17),(110,140,21),(126,152,18),(138,142,16),(-184,150,17))],pl('Hedge',-100,126,0),pl('Hedge',-78,128,4),pl('Hedge',82,146,90),pl('Hedge',112,130,-6),pl('SleeperStack',-68,136,20),pl('StationBench',-58,134,-90))
def small(m):
    A=m.add
    # levers and dwarf signals at the points, masts, goods in the lanes
    for x,z in((-212,-71),(-126,-109) if 0 else (-134,-94.5),(-68,-47),(11,-85) if 0 else (12,-71),(57,-37) if 0 else (57,-22.8),(137,-61),(25,49),(105,11) if 0 else (105,25.2),(-138,35),(-58,73)): A(pl('PointLever',x,z,90))
    for x,z,r in((-206,-85,90),(-60,-61.3,90),(66,-23,90),(34,49,90),(-128,35,90),(-66,73.2,-90),(148,-61,-90),(118,25,-90)): A(pl('DwarfSignal',x,z,r))
    for x,z,r in((-186,-17.6,90),(-104,-66,90),(196,5.6,-90),(124,30,-90)): A(pl('SignalMast',x,z,r))
    A(pl('RailStack',-128,30,1),pl('SleeperStack',-64,30,6),pl('CableSpool',4,30,10),pl('CableSpool',13,-90,4),pl('CableSpool',18.5,-89.4,80),pl('SleeperStack',96,-66,12),pl('RailStack',-6,54,-1),pl('RailStack',62,54,1),pl('SleeperStack',160,30,5),pl('CableSpool',-130,-42,-6),pl('CableSpool',-124,-41,20),pl('SleeperStack',-24,-90,-6),pl('RailStack',36,-42,1),pl('WorkCamp',122,-42.4,5),fx('barrel',122,3.6,-42.4),goods('Crates',140,54,-12),goods('GoodCases',-156,54,5) if 0 else [],pl('CableSpool',110,-90,-8),pl('CableSpool',116,-89,50),lamp(-120,-42,26) if 0 else lamp(-110,-42,26),lamp(60,30,26) if 0 else lamp(120,54,26),lamp(0,-66+0,26) if 0 else lamp(44,-66,26),lamp(186,-68,26,180) if 0 else [])
    A([pl('Hedge',-248+21*i,163.6,0,sx=1.07,sy=1.1) for i in range(24)])
# --- ground ------------------------------------------------------------------------------------------------
def ground(m):
    g=terra.Ground(520,320,64,0,'ground'); X,Z=g.X,g.Z; out=np.maximum(abs(X)-260,abs(Z)-160); S=terra.smooth; n1,n2,n3=g.noise(34,3),g.noise(15,8),g.noise(70,5)
    g.h=.2*n1+.1*n2-.05; tr=np.zeros(X.shape)
    for x0,x1,z in LINES: tr=np.maximum(tr,g.line([(x0,z),(x1,z)],5,5))
    br=[[(-215+86*t,-78-24*float(S(t))) for t in np.linspace(0,1,9)],[(-71+86*t,-54-24*float(S(t))) for t in np.linspace(0,1,9)],[(54+86*t,-30-24*float(S(t))) for t in np.linspace(0,1,9)],[(22+86*t,42-24*float(S(t))) for t in np.linspace(0,1,9)],[(-141+86*t,42+24*float(S(t))) for t in np.linspace(0,1,9)],[(-141-29*math.sin(a),95-29*math.cos(a)) for a in np.linspace(0,1.57,7)]]
    for p in br: tr=np.maximum(tr,g.line(p,5,5))
    wide=np.zeros(X.shape)
    for x0,x1,z in LINES: wide=np.maximum(wide,g.line([(x0,z),(x1,z)],11,3))
    for p in br: wide=np.maximum(wide,g.line(p,11,3))
    # ruts and paths between the lines
    g.paint('mud',S((n2+.25*n3-.12)*3)); g.paint('slate',wide*(.75+.5*n2)); g.paint('basalt',np.maximum(g.rect(-222,-34,66,70,0,8),g.disc(-172,116,42,10))*(.75+.4*n2),.45)
    for p in PATHS: g.paint('sandstone' if 0 else 'ground',g.line(p,5,3))
    # north: loading road, station square; east: concrete under the crane, truck lane
    g.paint('cobblestone',g.rect(74,-143,152,34,0,2)); g.paint('asphalt',np.maximum(g.line([(-275,-132),(-110,-132),(-76,-128)],16,3),g.rect(-94,-122,44,18,10,3))); g.paint('concrete',g.rect(190,102,104,72,0,2)*(1.1-.0*n2)); g.paint('asphalt',g.line([(275,62),(204,60)],16,3)); g.paint('asphalt',g.line([(126,-140),(126,-175)],18,3)); g.paint('concrete',g.rect(232,-60,44,46,0,2))
    # grass at the rim and on the south strip
    gr=np.maximum.reduce([S((abs(Z)-148+3*n2)/3),S((abs(X)-250+3*n2)/3)*(abs(Z+6)>15),g.rect(5,138,290,34,0,6)*S((n3+n2*.6+.75)*2.5),g.rect(212,-136,96,40,0,8)*S((n3+n2+.2)*3)]); keep=(g.m==terra.MATS.index('ground'))|(g.m==terra.MATS.index('mud')); g.paint('grass',gr*keep,.5); g.paint('leafygrass',gr*keep*S((n2-.1)*4),.5)
    g.h=g.h+.35*n2*np.clip(gr,0,1)*(tr<.05); g.to(.15,tr)
    # everything that stands on the ground stands level
    for p in m.P:
        if p['s'] in('box','cyl','ramp') and not p.get('deco') and -.6<=p['y']<=.45 and max(p['w'],p['d'])<90 and p['h']>.3 and p['c']!='clear': z=np.maximum(0,g.rect(p['x'],p['z'],p['w']+2,p['d']+2,p['r'],4)); g.h=np.where(z>0,np.where(tr>.5,g.h,g.h*(1-z)+(-.12)*z),g.h)
    # underpass and turntable pit
    g.to(-.12,g.rect(0,103,262,30,0,3)); g.hole((abs(X)<120)&(abs(Z-103)<10.5))
    g.to(-1.7,(np.hypot(X+170,Z-118)<21.8).astype(float)); 
    g.h=np.where((X>-243)&(X<-208)&(abs(Z+30)<2.5),-2.2,g.h) # inspection pit in the shed
    # outside: bank behind the fences, the embankment of the street over the live line, level roads at the gates
    bank=S((out+1)/10)*(1-S((out-15)/14))*(3.2+1.6*n1+.6*n2); gate=np.maximum.reduce([g.line([(-330,-132),(-250,-132)],18,10),g.line([(330,62),(250,62)],18,10),g.line([(126,-230),(126,-150)],20,10)]); bank=bank*(1-gate); g.h=g.h*(1-S(out/3))+bank*(out>-1); g.paint('grass',(out>0).astype(float)); g.paint('leafygrass',(out>0)*S((n2-.05)*4)); g.paint('asphalt',np.maximum.reduce([g.line([(-330,-132),(-262,-132)],16,2),g.line([(330,62),(262,62)],16,2),g.line([(126,-230),(126,-162)],18,2)]))
    side=abs(X)-256; dz=Z+6; north=np.clip(1-(abs(dz)-13)/66,0,1); south=np.clip(1-(abs(dz)-13)/36,0,1); top=17.4*np.where(dz<0,S(north),S(south)); H_=top*S((side-1.5)/9)*(1-S((side-34)/20)); H_=np.where(side>27,top*(1-S((side-34)/22)),H_); road=(side>5)&(side<28); H_=np.where((side>8)&(side<27),top,H_); q=(side>1)&(top>0); g.h=np.where(q,np.maximum(g.h,H_),g.h); g.paint('asphalt',((side>7)&(side<25)&(top>.2)).astype(float))
    inn=(side>-3)&(side<31)&(abs(dz)<9); g.h=np.where(inn,-.1,g.h); inn2=(side>-3)&(side<31)&(abs(dz)>=9)&(abs(dz)<13); g.h=np.where(inn2,np.where(side<1,0,16.6),g.h); g.paint('slate',inn.astype(float))
    # meets the landscape
    L=landscape(X,Z); t=S((out-24)/22); g.h=np.where(np.isnan(g.h),g.h,g.h*(1-t)+(L+.25)*t); g.h=np.where(out>49,g.h-(out-49)*.3,g.h); return g
PATHS=[[(-200,-66),(-60,-66),(0,-66),(96,-66),(190,-66)],[(-230,20),(-190,4),(-60,6),(100,6),(200,6),(236,-18)],[(-200,30),(-150,30),(0,30),(180,30)],[(-190,30),(-150,88),(-124,103)],[(124,103),(150,60)],[(-44,130),(-44,146)],[(-190,-90),(-60,-92),(0,-90),(150,-90)]]
def landscape(X,Z):
    import natural; H=natural._b('Rail Yard')[1]; N=H.shape[0]; q=1800/(N-1); u,v=(X+900)/q,(Z+900)/q; i,j=u.astype(int),v.astype(int); a,b=u-i,v-j; return (H[j,i]*(1-a)+H[j,i+1]*a)*(1-b)+(H[j+1,i]*(1-a)+H[j+1,i+1]*a)*b
def late(m):
    import natural; r=np.random.default_rng(23); m.add(houses(m,r)); H_=[(p['x'],p['z']) for p in m.P if p['s']=='mod' and p['m'].startswith('House')]; T=[]
    for _ in range(900): # trees between the houses
        if len(T)>=46: break
        q=r.choice([r.uniform(11,20),r.uniform(49,51),r.uniform(74,76),r.uniform(104,122),r.uniform(160,230)]); x,z=natural.rim(m,r,q)
        if any((x-a)**2+(z-b)**2<(27 if q>77 or q<48 else 23)**2 for a,b in H_) or any((x-a)**2+(z-b)**2<196 for a,b in T) or any(abs(x-a)<e and abs(z-b)<f for a,b,e,f in FREE): continue
        T.append((x,z)); y=float(m.G.at(x,z)) if q<30 else natural.height(m.name,x,z); m.add(tree('Broad' if r.random()<.75 else 'Fir',x,z,float(r.uniform(15,26)),y-.6,float(r.uniform(0,360))))
    # weeds on the grass, along the walls and on the quiet lines
    L=natural.busy(m); natural.GR[0]=m.G; k=0
    for _ in range(1500):
        if k>=80: break
        x,z=r.uniform(-255,255),r.uniform(-156,156)
        if not(m.G.mat(x,z) in('grass','leafygrass') or r.random()<.10): continue
        y=natural.ground(L,x,z,1.0)
        if y is None or m.G.mat(x,z) in('asphalt','concrete','cobblestone'): continue
        q=r.random(); m.add(tree('Tuft' if q<.7 else('Flower1','Flower2','Flower4')[int(q*50)%3],x,z,float(r.uniform(1.2,2.3)),y,float(r.uniform(0,360)))); k+=1
def houses(m,r):
    """first row: the detailed houses; behind them plain ones, only roofs and upper windows can be seen"""
    import natural; o=[]; W,D=m.size; COL=natural.COL; SZ={'HouseCottage':(27,20),'HouseVilla':(30,21),'HouseRow':(49,20),'HouseFar1':(28,20),'HouseFar2':(48,20),'HouseFar3':(42,20),'HouseFar4':(30,22),'HouseWorks':(56,34)}
    def side(q,face,kinds,gap,skip):
        for L,ox,oz,ux,uz,nx,nz in((W+1.2*q,0,-D/2-q,1,0,0,-1),(W+1.2*q,0,D/2+q,1,0,0,1),(D,W/2+q,0,0,1,1,0),(D,-W/2-q,0,0,1,-1,0)):
            t=-L/2+r.uniform(0,6)
            while t<L/2:
                k=kinds[r.integers(len(kinds))]; w,d=SZ[k]
                if t+w>L/2: break
                c=t+w/2; t+=w+r.uniform(*gap)
                if r.random()<skip: continue
                x,z=ox+ux*c,oz+uz*c
                if q<50 and any(abs(x-a)<e and abs(z-b)<f for a,b,e,f in FREE): continue
                a=math.degrees(math.atan2(nx*face,nz*face)); y=min(natural.height(m.name,x+i,z+j) for i in(-9,0,9) for j in(-9,0,9))+.9; o.append(mod(k if 'Far' in k else k+'M',x,z,a,y,COL[r.integers(len(COL))]))
    side(37,1,['HouseCottage','HouseRow','HouseCottage','HouseVilla','HouseCottage','HouseFar4','HouseCottage'],(9,20),.1); side(88,-1,['HouseFar2','HouseFar1','HouseFar4','HouseFar1','HouseFar3'],(8,18),.1); side(136,1,['HouseFar3','HouseFar2','HouseFar4'],(16,50),.2)
    o+=[mod('HouseChurchM',150,-D/2-150,0,natural.height(m.name,150,-D/2-150)+.6),mod('HouseWorksM',-330,-196,120,natural.height(m.name,-330,-196)+.6)]; return [p for p in o if not(p['m']=='HouseFar3' and abs(p['x']-150)<40 and p['z']<-280)]
FREE=[(-300,-6,40,50),(300,-6,40,50),(-300,-132,40,24),(300,62,40,24),(126,-200,36,40)]
