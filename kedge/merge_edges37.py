"""v37 round 2: merge the edge scan's exposed sharp segments (OUT/edges37_exposed.json, each part in its own frame) into the generator's
chamfer list edges_fix37.json (a union over the runs, so the edges fixed last time stay on it).  python3 merge_edges37.py OUT [only=a,b]"""
import sys, json, os
HERE = os.path.dirname(os.path.abspath(__file__)); FX = os.path.join(HERE, "edges_fix37.json")
OUT = sys.argv[1]; only = sys.argv[2].split(",") if len(sys.argv) > 2 else None
SKIP = ("drill_leg_L_auger", "drill_leg_R_auger", "leg_plug_L", "leg_plug_R")   # the thread crests and points are sharp on purpose; the TPU plugs: chamfers made knives there
new = json.load(open(os.path.join(OUT, "edges37_exposed.json")))["parts"]
fx = json.load(open(FX)) if os.path.exists(FX) else dict(what="kedge_v37.py chamfers 0.6 the CAD edges on these segments (part frame); built by merge_edges37.py", parts={})
for n, segs in new.items():
    if n in SKIP or (only and n not in only):
        continue
    have = {tuple(map(tuple, s)) for s in fx["parts"].get(n, [])}
    add = [s for s in segs if tuple(map(tuple, s)) not in have]
    fx["parts"].setdefault(n, []).extend(add)
    print("%-20s +%d segments (%d in all)" % (n, len(add), len(fx["parts"][n])))
json.dump(fx, open(FX, "w"))
