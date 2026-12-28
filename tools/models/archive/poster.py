import t1; from pv import *; import wear
noir=finish(wear.Noir()); N=[k for k in wear.OUT if k!='Noir']; I=[]
for n in N:
    b=wear.OUT[n](); D=finish(b,fur=.12 if n=='Regent' else .38); own={k[0] for k in D}
    for (s,z),v in noir.items():
        if (s in own and s in('ArmU','ArmL')) or (s=='Neck' and n in t1.NOFUR): continue
        D[(s,z)]=v if (s,z) not in D else tuple([np.concatenate([D[(s,z)][0],v[0]]),np.concatenate([D[(s,z)][1],v[1]]),np.concatenate([D[(s,z)][2],v[2]+len(D[(s,z)][0])]),np.concatenate([D[(s,z)][3],v[3]])])
    hood=any(k[0]=='Hood' for k in D); im=pic(D,14 if len(I)%2 else -14,W=400,H=560,hair=None if hood else True,to=(0,3.3,0),fov=25,bg=.09); I.append(im)
I.append(np.ones_like(I[0])*.07); R=[np.concatenate(I[i:i+4],1) for i in(0,4,8)]; im=np.concatenate(R,0); 
u=(np.clip(im,0,1)**(1/1.25)*255).astype(np.uint8)[:,:,::-1]
from PIL import Image,ImageDraw,ImageFont
P=Image.fromarray(u[:,:,::-1]); d=ImageDraw.Draw(P); import glob
f=ImageFont.truetype((glob.glob('/usr/share/fonts/**/*Bold.ttf',recursive=True))[0],22)
for i,n in enumerate(['NIGHT BLAZER',"MONARCH'S VEST",'VEILED PILGRIM','ARCANE ATTIRE','RINGWARDEN','BLOODLETTER','CLOCKWORK NOBLE','VOID CASCADE','SERAPHIC JUDGE','OBLIVION REGENT','VIOLET REAPER']): d.text((i%4*400+200,i//4*560+542),n,font=f,fill=(214,216,226),anchor='mm')
P.save('/mnt/user-data/outputs/new-skins.png')
