"""python3 sheet.py out.png name:x,y,z[:r] ... -- ex,ey,ez,tx,ty,tz ...   (map folder in $MAPKEY)"""
from mk import *
D=pickle.load(open(f"/root/v6/{os.environ.get('MAPKEY','hydro_dam')}/models.pkl",'rb')); i=sys.argv.index('--'); L=[]
for a in sys.argv[2:i]: p=a.split(':'); n=p[0]; L.append((next(D[k] for k in(n,'Hy'+n,'Ri'+n) if k in D),tuple(map(float,p[1].split(','))),float(p[2]) if len(p)>2 else 0))
E_=[tuple(map(float,a.split(','))) for a in sys.argv[i+1:]]; show(L,f"/root/v6/{os.environ.get('MAPKEY','hydro_dam')}/pics/{sys.argv[1]}.png",[(e[:3],e[3:]) for e in E_],fov=62,ground=os.environ.get('GR','#7da35c') or None)
