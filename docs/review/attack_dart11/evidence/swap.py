"""Parts that look alike: does the wrong one go in? MEASURED on kedge/out39 (round 11) and kedge/out37 (the plastic dart that is printed).
The wrong part is laid where the right one belongs, turned in every way of 90 degrees and moved up to 0.45 mm; what is left is the smallest overlap with its neighbours in mm3.
Soft or rough plastic hides about 1 to 3 mm3 (a guess). About 0 = it goes in and nothing stops it.   /tmp/v2/bin/python swap.py > out/swap.txt"""
import numpy as np, json, trimesh, manifold3d as m3, itertools, os, sys
from multiprocessing import Pool
R = os.path.abspath(os.path.dirname(os.path.abspath(__file__)) + "/../../../..") + "/kedge/"
mf = lambda t: m3.Manifold(m3.Mesh(np.asarray(t.vertices, np.float32), np.asarray(t.faces, np.uint32)))
PJ = {o: {p['name']: p for p in json.load(open(f'{R}{o}/parts.json'))['parts']} for o in ('out37', 'out39')}
def part(n, o="out39"):
    f = f"{R}{o}/{n}.npz"
    if not os.path.exists(f): return None
    z = np.load(f); at = np.zeros(3); q = PJ[o].get(n)                   # folded: every part at its own place on its parent
    while q: at += np.array(q['pos']); q = PJ[o].get(q.get('parent'))
    return mf(trimesh.Trimesh(z["v"] + at, z["f"], process=True))
c_ = lambda m: (np.array(m.bounding_box()[:3]) + np.array(m.bounding_box()[3:])) / 2
ROT = {tuple(np.round(m3.Manifold.cube((1, 2, 3), True).rotate(a).bounding_box(), 3)) + a: a for a in itertools.product((0, 90, 180, 270), repeat=3)}
def rots():
    seen, out = set(), []
    for a in itertools.product((0, 90, 180, 270), repeat=3):
        k = tuple(np.round(m3.Manifold.tetrahedron().scale((1, 2, 3)).rotate(a).to_mesh().vert_properties[:, :3].ravel(), 2))
        if k not in seen: seen.add(k); out.append(a)
    return out
def fit(wrong, place, nb):
    """wrong lies where place belongs; nb = neighbours. Returns (overlap, turn, shift)"""
    best = (1e9, None, None); c = c_(place); size = np.array(place.bounding_box()[3:]) - np.array(place.bounding_box()[:3])
    for a in rots():
        w = wrong.translate(-c_(wrong)).rotate(a); s = np.array(w.bounding_box()[3:]) - np.array(w.bounding_box()[:3])
        if np.abs(s - size).max() > 6: continue
        for al in itertools.product((-1, 0, 1), repeat=3):                    # line up the middle or either side
            d = c + np.array(al) * (size - s) / 2; v = (w.translate(d) ^ nb).volume()
            if v < best[0]: best = (v, a, d - c)
    if best[1] is None: return best
    if np.abs(best[2]).max() > .45:                                          # start again from the very place, so that holes and shafts stay in line
        q = [((wrong.translate(-c_(wrong)).rotate(a).translate(c) ^ nb).volume(), a, np.zeros(3)) for a in rots()]; best = min(q, key=lambda x: x[0])
    w = wrong.translate(-c_(wrong)).rotate(best[1]); d = c + best[2]; st = .6
    while st > .04:
        moved = False
        for k in np.vstack([np.eye(3), -np.eye(3)]) * st:
            v = (w.translate(d + k) ^ nb).volume()
            if v < best[0] - 1e-3 and np.abs(d + k - c).max() < .45: best = (v, best[1], d + k - c); d = d + k; moved = True; break
        if not moved: st /= 2
    return best
NEAR = dict(cap="frame drill_leg_{s} leg_coupler_{s} coupler_{s} cover_top cover_belly righting_leg hatch", arm="frame cap_{s} coupler_{s} cover_top cover_belly drill_leg_{s}_auger drill_leg_{s}_motor", drill="drill_leg_{s} drill_leg_{s}_motor drill_leg_{s}_nut frame",
            lcoup="frame righting_leg cap_{s} leg_shaft", coup="frame drill_leg_{s} cap_{s} deploy_shaft hatch")
def near(k, s="", o="out39", but=()):
    q = [part(n, o) for n in NEAR.get(k, k).format(s=s).split() if n not in but]; return m3.Manifold.batch_boolean([p for p in q if p is not None], m3.OpType.Add)
def job(j):
    nm, w, wo, p, k, s, o = j; a = part(w, wo); b = part(p, o)
    if a is None or b is None: return nm, None, None
    nb = near(k, s, o); return nm, (b ^ nb).volume(), fit(a, b, nb)
T = "out39 out39".split(); N = "out39"; P9 = "out37"
A = "frame deck2 cover_top cell_1 cell_2"; B_ = "frame deck cover_top"; TOP = "frame deck deck2 hatch cover_belly tail_plate righting_leg cap_L cap_R drill_leg_L drill_leg_R"; BEL = "frame cover_top leg_carrier tail_plate cap_L cap_R drill_leg_L drill_leg_R"; TAIL = "frame deck deck2 cover_top cover_belly jst_loop jst_charge tow_line"
J = [("left hinge cap on the right side", "cap_L", N, "cap_R", "cap", "R", N), ("right hinge cap on the left side", "cap_R", N, "cap_L", "cap", "L", N),
     ("left arm on the right side", "drill_leg_L", N, "drill_leg_R", "arm", "R", N), ("LEFT DRILL ON THE RIGHT ARM", "drill_leg_L_auger", N, "drill_leg_R_auger", "drill", "R", N), ("RIGHT DRILL ON THE LEFT ARM", "drill_leg_R_auger", N, "drill_leg_L_auger", "drill", "L", N),
     ("round shaft, wrong side", "coupler_L", N, "coupler_R", "coup", "R", N), ("lower tray where the upper one belongs", "deck", N, "deck2", B_, "", N), ("upper tray where the lower one belongs", "deck2", N, "deck", A, "", N),
     ("belly cover on top", "cover_belly", N, "cover_top", TOP, "", N), ("top cover on the belly", "cover_top", N, "cover_belly", BEL, "", N)]
OLD = [("hinge cap", "cap_R", "cap", "R"), ("arm", "drill_leg_R", "arm", "R"), ("drill", "drill_leg_R_auger", "drill", "R"), ("round shaft", "coupler_R", "coup", "R"), ("six sided piece", "leg_coupler_R", "lcoup", "R"), ("lower tray", "deck", A, ""), ("upper tray", "deck2", B_, ""),
       ("top cover", "cover_top", TOP, ""), ("belly cover", "cover_belly", BEL, ""), ("tail cover", "tail_plate", TAIL, ""), ("lid", "hatch", "frame cover_top coupler_L coupler_R", ""), ("leg", "righting_leg", "frame cover_top leg_coupler_L leg_coupler_R cap_L cap_R", ""), ("holder of the leg motor", "leg_carrier", "frame cover_belly", ""), ("soft nose", "nose", "frame camera_dummy", "")]
J += [(f"OLD {n} in the NEW dart", p, P9, p, k, s, N) for n, p, k, s in OLD] + [(f"NEW {n} in the OLD dart", p, N, p, k, s, P9) for n, p, k, s in OLD]
if __name__ == "__main__":
    print(f"{'':44s} right part | wrong part, smallest overlap mm3, turned, moved")
    with Pool(4) as pool:
        for nm, r, w in pool.imap(job, J): print(f"{nm:44s} {'part missing' if r is None else f'{r:8.2f}  |  ' + ('does not even have the size' if w[1] is None else f'{w[0]:8.2f}   {w[1]}  {np.round(w[2], 2)}')}", flush=True)
    print("\nWhat is different, old (out37) to new (out39): volume mm3, what only the old has, what only the new has")
    for n in "frame cap_L cap_R drill_leg_L drill_leg_R drill_leg_L_auger drill_leg_R_auger coupler_L coupler_R leg_coupler_L deck deck2 cover_top cover_belly tail_plate hatch righting_leg leg_carrier nose cell_pad_1".split():
        a, b = part(n, P9), part(n, N)
        if a is not None and b is not None: print(f"{n:20s} {a.volume():9.1f} {b.volume():9.1f}   {(a - b).volume():8.2f} {(b - a).volume():8.2f}")
