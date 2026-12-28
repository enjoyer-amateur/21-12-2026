"""Terrain of Frost Valley (terra.Ground). Used by edit.py and by the models that have to fit on it."""
import sys; sys.path.insert(0,'/root/mp')
import numpy as np, math, pickle, terra; from shape import *
CABINS=[(-168,96,34,26,20),(-104,132,30,24,-12),(-108,52,36,26,8),(-52,96,30,24,-30),(-196,24,28,24,80),(168,-96,34,26,20),(104,-134,30,24,-12),(196,-24,28,24,80),(54,-92,30,24,-30)]
FLAT=[(x,z,w+7,d+7,r) for x,z,w,d,r in CABINS]+[(104,-46,54,36,0)]
# trodden ways
MAIN=(0,1,2,3,7,8,10,13,15)
WAYS=[[(-206,150),(-182,128),(-140,112),(-128,90),(-78,72),(-62,30),(-40,10),(-16,0)],[(-140,112),(-74,116)],[(-78,72),(-40,74),(-8,74)],[(-190,46),(-170,60),(-140,72),(-128,90)],[(-62,30),(-40,46),(-17,52)],[(-196,2),(-168,4),(-124,24),(-62,30)],[(-124,24),(-122,6),(-114,-14),(-116,-34)],[(-124,24),(-60,-14),(-44,-46),(-17,-52)],[(-60,-14),(-56,-80),(-70,-126),(-40,-142),(-10,-142)],[(-206,150),(-216,90),(-222,30),(-196,2)],
[(16,0),(40,-10),(74,-24),(84,-68),(126,-86),(140,-112),(182,-128),(206,-150)],[(140,-112),(74,-116)],[(84,-68),(40,-74),(8,-74)],[(17,-52),(44,-52),(66,-26)],[(40,-10),(56,40),(66,78),(104,79),(172,79),(206,72)],[(17,52),(46,56),(60,74)],[(206,72),(214,10),(196,-2)],[(196,-2),(176,-52),(140,-70),(126,-86)],[(56,82),(52,140),(120,158),(120,124)],[(52,140),(10,142)],[(206,-150),(222,-90),(222,-30),(214,10)],[(120,158),(196,140),(206,72)],[(74,-24),(150,-10),(196,-2)]]
DRIFTS=[(-140,20,26,7,3.6,8),(-70,14,9,24,3.4,0),(-46,34,24,8,3.4,20),(-90,-116,26,9,3.2,10),(-178,-94,10,24,3.4,-15),(-84,92,12,22,3,60),(-30,146,10,26,3.4,-12),(-206,112,26,8,3,-20),(140,-4,24,7,3.4,0),(66,-10,9,22,3.4,10),(46,-28,22,8,3.4,20),(84,-96,11,20,2.8,60),(30,-146,10,26,3.4,-10),(56,16,22,8,3.4,40),(44,118,24,8,3.4,10),(196,36,10,22,3.2,-10),(206,-112,26,8,3,-20),(170,-150,22,8,3.2,8),(-172,152,22,8,3.2,10),(-40,-30,20,8,3,-30),(220,140,24,10,3.4,30),(-216,-140,24,10,3.4,30),(-176,-40,22,8,3,20)]
LIFT=[(-92.,-47.),(90.,50.)]; _t=lambda t:(LIFT[0][0]+(LIFT[1][0]-LIFT[0][0])*t,LIFT[0][1]+(LIFT[1][1]-LIFT[0][1])*t); MASTS=[_t(.135),_t(.37),_t(.645),_t(.85)]
PADS=[(-92,-47,11,11,7.0,7),(90,50,12,11,17.0,6),(132,48.5,30,13,20.4,7)] # level places on the hills: x,z,w,d,y,soft
def back(g):
    H=pickle.load(open('/root/v6/frost_valley/Back.pkl','rb'))[1]; N=H.shape[0]; q=1800/(N-1); u,v=(g.X+900)/q,(g.Z+900)/q; i,j=u.astype(int),v.astype(int); a,b=u-i,v-j; return (H[j,i]*(1-a)+H[j,i+1]*a)*(1-b)+(H[j+1,i]*(1-a)+H[j+1,i+1]*a)*b
def crag(x,z):
    """0..1: the rocky north west side of the west hill"""
    a=np.arctan2(np.asarray(z)-HILL[1],np.asarray(x)-HILL[0]); d=abs((a-math.radians(-148)+np.pi)%(2*np.pi)-np.pi); return 1-S(d,1.12,1.5)
CR=51.
def cr(a):
    """outline of the rock, a = angle"""
    return CR+3.2*np.sin(3*a+.6)+2.2*np.sin(7*a+1.1)
def westhill(x,z,n): # shelf 7 in the south and east, top 14, rock in the north west
    d=np.hypot(x-HILL[0],z-HILL[1]); c=crag(x,z); d1=d*(1+.07*n); e=np.hypot(x+124,z+66)*(1+.06*n); soft=7*(1-S(d1,41,60))+7*(1-S(e,21,34)); R_=cr(np.arctan2(np.asarray(z)-HILL[1],np.asarray(x)-HILL[0])); hard=np.where(d<R_+1.5,8.6+1.2*n+5.4*(1-S(e,26,44)),0)*(1-S(d,R_-2,R_+1.8)); return soft*(1-c)+hard*c
def minehill(x,z,n):
    """height of the mine hill, without the tunnel: rock in the west and north, snow slopes in the east and south"""
    x=np.asarray(x,float); z=np.asarray(z,float); dx,dz=x-MINE[0],z-MINE[1]; k=S(abs(dz),20,28); wob=1.8*np.sin(x*.13)+1.4*np.sin(x*.29+1); wv=1.6*np.sin(z*.17+.6)*k
    h=17.2+2.2*(1-S(abs(dz),21,38))+k*(.8*n+np.where(dz<0,5.6*np.exp(-((dx-12)/26)**2-((dz+33)/13)**2)-1.6*S(-dx,20,42),-2.2*S(dz,24,38)+1.4*np.sin(dx*.11)))
    west=S(dx+wv,-47,-43); north=S(dz-wob*.6,-46,-42); path=np.exp(-((dx-0)/15)**2); s1=1-S(dz+wob*.5,36,40); s2=1-S(dz,33,76); s3=1-S(dz,30,62); east=np.where(dx>16,np.maximum(s3,s2*path),np.maximum(s1,s2*path)); sth=np.where(dx>6,np.maximum(east,s2*path),east)
    e1=1-S(dx+3*np.sin(z*.1),44,80); e2=1-S(dx,46.5,50); w_=S(abs(dz),14,19); return h*west*north*sth*(e2*(1-w_)+e1*w_)
def ground(m=None):
    g=terra.Ground(W,D,96,0,'snow'); X,Z=g.X,g.Z; n1=g.noise(70,3); n2=g.noise(26,11,2); q=np.maximum(abs(X)-W/2,abs(Z)-D/2)
    free=.75*n1+.4*n2; g.h=np.clip(free,-.7,1.3)
    for x,z,w,d,h,r in DRIFTS: # wind drifts: long to one side, steep to the other
        a=math.radians(r); u,v=(X-x)*math.cos(a)-(Z-z)*math.sin(a),(X-x)*math.sin(a)+(Z-z)*math.cos(a); e=np.sqrt((u/(w*.62+3))**2+(v/np.where(v>0,d*.62+4.5,d*.62+2.5))**2); g.add(h*(1+.15*n2),(1-S(e,.12,1.0)))
    for x,z,w,d,r in FLAT: g.to(0,g.rect(x,z,w,d,r,9))
    way=np.zeros_like(g.h)
    way2=np.zeros_like(g.h)
    for i,p in enumerate(WAYS):
        way=np.maximum(way,g.line(p,5,6))
        if i in MAIN: way2=np.maximum(way2,g.line(p,4,5))
    g.h=g.h*(1-.85*way)-.32*way*(1-np.max([g.rect(x,z,w-8,d-8,r,3) for x,z,w,d,r in FLAT],0))
    # outside: the landscape
    b=back(g); t=np.where((Z<-180)&(abs(X)<170),S(q,2,42-34*(1-S(abs(X),110,168))),S(q,2,42)); g.h=np.where(q>0,g.h*(1-t)+(b+.35)*t,g.h)
    # hills
    h=westhill(X,Z,n2); rough=1-.7*S(h,1,6); g.h=np.where(h>.05,g.h*rough+h,g.h); mh=minehill(X,Z,n1); g.h=np.where(mh>.05,np.maximum(g.h*(1-S(mh,0,8)),0)+mh,g.h)
    for x,z,w,d_,y,so in PADS: g.to(y,g.rect(x,z,w,d_,0,so)*(g.h>2.5))
    tun=((abs(Z-MINE[1])<17)&(abs(X-MINE[0])<51))|((abs(Z-MINE[1])<14.5)&(X>MINE[0])&(X<202))|((abs(Z-MINE[1])<16)&(X<MINE[0]-46)&(X>62)); g.h=np.where(tun,-.1,g.h)
    # river: ice at -8, bank behind the cliff models, gullies as ways down
    d=abs(X-cx(Z)); side=np.where(X>cx(Z),1,-1); op=np.where(side>0,bank_open(1,Z),bank_open(-1,Z)); inn=(Z>-190)&(Z<176); k=S(d,hw(Z)+1.6,hw(Z)+5.4); soft=S(d,hw(Z)-2,hw(Z)+26); r=np.where(inn,k*(1-op)+soft*op,1); g.h=np.where(inn,-8*(1-r)+g.h*r,g.h)
    ice=(d<hw(Z)+1)&(Z>-200)&(Z<272); g.h=np.where(ice,-8,g.h)
    # rounding of the seam to the landscape, then below its mesh
    g.h=np.where(q>89,g.h-(q-89)*.9,g.h)
    sl=g.slope(); g.paint('ground',(way2>.6)*(n2<.34)*1.,.5); g.paint('snow',(h>1)*1.*(way2<.6)); g.paint('ground',tun*1.); g.steep('rock',.95); g.paint('ground',(op>.5)*(abs(d-hw(Z)-9)<12)*(way2>.45)*1.); g.paint('ice',ice*1.)
    return g
