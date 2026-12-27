"""smooth pictures of a whole map: ey.py <map> <name> [wWxH] "ex,ey,ez,tx,ty,tz[,fov]" ... ; 'top' = from above, 'hero'. Eye y prefixed with + = above the ground"""
import sys,os; sys.path.insert(0,'/root/v6/frost_valley/src'); from pv import *; import chk,maps2 as MM,view,core,pal,natural,props2 as P2,time
def terr(G):
    P=np.stack([G.X,G.h,G.Z],-1); h=np.nan_to_num(G.h); gx,gz=np.gradient(h,4.); n=np.stack([-gx,np.ones_like(h),-gz],-1); n/=np.linalg.norm(n,axis=-1,keepdims=True); import terra; col=np.array([H(terra.COL[k]) for k in terra.MATS])[G.m]; v=terra.value(G.X,G.Z,9,5)[...,None]*.03+1; col=np.clip(col*v,0,1); k=np.pad(col,((1,1),(1,1),(0,0)),mode='edge'); col=(k[:-2,1:-1]+k[2:,1:-1]+k[1:-1,:-2]+k[1:-1,2:]+4*col)/8
    f=lambda A:(lambda a,b,c,d:np.concatenate([np.stack([a,c,b],2).reshape(-1,3,3),np.stack([a,d,c],2).reshape(-1,3,3)]))(A[:-1,:-1],A[1:,:-1],A[1:,1:],A[:-1,1:]); T,N,C=f(P),f(n),f(col); ok=~np.isnan(T).any((1,2)); T,N,C=fine(T[ok],N[ok],C[ok],3.1); q=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); b=q[:,1]<0; T[b]=T[b][:,::-1]; N[b]=N[b][:,::-1]; n=N.mean(1); return T,n/np.linalg.norm(n,axis=1,keepdims=True),C.mean(1)
def scene(m):
    L=[tuple(np.asarray(a,float) for a in core.mesh([q for q in m.P if not q.get('hull') and q['c']!='clear'],pal.pal))[:3]]
    if m.G is not None: L.append(terr(m.G))
    D={}
    for q in m.X:
        if q['s']=='mod':
            if q['m'] not in D: D[q['m']]=natural.NEW.get(q['m']) or P2.REG[q['m']]().done()
            k=('t',q['m'],q['c'])
            if k not in D: D[k]=tri(D[q['m']],L=1.6 if q['m'] in natural.NEW else 9,paint=pal.BASE.get(q['c'],q['c']) if q['c']!='white' else '#ffffff')
            T,N,C=D[k]; R=Ry(q['r']); L.append((T*[q['sx'],q['sy'],q['sz']]@R.T+[q['x'],q['y'],q['z']],N@R.T,C))
        elif q['s']=='ladder':
            t=M(ao=False); h=q['h']; [t.box(a*.85,0,b*.85,.3,h,.3,'#f2b632') for a in(-1,1) for b in(-1,1)]; [t.box(0,i*1.0+.4,b*.85,1.7,.22,.22,'#f2b632') for i in range(int(h)) for b in(-1,1)]; o=t.done()['R']; L.append(place((o[0][o[2]],o[1][o[2]].mean(1),o[3][o[2]].mean(1)),q['x'],q['y'],q['z'],q['r']))
        elif q['s']=='tree' and q['k'] in('Fir','Broad'): s_=q['h']/(25 if q['k']=='Fir' else 22); L.append(place(geo('PvFir' if q['k']=='Fir' else 'PvBroad','#ffffff',P2.REG),q['x'],q['y'],q['z'],q['r'],(s_,)*3))
        elif q['s']=='fx': # a mark, so that fires can be judged
            c={'chimney':'#d8dde3','steam':'#ffffff'}.get(q['k'],'#ff9a3c'); V,F=ico(2); s=.5*q['sc']; L.append(((V*[s*1.1,s*2,s*1.1]+[q['x'],q['y']+s*2,q['z']])[F],V[F].mean(1),np.repeat(H(c)[None],len(F),0)))
    for x,z,w,d,t,dep in getattr(m,'water',[]): n=24; a=np.linspace(-w/2,w/2,n+1); b=np.linspace(-d/2,d/2,n+1); q=np.stack(np.meshgrid(a,b,indexing='ij'),-1); q=np.stack([q[...,0]+x,0*q[...,0]+t,q[...,1]+z],-1); A,B,C_,E=q[:-1,:-1],q[1:,:-1],q[1:,1:],q[:-1,1:]; T=np.concatenate([np.stack([A,C_,B],2).reshape(-1,3,3),np.stack([A,E,C_],2).reshape(-1,3,3)]); L.append((T,np.repeat([[0,1.,0]],len(T),0),np.repeat(H('#2470a0' if m.name=='Cargo Ship' else '#2f7f9e')[None],len(T),0)))
    if m.name in back.BACK: L.append(tri(natural.back(m.name),L=60))
    return cat(L)
import back
if __name__=='__main__':
    key,name=sys.argv[1:3]; A=sys.argv[3:]; WW,HH=860,484
    if A[0][0]=='w': WW,HH=map(int,A[0][1:].split('x')); A=A[1:]
    F=[f for f in MM.MAPS if f.__name__==key][0]; m=chk.ready(F); S=scene(m); sk=view.SKY[m.name]; O=f'/root/v6/{key}/out/'; I=[]; tris=sum(sum(len(v[2]) for v in natural.NEW[q['m']].values()) if q['m'] in natural.NEW else 0 for q in m.X if q['s']=='mod'); print('models',sum(q['s']=='mod' for q in m.X),'new-model triangles',tris)
    for a in A:
        if a=='top': e,t,f=(0,540,30),(0,0,0),46
        elif a=='hero': e,t,f=m.hero
        else:
            up=a[0]=='~'; v=list(map(float,a.lstrip('~').split(','))); e,t,f=v[:3],v[3:6],(v[6] if len(v)>6 else 70)
            if up and m.G is not None: e[1]+=float(m.G.at(e[0],e[2]))
        p=f'/tmp/ey{os.getpid()}.png'; pic(S,e,t,f,WW,HH,p,sky=sk[0],hor=sk[1],light=sk[2],R=330); im=cv2.imread(p); os.remove(p); cv2.putText(im,a,(8,18),0,.45,(0,0,0),2); cv2.putText(im,a,(8,18),0,.45,(255,255,255),1); I.append(im)
    if len(I)%2 and len(I)>1: I.append(I[0]*0)
    cv2.imwrite(f'{O}{name}.png',np.vstack([np.hstack(I[i:i+2]) for i in range(0,len(I),2)]) if len(I)>1 else I[0]); print(f'{O}{name}.png')
