"""Where do you see the back side of something that has no back side (in the game: you look through it)? python3 holes.py [map..]"""
import sys,pickle,collections; from gv import *
def run(k,S=None,n=260,seed=1,W=200,H=130):
    P=pickle.load(open('/root/v7/walk.pkl','rb'))[k]; S=S or Scene(k); r=np.random.default_rng(seed); C={}
    for p in P[r.permutation(len(P))]: C.setdefault((int(p[0]//16),int(p[1]//8),int(p[2]//16)),p)
    E=list(C.values()); r.shuffle(E); E=E[:n]; cnt=collections.Counter(); best={}
    for e in E:
        for j in range(5):
            a=j*math.pi/2+.4; d=(math.cos(a),-.05,math.sin(a)) if j<4 else (.3,-.9,.3); eye=np.array(e)+[0,4.4,0]; _,I,Z=S.pic(eye,eye+d,95,W,H,debug=1,ids=True); m=I<=-2
            if m.any():
                u,c=np.unique(-2-I[m],return_counts=True)
                for o,v in zip(u,c):
                    cnt[o]+=int(v)
                    if v>best.get(o,(0,))[0]: ii=np.argwhere((I==-2-o)); best[o]=(int(v),tuple(np.round(eye,1)),tuple(np.round(eye+np.array(d),1)),float(Z[I==-2-o].mean()))
    return S,E,cnt,best
if __name__=='__main__':
    for k in sys.argv[1:] or KEYS:
        S,E,cnt,best=run(k); by=collections.Counter(); 
        for o,v in cnt.items(): by[S.obj[o]]+=v
        print('##',k,'eyes',len(E),'see-through pixels per view %.1f'%(sum(cnt.values())/len(E)/5),[(a,b) for a,b in by.most_common(14)]); pickle.dump((dict(cnt),best,S.obj),open(f'holes_{k}.pkl','wb'))
