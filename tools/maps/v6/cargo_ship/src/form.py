"""Shape of the ship: one description for hull, decks, bulwark and collision."""
import numpy as np, math
S=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((np.asarray(x,float)-a)/(b-a),0,1))
XT=np.array([-226,-225.2,-222.5,-217,-208,-196,-160,-120,-80,-40,0,40,80,120,140,150,158,166,174,182,190,198,206,213,219,225,230,234,236.8,238.5]) # stations at the top
BT=np.array([38,42.5,46.3,49,50.4,51,51,51,51,51,51,51,51,51,51,51,50.7,50.1,48.9,47.0,44.3,40.6,35.6,30.2,24.6,17.8,11.4,6.0,2.6,0])     # half width there
XW=np.array([-219,-218.6,-217,-213,-206,-195,-160,-120,-80,-40,0,40,80,118,134,144,152,160,168,176,184,191,198,204,209.5,215,219,222.5,224.8,226]) # at the waterline
BW=np.array([24,27.5,31,36,42,47,50.4,51,51,51,51,51,51,50.6,49.6,47.8,45.6,42.8,39.2,35,30.2,25.6,20.8,16.6,12.8,9.0,5.9,3.4,1.6,0])
WL=-31.
def half(x): return np.interp(x,XT,BT)
def top(x): return 9.7*S(x,146,166)+1.5*S(x,190,238)      # upper edge of the side: bulwark round the bow
def shell(q,y0=None):
    """points of one side at height fraction q (0 = top edge, 1 = waterline, >1 below)"""
    f=np.clip(q,0,1.25); x=XT+(XW-XT)*f; b=BT+(BW-BT)*np.sign(f)*abs(f)**1.35; yt=top(XT); y=yt+(WL-yt)*f; return np.stack([x,y,b],1)
def at(x,y):
    """half width of the hull at a place on its side"""
    lo,hi=0,1.2
    for _ in range(30):
        q=(lo+hi)/2; p=shell(q); yy=np.interp(x,p[:,0],p[:,1])
        if yy>y: lo=q
        else: hi=q
    return float(np.interp(x,p[:,0],p[:,2]))
