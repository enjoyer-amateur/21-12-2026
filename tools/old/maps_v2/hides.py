import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from draw import *
from geo import sub,HIDE,HC
T=[("crate","Hollow crate","Step inside. Open front, gap at the back."),("locker","Locker","Stand inside. Slot in the back wall."),("cart","Market cart","Stand under the cart top."),("hay","Hay tunnel","Stand between the bales, open at one end."),("barrels","Barrel nest","Stand behind four barrels."),
("vent","Roof vent","Metal box with an open mouth."),("tarp","Tarp","Cloth between two crates."),("pipes","Pipe stack","Gap between low and high pipes."),("snow","Snow den","Hollow in a snow pile."),("bush","Bush","Hides you fully, bullets fly through leaves.")]
fig,ax=plt.subplots(2,5,figsize=(20,9.6),facecolor="#1b2233")
for a,(k,n,t) in zip(ax.flat,T):
    m=dict(name="Old Town"); p=dict(x=0,z=0,r=0); P=[sub(p,0,1,19,16,.4,-.4,"floor")]+[sub(p,x,z,w,d,h,y,HC[k],"cyl" if k=="barrels" else "box") for x,z,w,d,h,y in HIDE[k]]
    if k=="bush": P+=[sub(p,x,z,s,s,5,0,"leaf") for x,z,s in ((-3,0,5),(3,1,5),(0,-2.5,5.5))]
    P[0]["rgb"]=rgb("#39445f")
    z=0 if k in("crate","locker","cart","vent","tarp","snow","hay","pipes") else .8
    for x,y,w,h,d,c in ((0,0,1.9,1.6,1,"#2f6fd0"),(0,1.6,1.9,1.8,1,"#2d8cff"),(0,3.4,1.2,1.1,1.2,"#ffcf9f"),(-1.35,1.6,.8,1.8,1,"#ffcf9f"),(1.35,1.6,.8,1.8,1,"#ffcf9f")): q=sub(p,x,z,w,d,h,y); q["rgb"]=rgb(c); P.append(q)
    img,_=iso(m,P,S=900,yaw=208,pitch=24,aspect=.78,bg="#1b2233"); a.imshow(img); a.axis("off"); a.set_title(n,color="white",fontsize=17,weight="bold"); a.text(.5,-.03,t,color="#c9d4ea",fontsize=11.5,ha="center",va="top",transform=a.transAxes)
fig.text(.012,.975,"Hiding objects, first prototypes (blue figure = player)",color="white",fontsize=20,weight="bold",va="top"); fig.text(.012,.93,"Rule: there is always a way in for a bullet, so nobody is safe forever",color="#ffe9b0",fontsize=13,va="top")
fig.tight_layout(rect=(0,.02,1,.9)); fig.savefig("out/Hiding Objects.png",dpi=80,facecolor="#1b2233")
