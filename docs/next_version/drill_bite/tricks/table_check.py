"""Kitchen table check of ../MORE_PUSH.md with the plastic dart, moved by hand: what should the scale show under both drill points, leg back and leg out? Run: python table_check.py > table_check.txt; also draws ../img/table_check.png
Weight: every hard print as full PLA (1.24 g a cm3), screws and brass; no motors, no board, no cells; the soft nose is not fitted. Made up to 125 g (dart_one_evening/REHEARSAL.md)."""
import math, json, numpy as np, more_push as M, sit, pic
from scipy.spatial import ConvexHull
m = json.load(open(sit.K + "mass_props.json"))["parts"]; T, C = 0, np.zeros(2)
for n, p in m.items():
    g = (p.get("volume_mm3") or 0) * 1.24e-3 if p["printable"] and n not in ("nose", "cell_pad_1", "cell_pad_2") else (p.get("bought_g") or 0) if n in ("screws", "inserts") else 0
    T += g; C += g * np.array(p["deployed"]["centroid_mm"])[[0, 2]]
C /= T; BODY = np.vstack([sit.pts(n) for n in ("cover_belly", "cover_top", "frame", "tail_plate", "cap_L", "cap_R", "leg_carrier")])[:, [0, 2]]; BODY = BODY[ConvexHull(BODY).vertices]
LEG = np.array([-16.49, 12.76]) - np.array([82.4, 17.97])
def show(leg, w=125., bag=0., at=80., stop=sit.STOP, step=0.):
    """grams on the scale (both points); step = scale lower than the book, mm"""
    M.reset(); sit.H2 = BODY
    if leg: M.H0, keep = BODY, M.H0; M.leg_out(); M.H0 = keep
    c = (C * w + LEG * (4.93 if leg else 0) + bag * np.array([at, 20.])) / (w + bag); sit.W = (w + bag) * .00981; sit.CD = sit.CF = c; q = sit.levers(stop, False, sink=step); return 2 * q["down"] / .00981, q
def band(leg, bag):
    r = np.random.default_rng(1); return np.percentile([show(leg, r.uniform(115, 135), bag, r.uniform(72, 88), r.uniform(47, 51.5), r.uniform(-5, 5))[0] for _ in range(300)], (5, 50, 95))
if __name__ == "__main__":
    print(f"plastic parts and screws {T:.0f} g by the drawing, taken as 125; middle of the weight {C[0]:.0f} mm from the nose end")
    B = {}
    for bag in (0, 130):
        for leg in (0, 1): g, q = show(leg, bag=bag); b = band(leg, bag); print(f"bag {bag:3d} g, leg {'OUT ' if leg else 'back'}: scale {g:.0f} g, 90 % of 300 tries with small errors {b[0]:.0f} to {b[2]:.0f}; dart leans {-q['nose_up']:.0f} deg, drill {q['drill_deg']:.0f} deg to the ground; along each drill {g/2*math.sin(math.radians(q['drill_deg'])):.0f} g")
        r = np.random.default_rng(2); v = []
        for _ in range(300): k = (r.uniform(115, 135), bag, r.uniform(72, 88), r.uniform(47, 51.5)); v.append(show(1, *k, r.uniform(-5, 5))[0] / show(0, *k, r.uniform(-5, 5))[0])
        print(f"   leg out divided by leg back: {np.percentile(v, 50):.2f} ({np.percentile(v, 5):.2f} to {np.percentile(v, 95):.2f})")
    plt = pic.plt; f, ax = plt.subplots(1, 2, figsize=(11, 2.75), dpi=170); INK = "#2b2b29"; old = pic.part; pic.SKIP = {"nose"}
    exists = pic.os.path.exists; pic.os.path.exists = lambda p: exists(p) and not p.endswith("/nose.stl")
    import more_push_pic
    for a, leg in zip(ax, (0, 1)):
        pic.part = more_push_pic.part if leg else old; g, q = show(leg, bag=130); an = q["nose_up"]; pic.H2 = sit.H2; pic.draw(a, sit.STOP, an, 0, 0); h = sit.rot(sit.H2, an)[:, 1].min(); t = sit.rot(sit.tip(sit.STOP), an); s = sit.H2[sit.rot(sit.H2, an)[:, 1].argmin()]; s = sit.rot(s, an)
        X = lambda x: -x
        a.add_patch(plt.Rectangle((X(t[0]) - 45, -26), 78, 26, fc="#d9e2ec", ec=INK, lw=1)); a.text(X(t[0]) - 6, -13, "scale", ha="center", va="center", fontsize=11, color=INK); a.add_patch(plt.Rectangle((X(s[0]) - 28, -26), 75, 26, fc="#e8d6b0", ec=INK, lw=1)); a.text(X(s[0]) + 10, -13, "book", ha="center", va="center", fontsize=11, color=INK); a.plot([-190, 175], [-26, -26], color=INK, lw=1.4)
        e = sit.rot(np.array([-88., 11.]), an) if leg else sit.rot(np.array([18., -14.]), an); a.plot([X(t[0]) + 3, X(e[0])], [t[1] - h + 4, e[1] - h], color="#c0392b", lw=1.6, zorder=9); a.text((X(t[0]) + X(e[0])) / 2 + (18 if leg else 0), -15, "thread" if leg else "", ha="center", fontsize=10.5, color="#c0392b")
        b = sit.rot(np.array([80., 24.]), an); a.add_patch(plt.matplotlib.patches.Ellipse((X(b[0]), b[1] - h + 6), 44, 22, angle=an, fc="#f2d16b", ec=INK, lw=1, zorder=10)); a.text(X(b[0]) + 30, b[1] - h + 28, "bag, 130 g", fontsize=10.5, color=INK)
        a.set_title(f"Leg {'out' if leg else 'back'}: about {round(g/5)*5:.0f} g", fontsize=12.5, color=INK); a.set_xlim(-190, 175); a.set_ylim(-30, 118); a.set_aspect("equal"); a.axis("off")
    f.tight_layout(pad=.4); f.savefig(M.HERE + "/../img/table_check.png")
