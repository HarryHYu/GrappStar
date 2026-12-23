"""Two small plates for the hand test of drill ends: today's end and three new ones.
    python plates.py SOURCE_FOLDER     SOURCE_FOLDER holds the four right-hand drills and the winding tool of the drill bite team (branch helper/anchor-b,
                                       docs/next_version/drill_bite/stl) and today.stl = kedge/out38/drill_leg_R_auger.stl
Plate 1: the same drills with a big solid knob instead of the hub. Everything the soil sees stays as it is. Plate 2: their files unchanged, with the real hub for the motor."""
import json, math, os, sys
import numpy as np, manifold3d as m3, trimesh
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, "..", "..", "anchor_tests"), os.path.join(HERE, "..", "..", "..", "..", "kedge")]
import pieces as Q
M, CS = m3.Manifold, m3.CrossSection
ENDS = dict(today=("today", "TODAY"), thin=("c_thin_core_right", "THIN"), lips=("d_cutting_lips_right", "LIPS"), wire=("e_wire_hole_right", "WIRE"))
KNOB = (13.0, 21.0, 34.0)                                 # radius, from, to (in the drill's own height: hub from 8.7, point at 106.63)
SOLID_TO = 93.5                                           # the hole for the motor shaft is filled up to here; the wire hole and the end stay untouched
def body(src, f):
    t = trimesh.load(f"{src}/{f}.stl"); t.merge_vertices()
    if t.extents[0] > 60: t.apply_transform(np.array([[0, 0, -1, 0], [0, 1, 0, 0], [1, 0, 0, 0], [0, 0, 0, 1]], float))          # today's file lies along x: a turn, no mirror
    s = M(m3.Mesh(np.asarray(t.vertices, np.float32), np.asarray(t.faces, np.uint32))); assert s.status() == m3.Error.NoError, f; return s
def outside(s, z): return max((CS([p]) for p in s.slice(z).to_polygons() if CS([p]).area() > 0), key=lambda c: c.area())
def with_knob(s, word):
    r, a, b = KNOB; z = np.arange(b - 2, SOLID_TO + .01, .5); rad = []
    for q in z: p = np.vstack(outside(s, q).to_polygons()); rad.append(np.hypot(*p.T).min())
    rad = np.array(rad); rad = np.minimum(rad, np.minimum(np.r_[rad[1:], rad[-1]], np.r_[rad[0], rad[:-1]])) - .35                  # a solid heart inside the skin, never outside it
    heart = Q.revolve([(0, z[0])] + list(zip(rad, z)) + [(0, z[-1])], 64)
    k = CS.circle(r, 96)
    for i in range(8): k = k - CS.circle(3.4, 32).translate(((r + 1.8) * math.cos(i * math.pi / 4), (r + 1.8) * math.sin(i * math.pi / 4)))
    heart = heart + Q.cyl(.5, z[-1] - 1, z[-1] + .4, n=24)                                                                        # closes the very tip of the old hole
    knob = k.offset(-.6, m3.JoinType.Round, 2, 24).extrude(.6).translate((0, 0, a)) + k.extrude(b - a - .6 - 5).translate((0, 0, a + .6)) + M.hull(k.extrude(.01).translate((0, 0, b - 5.01)) + Q.cyl(9.3, b - .01, b))
    o = knob + s.trim_by_plane((0, 0, 1), b - 4) + heart; return Q.mark(o.translate((0, 0, -a)), word, 4.8)
def main(src):
    from cleanmesh import write_3mf
    from concurrent.futures import ThreadPoolExecutor
    P1, P2, o = {}, {}, dict(pieces={})
    for i, (n, (f, w)) in enumerate(ENDS.items()):
        s = body(src, f); h = with_knob(s, w); at = (90 + 50 * (i % 2), 100 + 50 * (i // 2), 0); P1[n + "_knob"] = h.translate(at); b = s.bounding_box(); P2[n + "_hub"] = s.translate((at[0], at[1], -b[2]))
        d = 0.                                             # what the soil sees must be the same
        for z in np.arange(50, b[5] - .4, 1.): d = max(d, abs(outside(s, z).area() - outside(h, z - KNOB[1]).area()))
        o["pieces"][n] = dict(Q.one(h), biggest_change_of_outline_mm2=round(d, 3)); print(n, o["pieces"][n], flush=True); Q.tm(h).export(f"{HERE}/stl/{n}_knob.stl")
        if n == "wire":                                    # a 1 mm wire must still go across: try it at every angle and height
            hz = [(q, g) for q in np.arange(93, 97, .1) for g in range(0, 180, 5) if (M.cylinder(12, .5, .5, 24, True).rotate((90, 0, g)).translate((0, 0, q - KNOB[1])) ^ h).volume() < .01]; o["wire_goes_through_at"] = [[round(float(q), 1), g] for q, g in hz][:5]; print("wire fits at", o["wire_goes_through_at"]); assert hz
    t = body(src, "e_winding_tool_right"); b = t.bounding_box(); t = t.rotate((180, 0, 0)); b = t.bounding_box(); t = t.translate((115, 175, -b[2])); o["pieces"]["winding_tool"] = Q.one(t); print("tool", o["pieces"]["winding_tool"]); P1["winding_tool"] = P2["winding_tool"] = t
    F = dict(knob=f"{HERE}/DRILL_ENDS_1_with_knob_PLA.3mf", hub=f"{HERE}/DRILL_ENDS_2_real_hub_PLA.3mf")
    write_3mf({n: Q.tm(s) for n, s in P1.items()}, F["knob"]); write_3mf({n: Q.tm(s) for n, s in P2.items()}, F["hub"])
    with ThreadPoolExecutor(3) as ex: r = list(ex.map(lambda q: Q.slice_it(q[0], brim=5, fill=q[1]), [(F["knob"], 100), (F["hub"], 100), (F["knob"], 15)]))
    for (k, f), q in zip(F.items(), r): o["slicer_" + k] = q; o["bad_edges_" + k] = Q.bad_edges(f); print(k, q, "bad edges", o["bad_edges_" + k])
    o["slicer_knob_15_percent"] = r[2]; print("knob at 15 %", r[2])
    json.dump(o, open(HERE + "/checks.json", "w"), indent=1)
    sys.path.insert(0, os.path.join(HERE, "..", "..", "faster_print")); from settings_inside import add
    for f in F.values(): add(f, layer=Q.LAYER, brim=5)          # last: every setting inside the files
if __name__ == "__main__": main(sys.argv[1])
