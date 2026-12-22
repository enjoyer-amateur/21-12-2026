import sys,cv2,numpy as np
from core import *; from lobby import *; from kit import at,box,ball
from pal import pal
def man(x,z,y,r=0,c="cloth"): return at(x,z,r,y,[box(-.5,0,.9,1,2,"slate"),box(.5,0,.9,1,2,"slate"),box(0,0,2,1,2,c,2),box(0,0,1.2,1.2,1.2,"skin",4),box(-1.5,0,.9,1,2,c,2),box(1.5,0,.9,1,2,c,2)])
X=[q for q in P if q["c"]!="clear"]+terrain_mesh()
for i,(x,z) in enumerate(((3,150),(-4,120),(6,60),(-8,8),(5,-5),(14,4),(-60,3),(-90,-6),(-104,-30),(60,8),(0,-70))): X+=man(x,z,1.3 if abs(x)<25 and abs(z)<25 else .5,i*50)
for x,y,z,r in STANDS["Rifles"]: X+=at(x,z,r,y,[box(0,0,7,.4,.5,"slate",1.2),box(1,0,2,.3,.5,"steel",1.8)])
for x,y,z,r in STANDS["Bullets"]: X+=at(x,z,r,y,[box(0,0,2.4,1.2,1.2,"gold",1.2)])
for x,y,z,r in STANDS["Players"]: X+=man(x,z,y,r+180)
for x,y,z,r in TARGETS: X+=at(x,z,r,y,[box(0,0,2,1,3.4,"target"),box(0,0,1.2,1.2,1.2,"targetw",3.4)])
for x,y,z,r in RINGS: X+=[q for k in range(14) for q in at(x,z,r,y,[dict(box(5*math.sin(k*math.pi/7),0,.8,.8,.9,"aHall",5*math.cos(k*math.pi/7)))])]
M=mesh(X,pal); print("parts",len(P),"terrain",len(T))
V=dict(over=((0,330,420),(0,-10,0),44),spawn=((0,9,184),(0,8,60),72),plaza=((0,14,62),(0,6,-60),75),street=((-52,8,4),(-150,8,-1),78),arm=((-104,8,10),(-104,6,-50),78),range=((56,9,14),(130,8,-8),78),se=((40,24,190),(150,6,100),70),bank=((14,8,110),(-40,7,95),75),daily=((-13,8,88),(40,7,99),75),hall=((0,9,-70),(0,11,-120),78),studio=((-140,8,8),(-185,7,-3),80),climb=((-70,18,170),(-125,14,120),75),tower=((120,22,170),(182,20,112),70),plan=((0,3000,10.01),(0,0,10),9.4))
for n in(sys.argv[1:] or V):
    e,t,f=V[n]; m=M
    if n=="plan": m=mesh([q for q in X if not q.get("roof")],pal)
    im,pr,_=shot(m,e,t,f,1500,1300 if n=="plan" else 850,sky="#8fb6d6",hor="#dfe8ea",fog=0 if n=="plan" else .0006,R=360)
    im=(im[:,:,::-1]*255).astype(np.uint8).copy(); d=np.subtract(t,e); 
    for x,y,z,w,h,r,s in S:
        a=math.radians(r)
        if n=="plan" or (e[0]-x)*math.sin(a)+(e[2]-z)*math.cos(a)>0:
            p=pr(x,y,z)
            if p and p[2]<(1e9 if n in("plan","over") else 190): k=max(.35,min(1.6,w/len(s)*750/math.tan(math.radians(f/2))/p[2]/22)); tw=cv2.getTextSize(s,0,k,2)[0]; cv2.putText(im,s,(int(p[0]-tw[0]/2),int(p[1]+tw[1]/2)),0,k,(30,30,30) if n=="plan" else (240,240,240),2,cv2.LINE_AA)
    cv2.imwrite(f"{n}.jpg",im)
