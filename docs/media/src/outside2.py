"""Second version of the field: real trees in two depths with haze, a plain stand-in rover, soft ground with wheel tracks under it, the line on the rover.
The rover has the size of the one in the moving model of the website (site/scene/src/rover.js); it is only a stand-in, not a design."""
import math, json, os
import numpy as np, bpy
from mathutils import Matrix
import gs_mats as G, gs_env as E, gs_models as D
from gs_mats import M, N, srgb
from gs_models import obj, mesh, tube
from mission import T, Rot

MIDY, TRACK, R_, AXLES = 68.0, 208.0, 72.0, (-268.0, -88.0, 92.0)  # its middle beside the launcher's main shaft, half the track, wheel radius, places of the axles
SINK, DECK = 7.0, 142.0                                           # the wheels stand this deep in the loose soil; the deck above the lowest point of the wheels (site/scene/src/rover.js: DECK)
LIFT = DECK - SINK                                                # so much higher than on the ground stands the launcher (mm)


# ---------------------------------------------------------------------------------------------- trees
def _cards(r, c, n, size):
    """leaf bunches: little bent rhombuses at c, looking along n"""
    k = len(c); a = np.cross(n, r.normal(size=(k, 3))); a /= np.linalg.norm(a, axis=1)[:, None] + 1e-9; b = np.cross(n, a); s = (size * r.uniform(0.6, 1.35, k))[:, None]; q = r.uniform(0.45, 0.8, k)[:, None]
    V = np.stack([c - a * s, c - b * s * q - n * s * 0.25, c + a * s, c + b * s * q - n * s * 0.25], 1).reshape(-1, 3); return V, np.arange(4 * k).reshape(-1, 4)


def _tubes(P, seg=4):
    V, F, n = [], [], 0
    for p, r in P: v, f = tube(np.asarray(p, float), np.asarray(r, float), seg); V.append(v); F.append(f + n); n += len(v)
    return np.vstack(V), np.vstack(F)


def tree(seed, kind):
    """one tree, metres: leaves (V, F, direction out of the crown, dark inside), wood (V, F)"""
    r = np.random.default_rng(seed); h = 1.0; L, O, S, wood = [], [], [], []
    if kind == "bare":                                                                                      # branches with few leaves
        tips = []
        def grow(p, d, l, w, k):
            q = [p]; e = d.copy()
            for _ in range(4): e = e + r.normal(0, 0.16, 3) + [0, 0, 0.05]; e /= np.linalg.norm(e); q.append(q[-1] + e * l / 4)
            wood.append((q, np.linspace(w, w * 0.62, 5)))
            if k == 0: tips.append(q[-1]); return
            for _ in range(3 if k > 2 else 4): f = e + r.normal(0, 0.62, 3); f[2] += 0.12; f /= np.linalg.norm(f); grow(q[r.integers(2, 5)], f, l * r.uniform(0.6, 0.82), w * 0.6, k - 1)
        grow(np.array([0, 0, -0.02]), np.array([0, 0, 1.0]), 0.36, 0.016, 4); tips = np.array(tips); k = r.integers(0, len(tips), 900); c = tips[k] + r.normal(0, 0.018, (900, 3)); n = c - [0, 0, 0.55]; n /= np.linalg.norm(n, axis=1)[:, None]; n = n + r.normal(0, 0.6, n.shape); n /= np.linalg.norm(n, axis=1)[:, None]; L.append((c, n)); O.append(n); S.append(np.ones(900)); size = 0.010; blobs = []
    else:
        if kind == "fir": z = np.sort(r.uniform(0.06, 0.97, 46)); a = r.uniform(0, 6.283, 46); q = 0.17 * (1 - z) ** 0.8 * r.uniform(0.5, 1.05, 46); blobs = [(np.array([q[i] * math.cos(a[i]), q[i] * math.sin(a[i]), z[i]]), 0.028 + 0.055 * (1 - z[i]), 0.55) for i in range(46)]; size = 0.016; per = 100
        elif kind == "bush": blobs = [(np.array([r.normal(0, 0.42), r.normal(0, 0.42), r.uniform(0.1, 0.72)]), r.uniform(0.16, 0.30), 0.85) for _ in range(26)]; size = 0.058; per = 110
        else:
            wd, lo = (0.30, 0.20) if kind == "round" else (0.20, 0.14); blobs = []
            for _ in range(46):
                v = r.normal(size=3); v /= np.linalg.norm(v); u = r.uniform(0.45, 1.0); blobs.append((np.array([v[0] * wd * u, v[1] * wd * u, lo + (1 - lo) / 2 + v[2] * (1 - lo) / 2 * 0.86 * u]) * [1, 1, 1], r.uniform(0.055, 0.115) * (1.15 if v[2] < 0 else 1.0), 0.8))
            size = 0.0165; per = 125
        mid = np.mean([b[0] for b in blobs], 0)
        for c0, R, fl in blobs:
            v = r.normal(size=(per, 3)); v /= np.linalg.norm(v, axis=1)[:, None]; c = c0 + v * R * r.uniform(0.72, 1.16, per)[:, None] * [1, 1, fl]; g = c - mid; g /= np.linalg.norm(g, axis=1)[:, None] + 1e-9; n = v + 0.5 * g; n /= np.linalg.norm(n, axis=1)[:, None]; m = n + r.normal(0, 0.45, n.shape); m /= np.linalg.norm(m, axis=1)[:, None]; L.append((c, m)); O.append(n); S.append(np.clip(0.55 + 0.6 * (v @ (g.mean(0) if np.linalg.norm(g.mean(0)) > 0 else [0, 0, 1])), 0.2, 1.0))
        if kind != "bush": wood.append(([np.array([0, 0, -0.03]), np.array([0.004, 0, 0.25]), np.array([0, 0.006, 0.6])], [0.017, 0.012, 0.004]))
        for c0, R, fl in blobs[::3]:
            if kind in ("round", "tall"): wood.append(([np.array([0, 0, r.uniform(0.2, 0.45)]), (c0 + [0, 0, 0.3]) / 2 * [0.9, 0.9, 1], c0], [0.006, 0.004, 0.002]))
    c = np.vstack([q[0] for q in L]); n = np.vstack([q[1] for q in L]); V, F = _cards(r, c, n, size); out = np.repeat(np.vstack(O), 4, 0); sh = np.repeat(np.concatenate(S), 4); core = []
    for c0, R, fl in blobs: v, f = E.ico(1, seed + 7, 0.1, 1.0); core.append((v * R * [0.70, 0.70, 0.70 * fl] + c0, f))
    return V, F, out, sh, core, (_tubes(wood) if wood else None)


HAZE = (0.225, 0.262, 0.315)


def _hazy(n, shader, D_):
    """the air between: far things take the colour of the low sky"""
    lp = n.node("ShaderNodeCameraData"); f = n.sub(1.0, n.math("EXPONENT", n.mul(lp.outputs["View Distance"], -1.0 / D_))); e = n.node("ShaderNodeEmission"); e.inputs[0].default_value = (*HAZE, 1); e.inputs[1].default_value = 1.0
    m = n.node("ShaderNodeMixShader"); n.put(m.inputs[0], f); n.nt.links.new(shader.outputs[0], m.inputs[1]); n.nt.links.new(e.outputs[0], m.inputs[2]); return m


def _leaf(D_):
    n = N("leaves2"); o = n.attr("out", "Vector"); t = n.node("ShaderNodeVectorTransform", vector_type="NORMAL", convert_from="OBJECT", convert_to="WORLD"); n.put(t.inputs[0], o); g = n.geo().outputs["Normal"]; nm = n.vm("NORMALIZE", n.vm("ADD", n.vm("SCALE", t.outputs[0], scale=1.5), n.vm("SCALE", g, scale=0.6)))
    k = n.rnd(); c = n.ramp(k, [(0.0, srgb("#2c3a1a")), (0.3, srgb("#46552a")), (0.55, srgb("#5a6331")), (0.75, srgb("#75692f")), (0.88, srgb("#7d5a2a")), (1.0, srgb("#3a4a2c"))]); p = n.geo().outputs["Position"]; v = n.noise(p, 0.9, 3.0, 0.6); c = n.mix(n.mul(v, 0.55), c, srgb("#8a8a48")); c = n.mix(n.sub(1.0, n.attr("shade")), c, srgb("#141a0c"))
    d = n.node("ShaderNodeBsdfDiffuse"); n.put(d.inputs[0], c); n.put(d.inputs["Normal"], nm); tr = n.node("ShaderNodeBsdfTranslucent"); n.put(tr.inputs[0], n.mix(0.5, c, srgb("#a3a83c"))); n.put(tr.inputs["Normal"], nm); m = n.node("ShaderNodeMixShader"); m.inputs[0].default_value = 0.28; n.nt.links.new(d.outputs[0], m.inputs[1]); n.nt.links.new(tr.outputs[0], m.inputs[2]); return n.finish(_hazy(n, m, D_))


def _dark(name, col, D_): n = N(name); d = n.node("ShaderNodeBsdfDiffuse"); d.inputs[0].default_value = srgb(col); return n.finish(_hazy(n, d, D_))


def woods(h=11.0, seed=4, haze=430.0, arc=None):
    """trees and bushes far off in two depths, different kinds, standing in groups with gaps. h: height of a grown tree. arc: (middle, half width) in degrees, else all round"""
    r = np.random.default_rng(seed); lm, cm, wm = _leaf(haze), _dark("leaves2_in", "#161d0d", haze), _dark("bark2", "#3b3229", haze); src = []; kinds = ["round", "round", "round", "tall", "tall", "fir", "fir", "bare", "bare", "bush", "bush", "bush"]
    for i, k in enumerate(kinds):
        V, F, out, sh, core, wood = tree(900 + i, k); VV, FF, MI, n = [V], [list(q) for q in F], [0] * len(F), len(V)
        for v, f in core: VV.append(v); FF += [list(q + n) for q in f]; MI += [1] * len(f); n += len(v)
        if wood: v, f = wood; VV.append(v); FF += [list(q + n) for q in f]; MI += [2] * len(f); n += len(v)
        me = mesh("tree", np.vstack(VV), FF, [lm, cm, wm], np.array(MI), smooth=0); o3 = np.zeros((n, 3), np.float32); o3[:, 2] = 1; o3[:len(V)] = out; s1 = np.ones(n, np.float32); s1[:len(V)] = sh; me.attributes.new("out", "FLOAT_VECTOR", "POINT").data.foreach_set("vector", o3.ravel()); me.attributes.new("shade", "FLOAT", "POINT").data.foreach_set("value", s1); src.append(obj("tree", me, "ENV"))
    P, Q, I = [], [], []; am, aw = (math.radians(arc[0]), math.radians(arc[1])) if arc else (0.0, math.pi); dens = lambda a, s: 0.5 + 0.5 * math.sin(a * 7 + s) * math.sin(a * 17.3 + 2.1 * s) + 0.25 * math.sin(a * 41 + s)
    def put(n, d0, d1, ids, s0, s1, gap, s):
        for _ in range(int(n * aw / math.pi)):
            a = am + r.uniform(-aw, aw)
            if dens(a, s) < gap: continue
            d = r.uniform(d0, d1); P.append((d * math.cos(a), d * math.sin(a), -0.1)); Q.append(r.uniform(s0, s1)); I.append(ids[r.integers(len(ids))])
    big = [0, 1, 2, 0, 1, 2, 3, 4, 5, 6, 7, 8]
    put(1250, 175, 250, big, 0.62 * h, 1.18 * h, 0.12, 0.3); put(900, 165, 180, [9, 10, 11], 0.12 * h, 0.30 * h, -1, 0.0); put(1500, 252, 275, [9, 10, 11], 0.30 * h, 0.62 * h, -1, 0.0); put(330, 98, 135, [0, 1, 2, 3, 4, 7, 8, 8], 0.38 * h, 0.72 * h, 0.62, 1.7); put(520, 92, 130, [9, 10, 11], 0.07 * h, 0.17 * h, 0.40, 1.7)
    k = len(P); print(k, "trees and bushes"); return E.scatter("woods", src, np.array(P), np.c_[np.zeros(k), np.zeros(k), r.uniform(0, 6.283, k)], np.array(Q), np.array(I))


def field_haze(D_=430.0):
    """the flat green far away also goes into the haze, and is less green"""
    m = bpy.data.objects["farfield"].data.materials[0]; nt = m.node_tree; out = [q for q in nt.nodes if q.type == "OUTPUT_MATERIAL"][0]; l = out.inputs["Surface"].links[0]; sh = l.from_node; nt.links.remove(l)
    n = N.__new__(N); n.__dict__.update({"nt": nt, "m": m, "out": out, "_c": {}}); h = _hazy(n, sh, D_ * 0.55); nt.links.new(h.outputs[0], out.inputs["Surface"])


# ---------------------------------------------------------------------------------------------- the rover
def _prism(b, o, y0, y1, m, bev=3.0):
    import bmesh
    bm = bmesh.new(); f = bm.faces.new([bm.verts.new((x, y0, z)) for x, z in o]); e = bmesh.ops.extrude_face_region(bm, geom=[f])
    for v in e["geom"]:
        if isinstance(v, bmesh.types.BMVert): v.co.y = y1
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if bev: bmesh.ops.bevel(bm, geom=list(bm.edges), offset=bev, segments=2, affect="EDGES", profile=0.5)
    b._bm(bm, m)


def _tyre():
    """black rubber with dried soil on it"""
    n = N("tyre2"); p = n.mm(); a = n.noise(p, 0.045, 5.0, 0.72); c = n.noise(p, 0.6, 3.0, 0.6); w = n.remap(n.add(n.mul(a, 0.75), n.mul(c, 0.25)), 0.44, 0.66, 0.05, 0.85, smooth=True); return n.finish(n.bsdf(base=n.mix(w, srgb("#1a1a1b"), srgb("#6d4a31")), rough=n.add(0.62, n.mul(w, 0.3)), spec=0.35, normal=n.bump(c, 0.00025, 1.0, n.bevel(0.0008))))


class Rover:
    """plain, dark, six wheels, flat deck. x = 0 is under the launcher's main shaft, the ground is at 0"""
    def __init__(s, col="BASE"):
        P = G.plain("rover_paint", (0.040, 0.043, 0.049, 1), 0.50, 0.45, coat=0.05, bev=0.0012); Q = G.plain("rover_metal", (0.13, 0.135, 0.145, 1), 0.42, 0.5, bev=0.0006, metal_=0.6); Y = _tyre()
        s.root = D.bpy.data.objects.new("rover", None); D.coll(col).objects.link(s.root); b = D.Build(); y = MIDY; X = lambda q: [(1000 * a, 1000 * c) for a, c in q]
        _prism(b, X([(-.352, .092), (.176, .092), (.196, .104), (.196, .118), (.166, .134), (-.334, .134), (-.352, .124)]), y - 128, y + 128, P, 3.5); _prism(b, X([(-.344, .134), (.158, .134), (.158, .142), (-.344, .142)]), y - 158, y + 158, P, 1.5)
        for sd in (-1, 1):
            z0, z1 = sorted((y + sd * 146, y + sd * 160))
            for x0, h0, x1, h1 in ((-268, 110, -88, 86), (-88, 86, 92, 110)):
                l = math.hypot(x1 - x0, h1 - h0); u, v = (x1 - x0) / l * 8, (h1 - h0) / l * 8; _prism(b, [(x0 - v, h0 + u), (x0 + v, h0 - u), (x1 + v, h1 - u), (x1 - v, h1 + u)], z0, z1, Q, 2.0)
            for x in AXLES: _prism(b, [(x - 10, 58), (x + 10, 58), (x + 10, 118), (x - 10, 118)], z0, z1, Q, 2.0); b.cyl((x, y + sd * 146, R_), (x, y + sd * 192, R_), 10, Q)
        s.body = b.make("rover_body", col, s.root); s.wheels = []; w = 26.0
        prof = np.array([(48, -w + 4), (50, -w), (60, -w), (65.5, -w + 3), (68, -w + 8), (68, w - 8), (65.5, w - 3), (60, w), (50, w), (48, w - 4), (46, 4), (46, -4), (48, -w + 4)]); seg = 56; t = np.arange(seg) / seg * 2 * math.pi
        V = np.array([(q * math.cos(a), h, q * math.sin(a)) for a in t for q, h in prof]); m = len(prof); F = [[i * m + j, i * m + j + 1, ((i + 1) % seg) * m + j + 1, ((i + 1) % seg) * m + j] for i in range(seg) for j in range(m - 1)]
        for sd in (-1, 1):
            for x in AXLES:
                b = D.Build(); b._add(V, F, Y); b.cyl((0, -17, 0), (0, 17, 0), 15, Q)
                for i in range(6): c = np.array([math.cos(i * math.pi / 3), 0, math.sin(i * math.pi / 3)]); bb = D.Build(); bb.box((12, -7, -4.8), (49, 7, 4.8), Q, 1.0); vv = np.vstack(bb.v) @ np.array([[c[0], 0, c[2]], [0, 1, 0], [-c[2], 0, c[0]]]); b._add(vv, bb.f, Q)
                for i in range(20):
                    a = (i + 0.5) / 20 * 2 * math.pi; c = (math.cos(a), math.sin(a)); bb = D.Build(); bb.box((65.5, -w + 1, -3.0), (R_, w - 1, 3.0), Y, 0.8, 1); vv = np.vstack(bb.v) @ np.array([[c[0], 0, c[1]], [0, 1, 0], [-c[1], 0, c[0]]]); b._add(vv, bb.f, Y)
                o = b.make("rover_wheel", col, s.root); s.wheels.append((o, (x, y + sd * TRACK, R_)))
        s.set(np.zeros(3), 0.0)
    def set(s, p, rolled, back=0.0):
        """p: place of x = 0 on the ground (mm), rolled: way since the start (mm)"""
        s.root.matrix_basis = D.mat(T((p[0], p[1], p[2] - SINK)))
        for i, (o, c) in enumerate(s.wheels): o.matrix_basis = D.mat(T(c) @ Rot((0, 1, 0), math.degrees(rolled / R_) + 23.0 * i))


# ---------------------------------------------------------------------------------------------- ground under the rover
class Bank(E.Field):
    """a field with one gentle slope that goes up along x near (0, 0) and runs out after about 3 m"""
    def __init__(s, *a, deg=8.0, size=2.6, **kw): s.k, s.size = math.tan(math.radians(deg)), size; super().__init__(*a, **kw)
    def lie(s, x, y): x, y = np.asarray(x, float), np.asarray(y, float); return s.k * x * np.exp(-(np.hypot(x, y) / s.size) ** 4)
    def z(s, x, y, micro=True): return super().z(x, y, micro) + s.lie(x, y)


def track_z(f, x, y, px, py, front, rough=0.55, parts=False):
    """the field's height with two pressed tracks (metres). px, py: the rover's place, front: the tracks end here"""
    lie = f.lie(x, y) if hasattr(f, "lie") else 0.0; h = f.z(x, y) - lie; d = np.maximum(np.maximum(px - 0.50 - x, x - px - 0.95), np.abs(y - py) - 0.30); w = np.clip(1 - d / 0.25, 0, 1); h = h * (1 - (1 - rough) * w * w * (3 - 2 * w)); n = f._s(f.b, x, y, f.dx)
    e, g = np.clip((front - x) / 0.03, 0, 1), h
    for sd in (-1, 1):
        q = np.abs(y - py - sd * TRACK / 1000); u = np.clip((0.036 - q) / 0.012, 0, 1); u = u * u * (3 - 2 * u); z = -SINK / 1000 + 0.0016 * np.sin(x * 2 * math.pi / 0.0226) + 0.0008 * n; g = g * (1 - u) + z * u + 0.0075 * np.exp(-((q - 0.043) / 0.010) ** 2) * (0.7 + 0.5 * n)
    return (h + lie, g + lie) if parts else h + (g - h) * e + lie


def soft_ground(f, px, py, front, x0, x1, half=0.50, step=0.004, clods=9000, seed=41):
    """fine ground round the rover, laid over the coarse one, and loose clods on it"""
    g = bpy.data.objects["ground"]; v = np.empty(len(g.data.vertices) * 3, np.float32); g.data.vertices.foreach_get("co", v); v = v.reshape(-1, 3).astype(float); X = np.unique(v[:, 0]); n = len(X); Yv = v[::n, 1]; Z = v[:, 2].reshape(-1, n); X = v[:n, 0]
    x, y = np.arange(x0, x1, step), np.arange(py - half, py + half, step); gx, gy = np.meshgrid(x, y); i = np.clip(np.searchsorted(X, gx) - 1, 0, n - 2); j = np.clip(np.searchsorted(Yv, gy) - 1, 0, len(Yv) - 2); a, b = (gx - X[i]) / (X[i + 1] - X[i]), (gy - Yv[j]) / (Yv[j + 1] - Yv[j])
    co = (Z[j, i] * (1 - a) + Z[j, i + 1] * a) * (1 - b) + (Z[j + 1, i] * (1 - a) + Z[j + 1, i + 1] * a) * b; e = np.minimum(np.minimum(gx - x0, x1 - gx), np.minimum(gy - py + half, py + half - gy)); w = np.clip(e / 0.14, 0, 1); w = w * w * (3 - 2 * w); fa, fb = track_z(f, gx, gy, px, py, front, parts=True); h = co + 0.0015 + (fa - co) * w; dz = (fb - fa) * w
    ix = np.array([0 < k < n - 1 and X[k - 1] >= x0 and X[k + 1] <= x1 for k in range(n)]); iy = np.array([0 < k < len(Yv) - 1 and Yv[k - 1] >= py - half and Yv[k + 1] <= py + half for k in range(len(Yv))]); Z = Z.copy(); Z[np.ix_(iy, ix)] -= 0.09; v[:, 2] = Z.ravel(); g.data.vertices.foreach_set("co", v.astype(np.float32).ravel()); g.data.update()
    m, k = len(x), len(y); q = np.arange(k - 1)[:, None] * m + np.arange(m - 1)[None]; me = mesh("ground2", np.c_[gx.ravel(), gy.ravel(), (h + dz * np.clip((front - gx) / 0.03, 0, 1)).ravel()], np.stack([q, q + 1, q + m + 1, q + m], -1).reshape(-1, 4), g.data.materials[0], smooth=0); me.shade_smooth(); t = sum(np.exp(-((np.abs(gy - py - s * TRACK / 1000)) / 0.03) ** 2) for s in (-1, 1)) * (gx < front); me.attributes.new("moist", "FLOAT", "POINT").data.foreach_set("value", (0.55 * t).ravel().astype(np.float32)); go = obj("ground2", me, "ENV")
    r = np.random.default_rng(seed); u = r.random(clods); p = -1.8; sz = (0.0022 ** p + u * (0.013 ** p - 0.0022 ** p)) ** (1 / p); a, b = r.uniform(x0 + 0.05, x1 - 0.05, clods), r.uniform(py - half + 0.05, py + half - 0.05, clods); q = np.minimum(np.abs(b - py - TRACK / 1000), np.abs(b - py + TRACK / 1000)); keep = ~((q < 0.030) & (a < front + 0.02) & (sz > 0.003)); a, b, sz = a[keep], b[keep], sz[keep]
    s2 = []; sm = E.soil_mat("crumb2", True)
    for i in range(8): vv, ff = E.ico(2, 170 + i, 0.24, 0.72); s2.append(obj("e", mesh("e", vv, ff, sm, smooth=0), "ENV")); s2[-1].data.shade_smooth()
    E.scatter("clods2", s2, np.c_[a, b, track_z(f, a, b, px, py, front) + sz * r.uniform(-0.2, 0.4, len(a))], r.uniform(0, 6.283, (len(a), 3)) * [0.12, 0.12, 1], sz, r.integers(0, 8, len(a)))
    def press(to):
        """the tracks reach as far as x = to"""
        me.vertices.foreach_set("co", np.c_[gx.ravel(), gy.ravel(), (h + dz * np.clip((to - gx) / 0.03, 0, 1)).ravel()].astype(np.float32).ravel()); me.update()
    return press


NOSE = [(0.090, -0.020, 0.024, 0.0125), (0.108, 0.002, 0.026, 0.0150), (0.094, 0.021, 0.022, 0.0110)]      # the soil that the nose pushed up when the dart came down: x, y, radius, height (m)


def nose_clods(f, k=150, seed=57):
    """loose clods before the nose and along the body, so that the dart sits in the soil and not on it"""
    r = np.random.default_rng(seed); a = np.r_[r.normal(0.100, 0.022, k), r.uniform(-0.085, 0.07, k // 2)]; b = np.r_[r.normal(-0.004, 0.026, k), r.choice([-1, 1], k // 2) * r.uniform(0.027, 0.050, k // 2)]; n = len(a); u = r.random(n); p = -1.6; lo, hi = 0.0026, np.r_[np.full(k, 0.0095), np.full(k // 2, 0.0065)]; sz = (lo ** p + u * (hi ** p - lo ** p)) ** (1 / p)
    keep = ~((a < 0.094) & (np.abs(b) < 0.017 + sz * 0.6)); a, b, sz = a[keep], b[keep], sz[keep]; sm = E.soil_mat("crumb3", True); src = []
    for i in range(8): v, g = E.ico(3, 210 + i, 0.24, 0.72); src.append(obj("n", mesh("n", v, g, sm, smooth=0), "ENV")); src[-1].data.shade_smooth()
    E.scatter("clods3", src, np.c_[a, b, f.z(a, b) + sz * r.uniform(-0.15, 0.35, len(a))], r.uniform(0, 6.283, (len(a), 3)) * [0.25, 0.25, 1], sz, r.integers(0, 8, len(a)))


# ---------------------------------------------------------------------------------------------- the line, with the launcher standing on the rover
def rope_up(m, t, shift=0.0, i=33):
    """the line's points (mm, mission frame) with the launcher LIFT higher and shift further on; the end at the dart stays where it is"""
    q = m.rope(t).copy(); a, b = q[i].copy(), q[-1].copy(); d = np.array([shift, 0, LIFT]); n = a + d; s = ((q[i:, 0] - a[0]) / (b[0] - a[0] if abs(b[0] - a[0]) > 1 else 1.0))[:, None]; k = np.linalg.norm(b - n) / max(np.linalg.norm(b - a), 1.0); dev = q[i:] - (a + s * (b - a)); q[:i] += d; q[i:] = n + s * (b - n) + dev * min(k, 1.0); return q


class Line2:
    """the line, never thinner in the picture than px pixels at 1280 wide (its true thickness is 1 mm, too thin to be seen against the sky)"""
    def __init__(s, cam, px=1.9, thin=0.5): s.cam, s.px, s.thin = cam, px, thin
    def set(s, p, lip=None, name="rope", cam=None):
        """p: points in mm in the scene, lip: the place (mm) where it leaves the rail; before that it is drawn thinner"""
        for o in [o for o in bpy.data.objects if o.name.startswith(name)]: me = o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(me)
        if p is None or len(p) < 3: return
        q = D.resample(p, 2.0); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; c = np.array(cam if cam is not None else s.cam.location) * 1000; dist = np.linalg.norm(q - c, axis=1); dia = s.px * dist / (s.cam.data.lens / s.cam.data.sensor_width * 1280.0)
        if lip is not None: k = L[np.linalg.norm(q - lip, axis=1).argmin()]; dia = dia * (s.thin + (1 - s.thin) * np.clip((L - k) / 250.0, 0, 1))
        near = dia < 1.0; edge = np.flatnonzero(np.diff(near.astype(int))) + 1; V, F, n = [], [], 0
        for i in np.split(np.arange(len(q)), edge):
            if len(i) < 2: continue
            i = np.r_[i, min(i[-1] + 1, len(q) - 1)] if i[-1] < len(q) - 1 else i
            v, f = D.braid(q[i], 1.0) if near[i[0]] and len(i) > 4 else D.tube(q[i], 0.5 * np.maximum(dia[i], 1.0), 8); V.append(v); F.append(f + n); n += len(v)
        s.o = obj(name, mesh(name, np.vstack(V) * 0.001, np.vstack(F), G.rope(), smooth=80), "LINE")


def write_json(path): json.dump(dict(what="stand-in rover of the films, same as site/scene/src/rover.js; millimetres, x forward, 0 is under the launcher's main shaft", deck=DECK, deck_x=[-344, 158], deck_y=[MIDY - 158, MIDY + 158], body_x=[-352, 196], wheel_radius=R_, wheel_width=52, axles=AXLES, half_track=TRACK, middle_y=MIDY), open(path, "w"), indent=1)
