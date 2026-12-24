"""q_garden_round: one pull of the garden test, 10 s, silent, no people, no hands, no words and no numbers.
By the sheets docs/next_version/anchor_tests/GARDEN_PULL_TEST.pdf, strip/STRIP.pdf and test_days/GARDEN_DAY.pdf: the thick
stick (the STL that is printed) is pushed in and tapped down on soft wood to its upper ring (8 cm), the loop sits round the neck
under the head, the cord runs level over a small towel to the luggage scale, which lies flat on a board; slow level pull until
it is out. The cord is drawn shorter than its 2 m, as in the strip's picture 7.
films.py takes it in by register(); metres, the pull is towards +x, the stick stands at (0, 0)."""
import os, math
import numpy as np, bpy
from mathutils import Vector, Matrix
import gs_mats as G, gs_models as D, gs_env as E
from gs_mats import N, srgb

N_FRAMES = 240
STL = os.path.join(D.REPO, "docs", "next_version", "anchor_tests", "stl", "thick_stick.stl")
RING, PIVOT, RS = 21.5, 0.055, 0.0125          # mm from the head's top to the ring at the ground; where the stick leans about (m under ground); its radius
NECK = 0.0041                                  # the groove for the loop, above ground when the stick is in (m)
BOARD_Z, HOOK_Z = 0.010, 0.019
X0, L = 0.500, None                            # the scale's hook when the cord is just tight


def ease(u): u = min(max(u, 0.0), 1.0); return u * u * (3 - 2 * u)
def part(i, a, b): return ease((i - a) / (b - a))


# ------------------------------------------------------------------------------------------------ what happens
def pose(i):
    """the stick: (middle of it in x, z; lean from upright towards +x in radians; shift in y)"""
    mid = 0.0215 - 0.05075                                                     # its middle under the ground when it is in
    def lean(th, dz=0.0): h = mid + PIVOT; return np.array([h * math.sin(th), -PIVOT + h * math.cos(th) + dz, th, 0.0])
    if i < 112:                                                               # tapped in, three blows
        dz = 0.040 * (1 - (part(i, 10, 13) + part(i, 22, 25) + part(i, 34, 37)) / 3.0); return lean(0.0, dz)
    th1 = math.radians(LEAN)
    if i <= 160: return lean(th1 * part(i, 112, 160), 0.006 * part(i, 140, 160))
    a = lean(th1, 0.006); b = np.array([0.036, 0.036, math.radians(40), 0.0]); c = np.array([0.064, 0.0128, math.radians(90), 0.0])
    if i <= 172: u = ease((i - 160) / 12.0); return a + (b - a) * u
    if i <= 186: u = ease((i - 172) / 14.0); return b + (c - b) * u
    if i < 198: return c
    u = part(i, 198, 222); d = np.array([0.045, 0.0152, math.radians(90), -0.082]); p = c + (d - c) * u; p[1] += 0.075 * math.sin(math.pi * u); return p      # lifted over to the cloth


def matrix(i):
    x, z, th, y = pose(i)
    return Matrix.Translation((x, y, z)) @ Matrix.Rotation(th, 4, "Y")


def neck(i):
    """where the cord leaves the loop: on the side towards the pull"""
    return np.array(matrix(i) @ Vector((RS * 0.86, 0.0, 0.050750 - 0.0215 + NECK)))


def scale_x(i):
    """the hook of the scale"""
    free = X0 - neck(111)[0]
    if i < 96: return X0 - 0.022
    if i < 112: return X0 - 0.022 + 0.022 * part(i, 96, 112)
    if i <= 180: return max(neck(i)[0] + free, X0) + 0.012 * part(i, 165, 180)
    return max(neck(180)[0] + free, X0) + 0.012 - 0.020 * part(i, 180, 192)


def cord_points(i):
    a = neck(i) if i < 198 else neck(197) + np.array([-0.012, 0.012, 0.0]) * part(i, 198, 206)
    if i >= 198: a[2] = a[2] + (0.0012 - a[2]) * part(i, 198, 204)
    b = np.array([scale_x(i) - 0.004, 0.0, HOOK_Z]); free = X0 - 0.004 - neck(111)[0]
    slack = np.clip((free - 0.0005 - (b[0] - a[0])) / 0.02, 0, 1) if i >= 96 else 1.0
    u = np.linspace(0, 1, 160); p = a + (b - a) * u[:, None]; low = 0.0014 + (HOOK_Z - 0.0014) * np.clip((u - 0.86) / 0.14, 0, 1) ** 2 + (a[2] - 0.0014) * np.clip(1 - u / 0.07, 0, 1) ** 2
    towel = np.exp(-((p[:, 0] - TOWEL_X) / 0.05) ** 4); low = np.maximum(low, 0.0035 * towel)
    k = slack * np.clip(np.sin(math.pi * u), 0, 1) ** 0.25; p[:, 2] = p[:, 2] + (low - p[:, 2]) * k
    p[:, 1] += slack * np.sin(math.pi * u) * (0.010 * np.sin(u * 21) + 0.005 * np.sin(u * 47 + 1.0))
    floor = np.where(p[:, 0] > 0.309, BOARD_Z + 0.0014, np.interp(p[:, 0], [0.04, 0.16], [0.0045, 0.0025])); floor[0] = 0.0; p[:, 2] = np.maximum(p[:, 2], floor)
    return p


# ------------------------------------------------------------------------------------------------ things
def link(name, v, f, m, smooth=40): return D.obj(name, D.mesh(name, v, f, m, smooth=smooth), "ACT")


def grid_faces(n, m, wrap=False):
    k = m if wrap else m - 1; i = np.arange(n - 1)[:, None] * m; j = np.arange(k)[None]; j2 = (j + 1) % m
    return np.stack([i + j, i + j2, i + m + j2, i + m + j], -1).reshape(-1, 4)


def stick():
    b = open(STL, "rb").read(); n = int.from_bytes(b[80:84], "little"); v = np.frombuffer(b[84:], dtype=[("n", "<3f4"), ("v", "<9f4"), ("a", "<u2")], count=n)["v"].reshape(-1, 3).astype(float)
    v = v.copy(); v[(np.abs(v[:, 2] - 0.6) < 0.15) & (np.hypot(v[:, 0], v[:, 1]) < 10.0), 2] = 0.0      # the name and the stop number in the end: no words, no numbers in the picture
    v, inv = np.unique(v.round(4), axis=0, return_inverse=True); f = np.asarray(inv).reshape(-1, 3)
    v = np.c_[v[:, 0], -v[:, 1], 50.75 - v[:, 2]] * 0.001                        # head up, origin in the middle of its length
    return link("stick", v, f, G.pla("q_blue", "#1d4fae"), smooth=35)


def rounded(name, lo, hi, m, bev, col="ACT"):
    b = D.Build(); b.box(np.array(lo) * 1000, np.array(hi) * 1000, m, bev * 1000, 3); return b.make(name, col)


def cyl(name, a, b, r, m):
    q = D.Build(); q.cyl(np.array(a) * 1000, np.array(b) * 1000, r * 1000, m); return q.make(name, "ACT")


def empty(name, kids):
    o = bpy.data.objects.new(name, None); D.coll("ACT").objects.link(o)
    for q in kids: q.parent = o
    return o


def cloth(name, col, cx, cy, sx, sy, height, seed, nx=90, ny=100):
    """a small piece of cloth lying on the ground (or over the cord)"""
    r = np.random.default_rng(seed); u, v = np.meshgrid(np.linspace(-0.5, 0.5, nx), np.linspace(-0.5, 0.5, ny)); x = u * sx + 0.004 * np.sin(v * 7 + 1); y = v * sy + 0.004 * np.sin(u * 9); w = 0.0
    for k in range(5): a = r.uniform(0, 6.283); q = r.uniform(25, 70) * (1 + k * 0.5); w = w + np.sin((x * math.cos(a) + y * math.sin(a)) * q * 2 + r.uniform(0, 6)) / (1 + k)
    z = height(x, y) + 0.0017 * np.abs(w) + 0.0004 * w * np.clip(1 - np.abs(height(x, y) - 0.004) * 40, 0.4, 1)
    V = np.c_[(x + cx).ravel(), (y + cy).ravel(), z.ravel()]; F = grid_faces(ny, nx)
    m = N(name); p = m.mm(); f = m.noise(p, 1.1, 3.0, 0.8); base = m.mix(m.mul(f, 0.6), srgb(col), tuple(c * 0.72 for c in srgb(col)[:3]) + (1,))
    o = link(name, V, F, m.finish(m.bsdf(base=base, rough=0.95, spec=0.08, sheen=0.6, normal=m.bump(f, 0.0006, 1.0))), smooth=60); s = o.modifiers.new("thick", "SOLIDIFY"); s.thickness = 0.0018; s.offset = 1.0; return o


def crack_lines():
    out = []
    for start, ang, n, seed in (((-0.011, 0.004), 165, 16, 1), ((-0.010, -0.007), 212, 13, 2), ((-0.008, 0.010), 122, 9, 3), ((-0.040, 0.0115), 140, 7, 4)):
        q = np.random.default_rng(seed); p = [np.array(start)]
        for k in range(n): t = math.radians(ang + q.normal(0, 28)); p.append(p[-1] + 0.0060 * np.array([math.cos(t), math.sin(t)]))
        out.append(np.array(p))
    return out


class Ground:
    """the soil round the stick on its own fine net: the hole, the gap that opens behind the stick, the push before it, the crack"""
    NA, NR, OUT = 360, 90, 0.13

    def __init__(s, f):
        s.f = f; s.a = np.linspace(0, 2 * math.pi, s.NA, endpoint=False); r = np.random.default_rng(5)
        s.ragged = np.convolve(np.tile(r.normal(0, 1, s.NA), 3), np.ones(5) / 5, "same")[s.NA:2 * s.NA] * 0.0007
        s.cracks = crack_lines()
        V = s.points(0.0, 0.0, 0.0); F = grid_faces(s.NR, s.NA, True)
        soil = E.soil_mat("q_patch"); s.o = D.obj("patch", D.mesh("patch", V, F[:, ::-1] if False else F, soil, smooth=0), "ENV"); s.o.data.shade_smooth()
        s.o.data.attributes.new("moist", "FLOAT", "POINT")
        dark = N("q_hole"); p = dark.geo().outputs["Position"]; g = dark.noise(dark.vm("SCALE", p, scale=1000.0), 0.3, 4.0, 0.7)
        c = dark.mix(g, srgb("#140d07"), srgb("#4a3424")); s.wall = D.obj("wall", D.mesh("wall", s.walls(0.0), grid_faces(8, s.NA, True), dark.finish(dark.bsdf(base=c, rough=1.0, spec=0.0, normal=dark.bump(g, 0.002, 1.0))), smooth=0), "ENV")
        s.bottom = link("bottom", np.c_[0.02 * np.cos(s.a), 0.02 * np.sin(s.a), np.full(s.NA, -0.081)], [list(range(s.NA))], s.wall.data.materials[0])

    def inner(s, th):
        """how far the hole reaches from (0, 0) in every direction when the stick has leaned by th"""
        xc, a, b = PIVOT * math.tan(th), RS / math.cos(th), RS; c, sn = np.cos(s.a), np.sin(s.a)
        A = c ** 2 / a ** 2 + sn ** 2 / b ** 2; B = -2 * c * xc / a ** 2; C = xc ** 2 / a ** 2 - 1; d = B * B - 4 * A * C
        far = np.where(d > 0, (-B + np.sqrt(np.maximum(d, 0))) / (2 * A), 0.0)
        return np.maximum(RS + 0.0003, far) + s.ragged * min(th / 0.2, 1.0)

    def points(s, th, grow, crack):
        u = np.linspace(0, 1, s.NR)[:, None]; r0 = s.inner(th)[None]; r = r0 + (s.OUT - r0) * u ** 1.9
        x, y = r * np.cos(s.a)[None], r * np.sin(s.a)[None]; z = s.f.z(x, y) + 0.0006 - 0.0028 * np.clip((r - 0.11) / 0.02, 0, 1)
        front = np.clip(np.cos(s.a), 0, 1)[None] ** 2; z = z + 0.0040 * grow * front * np.exp(-((r - r0 - 0.006) / 0.010) ** 2)
        back = np.clip(-np.cos(s.a), 0, 1)[None]; z = z - 0.0022 * grow * back * np.exp(-((r - r0) / 0.006) ** 2)
        dark = 0.55 * np.exp(-((r - r0) / 0.005) ** 2) + 0.25 * grow * front * np.exp(-((r - r0 - 0.006) / 0.012) ** 2)
        if crack > 0:
            for line in s.cracks:
                best = np.full(x.shape, 1.0); far = np.zeros(x.shape); n = len(line) - 1
                for k in range(n):
                    p, q = line[k], line[k + 1]; v = q - p; t = np.clip(((x - p[0]) * v[0] + (y - p[1]) * v[1]) / (v @ v), 0, 1); d = np.hypot(x - p[0] - t * v[0], y - p[1] - t * v[1]); better = d < best; best = np.where(better, d, best); far = np.where(better, (k + t) / n, far)
                w = 0.0038 * np.clip((crack - far) * 2.5, 0, 1) * (1 - 0.65 * far)
                cut = np.where(w > 1e-5, np.exp(-(best / np.maximum(w, 1e-5)) ** 2), 0.0); z = z - 0.011 * cut; dark = np.maximum(dark, 1.6 * cut)
        s.dark = np.clip(dark, 0, 1); return np.c_[x.ravel(), y.ravel(), z.ravel()]

    def walls(s, th):
        r = s.inner(th); rows = []
        for k, z in enumerate((0.0007, -0.002, -0.007, -0.016, -0.030, -0.048, -0.066, -0.081)):
            q = r * (1 - 0.0 * k) if k < 3 else np.maximum(RS, r - (r - RS) * (k - 2) / 4); x, y = q * np.cos(s.a), q * np.sin(s.a)
            rows.append(np.c_[x, y, (s.f.z(x, y) + 0.0006 if k == 0 else np.full(s.NA, z))])
        return np.vstack(rows)

    def set(s, th, grow, crack):
        me = s.o.data; me.vertices.foreach_set("co", s.points(th, grow, crack).astype(np.float32).ravel()); me.attributes["moist"].data.foreach_set("value", s.dark.astype(np.float32).ravel()); me.update()
        s.wall.data.vertices.foreach_set("co", s.walls(th).astype(np.float32).ravel()); s.wall.data.update()


def clear_points(o, where):
    """takes the instances away (far below) where where(x, y) says so"""
    me = o.data; v = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", v); v = v.reshape(-1, 3); v[where(v[:, 0], v[:, 1]), 2] = -5.0; me.vertices.foreach_set("co", v.ravel()); me.update()


TOWEL_X = 0.255
LEAN = 18                                     # degrees at the end of the level pull
CLOTH = (0.045, -0.082, 0.175, 0.095)          # the cloth for the piece: middle x, y, size


def box(x, y, x0, x1, y0, y1): return (x > x0) & (x < x1) & (y > y0) & (y < y1)


def field():
    f = E.Field(12, near=(0.75, 0.5), step=0.0016, rough=0.45, flat=[(-0.06, 0.95, -0.055, 0.055, -0.0004, 0.05), (CLOTH[0] - 0.09, CLOTH[0] + 0.09, CLOTH[1] - 0.05, CLOTH[1] + 0.05, -0.0008, 0.04)])
    f.build(far=40.0); f.crumbs(9000, R=0.55, smax=0.0042, stones=40, straws=320, clear=[(-0.05, 0.95, -0.05, 0.05)])
    g = bpy.data.objects["ground"]; v = np.empty(len(g.data.vertices) * 3, np.float32); g.data.vertices.foreach_get("co", v); v = v.reshape(-1, 3); v[np.hypot(v[:, 0], v[:, 1]) < 0.118, 2] = -0.3; g.data.vertices.foreach_set("co", v.ravel()); g.data.update()
    board = lambda x, y: box(x, y, 0.29, 0.95, -0.056, 0.056); piece = lambda x, y: box(x, y, CLOTH[0] - 0.093, CLOTH[0] + 0.093, CLOTH[1] - 0.053, CLOTH[1] + 0.053); towel = lambda x, y: box(x, y, TOWEL_X - 0.07, TOWEL_X + 0.07, -0.1, 0.1)
    for nm in ("crumbs", "stones", "straw"): clear_points(bpy.data.objects[nm], lambda x, y: (np.hypot(x, y) < 0.03) | (np.hypot(x - 0.015, y) < 0.02) | board(x, y) | piece(x, y) | towel(x, y))
    def where(x, y):
        lane = box(x, y, -0.02, 0.6, -0.022, 0.022); front = box(x, y, -0.3, 0.6, -0.6, -0.02)
        w = np.where(lane, 0.10, np.where(front, 0.75, 0.95)) * np.clip((np.hypot(x, y) - 0.017) / 0.018, 0, 1)
        for line in crack_lines():
            for q in line: w = np.where(np.hypot(x - q[0], y - q[1]) < 0.008, 0.0, w)
        return np.where(board(x, y) | piece(x, y) | towel(x, y), 0.0, w)
    f.grass(46000, (-0.55, 0.95, -0.55, 0.55), where, 0.016, 12, 31, "grass_short", 0.6, 1.25, 0.010, 0.0014)
    for nm, (cx, cy, hx, hy), seed in (("under_rag", (CLOTH[0], CLOTH[1], 0.093, 0.053), 37), ("under_towel", (TOWEL_X, 0.0, 0.07, 0.1), 39)):
        f.grass(int(46000 * 4 * hx * hy / 1.65), (cx - hx, cx + hx, cy - hy, cy + hy), lambda x, y: np.where(board(x, y) | (box(x, y, -0.02, 0.6, -0.012, 0.012)), 0.0, 0.8) * np.clip((np.hypot(x, y) - 0.017) / 0.018, 0, 1), 0.016, 12, seed, nm, 0.6, 1.25, 0.010, 0.0014)
    f.grass(9000, (-2.0, 2.0, -0.2, 2.2), lambda x, y: np.clip((np.hypot(x - 0.2, y) - 0.45) / 0.3, 0, 1) * ((np.abs(x - 0.2) > 0.7) | (y > 0.2)), 0.034, 22, 33, "grass_more", 0.7, 1.4, 0.022, 0.0019)
    f.grass(9000, (-6.0, 6.0, -1.5, 8.0), lambda x, y: (np.hypot(x, y) > 1.9) * 0.9, 0.05, 20, 35, "grass_far", 0.8, 1.5, 0.05, 0.004); E.far_grass(6.0); E.horizon(h=7.0, dist=60.0)
    return f


def wooden(name, col, rough=0.55):
    n = N(name); p = n.mm(); q = n.sep(p); g = n.noise(n.comb(n.mul(q[0], 0.08), n.mul(q[1], 0.9), n.mul(q[2], 0.9)), 1.0, 4.0, 0.65); c = srgb(col); base = n.mix(n.remap(g, 0.4, 0.65), c, tuple(x * 0.55 for x in c[:3]) + (1,))
    return n.finish(n.bsdf(base=base, rough=rough, spec=0.3, normal=n.bump(g, 0.0002, 1.0, n.bevel(0.0006))))


def film():
    f = field(); gr = Ground(f); st = stick(); grey = G.plain("q_grey", "#3a3f45", 0.38, 0.5); steel = G.M("steel")
    # soft wood and the hammer
    wood = rounded("wood", (-0.022, -0.018, 0.0), (0.022, 0.018, 0.021), wooden("q_wood", "#c89a5e"), 0.003)
    head = cyl("h_head", (0, 0, 0.015), (0, 0, 0.065), 0.014, steel); shaft = cyl("h_shaft", (0.0, 0, 0.040), (0.135, 0, 0.052), 0.0072, wooden("q_handle", "#8a5a2c")); ham = empty("hammer", [head, shaft])
    # the loop round the neck and the cord
    orange = G.rope("q_cord", "#e8650c")
    t = np.linspace(0, 2 * math.pi, 90); r = (RS - 0.0016) * 1000; lp = np.c_[r * np.cos(t), r * np.sin(t), (0.050750 - 0.0215 + NECK) * 1000 + 0.5 * np.sin(t * 2)]
    lv, lf = D.tube(lp, 0.75, 8); loop = link("loop", lv * 0.001, lf, orange, smooth=80)
    # board, its marks every centimetre (no numbers), the scale
    bw = wooden("q_board", "#a67c4e", 0.6); rounded("board", (0.31, -0.045, -0.004), (0.92, 0.045, BOARD_Z), bw, 0.002)
    white = G.plain("q_white", "#e6e2d4", 0.5); ink = G.plain("q_ink", "#14120f", 0.6)
    rounded("ruler", (0.33, -0.043, BOARD_Z), (0.90, -0.025, BOARD_Z + 0.0014), white, 0.0005)
    for k in range(56):
        x = 0.34 + 0.01 * k; rounded(f"tick{k}", (x - 0.0006, -0.043, BOARD_Z + 0.0014), (x + 0.0006, -0.043 + (0.012 if k % 5 == 0 else 0.007), BOARD_Z + 0.0017), ink, 0.0)
    body = [rounded("s_body", (0.022, -0.022, 0.0), (0.112, 0.030, 0.022), grey, 0.008), rounded("s_frame", (0.044, -0.012, 0.022), (0.094, 0.020, 0.0232), ink, 0.0012),
            rounded("s_glass", (0.048, -0.008, 0.0232), (0.090, 0.016, 0.0236), G.plain("q_lcd", "#8fa58c", 0.12, 0.6, coat=1.0), 0.0004),
            rounded("s_key", (0.099, -0.002, 0.022), (0.106, 0.010, 0.0236), G.plain("q_key", "#c9ccd0", 0.4), 0.002)]
    a = np.linspace(-0.5 * math.pi, 1.3 * math.pi, 60)
    hv, hf = D.tube(np.c_[0.0075 + 0.008 * np.cos(a + math.pi), 0.008 * np.sin(a + math.pi) * 0.8, np.full(60, HOOK_Z - BOARD_Z)] * 1000, 1.6, 10); body.append(link("s_hook", hv * 0.001, hf, steel, smooth=80))
    body.append(cyl("s_neck", (0.013, 0, HOOK_Z - BOARD_Z), (0.028, 0, HOOK_Z - BOARD_Z), 0.0035, steel))
    b = np.linspace(0, 2 * math.pi, 80); rv, rf = D.tube(np.c_[0.135 + 0.026 * np.cos(b), 0.022 * np.sin(b), np.full(80, 0.009)] * 1000, 4.2, 12); body.append(link("s_ring", rv * 0.001, rf, grey, smooth=80))
    scale = empty("scale", body)
    towel = cloth("towel", "#4d7f86", TOWEL_X, 0.0, 0.105, 0.17, lambda x, y: 0.0012 + 0.0125 * np.exp(-(np.abs(y) / 0.026) ** 2.2), 3)
    rag = cloth("rag", "#b9ad94", CLOTH[0], CLOTH[1], CLOTH[2], CLOTH[3], lambda x, y: np.full(x.shape, 0.0014), 8, 110, 70)
    E.sun_sky(236.0, 27.0, 4.2, 1.0)
    cam = E.camera((0.02, -0.38, 0.19), (0.0, 0.0, 0.02), 60.0, 11.0)
    # ------------------------------------------------------------------------------------------ camera: a few slow moves
    keys = [(0, (0.035, -0.47, 0.17), (0.040, 0.0, 0.068), 50), (34, (0.035, -0.47, 0.17), (0.040, 0.0, 0.068), 50), (54, (0.03, -0.38, 0.19), (0.012, 0.0, 0.028), 58),
            (88, (0.27, -0.88, 0.52), (0.350, -0.01, 0.0), 44), (104, (0.27, -0.88, 0.52), (0.350, -0.01, 0.0), 44),
            (130, (-0.06, -0.39, 0.27), (0.012, 0.0, 0.004), 60), (158, (-0.06, -0.37, 0.26), (0.010, 0.0, 0.004), 62),
            (182, (0.04, -0.52, 0.27), (0.060, 0.0, 0.008), 55), (196, (0.04, -0.52, 0.27), (0.060, 0.0, 0.008), 55),
            (222, (0.00, -0.36, 0.33), (0.030, -0.040, 0.0), 55), (239, (0.00, -0.34, 0.31), (0.030, -0.040, 0.0), 55)]

    def look(i):
        k = max(j for j in range(len(keys)) if keys[j][0] <= i); a_, b_ = keys[k], keys[min(k + 1, len(keys) - 1)]; u = ease((i - a_[0]) / max(1, b_[0] - a_[0]))
        p = Vector(a_[1]).lerp(Vector(b_[1]), u); q = Vector(a_[2]).lerp(Vector(b_[2]), u); cam.location = p; E.look_at(cam, q); cam.data.lens = a_[3] + (b_[3] - a_[3]) * u; cam.data.dof.focus_distance = (q - p).length

    def show(objs, on):
        for o in objs: o.hide_render = o.hide_viewport = not on

    rope = [None]

    def fr(i):
        look(i); st.matrix_world = matrix(i)
        rag.location = (0, -0.20 * (1 - part(i, 194, 206)), 0.012 * (1 - part(i, 194, 206))); show([rag], i >= 194)
        show([bpy.data.objects["under_rag"]], i < 204); show([bpy.data.objects["under_towel"]], i < 81)
        th = 0.0 if i < 112 else math.radians(LEAN) * part(i, 112, 160)
        gr.set(th, th / math.radians(LEAN) * (1.0 if i < 172 else 1.0 - 0.35 * part(i, 172, 186)), part(i, 128, 172))
        # wood and hammer: on the head while it is tapped in, then lifted away
        top = matrix(i) @ Vector((0, 0, 0.05075)); away = part(i, 40, 54); wood.location = (away * 0.16, away * 0.02, top.z + away * 0.16)
        lift = 0.032 * min(1.0, min(abs(i - hit) for hit in (10, 22, 34)) / 5.0)
        ham.location = (away * 0.22, 0.0, top.z + 0.021 - 0.015 + lift + away * 0.19); show([wood], i < 54); show([head, shaft], i < 54)
        # the loop, the towel, the scale: brought as if held
        down = 1 - part(i, 56, 70); loop.matrix_world = matrix(min(i, 197)) @ Matrix.Translation((0, 0, down * 0.10)); show([loop], 56 <= i < 206)
        if i >= 198: loop.matrix_world = Matrix.Translation((-0.05 * part(i, 198, 206), 0.02 * part(i, 198, 206), 0.09 * part(i, 198, 206))) @ matrix(197)
        towel.location.z = 0.22 * (1 - part(i, 64, 82)); show([towel], i >= 64)
        in_ = 1 - part(i, 68, 86); scale.location = (scale_x(i) + 0.05 * in_, 0.0, BOARD_Z + 0.12 * in_); show(body, i >= 68)
        if rope[0]: me = rope[0].data; bpy.data.objects.remove(rope[0]); bpy.data.meshes.remove(me); rope[0] = None
        if i >= 60:
            p = cord_points(i)
            if i < 86: p = p + np.array([0, 0, 1.0]) * (0.10 * down * np.clip(1 - np.linspace(0, 1, len(p)) * 2, 0, 1) + 0.12 * in_ * np.linspace(0, 1, len(p)) ** 3)[:, None]; p[-1, 0] += 0.05 * in_
            v, fc = D.tube(D.resample(p * 1000, 2.0), 0.7, 8); rope[0] = link("cord", v * 0.001, fc, orange, smooth=80)
    return fr


def register(films):
    films["FILMS"]["q_garden_round"] = (film, N_FRAMES, False, None); films["EV"]["q_garden_round"] = 0.5; films["POSTER"]["q_garden_round"] = 150
