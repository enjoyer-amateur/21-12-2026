"""Landscape round Frost Valley (Back.pkl): like nat/lands.py snowy(), but the river comes over a cliff in the north and leaves through a gorge in the south. Nothing under the terrain."""
import sys,pickle; sys.path.insert(0,'/root/nat'); sys.path.insert(0,'/root/v6/frost_valley/src')
import lands as L; from lands import *; import shape as Q
def make():
    W,D=480,360; q=edge(W,D); wx,wz=X+60*fbm(1/300,3,50),Z+60*fbm(1/300,3,60); c=Q.cx(Z); gap=np.exp(-((X-c)/70)**2)*(Z>0)*(1-S(q,380,470)); m=S(q,60,320)*(1-.86*gap)
    h=S(q,6,110)*(9+10*fbm(1/120,4,3))*(1-.7*gap)+m*(40+265*fbm(1/420,7,7,wx,wz,True,.48))+S(q,30,200)*10*fbm(1/45,3,9)*(1-.8*gap)
    e,fl=erode(h,260000,60,slope=1.15,it=45); h=np.where(q>4,e,h)
    n0=fbm(1/60,3,17); plat=S(-Z,190,200)*(1-S(np.abs(X)+22*n0,62,140)); h=np.maximum(h,h*(1-plat)+(33+5*n0+.10*np.clip(-Z-200,0,400))*plat); fall=np.exp(-(X/9)**2)*S(-Z,190,200)*(1-S(-Z,420,520)); h=h-5*fall
    ch=(1-S(np.abs(X-c)-Q.hw(Z),0,16))*S(Z,170,178)*(1-S(Z,520,560)); h=h*(1-ch)-8*ch
    sl=slopeof(h); n=fbm(1/36,4,11); rock=S(sl+.45*n+.2*fbm(1/13,2,77),.84,1.02)*(1-ch); sh=shade(h)
    col=mix('#f3f7fc','#cfdeee',np.clip(.5+.7*fbm(1/80,3,4)-.6*sh,0,1)); col=mix(col,mix('#808a9a','#566074',np.clip(.5+n+.25*np.sin(h*.55+4*n),0,1)),rock); col=mix(col,'#a9cbe0',S(ch,.75,.95)); col=col*(1+.26*np.clip(sh,-1,.6))[...,None]
    out,sm,h2=build(h,np.where(rock>.5,'K','S'),col,W,D,40000,inner=-84,crisp=62); return out,h
if __name__=='__main__':
    o,h=make(); pickle.dump((o,h.astype(np.float32)),open('/root/v6/frost_valley/Back.pkl','wb')); print({k:len(v[2]) for k,v in o.items()},h.min(),h.max())
