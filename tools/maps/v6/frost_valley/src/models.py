"""Models of Frost Valley. python3 models.py [names or groups] -> adds to ../models.pkl"""
import sys,pickle,os,time; sys.path.insert(0,'/root/v6/frost_valley/src')
from rk import *; from ml import Ry,Rx,Rz,ico; import land; from shape import *
OUT='/root/v6/frost_valley/models.pkl'; G=land.ground(); MAKE={}
def model_(n):
    def d(f): MAKE[n]=f; return f
    return d
def rockm(P,seed=0,ao=.66,dist=6,**k): return model(P,seed=seed,**k).done(dist=dist,k=ao)
# --- river banks: pieces between bridges and gullies -------------------------------------------------
BANK=[]
for s in(-1,1):
    cuts=[-186,-141 if s<0 else -130,-96,-74 if s>0 else -58,-26,0,26,58 if s>0 else 74,100,142 if s>0 else 134,176]
    for i,(a,b) in enumerate(zip(cuts,cuts[1:])): BANK.append((f'MeshBank{"W" if s<0 else "E"}{i}',s,a,b))
def bankpiece(s,a,b):
    z=np.arange(a-.6,b+.61,1.2); x=cx(z)+s*(hw(z)+2.6); top=G.at(cx(z)+s*(hw(z)+8.2),z); top=np.minimum(np.nan_to_num(top),1.2)+.12
    L=np.stack([x,z],1); L=L if s>0 else L[::-1]; t=top if s>0 else top[::-1]; k=t>-7.2; L,t=L[k],t[k]; s_=np.linspace(0,1,len(t)); d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(L,axis=0),axis=1))]; d/=d[-1]
    c=((a+b)/2); P=cliff(L[:,:],-9.4,lambda u,x,z:np.interp(u,d,t),seed=int(abs(a)*7+s*3+50),step=1.35,relief=1.7,lean=.10,lip=4.4,back=2.6,block=(5.5,3.1)); return P-[0,0,c],c
def _bank(s,a,b):
    # one model per piece, middle at (0,0,c)
    P,c=bankpiece(s,a,b); return rockm(P,seed=int(abs(a))+9,ground=False)
for n,s,a,b in BANK: MAKE[n]=lambda s=s,a=a,b=b:_bank(s,a,b)
# --- hills --------------------------------------------------------------------------------------------
def top_at(back,no): return lambda u,x,z:0
def wall(line,y0,inn=7.,seed=1,off=.1,cap=99,ends='',**k):
    """cliff whose upper edge follows the ground 'back' studs behind it"""
    L=np.array(line,float); d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(L,axis=0),axis=1))]; n=int(d[-1]/1.4)+1; s=np.linspace(0,d[-1],n); q=np.stack([np.interp(s,d,L[:,j]) for j in(0,1)],1); t=np.gradient(q,axis=0); t/=np.maximum(np.linalg.norm(t,axis=1,keepdims=True),1e-9); no=np.stack([-t[:,1],t[:,0]],1); b=q-no*inn; top=np.minimum(np.nan_to_num(G.at(b[:,0],b[:,1])),cap)+off; e_=lambda u:4.5*(1-S(u,0,7)); top=top-(e_(s) if 'a' in ends else 0)-(e_(s[-1]-s) if 'b' in ends else 0); lo=np.nan_to_num(G.at(*(q+no*4).T)); lo=np.minimum(lo,top-.6)-1.6 if y0 is None else np.minimum(np.full(n,float(y0)),top-.4)
    return cliff(q,lambda u,x,z:np.interp(u,s/d[-1],lo),lambda u,x,z:np.interp(u,s/d[-1],top),seed=seed,**k)
def ring(c,r,a0,a1,n=40): return [(c[0]+r*math.cos(math.radians(a)),c[1]+r*math.sin(math.radians(a))) for a in np.linspace(a0,a1,n)]
def loc(P,x,z): return P-[x,0,z]
for i,(a0,a1) in enumerate(((-232,-190),(-190,-148),(-148,-106),(-106,-64))):
    MAKE[f'MeshCrag{i}']=lambda i=i,a0=a0,a1=a1:rockm(loc(wall([(HILL[0]+(land.cr(math.radians(a))+1.5)*math.cos(math.radians(a)),HILL[1]+(land.cr(math.radians(a))+1.5)*math.sin(math.radians(a))) for a in np.linspace(a1,a0,40)],None,7.,seed=21+i,step=1.5,relief=2.1,lip=4.2,back=3,block=(6,3.3)),*HILL),seed=i+4)
ZN=lambda x:MINE[1]-43.6+.6*(1.8*np.sin(x*.13)+1.4*np.sin(x*.29+1)) # north face
ZS=lambda x:MINE[1]+39.6-.5*(1.8*np.sin(x*.13)+1.4*np.sin(x*.29+1)) # south face
XW=lambda z:MINE[0]-46.8-1.6*np.sin(z*.17+.6)*S(abs(z-MINE[1]),20,28)
_r=lambda a,b,n=9:np.linspace(a,b,n)
MW=[('MeshMineSW',[(XW(z),z) for z in _r(93.6,115)]+[(75,117.6)]+[(x,ZS(x)) for x in _r(79,112)],5,'b'),('MeshMineNW',[(x,ZN(x)) for x in _r(120,79,7)]+[(75,37.5)]+[(XW(z),z) for z in _r(41,64.4,6)],7,''),('MeshMineN1',[(x,ZN(x)) for x in _r(186,118,12)],8,'a'),('MeshMineE0',[(167,61.9),(180,61),(197,58)],13,'b'),('MeshMineE1',[(197,100),(180,97),(167,96.1)],14,'a')]
for n,l,sd,en in MW: MAKE[n]=lambda l=l,sd=sd,en=en:rockm(loc(wall(l,-1.7,7.5,seed=sd,cap=99 if sd==8 else 19.4,ends=en,step=1.6,relief=2.2,lip=4.4,back=3,block=(6.5,3.8)),*MINE),seed=sd)
# --- loose rocks ------------------------------------------------------------------------------------------
@model_('MeshRockA')
def _(): return rockm(pile_([(0,-1,0,13,10,10),(6.5,-.9,3.4,7,5.4,6),(-6.4,-.7,2.6,5,3.6,4.6),(3,-.3,7,2.4,1.6,2)],3),seed=1)
@model_('MeshRockB')
def _(): return rockm(pile_([(0,-1,0,8,13,7),(4.6,-1,2,7,7,6),(-4.4,-.6,2.8,4,3,3.6)],15),seed=2)
@model_('MeshRockC')
def _(): return rockm(pile_([(0,-1,0,15,5.5,9),(5,-.6,5,5,3,4.4),(-8,-.3,-2,3,2,2.6)],27),seed=3)
@model_('MeshStones')
def _(): return rockm(pile_([(0,-.3,0,2.6,1.7,2.1),(2.2,-.2,1,1.5,1,1.3),(-1.8,-.2,1.3,1.7,1.1,1.4),(.6,-.2,-2,1.1,.8,1)],33),seed=4,dist=3)
@model_('MeshRockDen')
def _(): # hiding place like Rock1: two rocks, a third across, open to +z
    return rockm(pile_([(-6.3,-1.2,0,7.0,10.2,9.4),(6.3,-1.2,0,7.0,9.9,9.4),(0,-.8,-4.6,8.6,4.6,4),(0,6.3,-.8,15,2.9,8)],52),seed=6)
# --- mine ----------------------------------------------------------------------------------------------
LOG,LOG2='#8a5c38','#a4744a'
def tunnel():
    """rock tube 98 long, 28 wide, timber frames, rails, lamps"""
    m=M(ground=False); m.fix=False; u=np.linspace(-48.4,48.4,46); pro=[(14.6,-.8),(13.9,1.5),(14.2,4),(13.7,7),(13.2,9.6),(11.2,12.0),(7.5,13.0),(3,13.3),(-3,13.3),(-7.5,13.0),(-11.2,12.0),(-13.2,9.6),(-13.7,7),(-14.2,4),(-13.9,1.5),(-14.6,-.8)]
    G_=[]
    for x in u:
        r=[]
        for z,y in pro: p=np.array([[x,y,z]]); e=.95*fb(p,.17,5)[0]+.5*(cells(np.array([[x+y*.3,y]]),4.5,2.9,int(z>0)+3)[0]-.5); r.append((x,y-(.8*abs(e) if y>9 else 0)*(abs(z)<12),z-np.sign(z)*max(0,e+.25)*(y>0)*.9))
        G_.append(r)
    P=quads(np.array(G_)); P=face(P,np.array([0,5.,0])-P.mean(1)*[0,1,1]); put(m,P,base='#6b7380',snow=None,seed=6,crease=42); 
    for x in(-47.6,-32,-16,0,16,32,47.6):
        for z in(-1,1): m.box(x,-.4,z*12.6,1.5,12.4,1.5,LOG,.16,zone='W'); m.box(x,9.2,z*11.1,1,3.9,1,LOG2,.12,Rx(z*42),zone='W'); m.box(x,-.4,z*12.6,2.1,.9,2.1,'#6f7580',.2,zone='C')
        m.box(x,11.7,0,1.7,1.4,27.2,LOG,.16,zone='W')
        if abs(x)<40: m.box(x,10.5,2.5,.14,1.3,.14,'#2a2d33',.02); m.cyl(x,9.9,2.5,.75,.55,'#3a4049',10,r2=.3); m.cyl(x,9.55,2.5,.42,.4,'#ffdc93',10,zone='G')
    for i in range(14): # boards behind the frames
        x=-46+i*7+(i%3); z=(-1)**i; m.box(x,8.3-(i%4)*1.7,z*13.0,6.4,.85,.3,('#7d5534','#94683f','#6e4a2d')[i%3],.06,zone='W')
    m.tube([(-48,10.9,-10.4),(-32,10.5,-10.6),(-16,10.9,-10.4),(0,10.5,-10.6),(16,10.9,-10.4),(32,10.5,-10.6),(48,10.9,-10.4)],.14,'#2a2d33',5)
    for i in range(30): m.box(-47+i*3.2,.0,0,1.0,.24,5.6,('#5c3f28','#694a30','#523722')[i%3],.05,zone='W')
    for z in(-1.8,1.8): m.box(0,.24,z,97.6,.12,.62,'#7a6a5c',.02,zone='X'); m.box(0,.34,z,97.6,.24,.26,'#a4adb8',.03,zone='M')
    m.S=[]; return m
@model_('MineTunnel')
def _(): return tunnel().done(dist=6,k=.7)
@model_('MeshMineRoof')
def _(): # what lies over the tunnel: joins the terrain left and right, 98 long
    x=np.linspace(-47.2,47.2,40); dz=np.array([-24.5,-22.5,-19.6,-18.5,-15,-11,-7,-3,1,5,9,13,17,18.5,19.6,22.5,24.5]); X,Z_=np.meshgrid(x,dz); g=np.nan_to_num(G.at(X+MINE[0],Z_+MINE[1])); Y=np.where(abs(Z_)<18.6,17.32+.12*vn(np.stack([X,0*X,Z_],-1),.12,3),np.where(abs(Z_)<21,np.maximum(g,16.9)+.26,np.where(abs(Z_)<23,g+.2,g-1.2))); P=face(quads(np.stack([X,Y,Z_],-1)),np.array([0,1.,0])); return rockm(P,seed=3,lim=.3,ground=False)
def portal(s):
    """timber front with snow, rock over it. Looks to -x (s=-1) or +x"""
    m=M(); m.fix=False; L=[(0,-17.6),(-.5,-8),(.2,0),(-.4,9),(0,17.6)]; P=cliff(L,12.9,17.3,seed=31+s,step=1.5,relief=1.3,lip=4,back=3,block=(5,2.6)); put(m,P,seed=12)
    for z in(-1,1):
        m.box(-1.6,-1.2,z*12.9,2.3,14.2,2.3,LOG,.25,zone='W'); m.box(-1.6,-1.2,z*15.5,1.9,13.0,1.9,LOG2,.22,zone='W'); m.box(-1.6,-1.0,z*13.6,3.4,1.9,5.2,'#767d88',.3,zone='C'); m.box(-1.75,8.6,z*10.7,1.3,5.4,1.3,LOG2,.15,Rx(z*44),zone='W'); [m.box(-2.78,y,z*12.9,.16,.9,2.5,'#4a4f57',.03,zone='M') for y in(3.2,9.4)]
        m.cyl(-3.6,10.2,z*8.6,.5,1.2,'#ffd68c',10,zone='G'); m.cyl(-3.6,11.4,z*8.6,.75,.35,'#33383f',10); m.box(-2.9,11.7,z*8.6,1.9,.22,.22,'#33383f',.04)
    m.box(-1.6,12.9,0,2.6,2.0,34.4,LOG,.25,zone='W'); m.box(-2.4,14.9,0,4.6,.5,35.4,'#7d5534',.1,zone='W'); [m.box(-2.7,12.7,-15+i*6,3.4,.7,.7,LOG2,.1,zone='W') for i in range(6)]
    x=np.linspace(-4.9,.2,6); z=np.linspace(-18,18,25); X,Z_=np.meshgrid(x,z); Y=15.35+.85*np.clip(1-np.abs((X+2.35)/2.6)**4,0,1)*np.clip(1-abs(Z_/18)**14,0,1)*(1+.2*np.sin(Z_*.8+X)); m.sheet(np.stack([X,Y,Z_],-1),'#f1f6fc','S'); m.box(-2.35,15.05,0,5.0,.35,35.9,'#e4edf6',.12,zone='S')
    m.box(-3.2,16.2,0,.45,3.0,13.0,'#7a5232',.1,zone='W'); [m.box(-2.8,14.8,q,.5,4.6,.6,LOG2,.08,zone='W') for q in(-5.2,5.2)]
    for i in range(16): z_=-16.4+i*2.2+.5*math.sin(i*5); l=.9+1.1*abs(math.sin(i*2.7)); m.lathe([(0,-l),(.20,0),(0,0)],'#cfe6f6',6,(-4.6,14.95,z_),zone='I')
    m.S=[]
    if s>0:
        for z in m.z: m.z[z]=[(V*[-1,1,-1],N*[-1,1,-1],F,c) for V,N,F,c in m.z[z]]
    return m
for s in(-1,1): MAKE['MeshPortal'+'WE'[s>0]]=lambda s=s:portal(s).done(dist=5,k=.6)
def pile_(L,seed,big=99,**k): return np.concatenate([boulder((w,h,d),seed+i*3,tris=int(min(460,60+w*h*3)))+[x,y+h*.36,z] for i,(x,y,z,w,h,d) in enumerate(L)])
@model_('MeshRockfall')
def _(): # closes half of the tunnel, 14 wide, 13 high, back at -z
    return rockm(pile_([(0,-.8,-6,11,9,9),(-4,5,-7,9,7,8),(4.5,5.4,-6.6,8,7,8),(0,9,-7.4,11,6,7),(-5.6,-.5,-.5,6,5,6),(5,-.5,.5,7,5.6,6),(.6,-.4,2.6,5,4,5),(-1.6,3.4,-.8,6,4.6,5),(-7.4,-.3,3.6,3,2.2,3),(4,-.3,5.2,2.6,1.8,2.4),(-2.6,-.3,5.8,1.9,1.4,1.7),(8.2,-.3,4.4,2.2,1.6,2)],41),seed=5,base='#6f7785',snow=None)
def fvn(n):
    """name in the game: own prefix, so that it never meets a model of another map"""
    return 'MeshFv'+n[4:] if n.startswith('Mesh') else 'SoftFv'+n[4:] if n.startswith('Soft') else 'MeshFvIceSlabs' if n=='IceSlabs' else 'SoftFv'+n
def main():
    want=sys.argv[1:]; D=pickle.load(open(OUT,'rb')) if os.path.exists(OUT) else {}
    for n,f in MAKE.items():
        if want and not any(n.startswith(w) for w in want): continue
        t=time.time(); o={z:tuple(np.asarray(a) for a in v) for z,v in f().items()}; k=fvn(n); D[k]={z:(V.astype(np.float32),N.astype(np.float32),F.astype(np.int32),C.astype(np.float32)) for z,(V,N,F,C) in o.items()}; print(n,sum(len(v[2]) for v in o.values()),{z:len(v[2]) for z,v in o.items()},round(time.time()-t,1),flush=True)
    pickle.dump(D,open(OUT+'.tmp','wb')); os.replace(OUT+'.tmp',OUT)
if __name__=="__main__": main()
