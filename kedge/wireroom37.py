"""v37 wire room: at x stations every 4 mm, the free section inside the body (r <= 19.7, |y| <= 11.65, minus every part's section)
against the harness that crosses that station (wires.json routes; bundle = sum of wire sections / 0.35 fill).
  python3 wireroom37.py OUT PACK -> OUT/wireroom.json"""
import json, sys, math
import numpy as np, trimesh
from shapely.geometry import Point, box
from shapely.ops import unary_union
OUT, PK = sys.argv[1], sys.argv[2]
J = json.load(open(f"{OUT}/parts.json")); W = json.load(open(f"{PK}/wires.json"))
OD = {"22 AWG": 1.6, "24 AWG": 1.4, "26 AWG": 1.2, "28 AWG": 1.0}
skip = {"screws", "inserts", "ballast", "xiao_antenna", "antenna"}
names = [p["name"] for p in J["parts"] if not p.get("axis") and not p.get("parent") and p["name"] not in skip]
MS = {n: trimesh.Trimesh(*[np.load(f"{OUT}/{n}.npz")[k] for k in ("v", "f")], process=True) for n in names}
interior = Point(0, 0).buffer(19.7, 256) & box(-11.65, -19.7, 11.65, 19.7)
rows = []
for x in np.arange(40.0, 156.0, 4.0):
    occ = []
    for n, m in MS.items():
        if m.bounds[0][0] > x or m.bounds[1][0] < x: continue
        s = m.section(plane_origin=[x, 0, 0], plane_normal=[1, 0, 0])
        if s is None: continue
        try:
            p2, T = s.to_2D(to_2D=np.array([[0, 1, 0, 0], [0, 0, 1, 0], [1, 0, 0, -x], [0, 0, 0, 1]], float))   # y, z
            occ += [pg.buffer(0) for pg in p2.polygons_full]
        except Exception:
            pass
    free = interior - unary_union(occ) if occ else interior
    pieces = [g for g in getattr(free, "geoms", [free]) if g.area > 0.5]
    need = 0.0; nw = 0
    for wr in W["wires"]:
        xs = [W["points"][k][0] for k in wr["route"]]
        if min(xs) <= x <= max(xs):
            need += math.pi / 4 * OD[wr["g"]] ** 2; nw += 1
    big = max([g.area for g in pieces], default=0.0)
    rows.append(dict(x=float(x), free_mm2=round(free.area, 1), largest_free_mm2=round(big, 1), wires=nw, bundle_mm2=round(need / 0.35, 1),
                     ok=bool(free.area >= need / 0.35)))
bad = [r for r in rows if not r["ok"]]
json.dump(dict(rows=rows, ok=not bad, rule="free section >= sum of wire sections / 0.35"), open(f"{OUT}/wireroom.json", "w"), indent=1)
for r in rows[::3]: print(r)
print("WIRE ROOM", "OK" if not bad else "TIGHT at " + ", ".join("%.0f" % r["x"] for r in bad), "| min free/need", round(min(r["free_mm2"] / max(r["bundle_mm2"], 1) for r in rows), 2))
