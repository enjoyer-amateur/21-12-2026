import sys; sys.path.insert(0,'/root/mp')
import natural, math, maps2 as MM, core, props2 as P2, props3
S=P2.sign
SIGNS={'Oil Rig':[S('CREW QUARTERS',-72,10.6,56.3,180,20,2.2,'#ffffff','#1d3d66'),S('PUMP HOUSE',76,9.6,24.4,180,12,1.6,'#2b2e3b','#f2c230'),S('H',178,12.4,0,0,1,1)][:2],
'Hydro Dam':[S('HYDRO ONE',-66,13.6,71.8,0,26,3,'#ffffff','#1d5fbf'),S('DAM 1',0,53.8,11.8,0,9,2.4,'#2b2e3b','#f2c230'),S('DANGER  HIGH VOLTAGE',56,5,94.4,0,12,2,'#2b2e3b','#f2c230'),S('VISITORS',-208,47.4,51.8,0,12,1.8,'#ffffff','#3f6d58')],
'Airport':[S('TERMINAL 2',-48,18.4,-127.6,0,34,2.6,'#2b2e3b','#f2c230'),S('GATE A1',-84,19.6,-102.6,0,8,1.8,'#2b2e3b','#f2c230'),S('HANGAR 4',186,30,-103.8,0,30,4.4,'#ffffff','#1d3d66'),S('FIRE STATION',-203,13.6,130,90,16,2.2,'#ffffff','#b5282d'),S('09',-226,.3,122,270,26,14,'#eef1f4','',True),S('27',226,.3,122,90,26,14,'#eef1f4','',True)],
'Rocket Base':[S('ASSEMBLY HALL',-150,45,48.2,180,44,6,'#ffffff','#1d3d66'),S('CONTROL',-206,8.6,-98.6,180,12,1.6,'#ffffff','#b5282d'),S('PAD 39',-63.9,8,14,90,16,4,'#2b2e3b','#f2c230'),S('CREW',214,11.4,68.4,180,10,1.8,'#ffffff','#1d5fbf')],
'Rail Yard':[S('BULLET CENTRAL',70,14.6,-130.4,0,26,2.4,'#ffffff','#1d3d66'),S('PLATFORM 1',26,12.6,-107.6,0,9,1.6,'#ffffff','#1d5fbf'),S('PLATFORM 1',94,12.6,-107.6,0,9,1.6,'#ffffff','#1d5fbf'),S('ENGINE SHED',-203.6,17.4,-34,90,20,2.2,'#ffffff','#b5282d'),S('WAREHOUSE',232,12.4,-42.6,0,18,2,'#ffffff','#3f6d58')],
'Cargo Ship':[S('BULLET STAR',180,-5,52.3,8,34,5,'#ffffff',''),S('BULLET STAR',180,-5,-52.3,172,34,5,'#ffffff',''),S('CREW HOUSE',-153.7,11,0,90,14,1.4,'#ffffff','#1d3d66')],
'Frost Valley':[S('MINE No. 7',69.6,15.7,79,270,9,2,'#4a2f1a',''),S('MINE No. 7',170.4,15.7,79,90,9,2,'#4a2f1a','')]}
def ready(F):
    import props, v6; props.THEME[0]='grey'; m=F(); P2.MAP[0]=m.name; m.P+=SIGNS.get(m.name,[]); m.G=None; E=[e for e in(v6.load('shared'),v6.load(v6.KEY[m.name])) if e]
    for e in E: getattr(e,'edit',lambda m:0)(m)
    for e in E:
        if hasattr(e,'ground'): m.G=e.ground(m)
    if all(getattr(e,'nature',True) for e in E): m.add(natural.more(m))
    for e in E: getattr(e,'late',lambda m:0)(m)
    if m.G is not None:
        for h in m.hides: h['y']=v6.stand(m,h['x'],h['z'],h['y'])
        m.smokes=[(x,z,v6.stand(m,x,z,y)) for x,z,y in m.smokes]; m.blue,m.red=[(p[0],p[1],v6.stand(m,*p)) for p in(m.blue,m.red)]
    Q=P2.finish(m.P); m.X=[q for q in Q if q['s'] in('mod','light','tree','sign','fx','ladder')]; m.P=[q for q in Q if q['s'] not in('mod','light','tree','sign','fx','ladder')]; m.L=[q for q in m.X if q['s']=='ladder']; import clear; clear.run(m); sys.path.insert(1,'/root/v7'); import v7; v7.run(m); return m
if __name__=='__main__':
    for F in MM.MAPS:
        if len(sys.argv)>1 and F.__name__ not in sys.argv[1:]: continue
        m=ready(F); N,r=core.check(m); D=r.get('D') or {}; r['ladders']=(len(m.L),'bad',N.badlad,'unreachable',[(round(l['x']),round(l['z'])) for l in m.L if not any(k in D for k in [N.near(l['x']-math.sin(math.radians(l['r']))*3.4,l['z']-math.cos(math.radians(l['r']))*3.4,l['y']+l['h'],3.6)])]); r.pop('D',None); mis={q['m'] for q in m.X if q['s']=='mod'}-set(P2.REG); print(m.name,r,'hides',len(m.hides),'mods',sum(q['s']=='mod' for q in m.X),'missing',mis)
