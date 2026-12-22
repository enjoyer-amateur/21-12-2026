from look import *
o=[]
for i,k in enumerate(('owl','lava')): o+=rifle(k,(0,-i*3,0),-14)
pic(o,(0,-1,14),(1.5,-1.6,0),52,1400,560,'fix.png')
G={'Tree':('8a5d3c','62b850'),'Pine':('8a5d3c','3f9a63'),'Bush':(None,'62b850')}
C=dict(Tree_Trunk='8a5d3c',Tree_Leaves='66bd54',Pine_Trunk='8a5d3c',Pine_Leaves='3f9a63',Bush_Leaves='66bd54',Lamp_Post='343a4e',Lamp_Glow='fff0c0',Bench_Wood='d99a5c',Bench_Leg='343a4e',Pillar_Main='f5f7fc',Pillar_Band='2f80f5',Awning_Main='2f80f5',Back_Main='16408f',Back_Inset='4c93fa',Sign_Back='f5f7fc',Sign_Face='2f80f5',StandR_Main='333c60',StandR_Top='f5f7fc',StandB_Main='333c60',StandB_Top='f5f7fc',StandP_Main='f5f7fc',StandP_Ring='a24be8',Gift_Box='ff5fae',Gift_Lid='ff9acc',Gift_Ribbon='ffffff',Board_Frame='8c5c38',Board_Cork='d8a366',Board_Paper='fff7db',Board_Pin='ff4d61',Podium_1='ffcc40',Podium_2='d6deeb',Podium_3='db8f52',Trophy_Main='ffcc40',Trophy_Star='ffffff',Vault_Frame='474f66',Vault_Door='ccd4e3',Vault_Wheel='ffcc40',Coins_Main='ffc933',Gems_Main='66ccff',Gate_Post='f5f7fc',Gate_Band='2f80f5',Wall_Trim='f5f7fc',Wall_Panel='66a8fa',Target_Post='343a4e',Target_White='fafaff',Target_Red='f24552',Ring_Main='ffcc4d',Ring_Clamp='404760',Pad_Base='2e3347',Pad_Top='f5f7fc',Pad_Rays='ccd9f2',Fig_Skin='ffcf9f',Fig_Shirt='4f7a45',Fig_Legs='3b4430',Fig_Face='141418')
for h,c in zip(range(1,7),('4f7a45','d9b26a','59b8f0','ffe066','f2f5fa','fff0a8')): C[f'Hat{h}_Main']=c
def obj(n,off,rot=0,s=1):
    q=[]
    for k,v in L.items():
        if k.split('_')[0]==n: 
            idx=round(((v[0][:,0].min()+v[0][:,0].max())/2)/20)*20; 
            q.append((k,v))
    x0=BASE_X[n]
    return [tri((v[0]-[x0,0,0],*v[1:]),C[k],off,rot,s) for k,v in q]
BASE_X=dict(Tree=0,Pine=80,Bush=160,Lamp=240,Bench=320,Pillar=400,Awning=480,Back=560,Sign=640,StandR=720,StandB=800,StandP=880,Gift=0,Board=80,Podium=160,Trophy=240,Vault=320,Coins=400,Gems=480,Gate=560,Wall=640,Target=720,Ring=800,Pad=960,Fig=1040,Hat1=1060,Hat2=1080,Hat3=1100,Hat4=1120,Hat5=1140,Hat6=1160)
if __name__=='__main__':
    o=[]; row=[('Tree',12),('Pine',11),('Bush',10),('Lamp',7),('Bench',12),('Pillar',8),('StandR',12),('StandB',9),('StandP',9),('Trophy',13),('Target',8),('Ring',13)]; x=-62
    for n,w in row: o+=obj(n,(x+w/2,0,0),24); x+=w
    x=-72
    for n,w in [('Gift',21),('Board',30),('Podium',35),('Vault',21),('Coins',21),('Gems',15),('Gate',9)]: o+=obj(n,(x+w/2,-30,8),20); x+=w
    for h in range(1,7): o+=obj('Fig',(-24+h*7,-46,30),24)+obj(f'Hat{h}',(-24+h*7,-46,30),24)
    pic(o,(0,-6,130),(0,-15,0),50,1700,1000,'prop.png')
