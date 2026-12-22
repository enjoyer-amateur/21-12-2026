from look import *
S,_=load('special.glb')
SK.update(dragon=dict(b='7d1420',m='2a1a20',s='1c1216',a='3a1015',l='ffb347',E=('Dragon_Extra','c8202e'),G=('Dragon_Glow','ff9a2e'),nm=1),
void=dict(b='1d1430',m='2b2140',s='140e22',a='3d2a66',l='c77bff',E=('Void_Extra','6a3fd0'),G=('Void_Glow','c46bff'),nm=1),
sakura=dict(b='fff2f7',m='5a4652',s='3a2a34',a='e8789f',l='ffc2d9',E=('Sakura_Extra','ff9fc4'),G=('Sakura_Glow','ffe27a')),
cyber=dict(b='e9edf5',m='2b313d',s='171b24',a='2b313d',l='4dfcff',E=('Cyber_Extra','3c4557'),G=('Cyber_Glow','2ff3ff'),nm=1))
R.update({k:v for k,v in S.items() if not k.startswith('B')})
BN={9:('8e1c28','c93a2e','ffb02e'),10:('ff7a2a','fff0c0','ffc21f'),11:('5fb2e8','dff6ff','8ff0ff'),12:('241a3d','7d4be0','d07bff')}
if __name__=='__main__':
    o=[]
    for i,k in enumerate(('dragon','void','sakura','cyber')): o+=rifle(k,((i%2)*15-9.5,-(i//2)*4.2,0),-14)
    for i,(n,c) in enumerate(BN.items()):
        for z,cc in zip(('Case','Tip','Glow'),c):
            v=S[f'B{n}_{z}']; v=((v[0]+[0,0,5*(n-9)])*1.5,*v[1:]); o.append(tri(v,cc,(i*7-10.5,-9,0),-28))
    pic(o,(0,-3,34),(0,-4.7,0),48,1700,950,'sp.png')
