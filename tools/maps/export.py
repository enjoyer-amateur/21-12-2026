import re,os
from maps import MAPS; from pal import *
O="/mnt/user-data/outputs/v3"; os.makedirs(O+"/Data",exist_ok=True)
f=lambda v:("%.2f"%(v+0.0)).rstrip("0").rstrip(".") if abs(v)>.004 else "0"
S=dict(box=1,cyl=2,ramp=3,hcyl=4,ball=5); names=[]
for F in MAPS:
    m=F(); cs=sorted({q["c"] for q in m.P}); L=["-- Made by tools/maps/export.py from tools/maps/maps.py. Don't edit by hand.","-- part: shape (1 box, 2 cylinder, 3 ramp, 4 lying cylinder, 5 ball), x, y, z (centre), width, height, depth, turn, colour,","-- kind (0 solid, 1 leaves, 2 decoration, 3 invisible wall, 4 water)","return {",f'\tName = "{m.name}", Fall = {m.fall},',f"\tSpawn = Vector3.new({m.blue[0]}, {m.blue[2]}, {m.blue[1]}), SpawnRed = Vector3.new({m.red[0]}, {m.red[2]}, {m.red[1]}),"]
    L+=["\tColors = { "+", ".join('"%s"'%pal(c)[1:] for c in cs)+" },","\tKinds = { "+", ".join('"%s"'%c for c in cs)+" },"]
    L.append("\tHides = {"); L+=[f'\t\t{{ {f(h["x"])}, {f(h["y"])}, {f(h["z"])}, {f(h["r"])}, "{h["note"]}" }},' for h in m.hides]; L.append("\t},")
    L.append("\tSmokes = { "+", ".join(f"{{ {f(x)}, {f(y)}, {f(z)} }}" for x,z,y in m.smokes)+" },"); L.append("\tParts = {")
    row=[]
    for q in m.P:
        k=1 if q.get("soft") else 3 if q["c"]=="clear" else 4 if q["c"] in("water","riverw") else 2 if q.get("deco") else 0
        row.append("{"+",".join(map(f,(S[q["s"]],q["x"],q["y"]+q["h"]/2,q["z"],q["w"],q["h"],q["d"],q["r"]%360,cs.index(q["c"])+1,k)))+"}")
    L+=["\t\t"+", ".join(row[i:i+5])+"," for i in range(0,len(row),5)]+["\t},","}"]; n=m.name.replace(" ",""); names.append(n); t="\n".join(L)+"\n"; open(f"{O}/Data/{n}.luau","w").write(t); print(n,len(row),len(t))
old=open("/root/maps/out/MapData.luau").read()
for nm in("Cargo Ship","Frost Valley"):
    i=old.index(f'\t\tName = "{nm}"'); j=old.index("\n\t},\n",i); b=old[i:j]; n=nm.replace(" ",""); names.append(n); open(f"{O}/Data/{n}.luau","w").write("-- Second version of this map (2026-12-22), to be reworked.\nreturn {\n"+re.sub(r"^\t\t","\t",b,flags=re.M).rstrip()+"\n}\n")
open(O+"/MapData.luau","w").write("--!strict\n-- Order of the map buttons\nlocal Data = script.Parent.Data\nlocal maps: { any } = {}\nfor _, name in { "+", ".join(f'"{n}"' for n in names)+" } do\n\ttable.insert(maps, (require :: any)(Data:FindFirstChild(name)))\nend\nreturn maps\n")
