"""two_mornings (and two_mornings_tall): after the twelve rounds. A bench beside the garden bed in the early sun: the sheet on a
hard board with its boxes empty, the luggage scale with a blank screen, the three pieces of the first plate cleaned and in a row
(two blue, the middle stick grey, as GARDEN_PULL_TEST.pdf has them), a glass of water, a pencil. No people, no words, no numbers.
The soil, the light, the scale and the wood follow the still garden_pull (render/helper-18, shots.py). shots.py takes it in by
register(). Sizes in mm unless said; the bench top is BH metres above the ground."""
import os, math
import numpy as np, bpy
from mathutils import Matrix
import gs_mats as G, gs_models as D, gs_env as E
from gs_mats import M, N, srgb

BH = 0.34                                            # m, the top of the bench
STL = os.path.join(D.REPO, "docs", "next_version", "anchor_tests", "stl")


class Settled(E.Field):
    """loam that has settled: nearly level (ground = 0) inside work = [(x0, x1, y0, y1, how much is left of the lumps)]"""
    work = ()
    def z(s, x, y, micro=True):
        h = super().z(x, y, micro); x, y = np.asarray(x, float), np.asarray(y, float)
        for x0, x1, y0, y1, k in s.work: d = np.maximum(np.maximum(x0 - x, x - x1), np.maximum(y0 - y, y - y1)); w = np.clip(1 - d / 0.035, 0, 1); w = w * w * (3 - 2 * w); h = h * (1 - w) + (-0.0004 + k * np.clip(h, -0.004, 0.004)) * w
        return h


def wood_mat(name="plank", dark=1.0):
    n = N(name); p = n.mm(); q = n.vm("MULTIPLY", p, (0.12, 1.0, 1.0)); a = n.noise(q, 0.12, 4.0, 0.65); f = n.noise(n.vm("MULTIPLY", p, (0.04, 1.0, 1.0)), 1.1, 3.0, 0.6); d = n.noise(p, 0.05, 3.0, 0.6)
    k = lambda h: tuple(c * dark for c in srgb(h)[:3]) + (1,)
    c = n.ramp(n.add(n.mul(a, 0.65), n.mul(f, 0.4)), [(0.38, k("#8a6238")), (0.52, k("#b98e5a")), (0.66, k("#d2ac77"))]); c = n.mix(n.remap(d, 0.55, 0.75, 0.0, 0.45), c, k("#6b5238"))
    return n.finish(n.bsdf(base=c, rough=0.68, spec=0.3, normal=n.bump(f, 0.00012, 0.8)))


def place(objs, x, y, yaw=0.0, z=None):
    """things built round (0, 0) with their underside at z = 0, put on the bench at (x, y) metres"""
    for o in objs: o.matrix_world = Matrix.Translation((x, y, BH if z is None else z)) @ Matrix.Rotation(yaw, 4, "Z") @ o.matrix_world


def bench(x0, x1, y0, y1, along_x=True):
    b = D.Build(); w = wood_mat("bench", 0.72); leg = wood_mat("leg", 0.55); top = BH * 1000; gap = 5.0
    X0, X1, Y0, Y1 = x0 * 1000, x1 * 1000, y0 * 1000, y1 * 1000
    if along_x:
        d = (Y1 - Y0 - 2 * gap) / 3
        for k in range(3): b.box((X0, Y0 + k * (d + gap), top - 34), (X1, Y0 + k * (d + gap) + d, top), w, 3.0, 3)
    else:
        d = (X1 - X0 - 2 * gap) / 3
        for k in range(3): b.box((X0 + k * (d + gap), Y0, top - 34), (X0 + k * (d + gap) + d, Y1, top), w, 3.0, 3)
    for x in (X0 + 45, X1 - 90):
        for y in (Y0 + 30, Y1 - 75): b.box((x, y, -15), (x + 45, y + 45, top - 34), leg, 3.0, 2)
    for x in (X0 + 45, X1 - 90): b.box((x + 8, Y0 + 40, top - 84), (x + 37, Y1 - 40, top - 34), leg, 2.0, 2)
    b.make("bench", "BASE")


def sheet():
    """the form on its hard board: twelve rounds down, three pieces across, every box empty. 210 x 297"""
    b = D.Build(); b.box((-116, -163, 0), (116, 163, 4.0), wood_mat("clip", 0.45), 2.0, 2)
    paper = G.plain("form", (0.62, 0.60, 0.54, 1), 0.8, 0.15, tex=4.0, bev=0.0); ink = G.plain("form_ink", (0.015, 0.017, 0.02, 1), 0.6, 0.2, bev=0.0)
    b.box((-105, -148.5, 4.0), (105, 148.5, 4.5), paper, 0.1, 1)
    line = lambda x0, y0, x1, y1, w=0.75: b.box((x0 - w / 2, y0 - w / 2, 4.45), (x1 + w / 2, y1 + w / 2, 4.62), ink, 0.02, 1)
    xs = [-92, -64, -12, 40, 92]; ys = [106 - 18.5 * k for k in range(13)]
    for x in xs: line(x, ys[-1], x, ys[0] + 16)
    for y in ys + [ys[0] + 16]: line(xs[0], y, xs[-1], y)
    for y in ys[1:]:                                                                  # a small square in each row for the round's number, left empty
        line(-85, y + 4.5, -71, y + 4.5, 0.5); line(-85, y + 14, -71, y + 14, 0.5); line(-85, y + 4.5, -85, y + 14, 0.5); line(-71, y + 4.5, -71, y + 14, 0.5)
    line(-92, 133, -20, 133, 0.6); line(8, 133, 92, 133, 0.6); line(-92, -130, 92, -130, 0.6)                     # lines to write on
    clip = G.plain("clip_metal", (0.55, 0.56, 0.58, 1), 0.3, metal_=1.0); b.box((-34, 143, 4.5), (34, 160, 10), clip, 2.5, 3); b.cyl((-30, 156, 10), (30, 156, 10), 3.2, clip)
    return [b.make("sheet", "BASE")]


def pencil():
    a, b = np.array([-80.0, 0.0, 3.4]), np.array([70.0, 0.0, 3.4]); d = (b - a) / np.linalg.norm(b - a)
    v, f = D.tube(np.array([a, (a + b) / 2, b]), 3.9, 6); o = [D.obj("pencil", D.mesh("pencil", v * D.MM, f, G.plain("lacquer", "#c89b12", 0.28, 0.5, coat=0.5), smooth=0), "BASE")]
    k = D.Build(); cedar = G.plain("cedar", "#c9966a", 0.7, tex=3.0); lead = G.plain("graphite", (0.03, 0.03, 0.033, 1), 0.35, metal_=0.6)
    k.cyl(tuple(b), tuple(b + d * 10), 3.5, cedar, r2=1.1); k.cyl(tuple(b + d * 10), tuple(b + d * 14), 1.1, lead, r2=0.15); k.cyl(tuple(a - d * 0.3), tuple(a + d * 0.3), 3.6, cedar); o.append(k.make("pencil_tip", "BASE"))
    return o


def piece(name, col, turn):
    """a test piece from its print file, lying on its side, its middle at (0, 0), the point towards -y; the name in the head's end covered"""
    a = np.fromfile(os.path.join(STL, name + ".stl"), np.dtype([("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")]), offset=84)
    v, i = np.unique(a["v"].reshape(-1, 3), axis=0, return_inverse=True); v = v.astype(float); L = v[:, 2].max(); me = D.mesh(name, v * D.MM, np.asarray(i).reshape(-1, 3), col, smooth=20); o = D.obj(name, me, "BASE")
    top = v[v[:, 2] < 0.05]; rad = float(np.hypot(top[:, 0], top[:, 1]).max())
    cap = D.Build(); cap.cyl((0, 0, -0.03), (0, 0, 0.8), rad - 0.1, col, seg=96); c = cap.make(name + "_cap", "BASE")
    R = float(np.hypot(v[:, 0], v[:, 1]).max())
    X = Matrix.Translation((0, 0, R * D.MM)) @ Matrix.Rotation(-math.pi / 2, 4, "X") @ Matrix.Translation((0, 0, -L / 2 * D.MM)) @ Matrix.Rotation(turn, 4, "Z")
    o.matrix_world = X; c.matrix_world = X; return [o, c]


def scale_thing():
    """the luggage scale as in garden_pull, round its middle, lying flat: hook towards -x"""
    steel = M("zinc"); shell = G.plain("scale_shell", (0.020, 0.021, 0.024, 1), 0.33, 0.5, bev=0.001); web = G.plain("webbing", (0.012, 0.012, 0.014, 1), 0.8, 0.3, tex=5.0, sheen=0.3); out = []
    sc = D.Build(); sc.box((-52, -21, 0), (52, 21, 22), shell, 7.0, 4); sc.box((-30, -15.5, 21.8), (26, 15.5, 22.5), G.plain("bezel", (0.30, 0.31, 0.32, 1), 0.3, metal_=0.8), 0.3, 2)
    sc.box((-27, -13, 22.3), (23, 13, 22.8), G.plain("lcd_blank", "#8d9d86", 0.12, 0.6, tex=0.0), 0.2, 1); sc.cyl((39, 0, 21.5), (39, 0, 23.6), 6.0, G.plain("button", (0.05, 0.05, 0.055, 1), 0.45))
    sc.box((-72, -7, 6), (-51, 7, 8.0), web, 0.6, 1); out.append(sc.make("scale", "BASE"))
    arc = [(-96 - 7 * math.sin(q), 7 * math.cos(q), 2.0) for q in np.linspace(0, math.pi, 24)]
    path = np.array([(-78, 0, 6.5), (-85, 1.5, 3.0), (-92, 6, 2.0)] + arc + [(-91, -7, 2.0), (-84, -6.4, 2.0)], float); v, f = D.tube(D.resample(path, 1.0), 1.8, 14); out.append(D.obj("hook", D.mesh("hook", v * D.MM, f, steel, smooth=60), "BASE"))
    e = np.linspace(0, 2 * math.pi, 40); v, f = D.tube(np.c_[-75 + 4.5 * np.cos(e), 4.5 * np.sin(e), np.full(40, 6.8)], 1.6, 10); out.append(D.obj("eye", D.mesh("eye", v * D.MM, f, steel, smooth=60), "BASE"))
    e = np.linspace(-math.pi * 0.5, math.pi * 0.5, 30); v, f = D.tube(D.resample(np.r_[[[47, -13, 4.0]], np.c_[72 + 15 * np.cos(e), 13 * np.sin(e), np.full(30, 4.0)], [[47, 13, 4.0]]], 2.0), 3.0, 12); out.append(D.obj("handle", D.mesh("handle", v * D.MM, f, web, smooth=60), "BASE"))
    return out


def lathe(name, profile, m, seg=96):
    """profile [(r, z), ...] in mm, turned round the z axis"""
    a = np.linspace(0, 2 * math.pi, seg, endpoint=False); V = np.array([(r * math.cos(t), r * math.sin(t), z) for r, z in profile for t in a])
    F = [[j * seg + i, j * seg + (i + 1) % seg, (j + 1) * seg + (i + 1) % seg, (j + 1) * seg + i] for j in range(len(profile) - 1) for i in range(seg)]
    return D.obj(name, D.mesh(name, V * D.MM, F, m, smooth=40), "BASE")


def clear_mat(name, ior, col):
    n = N(name); return n.finish(n.bsdf(base=col, rough=0.01, spec=0.5, ior=ior, trans=1.0))


def glass_of_water():
    g = lathe("glass", [(0.01, 0), (31, 0), (33, 3), (37.5, 108), (37.0, 110), (35.8, 108), (31.5, 9), (29, 7.5), (0.01, 7.5)], clear_mat("glass_wall", 1.06, (0.97, 0.99, 0.98, 1)))
    w = lathe("water", [(0.01, 7.6), (28.9, 7.6), (31.4, 9.1), (34.55, 80), (33.8, 79.6), (0.01, 79.6)], clear_mat("water", 1.12, (0.93, 0.98, 1.0, 1)))     # in glass: the step from glass to water is small
    e = np.linspace(0, 2 * math.pi, 120); v, f = D.tube(np.c_[36.4 * np.cos(e), 36.4 * np.sin(e), np.full(120, 109.3)], 0.9, 10)
    lip = D.obj("lip", D.mesh("lip", v * D.MM, f, clear_mat("glass_lip", 1.45, (0.97, 0.99, 0.98, 1)), smooth=60), "BASE")
    for o in (g, w, lip): o.visible_shadow = False
    return [g, w, lip]


def scene(tall):
    c = bpy.context.scene.cycles; c.max_bounces, c.transmission_bounces, c.transparent_max_bounces = 20, 20, 24                # a glass of water is eight surfaces
    blue = G.pla("pla_blue", "#2f5f9e", 0.42); grey = G.pla("pla_grey", "#73767b", 0.42)
    pieces = [piece("thick_stick", blue, 0.6), piece("long_screw", blue, 0.0), piece("middle_stick", grey, 0.6)]
    if not tall:
        bench(-0.46, 0.46, -0.19, 0.19, True)
        place(sheet(), -0.085, -0.004, 0.05); place(pencil(), -0.062, -0.075, 1.15, BH + 0.0046)
        for k, p in enumerate(pieces): place(p, 0.070 + 0.062 * k, -0.035, 0.0)
        place(scale_thing(), 0.215, 0.098, -0.12); place(glass_of_water(), -0.248, 0.045)
    else:
        bench(-0.20, 0.20, -0.36, 0.42, False)
        place(sheet(), -0.022, -0.135, 0.06); place(pencil(), 0.0, -0.205, 0.95, BH + 0.0046)
        for k, p in enumerate(pieces): place(p, -0.112 + 0.062 * k, 0.105, 0.0)
        place(scale_thing(), 0.008, 0.245, -0.10); place(glass_of_water(), 0.112, 0.085)
    # the bed beside the bench: settled loam, the twigs that marked the places, short grass round it
    f = Settled(11, near=(0.9, 0.9), step=0.0022, rough=0.9); f.work = [(-0.45, 0.45, 0.45, 0.85, 0.5)]; f.build(); f.crumbs(int(52000), R=1.1, smin=0.0008, smax=0.0060, stones=520, straws=420)
    tw = G.plain("bark", "#5a4330", 0.85, 0.2, tex=8.0, bev=0.0); r = np.random.default_rng(7)
    for i in range(5):
        for j in range(3):
            x, y, a = -0.40 + 0.20 * i + r.normal(0, 0.012), 0.42 + 0.20 * j + r.normal(0, 0.012), r.normal(0, 0.18); z = float(f.z(x, y)) * 1000 + 3.0; t = np.linspace(-38, 38, 9)
            v, fc = D.tube(np.c_[x * 1000 + t * math.cos(a) + r.normal(0, 1.2, 9), y * 1000 + t * math.sin(a) + r.normal(0, 1.2, 9), np.full(9, z)], 2.4, 8); D.obj("twig", D.mesh("twig", v * D.MM, fc, tw, smooth=50), "BASE")
    def tufts(x, y): n_ = f._s(f.a2, x * 7, y * 7, 0.02); d = np.maximum(np.maximum(np.abs(x) - 0.62, y - 1.05), -0.36 - y); return np.clip(d / 0.12 + 0.35 * n_, 0, 1) * 0.9
    f.grass(4200, (-1.6, 1.6, -0.9, 2.2), tufts, 0.040, 30, 21, "grass_near"); f.grass(11000, (-6, 6, -6, 6), lambda x, y: (np.hypot(x, y - 0.3) > 1.6) * 0.85, 0.055, 26, 22, "grass_mid", 0.7, 1.4, 0.03, 0.0024); E.far_grass(13.0); E.horizon(h=8.5)
    E.sun_sky(215.0, 19.0, 4.2, 1.1)


def register(g):
    o = g["o"]

    def two_mornings():
        """the bench after the twelve rounds"""
        scene(False); E.camera(o("cam", (-0.125, -0.740, 0.840)), o("tgt", (-0.012, 0.055, BH)), o("lens", 50.0), o("f", 11.0), focus=o("focus", (-0.03, -0.01, BH + 0.01)))

    def two_mornings_tall():
        """the same upright: the sheet in front, the pieces and the scale behind it"""
        scene(True); E.camera(o("cam", (-0.075, -0.790, 1.110)), o("tgt", (0.000, 0.035, BH)), o("lens", 62.0), o("f", 11.0), focus=o("focus", (0.0, -0.03, BH + 0.01)))

    for f in (two_mornings, two_mornings_tall): g["SHOTS"][f.__name__] = f; g["EV"][f.__name__] = 0.45
