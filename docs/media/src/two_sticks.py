"""The stills "two_sticks" (docs/media/two_sticks.jpg wide, two_sticks_tall.jpg): two thick sticks on one cord in a garden.
By docs/next_version/anchor_tests/FREE_TRICKS.md: two printed sticks 25 cm apart, exactly in line with the pull, hammered in to the
ring so that only the heads stand out, the cord tight between them (one turn round the front one) and on to a luggage scale.
    python two_sticks.py OUT.png W H SAMPLES [key=value ...]        needs what farm.sh sets up
The stick is the STL that is printed (the name and stop number in its end left out). DRAWN, NOT CALCULATED: soil, grass, scale,
gloved hand, the length of the cord to the scale. The display is blank, there are no numbers. Metres, the pull is toward +x."""
import os, sys, math, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np, bpy
from mathutils import Matrix
import gs_render as R, gs_mats as G, gs_models as D, gs_env as E, film_q as Q
from gs_mats import N, srgb

OPT = dict(a.split("=", 1) for a in sys.argv[5:])
def o(k, d): v = OPT.get(k); return d if v is None else tuple(float(x) for x in v.split(",")) if isinstance(d, tuple) else type(d)(v)

APART = 0.25
UNDER = Q.matrix(100)                                              # a stick that is in: film_q's pose after the last blow
ZC = 0.0215 - 0.0215 + Q.NECK                                      # the groove's height over the ground
HOOK = np.array([0.205, 0.0, 0.019])                               # the scale's hook
XH = HOOK[0] + 0.122                                               # the handle's crossbar


def ground():
    f = E.Field(12, near=(0.85, 0.6), step=0.0016, rough=0.45, flat=[(-0.29, 0.52, -0.035, 0.035, -0.0006, 0.04)])
    f.build(far=40.0); f.crumbs(30000, R=0.75, smax=0.0050, stones=110, straws=480, clear=[(-0.29, 0.55, -0.013, 0.013)])
    for nm in ("crumbs", "stones", "straw"):
        Q.clear_points(bpy.data.objects[nm], lambda x, y: (np.hypot(x, y) < 0.016) | (np.hypot(x + APART, y) < 0.016) | Q.box(x, y, -0.27, 0.22, -0.006, 0.006) | (Q.box(x, y, 0.2, 0.31, -0.027, 0.027) | Q.box(x, y, 0.31, 0.62, -0.05, 0.045)))
    def where(x, y):
        lane = Q.box(x, y, -0.30, 0.55, -0.028, 0.028); front = Q.box(x, y, -0.7, 0.8, -0.8, -0.03)
        w = np.where(lane, 0.05, np.where(front, 0.34, 0.62)) * np.clip((np.hypot(x, y) - 0.018) / 0.02, 0, 1) * np.clip((np.hypot(x + APART, y) - 0.018) / 0.02, 0, 1)
        return np.where(Q.box(x, y, 0.19, 0.335, -0.045, 0.04) | Q.box(x, y, 0.30, 0.66, -0.07, 0.05), 0.0, w)
    f.grass(60000, (-0.8, 0.9, -0.8, 0.6), where, 0.016, 12, 31, "grass_short", 0.6, 1.25, 0.010, 0.0014)
    f.grass(16000, (-2.2, 2.2, -0.2, 2.4), lambda x, y: np.clip((np.hypot(x, y) - 0.5) / 0.3, 0, 1) * ((np.abs(x) > 0.7) | (y > 0.2)), 0.034, 22, 33, "grass_more", 0.7, 1.4, 0.022, 0.0019)
    f.grass(9000, (-6.0, 6.0, -1.5, 8.0), lambda x, y: (np.hypot(x, y) > 2.0) * 0.9, 0.05, 20, 35, "grass_far", 0.8, 1.5, 0.05, 0.004); E.far_grass(6.0); E.horizon(h=7.0, dist=60.0)


def sticks():
    st = Q.stick(); st.data.materials[0] = G.pla("stick_orange", "#ff6a13", 0.40); st.matrix_world = UNDER
    back = st.copy(); D.coll("ACT").objects.link(back); back.matrix_world = Matrix.Translation((-APART, 0, 0)) @ UNDER
    print("head tops %.1f mm over the ground, %.0f mm apart" % ((UNDER @ D.Vector((0, 0, 0.05075))).z * 1000 if hasattr(D, "Vector") else 21.5, APART * 1000), flush=True)


def cord():
    m = G.rope("cord_white", "#e9e3d2"); r = 0.0113; rr = 0.0011; z = ZC
    def line(name, pts): v, f = D.tube(D.resample(np.asarray(pts) * 1000, 1.0), rr * 1000, 9); Q.link(name, v * 0.001, f, m, smooth=80)
    t = np.linspace(0, 2 * math.pi, 120)
    line("loop_back", np.c_[-APART + r * np.cos(t), r * np.sin(t), z + 0.0004 * np.sin(t)])                              # tied round the back one
    line("between", np.c_[np.linspace(-APART + r, -r, 120), np.zeros(120), np.full(120, z)])
    t = np.linspace(math.pi, 4 * math.pi, 200); u = (t - math.pi) / (3 * math.pi)
    line("turn_front", np.c_[r * np.cos(t), -r * np.sin(t), z - 0.0012 + 0.0026 * u])                                    # one turn and a half round the front one
    a = np.array([r, 0.0, z + 0.0014]); line("pull", a + np.linspace(0, 1, 200)[:, None] * (HOOK + [0.0035, 0, 0] - a))
    for name, c, s in (("knot_back", np.array([-APART + r + 0.004, 0, z]), 0.0), ("knot_hook", HOOK - [0.006, 0, 0.0004], 1.7)):
        k = np.linspace(0, 6 * math.pi, 100); line(name, c + np.stack([(k / (6 * math.pi) - 0.5) * 0.007, 0.0021 * np.cos(k + s), 0.0021 * np.sin(k + s)], 1))


def scale():
    """a luggage scale with a crossbar handle, lying level; its display is dark and empty"""
    grey = G.plain("q_grey", "#3a3f45", 0.38, 0.5); steel = G.M("steel"); x, z = HOOK[0], HOOK[2]
    def box(name, lo, hi, m, bev): return Q.rounded(name, (x + lo[0], lo[1], z + lo[2]), (x + hi[0], hi[1], z + hi[2]), m, bev)
    box("s_body", (0.016, -0.025, -0.011), (0.100, 0.025, 0.011), grey, 0.008)
    box("s_frame", (0.032, -0.016, 0.0105), (0.080, 0.016, 0.0122), G.plain("s_ink", "#101011", 0.5), 0.0012)
    box("s_glass", (0.036, -0.012, 0.0120), (0.076, 0.012, 0.0126), G.plain("s_lcd", "#7d8d7c", 0.10, 0.6, coat=1.0), 0.0004)
    box("s_key", (0.087, -0.006, 0.0105), (0.095, 0.006, 0.0124), G.plain("s_key", "#c9ccd0", 0.4), 0.0018)
    a = np.linspace(-0.5 * math.pi, 1.3 * math.pi, 60); v, f = D.tube(np.c_[x + 0.0075 + 0.008 * np.cos(a + math.pi), 0.0064 * np.sin(a + math.pi), np.full(60, z)] * 1000, 1.6, 10); Q.link("s_hook", v * 0.001, f, steel, smooth=80)
    Q.cyl("s_neck", (x + 0.013, 0, z), (x + 0.018, 0, z), 0.0036, steel)
    for s in (-1, 1): Q.cyl("s_arm", (x + 0.098, s * 0.012, z), (XH, s * 0.030, z), 0.0036, grey)
    Q.cyl("s_bar", (XH, -0.046, z), (XH, 0.046, z), 0.0065, grey)


def fuse(name, chains, mat, voxel=0.0013, smooth=6):
    """chains of (point, radius) in metres, made into one soft skin"""
    V, F, n = [], [], 0; iv, iff = E.ico(3, 1, 0.0, 1.0)
    iv = iv / np.linalg.norm(iv, axis=1)[:, None]
    for ch in chains:
        for (p, a), (q, b) in zip(ch[:-1], ch[1:]):
            p, q = np.array(p), np.array(q); k = max(2, int(np.linalg.norm(q - p) / (0.22 * min(a, b))) + 1)
            for u in np.linspace(0, 1, k):
                V.append(iv * (a + (b - a) * u) + p + (q - p) * u); F.extend((iff + n).tolist()); n += len(iv)
    ob = Q.link(name, np.vstack(V), F, mat, smooth=60)
    md = ob.modifiers.new("remesh", "REMESH"); md.mode = "VOXEL"; md.voxel_size = voxel; md.use_smooth_shade = True
    sm = ob.modifiers.new("smooth", "SMOOTH"); sm.factor = 0.6; sm.iterations = smooth
    return ob


def knit(name, col, pitch, depth):
    n = N(name); p = n.mm(); g = n.voro(p, pitch, "F1"); f = n.noise(p, 2.2, 3.0, 0.7)
    c = n.mix(n.mul(f, 0.7), srgb(col), tuple(x * 0.55 for x in srgb(col)[:3]) + (1,))
    return n.finish(n.bsdf(base=c, rough=0.92, spec=0.12, sheen=0.5, normal=n.bump(n.add(n.mul(g, -1.0), n.mul(f, 0.4)), depth, 1.0)))


def hand():
    """a right hand in a work glove round the crossbar, palm down, the arm going out of the picture to +x"""
    glove = knit("glove", "#565b63", 0.62, 0.0006); coat = knit("coat", "#2c2e33", 0.9, 0.0003); sleeve = knit("sleeve", "#33513c", 0.35, 0.0009)
    z = HOOK[2]; fingers = []; tips = []
    for y, s, r in ((-0.031, 0.93, 0.0098), (-0.0105, 1.0, 0.0105), (0.0105, 0.97, 0.0102), (0.030, 0.84, 0.0088)):
        mcp = (XH + 0.020, y * 1.04, z + 0.021 * s); pip = (XH - 0.009 * s, y, z + 0.017); dip = (XH - 0.0155 * s, y * 0.98, z - 0.004); tip = (XH - 0.001, y * 0.96, z - 0.0145)
        fingers.append([(mcp, r * 1.12), (pip, r), (dip, r * 0.93), (tip, r * 0.80)])
    wrist = (XH + 0.098, 0.006, z + 0.022)
    palm = [[((XH + 0.020, y, z + 0.019), 0.0125), (wrist, 0.019)] for y in (-0.032, -0.011, 0.011, 0.031)]
    thumb = [[((XH + 0.078, -0.022, z + 0.015), 0.017), ((XH + 0.043, -0.047, z + 0.004), 0.0125), ((XH + 0.016, -0.052, z - 0.004), 0.0108), ((XH - 0.002, -0.044, z - 0.009), 0.0090)]]
    fuse("glove", fingers + palm + thumb + [[(wrist, 0.027), ((XH + 0.135, 0.008, z + 0.028), 0.028)]], glove)
    fuse("glove_tips", [[c[1], c[2], c[3]] and [((np.array(c[2][0]) + np.array(c[3][0])) / 2, c[2][1] + 0.0006), (c[3][0], c[3][1] + 0.0007)] for c in fingers + thumb], coat)
    fuse("cuff", [[((XH + 0.128, 0.008, z + 0.027), 0.0305), ((XH + 0.158, 0.010, z + 0.031), 0.031)]], coat)
    fuse("sleeve", [[((XH + 0.170, 0.011, z + 0.034), 0.036), ((XH + 0.30, 0.02, z + 0.062), 0.043), ((XH + 0.55, 0.035, z + 0.15), 0.052), ((XH + 0.80, 0.05, z + 0.30), 0.06)]], sleeve, voxel=0.003)


def main():
    out, w, h, spp = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]); t = time.time()
    G.OPT["layers"] = 1.0; G.OPT["bevel_samples"] = 4; R.clean(); R.setup(w, h, spp, threads=int(o("threads", os.cpu_count())), exposure=o("ev", 0.45), noise=0.012)
    ground(); sticks(); cord(); scale(); hand()
    tall = h > w
    E.sun_sky(o("az", 222.0 if not tall else 250.0), o("el", 19.0), o("sun", 4.4), o("sky", 1.1))
    cam = o("cam", (-0.80, -0.50, 0.50) if tall else (-0.09, -0.80, 0.37)); tgt = o("tgt", (0.028, 0.014, -0.005) if tall else (0.048, -0.005, 0.01))
    E.camera(cam, tgt, o("lens", 50.0 if tall else 46.0), o("f", 8.0), focus=o("focus", (-0.12, 0.0, 0.015) if tall else (0.0, -0.012, 0.015)))
    bpy.context.scene.cycles.use_light_tree = False; print("built in %.0f s" % (time.time() - t), flush=True); R.render(out)


if __name__ == "__main__": main()
