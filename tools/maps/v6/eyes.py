"""Pictures from your own eye points. python3 /root/v6/eyes.py <map> name "ex,ey,ez,tx,ty,tz" ["..." ...]  -> /root/v6/<map>/out/<name>.png (up to 6 views in one sheet, 800x450 each). Eye height = ground + 4.5"""
import sys, os; sys.path.insert(0,'/root/mp'); import chk, maps2 as MM, view, cv2, numpy as np
key,name=sys.argv[1:3]; F=[f for f in MM.MAPS if f.__name__==key][0]; m=chk.ready(F); S=view.scene(m); sk=view.SKY[m.name]; O=f'/root/v6/{key}/out/'; os.makedirs(O,exist_ok=True); I=[]
for i,a in enumerate(sys.argv[3:9]): v=list(map(float,a.split(','))); f=f'{O}_{name}{i}.png'; view.pic(S,v[:3],v[3:],70,800,450,f,sky=sk[0],hor=sk[1],light=sk[2],R=330); I.append(cv2.imread(f)); os.remove(f)
if len(I)%2: I.append(I[0]*0)
cv2.imwrite(f'{O}{name}.png',np.vstack([np.hstack(I[i:i+2]) for i in range(0,len(I),2)])); print(f'{O}{name}.png')
