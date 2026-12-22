"""v37 round 4 (review N1): PROVE that the tow line can be threaded from outside round the post in the frame's tie block.

The tool is the curved THREADER printed on the fit coupon plate (coupon37.py makes the same shape): a 180 deg arc on the tunnel's
centreline radius, a 1.4 x 1.4 needle (rounded tip) for 125 deg and a 0.8 x 1.4 tail strip for 55 deg with the line's end taped along
its outside (modelled as its envelope: 2.07 x 1.5, square corners, so the round line counts as a square). It is
turned round the post's vertical axis like a curved needle: tip into the LEFT mouth, turn until the tip shows at the RIGHT mouth
(theta 180), turn on 20 deg more (tweezers or a small screwdriver on its outer edge in the window), take the tip with tweezers and pull it out: the tail and the line follow
(theta 360). This script sweeps that rigid motion in 2 deg steps against every part near the tail with the tail cover ON and reports
the worst overlap (it must be none) and the least clearance, and draws three positions in a section at the tunnel's height.

  python3 threader37.py OUT      -> OUT/threader37.json, OUT/review/c32_line_threader.png  (exit 1 if the threader hits anything)"""
import json, math, os, sys
import numpy as np, trimesh, manifold3d as mf

OUT = sys.argv[1]
J = json.load(open(os.path.join(OUT, "parts.json"))); P = J["P"]; LT = P["LINE_TIE"]
AX = np.array(LT["axis"], float); R = float(LT["r_centre"])
NEEDLE_DEG, TAIL_DEG = 125.0, 55.0
NEEDLE = (-0.72, 0.72, 0.72)                                          # section: radial from, radial to, half height (1.4 x 1.4 + print slop)
TAIL = (-1.02, 1.05, 0.75)                                            # strip (RC - 1.0 .. RC - 0.2) + the Ø1.2 line beside it + tape

def arc_tube(a0, a1, sec, n=40, taper_tip=False):
    """a box-section band along the circle of radius R round the vertical axis AX, from angle a0 to a1 (deg; 0 = +x), section sec"""
    rings, k = [], 4
    ang = np.radians(np.linspace(a0, a1, n))
    for i, a in enumerate(ang):
        c = AX + R * np.array([math.cos(a), math.sin(a), 0.0])
        rad = np.array([math.cos(a), math.sin(a), 0.0]); up = np.array([0, 0, 1.0])
        f = max(0.45, 1.0 - (i - (n - 8)) / 8.0) if (taper_tip and i >= n - 8) else 1.0
        r0, r1, hh = sec[0] * f, sec[1] * f, sec[2] * f
        rings.append([c + r0 * rad - hh * up, c + r1 * rad - hh * up, c + r1 * rad + hh * up, c + r0 * rad + hh * up])
    V = np.array([p for r in rings for p in r]); F = []
    for i in range(n - 1):
        for j in range(k):
            a_, b_ = i * k + j, i * k + (j + 1) % k; c_, d_ = a_ + k, b_ + k
            F += [[a_, c_, b_], [b_, c_, d_]]
    ctr0, ctr1 = len(V), len(V) + 1
    V = np.vstack([V, np.mean(rings[0], 0), np.mean(rings[-1], 0)])
    for j in range(k):
        F += [[ctr0, j, (j + 1) % k], [ctr1, (n - 1) * k + (j + 1) % k, (n - 1) * k + j]]
    m = trimesh.Trimesh(V, np.array(F), process=True); trimesh.repair.fix_normals(m)
    return m

def threader(theta):
    """the threader turned by theta (deg): at 0 its tip sits at the left mouth (angle 90) and it lies outside the frame (angles -90..90)"""
    tip = 90.0 + theta
    return [arc_tube(tip - NEEDLE_DEG, tip, NEEDLE, taper_tip=True), arc_tube(tip - NEEDLE_DEG - TAIL_DEG, tip - NEEDLE_DEG + 1.0, TAIL)]

def to_mf(m):
    return mf.Manifold(mf.Mesh(vert_properties=np.asarray(m.vertices, np.float32), tri_verts=np.asarray(m.faces, np.uint32)))

NEAR = [p["name"] for p in J["parts"] if p["name"] in ("frame", "tail_plate", "deck", "deck2", "bno085", "jst_loop", "jst_charge", "capacitor", "cover_top", "cover_belly", "inserts", "screws")]
MESH = {}
for n in NEAR:
    d = np.load(os.path.join(OUT, n + ".npz")); MESH[n] = trimesh.Trimesh(d["v"] if "v" in d else d["vertices"], d["f"] if "f" in d else d["faces"], process=False)
MF = {n: to_mf(m) for n, m in MESH.items()}
worst, least = {}, (99.0, None, None)
for th in np.arange(0.0, 360.01, 2.0):
    for piece in threader(th):
        pm = to_mf(piece)
        for n in NEAR:
            v = float((pm ^ MF[n]).volume())
            if v > 1e-4 and v > worst.get(n, (0,))[0]:
                worst[n] = (round(v, 4), float(th))
        if n in ("frame", "tail_plate"):
            pass
    if th % 10 == 0:                                                   # least clearance (sampled) to the frame and the tail cover
        for piece in threader(th):
            pts = piece.vertices[::3]
            for n in ("frame", "tail_plate"):
                d_ = -trimesh.proximity.signed_distance(MESH[n], pts)
                if d_.min() < least[0]: least = (round(float(d_.min()), 3), n, float(th))
rep = dict(what=__doc__.split("\n")[0], r_centre=R, needle_deg=NEEDLE_DEG, tail_deg=TAIL_DEG, needle_section=NEEDLE, tail_section=TAIL,
           bore=LT["bore"], window=LT["window"], overlaps=worst, least_clearance_mm=least[0], least_at=[least[1], least[2]], ok=not worst)
json.dump(rep, open(os.path.join(OUT, "threader37.json"), "w"), indent=1)
print("threader sweep 0..360 deg:", "CLEAR" if not worst else worst, "| least clearance %.3f to %s at %.0f deg" % least)

# section at the tunnel's height: frame (grey), tail cover (brown), line (gold), the threader at 0 / 90 / 180 / 200 deg
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
z = AX[2]
fig, axs = plt.subplots(1, 4, figsize=(22, 6.2))
line = None
if os.path.exists(os.path.join(OUT, "tow_line.npz")):
    d = np.load(os.path.join(OUT, "tow_line.npz")); line = trimesh.Trimesh(d["v"] if "v" in d else d["vertices"], d["f"] if "f" in d else d["faces"], process=False)
for ax, th, ttl in zip(axs, (0, 90, 180, 200), ("1. tip into the left mouth", "2. turn it round the post", "3. tip at the right mouth", "4. turn on, take the tip, pull")):
    for n, col in (("frame", "#555d6b"), ("tail_plate", "#8a6d3b")):
        s = MESH[n].section(plane_origin=[0, 0, z], plane_normal=[0, 0, 1])
        if s is not None:
            for e in s.discrete: ax.fill(e[:, 0], e[:, 1], color=col, alpha=0.35, lw=0) ; ax.plot(e[:, 0], e[:, 1], "-", color=col, lw=0.8)
    for piece, col in zip(threader(th), ("#1d7a3a", "#2ca25f")):
        s = piece.section(plane_origin=[0, 0, z], plane_normal=[0, 0, 1])
        if s is not None:
            for e in s.discrete: ax.fill(e[:, 0], e[:, 1], color=col, alpha=0.9, lw=0)
    if th == 0 and line is not None:
        s = line.section(plane_origin=[0, 0, z], plane_normal=[0, 0, 1])
        if s is not None:
            for e in s.discrete: ax.plot(e[:, 0], e[:, 1], "-", color="#d4a017", lw=0.8)
    ax.set_xlim(AX[0] - 9, AX[0] + 9); ax.set_ylim(AX[1] - 8.5, AX[1] + 8.5); ax.set_aspect("equal"); ax.grid(alpha=0.25)
    ax.set_title("%s (%d deg)" % (ttl, th), fontsize=11); ax.set_xlabel("x (mm), tail face at %.0f" % P["L_HULL"])
fig.suptitle("Line threader (printed on the fit coupon) turned round the tie post, section at z %.1f: frame grey, tail cover brown, line gold (as tied). Sweep 0..360 deg: %s, least clearance %.2f"
             % (z, "no contact" if not worst else "CONTACT", least[0]), fontsize=11)
os.makedirs(os.path.join(OUT, "review"), exist_ok=True)
plt.tight_layout(); plt.savefig(os.path.join(OUT, "review", "c32_line_threader.png"), dpi=80); plt.close()
sys.exit(0 if not worst else 1)
