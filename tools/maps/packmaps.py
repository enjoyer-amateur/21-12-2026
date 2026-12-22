import numpy as np,zstandard,base64
from PIL import Image
z=np.load('maps.npz'); N={'OilRig':'Oil Rig','HydroDam':'Hydro Dam','Airport':'Airport','RocketBase':'Rocket Base','RailYard':'Rail Yard','CargoShip':'Cargo Ship','FrostValley':'Frost Valley'}
raw=b''
for k in N:
    q=Image.fromarray(z[k]).quantize(128,method=Image.MEDIANCUT,dither=0); p=(q.getpalette()+[0]*384)[:384]; raw+=bytes(p)+np.asarray(q,np.uint8).tobytes()
b=base64.b64encode(zstandard.ZstdCompressor(level=19).compress(raw)).decode(); C=190000; parts=[b[i:i+C] for i in range(0,len(b),C)]
O='/mnt/user-data/outputs/gm/MapPictures/'
for i,p in enumerate(parts,1): open(f'{O}Data{i}.luau','w').write('-- Made by tools/maps/packmaps.py\nreturn "'+p+'"\n')
open(O+'Index.luau','w').write('-- Made by tools/maps/packmaps.py. Pictures one after another: 128 colours, then one byte per pixel.\nreturn { Files = %d, Width = 480, Height = 270, Colors = 128, Names = { %s } }\n'%(len(parts),', '.join('"%s"'%v for v in N.values())))
print(len(b),len(parts))
