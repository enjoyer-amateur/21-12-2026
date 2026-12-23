"""Everything flat in the lobby from ONE outline: plaza, avenues, promenade, forecourts. Pavers fill it, one kerb runs round it, grass starts right behind it."""
from forge import *; import mapbox_earcut as ec, pickle, sys
from shapely.geometry import Polygon,Point,box as sbox,LineString,MultiPolygon
from shapely.ops import unary_union as U
from shapely import affinity
SEC={'Armory':(315,77,11,-23,'#2f80f5'),'Lab':(270,77,11,-23,'#ff8a1f'),'Studio':(225,79,11,-23,'#a24be8'),'Range':(0,62,4,-20,'#ef4352'),'Ranks':(45,60,10,-21,'#f7c325'),'Daily':(90,60,7,-22,'#ff5fae'),'Bank':(135,60,10,-22,'#35bf58')}
def fr(a,r): # section frame: local (x right of the building seen from the middle.., z towards the middle)
    t=math.radians(a); d=A(math.sin(t),-math.cos(t)); return d*r,A(math.cos(t),math.sin(t)),-d   # place, side, towards the middle
def P(a,r,pts): o,s,f=fr(a,r); return Polygon([o+s*x+f*z for x,z in pts])
def ringp(r0,r1): return Point(0,0).buffer(r1,64).difference(Point(0,0).buffer(r0,64))
feet={}
for n,(a,w,f,b,c) in SEC.items():
    if n=='Daily':
        o,s,t=fr(a,122); q=o-s*13.8*-1*-1+t*-7; feet[n]=U([Point(*(o+s*-13.8+t*-7)).buffer(14.9,32),P(a,122,[(1.2,-11),(30,-11),(30,2.8),(1.2,2.8)])])
    else: feet[n]=P(a,122,[(-w/2,b),(w/2,b),(w/2,f),(-w/2,f)])
hub=Point(0,0).buffer(64,64); prom=ringp(94.5,107); ave=U([P(a,0,[(-9,60),(9,60),(9,98),(-9,98)]) for a in(180,270,0,90)]) # frame of the opposite angle
ap={}
for n,(a,w,f,b,c) in SEC.items():
    w2=w/2-1.5 if n!='Daily' else 28; o=122-f; g=P(a,122,[(-w2,f-3),(w2,f-3),(w2-4,122-100),(-w2+4,122-100)]); ap[n]=g
arr=Polygon([(-39,100),(39,100),(39,128),(30,138),(-30,138),(-39,128)]); au=Point(-28.7,69.3).buffer(17.5,48); cr=Point(28,82).buffer(24.5,48)
F=U(list(feet.values())); region=U([hub,prom,ave,arr,au,cr]+list(ap.values()))
region=region.buffer(5,32).buffer(-9,32).buffer(4,32); region=Polygon(region.exterior,[h for h in region.interiors if Polygon(h).area>260])
PAD=Point(0,0).buffer(29.4,64); W=region.difference(PAD).difference(F.buffer(.35))
SAND,TAN,GREY='#ead9b8','#dcc59c','#b9a47f'
def mix(a,b,t): return H(a)*(1-t)+H(b)*t
def polar(c,rows,phase=0):
    for i,(r0,r1,n,col) in enumerate(rows):
        for k in range(n):
            t0,t1=(k+.5*(i%2)+phase)*2*math.pi/n,(k+1+.5*(i%2)+phase)*2*math.pi/n; m=max(1,int((t1-t0)*r1/3)); T_=np.linspace(t0,t1,m+1); yield Polygon([(c[0]+r1*math.sin(t),c[1]-r1*math.cos(t)) for t in T_]+[(c[0]+r0*math.sin(t),c[1]-r0*math.cos(t)) for t in T_[::-1]]),col
def grid(a,cx,x0,x1,z0,z1,u,v,cols):
    o,s,f=fr(a,0); j=0
    for i,z in enumerate(np.arange(z0,z1,v)):
        for x in np.arange(x0-(u/2 if i%2 else 0),x1+u,u): yield Polygon([o+s*(cx+p)-f*q for p,q in((x,z),(x+u,z),(x+u,z+v),(x,z+v))]),cols[i%len(cols)]
def rows(r0,r1,k,size,cols,dark=None):
    e=np.linspace(r0,r1,k+1); return [(e[i],e[i+1],2*round(math.pi*(e[i]+e[i+1])/size/2),dark if dark is not None and i in(0,k-1) else cols[i%len(cols)]) for i in range(k)]
Z=[]; done=PAD.buffer(0)
def zone(shape,cells): 
    global done
    s=shape.intersection(W).difference(done); Z.append((s,cells)); done=done.union(shape)
zone(hub,list(polar((0,0),rows(32.6,64,6,6.4,[SAND,TAN],GREY))))
zone(au,list(polar((-28.7,69.3),rows(0.01,17.5,3,5.6,['#d9cdee','#c7b6e6'],'#a893d2'))))
zone(cr,list(polar((28,82),rows(0.01,24.5,4,6.2,['#e9dfca','#dccfb4'],GREY))))
zone(prom,list(polar((0,0),rows(94.5,107,3,6.2,[SAND,TAN],GREY))))
for a in(0,90,180,270): zone(P((a+180)%360,0,[(-9,60),(9,60),(9,98),(-9,98)]),list(grid(a,0,-9,9,58,100,6,5,[SAND,TAN])))
for n,(a,w,f,b,c) in SEC.items(): zone(ap[n].buffer(6),list(grid(a,0,-45,45,100,124,6,4,[mix(SAND,c,.34),mix(TAN,c,.30)])))
zone(W.buffer(1),list(grid(180,0,-60,60,60,142,6.4,5.4,[SAND,TAN])))
def tri(poly):
    poly=poly if poly.exterior.is_ccw else Polygon(list(poly.exterior.coords)[::-1],[list(h.coords) for h in poly.interiors]); R=[list(poly.exterior.coords)[:-1]]+[list(h.coords)[:-1] for h in poly.interiors]; V=np.array(sum(R,[]),float); return V,ec.triangulate_float64(V,np.cumsum([len(r) for r in R]).astype(np.uint32)).reshape(-1,3)
def polys(g): return [g] if g.geom_type=='Polygon' else [q for q in getattr(g,'geoms',[]) if q.geom_type=='Polygon']
def flat(p,V,F_,y,zone,col): T=np.array([[A(V[i][0],y,V[i][1]) for i in f] for f in F_]); n=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0])[:,1]<0; T[n]=T[n][:,::-1]; p.L.append((zone,T,np.broadcast_to(A(0,1,0),T.shape).copy(),np.broadcast_to(H(col) if isinstance(col,str) else col,T.shape).copy()))
def quads(p,a,b,ya,yb,zone,col,smooth=None):
    n=len(a); i=np.arange(n); j=(i+1)%n; q=lambda P,y:np.c_[P[:,0],np.full(n,y),P[:,1]]; A_,B_=q(a,ya),q(b,yb); T=np.concatenate([np.stack([A_[i],A_[j],B_[j]],1),np.stack([A_[i],B_[j],B_[i]],1)]); N=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); N/=np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-9); w=N[:,1]<-.001; T[w]=T[w][:,::-1]; N[w]*=-1; p.L.append((zone,T,np.repeat(N[:,None],3,1),np.broadcast_to(H(col) if isinstance(col,str) else col,T.shape).copy())); return T,N
def kerb(p,line,prof,col,closed):
    L_=np.array(line.coords)[:,:2]; L_=L_[:-1] if closed else L_
    if len(L_)<2: return
    e=(np.roll(L_,-1,0)-L_); e[-1]=e[-1] if closed else e[-2]; e/=np.linalg.norm(e,axis=1,keepdims=True); pr=np.roll(e,1,0); pr[0]=pr[0] if closed else e[0]; t=e+pr; t/=np.linalg.norm(t,axis=1,keepdims=True); no=np.stack([-t[:,1],t[:,0]],1)
    m=L_[len(L_)//2]+no[len(L_)//2]*.4; no=no if not region.contains(Point(*m)) else -no; n=len(L_)
    for (d0,y0),(d1,y1) in zip(prof[:-1],prof[1:]):
        a,b=L_+no*d0,L_+no*d1; i=np.arange(n if closed else n-1); j=(i+1)%n; A_=np.c_[a[:,0],np.full(n,y0),a[:,1]]; B_=np.c_[b[:,0],np.full(n,y1),b[:,1]]; T=np.concatenate([np.stack([A_[i],A_[j],B_[j]],1),np.stack([A_[i],B_[j],B_[i]],1)]); N=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); N/=np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-9)
        want=np.c_[no[:,0]*(y0-y1 if 0 else 1),np.zeros(n),no[:,1]]; s=np.array([y1-y0,0]); dirn=(d1-d0); # outside of the profile: up, or away from the kerb
        o=np.concatenate([want[i],want[i]])*(-(y1-y0)); o[:,1]=dirn; w=(N*o).sum(1)<0; T[w]=T[w][:,::-1]; N[w]*=-1; NN=np.repeat(N[:,None],3,1)
        p.L.append(('Stone',T,NN,np.broadcast_to(H(col)*(1.05 if abs(y1-y0)<.01 else .92 if y1>y0 else .85),T.shape).copy()))
def make():
    p=Part()
    for g in polys(W): V,F_=tri(g.simplify(.04)); flat(p,V,F_,.27,'Pave','#a08f73')
    k=0
    for s,cells in Z:
        if s.is_empty: continue
        for c,col in cells:
            for q in polys(c.intersection(s)):
                if q.area<1.2: continue
                a=q.buffer(-.09,join_style=2); 
                for a in polys(a):
                    b=a.buffer(-.13,join_style=2)
                    if a.area<1 or b.geom_type!='Polygon' or b.is_empty: continue
                    a=a.simplify(.03); A_=np.array(a.exterior.coords)[:-1]; n=len(A_)
                    if not a.exterior.is_ccw: A_=A_[::-1]
                    B_=off(A_,-.13); V,F_=tri(Polygon(B_)); flat(p,V,F_,.42,'Pave',col); quads(p,A_,B_,.27,.42,'Pave',(H(col) if isinstance(col,str) else col)*1.07 if 0 else (H(col) if isinstance(col,str) else col)*.9); k+=1
    prof=[(-.05,.2),(-.05,.62),(.1,.76),(1.0,.76),(1.15,.62),(1.15,-.5)]
    for r in[region.exterior]+list(region.interiors):
        l=LineString(r.coords).simplify(.05).segmentize(5).difference(F.buffer(1.0)); 
        for g in([l] if l.geom_type=='LineString' else l.geoms): cl=g.is_ring; kerb(p,g,prof,'#f1ead9',cl)
    print(k,'pavers'); return p
def mask():
    """which 4-stud cells of grass are free, seen from the middle. '1' grass, '2' grass where nothing big may stand"""
    n=47; solid=U([region.buffer(1.15),F.buffer(1.3)]); near=solid.buffer(3.2); out=[]
    for i in range(2*n):
        for j in range(2*n):
            q=Point((i+.5-n)*4,(j+.5-n)*4); c=sbox(q.x-1.6,q.y-1.6,q.x+1.6,q.y+1.6); a=c.intersection(solid).area/c.area; out.append('0' if a>.42 else '2' if near.contains(q) else '1')
    return n,''.join(out)
if __name__=='__main__':
    import lview as view; P_=make(); D={}
    for z,(Pp,N,C) in {z:[np.concatenate(x) for x in zip(*[l[1:] for l in P_.L if l[0]==z])] for z in{l[0] for l in P_.L}}.items():
        key=np.c_[np.round(Pp.reshape(-1,3)*400),np.round(N.reshape(-1,3)*50),np.round(C.reshape(-1,3)*100)].astype(np.int64); _,a,b=np.unique(key,axis=0,return_index=True,return_inverse=True); D[z]=(Pp.reshape(-1,3)[a],N.reshape(-1,3)[a],b.reshape(-1,3),C.reshape(-1,3)[a])
    print({k:len(v[2]) for k,v in D.items()}); pickle.dump((D,[]),open('b_ground.pkl','wb')); pickle.dump(mask(),open('mask.pkl','wb'))
    view.MATS['Pave']=(0,.8); view.add(D); order=[('armory','Armory'),('lab','Lab'),('studio','Studio'),('practice2','Range'),('fame','Ranks'),('daily','Daily'),('bank2','Bank'),('pad',None)]
    for f,n in order:
        if n is None: view.add(pickle.load(open(f'b_{f}.pkl','rb'))[0]); continue
        d,_=pickle.load(open(f'b_{f}.pkl','rb')); o,s,t=fr(SEC[n][0],122); view.add(d,(o[0],0,o[1]),math.degrees(math.atan2(t[0],t[1])))
    view.shot((0,175,260),(0,0,15),50,1300,900,'v_ground.png',16)
