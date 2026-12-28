"""What stands in the rooms. Positions in the frame of the room (x east, z south, middle = 0). turn 0 = back to the north wall, 90 = west, 180 = south, 270 = east.
Rules: doors and the way between them stay free, only low things under windows, tall things at closed walls, the fireplace at the wall under its chimney."""
import sys, pickle, math, numpy as np
import kit as K, natural, props2 as P2, v6
O,DIM,BOX=pickle.load(open('/root/v7/furn.pkl','rb'))
for n,z in O.items():
    natural.NEW[n]=z; v6.NAMES.add(n); P2.REG[n]=lambda:P2.M().box(0,0,0,1,1,1)
    if n.startswith('In') or n in('Bunk9x6.4x4',): v6.SOLID[n]=[v6.box(*b) for b in(BOX[n] or [(0,0,0,*DIM[n][:1],3,DIM[n][1])])]
HEAR=dict(H12='InHearth12',H11='InHearth11')
# side of the fireplace -> list; every line: model, x, z, turn, scale
CAB=[
 # 34 x 26, doors north and south, fire east
 dict(L=[('InTable',-10.2,.6,90),('InKitchen',-10.95,10.15,180,.93),('InShelf',9.4,-10.7,0),('InChest',13.6,-9.9,0),('SoftInCoats',9.0,11.0,180),('InLogs',13.0,10.4,180,.9),('SoftInRug',7.7,0,90),('InArmchair',6.6,-3.6,72),('InArmchair',6.6,3.6,108)],loft=(-11.6,-9.25,0)),
 # 30 x 24, doors west and east, fire north
 dict(L=[('InKitchen',-9.35,-9.1,0,.83),('InTable',-7.6,6.9,0),('InBed',9.0,8.2,270),('InArmchair',7.0,-7.9,322),('SoftInRug',0,-3.0,0),('InChest',2.6,9.3,180,.9)]),
 # 36 x 26, doors north and south, fire west
 dict(L=[('InTable',11.6,.6,90),('InKitchen',11.35,10.1,180,.98),('InShelf',15.7,-8.2,270),('SoftInCoats',9.3,-10.95,0),('InBed',-11.9,-9.2,90),('InLogs',-12.6,10.4,180),('SoftInRug',-8.8,0,90),('InArmchair',-7.6,3.8,252)]),
 # 30 x 24, doors west and east, fire north, porthole south
 dict(L=[('InKitchen',-9.35,-9.1,0,.83),('InTable',-7.2,6.9,0),('InSofa',8.6,8.5,180),('InShelf',2.4,9.75,180,.8),('InArmchair',7.0,-7.9,322),('SoftInRug',0,-3.0,0)]),
 # 28 x 24, doors north and south, fire east
 dict(L=[('InBed',-10.2,-5.9,0),('InTable',-8.9,6.6,90),('InShelf',9.3,-9.75,0),('InArmchair',9.9,7.6,225),('SoftInRug',4.9,0,90),('SoftInCoats',9.0,-10.0,0) if 0 else None]),
 dict(L=[('InTable',-10.2,.6,90),('InKitchen',-10.95,10.15,180,.93),('InShelf',9.4,-10.7,0),('InChest',13.6,-9.9,0),('SoftInCoats',9.0,11.0,180),('InLogs',13.0,10.4,180,.9),('SoftInRug',7.7,0,90),('InArmchair',6.6,-3.6,72),('InArmchair',6.6,3.6,108)],loft=(-11.6,-9.25,0)),
 dict(L=[('InKitchen',-9.35,-9.1,0,.83),('InTable',-7.6,6.9,0),('InBed',9.0,8.2,270),('InArmchair',7.0,-7.9,322),('SoftInRug',0,-3.0,0),('InChest',2.6,9.3,180,.9)]),
 dict(L=[('InBed',10.2,-5.9,0),('InTable',8.9,6.6,90),('InShelf',-9.3,-9.75,0),('InArmchair',-9.9,7.6,135),('SoftInRug',-4.9,0,90)])]
def cabin(m,A,x,z,w,d,h,r,sd,i):
    c=CAB[i]; s=sd.index('H'); a=1.4+1.72; hx,hz=((0,-d/2+a),(w/2-a,0),(0,d/2-a),(-w/2+a,0))[s]; ht=(0,270,180,90)[s]; fx_,fz_=K.turn(0,.15,ht)
    L=[P2.mod(f'InHearth{h}',hx,hz,ht),P2.fx('fireplace',hx+fx_,.85,hz+fz_),P2.mod('SoftInLamp',0,0,0,h-.9)]
    for q in c['L']:
        if q: L.append(P2.mod(q[0],q[1],q[2],q[3],0,**({'sx':q[4]} if len(q)>4 else {})))
    A(K.at(x,z,r,0,L))
    if 'loft' in c:
        lx,lz,lt=c['loft']; wx,wz=K.turn(lx,lz,r); m.hide('loft',x+wx,z+wz,(r+lt)%360,0,'Under the loft bed in the '+('west' if x<0 else 'east')+' cabin')
ROOMS={
'Oil Rig':[((-72,74,0,0),[('InCot',8.6,10.9,180),('InCot',2.6,10.9,180),('SoftInRug',-12.0,10.0,90),('InLockers',18.3,-10.9,270),('InSofa',-10.4,10.0,270),('InPlant',-18.3,-6.9-1.2,0)]),((76,36,0,0),[('InCooler',10.4,-3.4,270)])],
'Hydro Dam':[((0,-62,0,36),[('InTank',5.6,5.1,180),('InCart',-3.2,6.1,180)]),((-208,38,0,36),[('InSofa',8.6,9.4,180),('InArmchair',14.2,4.4,262),('SoftInRug',8.0,3.6,0),('InShelf',-9.6,-10.3,0),('InPlant',15.1,9.9,0),('InPlant',-15.2,10.0,0),('SoftInBoard',11.4,-11.05,0)]),
 ((214,-38,0,36),[('InLockers',11.2,10.1,180),('InShelfM',-11.3,9.6,180,.95),('InCart',4.4,-9.9,0)]),
 ((-66,52,0,0),[('InPanel',-6.0,-15.7,0),('InPanel',5.8,-15.7,0),('InBench',17.4,-15.3,0),('InShelfM',-17.4,-15.4,0),('InCart',-24.0,15.0,180),('InDesk',-12.0,13.0,180)])],
'Airport':[((-22,150,0,0),[('InDesk',5.7,-1.6,270),('InCart',-7.3,-4.6,90)]),((-224,130,0,0),[('InGear',-19.4,7.0,90),('InHoses',-19.3,-7.4,90),('InTableM',-9.6,3.0,0),('InCart',2.2,11.4,180)])],
'Rocket Base':[((-120,-148,0,0),[('InTank',6.0,-5.1,0),('InDesk',7.6,3.0,270),('InCart',-9.2,4.9,90)]),((214,84,0,0),[('InSofa',18.2,-6.4,270),('SoftInRug',13.4,-6.4,90),('InPlant',18.9,-12.0,0),('InLockers',-12.6,-12.2,0),('InFridge',8.4,11.7,180),('SoftInBoard',11.6,-13.2,0),('InShelf',-19.4,-5.6,90)])],
'Rail Yard':[((232,-60,0,0),[('InBench',14.6,9.6,270),('InLockers',-15.6,-10.8,90),('InPanel',-15.5,10.9,90),('InShelfM',4.6,13.7,180) if 0 else ('InCart',4.0,14.0,180),('InTableM',-2.0,8.6,0),('GoodBoxes',-3.0,-10.4,0)]),((-226,130,0,.3),[('InTableM',-6.4,-7.8,0),('InCart',3.2,-12.2,0)])],
'Cargo Ship':[((-174,0,0,0),[('InLockers',17.2,-20.0,270),('InLockers',17.2,16.6,270),('InFridge',-9.6,-28.4,0),('InSofa',-16.4,14.6,90),('SoftInRug',-11.8,14.6,90),('InShelf',-17.6,-20.6,90)]),((-178,0,0,13),[('InSofa',-9.4,9.0,90),('InTableM',0,2.0,90),('InCooler',-10.4,2.2,90),('InPlant',-10.0,15.4,0)])]}
GONE={'Oil Rig':[('Workbench10x3.2x2.6',-38,-46.2)]}
SHIFT={'Oil Rig':[('NookLoft',-56,80,1.0,6.3)]}
def run(m):
    # the loft beds in the cabins are made of wood
    if m.name=='Frost Valley':
        for q in m.X:
            if q['s']=='mod' and q['m']=='NookLoft': q['m']='NookLoftFv'
    if m.name=='Oil Rig' and not getattr(run,'cut',0): # the old sofa was two plain boxes
        run.cut=1; D=natural.NEW['SoftRiQuarters']
        for z,(V,N,F,C) in list(D.items()):
            c=V[F].mean(1); hi=V[F][:,:,1].max(1); gone=(c[:,0]>-15.2)&(c[:,0]<-8.0)&(c[:,2]>5.4)&(c[:,2]<14.6)&(hi<4.6)&(c[:,1]>.12); 
            if gone.any(): print('quarters',z,int(gone.sum())); D[z]=(V,N,F[~gone],C)
    if m.name=='Cargo Ship':
        for q in m.X:
            if q['s']=='mod' and q['m']=='Workbench9x6.5x2.6': q['m']='Workbench10x3.2x2.6'; q['sx']*=.9
    for n,x,z in GONE.get(m.name,[]):
        k=[q for q in m.X if q['s']=='mod' and q['m']==n and math.hypot(q['x']-x,q['z']-z)<2.5]; assert k,(n,x,z); m.X.remove(k[0]); m.P=[p for p in m.P if not(p.get('hull') and math.hypot(p['x']-k[0]['x'],p['z']-k[0]['z'])<1.6 and p['h']<3.6 and abs(p['y']-k[0]['y'])<3.6 and p['w']<11)]
    for n,x,z,dx,dz in SHIFT.get(m.name,[]):
        for l in(m.X,m.P,m.hides):
            for q in l:
                if math.hypot(q['x']-x,q['z']-z)<(1. if l is not m.P else 3.9) and (l is m.P and (q.get('hull') and q['y']<10 and q['h']<9 and q['w']<6) or l is m.hides or l is m.X and q['s']=='mod' and q['m']==n): q['x']+=dx; q['z']+=dz
    for (x,z,r,y),L in ROOMS.get(m.name,[]):
        for q in L: wx,wz=K.turn(q[1],q[2],r); m.X.append(P2.mod(q[0],x+wx,z+wz,(r+q[3])%360,y,**({'sx':q[4]} if len(q)>4 else {})))
