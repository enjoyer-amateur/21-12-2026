"""Frost Valley: the shape of the land. One description for the terrain (edit.py), the landscape mesh (back.py) and the cliffs (models.py)."""
import numpy as np, math
S=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((np.asarray(x,float)-a)/(b-a),0,1))
W,D=480,360
def cx(z):
    """middle of the river: straight under the bridges (z 0, +-52), swings between them, winds away south of the map"""
    z=np.asarray(z,float); return np.sin(np.pi*z/52)*(3.2+2.6*S(abs(z),52,90))*(1-S(abs(z),156,170))+S(z,185,330)*70+S(z,330,520)*110
def hw(z):
    """half width of the ice"""
    z=np.asarray(z,float); return 14.2+1.8*np.sin(np.pi*z/52)**2*(1+.5*np.sin(z*.21))+4*S(-z,120,165)
# ways down to the ice: (side, z, half width)
GULLY=[(-1,74,6.5),(1,-74,6.5),(1,142,6.5),(-1,-142,6.5)]
def bank_open(side,z):
    """0..1, 1 = the bank is a gully here"""
    o=np.zeros(np.shape(z))
    for s,q,w in GULLY:
        if s==side: o=np.maximum(o,1-S(abs(np.asarray(z,float)-q),w,w+7))
    return o
HILL=(-120.,-60.); MINE=(120.,79.) # west hill, mine hill
