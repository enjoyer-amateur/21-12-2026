"""python3 look.py <map> <out folder> name:ex,ey,ez:tx,ty,tz[:fov] ... ; scene cached in <out>/scene.pkl; sheets of pictures"""
import sys,os; sys.dont_write_bytecode=True; sys.path.insert(0,'/root/mp')
from view import *
def load(n,out,fresh=False):
    c=f'{out}/scene.pkl'
    if os.path.exists(c) and not fresh: return pickle.load(open(c,'rb'))
    F=[f for f in MM.MAPS if f.__name__==n][0]; m=chk.ready(F); S=scene(m); pickle.dump((S,m.name),open(c,'wb')); pickle.dump(dict(P=m.P,X=m.X,hides=m.hides),open(f'{out}/objs.pkl','wb')); return S,m.name
if __name__=='__main__':
    n,out=sys.argv[1:3]; S,nm=load(n,out); sk=SKY[nm]; k=dict(sky=sk[0],hor=sk[1],light=sk[2],R=330); I=[]
    for a in sys.argv[4:]:
        p=a.split(':'); e=eval('('+p[1]+')'); t=eval('('+p[2]+')'); f=float(p[3]) if len(p)>3 else 75
        fn=f'{out}/pics/{p[0]}.png'; pic(S,e,t,f,760,430,fn,**k); im=cv2.imread(fn); cv2.putText(im,p[0]+' '+p[1],(8,20),0,.55,(0,0,0),3); cv2.putText(im,p[0]+' '+p[1],(8,20),0,.55,(255,255,255),1); I.append(im)
    while len(I)%2: I.append(np.zeros_like(I[0]))
    cv2.imwrite(f'{out}/pics/{sys.argv[3]}.png',np.vstack([np.hstack(I[i:i+2]) for i in range(0,len(I),2)]))
