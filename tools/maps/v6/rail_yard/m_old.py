"""Old models that this map keeps (crane, tanks, houses), with fewer pieces; collision = their hull parts."""
from kr import *
import props2 as P2, props, natural, kit
def old(n):
    m=P2.REG[n](); m.P=[]; return m
class H_:
    P=[]; soft=None
    def __init__(s,n): s.n=n
    def bake(s): return natural.NEW[s.n]
props.tank(0,0,22,20); props.tank(0,0,16,16)
MODELS={'Portal':lambda:old('Portal'),'Tank22x20':lambda:old('Tank22x20'),'Tank16x16':lambda:old('Tank16x16'),'HouseCottageM':lambda:H_('HouseCottage'),'HouseVillaM':lambda:H_('HouseVilla'),'HouseRowM':lambda:H_('HouseRow'),'HouseWorksM':lambda:H_('HouseWorks'),'HouseChurchM':lambda:H_('HouseChurch')}
