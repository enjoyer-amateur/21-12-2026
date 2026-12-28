import re,numpy as np,math,collections
D='/root/up9/src/'
ix=open(D+'server/MapModelData/Index.luau').read()
P=collections.defaultdict(list)
for n,z,p,c,t,m,s in re.findall(r'\{ "([^"|]+)\|(\w+)", \d+, (\d+), (-?\d+), (\d+), Vector3\.new\(([^)]*)\), Vector3\.new\(([^)]*)\) \}',ix):
    P[n].append((z,int(t),np.array(list(map(float,m.split(',')))),np.array(list(map(float,s.split(','))))))
MAPS=['OilRig','HydroDam','Airport','RocketBase','RailYard','CargoShip','FrostValley']
def load(m):
    s=open(D+f'shared/Maps/Data/{m}.luau').read(); names=re.findall(r'"([^"]*)"',re.search(r'\n\tNames = \{(.*?)\},\n',s,re.S)[1]); blk=s[s.index('\n\tModels = {'):]; blk=blk[:blk.index('\n\t}')]
    R=[]
    for r in re.findall(r'\{([^{}]*)\}',blk):
        a=[q.strip() for q in r.split(',')]; R.append((names[int(a[0])-1],*map(float,a[1:5]),*(float(a[i]) if len(a)>i else 1. for i in(6,7,8))))
    hid=[list(map(float,h.split(',')[:3])) for h in re.findall(r'\{ (-?[\d.]+, -?[\d.]+, -?[\d.]+), -?\d+, "',s)]
    sp=[tuple(map(float,q.split(','))) for q in re.findall(r'Spawn(?:Red)? = Vector3\.new\(([^)]*)\)',s)]
    return R,hid,sp
def parts(R):
    out=[]
    for n,x,y,z,t,sx,sy,sz in R:
        for zz,tr,m,s in P[n]:
            a=math.radians(t); mm=m*[sx,sy,sz]; c=[x+mm[0]*math.cos(a)+mm[2]*math.sin(a),y+mm[1],z-mm[0]*math.sin(a)+mm[2]*math.cos(a)]; ss=s*[sx,sy,sz]; out.append((n,zz,tr,*c,np.linalg.norm(ss)/2,ss.max()))
    return out
if __name__=='__main__':
    for m in MAPS:
        R,hid,sp=load(m); Q=parts(R); T=np.array([q[2] for q in Q],float); X=np.array([q[3:6] for q in Q]); r=np.array([q[6] for q in Q]); b=np.array([q[1] for q in Q]); back=np.array([q[0].startswith('Back') for q in Q])
        eyes=np.array([(a,c+4,d) for a,c,d in sp]+[(a,c+3,d) for a,c,d in hid]); fr=collections.Counter()
        for q in Q: fr[q[0]]+=q[2]
        L=[]
        for th in(0,.008,.012,.018):
            v=[]
            for e in eyes:
                d=np.linalg.norm(X-e,axis=1); k=(2*r/np.maximum(d-r,1)>=th)|back; v.append((T[k].sum(),k.sum()))
            v=np.array(v); L.append((th,int(v[:,0].mean()/1000),int(v[:,1].mean())))
        print(m,'parts',len(Q),'tris',int(T.sum()/1000),'k back',int(T[back].sum()/1000),'k',L,[(a,round(c/1000)) for a,c in fr.most_common(12)])
