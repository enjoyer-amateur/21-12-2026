import sys; sys.path.insert(0,'/root/nat'); from things import *; import re,time
sys.path.insert(0,'/root/mp'); import kit as K
def cab(n): m=re.match(r'Cabin(\d+)x(\d+)x(\d+)(\w+)',n); w,d,h=map(int,m.groups()[:3]); s=m[4]; P=K.hall(0,0,w,d,h,0,0,s,'wood','roof',10,1.4); return cabin(w,d,h,s,P,w)
MAKE={'HouseCottage':cottage,'HouseVilla':villa,'HouseRow':rowhouses,'HouseFlats':flats,'HouseChurch':church,'HouseWorks':works,'HillW':hillw,'HillE':hille,'HillR':hillr,'SnowFir':fir,'SnowBush':snowbush,'SnowBank':snowbank,'Cactus':cactus,'PvFir':lambda:fir(4,False),'PvBroad':pvbroad,'DryBush':drybush}
for th in('grey','sand','snow'): MAKE[f'Rock0{th}']=lambda th=th:boulders(R0,th); MAKE[f'Rock1{th}']=lambda th=th:boulders(R1,th); MAKE[f'Pebbles{th}']=lambda th=th:pebbles(th)
for n in('Cabin34x26x11DWDW','Cabin30x24x11WDWD','Cabin36x26x12DBDW','Cabin30x24x11WDBD','Cabin28x24x11DWDB','Cabin28x24x11DBDW'): MAKE[n]=lambda n=n:cab(n)
CL=((80,80,38),(76,96,38),(48,48,20),(48,52,20),(80,144,40),(76,128,40),(48,72,22),(48,76,22))
for w,d,h in CL: MAKE[f'Cliff{w}x{d}']=lambda w=w,d=d,h=h:cliffbox(w,d,h,'grey',2.0 if w>60 else 1.6)
for d in(64,52,40): MAKE[f'Bank{d}']=lambda d=d:bankwall(d,8)
if __name__=='__main__':
    want=sys.argv[1:] or list(MAKE); f='/root/nat/things.pkl'
    try: O=pickle.load(open(f,'rb'))
    except Exception: O={}
    for n in want:
        t=time.time(); p=MAKE[n](); fl=not n.startswith(('Cliff','Bank')); O[n]=finish(p,ao=.34 if n.startswith('House') else .42 if n.startswith('Cabin') else .62,far=5.0 if not n.startswith('Peb') else 1.2,floor=fl); print(n,{k:len(v[2]) for k,v in O[n].items()},round(time.time()-t,1),flush=True)
    pickle.dump(O,open(f,'wb'))
