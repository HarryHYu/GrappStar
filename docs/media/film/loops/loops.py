"""Four short explainer loops in the look of the film (computer pictures, nothing here is tested or filmed).

    python loops.py wheel|rope|throw|anchor|all [sheet] [spp=24]

sheet: a small test picture with six moments of each loop. Without it: the loop in 1280x720 and 720x720, mp4 without sound.
Needs the Python that has Blender in it (docs/media/src/requirements.txt) and ffmpeg. Pictures go to $GS_LOOPS (default ~/gs_render/loops), finished files next to this program.
The square version is the middle of the wide picture with its own words, so everything that matters stays in the middle."""
import os, sys, math, subprocess, shutil
HERE = os.path.dirname(os.path.abspath(__file__)); SRC = os.path.abspath(os.path.join(HERE, "../../src")); sys.path[:0] = [os.path.join(SRC, "toons"), SRC]
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import anim, bpy, gs_render as R, gs_env as E, outside2 as O2, scenes as Q
from mathutils import Matrix, Vector

FPS = 24
OUT = os.environ.get("GS_LOOPS", os.path.expanduser("~/gs_render/loops"))
BOLD = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"
G_EARTH = 9.81


def lin(u): return min(max(u, 0.0), 1.0)
def soft(u): u = lin(u); return u * u * (3 - 2 * u)
def ramp(t, a, b): return soft((t - a) / (b - a))


# ------------------------------------------------------------------ Blender helpers
def mat(name, col, rough=0.6, emit=0.0, metal=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    c = tuple((int(col[i:i + 2], 16) / 255) ** 2.2 for i in (1, 3, 5)) + (1,)
    b.inputs["Base Color"].default_value = c; b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal
    if emit: b.inputs["Emission Color"].default_value = c; b.inputs["Emission Strength"].default_value = emit
    return m


def grainy(name, dark, light, scale=260.0):
    """sand or soil: two colours in fine grains, with a little relief"""
    m = mat(name, light, 0.9); nt = m.node_tree; b = nt.nodes["Principled BSDF"]; g = nt.nodes.new("ShaderNodeNewGeometry")
    n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = scale; n.inputs["Detail"].default_value = 3.0; nt.links.new(g.outputs["Position"], n.inputs["Vector"])
    r = nt.nodes.new("ShaderNodeValToRGB"); e = r.color_ramp.elements; e[0].position, e[1].position = 0.40, 0.62
    for k, col in ((0, dark), (1, light)): e[k].color = tuple((int(col[i:i + 2], 16) / 255) ** 2.2 for i in (1, 3, 5)) + (1,)
    nt.links.new(n.outputs["Fac"], r.inputs[0]); nt.links.new(r.outputs[0], b.inputs["Base Color"])
    u = nt.nodes.new("ShaderNodeBump"); u.inputs["Distance"].default_value = 0.0015; u.inputs["Strength"].default_value = 0.8; nt.links.new(n.outputs["Fac"], u.inputs["Height"]); nt.links.new(u.outputs[0], b.inputs["Normal"])
    return m


def obj(name, verts, faces, m, parent=None, smooth=False):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in verts], [], faces); me.update()
    if smooth: me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); me.materials.append(m)
    if parent: o.parent = parent
    return o


def move_verts(o, verts):
    o.data.vertices.foreach_set("co", np.asarray(verts, np.float32).ravel()); o.data.update()


def cylinder(name, a, b, r, m, parent=None, n=20):
    a, b = Vector(a), Vector(b); d = b - a; q = d.to_track_quat("Z", "Y"); ring = [q @ Vector((r * math.cos(i * 2 * math.pi / n), r * math.sin(i * 2 * math.pi / n), 0)) for i in range(n)]
    V = [a + p for p in ring] + [b + p for p in ring]; F = [[i, (i + 1) % n, (i + 1) % n + n, i + n] for i in range(n)] + [list(range(n))[::-1], [n + i for i in range(n)]]
    return obj(name, V, F, m, parent)


class Line:
    """a rope: a round line through some points, can be set again"""
    def __init__(s, name, m, r, n=2):
        c = bpy.data.curves.new(name, "CURVE"); c.dimensions = "3D"; c.bevel_depth = r; c.bevel_resolution = 3; p = c.splines.new("POLY"); p.points.add(n - 1)
        s.o = bpy.data.objects.new(name, c); bpy.context.scene.collection.objects.link(s.o); c.materials.append(m)
    def set(s, pts):
        for p, q in zip(s.o.data.splines[0].points, pts): p.co = (q[0], q[1], q[2], 1)


class Slab:
    """a strip of ground cut open towards us: top line z(x), front face down to the bottom, a band of surface behind"""
    def __init__(s, name, x0, x1, bottom, m_top, m_cut, n=420, deep=0.30):
        s.x = np.linspace(x0, x1, n); s.bottom, s.deep = bottom, deep; F = [[i, i + 1, i + 1 + n, i + n] for i in range(n - 1)]
        s.cut = obj(name + "_cut", s._v(np.full(n, bottom), np.zeros(n), 0.0, 0.0), F, m_cut); s.top = obj(name + "_top", s._v(np.zeros(n), np.zeros(n), 0.0, deep), F, m_top, smooth=True)
    def _v(s, za, zb, ya, yb):
        n = len(s.x); return np.concatenate([np.c_[s.x, np.full(n, ya), za], np.c_[s.x, np.full(n, yb), zb]])
    def set(s, z):
        n = len(s.x); move_verts(s.cut, s._v(np.full(n, s.bottom), z, 0.0, 0.0)); move_verts(s.top, s._v(z, z, 0.0, s.deep))


def start(w, h, spp, width, centre, tilt=9.0, sun=3.6):
    """empty scene, camera straight from the side (no perspective, never moves), one sun, soft sky light; the background stays see-through"""
    R.clean(); anim.K._m.clear()
    sc = R.setup(w, h, spp, threads=os.cpu_count(), exposure=0.15, noise=0.04, persistent=True, transparent=True, bounces=(4, 2, 3, 4, 8))
    sc.cycles.denoising_quality = "BALANCED"; sc.cycles.denoising_prefilter = "FAST"
    cam = bpy.data.cameras.new("c"); cam.type = "ORTHO"; cam.ortho_scale = width; o = bpy.data.objects.new("c", cam); sc.collection.objects.link(o); sc.camera = o
    a = math.radians(tilt); c = Vector((centre[0], 0, centre[1])); o.location = c + Vector((0, -math.cos(a), math.sin(a))) * 6.0; o.rotation_euler = (math.radians(90) - a, 0, 0)
    l = bpy.data.lights.new("sun", "SUN"); l.energy = sun; l.angle = math.radians(2.0); l.color = (1.0, 0.95, 0.86); q = bpy.data.objects.new("sun", l); sc.collection.objects.link(q); q.rotation_euler = (math.radians(42), math.radians(-28), 0)
    E.world((0.62, 0.72, 0.90), 0.55)
    return sc


def shoot(sc, path):
    sc.render.filepath = path; bpy.ops.render.render(write_still=True); return Image.open(path).convert("RGBA")


def sky(w, h, top, bottom, stars=0, seed=3):
    a, b = np.array(top, float), np.array(bottom, float); u = np.linspace(0, 1, h)[:, None, None]; im = np.repeat(a * (1 - u) + b * u, w, axis=1)
    g = np.random.default_rng(seed)
    for _ in range(stars): x, y = g.integers(0, w - 2), g.integers(0, int(h * 0.8)); im[y:y + 2, x:x + 2] = 150 + g.integers(0, 90)
    return Image.fromarray(im.astype(np.uint8), "RGB").convert("RGBA")


# ------------------------------------------------------------------ words
def font(px): return ImageFont.truetype(BOLD, int(px))


def words(im, text, x, y, size, alpha=1.0, col=(255, 255, 255), anchor="mm"):
    """big short words with a dark rim; x, y from 0 to 1"""
    if alpha <= 0.01: return
    W, H = im.size; f = font(size); L = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(L).text((x * W, y * H), text, font=f, fill=col + (int(255 * alpha),), anchor=anchor, stroke_width=max(2, int(size * 0.11)), stroke_fill=(24, 18, 14, int(235 * alpha)))
    im.alpha_composite(L)


# ------------------------------------------------------------------ the four loops
class Wheel:
    """a wheel that spins on the spot in loose sand"""
    name, sec, blend = "wheel", 7.0, 0.6
    W, C = 0.60, (0.0, 0.040)
    r = 0.072; x = 0.035; deep = 0.076; back_ = 0.045          # the wheel stands a little behind the cut face, so that what sinks is hidden in the sand

    def build(s, sc):
        rv = Q.rover0(0.0); s.wheel = rv.wheels[1][0]; s.wheel.parent = None
        for o in [rv.body, rv.root] + [w for w, _ in rv.wheels if w is not s.wheel]: bpy.data.objects.remove(o, do_unlink=True)
        rim = mat("rim", "#c9ccd2", 0.35, metal=0.7); s.hub = bpy.data.objects.new("hub", None); sc.collection.objects.link(s.hub)
        for y in (-0.029,):                    # hub and turn mark
            cylinder("cap", (0, y, 0), (0, y + 0.006, 0), 0.016, rim, s.hub)
            cylinder("mark", (0.006, y - 0.002, 0), (0.046, y - 0.002, 0), 0.0055, mat("mark", "#ff7a2a", 0.4), s.hub)        # so that the turning is seen
        s.sand = Slab("sand", -0.45, 0.45, -0.20, grainy("top", "#96713f", "#c9a066"), grainy("cut", "#7c5a33", "#bb9360"))
        s.grain = mat("grain", "#8f6a3a", 0.8); g = np.random.default_rng(5); n = s.n = 700
        s.born = np.sort(g.uniform(0.7, 5.6, n)); s.ang = np.radians(g.uniform(112, 168, n)); s.v = g.uniform(0.35, 0.95, n); s.y = g.uniform(-0.012, 0.06, n); s.z = g.uniform(0.0028, 0.0064, n)
        o = np.array([(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)], float); f = [(0, 2, 4), (2, 1, 4), (1, 3, 4), (3, 0, 4), (2, 0, 5), (1, 2, 5), (3, 1, 5), (0, 3, 5)]
        s.o = o; s.dust = obj("dust", np.zeros((6 * n, 3)), [[6 * i + q for q in t] for i in range(n) for t in f], s.grain)

    def sink(s, t): u = lin((t - 0.7) / 4.9); return s.deep * (1 - (1 - u) ** 1.7)

    def ground(s, t, x):
        d = s.sink(t); q = x - s.x; k = d / s.deep
        rut = -d * 0.34 * np.exp(-((q + 0.012) / 0.070) ** 2)
        pile = 0.050 * k * np.exp(-((q + 0.135) / 0.058) ** 2)                                                   # thrown backwards
        lip = 0.012 * k * np.exp(-((q - 0.092) / 0.024) ** 2)
        return rut + pile + lip + 0.0016 * np.sin(x * 190) * np.sin(x * 77 + 1.3)

    def key(s, t): return t

    def set(s, t):
        d = s.sink(t); spin = 9.0 * (max(t - 0.6, 0) - 0.25 * (1 - math.exp(-max(t - 0.6, 0) / 0.25)))
        M = Matrix.Translation((s.x, s.back_, s.r - d)) @ Matrix.Rotation(spin, 4, "Y"); s.wheel.matrix_basis = M; s.hub.matrix_basis = M
        s.sand.set(s.ground(t, s.sand.x))
        age = t - s.born; on = (age > 0) & (age < 1.2)
        x0 = s.x - 0.050; z0 = -0.45 * np.array([s.sink(b) for b in s.born]) + 0.004
        x = x0 + s.v * np.cos(s.ang) * np.maximum(age, 0); z = z0 + s.v * np.sin(s.ang) * np.maximum(age, 0) - G_EARTH / 2 * np.maximum(age, 0) ** 2
        on &= z > s.ground(t, x) - 0.002; size = np.where(on, s.z, 0.0)
        P = np.c_[x, s.y, z]; move_verts(s.dust, (s.o[None] * size[:, None, None] + P[:, None]).reshape(-1, 3))

    def back(s, W, H): return sky(W, H, (108, 160, 214), (214, 226, 236))

    def draw(s, im, t, square):
        W, H = im.size; k = H / 720; px = 1280 / s.W * (H / 720); a = math.radians(9)
        def P(x, z): return (W / 2 + (x - s.C[0]) * px, H / 2 - (z - s.C[1]) * px * math.cos(a))
        L = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(L); x0 = -0.24; al = int(255 * ramp(t, 1.2, 1.7))
        while x0 < 0.24: d.line([P(x0, 0.0), P(x0 + 0.012, 0.0)], fill=(255, 255, 255, al), width=max(2, int(4 * k))); x0 += 0.022      # where the ground was
        al = int(255 * ramp(t, 1.8, 2.2)); pts = []
        for i in range(21): u = i / 20; pts.append(P(s.x - 0.07 - 0.11 * u, 0.018 + 0.075 * math.sin(math.pi * u * 0.82)))
        d.line(pts, fill=(255, 196, 70, al), width=max(3, int(9 * k)), joint="curve"); (x1, y1), (x2, y2) = pts[-3], pts[-1]; g = math.atan2(y2 - y1, x2 - x1)
        d.polygon([(x2 + 22 * k * math.cos(g), y2 + 22 * k * math.sin(g)), (x2 + 16 * k * math.cos(g + 2.2), y2 + 16 * k * math.sin(g + 2.2)), (x2 + 16 * k * math.cos(g - 2.2), y2 + 16 * k * math.sin(g - 2.2))], fill=(255, 196, 70, al))
        im.alpha_composite(L)
        words(im, "Why wheels dig in", 0.5, 0.10, (62 if square else 76) * k, ramp(t, 0.4, 0.8))
        al = int(255 * ramp(t, 3.6, 4.0))
        if al:
            L = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(L); x2, y2 = P(s.x + 0.088, 0.004); y1 = y2 - (0.23 if square else 0.12) * H
            d.line([(x2 + 30 * k, y1), (x2, y2 - 16 * k)], fill=(255, 196, 70, al), width=max(3, int(9 * k))); d.polygon([(x2 - 4 * k, y2 + 4 * k), (x2 - 8 * k, y2 - 26 * k), (x2 + 20 * k, y2 - 14 * k)], fill=(255, 196, 70, al)); im.alpha_composite(L)
            words(im, "wall ahead", min(x2 + 55 * k, W - 135 * k) / W, (y1 - 36 * k) / H, 48 * k, al / 255, (255, 222, 160))


class Rope:
    """the same pull twice: the rope tied high tips the rover over, tied low it gets it out"""
    name, sec, blend = "rope", 7.0, 0.6
    W, C = 2.08, (0.075, 0.056)
    HI, LO = 0.0, -0.40
    anchor = 0.60

    def ground(s, x, shift=0.0):
        """a soft dip the rover is stuck in, with a short steep side in front"""
        x = np.asarray(x, float) - shift
        return -0.042 * np.clip((x + 0.52) / 0.14, 0, 1) * np.clip((0.215 - x) / 0.055, 0, 1)

    def build(s, sc):
        top, cut = grainy("top", "#8d6c47", "#b8956a"), grainy("cut", "#5c4330", "#8a684a")
        orange = mat("rope", "#ff7a1a", 0.5); iron = mat("iron", "#3b3f46", 0.4, metal=0.8); white = mat("mast", "#d7dade", 0.5)
        s.lanes = []
        for z, h, x_at in ((s.HI, 0.55, -0.03), (s.LO, 0.12, 0.19)):
            g = Slab(f"g{h}", -1.2, 1.35, z - (0.075 if h > 0.3 else 0.16), top, cut, deep=0.34); g.set(z + s.ground(g.x))
            rv = Q.rover0(0.0); base = rv.root.matrix_basis.copy()
            if h > 0.3:
                cylinder("mast", (x_at, 0, 0.13), (x_at, 0, h), 0.012, white, rv.root); cylinder("brace", (x_at - 0.16, 0, 0.14), (x_at, 0, h - 0.10), 0.006, white, rv.root)
            cylinder("eye", (x_at, -0.02, h), (x_at, 0.02, h), 0.017, orange, rv.root)
            a = (s.anchor, 0, z + 0.028)
            cylinder("stake", (a[0] + 0.035, 0, z - 0.05), (a[0], 0, z + 0.045), 0.011, iron); cylinder("ring", (a[0], -0.015, z + 0.035), (a[0], 0.015, z + 0.035), 0.018, iron)
            s.lanes.append(dict(z=z, h=h, x=x_at, rv=rv, base=base, rope=Line(f"r{h}", orange, 0.0055, 9), a=a))

    def pose(s, k, t):
        L = s.lanes[k]; z = L["z"]
        if k == 0:                                                             # high: the front wheels catch at the step, the back comes up and over
            u = lin((t - 1.5) / 1.7); th = math.radians(84) * u ** 2.2
            if t > 3.2: th -= math.radians(6) * abs(math.sin((t - 3.2) * 11)) * math.exp(-(t - 3.2) * 4.5)
            piv = Vector((0.125, 0, z - 0.006)); sit = Matrix.Translation((0, 0, z - 0.040))
            return Matrix.Translation(piv) @ Matrix.Rotation(th, 4, "Y") @ Matrix.Translation(-piv) @ sit
        u = soft((t - 1.5) / 2.3); dx = 0.21 * u                              # low: it slides up the step and rolls on
        za = float(s.ground(-0.268 + dx)); zb = float(s.ground(0.092 + dx)); zm = float(s.ground(-0.088 + dx))
        zz = max(zm, (za + zb) / 2); th = -math.atan2(zb - za, 0.36) * 0.8
        c = Vector((-0.088 + dx, 0, z + zz))
        return Matrix.Translation(c) @ Matrix.Rotation(th, 4, "Y") @ Matrix.Translation((0.088, 0, 0))

    def key(s, t): return (min(max(t, 1.0), 4.4),)

    def set(s, t):
        for k, L in enumerate(s.lanes):
            M = s.pose(k, t); L["rv"].root.matrix_basis = M @ L["base"]
            p = L["rv"].root.matrix_basis @ Vector((L["x"], 0, L["h"])); a = Vector(L["a"]); sag = 0.05 * (1 - ramp(t, 0.9, 1.4))
            L["rope"].set([p.lerp(a, i / 8) + Vector((0, 0, -sag * math.sin(math.pi * i / 8) * min(1.0, L["h"] * 3))) for i in range(9)])
            for i, (o, c) in enumerate(L["rv"].wheels):
                rolled = (0.21 * soft((t - 1.5) / 2.3) / 0.072) if k == 1 else 0.0
                o.matrix_basis = Matrix.Translation(Vector(c) / 1000) @ Matrix.Rotation(rolled + 0.4 * i, 4, "Y")

    def back(s, W, H): return sky(W, H, (96, 148, 204), (206, 220, 232))

    def draw(s, im, t, square):
        k = im.size[1] / 720; x = 0.04 if square else 0.035
        words(im, "Rope 55 cm high", x, 0.075, 46 * k, ramp(t, 0.2, 0.5), anchor="lm")
        words(im, "Rope 12 cm low", x, 0.685, 46 * k, ramp(t, 0.2, 0.5), anchor="lm")
        W, H = im.size; px = 1280 / s.W * (H / 720); c9 = math.cos(math.radians(9))
        def P(X, z): return (W / 2 + (X - s.C[0]) * px, H / 2 - (z - s.C[1]) * px * c9)
        L = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(L); al = int(255 * ramp(t, 0.2, 0.5) * (1 - ramp(t, 1.4, 1.7)))
        if al:                                                                 # how high the rope is tied
            for z, h, at in ((s.HI, 0.55, -0.03), (s.LO, 0.12, 0.19)):
                p0, p1 = P(-0.40, z - 0.040), P(-0.40, z - 0.040 + h); d.line([p0, p1], fill=(255, 214, 90, al), width=max(2, int(5 * k)))
                for q in (p0, p1): d.line([(q[0] - 14 * k, q[1]), (q[0] + 14 * k, q[1])], fill=(255, 214, 90, al), width=max(2, int(5 * k)))
                q = P(at - 0.035, z - 0.040 + h); x_ = p1[0] + 18 * k
                while x_ < q[0]: d.line([(x_, p1[1]), (x_ + 9 * k, p1[1])], fill=(255, 214, 90, al), width=max(1, int(3 * k))); x_ += 18 * k
        yy = int(P(0, s.HI - 0.075)[1]); d.line([(0, yy), (W, yy)], fill=(24, 18, 14, 255), width=max(3, int(6 * k))); im.alpha_composite(L)
        words(im, "tips!", 0.83 if square else 0.76, 0.27, 66 * k, ramp(t, 3.1, 3.4), (255, 112, 80))
        words(im, "out!", 0.83 if square else 0.76, 0.69, 66 * k, ramp(t, 3.7, 4.0), (130, 230, 120))


class Anchor:
    """three anchors, each deeper than the one before, pulled with a pull that grows until they come out"""
    name, sec, blend = "anchor", 7.0, 0.6
    W, C = 1.28, (0.0, 0.02)
    half = 0.018; lean = math.tan(math.radians(30))
    X = (-0.265, -0.085, 0.175); D = (0.065, 0.13, 0.195)

    def build(s, sc):
        soil = grainy("soil", "#4c3423", "#80603f", 190.0); s.pale = []; dark = mat("hole", "#1d140d", 1.0); rope = mat("rope", "#ff7a1a", 0.5); iron = mat("iron", "#c3c7cd", 0.4, metal=0.8)
        top = grainy("top", "#6f9440", "#a6c45e", 300.0)
        g = Slab("g", -0.75, 0.75, -0.42, top, soil, deep=0.35); g.set(np.full(len(g.x), 0.0))
        for i, y in enumerate((-0.10, -0.17, -0.245)):                                    # layers, only to look at
            obj(f"l{i}", [(-0.75, -0.0004, y), (0.75, -0.0004, y), (0.75, -0.0004, y - 0.022), (-0.75, -0.0004, y - 0.022)], [[0, 1, 2, 3]], grainy(f"lm{i}", "#5e4330", "#8f6c49", 170.0))
        vol = [math.pi * h / 3 * (s.half ** 2 + s.half * (s.half + h * s.lean) + (s.half + h * s.lean) ** 2) for h in s.D]
        s.F = [v / vol[0] for v in vol]; s.when = [0.8 + 4.0 * f / s.F[2] + 0.25 for f in s.F]; s.parts = []
        for k, (x, d) in enumerate(zip(s.X, s.D)):
            R_ = s.half + d * s.lean; shape = [(x - s.half, -d), (x + s.half, -d), (x + R_, 0.0), (x - R_, 0.0)]
            obj(f"hole{k}", [(a, -0.001, b) for a, b in shape], [[0, 1, 2, 3]], dark)
            wm = grainy(f"w{k}", "#4c3423", "#80603f", 190.0); e = bpy.data.objects.new(f"wedge{k}", None); sc.collection.objects.link(e)
            V = [(a, -0.004, b) for a, b in shape] + [(a, 0.06, b) for a, b in shape]
            obj(f"wm{k}", V, [[0, 1, 2, 3], [7, 6, 5, 4], [0, 4, 5, 1], [1, 5, 6, 2], [2, 6, 7, 3], [3, 7, 4, 0]], wm, e)
            obj(f"cover{k}", [(x - R_, -0.004, 0.0), (x + R_, -0.004, 0.0), (x + R_, 0.06, 0.001), (x - R_, 0.06, 0.001)], [[0, 1, 2, 3]], top, e)
            edge = Line(f"edge{k}", mat(f"em{k}", "#ffe2a0", 0.6, emit=1.6), 0.0021, 4); edge.o.parent = e
            edge.set([(x - R_, -0.006, 0.0), (x - s.half, -0.006, -d), (x + s.half, -0.006, -d), (x + R_, -0.006, 0.0)])
            a = bpy.data.objects.new(f"a{k}", None); sc.collection.objects.link(a)
            cylinder("plate", (x, -0.012, -d - 0.011), (x, -0.012, -d + 0.001), s.half + 0.004, iron, a); cylinder("rod", (x, -0.012, -d), (x, -0.012, 0.03), 0.0035, iron, a)
            s.parts.append(dict(e=e, a=a, edge=edge, wm=wm, rope=Line(f"r{k}", rope, 0.0045), x=x, d=d))

    def lift(s, k, t): u = lin((t - s.when[k]) / 0.55); return 0.062 * (1 - (1 - u) ** 2)

    def key(s, t): return tuple(round(s.lift(k, t), 5) for k in range(3)) + tuple(int(t > w - 0.6) for w in s.when)

    def set(s, t):
        for k, p in enumerate(s.parts):
            z = s.lift(k, t); p["e"].location.z = z; p["a"].location.z = z; p["edge"].o.hide_render = t < s.when[k] - 0.6
            p["rope"].set([(p["x"], -0.012, 0.03 + z), (p["x"], -0.012, 0.105 + z)])

    def back(s, W, H): return sky(W, H, (112, 162, 214), (214, 226, 236))

    def draw(s, im, t, square):
        W, H = im.size; k = H / 720
        words(im, "Deeper holds more", 0.5, 0.085, (64 if square else 72) * k, ramp(t, 0.3, 0.7))
        words(im, "by our sums", 0.975, 0.95, 28 * k, ramp(t, 1.4, 1.8), anchor="rm")
        L = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(L); px = 1280 / s.W * k; c9 = math.cos(math.radians(9))
        def P(x, z): return (W / 2 + (x - s.C[0]) * px, H / 2 - (z - s.C[1]) * px * c9)
        pull = s.F[2] * lin((t - 0.8) / 4.0); tall = 0.20 * H; base = P(0, 0.035)[1]
        for i in range(3):
            z = s.lift(i, t); xa, ya = P(s.X[i], 0.105 + z); v = min(pull, s.F[i]); x = P(s.X[i] + 0.037, 0)[0]; h = tall * v / s.F[2]; done = t > s.when[i] - 0.25
            d.polygon([(xa, ya - 30 * k), (xa - 17 * k, ya + 2), (xa + 17 * k, ya + 2)], fill=(255, 122, 26, 255), outline=(24, 18, 14, 255))        # pulled upwards
            if h > 1: d.rounded_rectangle([x, base - h, x + 30 * k, base], radius=5 * k, fill=(255, 122, 80, 255) if done else (255, 196, 70, 255), outline=(24, 18, 14, 255), width=max(2, int(3 * k)))
        im.alpha_composite(L)
        for i, label in enumerate(("×1", "×4", "×10")):
            x = P(s.X[i] + 0.037, 0)[0] + 15 * k
            words(im, label, x / W, (base - tall * s.F[i] / s.F[2] - 34 * k) / H, 50 * k, ramp(t, s.when[i] - 0.25, s.when[i]))


class Throw:
    """the same throw on Earth, Mars and the Moon, one lane each, the same scale in all three"""
    name, sec, blend = "throw", 7.0, 0.5
    T0 = 0.15                                                               # the darts are in the air from the first moment
    lanes = (("Earth", 5.0, G_EARTH, (112, 166, 220), (206, 224, 238), "#6f8f45", "#a9bd68", 0),
             ("Mars", 14.0, 3.72, (188, 134, 96), (226, 186, 146), "#8a4226", "#c06a42", 0),
             ("Moon", 32.0, 1.62, (6, 8, 14), (22, 26, 38), "#6c6c70", "#a4a4a8", 70))
    X0, X1 = -4.2, 34.0
    BIG = 1.7                                                              # launcher and dart are drawn bigger than life, the ways are to scale
    ANG = math.radians(24)

    def build(s, sc):
        s.ground = [grainy(f"g{i}", a, b, 3.0) for i, (_, _, _, _, _, a, b, _) in enumerate(s.lanes)]

    def plates(s, spp, W=1280):
        """one picture of each lane without the dart; rendered once"""
        out = []
        for i, (name, rng, g, top, bot, a, b, stars) in enumerate(s.lanes):
            H = 240; sc = start(W, H, spp, s.X1 - s.X0, ((s.X0 + s.X1) / 2, s.mid(W)), tilt=4.0); before = None
            gm = grainy(f"g{i}", a, b, 2.2); n = 500; rock = grainy(f"k{i}", a, b, 3.0)
            sl = Slab("g", s.X0 - 1, s.X1 + 1, -3.2, gm, gm, n=n, deep=3.0); r = np.random.default_rng(7 + i)
            sl.set(0.05 * np.sin(sl.x * 1.7) * np.sin(sl.x * 0.63 + i) - 0.02)
            for q in range(60):
                x = r.uniform(s.X0, s.X1); size = r.uniform(0.05, 0.22); v, f = E.ico(2, 50 + q, 0.3, 0.6); obj(f"s{q}", v * size + np.array([x, r.uniform(0.3, 2.4), size * 0.2]), f.tolist(), rock)
            before = set(bpy.data.objects); steel = mat("steel", "#4a4f58", 0.4, metal=0.6); blue = mat("blue", "#1d5fd6", 0.4)
            obj("body", [(x, y, z) for y in (-0.5, 0.5) for x, z in ((-2.0, 0.45), (-0.15, 0.45), (-0.15, 0.95), (-2.0, 0.95))], [[0, 1, 2, 3], [7, 6, 5, 4], [0, 4, 5, 1], [1, 5, 6, 2], [2, 6, 7, 3], [3, 7, 4, 0]], steel)
            for x in (-1.75, -1.08, -0.42): cylinder("w", (x, -0.62, 0.34), (x, -0.40, 0.34), 0.34, mat("tyre", "#222326", 0.8)); cylinder("h", (x, -0.64, 0.34), (x, -0.62, 0.34), 0.13, steel)
            cylinder("arm", (-0.85, -0.55, 0.9), (0.0, -0.55, 1.40), 0.13, blue); cylinder("post", (-0.85, -0.55, 0.85), (-0.55, -0.55, 1.06), 0.18, blue)
            grow = bpy.data.objects.new("grow", None); sc.collection.objects.link(grow); grow.scale = (s.BIG,) * 3
            for o in set(bpy.data.objects) - before - {grow}:
                if o.type != "EMPTY": o.parent = grow
            im = sky(W, H, top, bot, stars, seed=11); im.alpha_composite(shoot(sc, os.path.join(OUT, f"plate{i}_{W}.png"))); out.append(im.convert("RGB"))
        return out

    def path(s, i, u):
        """the dart at the part u of its flight: a parabola under the gravity of that world (air left out, by our sums)"""
        name, rng = s.lanes[i][0], s.lanes[i][1]; x = rng * u; z = 1.40 * s.BIG + math.tan(s.ANG) * x * (1 - x / rng) - (1.40 * s.BIG - 0.15) * u * u; return x, z

    def flight(s, i):
        rng, g = s.lanes[i][1], s.lanes[i][2]; return math.sqrt(2 * rng * math.tan(s.ANG) / g)          # on level ground; the labels say "up to"

    def mid(s, W): return 2.75 if W == 1280 else 4.6

    def lane(s, plate, i, t, scale):
        """the lane picture with the dart, its trail and where it landed; drawn three times as fine and made small"""
        W, H = plate.size; k = 3; L = Image.new("RGBA", (W * k, H * k), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
        def P(x, z): return ((x - s.X0) / (s.X1 - s.X0) * W * k, H * k / 2 - (z - s.mid(W)) / (s.X1 - s.X0) * W * k)
        u = lin((t - s.T0) / s.flight(i))
        for j in range(1, int(u * s.lanes[i][1] * 1.6) + 1):
            q = j / (s.lanes[i][1] * 1.6); x, y = P(*s.path(i, q)); d.ellipse([x - 12, y - 12, x + 12, y + 12], fill=(255, 255, 255, 240), outline=(40, 30, 20, 230), width=4)
        x, z = s.path(i, u); x1, z1 = s.path(i, max(u - 0.02, 0.0)) if u > 0 else s.path(i, 0.0); x2, z2 = s.path(i, min(u + 0.02, 1.0))
        a = math.atan2(z2 - z1, x2 - x1); c, q = math.cos(a), math.sin(a); cx, cy = P(x, z)
        def dart(pts, col): d.polygon([(cx + (px * c - py * q) * k * scale, cy - (px * q + py * c) * k * scale) for px, py in pts], fill=col, outline=(30, 20, 14, 255))
        dart([(-24, -8), (10, -8), (10, 8), (-24, 8)], (34, 34, 38, 255)); dart([(10, -8), (28, 0), (10, 8)], (255, 122, 26, 255)); dart([(-18, 8), (6, 8), (-6, 14)], (255, 122, 26, 255))
        if u >= 1:
            x, y = P(s.lanes[i][1], 0.0); v = lin((t - s.T0 - s.flight(i)) / 0.5)
            for j in range(9):
                ang = math.pi * (j + 0.5) / 9; rr = (12 + 40 * v) * k; d.ellipse([x + rr * math.cos(ang) - 6, y - rr * 0.5 * math.sin(ang) - 6, x + rr * math.cos(ang) + 6, y - rr * 0.5 * math.sin(ang) + 6], fill=(235, 220, 190, int(230 * (1 - v))))
        im = plate.convert("RGBA"); im.alpha_composite(L.resize((W, H), Image.LANCZOS)); return im

    def frame(s, plates, t, square):
        W, H = (720, 720) if square else (1280, 720); im = Image.new("RGBA", (W, H), (18, 14, 12, 255)); lh = 240
        for i in range(3): im.alpha_composite(s.lane(plates[i], i, t, 2.3 if square else 2.4), (0, i * lh))
        for y in (lh, 2 * lh): ImageDraw.Draw(im).line([(0, y), (W, y)], fill=(20, 14, 10, 255), width=4)
        for i, lane in enumerate(s.lanes):
            y = (i * lh + 36) / H; land = s.T0 + s.flight(i)
            words(im, lane[0], 0.025, y, 56, 1.0, anchor="lm")
            words(im, f"{int(lane[1])} m", 0.27 if square else 0.17, y, 78, ramp(t, land, land + 0.25), (255, 214, 90), anchor="lm")
        words(im, "How far?", 0.685 if square else 0.62, 118 / H, 88 if square else 100, 1.0 - ramp(t, 4.6, 4.9))
        words(im, "by our sums", 0.975, 36 / H, 30, ramp(t, 4.9, 5.2), anchor="rm")
        return im


LOOPS = dict(wheel=Wheel, rope=Rope, throw=Throw, anchor=Anchor)


# ------------------------------------------------------------------ pictures and films
def pictures(name, times, W, H, spp):
    """the finished pictures (wide, square) at the given seconds; a picture in which nothing moves is rendered once"""
    s = LOOPS[name](); d = os.path.join(OUT, name); os.makedirs(d, exist_ok=True)
    if name == "throw":
        a, b = s.plates(spp, 1280), s.plates(spp, 720)
        for t in times: yield s.frame(a, t, False), s.frame(b, t, True)
        return
    sc = start(W, H, spp, s.W, s.C); s.build(sc); back = s.back(W, H); last = raw = None
    for n, t in enumerate(times):
        if s.key(t) != last:
            s.set(t); raw = back.copy(); raw.alpha_composite(shoot(sc, os.path.join(d, "raw.png"))); last = s.key(t)
        wide = raw.copy() if W == 1280 else raw.resize((1280, 720), Image.LANCZOS); sq = wide.crop((280, 0, 1000, 720))
        s.draw(wide, t, False); s.draw(sq, t, True); print(name, n, f"{t:.2f}", flush=True); yield wide, sq


def encode(folder, path, fps=FPS):
    for crf in (23, 26, 29, 32, 35):
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-framerate", str(fps), "-i", os.path.join(folder, "%04d.png"), "-c:v", "libx264", "-preset", "slow", "-crf", str(crf), "-pix_fmt", "yuv420p", "-movflags", "+faststart", "-an", path], check=True)
        if os.path.getsize(path) < 1.9e6: break
    print(path, os.path.getsize(path) // 1024, "kB, crf", crf)


def film(name, spp):
    s = LOOPS[name]; n = int(round(s.sec * FPS)); K = int(round(s.blend * FPS)); d = os.path.join(OUT, name)
    for q in ("wide", "square"): shutil.rmtree(os.path.join(d, q), ignore_errors=True); os.makedirs(os.path.join(d, q))
    first = None
    for i, pair in enumerate(pictures(name, [i / FPS for i in range(n)], 1280, 720, spp)):
        if first is None: first = pair
        for q, im, a in zip(("wide", "square"), pair, first):
            if i >= n - K: im = Image.blend(im, a, soft((i - (n - K) + 1) / (K + 1)))        # the end melts into the beginning: no jump
            im.convert("RGB").save(os.path.join(d, q, "%04d.png" % i))
    encode(os.path.join(d, "wide"), os.path.join(HERE, name + ".mp4")); encode(os.path.join(d, "square"), os.path.join(HERE, name + "_square.mp4"))


def sheet(name, spp):
    s = LOOPS[name]; times = [0.0, 1.6, 2.4, 3.2, 4.4, s.sec - s.blend - 0.1]; wide = Image.new("RGB", (640 * 3, 360 * 2)); sq = Image.new("RGB", (360 * 6, 360))
    for i, (a, b) in enumerate(pictures(name, times, 640, 360, spp)):
        wide.paste(a.convert("RGB").resize((640, 360), Image.LANCZOS), ((i % 3) * 640, (i // 3) * 360)); sq.paste(b.convert("RGB").resize((360, 360), Image.LANCZOS), (i * 360, 0))
    im = Image.new("RGB", (2160, 1080), (0, 0, 0)); im.paste(wide, (0, 0)); im.paste(sq, (0, 720)); im.save(os.path.join(OUT, f"sheet_{name}.png")); print(os.path.join(OUT, f"sheet_{name}.png"))


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True); names = list(LOOPS) if sys.argv[1] == "all" else [sys.argv[1]]; spp = next((int(a[4:]) for a in sys.argv if a.startswith("spp=")), 0)
    for name in names:
        if "sheet" in sys.argv: sheet(name, spp or 8)
        else: film(name, spp or 20)
