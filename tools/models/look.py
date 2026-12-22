import numpy as np,cv2,math
from core import shot,rgb
from glb import load
R,_=load('rifles.glb');R.update(load('rifles_fix.glb')[0]);B,_=load('bullets.glb');L1,_=load('lobby1.glb');L2,_=load('lobby2.glb');L={**L1,**L2}
SK={ # body metal scope accent lens extra glow ; meshes
'classic':dict(b='5b7a45',m='3a3f47',s='23262b',a='2b2e33',l='6fc3ea',E=None,G=None),
'viper':dict(b='dcb878',m='6a5a44',s='4a3d2c',a='a8743a',l='ffd27a',E=('Viper_Extra','8a5a2c'),G=None,Z=('Viper_Muzzle','b98544')),
'frost':dict(b='e8f5ff',m='6f93b4',s='3f6288',a='8fc9ee',l='b5f0ff',E=None,G=('Frost_Glow','8fdcff')),
'owl':dict(b='2f3566',m='23264a',s='1b1d38',a='4b4fa0',l='c9b8ff',E=('Owl_Extra','7f6cf0'),G=('Owl_Glow','b9a6ff')),
'lava':dict(b='4a2b28',m='2c1c1c',s='1f1414',a='33201e',l='ffb14a',E=('Lava_Extra','2a1917'),G=('Lava_Glow','ff6a24'),nm=1),
'candy':dict(b='ff9bd8',m='fff4fb',s='7ce9ff',a='ff6fc4',l='fff3a0',E=('Candy_Extra','6fe3ff'),G=('Candy_Glow','ffffff'),nm=1),
'gold':dict(b='f2b632',m='8a5a14',s='5a3a0c',a='ffe08a',l='ff6b7d',E=('Gold_Extra','fff0b0'),G=('Gold_Glow','ff3b58'),nm=1),
'prism':dict(b='f7f4ff',m='4a4f78',s='34385c',a='c9b6ff',l='ff8ae0',E=('Prism_Extra','8ff0ff'),G=('Prism_Glow','ff7ad0'),nm=1)}
BU=[('ffb83d','d9703a',None),('8f96a5','e08a4a','ff5a4a'),('38435c','c3ccda','ff5a30'),('4a525c','dfe5ec','6df08a'),('23687e','c6f2ff','4fe6ff'),('3b3570','ccd2f2','ffe45a'),('ffc933','fff8e8','f0365a'),('5a3aa0','dcc8ff','ff86ea')]
def tri(o,col,off=(0,0,0),rot=0,s=1):
    v,n,i,_=o; v=v*s; a=math.radians(rot); M=np.array([[math.cos(a),0,math.sin(a)],[0,1,0],[-math.sin(a),0,math.cos(a)]]); v=v@M.T+off
    T=v[i]; N=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); l=np.linalg.norm(N,axis=1); k=l>1e-10; T,N,l=T[k],N[k],l[k]
    return T.astype(np.float32),(N/l[:,None]).astype(np.float32),np.repeat([rgb('#'+col)],len(T),0).astype(np.float32)
def scene(L): return tuple(np.ascontiguousarray(np.concatenate(x)) for x in zip(*L))
def rifle(k,off,rot=0):
    s=SK[k]; o=[tri(R['R_Body'],s['b'],off,rot),tri(R['R_Metal'],s['m'],off,rot),tri(R['R_Scope'],s['s'],off,rot),tri(R['R_Butt'],s['a'],off,rot),tri(R['R_Lens'],s['l'],off,rot)]
    if s.get('Z'): o.append(tri(R[s['Z'][0]],s['Z'][1],off,rot))
    elif not s.get('nm'): o.append(tri(R['R_Muzzle'],s['a'],off,rot))
    for q in('E','G'):
        if s[q]: o.append(tri(R[s[q][0]],s[q][1],off,rot))
    return o
def pic(o,eye,to,f,W,H,n): im,_,_=shot(scene(o),eye,to,f,W,H,sky='#cfe6f7',hor='#eef5fa',fog=0,R=40,light=(.4,.9,.6)); cv2.imwrite(n,(im[:,:,::-1]*255).astype(np.uint8))
if __name__=='__main__':
    o=[]
    for i,k in enumerate(SK): o+=rifle(k,((i%2)*14.5-9.2,-(i//2)*3.1,0),-14)
    pic(o,(0,-1.2,34),(0,-4.7,0),46,1700,900,'rif.png')
    o=[]
    for i,(c,t,g) in enumerate(BU):
        for z,cc in(('Case',c),('Tip',t),('Glow',g)):
            if f'B{i+1}_{z}' in B: v=B[f'B{i+1}_{z}']; v=(v[0]+[0,0,5*i],*v[1:]); o.append(tri(v,cc,((i%4)*4.4-6.6,-(i//4)*3,0),-28))
    pic(o,(0,0,17),(0,-1.5,0),52,1700,800,'bul.png')
