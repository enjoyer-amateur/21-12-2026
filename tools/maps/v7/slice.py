"""Floor plans: cuts through all models of a room at knee (black), window (red) and head height (blue)"""
import sys; sys.path[:0]=['/root/v7']
from gv import *
import cv2
def cut(S,cx,cz,turn,base,y,R=40):
    a=math.radians(turn); out=[]
    for i in S.inst:
        if abs(i[1]-cx)>90 or abs(i[3]-cz)>90: continue
        b=models().get(i[0]); 
        if b is None or i[0].startswith('Back'): continue
        q=math.radians(i[4]); c,s=math.cos(q),math.sin(q)
        for z in b:
            V=z[1]*np.asarray(i[6] if len(i)>6 else 1.); P=np.stack([V[:,0]*c+V[:,2]*s+i[1]-cx,V[:,1]+i[2]-base,-V[:,0]*s+V[:,2]*c+i[3]-cz],1); T=P[next(q_ for q_ in z[1:] if getattr(q_,'dtype',None) is not None and q_.dtype.kind in 'iu')]; 
            m=(T[:,:,1].min(1)<y)&(T[:,:,1].max(1)>y); T=T[m]
            for t in T:
                p=[]
                for k in range(3):
                    A,B=t[k],t[(k+1)%3]
                    if (A[1]-y)*(B[1]-y)<0: f=(y-A[1])/(B[1]-A[1]); p.append(A+(B-A)*f)
                if len(p)==2:
                    r=[(v[0]*math.cos(a)-v[2]*math.sin(a),v[0]*math.sin(a)+v[2]*math.cos(a)) for v in p]
                    if max(abs(r[0][0]),abs(r[0][1]))<R: out.append(r)
    return out
def plan(S,name,cx,cz,turn,base,hw,hd,k=11):
    W,Hh=int(2*hw*k),int(2*hd*k); im=np.full((Hh,W,3),255,np.uint8); X=lambda v:int((v+hw)*k); Z=lambda v:int((v+hd)*k)
    for v in range(-60,61,2):
        c=(200,200,200) if v%10 else (120,170,120)
        if abs(v)<hw: cv2.line(im,(X(v),0),(X(v),Hh),c,1)
        if abs(v)<hd: cv2.line(im,(0,Z(v)),(W,Z(v)),c,1)
    for y,c in((9.2,(255,160,60)),(5.5,(60,60,255)),(1.5,(0,0,0))):
        for r in cut(S,cx,cz,turn,base,y): cv2.line(im,(X(r[0][0]),Z(r[0][1])),(X(r[1][0]),Z(r[1][1])),c,2 if y<2 else 1,cv2.LINE_AA)
    for v in range(-60,61,10):
        if abs(v)<hw: cv2.putText(im,str(v),(X(v)+2,12),0,.42,(0,120,0),1,cv2.LINE_AA)
        if abs(v)<hd: cv2.putText(im,str(v),(2,Z(v)-2),0,.42,(0,120,0),1,cv2.LINE_AA)
    cv2.putText(im,name,(6,Hh-8),0,.55,(160,0,160),2,cv2.LINE_AA); return im
def many(L,path,cols=4,**k):
    SC={}; I=[]
    for m,n,x,z,t,b,hw,hd in L: SC.setdefault(m,Scene(m)); I.append(plan(SC[m],m[:5]+' '+n,x,z,t,b,hw,hd,**k))
    rows=[]
    for i in range(0,len(I),cols):
        r=I[i:i+cols]; h=max(q.shape[0] for q in r); rows.append(np.hstack([np.pad(q,((0,h-q.shape[0]),(0,8),(0,0)),constant_values=120) for q in r]))
    w=max(r.shape[1] for r in rows); cv2.imwrite(path,np.vstack([np.pad(r,((0,8),(0,w-r.shape[1]),(0,0)),constant_values=120) for r in rows]))
if __name__=='__main__':
    many([('HydroDam','IntakeHouse',0,-62,0,36,16,13),('HydroDam','Lodge',-208,38,0,36,22,17),('HydroDam','Workshop',214,-38,0,36,20,17),('HydroDam','SiteCabin',186,26,90,36,15,9),
     ('HydroDam','GaugeHut',68,111.5,0,0,15,9),('HydroDam','PowerHouse',-66,52,0,0,40,23),('Airport','Hall20',-22,150,0,0,14,12),('Airport','FireStation',-224,130,0,0,26,20),
     ('RocketBase','Hall24',-120,-148,0,0,16,13),('RocketBase','CrewHouse',214,84,0,0,28,24),('RailYard','Hall36',232,-60,0,0,22,21),('RailYard','Workshop',-226,130,0,.3,20,18)],'/root/v7/s1.png')
    many([('RailYard','SignalUp',196,-100,0,17.4,18,17),('RailYard','SignalDown',196,-100,0,0,18,17),('OilRig','Shaker',-38,-52,0,6,16,14),('OilRig','PumpHouse',76,36,0,0,18,16),('OilRig','Quarters',-72,74,0,0,25,21),
     ('CargoShip','Hall26',-178,0,0,13,18,24),('CargoShip','Bridge',-178,0,0,25,18,22),('CargoShip','Hall20',173,24,0,6,14,15),('CargoShip','Hall40',-174,0,0,0,24,36),('RailYard','TicketHall',70,-143,0,.3,38,17)],'/root/v7/s2.png',5)
