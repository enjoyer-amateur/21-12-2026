import sys; sys.path.insert(0,'/root/mp')
from view import *; from PIL import Image; import base64, zstandard, math
CAM={'Hydro Dam':((60,120,300),(-10,14,10),46),'Cargo Ship':((-210,120,190),(10,-8,-6),50),'Oil Rig':((-120,130,270),(10,0,-14),50),'Airport':((-150,110,250),(10,2,-20),50),'Rocket Base':((-130,80,250),(16,34,-10),54),'Rail Yard':((-150,95,220),(20,0,-10),54),'Frost Valley':((-200,90,240),(10,-4,0),50)}
W,Hh=480,270; ims=[];names=[]
def q(im,n): p=Image.fromarray((np.clip(im,0,1)*255).astype(np.uint8)).quantize(128,method=Image.Quantize.MEDIANCUT,dither=Image.Dither.FLOYDSTEINBERG); pa=np.array(p.getpalette()[:384]+[0]*(384-len(p.getpalette()[:384])),np.uint8); ims.append(pa.tobytes()+np.asarray(p,np.uint8).tobytes()); names.append(n); p.convert('RGB').save(f'p_{n}.png')
for F in MM.MAPS:
    m=chk.ready(F); S=scene(m); sk=SKY[m.name]; e,t,f=CAM[m.name]; k=dict(sky=sk[0],hor=sk[1],light=sk[2],R=330,fog=.0003)
    im,_,_=shot(S,e,t,f,W,Hh,ss=3,**k); im=np.clip(im*(.86 if 'Frost' in m.name else 1.12),0,1); q(im,m.name)
    w,d=m.size; sc=max(w/W,d/Hh)*1.03 # studs per pixel
    H0=6000; fov=2*math.degrees(math.atan(W*sc/2/H0)); im,_,_=shot(S,(0,H0,.01),(0,0,0),fov,W,Hh,ss=3,fog=0,light=(.35,.9,.3),R=330,sky=sk[0],hor=sk[1]); q(np.clip(im*(.84 if 'Frost' in m.name else 1.05),0,1),m.name+' Plan'); print(m.name,sc)
z=base64.b64encode(zstandard.ZstdCompressor(level=19).compress(b''.join(ims))).decode(); K=190000; parts=[z[i:i+K] for i in range(0,len(z),K)]; O='/mnt/user-data/outputs/gm/MapPictures/'; os.makedirs(O,exist_ok=True)
for i,p in enumerate(parts,1): open(f'{O}Data{i}.luau','w').write('-- Made by tools/maps/pics.py\nreturn "'+p+'"\n')
open(O+'Index.luau','w').write('-- Made by tools/maps/pics.py. "X Plan" is the map from above\nreturn { Files = %d, Width = 480, Height = 270, Colors = 128, Names = { %s } }\n'%(len(parts),', '.join('"%s"'%n for n in names))); print(len(z),len(parts))
r=[np.hstack([cv2.imread(f'p_{F}.png'),cv2.imread(f'p_{F} Plan.png')]) for F in names[::2]]; cv2.imwrite('p_all.png',np.vstack([np.hstack([a,b]) for a,b in zip(r[::2],r[1::2]+[np.zeros_like(r[0])])]+([np.hstack([r[-1],r[-1]*0])] if len(r)%2 else [])))
