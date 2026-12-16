"""v36: running-strip steps at the cover ends (belly), from the exact meshes: python3 steps36.py OUT
At each joint the part behind (toward the tail) must not stand proud of the part ahead of it (toward the nose): the dart slides
forward in the cradle. Reported: the skin radius of each part next to the joint along the bottom line (y 0) and at |y| 8 (cradle
contact), step = behind - ahead at the joint (+ = proud = a forward-facing edge)."""
import sys, json, numpy as np, trimesh
OUT = sys.argv[1]
def skin_r(name, x, yc, half=0.25):
    m = trimesh.load(f"{OUT}/{name}.stl", process=False)
    sec = m.section(plane_origin=[x, 0, 0], plane_normal=[1, 0, 0])
    if sec is None: return None
    best = None
    for pl in sec.discrete:                                   # outermost crossing of the line y = yc (z < 0) by the section outline
        pl = np.asarray(pl)
        for p, q in zip(pl[:-1], pl[1:]):
            if (p[1] - yc) * (q[1] - yc) > 0 or p[1] == q[1]: continue
            t = (yc - p[1]) / (q[1] - p[1]); z = p[2] + t * (q[2] - p[2])
            if z < 0: best = z if best is None else min(best, z)
    return None if best is None else float(np.hypot(yc, best))
J = []
for yc in (0.0, 8.0):
    for tag, a, xa, b, xb in (("front: nose -> belly cover", "nose", 19.98, "cover_belly", 20.2),
                              ("tail: belly cover -> tail plate", "cover_belly", 155.83, "tail_plate", 156.02)):
        ra, rb = skin_r(a, xa, yc), skin_r(b, xb, yc)
        prof = {round(x, 2): skin_r(b, x, yc) for x in np.arange(xb, xb + 0.8, 0.1)}
        J.append(dict(joint=tag, y=yc, ahead=a, r_ahead=round(ra, 3), behind=b, r_behind_leading=round(rb, 3), step_mm=round(rb - ra, 3),
                      behind_profile={k: (round(v, 3) if v else None) for k, v in prof.items()}))
json.dump(J, open(f"{OUT}/steps36.json", "w"), indent=1)
for j in J: print("%-32s y %4.1f  r ahead %.3f  r behind %.3f  step %+.3f" % (j["joint"], j["y"], j["r_ahead"], j["r_behind_leading"], j["step_mm"]))
