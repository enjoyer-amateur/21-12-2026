# runs inside edit(m). x east, z south, y up. Decks: y 0 (supply, living, process), 6 (drill, flare), 12 (helideck), -14 (pipe deck)
add=m.add; box,cyl,hc,ramp=K.box,K.cyl,K.hc,K.ramp; NEW=natural.NEW
hb=lambda *a,**k:add(hull(box(*a,**k)))
def M_(n,x,z,r=0,y=0,c='white',s=1,**k):
    n=('SoftRi' if n in HAND else 'Ri')+n; add([mod(n,x,z,r,y,c,k.get('sx',s),k.get('sy',s),k.get('sz',s))] if n in NEW else [])
def rails(x0,z0,x1,z1,y,gaps=()):
    """handrail along a deck edge; gaps = (from,to) along the line that stay open"""
    L_=math.hypot(x1-x0,z1-z0); ux,uz=(x1-x0)/L_,(z1-z0)/L_; r=math.degrees(math.atan2(-uz,ux)); t=0; S=[]
    for a,b in sorted(gaps)+[(L_,L_)]:
        if a-t>1.5: S.append((t,a))
        t=b
    for a,b in S:
        n=max(1,round((b-a)/13))
        for i in range(n): q=a+(b-a)*(i+.5)/n; M_('Rail12',x0+ux*q,z0+uz*q,r,y,sx=(b-a)/n/13); hb(x0+ux*q,z0+uz*q,(b-a)/n,.3,3.4,'rail',y,r)
def deck(x0,z0,x1,z1,y,col):
    W,D=x1-x0,z1-z0; add(hull(slab(x0,z0,x1,z1,y,(),2.4,'deck'))); add(mod(f'Deck{W}x{D}',(x0+x1)/2,(z0+z1)/2,0,y)); a,b=round(W/23),round(D/23)
    for i in range(a):
        for j in range(b): k='AABACA'[(i*5+j*7+int(abs(x0)))%6]; M_('Tile'+k,x0+W*(i+.5)/a,z0+D*(j+.5)/b,90*((i+2*j)%4) if abs(W/a-D/b)<.01 else 180*((i+j)%2),y,col,sx=W/a/24,sz=D/b/24)
    for x in(x0+9,x1-9):
        for z in(z0+9,z1-9): M_('Leg',x,z,(x*7+z*3)%360,y-46,sy=(44.6)/44.6); add(hull(cyl(x,z,9,44.6,'leg',y-46)))
LN=[0]
def lane(x0,z0,x1,z1,y):
    """painted walkway between two points"""
    LN[0]+=1; y+=.02+.06*(LN[0]%3); L_=math.hypot(x1-x0,z1-z0); n=max(1,round(L_/12)); r=math.degrees(math.atan2(-(z1-z0),x1-x0)); [M_('Lane',x0+(x1-x0)*(i+.5)/n,z0+(z1-z0)*(i+.5)/n,r,y,sx=L_/n/12) for i in range(n)]
def house(n,x,z,w,d,h,y,sides,dw): add(hull(K.at(x,z,0,y,K.hall(0,0,w,d,h,0,0,sides,'wall','roof',dw)))); M_(n,x,z,0,y)
C1,C2,C3,C4,C5='#a9b8bf','#aebfae','#bfa995','#aab9c3','#b8b0a2'
deck(-216,-14,-130,84,0,C1); deck(-106,10,-34,104,0,C2); deck(-60,-116,52,-24,6,C3); deck(4,16,96,108,0,C4); deck(90,-124,154,-50,6,C5)
add(hull(cyl(178,0,92,2.4,'deck',9.6))); M_('Helideck',178,0,0,12); M_('HeliTop',178,0,0,12); M_('Leg',178,0,0,-46,s=2.45,sy=1.24); add(hull(cyl(178,0,22,55,'leg',-46)))
# pipe deck below
add(hull(slab(-80,-20,110,10,-14,(),1.6,'grate')))
for i in range(10):
    for z in(-12.5,2.5): M_('Grate',-70.5+19*i,z,0,-14)
for x in(-60,0,60,104): M_('Leg',x,-5,0,-49,s=5/9,sy=34/44.6); add(hull(cyl(x,-5,5,34,'leg',-49)))
# bridges and stairs
add(up(-130,38,0,-106,38,0,12,'grate'),up(-34,78,0,4,78,0,11,'grate'),up(-48,10,0,-48,-25,6,11,'grate'),up(26,16,0,26,-25,6,10,'grate'),up(52,-88,6,90,-88,6,11,'grate'),up(95,34,0,140,26.2,12,11,'grate'),up(141,-50.5,6,148.6,-35.6,12,10,'grate'),up(-79,-6,-14,-131,-6,0,11,'grate'),up(104,9,-14,104,58,0,9,'grate'))
hb(100,63,17,12,1.4,'grate',-1.4); M_('Grate',102.6,63,0,0,sx=12.2/19,sz=12/15)
# --- supply deck (blue) ----------------------------------------------------------------------------------------------
M_('ModuleA',-160,35,-90,0,'#d9e3e6'); hb(-160,35,8.4,23.4,9.1,'cargo'); add(P1.container(-186,72,0,'yellow'),P1.container(-186,72,0,'cargo',9.1),P1.container(-172,-6,0,'cargo2',0,True)); M_('ModuleB',-160,65,90,0,'#4f8fb8'); hb(-160,65,8.4,23.4,9.1,'cargo2')
M_('CraneBig',-206,2,-28,0); add(hull(cyl(-206,2,6,36,'yellow'))); M_('Basket',-196,20,90,0); hb(-196,20,7,23,4.4,'cargo')
add(crates(-142,14,20)); M_('Tote',-138,52,0,0,'#e8ecea'); M_('Tote',-138,57,10,0,'#d8c98a'); M_('Tote',-138,62,0,0,'#e8ecea'); [hb(-138,z,4.4,4.4,4.9,'metal') for z in(52,57,62)]
add(kit.ladder_at(-186,72,23.4,8.4,0,0,18.2,'S',-6),kit.ladder_at(-160,35,23.4,8.4,90,0,9.1,'W'),P1.lamp(-134,80,24,180))
rails(-215.5,-13.5,-215.5,83.5,0,((62,70),)); rails(-215.5,83.5,-130.5,83.5,0); rails(-215.5,-13.5,-130.5,-13.5,0,((24,30),)); rails(-130.5,83.5,-130.5,-13.5,0,((38.5,52.5),(83,95.5)))
lane(-150,38,-130,38,0); lane(-150,-6,-131,-6,0); lane(-150,38,-150,-6,0); lane(-198,38,-172,38,0)
m.hide('tarp',-205,58,90,0,'Under the tarp by the crane'); m.hide('spot',-174,-6,90,0,'Inside the open container'); m.hide('barrels',-140,-6,-60,0,'Barrels at the lower stairs')
# --- living deck ---------------------------------------------------------------------------------------------------------
house('Quarters',-72,74,42,34,12,0,'WDWD',12); add([light(a,10.4,z,'#ffe9c4',26,1) for a in(-83,-61) for z in(67,81)],up(-56,51,0,-84,51,13,8,'stairs'),landing(-94,46.5,-84,55.9,13,[(-94,46.5,-94,55.9),(-94,46.5,-84,46.5)],[(-92.6,48),(-92.6,54.4)]))
add(box(-58,86,10,8,5,'metal',13),box(-86,86,8,8,4,'metal',13),mod('Dome',-54,62,0,13),hull(cyl(-54,62,4.4,6,'white',13)))
M_('ModuleA',-60,30,0,0,'#d9a83a'); hb(-60,30,23.4,8.4,9.1,'yellow'); M_('Rafts',-43.6,50,90,0); hb(-43.6,50,3.4,12,4,'white'); M_('Davit',-34,58,0,0); M_('Tote',-84,30,0,0,'#e8ecea'); M_('Tote',-89,30.4,8,0,'#c7d0d6'); [hb(x,30,4.4,4.4,4.9,'metal') for x in(-84,-89)]
add(box(-66,70,9,4,3,'wood'),box(-80,78,4,9,6.4,'seat'),MM.put('Kitchen',-80,59.4,12,3.4,2.6),P1.lamp(-38,98,24,180))
rails(-105.5,10.5,-105.5,103.5,0,((21.5,34),)); rails(-105.5,103.5,-34.5,103.5,0); rails(-34.5,103.5,-34.5,10.5,0,((19.5,31.5),(39,53))); rails(-105.5,10.5,-34.5,10.5,0,((51.5,63.5),(20,26)))
lane(-106,38,-48,38,0); lane(-48,38,-48,10,0); lane(-50,78,-34,78,0)
m.hide('vent',-70,80,200,13,'Air vent on the roof'); m.hide('loft',-56,80,-90,0,'Under the loft bed in the crew room'); m.hide('pipes',-96,14,0,0,'Pipe stack by the stairs'); add(P2.fx('chimney',-86,18.4,86))
# --- drill deck -------------------------------------------------------------------------------------------------------------
M_('DrillFloor',-6,-72,0,6); hb(-6,-72,34,34,5,'dark',6); M_('Derrick',-6,-72,0,11.1); hb(-6,-72,2.4,2.4,64,'dark',11); add(hull([box(-6+a*12.2,-72+b*12.2,2.4,2.4,16,'cargo',11) for a in(-1,1) for b in(-1,1)],[box(-6+a*10.2,-72+b*10.2,2.2,2.2,20,'cargo',27) for a in(-1,1) for b in(-1,1)],cyl(-6,-72,9,1.4,'yellow',11)))
for x,z,r in((-2,-50,0),(-28,-66.1,-90)): M_('DrillStair',x,z,r,6); add(hull(ramp(x,z,8,10,5,'grate',6,r)))
M_('DrillPipes',-42,-92,0,6); hb(-42,-92,30,15.6,5.4,'metal',6); add(P1.lamp(48,-112,24,180,6),box(8,-106,8,8,6,'metal',6),crates(-14,-38,30,6))
def tank2(x,z,d,h,y,face,c): sc=d/20; M_('StorageTank',x,z,face,y,c,s=sc,sy=h/26); add(hull(cyl(x,z,d,h,'light',y)),kit.ladder_at(x,z,d,d,face,y,y+h,'S',0,.3))
tank2(34,-103,16,16,6,90,'#e4e7e2'); tank2(34,-81,16,16,6,90,'#d7c9a2')
house('Shaker',-38,-52,22,18,11,6,'WDWD',9); add(kit.ladder_at(-38,-52,24,20,0,6,18,'N',-9),light(-38,14,-52,'#ffe9c4',24,1),P2.fx('steam',-31,18.4,-48,.6)); M_('ModuleC',22,-46,90,6,'#b0563c'); hb(22,-46,8.4,23.4,9.1,'cargo2',6)
rails(-59.5,-115.5,-59.5,-24.5,6); rails(-59.5,-115.5,51.5,-115.5,6); rails(51.5,-115.5,51.5,-24.5,6,((21.5,33.5),(70,76))); rails(-59.5,-24.5,51.5,-24.5,6,((5.5,17.5),(80.5,91),(50,56)))
lane(-48,-25,-20,-33,6); lane(-20,-33,26,-33,6); lane(14,-33,14,-88,6); lane(14,-88,52,-88,6)
m.hide('barrels',19,-92,60,6,'Behind the mud tanks'); m.hide('crate',-54,-34,180,6,'Hollow crate at the stairs'); m.hide('pipes',-20,-106,180,6,'Pipe rack')
# --- process deck --------------------------------------------------------------------------------------------------------------
tank2(24,94,20,26,0,180,'#e9ebe6'); tank2(50,94,20,26,0,180,'#d9dfe2'); M_('Cooler',77,94,180,0); add(hull(box(77,94,17.6,17.6,3.4,'light',7.4),box(77,94,6,5,5.4,'metal'),[box(77+a*8.2,94+b*8.2,1.1,1.1,8,'dark') for a in(-1,1) for b in(-1,0,1)]))
for z,c,r in((34,'#e6eaec',180),(48,'#e2ad45',0)): M_('Separator',34,z,r,0,c); add(hull(hc(34,z,29.4,8,'metal',2.4),box(25,z,1.6,8,2.4,'dark'),box(43,z,1.6,8,2.4,'dark')))
M_('OverRack',50,64,0,0); add(hull([box(50+x,64+s*5.6,1.4,1.4,14,'dark') for x in(-30,-10,10,30) for s in(-1,1)],[box(50+s*39.6,64,2.2,9.4,14,'metal') for s in(-1,1)],[box(50+s*36,64.1,1.8,7,18,'metal') for s in(-1,1)]))
house('PumpHouse',76,36,26,22,11,0,'DWWB',10); add(kit.ladder_at(76,36,28,24,0,0,12,'W',8),light(76,9,36,'#ffe9c4',26,1),MM.put('Workbench',84,40,3.2,9,2.4) if 0 else [])
M_('CraneSmall',8,30,150,0); add(hull(cyl(8,30,6,25,'yellow'))); add(crates(87,75.4,90),crates(12,55,90)); M_('FireMon',56,55,0,0); hb(56,55,2.6,2.6,4,'cargo'); M_('Tote',52,55,0,0,'#e8ecea'); hb(52,55,4.4,4.4,4.9,'metal'); add(P1.lamp(92,104,24,180))
rails(4.5,107.5,95.5,107.5,0); rails(4.5,107.5,4.5,16.5,0,((23.5,35.5),(60,66))); rails(95.5,107.5,95.5,16.5,0,((38,50.6),(67.5,79.5))); rails(4.5,16.5,95.5,16.5,0,((16.2,27),(50,56)))
rails(108.2,57.4,108.2,68.6,0); rails(108.2,68.6,95.6,68.6,0)
lane(4,78,95,78,0); lane(26,16,26,24,0) if 0 else None; lane(58,24,58,72,0); lane(58,34,62,34,0) if 0 else None
m.hide('spot',34,41,0,0,'Between the separators',(34,9,66)); m.hide('tarp',62,81.5,180,0,'Tarp between the tanks'); m.hide('rack',83.4,40,180,0,'Between the shelves in the pump house')
# --- flare deck --------------------------------------------------------------------------------------------------------------------
add(hull(K.tower_legs(138,-108,12,26,'metal',6,12,1.3),box(138,-108,3,3,98,'rust',6)),P2.fx('flare',138,108,-108,2.4),light(138,112,-108,'#ff9a4a',60,3))
M_('Separator',112,-74,0,6,'#e9edf2',sx=26/30,sy=.95,sz=.95); add(hull(hc(112,-74,26,7.6,'light',8.4),box(112,-74,17,7,2.4,'dark',6))); M_('Separator',112,-112,180,6,'#b5673f',sx=20/30,sy=.8,sz=.8); add(hull(hc(112,-112,20,6.4,'rust',8),box(112,-112,12,6,2,'dark',6)))
M_('ModuleB',146,-72,90,6,'#4d7d63'); hb(146,-72,8.4,23.4,9.1,'cargo2',6); add(crates(98,-98,40,6)); M_('HeatShield',124,-101,50,6); hb(124,-101,14.4,1,9.2,'metal',6,50)
rails(153.5,-123.5,153.5,-50.5,6); rails(90.5,-123.5,153.5,-123.5,6); rails(90.5,-123.5,90.5,-50.5,6,((29.5,41.5),)); rails(90.5,-50.5,153.5,-50.5,6,((44,57),(14,20)))
lane(90,-88,140,-88,6); lane(140,-88,141,-52,6)
m.hide('barrels',126,-90,30,6,'Barrels under the flare'); m.hide('crate',96,-114,0,6,'Crate behind the compressor')
M_('Flare',138,-108,0,6)
# --- helideck (red) ----------------------------------------------------------------------------------------------------------------
f=lambda n,a,R,c,**k:(178+R*math.cos(math.radians(a)),R*math.sin(math.radians(a)),90-a)
add(P1.heli(170,-3,205,12))
for n,a,c,w,d,h in(('ModuleA',184,'#e9edf0',23.4,8.4,9.1),('ModuleC',-62,'#c23b2c',23.4,8.4,9.1),('SlingLoad',46,'white',22,7.6,6)): x,z,r=f(n,a,36.5,c); M_(n,x,z,r+(180 if a!=46 else 0),12,c); hb(x,z,w,d,h,'cargo',12,r)
x,z,r=f('',92,36.5,0); add(P1.container(x,z,r,'cargo',12),kit.ladder_at(x,z,23.4,8.4,-2,12,21.1,'N',6)); x,z,r=f('',13,38.5,0); M_('FuelSkid',x,z,r,12); add(hull(K.at(x,z,r,12,[box(-3,0,15,6,7.4,'light'),box(8.6,-.4,4.4,5.4,5.4,'cargo'),box(0,0,24,7.4,.8,'dark')])))
add(P1.lamp(222.6,4,20,180,12) if 0 else []); M_('WindSock',178+44*math.cos(-1.9),44*math.sin(-1.9),0,12); [M_('FireMon',178+42.4*math.cos(a),42.4*math.sin(a),-math.degrees(a)+180,12) for a in(.95,-.62)]
m.hide('tarp',178+36*math.cos(-.42),36*math.sin(-.42),-90+24,12,'Tarp by the helipad'); [(M_('Tote',a,b,c,12,k),hb(a,b,4.4,4.4,4.9,'metal',12,c)) for a,b,c,k in((205.5,-9,20,'#e8ecea'),(214.5,-3.5,60,'#d8c98a'))]
# --- pipe deck -----------------------------------------------------------------------------------------------------------------------
for i in range(7): M_('PipeRun',-78+186*(i+.5)/7,-16,0,-14,sx=186/7/26)
for i in range(6): M_('PipeLow',-77+166*(i+.5)/6,8,0,-14,sx=166/6/28)
M_('PipeEnd',108,-16,0,-14); M_('PipeEnd',-78,-16,180,-14); M_('PipeEnd1',89,8,0,-14); M_('PipeEnd1',-77,8,180,-14)
add(hull(hc(15,-16,186,3,'rust',-12.9),hc(15,-16,186,3,'yellow',-9.5),hc(6,8,166,3,'metal',-12.9)))
for x in(-32,18,68): M_('Manifold',x,2,0,-14); hb(x,2,5.4,5,8,'metal',-14)
add(box(52,1,3,7,9,'dark',-14),box(-8,2,3,8,9,'dark',-14)); add(P2.fx('sparks',44,-12.6,-3,.9),light(20,-3.4,-8,'#ffe2b0',26,1),light(-45,-3.4,-6,'#ffe2b0',26,1),light(84,-3.4,-6,'#ffe2b0',26,1))
rails(-79.5,-19.6,109.5,-19.6,-14,((60,66),(128,134))); rails(-79.5,9.7,99,9.7,-14,((86,92),)); rails(109.5,-19.6,109.5,9.6,-14); rails(-79.5,-19.6,-79.5,-12,-14); rails(-79.5,0,-79.5,9.6,-14)
m.hide('barrels',-62,-1,180,-14,'Dark corner of the pipe deck'); m.hide('pipes',38,0,180,-14,'Between the pipes'); m.hide('crate',86,1,180,-14,'Crate under the process deck')
# --- sea: ship alongside, far away: rigs, tanker, wind park ------------------------------------------------------------------------------
W0=-39; M_('Ship',-272,24,90,W0); M_('FarRig',-620,-760,20,W0); M_('FarRig',860,-520,130,W0,s=.9); M_('Tanker',-820,520,35,W0); [M_('Turbine',520+150*i,760+60*(i%2),200+7*i,W0) for i in range(3)]
add(MM.put('Workbench',-38,-46.2,10,3.2,2.6,180,6)); add(box(-1000,0,18,1,.4,'dark',-60,deco=True)) # one plain part far below: the tools need at least one
S_=P2.sign; add(S_('CREW QUARTERS',-72,10.6,56.1,180,20,2.0,'#ffffff','#1d3d66'),S_('PUMP HOUSE',76,9.6,24.0,180,12,1.6,'#2b2e3b','#f2c230'))
