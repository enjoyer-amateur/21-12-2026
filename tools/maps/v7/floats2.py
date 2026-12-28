"""second look at everything floats.py found: do the lowest points of the model touch something?"""
import sys; from floats import *
def look(k):
    S=Scene(k); c,y,o,g=columns(S); x0,z0,nx,nz,s=g; i=np.lexsort((y,c)); C,Y,O=c[i],y[i],o[i]; out=[]; st=np.searchsorted(C,np.arange(nx*nz+1)); O2=np.asarray(S.obj,dtype=object)
    ob=-1; tri_o=S.o; T=S.t
    order=np.argsort(tri_o,kind='stable'); to=tri_o[order]; b=np.searchsorted(to,np.arange(len(S.obj)+1))
    for ob,n in enumerate(S.obj):
        if HANG.match(n) or b[ob]==b[ob+1] or n=='fill': continue
        V=T[order[b[ob]:b[ob+1]]].reshape(-1,3); lo=V[:,1].min(); 
        if abs(V[:,0].mean())>S.size[0]/2+8 or abs(V[:,2].mean())>S.size[1]/2+8: continue
        rock=re.match(r'Mesh(Fv|Hy|Rb)(Rock|Stones|Crag|Spire|Den)|MeshRock',n); L=V[V[:,1]<lo+(.35 if not rock else 1.2)]; L=np.unique(np.round(L,2),axis=0)
        if len(L)>300: L=L[::len(L)//300]
        G=[]
        for v in L:
            a=int((v[0]-x0)/s); d=int((v[2]-z0)/s); best=99
            for da in(0,1,-1):
                for dd in(0,1,-1):
                    k_=(a+da)*nz+d+dd
                    if 0<=k_<nx*nz: q=slice(st[k_],st[k_+1]); w=Y[q][O[q]!=ob]; w=w[w<v[1]+(.3 if not rock else 8)]; best=min(best,v[1]-w.max()) if len(w) else best
            G.append(best)
        G=np.array(G); f=(G.max() if rock else G.min())
        if f>.12: out.append((n,round(float(V[:,0].mean()),1),round(float(lo),1),round(float(V[:,2].mean()),1),round(float(f),2)))
    return out
if __name__=='__main__':
    for k in sys.argv[1:] or KEYS: o=look(k); print('##',k,len(o),sorted(o,key=lambda a:-a[4]))
