"""The still "scoop_edge", the pair of "ribs": the 140 g scoop seen low from the front in damp sand, its front edge just biting in, sand riding up on the blade, evening sun.
    python scoop_edge.py OUT.png W H SAMPLES [key=value ...]        (cam=x,y,z tgt=x,y,z lens= f= az= el= sun= ev= threads=)
    wide:  python scoop_edge.py wide.png 3840 2160 128
    tall:  python scoop_edge.py tall.png 2160 3840 128
The scoop is the printed file docs/next_version/scoop_edge/middle_scoop_sharp.stl, the cord's angle as in beach.py (data/scoop_cut.npz). Coins as in scoop_tips/COINS.md: 120 g on top of the blade, 60 g on each
side of the arm in stacks of two against the bar at the rear edge, a strip of tape over them; the small ones near the nose and at the line end stay.
DRAWN, NOT TESTED: how the scoop sits, the sand in front of it and on the blade, every grain and lump. Nothing was printed or pulled; do not read numbers off this picture.
Metres. The pull goes toward -x, the nose stands at x = 0."""
import os, sys, math, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np, bpy
from mathutils.bvhtree import BVHTree
import gs_render as R, gs_mats as G, gs_models as D, gs_env as E, scoopcut as K, beach as B
from gs_mats import N, srgb
from gs_models import mesh, obj

o, ss = B.o, K.ss
ANG = -math.radians(34.0)                                          # nose down
DEEP = 0.019                                                       # the nose under the sand: it has only just begun
_c, _s = math.cos(ANG), math.sin(ANG)
TURN = np.array([[_c, 0, _s], [0, 1, 0], [-_s, 0, _c]])
_t = (np.array([-(B.TIP - B.HINGE), 0.0, -0.5]) / 1000.0) @ TURN.T
AT = np.array([-_t[0], 0.0, -DEEP - _t[2]])
XC = DEEP / math.tan(-ANG)                                         # where the blade's face comes out of the sand
noise = E.Field(23, rough=1.0)


def world(p):
    q = np.atleast_2d(p) / 1000.0; return (q * [-1, 1, 1]) @ TURN.T + AT


EYE = world([B.data.d["eye"][0], 0, B.data.d["eye"][1]])[0]
Q = np.array([-math.cos(B.LINE), 0.0, math.sin(B.LINE)])


def height(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float); a = noise._s(noise.a, x, y, noise.dx); b = noise._s(noise.b, x, y, noise.dx); c = noise._s(noise.c, x, y, noise.dx); ay = np.abs(y + 0.004 * a)
    # in front of the edge: a low, broken lip of damp sand
    lip = np.exp(-(((x - XC + 0.010 + 0.35 * y * y / 0.05) / 0.011) ** 2)) * np.exp(-((ay / 0.040) ** 4))
    # behind: the short mark of the pull so far
    run = ss(0.085, 0.13, x) * (1 - ss(0.20, 0.30, x)); cut = -0.007 * (1 - ss(0.045, 0.085, ay)) * run + 0.005 * np.exp(-((ay - 0.088) / 0.014) ** 2) * run
    h = 0.0016 * a + 0.0008 * b + 0.00028 * c + cut + 0.0085 * lip * (1 + 0.45 * b)
    far = ss(0.6, 2.0, np.hypot(x, y)); return h + far * 0.018 * noise._s(noise.a2, x * 2.5, y * 2.5, 0.02)


def sand_mat(name="damp_sand"):
    n = N(name); p = n.vm("SCALE", n.geo().outputs["Position"], scale=1000.0)
    big = n.noise(p, 0.008, 4.0, 0.6); mid = n.noise(p, 0.10, 4.0, 0.65); g = n.voro(p, 1.15, "F1", "Color"); gd = n.voro(p, 1.15, "F1"); fine = n.noise(p, 1.9, 3.0, 0.7)
    c = n.ramp(n.add(n.mul(big, 0.5), n.mul(mid, 0.5)), [(0.35, srgb("#7d6142")), (0.5, srgb("#927350")), (0.65, srgb("#a6875f"))])
    t = n.sep(g)[0]; c = n.mix(n.mul(n.math("GREATER_THAN", t, 0.82), 0.55), c, srgb("#c9ae85")); c = n.mix(n.mul(n.math("LESS_THAN", t, 0.14), 0.55), c, srgb("#4f3a26"))
    return n.finish(n.bsdf(base=c, rough=n.add(0.58, n.mul(fine, 0.2)), spec=0.38, normal=n.bump(n.add(n.mul(gd, -0.8), fine), 0.0008, 0.9)))


def ground():
    X = E.graded(0.02, 0.0012, 0.28, 16.0, 1.06); Y = E.graded(0.0, 0.0012, 0.26, 16.0, 1.06); gx, gy = np.meshgrid(X, Y); Z = height(gx, gy); n, m = len(X), len(Y); v = np.c_[gx.ravel(), gy.ravel(), Z.ravel()]
    i = np.arange(m - 1)[:, None] * n + np.arange(n - 1)[None]; F = np.stack([i, i + 1, i + n + 1, i + n], -1).reshape(-1, 4); me = mesh("ground", v, F, sand_mat(), smooth=0); me.shade_smooth(); obj("ground", me, "ENV"); print("sand mesh", n * m, "points", flush=True)


def on_blade():
    """the sand that rides up on the blade: a heap with a ragged upper end, thickest a little way above the ground"""
    V, F = B.scoop_mesh(); tree = BVHTree.FromPolygons(V.tolist(), F.tolist()); nu, nv = 150, 130
    u0 = B.TIP - (XC / math.cos(-ANG) * 1000 + 8)                                            # about where the face leaves the ground (mm from the hinge end)
    us = np.linspace(u0 - 48, min(B.TIP - 3, u0 + 26), nu); vs = np.linspace(-1, 1, nv); P = np.zeros((nu, nv, 3)); ok = np.zeros((nu, nv), bool); thick = np.zeros((nu, nv))
    for i, u in enumerate(us):
        hw = float(B.half_width(u)) * 0.95
        for j, s in enumerate(vs):
            v = s * hw; hit = tree.ray_cast((u - B.HINGE, v, 12.0), (0.0, 0.0, -1.0))[0]
            if hit is None or hit[2] > 4.0: continue                                         # not on the flat face (rib, arm, hoop)
            w = world([u - B.HINGE, v, 0])[0]; lump = float(noise._s(noise.b, w[0] * 1.7, w[1] * 1.7, noise.dx)); ragged = float(noise._s(noise.a, w[0] * 3, w[1] * 3, noise.dx))
            back = (u - (u0 - 10)) / (33.0 + 9.0 * ragged if u < u0 - 10 else 30.0)
            t = 19.0 * math.exp(-back * back * 1.6) * max(0.0, 1 - abs(s) ** 2.4) ** 0.6 * (1 + 0.28 * lump) * float(ss(75.0, 83.0, u)) - 1.2 + 0.5 * ragged          # the coins behind stay clear
            ok[i, j] = True; thick[i, j] = t; P[i, j] = (u - B.HINGE, v, hit[2] + max(t, -0.8))
    q = world(P.reshape(-1, 3)); idx = np.arange(nu * nv).reshape(nu, nv); faces = []
    for i in range(nu - 1):
        for j in range(nv - 1):
            if ok[i:i + 2, j:j + 2].all() and thick[i:i + 2, j:j + 2].max() > 0: faces.append([idx[i, j], idx[i, j + 1], idx[i + 1, j + 1], idx[i + 1, j]])
    me = mesh("heap", q, faces, sand_mat("heap_sand"), smooth=0); me.shade_smooth(); obj("heap", me, "ENV"); good = ok & (thick > 0.2); print("sand on the blade:", int(good.sum()), "places", flush=True)
    return q.reshape(nu, nv, 3)[good]


def grains(heap):
    r = np.random.default_rng(4); mat = K.sand_mat("damp_grain", "grain")
    pal = ("#927350", "#a6875f", "#7d6142", "#b89b72", "#6a5036", "#c9ae85")
    def place(name, P, sz, colours, sub):
        k = len(sz); st = K.Stones(name, k, mat, r, sub=sub); col = np.array([K.rgb(h) for h in colours])[r.integers(0, len(colours), k)] * r.uniform(0.85, 1.12, k)[:, None]; st.tone(np.clip(col, 0, 0.95)); st.set(P, sz)
    def size(n, lo, hi, p): u = r.random(n); q = 1 - p; return (lo ** q + u * (hi ** q - lo ** q)) ** (1 / q)
    def round_(n, centre, rad, sink, sz):
        th = r.uniform(0, 6.283, n); d = rad * r.random(n) ** 0.85; x, y = centre[0] + d * np.cos(th), centre[1] + d * np.sin(th)
        keep = ~((np.abs(y) < 0.070) & (x > XC + 0.006) & (x < 0.12) & (sz > 0.0016))               # nothing big shows through the blade
        x, y, sz = x[keep], y[keep], sz[keep]; return np.c_[x, y, height(x, y) + sz * r.uniform(*sink, len(x))], sz
    place("grains", *round_(450000, (0.0, 0.0), 0.55, (-0.3, 0.4), size(450000, 0.0002, 0.0006, 3.4)), pal, 1)
    place("grains_far", *round_(120000, (0.2, 0.0), 2.4, (-0.4, 0.2), size(120000, 0.0004, 0.0011, 3.4)), pal, 1)
    place("lumps", *round_(1600, (0.0, 0.0), 0.36, (-0.5, 0.05), size(1600, 0.0008, 0.0025, 3.2)), pal[:4], 2)
    place("crumbled", *round_(2200, (XC - 0.012, 0.0), 0.065, (-0.1, 0.55), size(2200, 0.00045, 0.0016, 3.0)), pal[:4], 2)
    place("shells", *round_(130, (0.0, 0.0), 0.9, (-0.2, 0.05), size(130, 0.002, 0.0065, 2.6)), ("#d8cdbb", "#c3ab93", "#8b7e6e"), 1)
    n = 30000; i = r.integers(0, len(heap), n); sz = size(n, 0.0002, 0.00075, 3.2); place("on_heap", heap[i] + r.normal(0, 0.0009, (n, 3)) + np.c_[np.zeros(n), np.zeros(n), sz * 0.3], sz, pal, 2)


STACKS = ((20.3, 46.8), (20.3, 21.2), (42.3, 32.8), (65.0, 21.2))            # middle of each stack of two on one side: mm from the rear edge, mm from the middle (coins.png)
CR, CT = 12.0, 2.4                                                              # coins: radius and thickness, mm


def blade_coins(tree, coin):
    """the 120 g on the blade, the same left and right, and the tape flat over them"""
    r = np.random.default_rng(9); out = []; k = 72; a = np.arange(k) * 2 * math.pi / k
    def face(x, v):
        h = tree.ray_cast((x, v, 3.6), (0.0, 0.0, -1.0))[0]; return float(h[2]) if h is not None and h[2] < 1.5 else 0.0
    tm = N("tape"); tape = tm.finish(tm.bsdf(base=(0.55, 0.42, 0.22, 1), rough=0.16, spec=0.6, alpha=0.55))
    for side in (1, -1):
        tops = []
        for u, v in STACKS:
            x, y = u - B.HINGE, side * v; z = max(face(x, y), face(x + 6, y), face(x - 4, y))
            for n in range(2):
                dx, dy = r.normal(0, 0.45, 2); rings = ((CR - 0.5, 0.0), (CR, 0.4), (CR, CT - 0.4), (CR - 0.5, CT), (CR - 1.6, CT), (CR - 2.0, CT - 0.2))
                P = np.array([(x + dx + q * math.cos(t), y + dy + q * math.sin(t), z + n * CT + h) for q, h in rings for t in a])
                F = [[j * k + i, j * k + (i + 1) % k, (j + 1) * k + (i + 1) % k, (j + 1) * k + i] for j in range(len(rings) - 1) for i in range(k)] + [[(len(rings) - 1) * k + i for i in range(k)], list(range(k))[::-1]]
                out.append(obj("stack", mesh("stack", world(P), F, coin, smooth=30), "SCOOP"))
            tops.append((x, y, z + 2 * CT))
        for i0, i1 in ((0, 1), (1, 2), (2, 3)):                                  # the strip goes from stack to stack
            (x0, y0, z0), (x1, y1, z1) = tops[i0], tops[i1]; d = np.array([x1 - x0, y1 - y0]); L = np.linalg.norm(d); d /= L; w = np.array([-d[1], d[0]])
            ts = np.linspace(-13.0 if i0 == 0 else 0.0, L + (13.0 if i1 == 3 else 0.0), 40); P = []
            for t in ts:
                q = min(max(t / L, 0.0), 1.0); zz = z0 + (z1 - z0) * q + 0.35 + 0.1 * i0
                zz -= max(0.0, max(-t, t - L) - CR + 1.0) * 1.6
                for e in (-7.5, 0.0, 7.5): P.append((x0 + d[0] * t + w[0] * e, y0 + d[1] * t + w[1] * e, zz))
            F = [[i * 3 + j, i * 3 + j + 1, i * 3 + j + 4, i * 3 + j + 3] for i in range(len(ts) - 1) for j in range(2)]
            out.append(obj("tape", mesh("tape", world(np.array(P)), F, tape, smooth=40), "SCOOP"))
    return out


def scoop_and_cord():
    V, f = B.scoop_mesh(); a = math.radians(14.0); parts = [obj("scoop", mesh("scoop", world(V), f, G.tpu("scoop", "#ff6a13"), smooth=30), "SCOOP")]
    cv, cf = B.data.d["coins_v"].astype(float), B.data.d["coins_f"]; coin = G.metal("coin", (0.78, 0.60, 0.34, 1), 0.34, 0.2, (0, 0, 0), dirt=False, scale=0.1)        # the small ones: near the nose and at the line end
    for side in (1, -1): parts.append(obj("coins", mesh("coins", world(cv * [1, side, 1]), cf if side < 0 else cf[:, ::-1], coin, smooth=30), "SCOOP"))
    parts += blade_coins(BVHTree.FromPolygons(V.tolist(), f.tolist()), coin)
    for q in parts: q["print_up"] = (-math.cos(a), 0.0, math.sin(a)); q["dirt"] = 0.0; q["dirt_z"] = -1.0
    m = G.rope("cord", B.CORD); P = EYE + Q * np.linspace(0.006, 1.6, 600)[:, None]; D.line_obj("rope", P * 1000, "SCOOP", 1.5, m=m)
    w = 0.0052; pts = ((0, 0), (0, -w), (0.0035, -w - 0.0003), (0.0065, -w * 0.7), (0.009, 0), (0.0065, w * 0.7), (0.0035, w + 0.0003), (0, w), (0, 0)); D.line_obj("loop", D.smooth_path(np.array([EYE + Q * x + np.array([0, 1.0, 0]) * y for x, y in pts]) * 1000, 6), "SCOOP", 1.35, m=m)
    print("eye %.0f mm over the sand, nose %.0f mm under it" % (EYE[2] * 1000, DEEP * 1000), flush=True)


def main():
    out, w, h, spp = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]); t = time.time(); tall = h > w
    CAM = np.array(o("cam", (-0.420, -0.230, 0.330) if tall else (-0.400, -0.265, 0.235))); TGT = np.array(o("tgt", (0.008, -0.025, 0.022) if tall else (0.006, 0.000, 0.018)))
    fwd = (TGT - CAM)[:2] / np.linalg.norm((TGT - CAM)[:2]); right = np.array([fwd[1], -fwd[0]])
    G.OPT["layers"] = 1.0; G.OPT["bevel_samples"] = 4; R.clean(); R.setup(w, h, spp, threads=int(o("threads", os.cpu_count())), exposure=o("ev", 0.35), noise=0.012)
    ground(); heap = on_blade(); grains(heap); scoop_and_cord()
    az = math.degrees(math.atan2(right[1] - 0.25 * fwd[1], right[0] - 0.25 * fwd[0])) % 360                     # low evening sun from the right, a little in front
    E.sun_sky(o("az", float(az)), o("el", 13.0), o("sun", 5.0), o("skyk", 0.9), warm=(1.0, 0.64, 0.38))
    E.camera(tuple(CAM), tuple(TGT), o("lens", 60.0 if tall else 62.0), o("f", 7.1), focus=o("focus", (XC, -0.015, 0.012)))
    bpy.context.scene.cycles.use_light_tree = False; print("built in %.0f s, sun at %.0f degrees" % (time.time() - t, az), flush=True); R.render(out)


if __name__ == "__main__": main()
