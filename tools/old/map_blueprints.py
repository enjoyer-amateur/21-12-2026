"""Map layouts for the sniper bullet game. Units: studs. x = west-east, z = north-south.
Every map is symmetric (rotated 180 degrees), so both teams get the same chances.
Run: python map_blueprints.py  -> checks every map, draws the blueprints, writes maps.json"""
import json, collections, sys
import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle
W, D = 240, 160
# block: (x, z, width, depth, height, label)  height >= 8 blocks sight, lower = crouch cover
# tunnel: (x1, z1, x2, z2) = small hole through a block that only a bullet fits in
# floors: only for maps with drops; everything else is empty air
MAPS = {
 "Sandstone Market": dict(theme="Sunny desert bazaar, three clear lanes", sites=(0,-54),
  center=[(0,0,46,28,18,"Hall")],
  half=[(-84,0,6,44,12,"Gate"),(-60,-42,36,30,18,"House"),(-58,40,30,34,18,"Bakery"),(-33,-30,8,10,4,""),
        (-34,20,6,14,4,""),(-14,-66,18,6,4,"Stall"),(-94,-56,8,8,4,""),(-20,40,8,14,10,"Well")],
  tunnels=[(-26,0,26,0)], half_tunnels=[(-81,-42,-39,-42)]),
 "Toy Harbor": dict(theme="Container maze by the water, tight corners", sites=(8,-56),
  center=[(0,0,18,18,34,"Crane")],
  half=[(-84,0,8,48,10,"Stack"),(-56,-18,8,34,10,""),(-56,36,28,8,10,""),(-28,-50,30,8,10,""),(-28,4,8,32,10,""),
        (-66,-60,26,8,10,""),(-90,56,8,26,10,""),(-34,64,26,8,10,""),(-6,38,8,24,10,""),(-42,-34,6,6,4,""),(-68,14,6,6,4,"")],
  tunnels=[], half_tunnels=[(-34,4,-22,4),(-62,-18,-50,-18)]),
 "Rooftop Run": dict(theme="City rooftops joined by bridges, falling is death", sites=(0,-58),
  floors_center=[(0,0,56,46)],
  floors=[(-92,0,50,64),(0,-58,64,40),(-62,-58,34,40),(-62,58,34,40),(-48,-12,42,10),(-48,12,42,10),(-72,-35,12,12),(-72,35,12,12),(-39,-58,16,12),(-39,58,16,12),(0,-31,14,20)],
  center=[(0,0,26,20,14,"Tank")],
  half=[(-76,0,6,34,12,"Billboard"),(-62,-58,14,14,12,"Stairs"),(-62,58,12,16,12,"Vents"),(-10,-60,8,18,10,"Sign"),(16,-50,10,5,4,""),(-22,14,6,8,4,""),(-104,-22,8,6,4,"")],
  tunnels=[(0,-12,0,12)], half_tunnels=[(-71,-58,-53,-58)]),
 "Pipeworks": dict(theme="Indoor factory, thick walls full of bullet pipes", sites=(2,-54),
  center=[(0,0,40,34,20,"Boiler")],
  half=[(-80,0,8,56,16,""),(-48,-46,8,54,16,""),(-48,42,8,44,16,""),(-14,-42,34,6,16,""),(-22,56,8,34,16,""),
        (-64,-6,8,8,4,""),(-32,-8,6,12,4,""),(-28,-64,10,6,4,""),(-98,-54,14,10,8,"Generator")],
  tunnels=[(-23,0,23,0)], half_tunnels=[(-55,-46,-41,-46),(-55,42,-41,42),(-14,-48,-14,-36),(-29,56,-15,56)]),
 "Frost Station": dict(theme="Open snow, long sightlines, best for pure snipers", sites=(0,-58),
  center=[(0,0,16,60,16,"Ice ridge")],
  half=[(-86,0,8,46,12,"Snow wall"),(-58,-40,30,22,14,"Lab"),(-54,40,22,26,14,"Hangar"),(-36,0,8,22,10,"Rock"),
        (-26,-64,14,8,4,""),(-22,58,10,10,10,"Rock"),(-100,60,10,10,10,"Rock"),(-30,-24,6,6,4,""),(-66,8,8,6,4,"")],
  tunnels=[(-11,0,11,0)], half_tunnels=[(-58,-54,-58,-26)]),
}
SPAWN = (-106, 0, 18, 30)
rot = lambda b: (-b[0], -b[1], *b[2:])
rot4 = lambda t: tuple(-v for v in t)
def build(m):
    blocks = m["center"] + m["half"] + [rot(b) for b in m["half"]]
    tun = m["tunnels"] + m["half_tunnels"] + [rot4(t) for t in m["half_tunnels"]]
    fl = m.get("floors"); fl = m["floors_center"] + fl + [rot(f) for f in fl] if fl else [(0,0,W,D)]
    return blocks, tun, fl
def inside(px, pz, r, g=0): return (abs(px-r[0]) < r[2]/2+g) & (abs(pz-r[1]) < r[3]/2+g)
def check(name, m):
    B, T, F = build(m); err = []
    for i, a in enumerate(B):
        if abs(a[0])+a[2]/2 > W/2 or abs(a[1])+a[3]/2 > D/2: err.append(f"out of bounds {a}")
        for b in B[i+1:]:
            if abs(a[0]-b[0]) < (a[2]+b[2])/2 and abs(a[1]-b[1]) < (a[3]+b[3])/2: err.append(f"overlap {a} {b}")
        for s in (SPAWN, rot(SPAWN)):
            if abs(a[0]-s[0]) < (a[2]+s[2])/2 and abs(a[1]-s[1]) < (a[3]+s[3])/2: err.append(f"in spawn {a}")
    X, Z = np.meshgrid(np.arange(-W/2+1, W/2, 2), np.arange(-D/2+1, D/2, 2))
    ok = np.zeros(X.shape, bool)
    for f in F: ok |= inside(X, Z, f, -0.5)
    raw = ok.copy()
    for b in B: ok &= ~inside(X, Z, b, 1.5); raw &= ~inside(X, Z, b)
    cell = lambda x, z: (int((z+D/2)//2), int((x+W/2)//2))
    s, g = cell(-106, 0), cell(106, 0)
    dist = {s: 0.0}; import heapq; q = [(0.0, s)]
    while q:
        d, (r, c) = heapq.heappop(q)
        if d > dist[(r, c)]: continue
        for dr in (-1,0,1):
            for dc in (-1,0,1):
                n = (r+dr, c+dc)
                if n == (r, c) or not (0 <= n[0] < ok.shape[0] and 0 <= n[1] < ok.shape[1]) or not ok[n]: continue
                if dr and dc and not (ok[r+dr, c] and ok[r, c+dc]): continue
                nd = d + 2*(dr*dr+dc*dc)**.5
                if nd < dist.get(n, 1e9): dist[n] = nd; heapq.heappush(q, (nd, n))
    if g not in dist: err.append("teams cannot reach each other")
    site = m["sites"]
    for sx, sz in (site, (-site[0], -site[1])):
        if cell(sx, sz) not in dist: err.append(f"zone unreachable {sx,sz}")
    unreach = int(ok.sum()) - len(dist)
    tall = [b for b in B if b[4] >= 8]
    def clear(p, q):
        t = np.linspace(0, 1, int(np.hypot(*np.subtract(p, q)))+2); x = p[0]+(q[0]-p[0])*t; z = p[1]+(q[1]-p[1])*t
        return not any(inside(x, z, b).any() for b in tall)
    sp = [(-106+dx, dz) for dx in (-8,0,8) for dz in range(-14,15,4)]
    seen = sum(clear(p, (-q[0], -q[1])) for p in sp for q in sp)
    if seen: err.append(f"spawns see each other ({seen} lines)")
    rng = np.random.default_rng(1); cells = np.argwhere(ok); best = 0
    for a, b in zip(cells[rng.integers(len(cells), size=12000)], cells[rng.integers(len(cells), size=12000)]):
        p = (a[1]*2-W/2+1, a[0]*2-D/2+1); q2 = (b[1]*2-W/2+1, b[0]*2-D/2+1); L = np.hypot(p[0]-q2[0], p[1]-q2[1])
        if L > best and clear(p, q2): best = L
    return err, dist.get(g, 0), best, unreach, len(T)
BG, INK, GRID = "#12386b", "#eaf4ff", "#2a5590"
def draw(ax, name, m, info):
    B, T, F = build(m); ax.set_facecolor("#0b2548" if "floors" in m else BG)
    if "floors" in m:
        for f in F: ax.add_patch(Rectangle((f[0]-f[2]/2, f[1]-f[3]/2), f[2], f[3], fc=BG, ec="#5f8fc9", lw=.8))
    for g in range(-120, 121, 20): ax.axvline(g, color=GRID, lw=.4, zorder=1)
    for g in range(-80, 81, 20): ax.axhline(g, color=GRID, lw=.4, zorder=1)
    for b in B:
        t = b[4] >= 8
        ax.add_patch(Rectangle((b[0]-b[2]/2, b[1]-b[3]/2), b[2], b[3], fc="#b9d4f2" if t else "#4f7fb8", ec=INK, lw=1.3, zorder=3))
        if b[5]: ax.text(b[0], b[1] + (5 if any(min(q[1],q[3])<=b[1]<=max(q[1],q[3]) and min(q[0],q[2])<=b[0]<=max(q[0],q[2]) for q in T) and b[3]>=20 else 0), b[5], ha="center", va="center", fontsize=8, color="#0b2548" if t else INK, zorder=6, rotation=90 if b[3] > b[2]*2 else 0)
    for t in T: ax.plot([t[0],t[2]], [t[1],t[3]], color="#ff8a1f", lw=2.6, ls=(0,(2,1)), zorder=5)
    for s, c, n in ((SPAWN, "#3fa9ff", "BLUE"), (rot(SPAWN), "#ff5a5a", "RED")):
        ax.add_patch(Rectangle((s[0]-s[2]/2, s[1]-s[3]/2), s[2], s[3], fc=c, ec="white", lw=1.3, zorder=4)); ax.text(s[0], s[1], n, ha="center", va="center", color="#0b1c33", fontsize=8.5, weight="bold", zorder=6, rotation=90)
    for (x, z), n in ((m["sites"], "A"), ((-m["sites"][0], -m["sites"][1]), "B")):
        ax.add_patch(Circle((x, z), 9, fc="#ffd23f33", ec="#ffd23f", lw=1.6, zorder=3.5)); ax.text(x, z, n, ha="center", va="center", color="#ffd23f", fontsize=13, weight="bold", zorder=6)
    ax.set_xlim(-W/2, W/2); ax.set_ylim(D/2, -D/2); ax.set_aspect("equal"); ax.set_xticks([]); ax.set_yticks([])
    for s in ax.spines.values(): s.set_color(INK); s.set_linewidth(1.8)
    ax.set_title(name, loc="left", color="white", fontsize=15, weight="bold", pad=24)
    ax.text(0, 1.025, m["theme"], transform=ax.transAxes, color="#b9d4f2", fontsize=9.5)
    ax.text(0, -.035, f"Meet the enemy after about {info[1]/2/16:.0f} s of walking   |   longest view {info[2]:.0f} studs   |   {info[4]} bullet tunnels", transform=ax.transAxes, color="#b9d4f2", fontsize=9, va="top")
if __name__ == "__main__":
    res = {n: check(n, m) for n, m in MAPS.items()}
    for n, r in res.items(): print(n, "OK" if not r[0] else r[0], f"route {r[1]:.0f} view {r[2]:.0f} cut-off cells {r[3]} tunnels {r[4]}")
    fig, axs = plt.subplots(3, 2, figsize=(17, 19.5), facecolor="#0b2548")
    for ax, (n, m) in zip(axs.flat, MAPS.items()): draw(ax, n, m, res[n])
    k = axs.flat[5]; k.axis("off"); k.set_xlim(0, 10); k.set_ylim(10, 0)
    k.text(0, .8, "How to read this", color="white", fontsize=15, weight="bold")
    for i, (c, t) in enumerate((("#b9d4f2","Tall block: hides you, bullets fly over or around"),("#4f7fb8","Low cover: crouch behind it"),("#ff8a1f","Bullet tunnel: only a flying bullet fits through"),("#ffd23f","A / B: zones for Defuse mode later"),("#0b2548","Dark area (Rooftop Run): a drop, falling kills you"))):
        k.add_patch(Rectangle((0, 1.6+i*1.1), .7, .6, fc=c, ec=INK)); k.text(1.1, 1.92+i*1.1, t, color=INK, fontsize=12, va="center")
    k.text(0, 7.8, "Each map is 240 x 160 studs. One grid square = 20 studs.\nBoth halves are identical, so teams are equal.", color="#b9d4f2", fontsize=11.5, va="top")
    fig.tight_layout(h_pad=3, w_pad=3); fig.savefig("Map Blueprints.png", dpi=95, facecolor=fig.get_facecolor())
    json.dump({n: dict(theme=m["theme"], blocks=[dict(zip(("x","z","w","d","h","name"), b)) for b in build(m)[0]], tunnels=build(m)[1], floors=build(m)[2], zoneA=m["sites"], spawnBlue=SPAWN, spawnRed=rot(SPAWN)) for n, m in MAPS.items()}, open("maps.json", "w"), indent=1)
    sys.exit(any(r[0] for r in res.values()))
