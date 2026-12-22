import sys
from lobby import *; from pal import pal
f=lambda v:("%.2f"%(v+0.0)).rstrip("0").rstrip(".") if abs(v)>.004 else "0"
K=dict(box=1,cyl=2,ramp=3,hcyl=4,ball=5); cs=sorted({q["c"] for q in P})
j=lambda rows,n=5:["\t\t"+", ".join(rows[i:i+n])+"," for i in range(0,len(rows),n)]
q3=lambda v:"{ "+", ".join('"%s"'%a if isinstance(a,str) else f(a) for a in v)+" }"
L=["-- Made by tools/lobby/export_lobby.py from tools/lobby/lobby.py. Don't edit by hand.","-- Parts: shape (1 box, 2 cylinder, 3 ramp, 4 lying cylinder, 5 ball), x, y, z (centre), width, height, depth, turn, colour, kind (0 solid, 1 leaves, 2 decoration, 3 invisible wall)","return {","\tColors = { "+", ".join('"%s"'%pal(c)[1:] for c in cs)+" },","\tKinds = { "+", ".join('"%s"'%c for c in cs)+" },","\tParts = {"]
L+=j(["{"+",".join(map(f,(K[q["s"]],q["x"],q["y"]+q["h"]/2,q["z"],q["w"],q["h"],q["d"],q["r"]%360,cs.index(q["c"])+1,1 if q.get("soft") else 3 if q["c"]=="clear" else 2 if q.get("deco") else 0)))+"}" for q in P])+["\t},"]
L+=["\t-- kind, x, y, z, then size, material","\tTerrain = {"]+j([q3(t) for t in T],3)+["\t},","\t-- x, y, z, width, height, turn, text","\tSigns = {"]+j([q3(s) for s in S],2)+["\t},","\tStands = {"]
for k,v in STANDS.items(): L+=[f"\t\t{k} = {{ "+", ".join(q3(a) for a in v)+" },"]
L+=["\t},","\t-- x, y, z, thing, action, window, tab","\tSpots = {"]+j([q3(s) for s in SPOTS],2)+["\t},","\tTargets = { "+", ".join(q3(t) for t in TARGETS)+" },","\tRings = { "+", ".join(q3(t) for t in RINGS)+" },","}"]
open(sys.argv[1],"w").write("\n".join(L)+"\n"); print(len(P),sum(map(len,L)))
