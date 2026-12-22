"""Five map layouts for the sniper bullet game. Units: studs. x east, z south, y up. r = turn in degrees.
Piece types: box, cyl, room (walls + doors + optional roof), ramp (climbs towards local -z), hide, smoke, tree."""
import math
def P(t, x, z, **k): return dict(t=t, x=x, z=z, **k)
def box(x,z,w,d,h,r=0,y=0,c="wall",v=None,n=""): return P("box",x,z,w=w,d=d,h=h,r=r,y=y,c=c,v=v,n=n)
def cyl(x,z,w,h,y=0,c="wall",n=""): return P("cyl",x,z,w=w,d=w,h=h,r=0,y=y,c=c,n=n)
def room(x,z,w,d,h,r=0,y=0,doors="N",vents="",roof=True,c="wall",n=""): return P("room",x,z,w=w,d=d,h=h,r=r,y=y,doors=doors,vents=vents,roof=roof,c=c,n=n)
def ramp(x,z,w,d,h,r=0,y=0,c="path"): return P("ramp",x,z,w=w,d=d,h=h,r=r,y=y,c=c)
def hide(k,x,z,r=0,y=0): return P("hide",x,z,k=k,r=r,y=y)
def smoke(x,z,y=0): return P("smoke",x,z,y=y,r=0)
def tree(x,z,h=18,y=0): return P("tree",x,z,h=h,y=y,r=0)
def spin(p): q=dict(p); q["x"],q["z"],q["r"]=-p["x"],-p["z"],(p.get("r",0)+180)%360; return q
def both(half): return half+[spin(p) for p in half]
def slab(x0,z0,x1,z1,y,holes=(),th=2,c="floor"):
    """floor with rectangular holes, cut into plain rectangles"""
    xs=sorted({x0,x1,*[v for h in holes for v in (h[0],h[2])]}); zs=sorted({z0,z1,*[v for h in holes for v in (h[1],h[3])]}); out=[]
    for a,b in zip(zs,zs[1:]):
        run=None
        for c0,c1 in zip(xs,xs[1:]):
            hole=any(h[0]<=c0 and c1<=h[2] and h[1]<=a and b<=h[3] for h in holes)
            if not hole: run=(run[0],c1) if run else (c0,c1)
            if (hole or c1==x1) and run: out.append(box((run[0]+run[1])/2,(a+b)/2,run[1]-run[0],b-a,th,y=y-th,c=c)); run=None
    return out
def arc(R,h,gaps,vents=(),n=36,th=3,c="wall",y=0):
    """ring wall made of n straight pieces; gaps/vents = piece numbers, piece 0 points east"""
    out=[]; L=2*R*math.tan(math.pi/n)+th*.12
    for i in range(n):
        if i in gaps: continue
        a=360/n*i; out.append(box(R*math.cos(math.radians(a)),-R*math.sin(math.radians(a)),th,L,h,r=a,y=y,c=c,v=dict(a="x",o=0,y=4.6) if i in vents else None))
    return out
def pol(R,a): return R*math.cos(math.radians(a)),-R*math.sin(math.radians(a))
VX=lambda o=0,y=4.6: dict(a="x",o=o,y=y)
VZ=lambda o=0,y=4.6: dict(a="z",o=o,y=y)

def old_town():
    h=[ room(-104,74,42,30,14,15,doors="NE",vents="W",n="Bakery"), room(-52,112,44,26,14,-8,doors="NW",vents="E",n="Stable"),
        room(-128,14,30,44,16,-12,doors="SE",vents="N",n="Weaver"), room(-150,-62,34,40,18,6,doors="SE",vents="W",n="Granary"),
        room(-84,-56,46,30,16,28,doors="SW",vents="EN",n="Tea house"), room(-62,14,30,28,12,38,doors="NS",vents="W",n="Potter"),
        room(-104,-116,40,26,14,-10,doors="ES",vents="W",n="Smith"), room(-22,64,32,24,12,24,doors="SE",vents="N",n="Barber"),
        room(-28,-104,44,28,14,6,doors="WS",vents="E",n="Bath house"),
        box(-134,112,4,30,12,40), box(-150,72,30,4,12,-20,v=VZ()),
        box(-88,34,4,26,10,15,v=VX()), box(-40,-34,30,4,12,-30,v=VZ()), box(-64,-90,4,22,12,20,v=VX()), box(-14,30,24,3,3.4,-20,c="low"),
        box(-74,84,3,16,3.4,15,c="low"), box(-108,-28,12,3,3.4,30,c="low"),
        ramp(-36.5,31,6,24,12,38), ramp(-71,-22,7,38,4,18.4,y=13,c="wood"),
        box(-37,-68,3,16,11,28), box(-55,-19,3,14,3.4,-40,c="low"),
        hide("cart",-84,54,40), hide("hay",-20,118,0), hide("crate",-116,46,10), hide("hay",-128,-92,20), hide("cart",-52,-62,70), hide("barrels",-98,-10,0), hide("crate",-4,96,30), hide("barrels",-88,-92,0),
        smoke(-28,-10), smoke(-92,6), smoke(-74,-24) ]
    mid=[cyl(0,0,18,46,n="Minaret"), cyl(0,0,34,1.2,c="path")]
    return dict(name="Old Town", like="Crooked streets, open houses and one rooftop route", ground="sand", poly=[(-180,40),(-172,140),(-20,140),(20,128),(150,140),(180,20),(180,-40),(172,-140),(20,-140),(-20,-128),(-150,-140),(-180,-20)],
        pieces=slab(-180,-140,180,140,0)+mid+both(h), spawn=(-150,124,0), size=(360,280))

def ship():
    holes=[(-134,-10,-118,34),(118,-34,134,10),(-34,-26,34,26),(-92,-38,-88,-34),(88,34,92,38),(-62,40,-58,44),(58,-44,62,-40)]
    deck=slab(-170,-62,170,62,0,holes)+slab(-204,-50,-170,50,0)+slab(170,-50,204,50,0)+slab(-232,-34,-204,34,0)+slab(204,-34,232,34,0)
    hold=slab(-142,-58,142,58,-17)+[box(0,-59,288,3,15,y=-17),box(0,59,288,3,15,y=-17),box(-143.5,0,3,116,15,y=-17),box(143.5,0,3,116,15,y=-17)]
    rail=[box(0,-61.5,340,1,3.4,c="low"),box(0,61.5,340,1,3.4,c="low")]
    h=[ ramp(-126,12,16,44,17,180,y=-17), room(-168,0,28,66,16,doors="NSE",vents="W",n="Bridge"), box(-198,0,4,44,12,v=VX(12),n=""),
        room(-104,-48,40,11,10,doors="E",vents="N",c="cargo",n=""), box(-52,-49,40,10,10,c="cargo",v=VZ()),
        room(-88,20,11,40,10,doors="N",vents="SW",c="cargo2"), box(-64,20,10,40,10,c="cargo",v=VX()), box(-64,24,10,32,10,y=10,c="cargo2"), box(-46,-14,10,34,10,c="cargo2",v=VX()),
        box(-96,-20,36,10,10,c="cargo2",v=VZ()), box(-44,49,36,10,10,c="cargo"), room(2,-48,34,11,10,doors="W",vents="E",c="cargo2"),
        box(-8,40,3,3,14,c="metal"),
        ramp(-138,-48,8,26,11,-90,c="metal"), box(-78,-48,12.6,4,1,y=10,c="metal"), box(-24,-48,18.6,4,1,y=9.6,c="metal"),
        box(-90,0,40,3,13,y=-17,v=VZ()), box(-50,-30,3,50,13,y=-17,v=VX()), box(-84,40,34,3,13,y=-17,v=VZ()), box(-20,-44,3,26,13,y=-17,v=VX()), box(-14,12,12,12,8,y=-17,c="cargo"), box(-112,-34,14,12,9,y=-17,c="cargo2"),
        hide("locker",-159,16,-90), hide("crate",-76,48,0), hide("barrels",-36,-34,0), hide("crate",-122,-24,0), hide("locker",-139,-30,90,y=-17), hide("crate",-62,30,0,y=-17), hide("barrels",-34,-10,0,y=-17), hide("tarp",-190,-34,0),
        smoke(-40,34), smoke(-112,2), smoke(-72,-32), smoke(-70,16,-17) ]
    mid=[box(0,0,70,8,1,y=-1,c="metal"), box(0,0,8,8,30,y=-17,c="metal",n="Crane")]
    return dict(name="Cargo Ship", like="Long and narrow: open deck above, dark hold below", ground="sea", poly=[(-232,-34),(-204,-50),(-170,-62),(170,-62),(204,-50),(232,-34),(232,34),(204,50),(170,62),(-170,62),(-204,50),(-232,34)],
        pieces=deck+hold+rail+mid+both(h), spawn=(-214,0,0), size=(464,124), fall=-40)

def roofs():
    def b(x,z,w,d,y,r=0): return box(x,z,w,d,46,r=r,y=y-46,c="tower")
    h=[ b(0,146,96,46,0), b(-96,120,56,60,6), b(92,128,54,52,-10), b(-128,34,60,70,12), b(-52,58,44,48,0), b(40,62,58,46,-10), b(122,40,50,70,2),
        ramp(-58,138,10,20,6,90), ramp(56.5,140,10,17,10,90,y=-10), box(-40,102.5,10,41,1,y=-1,c="path"), ramp(24,104,10,38,10,180,y=-10),
        ramp(-112,79.5,10,21,6,0,y=6), ramp(-86,50,10,24,12,90), ramp(-38,25.5,10,17,10,0), ramp(32,28,10,22,20,0,y=-10),
        ramp(108,88.5,10,27,12,0,y=-10), ramp(83,56,10,28,12,-90,y=-10), box(67,93.5,8,17,1,y=-11,c="path"), ramp(138,11,10,20,10,0,y=2), ramp(-71.5,6,8,53,2,90,y=10),
        room(-20,146,20,18,11,doors="S",vents="N",c="hut"), box(26,132,3,16,9,v=VX(),c="hut"), box(0,126,34,3,10,v=VZ(8),c="hut",n="Billboard"),
        room(-104,128,24,20,11,y=6,doors="SE",vents="NW",c="hut"), box(-82,102,14,3,3.4,y=6,c="low"), cyl(-112,102,11,14,y=6,c="metal",n="Tank"),
        room(100,136,24,20,11,y=-10,doors="WN",vents="ES",c="hut"), box(82,114,3,14,9,y=-10,v=VX(),c="hut"),
        room(-140,42,22,30,11,y=12,doors="E",vents="WS",c="hut"), box(-116,20,16,3,10,y=12,v=VZ(),c="hut"), box(-112,56,3,12,3.4,y=12,c="low"),
        box(-58,66,3,16,9,v=VX(),c="hut"), box(-42,48,16,3,3.4,c="low"), cyl(-64,46,7,9,c="metal"),
        room(48,68,24,18,11,y=-10,doors="W",vents="E",c="hut"), box(26,58,3,14,9,y=-10,v=VX(),c="hut"),
        room(126,48,22,26,11,y=2,doors="W",vents="EN",c="hut"), box(110,26,3,14,3.4,y=2,c="low"),
        hide("locker",41,160,0), hide("vent",-78,136,0,y=6), hide("tarp",108,110,0,y=-10), hide("vent",-108,8,0,y=12), hide("tarp",-36,72,0), hide("locker",64,46,0,y=-10), hide("vent",106,14,0,y=2), hide("tarp",-148,14,0,y=12),
        smoke(-40,102), smoke(24,104,-5), smoke(83,56,-4), smoke(-71,6,11) ]
    mid=[box(0,0,90,34,46,y=10-46,c="tower"), box(-36,-6,3,12,9,y=10,v=VX(),c="hut"), box(36,6,3,12,9,y=10,v=VX(),c="hut"), box(0,0,26,14,14,y=10,c="hut",v=VX(),n="Helipad base"), box(-22,-10,3,12,3.4,y=10,c="low"), box(22,10,3,12,3.4,y=10,c="low")]
    return dict(name="Rooftop Run", like="Islands at six heights, bridges between, a fall is death", ground="void", poly=None, pieces=mid+both(h), spawn=(8,160,0), size=(330,350), fall=-30)

def reactor():
    g3=lambda *a:[v for k in a for v in (k,(k+18)%36)]
    rings=arc(158,18,[],n=48,th=4)+arc(112,16,g3(3,6,7,10,14,17),g3(1,5,8,12))+arc(68,16,g3(0,6,7,12),g3(3,9,15))+arc(28,20,g3(4,5),g3(0,9,13),n=36)
    h=[]
    for a,vent in ((18,0),(48,-10),(78,10),(118,0),(146,8)):
        x,z=pol(135,a); h.append(box(x,z,40,3,14,r=a,v=VZ(vent)))
    for a in (24,76,140):
        x,z=pol(96,a); h.append(box(x,z,20,3,14,r=a,v=VZ()))
    for a,k in ((34,"locker"),(62,"pipes"),(98,"crate"),(132,"barrels"),(158,"locker")): x,z=pol(148,a); h.append(hide(k,x,z,a-90))
    for a,k in ((10,"pipes"),(56,"crate"),(114,"barrels"),(164,"pipes")): x,z=pol(82,a); h.append(hide(k,x,z,a+90))
    for a in (4,42,92,160): x,z=pol(48,a); h.append(cyl(x,z,9,14,c="metal"))
    for a in (30,66,104,134): x,z=pol(127,a); h.append(box(x,z,10,3,3.4,r=a+40,c="low"))
    for R,a in ((90,40),(90,96),(130,98),(48,66)): x,z=pol(R,a); h.append(smoke(x,z))
    x,z=pol(134,174); h.append(box(*pol(120,176),3,26,14,r=176))
    # catwalk over the middle ring
    for a in range(20,71,10): x,z=pol(90,a); h.append(box(x,z,9,17,1,r=a,y=11,c="metal"))
    x,z=pol(90,5.6); h.append(ramp(x,z,9,30,12,r=5.6,c="metal"))
    mid=[cyl(0,0,12,30,c="glow",n="Core")]
    return dict(name="Reactor", like="Round: rings inside rings, always a second way around", ground="metal", poly="disc", pieces=[cyl(0,0,324,2,y=-2,c="floor")]+rings+mid+both(h), spawn=(-138,-14,0), size=(320,320))

def valley():
    def hill(x,z,a,n=3,h=6): return [cyl(x,z,a-i*a*.27,h,y=i*h,c="snow") for i in range(n)]
    h=hill(-92,-16,70,3)+hill(-196,-86,60,2)+[
        ramp(-92,24.5,10,18,6,0,c="snow"), ramp(-92,12.5,9,12,6,0,y=6,c="snow"), ramp(-196,-51.5,10,18,6,0,c="snow"),
        room(-164,84,34,26,12,24,doors="NE",vents="SW",c="wood",n="Cabin"), room(-96,126,30,24,12,-14,doors="NS",vents="E",c="wood",n="Cabin"), room(-30,70,38,24,12,40,doors="EW",vents="N",c="wood",n="Sawmill"),
        room(-128,-112,44,30,14,-20,doors="SE",vents="WN",c="metal2",n="Radar"), 
        box(-30,-162,100,16,26,8,c="rock"), box(-32,-118,84,14,26,8,c="rock",v=VZ(10)), box(-31,-140,92,42,4,8,y=22,c="rock",n="Cave"),
        box(-168,30,16,10,11,30,c="rock"), box(-52,-62,20,12,12,-25,c="rock",v=VX()), box(-22,24,13,20,12,20,c="rock"), box(-130,56,10,18,10,-40,c="rock"), box(-60,38,8,8,8,15,c="rock"), box(-212,20,10,22,12,10,c="rock"),
        box(-176,130,4,30,10,60,c="wood"), box(-206,96,4,26,10,-10,c="wood",v=VX()), box(-140,152,34,3,3.4,10,c="low"), box(-70,92,20,3,3.4,-30,c="low"), box(-150,-20,3,20,3.4,20,c="low"), box(-6,-84,18,3,3.4,30,c="low"),
        ]+[tree(x,z,s) for x,z,s in ((-120,96,20),(-56,104,17),(-44,128,22),(-10,108,18),(-152,56,21),(-182,54,18),(-196,-20,22),(-170,-44,19),(-206,-140,20),(-172,-146,17),(-150,-76,22),(-86,-78,18),(-70,-96,21),(-34,-86,17),(-52,2,19),(-8,152,21),(22,140,17),(-88,60,18),(-224,-40,20),(-60,152,18),(100,148,22),(26,84,18))]+[
        hide("bush",-140,40), hide("bush",-76,76), hide("snow",-46,-34,30), hide("bush",-186,-10), hide("snow",-104,-66,10), hide("hay",-172,104,24), hide("bush",-20,128), hide("snow",12,-108,60), hide("crate",-110,142,0), hide("snow",-34,-148,0), box(-56,-138,9,11,14,20,c="rock"), box(-4,-140,8,10,14,-15,c="rock"),
        smoke(-12,44), smoke(-32,-8), smoke(-128,24), smoke(-84,-100)]
    mid=[box(0,0,30,26,14,35,c="rock",v=VX(),n="Ice arch")]
    river=[(-34,-180),(-14,-90),(20,-40),(-20,40),(14,90),(34,180)]
    ice=[]
    for (x0,z0),(x1,z1) in zip(river,river[1:]): ice.append(box((x0+x1)/2,(z0+z1)/2,24,math.hypot(x1-x0,z1-z0)+4,.15,math.degrees(math.atan2(x1-x0,z1-z0)),c="ice"))
    return dict(name="Frost Valley", like="Biggest map: hills, forest, cabins and a cave", ground="snow", poly=[(-240,-60),(-222,-170),(-100,-180),(60,-172),(200,-180),(240,-70),(240,60),(222,170),(100,180),(-60,172),(-200,180),(-240,70)],
        pieces=slab(-240,-180,240,180,0)+ice+mid+both(h), spawn=(-196,148,0), size=(480,360), river=river)
MAPS=[old_town(),ship(),roofs(),reactor(),valley()]
