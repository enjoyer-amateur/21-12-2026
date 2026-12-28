"""What hangs in the air? For every model: is there anything under or in it that it stands on. python3 floats.py [map..]"""
import sys,pickle; from gv import *
LC=ctypes.CDLL('/root/v7/libcols.so'); LC.cols.restype=ctypes.c_long
HANG=re.compile(r'^(Back|SoftFvLift(Chair|Cable)|SoftWires|SoftFlow|RoofLight|Windsock|part:|ground|water)')
def columns(S,s=.5):
    W,D=S.size; x0,z0=-W/2-40,-D/2-40; nx,nz=int((W+80)/s),int((D+80)/s); m=np.array([not o.startswith('Back') and o!='water' for o in S.obj])[S.o]; T=S.t[m]; M=40_000_000; c=np.zeros(M,np.int32); y=np.zeros(M,np.float32); t=np.zeros(M,np.int32); n=LC.cols(q(T),ctypes.c_long(len(T)),cf(x0),cf(z0),cf(s),nx,nz,c.ctypes.data_as(ctypes.c_void_p),y.ctypes.data_as(ctypes.c_void_p),t.ctypes.data_as(ctypes.c_void_p),ctypes.c_long(M)); assert n>=0; c,y,o=c[:n],y[:n],S.o[m][t[:n]]; i=np.lexsort((y,c)); return c[i],y[i],o[i],(x0,z0,nx,nz,s)
def run(k,S=None):
    S=S or Scene(k); c,y,o,g=columns(S); out=[]; tiny=[]; i=np.lexsort((y,c,o)); C,Y,O=c[i],y[i],o[i]; first=np.r_[True,(O[1:]!=O[:-1])|(C[1:]!=C[:-1])]; last=np.r_[first[1:],True]; fc,fy,fo=C[first],Y[first],O[first]; ly=Y[last]
    # the surface of something else that is nearest under (or inside) the bottom of this column
    key=c.astype(np.int64)*4096+np.round((y+200)*8).astype(np.int64); pos=np.searchsorted(key,fc.astype(np.int64)*4096+np.round((fy+200)*8).astype(np.int64)+1,side='right'); gap=np.full(len(fc),99.); 
    for back in range(1,7):
        p=np.clip(pos-back,0,len(c)-1); ok=(c[p]==fc)&(o[p]!=fo)&(pos-back>=0); gap=np.where((gap>90)&ok,fy-y[p],gap)
    inside=np.zeros(len(fc),bool) # something else runs through it
    for f in range(0,8):
        p=np.clip(pos+f,0,len(c)-1); inside|=(c[p]==fc)&(o[p]!=fo)&(y[p]<ly)
    gap=np.where(inside,0,gap); order=np.argsort(fo,kind='stable'); fo,fc,fy,gap=fo[order],fc[order],fy[order],gap[order]; s=np.searchsorted(fo,np.arange(len(S.obj)+1))
    for ob in range(len(S.obj)):
        n=S.obj[ob]
        if HANG.match(n) or s[ob]==s[ob+1]: continue
        G_,Y_,C_=gap[s[ob]:s[ob+1]],fy[s[ob]:s[ob+1]],fc[s[ob]:s[ob+1]]; x0,z0,nx,nz,q_=g; X=x0+(C_//nz+.5)*q_; Z=z0+(C_%nz+.5)*q_
        if (abs(X.mean())>S.size[0]/2+8) or (abs(Z.mean())>S.size[1]/2+8): far=1
        else: far=0
        mn=G_.min(); share=(G_>.4).mean()
        out.append((n,ob,round(float(X.mean()),1),round(float(Y_.min()),1),round(float(Z.mean()),1),round(float(mn),2),round(float(share),2),far))
    return S,out
if __name__=='__main__':
    R={}
    for k in sys.argv[1:] or KEYS:
        S,o=run(k); R[k]=o; b=[a for a in o if a[5]>.12]; print('##',k,'models',len(o),'hang in the air',len(b)); print('  in the map:',[(a[0],a[2],a[3],a[4],a[5]) for a in sorted(b,key=lambda a:-a[5]) if not a[7]][:40]); print('  outside:',len([1 for a in b if a[7]]))
        r=[a for a in o if re.match(r'Mesh.*(Rock|Stone|Boulder|Crag|Cliff)|Rock|Cliff|Pebb',a[0]) and a[5]<=.12 and a[6]>.12]; print('  rocks with a gap under them:',[(a[0],a[2],a[4],a[6]) for a in sorted(r,key=lambda a:-a[6])][:30])
    pickle.dump(R,open('floats.pkl','wb'))
