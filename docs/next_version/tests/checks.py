"""Checks and sums for the weekend parts. parts.py calls main(). Everything that is measured is measured in the finished bodies.
Strength: PLA breaks at about 40 MPa along the layers and 15 across, PPA-CF at 80 and 30. These are the project's careful values
(base/physics/d51.py). The data sheets say more (bending: PLA 76 and 68, PPA-CF 208 and 63), but a real print, a notch and moisture take a lot away."""
import json, math, os, re, subprocess, sys, tempfile
import numpy as np, manifold3d as m3
import parts as Q
from cleanmesh import write_3mf, edges
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, "..", "..", ".."); g = 9.81
MPA = dict(PLA=(40., 15.), PPA_CF=(80., 30.))                               # along the layers, across


def one(s, layer=.2):
    """closed? one body? does a layer hang over by more than 45 degrees? does anything start in the air? thinner than 2.4 mm anywhere?"""
    m = Q.back(s); s = s.simplify(.03); b = np.array(s.bounding_box()); prev, over, air, thin = None, [], 0, 0.
    for k in range(int((b[5] - b[2]) / layer + .5)):
        c = s.slice((k + .5) * layer).simplify(.03)
        if prev is not None:
            o = c - prev.offset(layer * 1.05, m3.JoinType.Round, 2, 12); w = max((2 * d.area() / max(sum(np.linalg.norm(p - np.roll(p, 1, 0), axis=1).sum() for p in d.to_polygons()), 1e-9) for d in o.decompose()), default=0)
            if o.area() > .3 and w > .15: over.append((round((k + .5) * layer, 1), round(o.area(), 1), round(w, 1)))
            air += sum(1 for d in c.decompose() if d.area() > .1 and (d ^ prev).area() < 1e-3)
        if k % 5 == 0:                                                       # what a 2.4 mm wide disc cannot reach, without the rounding in corners
            lost = c - c.offset(-1.17, m3.JoinType.Round, 2, 24).offset(1.28, m3.JoinType.Round, 2, 24); thin = max([thin] + [d.area() for d in lost.decompose()])
        prev = c
    return dict(closed=edges(m.faces) == (0, 0), bodies=len(s.decompose()), size=[round(b[i + 3] - b[i], 1) for i in range(3)], grams_PLA=round(s.volume() * 1.24e-3, 1), on_the_bed_mm2=round(s.slice(.1).area()),
                layers_that_hang_over=len(over), worst_z_mm2_wide=max(over, key=lambda q: q[1], default=None), starts_in_the_air=air, biggest_place_under_2p4_mm2=round(thin, 1))


def fits():
    """no two parts share space; the play between them; every screw: plastic under the head, how far it grips, what is left behind its tip"""
    o = {}
    def pairs(a, tag):
        P = [(n, s) for n, s in a if n != "bolt"]
        for i, (n, s) in enumerate(P):
            for k, t in P[:i]:
                v = (s ^ t).volume(); o[f"{tag}: {k} and {n}"] = dict(shared_mm3=round(v, 2), gap_mm=round(s.min_gap(t, 5), 2))
        for i, (n, s) in enumerate(a):
            if n == "bolt":
                gr = {k: round((s ^ t).volume(), 1) for k, t in P if (s ^ t).volume() > .05}; o[f"{tag}: screw {i}"] = dict(cuts_into_mm3=gr)
    pairs(Q.screw_together(), "big screw")
    for a in Q.ANGLES: pairs(Q.plough_together(a), f"plough {a:.0f}")
    gap, L = Q.PLAY, Q.SCREW_L; w = Q.whole_screw(); o["stand under the point: air"] = round(w.min_gap(Q.stand(w), 3), 2)
    o["handle screw"] = dict(under_head=Q.UNDER, grips=round(L - Q.UNDER - gap, 2), hole=6.0)
    o["cheek screws"] = dict(under_head=Q.EAR - Q.EAR_REC, grips=round(L - Q.EAR + Q.EAR_REC - gap, 2), hole=Q.ARM_HOLE, left_between_both_holes=round(Q.ARM_T - 2 * Q.ARM_HOLE, 2))
    o["lid screws"] = dict(under_head=Q.LID, grips=L - Q.LID, hole=6.2)
    return o


# ---- strength ----------------------------------------------------------------------------------------------------------------------------
def grid(cs, h=.2):
    from matplotlib.path import Path
    P = cs.to_polygons(); lo = np.min([p.min(0) for p in P], 0) - h; hi = np.max([p.max(0) for p in P], 0) + h
    x, y = np.arange(lo[0], hi[0], h) + h / 2, np.arange(lo[1], hi[1], h) + h / 2; X, Y = np.meshgrid(x, y); q = np.c_[X.ravel(), Y.ravel()]; c = np.zeros(len(q), int)
    for p in P: c += np.where(Path(p).contains_points(q), 1 if np.sum(p[:, 0] * np.roll(p[:, 1], -1) - np.roll(p[:, 0], -1) * p[:, 1]) > 0 else -1, 0)
    return X, Y, (c > 0).reshape(X.shape), h


def bend(cs):
    """section modulus mm3 about the axis across the pull: (pull along x of the section, pull along y)"""
    X, Y, M, h = grid(cs, .1); a = h * h; o = []
    for Z in (X, Y): z = Z[M]; c = z.mean(); o.append(float(((z - c) ** 2).sum() * a / abs(z - c).max()))
    return o


def twist(cs):
    """(stiffness K mm4, W mm3: torque / highest shear stress) of a section, by the soap film sum"""
    import scipy.sparse as sp, scipy.sparse.linalg as sl
    X, Y, M, h = grid(cs, .2); i = -np.ones(M.shape, int); i[M] = np.arange(M.sum()); n = M.sum(); r, c = np.nonzero(M); R, C = [], []
    for dr, dc in ((0, 1), (0, -1), (1, 0), (-1, 0)):
        j = i[r + dr, c + dc]; ok = j >= 0; R.append(np.arange(n)[ok]); C.append(j[ok])
    R, C = np.concatenate(R), np.concatenate(C); A = sp.csr_matrix((np.full(len(R), -1.), (R, C)), (n, n)) + sp.identity(n) * 4
    f = np.zeros(M.shape); f[M] = sl.spsolve(A.tocsc(), np.full(n, 2 * h * h)); gy, gx = np.gradient(f, h); t = np.hypot(gx, gy)[M]; K = 2 * f.sum() * h * h
    return K, K / float(np.percentile(t, 99.5))


def screw_strength():
    """ways to print the screw. The core only, the thread is left out. Halves: with and without the holes of a screw M3, the two halves not helping each other"""
    C = m3.CrossSection; box = lambda x0, x1, y0, y1: C.square((x1 - x0, y1 - y0)).translate((x0, y0)); core = C.circle(Q.RC, 128); r = Q.RC
    at = lambda x: max(Q.whole_screw().transform(np.array([[0, 1, 0, 0], [0, 0, 1, 0], [1, 0, 0, -x]], float)).slice(0.).decompose(), key=lambda d: d.area()) ^ core.offset(.15, m3.JoinType.Round)
    real = at(124.); up, lo = core ^ box(-9, 9, 0, 9), core ^ box(-9, 9, -9, 0); uh = up - box(-1.7, 1.7, -1, 9) - box(-3.1, 3.1, 3.5, 9); lh = lo - box(-1.3, 1.3, -5.2, 1)
    uh = sum(uh.decompose()[1:], uh.decompose()[0]); o, W, K = {}, {}, {}
    W["standing, one piece"] = bend(core); W["lying, one flat side (this one)"] = bend(real)
    W["lying, two halves"] = (bend(core)[0], bend(up)[1] + bend(lo)[1]); W["lying, two halves, at a screw hole"] = (bend(uh + lh)[0], bend(uh)[1] + bend(lh)[1])
    K["standing, one piece"] = twist(core)[1]; K["lying, one flat side (this one)"] = twist(real)[1]
    def two(a, b): q = [twist(d) for c in (a, b) for d in c.decompose()]; return sum(k for k, _ in q) * min(w / k for k, w in q)
    K["lying, two halves"] = two(up, lo); K["lying, two halves, at a screw hole"] = two(uh, lh)
    for mat, (al, ac) in MPA.items():
        for nm in W:
            v = [x * (ac if "standing" in nm else al) / 1e3 for x in W[nm]]
            o[f"{mat}: {nm}"] = dict(snaps_at_Nm=[round(x, 1) for x in v], snaps_at_a_side_pull_of_N=[f"{x / .10:.0f} to {x / .08:.0f}" for x in v], twists_off_at_Nm=round(K[nm] * ac / 1e3, 1))
    o["how"] = "bending = side pull at the ground x 0.08 m (garden soil) to 0.10 m (dry sand), 25 cm deep, worst place 11 to 13 cm down. Shear taken as low as the pull across the layers"
    o["steel rod, soft steel 235 MPa, bends for good at Nm"] = {f"{d} mm": round(math.pi * d ** 3 / 32 * 235 / 1e3, 1) for d in (6, 8, 10)}
    o["wooden stick, 40 MPa, snaps at Nm"] = {f"{d} mm": round(math.pi * d ** 3 / 32 * 40 / 1e3, 1) for d in (20, 24, 28)}
    p = Q.HEX / math.sqrt(3); o["six sided end, 4 Nm: pressure MPa"] = round(4000 * 2 / (p * p * (Q.HEX_L - 3)), 1)
    return o


def plough_sums(F=250.):
    """weight, balance point, does it tip onto its nose, and the loads on its screws for a pull F"""
    P = dict((n, s) for n, s in Q.plough_together(25) if n != "bolt"); rho = 1.24e-3; o = {}
    room = (Q.hull_of(Q.plough_sides(Q.P_WALL)) ^ m3.Manifold.cube((300, 300, Q.P_L), True).translate((0, 0, Q.P_L / 2)))
    T = np.array([[0, 0, 1, -Q.P_L], [1, 0, 0, 0], [0, 1, 0, 0]], float); room = (room.transform(T)) - P["body"]; room = max(room.decompose(), key=lambda d: d.volume())
    def cg(s): t = Q.back(s); return t.volume, np.array(t.center_mass)
    plastic = sum(P[k].volume() for k in P) * rho + 7 * .75; o["plastic and screws g"] = round(plastic); o["room cm3"] = round(room.volume() / 1e3, 1)
    for nm, r in (("wet sand 1.9", 1.9), ("coins 5.2", 5.2), ("coins with wet sand between 6", 6.)): o["full with " + nm + " g"] = round(plastic + room.volume() / 1e3 * r)
    need = 500 - plastic; r = 6.0; lo, hi = -Q.P_L, 0.                       # fill from the nose: coins with wet sand
    for _ in range(30):
        x = (lo + hi) / 2; v = room.trim_by_plane((1, 0, 0), x).volume() * r / 1e3; lo, hi = (x, hi) if v > need else (lo, x)
    fill = room.trim_by_plane((1, 0, 0), lo); o["coins and sand reach back to mm behind the point"] = round(-lo)
    cu, ch = Q.plough_cop(); o["middle of the working side (u, height)"] = [round(cu, 1), round(ch, 1)]
    for a in Q.ANGLES:
        P = dict((n, s) for n, s in Q.plough_together(a) if n != "bolt"); M = [(s.volume() * rho, cg(s)[1]) for s in P.values()] + [(fill.volume() * r / 1e3, cg(fill)[1])]
        W = sum(m for m, _ in M); c = sum(m * p for m, p in M) / W; t = math.radians(Q.arm_angle(a)); eye = np.array([-Q.PIV[0] + Q.ARM_L * math.cos(t), Q.PIV[1] + Q.ARM_L * math.sin(t)])
        tip = W / 1e3 * g * -c[0] / eye[1]                                   # level pull at the eye that lifts the back end off the ground
        rest = math.degrees(math.atan2(Q.HEEL, Q.P_L + Q.LID)); on_tip = W / 1e3 * g * (Q.P_L + c[0]) / Q.P_L
        steep = math.degrees(math.atan2(eye[1] - .8, eye[0]))                # nose down until the eye is as low as the point
        d = np.array([eye[0] + cu, eye[1] - ch]); d /= np.linalg.norm(d); arm = abs(math.cos(t) * d[1] - math.sin(t) * d[0]) * Q.ARM_L; Ms = F * arm; lock = Ms / Q.LOCK_R; piv = math.hypot(F * math.cos(math.asin(arm / Q.ARM_L)), F * arm / Q.ARM_L + lock)
        o[f"{a:.0f} degrees"] = dict(arm_to_bottom=round(math.degrees(t), 1), weight_g=round(W), balance_point_behind_the_point=round(-c[0], 1), eye_in_front_of_point=round(eye[0]), eye_high=round(eye[1]),
                                     tips_onto_nose_at_N=round(tip, 1), rubbing_on_the_ground_N=[round(.4 * W / 1e3 * g, 1), round(.6 * W / 1e3 * g, 1)], nose_down_when_it_just_lies_there_deg=round(rest, 1), weight_on_the_point_N=round(on_tip, 1), nose_down_up_to_deg=round(steep),
                                     at_250N=dict(second_screws_N=round(lock), pivot_N=round(piv), plastic_at_each_screw_MPa=round(piv / 2 / (3 * (Q.EAR - Q.EAR_REC)), 1), arm_bending_MPa=round(Ms / (Q.ARM_T * Q.ARM_W ** 2 / 6 * (1 - (4.2 / 18) ** 3)), 1)))
    return o


def ring_sums(F=250.):
    r = Q.STICK[1] / 2 + .7
    return {"sides of the ground ring, straight pull MPa": round(F / (2 * 9 * Q.STICK_RING_H), 1), "in front of the hook hole, as a bent bar MPa": round(F * (Q.HOOK + 8) / 8 / (Q.STICK_RING_H * 8 ** 2 / 6), 1),
            "behind the stick, as a bent bar MPa": round(F * (2 * r / math.sqrt(2)) / 8 / (Q.STICK_RING_H * 9 ** 2 / 6), 1)}


# ---- the plate ---------------------------------------------------------------------------------------------------------------------------
def outline(s, r):
    """seen from above: the sum of cuts every 1.5 mm (a real projection of so many triangles takes minutes)"""
    b = s.bounding_box(); return m3.CrossSection.batch_boolean([s.slice(z).simplify(.05) for z in np.r_[b[2] + .05, np.arange(b[2] + 1.5, b[5], 1.5)]], m3.OpType.Add).offset(r + .05, m3.JoinType.Round, 2, 16)


def plate(P, tries=60):
    """the long screw lies corner to corner; the rest goes into the two free triangles"""
    from scipy.signal import fftconvolve
    from matplotlib.path import Path
    import random
    A0 = "big_screw"; put = {A0: P[A0].translate((-Q.X_END / 2, 0, 0)).rotate((0, 0, -45))}            # from back left to front right: the empty corner stays empty
    N = int(Q.BED - 2 * Q.EDGE)
    def mask(s, W=None):
        cs = outline(s, Q.GAP / 2 + .3); q = cs.bounds() if callable(getattr(cs, "bounds", None)) else cs.bounding_box(); w, h = int(q[2] - q[0]) + 2, int(q[3] - q[1]) + 2
        X, Y = np.meshgrid(np.arange(w) + .5, np.arange(h) + .5); pts = np.c_[X.ravel() + q[0], Y.ravel() + q[1]]; k = np.zeros(len(pts), bool)
        for p in cs.to_polygons(): k |= Path(p).contains_points(pts)        # holes count as full
        return k.reshape(h, w), q
    base = np.zeros((N + int(Q.GAP), N + int(Q.GAP)), bool); org = Q.EDGE - Q.GAP / 2; f = int(Q.FREE - org); base[:f, :f] = True
    for n in put:
        put[n] = put[n].translate((Q.BED / 2, Q.BED / 2, 0)); k, q = mask(put[n]); x, y = int(round(q[0] - org)), int(round(q[1] - org)); x0, y0 = max(x, 0), max(y, 0)
        k = k[y0 - y:, x0 - x:]; k = k[:base.shape[0] - y0, :base.shape[1] - x0]; base[y0:y0 + k.shape[0], x0:x0 + k.shape[1]] |= k
    rest = [n for n in P if n not in put]; M = {n: {r: mask(P[n].rotate((0, 0, r))) for r in range(0, 360, 45)} for n in rest}; rnd = random.Random(1); area = {n: M[n][0][0].sum() for n in rest}
    for t in range(tries):
        used, done = base.copy(), {}
        for n in sorted(rest, key=lambda n: -area[n] * (1 if t == 0 else rnd.uniform(.3, 2))):
            spot = None
            for r, (k, q) in M[n].items():
                free = np.argwhere(fftconvolve(used.astype(np.float32), k[::-1, ::-1].astype(np.float32), "valid") < .5)
                if len(free):
                    far = np.abs(free[:, 0] + k.shape[0] / 2 - N / 2) + np.abs(free[:, 1] + k.shape[1] / 2 - N / 2); j = int(np.argmax(far) if rnd.random() < .7 else np.argmin(far))      # into the corners first
                    if spot is None or far[j] * rnd.uniform(.9, 1.1) > spot[0]: spot = (far[j], r, *free[j])
            if spot is None: break
            _, r, y, x = spot; k, q = M[n][r]; used[y:y + k.shape[0], x:x + k.shape[1]] |= k; done[n] = P[n].rotate((0, 0, r)).translate((org + x - q[0], org + y - q[1], 0))
        else: put.update(done); print("plate found at try", t, flush=True); break
    else: raise SystemExit("does not fit on one plate")
    N_ = list(put); o = {}
    for i, n in enumerate(N_):
        b = put[n].bounding_box(); assert min(b[0], b[1]) > 3 and max(b[3], b[4]) < Q.BED - 3, (n, b); assert abs(b[2]) < 1e-6
        assert not (b[0] < Q.FREE and b[1] < Q.FREE and (outline(put[n], 0) ^ m3.CrossSection.square((Q.FREE, Q.FREE))).area() > .1), n
        for k in N_[:i]: z = put[n].min_gap(put[k], 20); assert z > 3.5, (n, k, z); o["least_room"] = round(min(o.get("least_room", 99), z), 1)
    b = np.array([s.bounding_box() for s in put.values()]); o["covers"] = [round(float(x), 1) for x in (b[:, 0].min(), b[:, 1].min(), b[:, 3].max(), b[:, 4].max())]; o["high"] = round(float(b[:, 5].max()), 1)
    return put, o


def slice_it(fn, mat="PLA", brim=0):
    os.environ.setdefault("GRAPPSTAR_BUILD", "D51"); sys.path.insert(0, os.path.join(ROOT, "base")); from tools.stage_kit import SLICE_CFG, MATERIAL           # read only: the project's slicer settings
    cfg = dict(SLICE_CFG, **MATERIAL[mat]); cfg.update(perimeters=6, fill_density="100%", support_material=0, brim_width=brim, brim_type="outer_only" if brim else "no_brim")
    with tempfile.TemporaryDirectory() as d:
        open(f"{d}/c.ini", "w").write("\n".join(f"{k} = {v}" for k, v in cfg.items()) + "\n")
        r = subprocess.run(["prusa-slicer", "-g", "--load", f"{d}/c.ini", "--dont-arrange", "--output", f"{d}/o.gcode", fn], capture_output=True, text=True, timeout=900); log = r.stdout + r.stderr
        assert os.path.exists(f"{d}/o.gcode"), log[-1500:]
        G = open(f"{d}/o.gcode").read()
    tm = re.search(r"estimated printing time \(normal mode\) = (.*)", G).group(1); h = sum(float(a) * {"d": 24, "h": 1, "m": 1 / 60, "s": 1 / 3600}[u] for a, u in re.findall(r"(\d+)([dhms])", tm)); m = re.search(r"(stability issues:.*?)\n\s*Consider", log, re.S)
    return dict(hours=round(h, 1), grams=round(max(float(x.split(",")[0]) for x in re.findall(r"filament used \[g\] = (.*)", G))), supports="Support material" in G, layers=G.count(";LAYER_CHANGE"),
                warnings=[x.strip() for x in m.group(1).splitlines()] if m else [], errors=[x for x in log.splitlines() if re.search(r"error|empty layer|outside", x, re.I)], not_closed=subprocess.run(["prusa-slicer", "--info", fn], capture_output=True, text=True).stdout.count("manifold = no"))


FILE = "WEEKEND_TEST_all_parts_PLA.3mf"


def main(P, what=("one", "fits", "strength", "plate", "slice")):
    fn = os.path.join(HERE, "checks.json"); o = json.load(open(fn)) if os.path.exists(fn) else {}
    def save(k, v): o[k] = v; print(k, json.dumps(v, indent=1, default=float), flush=True); json.dump(o, open(fn, "w"), indent=1, default=float)
    if "one" in what:
        for n, s in P.items(): Q.back(s).export(os.path.join(HERE, n + ".stl"))
        save("parts", {n: (one(s), print(n, flush=True))[0] for n, s in P.items()})
    if "fits" in what: save("fits", fits())
    if "strength" in what: save("big screw", screw_strength()); save("plough", plough_sums()); save("rings at 250 N", ring_sums())
    if "plate" in what:
        put, r = plate(P); write_3mf({n: Q.back(s) for n, s in put.items()}, os.path.join(HERE, FILE)); save("plate", r)
    if "slice" in what: save("sliced, PLA, 0.2 mm layers, 6 walls, 100 %, no supports", slice_it(os.path.join(HERE, FILE)))


if __name__ == "__main__":
    main(Q.make(), sys.argv[1:] or ("one", "fits", "strength", "plate", "slice")); sys.path.insert(0, os.path.abspath(os.path.join(HERE, "..", "faster_print"))); from settings_inside import add; add(os.path.join(HERE, FILE), walls=6)      # last: every setting inside the file
