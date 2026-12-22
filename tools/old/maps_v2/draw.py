import math, numpy as np, sys
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, Circle, Ellipse
import matplotlib.patheffects as pe
from layouts import MAPS
from geo import parts, vents, loc, check, top, foot, HIDE, HC, sub
PAL={ "Old Town":dict(floor="#e8c98f",wall="#d99a5b",path="#f3deb0",low="#a8683a",roof="#c8553d",bg="#2b1c12",void="#2b1c12"),
 "Cargo Ship":dict(floor="#8fa3b8",wall="#e9eef4",cargo="#e4572e",cargo2="#2f8fd8",low="#f2c230",metal="#66788c",bg="#0c3047",void="#0c3047"),
 "Rooftop Run":dict(tower="#9b8fd1",hut="#f08fb0",path="#ffd25e",low="#ef7d57",metal="#7fc8d8",bg="#17132e",void="#17132e"),
 "Reactor":dict(floor="#4d5a63",wall="#8fb5a4",metal="#d9a441",low="#e07a3f",glow="#8dffb0",bg="#10191a",void="#10191a"),
 "Frost Valley":dict(floor="#e6f1f8",rock="#8596a6",wood="#b07a4a",metal2="#5f7f9e",low="#9c7b5c",snow="#cfe2ef",bg="#1d3548",void="#1d3548")}
COM=dict(ice="#a5daf2",trunk="#7a5336",leaf="#5fa35a",hay="#f0c040",tarp="#3f9e7c",wood="#b07a4a",metal="#7c8a97",snow="#cfe2ef",roof="#b0543c",path="#e8dcc0")
def rgb(h): return np.array([int(h[i:i+2],16) for i in (1,3,5)])/255
def col(m,q): 
    p=PAL[m["name"]]; return rgb(p.get(q["c"]) or COM.get(q["c"],"#cccccc"))
def corners(q):
    f=[loc(q,a*q["w"]/2,b*q["d"]/2) for a,b in ((-1,-1),(1,-1),(1,1),(-1,1))]
    if q["s"]=="cyl": f=[loc(q,q["w"]/2*math.cos(t),q["w"]/2*math.sin(t)) for t in np.linspace(0,2*math.pi,24,endpoint=False)]
    return f
def faces(q):
    f=corners(q); y0,y1=q["y"],q["y"]+q["h"]; n=len(f)
    ty=[y1]*n if q["s"]!="ramp" else [y1,y1,y0,y0]
    yield [(f[i][0],ty[i],f[i][1]) for i in range(n)]
    for i in range(n):
        j=(i+1)%n; yield [(f[i][0],y0,f[i][1]),(f[j][0],y0,f[j][1]),(f[j][0],ty[j],f[j][1]),(f[i][0],ty[i],f[i][1])]
def iso(m,P,S=2200,yaw=35,pitch=38,extra=None,pad=1.05,aspect=.62,bg=None):
    a,b=math.radians(yaw),math.radians(pitch)
    R=np.array([math.cos(a),0,-math.sin(a)]); F=np.array([-math.sin(a)*math.cos(b),-math.sin(b),-math.cos(a)*math.cos(b)]); U=np.cross(R,F); L=np.array([.45,.8,.3]); L/=np.linalg.norm(L)
    T=[]
    for q in P:
        c=col(m,q) if "rgb" not in q else q["rgb"]
        for f in faces(q):
            v=np.array(f,float); n=np.cross(v[1]-v[0],v[2]-v[0]); l=np.linalg.norm(n)
            if l<1e-6: continue
            n/=l; 
            if n@F>0: n=-n
            T.append((v,c*(.52+.5*max(0,n@L))))
    pts=np.concatenate([t[0] for t in T]); px,py=pts@R,pts@U; W=S; H=int(S*aspect)
    k=min(W/(np.ptp(px)*pad),H/(np.ptp(py)*pad)); ox,oy=(px.max()+px.min())/2,(py.max()+py.min())/2
    img=np.ones((H,W,3))*rgb(bg or PAL[m["name"]]["bg"]); Z=np.full((H,W),1e9); proj=lambda v:((v@R-ox)*k+W/2,H/2-(v@U-oy)*k,v@F)
    for v,c in T:
        X,Y,D=proj(v)
        for i in range(1,len(v)-1):
            x0,x1,x2=X[0],X[i],X[i+1]; y0,y1,y2=Y[0],Y[i],Y[i+1]; de=(x1-x0)*(y2-y0)-(x2-x0)*(y1-y0)
            if abs(de)<1e-6: continue
            a0,a1=max(int(min(x0,x1,x2)),0),min(int(max(x0,x1,x2))+2,W); b0,b1=max(int(min(y0,y1,y2)),0),min(int(max(y0,y1,y2))+2,H)
            if a0>=a1 or b0>=b1: continue
            gx,gy=np.meshgrid(np.arange(a0,a1)+.5,np.arange(b0,b1)+.5)
            u=((gx-x0)*(y2-y0)-(x2-x0)*(gy-y0))/de; w=((x1-x0)*(gy-y0)-(gx-x0)*(y1-y0))/de
            z=D[0]+u*(D[i]-D[0])+w*(D[i+1]-D[0]); ins=(u>=-1e-6)&(w>=-1e-6)&(u+w<=1+1e-6)&(z<Z[b0:b1,a0:a1]-1e-4)
            Z[b0:b1,a0:a1][ins]=z[ins]; img[b0:b1,a0:a1][ins]=c
    # soft dark edges where depth jumps
    e=np.zeros((H,W)); g=lambda A,B:np.minimum(np.abs(A-B)/3,1)*.35
    e[1:]=np.maximum(e[1:],g(Z[1:],Z[:-1])); e[:,1:]=np.maximum(e[:,1:],g(Z[:,1:],Z[:,:-1])); img*=1-e[...,None]
    img=(img[::2,::2]+img[1::2,::2]+img[::2,1::2]+img[1::2,1::2])/4 if H%2==0 and W%2==0 else img
    return np.clip(img,0,1),lambda x,y,z:tuple(float(c[0])/2 for c in proj(np.array([[x,y,z]],float))[:2])
def plan(ax,m,info=None,reach=None,lo=-99,hi=999,title=None):
    P=[q for q in parts(m) if not q.get("roof") and q["y"]>=lo and q["y"]<hi]; ax.set_facecolor(PAL[m["name"]]["void"])
    if lo<=-2 and m.get("river"):
        pass
    hs=[q["y"]+q["h"] for q in P]
    for q in sorted(P,key=lambda q:q["y"]+q["h"]):
        c=col(m,q)
        if q["s"]=="ramp": c=c*.55+.45*rgb("#ffe08a")
        t=q["y"]+q["h"]; sh=.86+.14*min(1,max(0,(t+17)/50)); ax.add_patch(Polygon(corners(q),fc=np.clip(c*sh,0,1),ec=(0,0,0,.45),lw=.5,alpha=.8 if q["c"]=="leaf" else 1))
        if q["s"]=="ramp": (x0,z0),(x1,z1)=loc(q,0,q["d"]*.32),loc(q,0,-q["d"]*.32); ax.annotate("",(x1,z1),(x0,z0),arrowprops=dict(arrowstyle="-|>",color="#40310a",lw=1.4))
        if q["c"]=="floor" and m.get("river") and m["name"]=="Frost Valley":
            r=np.array(m["river"],float); 
    if False:
        r=np.array(m["river"],float); ax.plot(r[:,0],r[:,1],color="#8fd0f0",lw=17,alpha=.55,solid_joinstyle="round",zorder=1.5)
    if reach is not None:
        N,D=reach; a=np.zeros(N.X.shape)*np.nan
        for r,c,y in D: a[r,c]=1
        ax.imshow(a,extent=(N.xs[0]-1,N.xs[-1]+1,N.zs[-1]+1,N.zs[0]-1),cmap="autumn",alpha=.45,zorder=8)
    st=[pe.withStroke(linewidth=2.2,foreground="#1a1a1a")]
    for a,b,y in vents(m):
        if lo<=y<hi: ax.plot([a[0],b[0]],[a[1],b[1]],color="#ff7a1a",lw=2.4,zorder=6,path_effects=[pe.withStroke(linewidth=3.8,foreground="#1a1a1a")])
    for p in m["pieces"]:
        if not lo<=p.get("y",0)<hi: continue
        if p["t"]=="hide": ax.add_patch(Circle((p["x"],p["z"]),6.2,fc="#2fbf5b",ec="#0d3018",lw=1.2,zorder=9)); ax.text(p["x"],p["z"],"H",ha="center",va="center",fontsize=7.5,weight="bold",color="white",zorder=10)
        if p["t"]=="smoke": ax.add_patch(Circle((p["x"],p["z"]),13,fc=(1,1,1,.42),ec="#ffffff",lw=1.6,ls=(0,(3,2)),zorder=7)); ax.text(p["x"],p["z"],"S",ha="center",va="center",fontsize=9,weight="bold",color="#33424f",zorder=8)
        if p.get("n") and p["t"]!="hide": ax.text(p["x"],p["z"],p["n"],ha="center",va="center",fontsize=7,color="white",weight="bold",zorder=11,path_effects=st)
    x,z,_=m["spawn"]
    if lo<=m["spawn"][2]<hi:
        for s,c,n in ((1,"#2d8cff","BLUE"),(-1,"#ff4545","RED")): ax.add_patch(Circle((x*s,z*s),12,fc=c,ec="white",lw=1.8,zorder=9)); ax.text(x*s,z*s,n,ha="center",va="center",fontsize=7,weight="bold",color="white",zorder=10)
    W,D=m["size"]; ax.set_xlim(-W/2-12,W/2+12); ax.set_ylim(D/2+12,-D/2-12); ax.set_aspect("equal"); ax.set_xticks([]); ax.set_yticks([])
    for s in ax.spines.values(): s.set_visible(False)
    if title: ax.set_title(title,color="white",fontsize=10,loc="left")
if __name__=="__main__":
    fig,ax=plt.subplots(3,2,figsize=(20,22),facecolor="#111")
    for a,m in zip(ax.flat,MAPS):
        from geo import Nav
        N=Nav(m); x,z,y=m["spawn"]; s=N.near(x,z,y); D=N.walk(s) if s else {}
        plan(a,m,reach=(N,D)); a.set_title(f"{m['name']} start={s} reach={len(D)}",color="w")
    plt.tight_layout(); plt.savefig("debug.png",dpi=75)
