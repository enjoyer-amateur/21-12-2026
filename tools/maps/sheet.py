import sys,os,textwrap,numpy as np,matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt, matplotlib.patheffects as pe
from matplotlib.patches import Circle
from maps import MAPS; from core import *; from kit import *; from pal import *
RC=["#ffd23f","#ff7a45","#5fe0ff"]; st=[pe.withStroke(linewidth=3,foreground="#141a26")]
SKY=[("#7fb2d8","#d6e6ee"),("#7fb8e6","#e3eef2"),("#8fc3ea","#e6eff4"),("#8bb8dc","#f0e2c4"),("#9bb8cf","#eadfce")]
def man(x,z,y,r=0,c="blue"): return at(x,z,r,y,[box(-.5,0,.9,1,2,"dark"),box(.5,0,.9,1,2,"dark"),box(0,0,2,1,2,c,2),box(0,0,1.3,1.3,1.3,"skin",4),box(-1.4,.3,.8,1.6,.8,c,3),box(1.4,.6,.8,2,.8,c,3),box(.9,2,.35,5,.4,"dark",3.4),box(.9,1.6,.3,1.6,.4,"metal",3.9)])
def puff(x,z,y): return [ball(x+a,z+b,s,"smoke",y+c) for a,b,c,s in((0,0,0,12),(7,2,1,10),(-6,4,0,11),(2,-7,1,11),(-5,-5,3,10),(4,6,3,10),(9,-4,0,9),(-1,1,6,11))]
def best_cam(N,h):
    p=np.array([h["x"],h["y"],h["z"]]); f=math.radians(h["r"]); c=[]
    for el in(.28,.45,.62):
        for k in range(-8,9):
            for d in(13,17,22): a=f+k*.2; c.append((p+[math.sin(a)*math.cos(el)*d,math.sin(el)*d+2,math.cos(a)*math.cos(el)*d],abs(k)*.06+abs(d-17)*.02+abs(el-.45)*.6))
    C=np.array([q for q,_ in c]); sc=np.array([w for _,w in c])*-1
    for dx,dy,w in((0,4.6,1.2),(0,3,1),(-1.2,3,.5),(1.2,3,.5),(0,1.2,.6)): sc+=w*N.clear(C,np.repeat((p+[dx,dy,0])[None],len(C),0),.15)
    free=N.clear(C,C+[0,.5,0],1.2); sc-=(~free)*3; return tuple(C[sc.argmax()]),sc.max()
def make(i,out):
    m=MAPS[i](); N,r=check(m); print(m.name,r["err"],r["times"],r["parts"]); sky,hor=SKY[i]; kw=dict(sky=sky,hor=hor)
    P=shown(m.P); W=1900
    ppl=man(*[m.blue[k] for k in(0,1,2)],90)+man(m.red[0],m.red[1],m.red[2],-90,"red"); full=mesh(P+ppl,pal); eye,to,fov=m.hero
    d=np.subtract(eye,to).astype(float); d/=np.linalg.norm(d); pts=[(q["x"]+a*rad(q)*.7,q["y"]+q["h"],q["z"]+b*rad(q)*.7) for q in P if not q.get("deco") and q["y"]+q["h"]>-6 and q["h"]<200 and rad(q)<200 for a in(-1,1) for b in(-1,1)]; pts=np.array(pts); best=None
    for D in range(200,900,12): # move the camera back until the whole map fits
        for sy in(0,-20,-40):
            for sx in(-40,0,40):
                t0=np.add(to,(sx,sy,0)); e0=t0+d*D; V=look(e0,t0); c=(pts-e0)@V.T; fl=950/math.tan(math.radians(fov/2)); u,v=c[:,0]*fl/c[:,2],c[:,1]*fl/c[:,2]
                if c[:,2].min()>1 and abs(u).max()<930 and v.max()<400 and v.min()>-462: best=(tuple(e0),tuple(t0)); break
            if best: break
        if best: break
    eye,to=best or (eye,to)
    smk=[q for x,z,y in m.smokes[:2] for q in puff(x,z,y)]
    hero,pr,dep=shot(mesh(P+ppl+smk,pal),eye,to,fov,W,960,R=360,**kw)
    bg="#141a26"; H=4 if 0 else 0; fig=plt.figure(figsize=(19,29.2),facecolor=bg); FH=2920
    def axs(x,y,w,h): a=fig.add_axes([x/1900,1-(y+h)/FH,w/1900,h/FH]); a.axis("off"); return a
    a=axs(0,0,1900,960); a.imshow(hero); a.text(40,62,f"{i+1}  {m.name}",color="white",fontsize=40,weight="bold",va="center",path_effects=[pe.withStroke(linewidth=6,foreground="#141a26")]); a.text(42,116,m.like,color="white",fontsize=18,va="center",path_effects=[pe.withStroke(linewidth=4,foreground="#141a26")])
    for n,x,z in m.areas:
        y=max([h for v in(N.near(x,z,q,7) for q in(-14,-8,0,6,7,12,18,36)) if v for h in[v[2]]] or [0]); p=pr(x,y+17,z)
        if p and 60<p[0]<1840 and 150<p[1]<945: a.text(p[0],p[1],n,color="white",fontsize=13.5,weight="bold",ha="center",va="center",path_effects=st)
    a.set_xlim(0,W); a.set_ylim(960,0)
    # plan
    pw=1230; mw=m.size[0]+16; ph=int(pw*(m.size[1]+16)/mw); ph=min(ph,900); Z=4000; T,NN,CC=mesh([q for q in P if not q.get("roof")],pal)
    im,_,_=shot((T,NN,CC),(0,Z,.01),(0,0,0),math.degrees(2*math.atan(mw/2/Z)),pw,ph,fog=0,R=360,**kw); k=pw/mw; f=lambda x,z:(x*k+pw/2,z*k+ph/2)
    top0=985+(900-ph)//2; a=axs(20,top0,pw,ph); a.imshow(im)
    for j,(n,t,p) in enumerate(m.paths):
        q=np.array([f(x,z) for x,y,z in p]); ker=np.ones(9)/9; q=np.stack([np.convolve(np.pad(q[:,c],4,mode="edge"),ker,"valid") for c in(0,1)],1)+(j-1)*2.5
        a.plot(q[:,0],q[:,1],color=RC[j],lw=4,path_effects=[pe.withStroke(linewidth=6.5,foreground="#141a26")],zorder=3)
    for x,z,y in m.smokes: u,v=f(x,z); a.add_patch(Circle((u,v),13*k,fc=(1,1,1,.5),ec="white",lw=2,ls=(0,(3,2)),zorder=4)); a.text(u,v,"S",ha="center",va="center",fontsize=11,weight="bold",color="#33424f",zorder=5)
    for n,x,z in m.areas: u,v=f(x,z); a.text(u,v,n,color="white",fontsize=12.5,weight="bold",ha="center",va="center",path_effects=st,zorder=7)
    for n,h in enumerate(m.hides,1): u,v=f(h["x"],h["z"]); a.add_patch(Circle((u,v),12.5,fc="#1f9d4d",ec="white",lw=1.6,zorder=8)); a.text(u,v,str(n),color="white",fontsize=10,weight="bold",ha="center",va="center",zorder=9)
    for (x,z,_),c,n in((m.blue,"#2d8cff","BLUE"),(m.red,"#ff4545","RED")): u,v=f(x,z); a.add_patch(Circle((u,v),25,fc=c,ec="white",lw=2.4,zorder=8)); a.text(u,v,n,color="white",fontsize=10,weight="bold",ha="center",va="center",zorder=9)
    a.set_xlim(0,pw); a.set_ylim(ph,0)
    b=axs(1275,985,605,900); b.set_xlim(0,605); b.set_ylim(900,0); y=8
    def para(t,s,c,w,lh,bold=False):
        nonlocal y
        for l in textwrap.wrap(t,w): b.text(0,y,l,color=c,fontsize=s,va="top",weight="bold" if bold else None); y+=lh
    para("Three ways to the other side",18,"white",60,40,True)
    for j,(n,t,_) in enumerate(m.paths): b.plot([0,46],[y+13]*2,color=RC[j],lw=6); b.text(60,y,f"{n}: {t:.0f} s to walk",color="#f1f4f9",fontsize=14.5,va="top"); y+=33
    y+=14; para("The plan",18,"white",60,36,True); para(m.text[0],14.5,"#f1f4f9",54,27); y+=12; para("Map event",18,"#ffe9a8",60,36,True); para(m.text[1],14.5,"#ffe9a8",54,27)
    y+=14; para(f"Hiding spots ({len(m.hides)})",18,"white",60,38,True)
    for n,h in enumerate(m.hides,1): b.add_patch(Circle((11,y+10),10.5,fc="#1f9d4d",ec="white",lw=1)); b.text(11,y+10,str(n),color="white",fontsize=8.5,weight="bold",ha="center",va="center"); b.text(32,y,h["note"],color="#dfe6ef",fontsize=12.3,va="top"); y+=23.2
    # close-ups
    fig.text(20/1900,1-1925/FH,"Close-ups: two views, then six of the hiding spots",color="white",fontsize=18,weight="bold",va="center"); w,h=455,455
    for j,(n,e,t,fv) in enumerate(m.views):
        im,_,_=shot(full,e,t,fv,w*2,h,R=360,**kw) if 0 else shot(full,e,t,fv,935,455,R=360,**kw); a=axs(10+j*945,1950,935,455); a.imshow(im); a.text(16,28,n,color="white",fontsize=14,weight="bold",va="center",path_effects=st)
    for j,n in enumerate(m.pick[:6]):
        g=m.hides[n-1]; c,sc=(g["cam"],9) if g["cam"] else best_cam(N,g); M=mesh(P+ppl+man(g["x"],g["z"],g["y"],g["r"]),pal); w=310
        im,_,_=shot(M,c,(g["x"],g["y"]+3.2,g["z"]),58,w,455,R=360,**kw); a=axs(10+j*314.5,2430,w,455); a.imshow(im); a.add_patch(Circle((24,28),15,fc="#1f9d4d",ec="white",lw=1.6)); a.text(24,28,str(n),color="white",fontsize=11,weight="bold",ha="center",va="center")
        a.text(10,440,"\n".join(textwrap.wrap(g["note"],28)),color="white",fontsize=12.5,weight="bold",va="bottom",path_effects=st)
    fig.savefig(out,dpi=100,facecolor=bg); plt.close(fig); return m,r
if __name__=="__main__":
    os.makedirs("out",exist_ok=True)
    for i in([int(a) for a in sys.argv[1:]] or range(5)): make(i,f"out/{i+1} {MAPS[i]().name}.png")
