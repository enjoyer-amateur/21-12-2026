"""Where the zone can end: open ground that both teams reach in a similar time."""
import math, numpy as np, core
SIZE={'Oil Rig':90,'Cargo Ship':75,'Hydro Dam':125,'Airport':130,'Rocket Base':125,'Rail Yard':125,'Frost Valley':130} # radius of the last circle: it holds about a quarter of all the ground you can walk on (MatchConfig.ZoneSize)
def find(m,R=26,n=16):
    N=core.Nav(m); A,_=N.walk(N.near(*m.blue)); B,_=N.walk(N.near(*m.red)); K=[k for k in A if k in B]; P=np.array([(N.xs[c],y,N.zs[r]) for r,c,y in K]); a=np.array([A[k] for k in K]); b=np.array([B[k] for k in K])
    from scipy.spatial import cKDTree
    T=cKDTree(P[:,[0,2]]); W,D=m.size; out=[]
    dry=np.ones(len(P),bool)
    for x,z,w,d,top,deep in getattr(m,'water',[]): dry&=~((abs(P[:,0]-x)<w/2+4)&(abs(P[:,2]-z)<d/2+4)&(P[:,1]<top-1.2))
    if m.G is not None: g_=np.nan_to_num(m.G.at(P[:,0],P[:,2]),nan=-99.); dry&=P[:,1]-g_<(13 if m.name=='Rocket Base' else 9)
    for f,lo in((.55,.62),(.42,.5),(.3,.4)):
        ok=(abs(P[:,0])<W/2-34)&(abs(P[:,2])<D/2-min(34,D*.22))&(np.minimum(a,b)/np.maximum(np.maximum(a,b),1)>lo); I=np.flatnonzero(ok&dry)[::5]; g=[]
        for i in I:
            q=np.array(T.query_ball_point(P[i,[0,2]],R)); s=(abs(P[q,1]-P[i,1])<5).sum()/(math.pi*R*R/4)
            near=(np.hypot(P[q,0]-P[i,0],P[q,2]-P[i,2])<7)&(abs(P[q,1]-P[i,1])<2)
            if s>f and near.sum()>26: g.append(i)
        if len(g)>=40: break
    g=np.array(g); U=np.unique(P[:,[0,2]],axis=0); TU=cKDTree(U); sh=np.array([len(q) for q in TU.query_ball_point(P[g][:,[0,2]],SIZE[m.name])])/len(U); g=g[sh>=.8*np.quantile(sh,.9)]; print('zone',m.name,SIZE[m.name],'holds',round(float(sh[sh>=.8*np.quantile(sh,.9)].min()),2),'-',round(float(sh.max()),2),'of the ground'); C=[g[np.argmin(np.hypot(P[g,0],P[g,2]))]]
    while len(C)<n:
        d=np.min([np.hypot(P[g,0]-P[c,0],P[g,2]-P[c,2]) for c in C],0)
        if d.max()<22: break
        C.append(g[d.argmax()])
    return [tuple(np.round(P[c],1).tolist()) for c in C]
if __name__=='__main__':
    import pickle
    for m in pickle.load(open('/tmp/new.pkl','rb'))[0]: Z=find(m); print(m.name,len(Z),Z)
