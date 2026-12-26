"""ea2b_scan: the machine looks at the ground ahead by itself (planned, not built). Seen through the camera on the rover: a line of light runs from near to far, behind it the ground is
divided into fields that lie on it and take a colour (red: stones, yellow: thick grass, green: soft soil), three places blink, one stays. Then from outside: the camera on its post nods.
The rover is the big one (GS_ROVER, set by film.py). Metres, x = 0 under the launcher's main shaft, y = 0 the rover's middle. The hump and the stone that it cannot see: ea_hazard.py."""
import os, math
import numpy as np, bpy
from mathutils import Matrix, Vector
from anim import *
from film import shot
import films as F, shots as SH, outside2 as O2, gs_models as D, gs_mats as G, gs_env as E
from mission import Mission, T as MT, Rot
import over_scan as OV
import toon as K
import ea_hazard as HZ

SPRINGS = os.path.join(os.path.dirname(os.path.abspath(F.__file__)), "data", "springs")
OFF = np.array([0, -O2.MIDY, -SH.GZ + O2.DECK])                     # the launcher in the rover's frame (mm)
SUNK = -O2.SINK / 1000 - 0.012                                      # it stands a little too deep: it is stuck
LANE = 0.140 - O2.MIDY / 1000                                       # the middle of the rail: the dart would fly along this line
SPOT = (HZ.PICKED, LANE)
XE = np.r_[np.geomspace(1.0, 5.6, 10), 6.8, 8.3]; YE = np.linspace(-0.90, 0.90, 7)    # edges of the fields: rows away from the rover, columns from right to left as the camera sees it
ROWS, COLS = len(XE) - 1, len(YE) - 1
RED = {(1, 4), (2, 0), (3, 1), (3, 2), (4, 1), (5, 0), (5, 2), (5, 4)}                                  # fields with stones
YELLOW = {(0, 0), (0, 5), (1, 0), (2, 5), (4, 4), (4, 5), (5, 5), (6, 0), (7, 0), (8, 0), (3, 5)}      # fields with thick grass
PLACES = ((SPOT[0], SPOT[1]), (3.45, -0.45), (4.20, 0.45))          # the three it thinks about; the first one stays
assert all(0 <= i < ROWS and 0 <= j < COLS for i, j in RED | YELLOW) and not RED & YELLOW
def field_of(x, y): return int(np.searchsorted(XE, x)) - 1, int(np.searchsorted(YE, y)) - 1
assert all(field_of(*p) not in RED | YELLOW for p in PLACES)         # a place that it thinks about is painted green
_i, _j = field_of(*SPOT); assert not {(i, j) for i in range(_i - 2, _i + 3) for j in range(_j - 2, _j + 3)} & (RED | YELLOW)      # two green fields on every side of the chosen one: a viewer must not ask why there
ZOOM0, ZOOM1, ZOOM = 4.0, 6.0, 2.0                                  # we look through its eye: from, to (s), how much nearer


# ------------------------------------------------------------------ the camera on its post (as in film_launch.py)
EYE_AT = np.array([128.0, 12.0, 0.0])                               # foot of the post on the rover's deck, launcher's frame (mm)
def M_glass(): return G.plain("cam_glass", (0.010, 0.012, 0.030, 1), 0.06, 0.8, coat=1.0, tex=0.0)


class Watch:
    H = 226.0
    def __init__(s, parent):
        b = D.Build(); x, y, _ = EYE_AT; g, k = G.pla("grey", "#a3a7ab", 0.38), G.plain("cam_black", (0.012, 0.012, 0.014, 1), 0.42, 0.5, bev=0.0008); b.box((x - 24, y - 18, SH.GZ), (x + 14, y + 18, SH.GZ + 7), g, 1.2); b.cyl((x - 6, y, SH.GZ + 5), (x - 6, y, SH.GZ + s.H - 22), 6.5, g); b.box((x - 15, y - 9, SH.GZ + s.H - 30), (x + 3, y + 9, SH.GZ + s.H - 18), g, 1.5); b.make("base_watch_post", "BASE", parent)
        b = D.Build(); b.box((-20, -35, -20), (16, 35, 20), k, 7.0, 4); b.cyl((14, 0, 0), (19, 0, 0), 14.5, k); b.cyl((19, 0, 0), (19.6, 0, 0), 12.0, G.plain("cam_ring", (0.35, 0.36, 0.38, 1), 0.3, 0.5, metal_=0.8), r2=11.4); b.cyl((18, 0, 0), (20.0, 0, 0), 9.6, M_glass()); b.ball((17.5, 0, 0), 7.6, M_glass(), (0.55, 1, 1)); b.cyl((16, 26, 12), (16.7, 26, 12), 1.6, K.mat("led_on", "#38ff6a", vary=0, bevel=0, emit=4.0)); b.cyl((-6, 0, -26), (-6, 0, -16), 5.0, k); s.o = b.make("base_watch", "BASE", parent); s.o.matrix_basis = s.at(0)
    def at(s, nod): return D.mat(MT(EYE_AT + [0, 0, SH.GZ + s.H]) @ Rot((0, 1, 0), 7.0 + nod))


def quick():
    """less light that goes round many corners: nobody sees it in this light"""
    c = bpy.context.scene.cycles; c.max_bounces, c.diffuse_bounces, c.glossy_bounces, c.transmission_bounces, c.transparent_max_bounces = 3, 2, 2, 3, 6
    c.denoising_quality = "BALANCED"; c.denoising_prefilter = "FAST"; c.use_light_tree = False; c.adaptive_min_samples = 3
    for m in bpy.data.materials:
        if m.name.startswith(("soil", "crumb")) and m.node_tree:
            for q in m.node_tree.nodes:
                if q.type == "TEX_NOISE": q.inputs["Detail"].default_value = min(q.inputs["Detail"].default_value, 2.5)
                elif q.type == "TEX_VORONOI" and q.feature == "SMOOTH_F1": q.feature = "F1"


# ------------------------------------------------------------------ the place
def ground(f):
    """grass, far field, woods; stones and thick grass exactly in the fields that get their colour for it"""
    r = np.random.default_rng(61)
    def cell(x, y):
        i = np.clip(np.searchsorted(XE, x) - 1, 0, ROWS - 1); j = np.clip(np.searchsorted(YE, y) - 1, 0, COLS - 1); return i, j
    inside = lambda x, y: (x > XE[0]) & (x < XE[-1]) & (y > YE[0]) & (y < YE[-1])
    yel = np.array([[(i, j) in YELLOW for j in range(COLS)] for i in range(ROWS)])
    def way(x, y):
        """1 = meadow, 0 = bare: round the rover, where it came from, and the ground ahead"""
        n = 0.13 * f._s(f.a2, x * 5, y * 5, 0.02); w = np.clip((np.abs(y) - 0.92 + n) / 0.25, 0, 1); return np.where(x > XE[-1] + 0.2, np.clip((np.abs(y) - 0.3 + n) / 0.5, 0, 1) * 0.5 + 0.25, w)
    def near(x, y): return np.where(inside(x, y), 0.012, way(x, y) * 0.55 + 0.006)
    f.grass(5200, (-2.6, 2.6, -1.9, 1.9), near, 0.046, 30, 21, "grass_near"); f.grass(14000, (-6.5, 8.5, -6.5, 6.5), lambda x, y: ((np.abs(x) > 2.6) | (np.abs(y) > 1.9)) * np.where(inside(x, y), 0.01, 0.85 * way(x, y)), 0.055, 26, 22, "grass_mid", 0.7, 1.4, 0.03, 0.0024)
    f.grass(5000, (-14, 14, -14, 14), lambda x, y: (np.maximum(np.abs(x), np.abs(y)) > 6.4) * 0.9 * way(x, y), 0.07, 16, 23, "grass_far", 0.9, 1.6, 0.07, 0.006)
    for k, (i, j) in enumerate(sorted(YELLOW)):                    # thick grass, a little inside the edges of its field
        dx, dy = XE[i + 1] - XE[i], YE[j + 1] - YE[j]; n = int(150 + 420 * dx)
        f.grass(n, (XE[i] + 0.09 * dx, XE[i + 1] - 0.09 * dx, YE[j] + 0.10 * dy, YE[j + 1] - 0.10 * dy), lambda x, y: np.ones(np.shape(x)), 0.062, 30, 70 + k, f"grass_thick{k}", 0.75, 1.35, 0.022, 0.0022)
    E.far_grass(13.0, 330.0); fa = bpy.data.objects["farfield"].data
    for k in range(len(fa.vertices) // 3): fa.vertices[k].co.z = -0.08
    O2.field_haze(430.0); O2.woods(h=11.0, haze=430.0)
    st = bpy.data.materials.get("stone") or E.stone_mat(); src = []
    for k in range(6): v, g = E.ico(4, 300 + k, 0.13, 0.62, 2.6); src.append(D.mesh("big_stone", v, g, st, smooth=0)); src[-1].shade_smooth()
    for i, j in sorted(RED):
        dx, dy = XE[i + 1] - XE[i], YE[j + 1] - YE[j]
        for q, (u, w, a) in enumerate(((0.36, 0.40, 0.068), (0.66, 0.68, 0.047), (0.62, 0.22, 0.036), (0.25, 0.75, 0.026))):
            x, y = XE[i] + (u + r.uniform(-0.08, 0.08)) * dx, YE[j] + (w + r.uniform(-0.08, 0.08)) * dy; a *= r.uniform(0.85, 1.2)
            o = D.obj(f"stone_{i}_{j}_{q}", src[r.integers(6)].copy(), "ENV"); o.scale = (a, a, a); o.location = (x, y, float(f.z(x, y)) + 0.20 * a); o.rotation_euler = (0, 0, r.uniform(0, 6.28))
    n = 36000; x = r.uniform(0.3, 8.5, n); y = r.uniform(-0.95, 0.95, n); p = -1.9; lo, hi = 0.0030, 0.017; z = (lo ** p + r.random(n) * (hi ** p - lo ** p)) ** (1 / p); sm = E.soil_mat("crumb7", True); cl = []
    for i in range(8): v, g = E.ico(2, 190 + i, 0.24, 0.72); cl.append(D.obj("a", D.mesh("a", v, g, sm, smooth=0), "ENV")); cl[-1].data.shade_smooth()
    E.scatter("clods_a", cl, np.c_[x, y, f.z(x, y) + z * r.uniform(-0.2, 0.3, n)], r.uniform(0, 6.283, (n, 3)) * [0.15, 0.15, 1], z, r.integers(0, 8, n))


class Place:
    def __init__(s):
        G.rope(col=F.CORD); s.m = Mission(SPRINGS); s.f = f = E.Field(5, near=(0.60, 0.60), step=0.003); HZ.shape(f, SPOT)
        HZ.build(f, SPOT); f.crumbs(42000, R=1.15, smax=0.011, stones=500, straws=600, track=(0.0, 0.50, 16000)); ground(f); HZ.stone(f, SPOT); E.sun_sky(292, 17, 4.4, 1.0)
        s.car = bpy.data.objects.new("car", None); D.coll("BASE").objects.link(s.car); s.car.location = (0, 0, SUNK); s.L = D.Launcher(SH.DATA); s.rv = O2.Rover(); s.eye = Watch(s.L.root); s.rv.set(np.array([0, -O2.MIDY, O2.SINK]), 0.0); s.d = D.Dart(inside=True, wires=True)
        for r in (s.L.root, s.rv.root): r.parent = s.car
        t = s.m.ev["cock0"]; J = s.m.joints(t); J.pop("rover"); s.L.set(J, off=OFF); A = np.eye(4); s.d.pose(augL=J["dart_auger_L"], augR=J["dart_auger_R"], root=A @ MT(OFF) @ s.m.dart(t))
        s.d.root.location.z += SUNK; s.line = s.m.rope(t).copy(); s.line[:, 0] -= s.m.joints(t)["rover"]; s.line = (np.c_[s.line, np.ones(len(s.line))] @ (MT((0, 0, SUNK * 1000)) @ MT(OFF)).T)[:, :3]


# ------------------------------------------------------------------ the fields of light
def light(name, col):
    """glows by itself and lets the ground through; .a.default_value = how much of it is there"""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); out = nt.nodes.new("ShaderNodeOutputMaterial"); mix_ = nt.nodes.new("ShaderNodeMixShader"); tr = nt.nodes.new("ShaderNodeBsdfTransparent"); em = nt.nodes.new("ShaderNodeEmission")
    em.inputs[0].default_value = (*col, 1); em.inputs[1].default_value = 1.0; nt.links.new(tr.outputs[0], mix_.inputs[1]); nt.links.new(em.outputs[0], mix_.inputs[2]); nt.links.new(mix_.outputs[0], out.inputs["Surface"]); return m, mix_.inputs[0], em.inputs[1]


def sheet(name, f, x0, x1, y0, y1, mat, up_, n=10, rim=None):
    """a thin piece that lies on the ground with its true height. rim: width of a frame only (m)"""
    if rim is None: ux, uy = np.linspace(x0, x1, n + 1), np.linspace(y0, y1, n + 1)
    else: ux = np.r_[x0, np.linspace(x0 + rim, x1 - rim, n), x1]; uy = np.r_[y0, np.linspace(y0 + rim, y1 - rim, n), y1]
    gx, gy = np.meshgrid(ux, uy); v = np.c_[gx.ravel(), gy.ravel(), f.z(gx, gy).ravel() + up_]; m, k = len(ux), len(uy); q = np.arange(k - 1)[:, None] * m + np.arange(m - 1)[None]; faces = np.stack([q, q + 1, q + m + 1, q + m], -1)
    if rim is not None: keep = np.zeros(q.shape, bool); keep[0] = keep[-1] = keep[:, 0] = keep[:, -1] = True; faces = faces[keep]
    o = D.obj(name, D.mesh(name, v, faces.reshape(-1, 4), mat, smooth=0), "ENV")
    for a in ("visible_shadow", "visible_diffuse", "visible_glossy", "visible_transmission"): setattr(o, a, False)
    return o


class Fields:
    COL = dict(red=(0.95, 0.045, 0.02), yellow=(0.95, 0.52, 0.0), green=(0.03, 0.72, 0.16))
    def __init__(s, f):
        s.f = f; s.T = []
        for i in range(ROWS):
            for j in range(COLS):
                c = s.COL["red" if (i, j) in RED else "yellow" if (i, j) in YELLOW else "green"]; dx, dy = XE[i + 1] - XE[i], YE[j + 1] - YE[j]; a, b, c0, d = XE[i] + 0.045 * dx, XE[i + 1] - 0.045 * dx, YE[j] + 0.035 * dy, YE[j + 1] - 0.035 * dy
                thick = (i, j) in YELLOW; m1, a1, _ = light(f"fill_{i}_{j}", c); m2, a2, _ = light(f"rim_{i}_{j}", c); h = 0.040 if (i, j) in YELLOW else 0.014      # on thick grass the field lies on top of the blades
                o1 = sheet(f"tile_{i}_{j}", f, a, b, c0, d, m1, h); o2 = sheet(f"frame_{i}_{j}", f, a, b, c0, d, m2, h + 0.004, rim=(0.012 if (i, j) in YELLOW else 0.006) + 0.002 * i)
                s.T.append((0.5 * (XE[i] + XE[i + 1]), 0.11 if thick else 0.34 if (i, j) in RED else 0.25, a1, a2, o1, o2))
        m, s.a_beam, _ = light("beam", (0.75, 0.95, 1.0)); s.beam = sheet("beam", f, 0.99, 1.0, YE[0], YE[-1], m, 0.028, n=60)
        m, s.a_glow, _ = light("glow", (0.45, 0.85, 1.0)); s.glow = sheet("glow", f, 0.99, 1.0, YE[0], YE[-1], m, 0.024, n=60)
    def front(s, t):
        """how far the line of light has come: even steps from row to row, so that it does not race at the end"""
        u = (t - OV.SWEEP0) / (OV.SWEEP1 - OV.SWEEP0); return float(np.interp(u, np.linspace(0, 1, ROWS + 1), XE))
    def _strip(s, o, x0, x1):
        n = 61; y = np.linspace(YE[0], YE[-1], n); ux = np.linspace(x0, x1, n); gx, gy = np.meshgrid(ux, y); o.data.vertices.foreach_set("co", np.c_[gx.ravel(), gy.ravel(), s.f.z(gx, gy).ravel() + (0.028 if o is s.beam else 0.024)].astype(np.float32).ravel()); o.data.update()
    def set(s, t):
        x = s.front(t); on = up(t, OV.SWEEP0 - 0.1, OV.SWEEP0 + 0.1) * (1 - up(t, OV.SWEEP1, OV.SWEEP1 + 0.3))
        w = 0.012 + 0.006 * x; s._strip(s.beam, x - w / 2, x + w / 2); s._strip(s.glow, x - 0.02 - 0.09 * x, x); s.a_beam.default_value = 0.95 * on; s.a_glow.default_value = 0.20 * on
        for xc, full, a1, a2, o1, o2 in s.T:
            td = OV.SWEEP0 + (OV.SWEEP1 - OV.SWEEP0) * float(np.interp(xc, XE, np.linspace(0, 1, ROWS + 1))); k = up(t, td, td + 0.22); flash = math.exp(-max(t - td, 0) / 0.16) * (t >= td); calm = 1 - 0.45 * up(t, OV.PICK, OV.PICK + 0.4)
            a1.default_value = float(np.clip((full * calm + (0.20 if full < 0.2 else 0.40) * flash) * k, 0, 1)); a2.default_value = float(np.clip((0.90 * calm + 0.1) * k, 0, 1))
            for o in (o1, o2): o.hide_render = k <= 0.0


@shot("ea2b_scan", spp=6, noise=0.1, ev=0.45)
def ea2b_scan(o):
    p = Place(); f = p.f; fl = Fields(f); quick(); Z = lambda x, y, h=0.02: float(f.z(x, y)) + h
    P0 = {f"l{k}": (a, LANE, Z(a, LANE)) for k, a in enumerate(np.geomspace(0.72, SPOT[0] - 0.17, OV.LINE))}; P0["goal"] = (*SPOT, Z(*SPOT))
    for c, (x, y) in enumerate(PLACES):
        for q in range(OV.RING): a = 2 * math.pi * q / OV.RING; X, Y = x + 0.30 * math.cos(a), y + 0.14 * math.sin(a); P0[f"r{c}_{q}"] = (X, Y, Z(x, y, 0.05))
    cam = E.camera((0, 0, 0), (1, 0, 0), 24, 9.0); cam.data.clip_start = 0.002
    out = Cam([(OV.CUT, (0.78, -1.02, 0.66), (-0.02, -0.04, 0.47), 45, 8.0, (0.13, -0.06, 0.54)), (11, (0.72, -0.95, 0.65), (0.0, -0.04, 0.48), 47, 8.0, (0.13, -0.06, 0.54))])
    nod = path([(0, 0, 0), (OV.NOD, 0, 0), (OV.NOD + 0.30, 13, 0), (OV.NOD + 0.55, 10, 0), (OV.NOD + 0.95, 10, 0), (OV.NOD + 1.30, -2, 0), (OV.NOD + 1.55, 0, 0), (11, 0, 0)])
    lens = lambda: np.array(T(0, 0, SUNK)) @ np.array(T(*(OFF / 1000))) @ np.array(p.eye.at(0)) @ np.eye(4); rp = O2.Line2(out.c, 1.9)
    def lens_m():
        q = np.array(p.eye.at(0)); M = Matrix([[float(q[r][c]) for c in range(4)] for r in range(4)]); M.translation += Vector(OFF / 1000) + Vector((0, 0, SUNK)); return M
    M = lens_m()
    def fr(i):
        t = i / FPS
        if t < OV.CUT:
            a, b = M @ Vector((0.022, 0, 0)), M @ Vector((1.022, 0, -0.012)); s = 0.0006 * math.sin(2 * t); u = up(t, ZOOM0, ZOOM1); d = (b - a).normalized().lerp((Vector((*SPOT, Z(*SPOT))) - a).normalized(), u).normalized(); put(cam, a, a + d + Vector((0, s, s)) * (1 - 0.5 * u), 24 * ZOOM ** u, 14.0, (3.0 + 1.8 * u, 0, 0)); bpy.context.scene.camera = cam; rp.set(None); fl.set(t)
        else:
            fl.set(t)
            for q in bpy.data.objects:
                if q.name.startswith(("tile_", "frame_", "beam", "glow")): q.hide_render = True
            moving(p.eye.o, i, lambda u: p.eye.at(float(nod(u)[0]))); c = out.set(t); bpy.context.scene.camera = c; rp.set(F.clean_rope(p.line), p.line[33], cam=c.location)
    fr.marks = lambda i: P0 if i / FPS < OV.CUT else {}; return fr
