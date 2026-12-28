"""All rooms (halls, cabins, houses you can enter) and the furniture in them"""
from gv import *
WALL=re.compile(r'^(Hall\d|SoftFvCabin|SoftHy(Lodge|Workshop|IntakeHouse|PowerHouse|GaugeHut|SiteCabin|Lookout)|SoftRi(Quarters|PumpHouse|Shaker)|Soft(Terminal|Hangar|FireStation|AssemblyHall|CrewHouse|BlastBunker|TicketHall|Workshop|EngineShed|SignalBox|Underpass|TowerHouse|MailDock)|SoftFvChapel|SoftCsBridge)')
if __name__=='__main__':
    for k in KEYS:
        S=Scene(k,only='^$'); 
        for i in S.inst:
            if WALL.match(i[0]):
                b=models().get(i[0]); lo=np.min([v[1].min(0) for v in b],0); hi=np.max([v[1].max(0) for v in b],0); a=math.radians(i[4]); ins=[]
                for j in S.inst:
                    if j is i or WALL.match(j[0]): continue
                    dx,dz=j[1]-i[1],j[3]-i[3]; u,v=dx*math.cos(a)-dz*math.sin(a),dx*math.sin(a)+dz*math.cos(a)
                    if lo[0]+1<u<hi[0]-1 and lo[2]+1<v<hi[2]-1 and i[2]-1<j[2]<i[2]+hi[1]-1: ins.append((j[0],round(u,1),round(j[2]-i[2],1),round(v,1),round(j[4]-i[4])%360))
                print(k,i[0],i[1:5],'size',np.round(hi-lo,0),ins)
