import math
from layouts import MAPS; from geo import parts,loc,sub; from draw import PAL,COM
out=["--!strict","-- Made by tools/maps/export.py. Change tools/maps/layouts.py, not this file.","-- part: shape (1 box, 2 cylinder, 3 ramp), x, y, z (centre), width, height, depth, turn, colour, soft","return {"]
for m in MAPS:
    P=[q for q in parts(m)]
    if m["poly"] and m["name"] in("Old Town","Frost Valley"):
        n=len(m["poly"])
        for i in range(n):
            (a,b),(c,d)=m["poly"][i],m["poly"][(i+1)%n]; P.append(dict(s="box",x=(a+c)/2,z=(b+d)/2,y=0,w=2,d=math.hypot(c-a,d-b)+2,h=20,r=math.degrees(math.atan2(c-a,d-b)),c="wall" if m["name"]=="Old Town" else "rock"))
    cs=sorted({q["c"] for q in P}); hx=lambda c:(PAL[m["name"]].get(c) or COM.get(c,"#cccccc"))
    f=lambda v:("%.2f"%v).rstrip("0").rstrip(".").replace("-0","-0") or "0"
    out.append("\t{"); out.append(f'\t\tName = "{m["name"]}", Fall = {m.get("fall",-60)}, Spawn = Vector3.new({m["spawn"][0]}, {m["spawn"][2]}, {m["spawn"][1]}),')
    out.append("\t\tColors = { "+", ".join(f'"{hx(c)[1:]}"' for c in cs)+" }, Kinds = { "+", ".join(f'"{c}"' for c in cs)+" },")
    for key,t in (("Hides","hide"),("Smokes","smoke")): out.append(f"\t\t{key} = {{ "+", ".join(f'{{ {f(p["x"])}, {f(p["y"])}, {f(p["z"])}, {f(p["r"])} }}' for p in m["pieces"] if p["t"]==t)+" },")
    out.append("\t\tParts = {")
    row=[]
    for q in P: row.append("{"+",".join(map(f,({"box":1,"cyl":2,"ramp":3}[q["s"]],q["x"],q["y"]+q["h"]/2,q["z"],q["w"],q["h"],q["d"],q["r"]%360,cs.index(q["c"])+1,1 if q.get("soft") or q["c"]=="leaf" else 0)))+"}")
    for i in range(0,len(row),6): out.append("\t\t\t"+", ".join(row[i:i+6])+",")
    out+=["\t\t},","\t},"]; print(m["name"],len(P))
out.append("}"); open("out/MapData.luau","w").write("\n".join(out)+"\n")
