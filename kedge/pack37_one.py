"""KEDGE v37: the whole PLA test dart on ONE plate for Harry's Bambu X2D (256 x 256 bed, main nozzle; 23 Dec 2026, he asked for one plate):
the body (frame, tail cover, trays, caps, holder, covers, lid), everything that moves (arms, drills, couplers, righting leg) and the tools the
assembly needs (nut gauges, insert wrench, paperclip post, spare needles, tray racks, motor gauge).  The soft parts stay a small plate of their own: TPU.
Same orientations as the real pack.  Room between parts = both brims + 3, at least 7.  The bed's front left corner stays empty (some Bambu
printers cannot print there).   .venv/bin/python pack37_one.py PACK"""
import sys, json, os, trimesh
os.chdir(os.path.dirname(os.path.abspath(__file__)))
from cleanmesh import whole, write_3mf
from platenames37 import path
PK = sys.argv[1] if len(sys.argv) > 1 else "pack_v37"
BRIM = {n: 8 for n in ("frame", "cover_top", "cover_belly", "righting_leg", "drill_leg_L_auger", "drill_leg_R_auger")}       # one width: easy to set
TOOLS = ["nut_gauge_L", "nut_gauge_R", "insert_wrench", "paperclip_former", "line_threader_1", "line_threader_2", "tray_rack_1", "tray_rack_2", "motor_gauge"]
load = lambda n: trimesh.load(f"{PK}/coupon/coupon_{n}.stl" if n in TOOLS else f"{PK}/{n.replace('_spare_1', '_L').replace('_spare_2', '_L') if 'spare' in n else n}.stl", force="mesh")
# [part, x, y] = where its front left corner stands on the bed (0, 0 = the bed's front left corner)
ROWS = json.load(open("round11/one_plate39.json" if "39" in PK else "one_plate37.json"))       # round 11: longer arms, wider drills
BED, EDGE, FREE = 256.0, 6.0, (30.0, 30.0)
MS, box = {}, {}
def plastic(n, m):
    """the plastic test build's own tail cover says TEST (round 11): it has the slot of the real one"""
    if n != "tail_plate" or os.path.basename(os.path.abspath(PK)) != "pack_v39": return m
    from round11 import marks as MK
    import manifold3d as m3, numpy as np
    c = (m.bounds[0] + m.bounds[1]) / 2; z = float(m.bounds[1][2]); q = m3.Manifold(m3.Mesh(np.asarray(m.vertices, np.float32), np.asarray(m.faces, np.uint32)))
    # the same place as on the small plate: as it lies on the bed, its outer face up, the dart's up looks to -x
    s = MK.prism(MK.word("TEST", 6.0, 1.1), z - MK.DEEP, z + 1).rotate([0, 0, 90]).translate([float(m.bounds[0][0]) + 14.75, float(c[1]), 0.0]); o = q - s
    assert abs(q.volume() - o.volume() - MK.word("TEST", 6.0, 1.1).area * MK.DEEP) < 1.0, (q.volume() - o.volume(), "TEST does not lie whole on the cover")
    o = o.to_mesh(); return trimesh.Trimesh(np.asarray(o.vert_properties)[:, :3], np.asarray(o.tri_verts))
for n, x, y in ROWS:
    m = plastic(n, load(n)); m.apply_translation([x - m.bounds[0][0], y - m.bounds[0][1], -m.bounds[0][2]]); MS[n] = m
    b = BRIM.get(n, 0); box[n] = (x - b, y - b, x + m.extents[0] + b, y + m.extents[1] + b)
bad = []
for n, q in box.items():
    if q[0] < EDGE or q[1] < EDGE or q[2] > BED - EDGE or q[3] > BED - EDGE: bad.append((n, "over the edge", [round(v, 1) for v in q]))
    if q[0] < FREE[0] and q[1] < FREE[1]: bad.append((n, "in the front left corner"))
N = list(box)
for i, a in enumerate(N):
    for b in N[i + 1:]:
        A, B = box[a], box[b]; dx = max(A[0] - B[2], B[0] - A[2]); dy = max(A[1] - B[3], B[1] - A[3]); g = max(dx, dy)
        need = 3.0 if BRIM.get(a, 0) + BRIM.get(b, 0) >= 5 else 7.0
        if g < need - 1e-6: bad.append((a, b, "only %.1f apart, brims counted" % g))
assert not bad, "\n".join(map(str, bad))
write_3mf({n: whole(m) for n, m in MS.items()}, path(PK, "T_PLA_test_build"))
vol = sum(m.volume for m in MS.values()) / 1000; al = trimesh.util.concatenate(list(MS.values())); e = al.extents
json.dump(dict(brim_mm=BRIM, parts=sorted(n for n in MS if n not in TOOLS), tools=TOOLS, footprint_mm=[round(float(v), 1) for v in e], grams_PLA=round(vol * 1.24, 1)), open(f"{PK}/plate_one_PLA.json", "w"), indent=1)
print("ONE PLATE", len(MS), "parts, %.0f x %.0f x %.0f mm on a 256 bed, %.0f g" % (*e, vol * 1.24))
