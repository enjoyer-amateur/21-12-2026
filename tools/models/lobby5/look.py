"""Which store texture (MaterialVariant) lies on which piece, and how the painted colours are changed for it"""
from ax import *
# name: base material, studs per tile, colour, normal, roughness, metalness | grade: grey, brighter r,g,b
MAT=dict(
 ArcBricks=('Brick',13,10823591803,10823574288,10823576515,0),
 ArcGrime=('Concrete',9,13868184455,13868212556,13868213594,0),
 ArcRock=('Rock',13,12252927381,12252931606,12252930716,0),
 ArcFloor=('Slate',15,120808608434029,94514217028433,82461002302354,0),
 ArcMoss=('Cobblestone',11,17173845733,17173845730,17173845642,0),
 ArcRust=('CorrodedMetal',9,9533229452,9533228628,9533227819,0),
 ArcBrass=('Metal',7,10287960205,10287965525,10287969104,10287962171),
 ArcWood=('Wood',6,14574385128,14574387887,14574385862,0),
 ArcBark=('Wood',3.5,12984567343,12984567336,12984567322,0),
 ArcCloth=('Fabric',7,13868184455,12190478533,12190479315,0),
 ArcLeaf=('Grass',5,12182612777,12182612927,12182615001,0))
IMG=dict(ArcBricks='bricks',ArcGrime='grime',ArcRock='rock',ArcFloor='floor',ArcMoss='moss',ArcRust='corr',ArcBrass='rust',ArcWood='wood',ArcCloth='grime',ArcBark='dry',ArcLeaf='leaf')
GRADE=dict(ArcBricks=(.42,1.85,1.85,1.87),ArcGrime=(.36,1.12,1.12,1.14),ArcRock=(.36,1.15,1.15,1.18),ArcFloor=(.3,1.95,2.05,2.25),ArcMoss=(.4,1.8,1.85,2.0),ArcRust=(.25,2.3,2.4,2.5),ArcBrass=(.18,1.12,1.25,1.5),ArcWood=(.25,1.05,1.05,1.05),ArcBark=(.3,1.5,1.45,1.45),ArcCloth=(.22,1.05,1.05,1.05),ArcLeaf=(.35,1.35,1.35,1.35))
ZONE=dict(Stone='ArcBricks',Trim='ArcGrime',Gold='ArcBrass',Wood='ArcWood',Cloth='ArcCloth',Leaf='ArcLeaf',Floor='ArcFloor',Base='ArcRock')
def tex(name,z):
    """name without Arc"""
    if z not in ZONE: return None
    if name[:4]=='Dead' or name=='Cypress' and z=='Wood': return 'ArcBark'
    if name[:4]=='Flag' or name=='Book' and z=='Cloth': return 'ArcCloth'
    if name in('RockA','RockB','RockC','Isle','Slab','RingA','RingB','DebrisA','DebrisB','DebrisC','DebrisD','LaneB'): return 'ArcRock'
    if z=='Stone' and name in('Pillar','Planter','LaneA','LaneC','LaneD','Lane'): return 'ArcMoss'
    if z=='Trim' and name in('Claw','Screen','Capsule','Lamp','Post','Brazier','Orbit','Stage'): return 'ArcRust'
    if z=='Trim' and name=='Bank': return 'ArcRust'
    if name in('Cup','CupRing'): return None
    return ZONE[z]
_G=np.random.default_rng(3).random((24,24,24))
def power(V,f=.16,lo=.1): # the light of old lamps: strong, weak and dead pieces
    from scipy.ndimage import map_coordinates
    q=map_coordinates(_G,((V*f)%24).T,order=1,mode='grid-wrap'); return np.clip((q-.3)*3.2,lo,1)[:,None]
WORN=('Armory','Lab','Studio','Range','Ranks','Daily','Bank','Monolith','Stage','Pad','Post','Lane','LaneA','LaneC')
def grade(name,z,C,V=None):
    t=tex(name,z)
    if not t:
        if z=='Glow' and name in WORN and V is not None: return np.clip(np.asarray(C)*power(V,.16 if name!='Post' else .5),0,1)
        return C
    d,*k=GRADE[t]; C=np.asarray(C); g=(C@A(.3,.55,.15))[:,None]; return np.clip((C*(1-d)+g*d)*A(*k),0,1)
