import sys; sys.dont_write_bytecode=True; sys.path.insert(0,'/root/mp')
import pickle, natural, collections, numpy as np
D=pickle.load(open('/root/v6/hydro_dam/objs.pkl','rb')); from core import foot,top
def surf(x,z):
    L=[(round(float(top(q,np.array(x),np.array(z))),1),q['c'],q['y']) for q in D['P'] if q['s']!='hcyl' and not q.get('deco') and q['c'] not in('clear',) and foot(q,np.array(float(x)),np.array(float(z)))]; return max(L) if L else None
h=lambda x,z:round(natural.height('Hydro Dam',x,z),1)
print('west/east: z, map top at 238, land at 242, 250, 270')
for z in range(-156,166,14): print(z,'W',surf(-238,z),h(-242,z),h(-250,z),h(-270,z),'| E',surf(238,z),h(242,z),h(250,z),h(270,z))
print('south/north: x')
for x in range(-236,240,18): print(x,'S',surf(x,158),h(x,162),h(x,170),h(x,190),'| N',surf(x,-158),h(x,-162),h(x,-190))
