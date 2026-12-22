import numpy as np, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle
from layouts import MAPS
from geo import parts, check, HIDE, HC, sub
from draw import *
import sys
IDEA={"Old Town":["Get lost in crooked alleys and 18 open houses.","Climb the potter's roof and cross the plank to the tea house.","Shoot through windows: 28 bullet holes in walls and houses."],
"Cargo Ship":["Two floors: bright deck above, dark hold below.","Tiny hatches in the deck let a bullet dive into the hold.","Run on top of the containers, but everyone can see you there."],
"Rooftop Run":["Fifteen roofs at six heights. Miss a bridge and you fall.","Bridges are the danger spots: smoke them before crossing.","Bullets can fly under the bridges and between the towers."],
"Reactor":["No corners to camp: every ring has several ways round.","Most holes line up towards the middle, great for trick shots.","A raised catwalk looks down on the middle ring."],
"Frost Valley":["Forest and bushes for hiding, hills for overview.","Cave with a hole in its wall, plus cabins to search.","The frozen river in the middle is open: cross it in smoke."]}
def lab(ax,x,y,t,c,s=11,**k): ax.text(x,y,t,color=c,fontsize=s,va="top",**k)
def sheet(m,i,num):
    bg=PAL[m["name"]]["bg"]; ship=m["name"]=="Cargo Ship"
    fig=plt.figure(figsize=(16,17 if not ship else 15.4),facecolor=bg); fig.text(.035,.972,f"{num}  {m['name']}",color="white",fontsize=30,weight="bold",va="top"); fig.text(.035,.937,m["like"],color="#ffe9b0",fontsize=15,va="top")
    a=fig.add_axes([.02,.44,.96,.485]); P=[q for q in parts(m) if not q.get("roof") and q["y"]>-60]
    if m["name"]=="Rooftop Run": P=[dict(q,y=q["y"]+q["h"]-26,h=26) if q["c"]=="tower" else q for q in P]
    if ship: P=[q for q in P]
    img,pr=iso(m,P,S=3000,yaw=30 if not ship else 24,pitch=44 if m["name"]!="Rooftop Run" else 40,aspect=.53,pad=1.03); a.imshow(img); a.axis("off")
    for p in m["pieces"]:
        if p["t"]=="smoke" and p["y"]>-5.5:
            for dx,dz,r in ((0,0,1),(8,3,.8),(-7,4,.85),(2,-6,.8)):
                x,y=pr(p["x"]+dx,p["y"]+6,p["z"]+dz); a.add_patch(Circle((x,y),r*18,fc=(1,1,1,.42),ec="none"))
        if p["t"]=="hide" and p["y"]>-15: x,y=pr(p["x"],p["y"]+11,p["z"]); a.add_patch(Circle((x,y),11,fc="#2fbf5b",ec="#0d3018",lw=1)); a.text(x,y,"H",color="white",fontsize=8,weight="bold",ha="center",va="center")
    x,z,y=m["spawn"]
    for s,c,n in ((1,"#2d8cff","BLUE"),(-1,"#ff4545","RED")):
        u,v=pr(x*s,y+12,z*s); a.add_patch(Circle((u,v),24,fc=c,ec="white",lw=2)); a.text(u,v,n,color="white",fontsize=9,weight="bold",ha="center",va="center")
    a.set_xlim(0,img.shape[1]); a.set_ylim(img.shape[0],0)
    if ship:
        plan(fig.add_axes([.02,.225,.60,.2]),m,lo=-2.5,title="Deck"); plan(fig.add_axes([.02,.02,.60,.2]),m,lo=-20,hi=-2.6,title="Hold (below deck)")
    else: plan(fig.add_axes([.02,.015,.60,.415]),m)
    k=fig.add_axes([.645,.02,.34,.40]); k.axis("off"); k.set_xlim(0,10); k.set_ylim(10,0)
    y=.1; lab(k,0,y,"Why it plays differently","white",14,weight="bold"); y+=.62
    import textwrap
    for t in IDEA[m["name"]]:
        w=textwrap.wrap(t,46); lab(k,.0,y,"•","#ffe9b0",13); lab(k,.4,y,"\n".join(w),"#f1f1f1",12,linespacing=1.3); y+=.44*len(w)+.14
    y+=.2; lab(k,0,y,"Numbers from the test walk","white",14,weight="bold"); y+=.62
    for t in (f"Size {m['size'][0]} x {m['size'][1]} studs",f"Teams meet after about {i['meet']:.0f} s",f"{i['nv']} bullet holes, {i['nh']} hiding spots, {i['ns']} smoke spots",f"A hiding spot is seen from {i['hide']*100:.0f}% of the map, a smoke spot from {i['smoke']*100:.0f}%"):
        w=textwrap.wrap(t,48); lab(k,0,y,"\n".join(w),"#f1f1f1",12,linespacing=1.3); y+=.44*len(w)+.04
    y+=.3
    for c,l,t in (("#2fbf5b","H","hiding spot"),("#c9d2da","S","good place for smoke"),("#ff7a1a","","hole only a bullet fits through"),("#ffd98a","","ramp, arrow points up")):
        k.add_patch(plt.Rectangle((0,y),.62,.36,fc=c,ec="#111")); k.text(.31,y+.19,l,ha="center",va="center",fontsize=9,weight="bold",color="#111"); lab(k,.95,y+.02,t,"#f1f1f1",11.5); y+=.48
    fig.savefig(f"out/Map {num} {m['name']}.png",dpi=100,facecolor=bg); plt.close(fig)
if __name__=="__main__":
    import os; os.makedirs("out",exist_ok=True)
    for n,m in enumerate(MAPS,1): N,i=check(m); print(m["name"],i["err"]); sheet(m,i,n)
