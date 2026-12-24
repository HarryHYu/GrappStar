"""The still "finger_on_line_end": the 140 g scoop set down on nose and line end, one gloved finger on top of the line end, the other gloved hand half a metre in
front drawing the cord low over the sand (docs/next_version/scoop_grains/FALL_BACK.md: finger on top, never in a loop of the cord, never in front of the nose).
    python finger.py OUT.png W H SAMPLES [key=value ...]        (cam=x,y,z tgt=x,y,z lens= f= az= el= sun= ev= threads=)
    wide:  python finger.py wide.png 3840 2160 128      tall:  python finger.py tall.png 2160 3840 128
Real: the scoop (docs/next_version/scoop_edge/middle_scoop_sharp.stl), its coins (scoop_tips/COINS.md), the pose on nose and line end. DRAWN, NOT TESTED: the gloves,
the sand, everything else. Metres. The pull goes toward -x, the line end is at x = 0."""
import os, sys, math, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np, bpy, bmesh
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
import gs_render as R, gs_mats as G, gs_models as D, gs_env as E, scoopcut as K, beach as B, scoop_edge as SE
from gs_mats import N, srgb
from gs_models import mesh, obj

o = B.o
V0, F0 = B.scoop_mesh()                                            # (towards the nose, across, up from the blade), mm
EYE0 = np.array([B.data.d["eye"][0], 0.0, B.data.d["eye"][1]])
noise = E.Field(31, rough=1.0)


def turned(p, a):
    p = np.atleast_2d(p); c, s = math.cos(a), math.sin(a); return np.c_[p[:, 0] * c - p[:, 2] * s, p[:, 1], p[:, 0] * s + p[:, 2] * c]


def rest_angle():
    """turned about the cross axis until the nose and the line end both touch the ground"""
    nose, end = V0[V0[:, 0] < B.TIP - B.HINGE + 2.0], V0[V0[:, 0] > EYE0[0] - 12.0]
    lo, hi = -1.2, 1.2
    for _ in range(60):
        m = (lo + hi) / 2; d = turned(end, m)[:, 2].min() - turned(nose, m)[:, 2].min(); lo, hi = (lo, m) if d > 0 else (m, hi)
    return m


ANG = rest_angle()
_e = turned(EYE0, ANG)[0]; _low = turned(V0, ANG)[:, 2].min(); SINK = 3.0


def world(p):
    q = turned(p, ANG); return np.c_[-(q[:, 0] - _e[0]), q[:, 1], q[:, 2] - _low - SINK] / 1000.0


SE.world = world                                                   # so that the coins on the blade sit on this scoop
EYE = world(EYE0)[0]
HAND_AT = np.array([-0.46, 0.012, 0.024])                          # where the drawing hand holds the cord


def height(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float); a = noise._s(noise.a, x, y, noise.dx); b = noise._s(noise.b, x, y, noise.dx); c = noise._s(noise.c, x, y, noise.dx)
    ph = (x * 0.8 - y * 0.6) / 0.11 * 6.283 + 2.0 * noise._s(noise.a2, x * 8, y * 8, 0.02); u = (ph / 6.283) % 1.0; rip = np.where(u < 0.7, u / 0.7, (1 - u) / 0.3) - 0.5
    near = np.clip(1.3 - np.hypot(x + 0.22, y / 0.7) / 0.42, 0, 1)                                   # smoothed by hand where the test is made
    far = np.clip((np.hypot(x, y) - 0.8) / 1.5, 0, 1); return 0.0012 * a + 0.0005 * b + 0.00018 * c + rip * 0.006 * (1 - near) + far * 0.02 * noise._s(noise.a2, x * 2, y * 2, 0.02)


def ground():
    X = E.graded(-0.22, 0.0016, 0.45, 16.0, 1.06); Y = E.graded(0.0, 0.0016, 0.32, 16.0, 1.06); gx, gy = np.meshgrid(X, Y); Z = height(gx, gy); n, m = len(X), len(Y); v = np.c_[gx.ravel(), gy.ravel(), Z.ravel()]
    i = np.arange(m - 1)[:, None] * n + np.arange(n - 1)[None]; F = np.stack([i, i + 1, i + n + 1, i + n], -1).reshape(-1, 4); me = mesh("ground", v, F, B.sand_mat(), smooth=0); me.shade_smooth(); me.attributes.new("moist", "FLOAT", "POINT"); obj("ground", me, "ENV")
    r = np.random.default_rng(4); mat = K.sand_mat("dry_grain", "grain")
    def place(name, k, lo, hi, p, pal, sink, sub, rad, centre=(-0.22, 0.0)):
        th = r.uniform(0, 6.283, k); d = rad * r.random(k) ** 0.85; x, y = centre[0] + d * np.cos(th), centre[1] + d * np.sin(th); u = r.random(k); q = 1 - p; sz = (lo ** q + u * (hi ** q - lo ** q)) ** (1 / q)
        keep = ~((np.abs(y) < 0.075) & (x > -0.02) & (x < 0.20) & (sz > 0.002)); x, y, sz = x[keep], y[keep], sz[keep]; n = len(x); st = K.Stones(name, n, mat, r, sub=sub)
        st.tone(np.clip(np.array([K.rgb(h) for h in pal])[r.integers(0, len(pal), n)] * r.uniform(0.85, 1.12, n)[:, None], 0, 0.95)); st.set(np.c_[x, y, height(x, y) + sz * r.uniform(*sink, n)], sz)
    pal = ("#d3b688", "#ddc69c", "#c4a577", "#e9dab8", "#b08f62", "#8a6c4a")
    place("grains", 420000, 0.0002, 0.0008, 3.3, pal, (-0.3, 0.4), 1, 0.85); place("grains_far", 90000, 0.0005, 0.0016, 3.2, pal[:4], (-0.4, 0.2), 1, 2.8)
    place("shells", 160, 0.002, 0.006, 2.6, ("#efe6d6", "#e3cdb8", "#c99a80"), (-0.25, 0.05), 1, 1.0)


def scoop():
    a = math.radians(14.0); parts = [obj("scoop", mesh("scoop", world(V0), F0, G.tpu("scoop", "#ff6a13"), smooth=30), "SCOOP")]
    cv, cf = B.data.d["coins_v"].astype(float), B.data.d["coins_f"]; coin = G.metal("coin", (0.78, 0.60, 0.34, 1), 0.34, 0.2, (0, 0, 0), dirt=False, scale=0.1)
    for side in (1, -1): parts.append(obj("coins", mesh("coins", world(cv * [1, side, 1]), cf if side < 0 else cf[:, ::-1], coin, smooth=30), "SCOOP"))
    parts += SE.blade_coins(BVHTree.FromPolygons(V0.tolist(), F0.tolist()), coin)
    bpy.data.materials["tape"].node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 0.28        # seen this flat it would look like card
    for q in parts: q["print_up"] = (-math.cos(a), 0.0, math.sin(a)); q["dirt"] = 0.0; q["dirt_z"] = -1.0


# ------------------------------------------------------------------------------------------------ gloves
def knit(name, col, rough=0.85, scale=0.55):
    n = N(name); p = n.mm(); w = n.voro(p, scale, "SMOOTH_F1"); g = n.noise(p, 0.09, 4.0, 0.6); f = n.noise(p, 2.2, 3.0, 0.7)
    c = n.mix(n.mul(g, 0.55), srgb(col), tuple(x * 0.6 for x in srgb(col)[:3]) + (1,)); c = n.mix(n.mul(n.remap(f, 0.45, 0.7), 0.35), c, tuple(min(1, x * 1.5 + 0.02) for x in srgb(col)[:3]) + (1,))
    return n.finish(n.bsdf(base=c, rough=rough, spec=0.2, sheen=0.5, normal=n.bump(n.add(n.mul(w, -1.0), n.mul(f, 0.4)), 0.00055, 1.0)))


def capsules(name, chains, mat, voxel=1.3, smooth=6):
    """a soft solid: balls along each chain [(point, radius), ...] (mm), melted into one skin"""
    bm = bmesh.new()
    for chain in chains:
        for (p, r), (q, s) in zip(chain, chain[1:]):
            p, q = np.array(p, float), np.array(q, float); n = max(2, int(np.linalg.norm(q - p) / (0.22 * min(r, s))) + 1)
            for k in range(n + 1):
                t = k / n; bmesh.ops.create_icosphere(bm, subdivisions=2, radius=r + (s - r) * t, matrix=Matrix.Translation(Vector(p + (q - p) * t)))
    bm.verts.ensure_lookup_table(); bm.verts.index_update(); v = np.array([x.co[:] for x in bm.verts]); f = [[x.index for x in g.verts] for g in bm.faces]; bm.free()
    ob = obj(name, mesh(name, v * D.MM, f, mat, smooth=0), "HAND")
    md = ob.modifiers.new("melt", "REMESH"); md.mode = "VOXEL"; md.voxel_size = voxel * 0.001; md.use_smooth_shade = True
    sm = ob.modifiers.new("soft", "SMOOTH"); sm.factor = 0.6; sm.iterations = smooth
    return ob


def coated(part):
    """the dipped palm and finger tips of a work glove: the same shape a little larger, only on the palm side"""
    return [[(p, r) for p, r in part]]


def glove(kind, anchor_local, anchor_world, fingers_to, back_up, left=False):
    """a right hand (left: its mirror image) in a work glove, mm: x along the fingers, y to the thumb, z out of its back. anchor_local lands on anchor_world (m); the fingers point to
    fingers_to, the back of the hand towards back_up"""
    ys, rs, ls = (27.0, 9.0, -9.5, -27.0), (10.6, 11.0, 10.4, 9.2), (1.0, 1.08, 1.02, 0.85); ch = []
    for k, (y, r, l) in enumerate(zip(ys, rs, ls)):
        root, knuckle = (8.0, y * 0.55, 0.0), (86.0, y, 2.0 - abs(y) * 0.06)
        if kind == "point" and k == 0: ch.append([(root, 19.0), (knuckle, r + 2.0), ((121, y, -5), r + 0.4), ((145, y, -17), r - 0.6), ((162, y, -32), r - 1.6)])
        elif kind == "point": ch.append([(root, 19.0), (knuckle, r + 2.0), ((106, y * 0.98, -22 - 2 * k), r + 0.3), ((88, y * 0.95, -38 - 2 * k), r - 0.5), ((70, y * 0.93, -34 - 2 * k), r - 1.3)])
        else: ch.append([(root, 19.0), (knuckle, r + 2.0), ((108, y * 0.98, -16), r + 0.3), ((96, y * 0.95, -38), r - 0.5), ((74, y * 0.93, -36), r - 1.2)])
    thumb = [((10, 18, -6), 19.0), ((42, 40, -14), 15.0), ((68, 46, -26), 12.5), ((90, 40, -36), 10.5)] if kind == "point" else [((10, 18, -6), 19.0), ((44, 40, -16), 15.0), ((74, 38, -34), 12.5), ((96, 26, -40), 10.5)]
    palm = [[((4, -14, 0), 22), ((70, -20, 0), 17)], [((4, 12, 0), 22), ((70, 20, 0), 17)], [((20, 0, -4), 24), ((66, 0, -1), 20)], [((-34, 0, 0), 27), ((12, 0, 0), 29)]]
    skin = capsules("glove", ch + [thumb] + palm, knit("glove_knit", "#7f8488"))
    # the coating on the finger tips and the palm: darker, a hair thicker, on the side that grips
    tips = []
    for c in ch + [thumb]: tips.append([((c[-2][0][0], c[-2][0][1], c[-2][0][2] - 1.4), c[-2][1] - 0.2), ((c[-1][0][0], c[-1][0][1], c[-1][0][2] - 1.0), c[-1][1] + 0.25)])
    dark = knit("glove_coat", "#2a2d31", 0.6, 0.9)
    coat = capsules("coat", tips + [[((34, -14, -9), 15), ((72, -12, -8), 13)], [((34, 12, -9), 15), ((72, 14, -8), 13)]], dark)
    cuff = capsules("cuff", [[((-66, 0, 0), 27.5), ((-34, 0, 0), 28.6)]], knit("cuff_knit", "#c9641e", 0.9, 0.9), 1.5, 3)
    ridge = []
    for x in (-60, -52, -44):
        t = np.linspace(0, 2 * math.pi, 90); v, f = D.tube(np.c_[np.full(90, x), 27.6 * np.cos(t), 27.6 * np.sin(t)], 1.6, 8); ridge.append(obj("rib", mesh("rib", v * D.MM, f, knit("cuff_knit2", "#a94f14", 0.9, 1.0), smooth=80), "HAND"))
    sleeve = capsules("sleeve", [[((-62, 0, 1), 33), ((-150, 0, 6), 40), ((-420, 0, 45), 50)]], knit("sleeve_cloth", "#2c3a4c", 0.95, 0.35), 3.0, 4)
    X = np.array(fingers_to, float); X /= np.linalg.norm(X); Z = np.array(back_up, float); Z -= X * (X @ Z); Z /= np.linalg.norm(Z); Yv = np.cross(Z, X) * (-1.0 if left else 1.0)
    M_ = np.eye(4); M_[:3, :3] = np.c_[X, Yv, Z]; M_[:3, 3] = np.array(anchor_world) - M_[:3, :3] @ (np.array(anchor_local) / 1000.0)
    for ob in [skin, coat, cuff, sleeve] + ridge: ob.matrix_world = Matrix(M_.tolist())


def cord():
    m = G.rope("cord", B.CORD); e = EYE; a = np.array(HAND_AT)
    path = [e + np.array([-0.002, 0, 0.0]), e + (a - e) * 0.25 + [0, 0.004, -0.004], e + (a - e) * 0.6 + [0, -0.003, -0.002], a + [0.045, 0, -0.001], a, a + [-0.04, 0, -0.002]]
    tail = [a + [-0.04, 0, -0.002], a + [-0.085, -0.004, -0.017], a + [-0.14, -0.016, -0.022], a + [-0.24, -0.02, -0.0228], a + [-0.45, 0.02, -0.023], a + [-1.1, 0.0, -0.023]]
    P = np.array(path + tail[1:]); P = D.resample(D.smooth_path(P * 1000, 14), 1.0); P[:, 2] = np.maximum(P[:, 2], height(P[:, 0] / 1000, P[:, 1] / 1000) * 1000 + 1.3); D.line_obj("cord", P, "SCOOP", 1.6, m=m)
    w = 0.0052; pts = ((0, 0), (0, -w), (0.0035, -w - 0.0003), (0.0065, -w * 0.7), (0.009, 0), (0.0065, w * 0.7), (0.0035, w + 0.0003), (0, w), (0, 0)); q = (a - e) / np.linalg.norm(a - e)
    D.line_obj("loop", D.smooth_path(np.array([e + q * x + np.array([0, 1.0, 0]) * y for x, y in pts]) * 1000, 6), "SCOOP", 1.4, m=m)


def main():
    out, w, h, spp = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]); t = time.time(); tall = h > w
    CAM = np.array(o("cam", (-1.20, -0.42, 0.82) if tall else (-0.45, -1.00, 0.50))); TGT = np.array(o("tgt", (-0.19, 0.035, 0.035) if tall else (-0.165, 0.02, 0.055)))
    fwd = (TGT - CAM)[:2] / np.linalg.norm((TGT - CAM)[:2]); right = np.array([fwd[1], -fwd[0]])
    G.OPT["layers"] = 1.0; G.OPT["bevel_samples"] = 4; R.clean(); R.setup(w, h, spp, threads=int(o("threads", os.cpu_count())), exposure=o("ev", -0.15), noise=0.012)
    ground(); scoop(); cord()
    top = world(V0[V0[:, 0] > EYE0[0] - 6.0])[:, 2].max()
    # one finger rests on top of the line end; it comes from the far side, so that nothing is hidden and it is never in front of the nose or in the loop
    glove("point", (163, 27, -41.5), (EYE[0] + 0.010, 0.0, top), o("d1", (0.10, -0.80, -0.55)), o("u1", (0.0, 0.40, 1.0)), left=True)
    # the other hand draws the cord, low over the sand: the cord runs through the closed fingers
    glove("grip", (88, 8, -22), HAND_AT, o("d2", (-0.05, -1.0, -0.14)), o("u2", (0.0, 0.05, 1.0)))
    az = math.degrees(math.atan2(-right[1] - 0.5 * fwd[1], -right[0] - 0.5 * fwd[0])) % 360
    E.sun_sky(o("az", float(az)), o("el", 19.0), o("sun", 4.4), o("skyk", 1.0))
    E.camera(tuple(CAM), tuple(TGT), o("lens", 56.0 if tall else 52.0), o("f", 8.0), focus=o("focus", (-0.14, -0.01, 0.03)))
    bpy.context.scene.cycles.use_light_tree = False; print("built in %.0f s; scoop turned %.1f degrees, line end top %.0f mm, rear bar %.0f mm" % (time.time() - t, math.degrees(ANG), top * 1000, world(V0)[:, 2].max() * 1000), flush=True); R.render(out)


if __name__ == "__main__": main()
