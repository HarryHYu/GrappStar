"""The right part, turned the wrong way: does it go in? MEASURED on kedge/out39, folded. All 23 other turns of 90 degrees, moved up to 0.45 mm (soft nose also).
The three turns with the smallest overlap, mm3.   /tmp/v2/bin/python turned.py > out/turned.txt"""
import swap as S, numpy as np, itertools, manifold3d as m3
from multiprocessing import Pool
J = [("hinge cap", "cap_R", "cap", "R"), ("arm", "drill_leg_R", "arm", "R"), ("round shaft", "coupler_R", "coup", "R"), ("six sided piece", "leg_coupler_R", "lcoup", "R"), ("lower tray", "deck", S.A, ""), ("upper tray", "deck2", S.B_, ""), ("top cover", "cover_top", S.TOP, ""),
     ("belly cover", "cover_belly", S.BEL, ""), ("tail cover", "tail_plate", S.TAIL, ""), ("lid", "hatch", "frame cover_top coupler_L coupler_R", ""), ("leg", "righting_leg", "frame cover_top leg_coupler_L leg_coupler_R cap_L cap_R", ""), ("holder of the leg motor", "leg_carrier", "frame cover_belly", ""),
     ("soft nose", "nose", "frame camera_dummy", ""), ("soft dummy", "camera_dummy", "frame nose", "")]
def job(j):
    nm, p, k, s = j; b = S.part(p); nb = S.near(k, s); c = S.c_(b); q = []; Z = np.array(b.bounding_box()); sz = Z[3:] - Z[:3]
    for a in S.rots():
        if a == (0, 0, 0): continue
        w = b.translate(-c).rotate(a); B = np.array(w.bounding_box()); 
        if np.abs((B[3:] - B[:3]) - sz).max() > 1.5: continue
        v = min(((w.translate(c + np.array(d)) ^ nb).volume(), d) for d in itertools.product((-.4, 0, .4), repeat=3)); q.append((v[0], a, v[1]))
    same = (b ^ nb).volume(); return nm, same, sorted(q, key=lambda x: x[0])[:3]
if __name__ == "__main__":
    print(f"{'':26s} right way | smallest overlaps when turned")
    with Pool(4) as p:
        for nm, s, q in p.imap(job, J): print(f"{nm:26s} {s:8.2f}  | " + ("no other turn has the size" if not q else "   ".join(f"{v:7.2f} {a}" for v, a, d in q)), flush=True)
