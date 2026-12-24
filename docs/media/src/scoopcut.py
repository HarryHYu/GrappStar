"""What the film o_scoop_cut needs: dry sand cut open along the middle of the scoop. The grains of the cut face are real little stones; where they go comes from
data/scoop_cut.npz (export_scoop.py: the scoop's path from the pull calculation, the sand from a small calculation of its own). Metres. x here = minus the way of the pull: it goes to the left."""
import os, math, bpy
import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter, gaussian_filter1d
from scipy.spatial import cKDTree
import gs_env as E, gs_mats as G, gs_models as D
from gs_mats import N, srgb
from gs_models import mesh, obj
Q_ = 2e-5
FACE = 0.0                                                     # the middle of the scoop is in the plane of the cut
HEAP = 0.70                                                    # the flat calculation cannot let sand run off to the sides, so its heap is too high: drawn a third lower


def ss(a, b, x): u = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return u * u * (3 - 2 * u)
def rgb(h): return np.array(srgb(h)[:3])


class Data:
    """scoop and grains for every place of the pull p (m)"""
    def __init__(s, file=None):
        d = np.load(file or os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "scoop_cut.npz")); s.d = {k: d[k] for k in d.files}; d = s.d; s.keys, s.P = d["keys"].astype(float), d["path"].astype(float); s.home = np.c_[d["first_x"], d["first"][:, 1]].astype(float) * Q_; s.moved = d["moved"]
        first = np.stack([d["first_x"], d["first"][:, 1]], 1).astype(np.int32)[s.moved]; s.K = np.zeros((len(s.keys), len(s.moved), 2), np.float32); s.K[0] = first * Q_; s.K[1:] = (first + np.cumsum(np.stack([d["dx"], d["dz"]], -1).astype(np.int32), 0)) * Q_; s.end = float(s.P[-1, 0]); s.last = float(s.keys[-1]); s.grain = float(d["grain"]) / 1000
        s.px = 0.2; s.lo = d["cut"].min(0) - 4; sz = ((d["cut"].max(0) - s.lo + 4) / s.px).astype(int); im = np.zeros(sz[::-1], bool); o = 0          # the cut of the scoop as a picture, 0.2 mm a dot
        for k in d["cut_n"]: m = Image.new("1", tuple(int(v) for v in sz)); ImageDraw.Draw(m).polygon([tuple(v) for v in ((d["cut"][o:o + k] - s.lo) / s.px)], fill=1); im ^= np.asarray(m); o += k
        s.im = im

        L = s.grains(s.last) - s.pose(s.last)[:2]; c, q = math.cos(s.P[-1, 3]), math.sin(s.P[-1, 3]); u, v = L[:, 0] * c + L[:, 1] * q, -L[:, 0] * q + L[:, 1] * c; s.wedge = np.clip(d["wedge"] / 200.0, 0, 1) ** 2 * ss(-0.020, 0.004, u) * ss(-0.002, 0.001, np.where(u > 0.115, 1.0, v))          # the sand that goes along with the blade in the last centimetre, above and in front of it (not what falls in behind)

    def pose(s, p): return [float(np.interp(p, s.P[:, 0], s.P[:, k])) for k in (1, 2, 3, 4, 5)]              # x, z, angle, force, angle of the line

    def grains(s, p):
        X = s.home.copy(); k = int(np.clip(np.searchsorted(s.keys, p, "right") - 1, 0, len(s.keys) - 2)); u = float(np.clip((p - s.keys[k]) / (s.keys[k + 1] - s.keys[k]), 0, 1)); X[s.moved] = s.K[k] * (1 - u) + s.K[k + 1] * u; X[:, 1] = np.where(X[:, 1] > 0, X[:, 1] * HEAP, X[:, 1]); return X

    def inside(s, X, p):
        """which grains stand where the scoop is"""
        x, z, a = s.pose(p)[:3]; c, q = math.cos(a), math.sin(a); L = X - [x, z]; u = ((np.c_[L[:, 0] * c + L[:, 1] * q, -L[:, 0] * q + L[:, 1] * c] * 1000 - s.lo) / s.px).astype(int); ok = ((u >= 0) & (u < np.array(s.im.shape)[::-1])).all(1); r = np.zeros(len(X), bool); r[ok] = s.im[u[ok, 1], u[ok, 0]]; return r

    def matrix(s, p):
        """scoop (m, origin at the root of the arm, nose to the left) -> scene"""
        x, z, a = s.pose(p)[:3]; c, q = math.cos(a), math.sin(a); return np.array([[c, 0, q, -x], [0, 1, 0, FACE], [-q, 0, c, z], [0, 0, 0, 1.0]])


# ---------------------------------------------------------------------------------------------- colours
PAL = ["#cfae7c", "#b38653", "#dcc698", "#a67747", "#c6a06c", "#bd9058", "#e0cda4", "#9a6c41"]


def layers(x, z, r):
    """colour of the undisturbed sand: layers 9 to 20 mm thick, a little wavy"""
    w = z + 0.0022 * np.sin(x * 14 + 0.6) + 0.0014 * np.sin(x * 37 + z * 30) ; e = -np.cumsum([0.0, 0.011, 0.013, 0.010, 0.017, 0.012, 0.015, 0.011, 0.020, 0.013, 0.016, 0.012, 0.019, 0.014, 0.016, 0.03, 0.03]); k = np.clip(np.searchsorted(-e, -(w + 0.0006 * r.standard_normal(len(w)))) - 1, 0, 15); i = np.array([0, 1, 2, 3, 4, 1, 6, 5, 7, 2, 1, 4, 3, 6, 5, 1])[k]; return np.array([rgb(h) for h in PAL])[i]


def sand_mat(name, kind):
    """kind: grain (one stone, colour from its point), wall (behind the grains), top (the ground)"""
    n = N(name)
    if kind == "grain": c = n.node("ShaderNodeAttribute", attribute_type="INSTANCER", attribute_name="tone").outputs["Color"]; g = n.node("ShaderNodeAttribute", attribute_type="INSTANCER", attribute_name="glow").outputs["Fac"]; nrm = None; ro = 0.62
    else:
        c = n.attr("tone", "Color"); g = n.attr("glow"); p = n.vm("SCALE", n.geo().outputs["Position"], scale=1000.0); f = n.voro(p, 0.8, "F1"); q = n.noise(p, 0.9, 3.0, 0.7); c = n.mix(n.mul(n.remap(q, 0.35, 0.7), 0.35), c, srgb("#8f6b42")); nrm = n.bump(n.add(n.mul(f, -1.0), q), 0.0005 if kind == "wall" else 0.0004, 0.9); ro = 0.9
    b = n.bsdf(base=c, rough=ro, spec=0.3, normal=nrm, emit=(1.0, 0.33, 0.035, 1)); s = n.node("ShaderNodeValue"); s.name = "GLOW"; s.outputs[0].default_value = 0.0; n.put(b.inputs["Emission Strength"], n.mul(g, s.outputs[0])); return n.finish(b)


def attr(me, name, ty, key, v):
    a = me.attributes.get(name) or me.attributes.new(name, ty, "POINT"); a.data.foreach_set(key, np.asarray(v, np.int32 if ty == "INT" else np.float32).ravel())


class Stones:
    """many little stones, one copy per point; set() puts them somewhere else"""
    def __init__(s, name, n, mat, r, sub=2, kinds=8):
        src = []
        for i in range(kinds): v, f = E.ico(sub, 1300 + i, 0.16, 0.85, 1.5); src.append(obj("c", mesh("c", v, f, mat, smooth=0), "ENV")); src[-1].data.shade_smooth()
        s.n = n; s.o = E.scatter(name, src, np.zeros((n, 3)), r.uniform(0, 6.283, (n, 3)), np.ones(n), r.integers(0, kinds, n)); me = s.o.data; attr(me, "tone", "FLOAT_COLOR", "color", np.ones((n, 4))); attr(me, "glow", "FLOAT", "value", np.zeros(n))
    def tone(s, c): attr(s.o.data, "tone", "FLOAT_COLOR", "color", np.c_[c, np.ones(len(c))])
    def glow(s, g): attr(s.o.data, "glow", "FLOAT", "value", g)
    def set(s, P, scl): me = s.o.data; me.vertices.foreach_set("co", np.asarray(P, np.float32).ravel()); attr(me, "scl", "FLOAT", "value", scl); me.update(); s.o.update_tag()


class Sand:
    HALF = 0.075                                               # half the width of the blade
    def __init__(s, d, mid=0.33, top_n=70000):
        s.d = d; r = np.random.default_rng(8); H = d.home; n = len(H); s.r_y = r.uniform(0.0002, 0.0015, n); s.size = d.grain * np.clip(r.normal(0.60, 0.09, n), 0.42, 0.9) * np.where(r.random(n) < 0.012, 1.55, 1.0)
        c = layers(H[:, 0], H[:, 1], r); s.plain = c.copy(); u = r.random(n); c = c * r.uniform(0.78, 1.16, n)[:, None]; c[u < 0.030] = rgb("#5b4431"); c[u > 0.965] = rgb("#f6eeda"); s.c = np.clip(c, 0, 0.95)
        s.mats = [sand_mat("sand_grain", "grain"), sand_mat("sand_wall", "wall"), sand_mat("sand_top", "top")]; s.g = Stones("grains", n, s.mats[0], r); s.g.tone(s.c); s.g.glow(d.wedge)
        # the ground: fine near the cut, coarse far away
        s.f = E.Field(6, step=0.0016, rough=0.42); X = E.graded(-mid, 0.0017, 0.56, 60.0, 1.12); Y = E.graded(0.0, 0.0017, 0.20, 60.0, 1.05); Y = Y[Y >= -1e-9] + 0.0008; s.X, s.Y = X, Y; s.gx, s.gy = np.meshgrid(X, Y); s.base = s.f.z(s.gx, s.gy) * ss(0.0, 0.035, s.gy) * (1 - 0.8 * ss(0.4, 1.2, s.gy)); s.fade = lambda y: 1 - ss(s.HALF - 0.012, s.HALF + 0.062, y)
        nx, ny = len(X), len(Y); i = np.arange(ny - 1)[:, None] * nx + np.arange(nx - 1)[None]; F = np.stack([i, i + 1, i + nx + 1, i + nx], -1).reshape(-1, 4); s.top = obj("ground", mesh("ground", np.c_[s.gx.ravel(), s.gy.ravel(), s.base.ravel()], F, s.mats[2], smooth=0), "ENV"); s.top.data.shade_smooth()
        v = s.f._s(s.f.a2, s.gx * 4, s.gy * 4, 0.02).ravel(); m = np.clip(0.5 + 0.22 * v, 0, 1)[:, None]; attr(s.top.data, "tone", "FLOAT_COLOR", "color", np.c_[rgb("#cfae7c") * m + rgb("#b99463") * (1 - m), np.ones(len(v))]); attr(s.top.data, "glow", "FLOAT", "value", np.zeros(len(v)))
        # the wall behind the grains: columns from the bottom up to the ground, pushed back where there is a hollow
        s.wx = np.arange(d.home[:, 0].min() + 0.004, d.home[:, 0].max() - 0.004, 0.0019); s.wt = 1 - np.linspace(1, 0, 130) ** 1.25; a, b = len(s.wx), len(s.wt); i = np.arange(b - 1)[:, None] * a + np.arange(a - 1)[None]; F = np.stack([i, i + a, i + a + 1, i + 1], -1).reshape(-1, 4)
        s.wall = obj("wall", mesh("wall", np.zeros((a * b, 3)), F, s.mats[1], smooth=0), "ENV"); s.wall.data.shade_smooth()
        # loose grains lying on the ground, each one goes with a grain of the calculation that lies at the top
        up = np.where(H[:, 1] > -1.6 * d.grain)[0]; k = r.integers(0, len(up), top_n); s.tp = up[k]; s.ty = 0.0012 + 0.34 * r.random(top_n) ** 1.8; s.tj = r.uniform(-0.0006, 0.0006, top_n); q = 1 - 3.4; s.ts = (0.00042 ** q + r.random(top_n) * (0.0022 ** q - 0.00042 ** q)) ** (1 / q); s.tz = r.uniform(-0.2, 0.5, top_n); u = r.random(top_n); c = np.array([rgb(h) for h in ("#cfae7c", "#dcc698", "#b98a55", "#c79a62")])[r.integers(0, 4, top_n)] * r.uniform(0.75, 1.15, top_n)[:, None]; c[u < 0.04] = rgb("#5b4431"); s.t = Stones("loose", top_n, s.mats[0], r); s.t.tone(np.clip(c, 0, 0.95)); s.t.glow(d.wedge[s.tp] * (1 - ss(0.02, 0.07, s.ty)))

    def set(s, p, lit=0.0):
        d = s.d; X = d.grains(p); hide = d.inside(X, p); r = 0.0011 + d.grain; x0, z0 = d.home[:, 0].min(), -0.23; nx, nz = int((d.home[:, 0].max() - x0) / r) + 2, int(0.42 / r); M_, _, _ = np.histogram2d(X[:, 0], X[:, 1], bins=(nx, nz), range=((x0, x0 + nx * r), (z0, z0 + nz * r))); full = r * r / d.grain ** 2
        xc, zc = x0 + (np.arange(nx) + 0.5) * r, z0 + (np.arange(nz) + 0.5) * r; gx, gz = np.meshgrid(xc, zc, indexing="ij"); body = d.inside(np.c_[gx.ravel(), gz.ravel()], p).reshape(nx, nz); rho = np.maximum(gaussian_filter(M_ / full, 1.3), gaussian_filter(body.astype(float), 0.6) * (gz < 0.02)); sandy = gaussian_filter(M_ / full, (1.0, 0.7)) > 0.42
        ht = np.where(sandy.any(1), zc[nz - 1 - sandy[:, ::-1].argmax(1)] + 0.35 * r, -0.2); ht = np.minimum(gaussian_filter1d(ht, 1.0), ht + 0.0015); far = (xc < x0 + 0.02) | (xc > xc[-1] - 0.02); ht[far] = np.median(ht[~far][:20]); s.h = lambda x: np.interp(x, xc, ht)
        # the ground
        hh = s.h(-s.gx) * s.fade(s.gy); z = s.base * (1 - 0.5 * np.clip(np.abs(hh) / 0.01, 0, 1)) + hh; co = np.c_[s.gx.ravel(), s.gy.ravel(), z.ravel()]; me = s.top.data; me.vertices.foreach_set("co", co.astype(np.float32).ravel()); me.update()
        # the wall
        h = s.h(s.wx); zz = -0.225 + s.wt[:, None] * (h + 0.225)[None]; xx = np.broadcast_to(s.wx, zz.shape); i, j = np.clip((xx - x0) / r - 0.5, 0, nx - 1.001), np.clip((zz - z0) / r - 0.5, 0, nz - 1.001); a, b = i.astype(int), j.astype(int); u, v = i - a, j - b; q = rho[a, b] * (1 - u) * (1 - v) + rho[a + 1, b] * u * (1 - v) + rho[a, b + 1] * (1 - u) * v + rho[a + 1, b + 1] * u * v
        hx, hz, a = d.pose(p)[:3]; hollow = ss(0.50, 0.15, q) * ss(hx - 0.020, hx - 0.002, xx) * ss(hx + 0.13, hx + 0.11, xx) * ss(0.0, 0.004, h[None] - zz); y = 0.0010 + 0.055 * hollow; me = s.wall.data; me.vertices.foreach_set("co", np.stack([-xx, y, zz], -1).astype(np.float32).ravel()); _, k = cKDTree(X).query(np.c_[xx.ravel(), zz.ravel()], workers=1); attr(me, "tone", "FLOAT_COLOR", "color", np.c_[s.plain[k] * 0.72, np.ones(len(k))]); attr(me, "glow", "FLOAT", "value", d.wedge[k] * (1 - hollow.ravel())); me.update()
        s.g.set(np.c_[-X[:, 0], s.r_y, X[:, 1]], np.where(hide, 0.0, s.size)); w = s.fade(s.ty); x = d.home[s.tp, 0] + s.tj + w * (X[s.tp, 0] - d.home[s.tp, 0]); b = s.f.z(-x, s.ty, False) * ss(0.0, 0.035, s.ty); hh = s.h(x) * w; s.t.set(np.c_[-x, s.ty, b * (1 - 0.5 * np.clip(np.abs(hh) / 0.01, 0, 1)) + hh + s.ts * s.tz], s.ts)
        for m in s.mats: m.node_tree.nodes["GLOW"].outputs[0].default_value = lit


class Scoop:
    def __init__(s, d, col="#ff6a13", whole=True):
        body = G.tpu("scoop", col); n = N("scoop_cut"); p = n.mm(); q = n.noise(p, 2.0, 3.0, 0.6); cut = n.finish(n.bsdf(base=n.mix(n.mul(q, 0.3), srgb("#ff7d26"), srgb("#f2600c")), rough=0.5, spec=0.35)); s.o = []
        for k, m in (("body", [body, cut]), ("coins", [G.metal("coin", (0.78, 0.60, 0.34, 1), 0.34, 0.2, (0, 0, 0), dirt=False, scale=0.1)] * 2)):
            v, f = d.d[k + "_v"].astype(float) * [-0.001, 0.001, 0.001], d.d[k + "_f"][:, ::-1]; t = v[f]; flat = np.abs(t[..., 1]).max(1) < 1e-6
            if whole: f = f[~flat]; f = np.vstack([f, f[:, ::-1] + len(v)]); v = np.vstack([v, v * [1, -1, 1]]); flat = np.zeros(len(f)); v, f = D.weld(v, f, 1e-6)
            o = obj("scoop_" + k, mesh("scoop_" + k, v, f, m, flat.astype(int), smooth=30), "SCOOP"); o["print_up"] = (-math.cos(math.radians(14)), 0.0, math.sin(math.radians(14))); o["dirt"] = 0.0; o["dirt_z"] = -1.0; s.o.append(o)
        s.d = d
    def set(s, p):
        for o in s.o: o.matrix_world = D.Matrix(s.d.matrix(p))


class Cord:
    """tied through the hole of the arm; first it lies loose on the sand, then it is one straight piece"""
    def __init__(s, d, col, thick=2.6): s.d, s.m, s.t = d, G.rope("cord", col), thick
    def set(s, p, slack, sand):
        d, t = s.d, s.t / 1000; e = (d.matrix(p) @ [-d.d["eye"][0] / 1000, 0, d.d["eye"][1] / 1000, 1])[:3]; a = d.pose(p)[4]; q = np.array([-math.cos(a), 0, math.sin(a)]); f = e + q * 0.016; L = np.linspace(0, 1.3, 320)[:, None]; P = f + q * L; l = L[:, 0]
        if slack > 0:                                              # it lies in loose bends on the ground behind the cut
            y = 0.012 * ss(0, 0.05, l) + 0.030 * ss(0.03, 0.16, l) * (0.5 - 0.5 * np.cos(l * 17)); g = sand.h(-P[:, 0]) * sand.fade(y) + sand.f.z(P[:, 0], y, False) * ss(0.0, 0.035, y) + 0.0012 + 0.45 * t; low = g + (f[2] - g[0]) * np.exp(-l / 0.03); P[:, 2] = P[:, 2] * (1 - slack) + np.maximum(low, g) * slack; P[:, 1] = slack * y
        for o in [o for o in bpy.data.objects if o.name.startswith("rope")]: me = o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(me)
        w = 0.0040 + 0.4 * t; D.line_obj("rope", P * 1000, "SCOOP", s.t, m=s.m); s.tight = P
        loop = np.array([e + [0, y, 0] + q * x for x, y in ((0, 0), (0, -w), (0.004, -w - 0.0003), (0.009, -w * 0.75), (0.016, 0), (0.009, w * 0.75), (0.004, w + 0.0003), (0, w), (0, 0))]); D.line_obj("rope_loop", D.smooth_path(loop * 1000, 6), "SCOOP", s.t * 0.8, m=s.m)
        k = np.linspace(-0.0045, 0.0045, 20); D.line_obj("rope_knot", np.array([f + q * (0.001 + u) + np.array([0, math.cos(u * 2100), math.sin(u * 2100)]) * 0.55 * t for u in k]) * 1000, "SCOOP", s.t * 0.8, m=s.m)


def behind():
    """what stands far behind, out of focus: grass, the trees and the haze of the other films"""
    import outside2 as O2
    f = E.Field(6, rough=0.42); g = lambda x, y: ss(1.7, 2.6, y + 0.25 * f._s(f.a2, x * 5, y * 5, 0.02)) * 0.85
    f.grass(5000, (-3.5, 3.0, 1.6, 6.5), g, 0.055, 26, 22, "grass_mid", 0.6, 1.3, 0.03, 0.0024); f.grass(7000, (-12, 11, 6.0, 16), lambda x, y: 0 * x + 0.9, 0.07, 16, 23, "grass_far", 0.9, 1.6, 0.07, 0.006); E.far_grass(13.0, 330.0); O2.field_haze(430.0); O2.woods(h=11.0, haze=430.0, arc=(90, 35))
