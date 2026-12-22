from sp import *
P2,_=load('props2.glb')
PX=dict(Table=20,Wheel=50,Screen=90,Pylon=120,Rock=140,Crystal=160,Planter=180,Flag=200,Island=250,Fountain=290)
PC=dict(Table_Base='333c60',Table_Panel='4a5688',Table_Disc='f5f7fc',Table_Glow='ff4fd8',Wheel_A='ef4352',Wheel_B='f7c325',Wheel_C='35bf58',Wheel_D='2f80f5',Wheel_Rim='f5f7fc',Wheel_Bulb='ffe9a0',Wheel_Stand='333c60',Wheel_Pointer='ff3b58',Screen_Frame='2a3150',Screen_Glow='4fe6ff',Pylon_Post='2e3347',Pylon_Glow='4fe6ff',Rock_Main='8d93a3',Crystal_Rock='6b7183',Crystal_Glow='8f7bff',Planter_Pot='e9dcc0',Planter_Soil='6b4a34',Flag_Pole='f5f7fc',Flag_Cloth='2f80f5',Flag_Mark='ffcc40',Island_Rock='8b7a68',Island_Grass='6fbf58',Fountain_Stone='e6e9f2',Fountain_Water='6fd0ff')
def p2(n,off,rot=0,s=1): return [tri(((v[0]-[PX[n],0,0])*s,*v[1:]),PC[k],(0,0,0),rot) if 0 else tri((v[0]-[PX[n],0,0],*v[1:]),PC[k],off,rot,s) for k,v in P2.items() if k.split('_')[0]==n]
if __name__=='__main__':
    o=[]
    for n,x,y,r in [('Table',-48,0,20),('Wheel',-32,0,-20),('Screen',-8,14,0),('Pylon',8,0,0),('Rock',14,0,0),('Crystal',21,0,0),('Planter',29,0,0),('Flag',36,0,-15),('Fountain',52,0,0),('Island',14,20,0)]: o+=p2(n,(x,y,0),r)
    S.update({k:v for k,v in P2.items() if k.startswith('B')})
    for i,n in enumerate((9,11)):
        for z,cc in zip(('Case','Tip','Glow'),BN[n]):
            v=S[f'B{n}_{z}']; o.append(tri(((v[0]+[0,0,5*(n-9)])*4,*v[1:]),cc,(-22+i*18,1,14),-28))
    pic(o,(0,16,95),(2,11,0),60,1700,850,'p2.png')
