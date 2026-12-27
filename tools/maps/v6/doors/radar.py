"""Draws the clean plan of every map (minimap and M map) from its collision -> <OUT>/MapRadar/<Map>.luau"""
from doors import *; import cv2, base64, zstandard, terra
K=1.8; O=os.environ.get('OUT','/root/snapout2/')+'MapRadar/'; os.makedirs(O,exist_ok=True)
hx=lambda s:np.array([int(s[i:i+2],16) for i in(0,2,4)],float)
TINT=dict(snow='c9d6ea',ice='9cc7e0',glacier='b4d2e8',sand='cfae7c',sandstone='b98a5c',grass='7fa85c',leafygrass='6d9650',ground='9a8465',mud='85705a',rock='8a8c90',slate='7b7f88',asphalt='646b7a',concrete='9aa1ae',pavement='8d94a3',cobblestone='858a96',basalt='5d626c',limestone='b5ab97',salt='d5d5d5',brick='9a6a58',woodplanks='a27f56',none='8a94a8')
DECK={'Oil Rig':'8d98ab','Cargo Ship':'7f9a94'}
def draw(m,SOL):
    T,_=things(m,SOL); g,V=voxels(m,SOL,T); F,_=flood(g,V,m,1); nx,nz=g.nx,g.nz; top=F.max(2).astype(float); reach=top>=0; Y=g.y0+(top+1)*.5
    Wh=np.array(['Hall' in m.name]) ; X=g.x0+(np.arange(nx)+.5)*.5; Z=g.z0+(np.arange(nz)+.5)*.5; XX,ZZ=np.meshgrid(X,Z,indexing='ij'); C_=np.zeros((nx,nz,3)); a=np.zeros((nx,nz)); wet=np.zeros((nx,nz),bool)
    C_[:]=hx('27507a') if getattr(m,'water',None) and m.G is None else hx('2b3040')
    if m.G is not None:
        gi=np.clip(((XX-m.G.x0)//4).astype(int),0,m.G.nx-1); gj=np.clip(((ZZ-m.G.z0)//4).astype(int),0,m.G.nz-1); pal=np.array([hx(TINT[q]) for q in terra.MATS]); base=pal[m.G.m[gi,gj]]; gh=np.nan_to_num(m.G.at(XX,ZZ),nan=-99); C_=base*.62; onG=abs(Y-gh)<1.6
        for x,z,w,d,t,dp in getattr(m,'water',[]): q=(abs(XX-x)<w/2)&(abs(ZZ-z)<d/2)&(gh<t-.3); C_[q]=hx('3a78a8'); wet|=q&(Y<t-.3)
    else: base=np.broadcast_to(hx(DECK.get(m.name,'8d98ab')),(nx,nz,3)); onG=np.ones((nx,nz),bool)
    fl=np.where(onG[...,None],base,hx('a3abbb')); lo,hi=np.percentile(Y[reach],[4,96]); s=np.clip((Y-lo)/max(hi-lo,8),0,1); s=np.round(s*5)/5; fl=fl*(.84+.3*s)[...,None]
    ok=reach&~wet; C_[ok]=fl[ok]
    # what stands on it: seen at the height of a player over the highest floor next to it
    j=np.where(reach,top,-1); j=cv2.dilate(j.astype(np.float32),np.ones((9,9))); far=cv2.dilate(reach.astype(np.uint8),np.ones((13,13)))>0; jj=j.astype(int); I,Kk=np.indices((nx,nz)); wall=np.zeros((nx,nz),bool); prop=np.zeros((nx,nz),bool)
    for dy in range(4,10): v=V[I,Kk,np.clip(jj+dy,0,g.ny-1)]; wall|=(v==1); prop|=(v>1)
    wall&=~reach; prop&=~reach&~wall; far&=~reach
    n_,lb,st,_=cv2.connectedComponentsWithStats((~reach&~wall&~prop).astype(np.uint8),connectivity=4) # the inside of closed blocks
    for k in range(1,n_):
        if st[k,4]>2600: continue
        q=lb==k; e_=cv2.dilate(q.astype(np.uint8),np.ones((3,3)))>0; P_,W_=(e_&prop).sum(),(e_&wall).sum()
        if P_+W_>0: 
            if P_>=W_: prop|=q
            else: wall|=q
    C_[prop]=hx('e3b46a'); C_[wall]=hx('e9edf7')
    tr=[(q['x'],q['z']) for q in m.X if q['s']=='tree' and q['k']!='Tuft' and abs(q['x'])<m.size[0]/2 and abs(q['z'])<m.size[1]/2]+[(q['x'],q['z']) for q in m.X if q['s']=='mod' and 'Fir' in q['m'] and abs(q['x'])<m.size[0]/2 and abs(q['z'])<m.size[1]/2]
    im=cv2.resize(C_.transpose(1,0,2).astype(np.float32),None,fx=2,fy=2,interpolation=cv2.INTER_NEAREST); S=lambda q:cv2.resize(q.T.astype(np.float32),None,fx=2,fy=2,interpolation=cv2.INTER_NEAREST)
    so=S(wall|prop); sh=cv2.GaussianBlur(np.roll(so,(5,5),(0,1)),(0,0),3.2)*(1-so); im*=(1-.5*sh)[...,None]                       # soft shadow
    rim=S(reach)>0; ed=cv2.dilate(rim.astype(np.uint8),np.ones((5,5)))-rim; ed=(ed>0)&(so==0); im[ed]=im[ed]*.35+hx('10131d')*.65                        # edge of the floor
    ol=(cv2.dilate(so,np.ones((3,3)))-so)>0; im[ol]=im[ol]*.3+hx('10131d')*.7
    ov=im.copy(); [cv2.circle(ov,(int((x-g.x0)*4),int((z-g.z0)*4)),13,tuple((hx('3f7a45') if 'Frost' not in m.name else hx('4f7d72')).tolist()),-1,16) for x,z in tr]; [cv2.circle(ov,(int((x-g.x0)*4)-3,int((z-g.z0)*4)-3),7,tuple((hx('5b9a58') if 'Frost' not in m.name else hx('86aba6')).tolist()),-1,16) for x,z in tr]; im=im*.25+ov*.75
    e=5*4; w,h=int(m.size[0]*4),int(m.size[1]*4); im=im[e:e+h,e:e+w]; im=cv2.resize(im.clip(0,255).astype(np.uint8),(round(m.size[0]*K),round(m.size[1]*K)),interpolation=cv2.INTER_AREA); return im
if __name__=='__main__':
    from PIL import Image
    MS,SOL=pickle.load(open('/tmp/new.pkl','rb')); [chk.ready(F) for F in MM.MAPS]; Q=[]
    for m in MS:
        im=draw(m,SOL); p=Image.fromarray(im).quantize(64,method=Image.Quantize.MEDIANCUT,dither=Image.Dither.NONE); pa=(p.getpalette()+[0]*192)[:192]; raw=bytes(pa)+np.asarray(p,np.uint8).tobytes(); z=base64.b64encode(zstandard.ZstdCompressor(level=19).compress(raw)).decode(); n=m.name.replace(' ','')
        open(O+n+'.luau','w').write(f'-- Made by tools/maps/v6/doors/radar.py: the plan of the map, 1 stud = {K} pixels, 64 colours\nreturn {{ Width = {im.shape[1]}, Height = {im.shape[0]}, Scale = {K}, Data = "{z}" }}\n'); print(n,im.shape,len(z)); a=np.asarray(p.convert('RGB'))[...,::-1]; Q.append(cv2.copyMakeBorder(a,0,660-a.shape[0],0,940-a.shape[1],cv2.BORDER_CONSTANT,value=(40,30,30)))
    Q.append(Q[0]*0); cv2.imwrite('radar.png',np.vstack([np.hstack(Q[i:i+2]) for i in range(0,8,2)]))
