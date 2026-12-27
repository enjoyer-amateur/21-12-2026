"""python3 look.py <map> models NAME... -> sheet of models; python3 look.py <map> <prefix> < views -> pictures of the map (new models smooth). Output in <map>/pics"""
import sys,os; sys.path.insert(0,'/root/mp'); sys.path.insert(0,'/root/v6/rocket_base'); os.chdir('/root/mp')
import numpy as np, cv2, pickle
from see import *; import view, see
from lib import fine
def soft(D,x,y,z,r,s,tint,L=1.6):
    P=[];N=[];C=[]
    for k,(V,n,F,c) in D.items(): P.append(V[F]);N.append(n[F]);C.append((c*H(tint) if k[0]=='P' else c)[F])
    P,N,C=map(np.concatenate,(P,N,C)); import lib; lib.THIN=0; P=P*np.array(s,float); P,N,C=fine(P,N,C,L); n=N.mean(1); n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9); R=Ry(r); return P@R.T+[x,y,z],n@R.T,C.mean(1)
def light(x,z): return x
if __name__=='__main__':
    key,what=sys.argv[1:3]; O=f'/root/v6/{key}/pics/'
    if what=='models':
        D=pickle.load(open(f'/root/v6/{key}/models.pkl','rb')); I=[]
        for n in sys.argv[3:]:
            n,_,a=n.partition('@'); a=float(a or 35); d=D[n]; V=np.concatenate([v[0] for v in d.values()]); lo,hi=V.min(0),V.max(0); c=(lo+hi)/2; R=np.linalg.norm(hi-lo)/2; S=cat([soft(d,0,0,0,0,(1,1,1),'#ffffff',max(.5,R/45)),ground(R*9,'#dcb57e',0)]); el=.42; e=c+R*2.15*np.array([math.sin(math.radians(a))*math.cos(el),math.sin(el),math.cos(math.radians(a))*math.cos(el)]); f='/tmp/_l.png'
            pic(S,e,c,56,900,560,f,sky='#6fa8dc',hor='#f3dcb8',light=(.5,.7,.5),R=R*2.5); i=cv2.imread(f); cv2.putText(i,n,(8,24),0,.7,(0,0,255),2); I.append(i)
        if len(I)%2: I.append(I[0]*0)
        cv2.imwrite(O+'M.png',np.vstack([np.hstack(I[i:i+2]) for i in range(0,len(I),2)])); sys.exit()
    import v6,natural; c=f'/tmp/v6s_{key}.npz'; src=[f'/root/v6/{key}/'+q for q in('edit.py','models.pkl') if os.path.exists(f'/root/v6/{key}/'+q)]
    nm={v:k for k,v in v6.KEY.items()}[key]
    if not os.path.exists(c) or any(os.path.getmtime(q)>os.path.getmtime(c) for q in src):
        F=[f for f in view.MM.MAPS if f.__name__==key][0]; m=view.chk.ready(F); new=[q for q in m.X if q['s']=='mod' and q['m'] in v6.NAMES]; m.X=[q for q in m.X if not(q['s']=='mod' and q['m'] in v6.NAMES)]
        S=cat([view.scene(m)]+[soft(natural.NEW[q['m']],q['x'],q['y'],q['z'],q['r'],(q['sx'],q['sy'],q['sz']),view.pal.BASE.get(q['c'],q['c']) if q['c']!='white' else '#ffffff',5) for q in new]); np.savez(c,a=S[0],b=S[1],c=S[2]); print('tris in picture',len(S[0]))
    z=np.load(c); S=(z['a'],z['b'],z['c']); sk=view.SKY[nm]; I=[]; big='--big' in sys.argv
    for l in sys.stdin:
        w=l.split()
        if len(w)<7: continue
        v=list(map(float,w[1:])); f='/tmp/_v.png'; pic(S,v[:3],v[3:6],v[6] if len(v)>6 else 75,1400 if big else 900,780 if big else 480,f,sky=sk[0],hor=sk[1],light=sk[2],R=330); i=cv2.imread(f); cv2.putText(i,w[0]+' '+' '.join(w[1:7]),(8,22),0,.6,(0,0,255),2); I.append(i)
    k=1 if len(I)==1 else 2
    if len(I)%k: I.append(I[0]*0)
    cv2.imwrite(f'{O}{what}.png',np.vstack([np.hstack(I[i:i+k]) for i in range(0,len(I),k)])); print(f'{O}{what}.png')
