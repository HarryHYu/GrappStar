"""Two more loops in the style of loops.py (computer pictures, nothing here is tested or filmed).

    python loops_more.py reverse|blade|all [sheet] [spp=24]
"""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import loops as L
from loops import *


def grains(sc, n, m, name="dust"):
    o = np.array([(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)], float); f = [(0, 2, 4), (2, 1, 4), (1, 3, 4), (3, 0, 4), (2, 0, 5), (1, 2, 5), (3, 1, 5), (0, 3, 5)]
    return o, obj(name, np.zeros((6 * n, 3)), [[6 * i + q for q in t] for i in range(n) for t in f], m)


class Reverse:
    """stuck half way: stop, straight back out, free"""
    name, sec, blend = "reverse", 8.0, 0.6
    W, C = 1.50, (0.0, 0.13)
    back_ = 0.23; start_x = -0.055; stuck_x = 0.215; deep = 0.062
    WHEELS = (-0.268, -0.088, 0.092)

    def build(s, sc):
        s.rv = Q.rover0(0.0); s.base = s.rv.root.matrix_basis.copy()
        s.sand = Slab("sand", -0.9, 0.9, -0.33, grainy("top", "#96713f", "#c9a066"), grainy("cut", "#7c5a33", "#bb9360"), deep=0.62)
        g = np.random.default_rng(9); n = s.n = 700
        s.born = np.sort(g.uniform(1.6, 3.0, n)); s.ang = np.radians(g.uniform(115, 165, n)); s.v = g.uniform(0.35, 0.9, n); s.y = g.uniform(-0.01, 0.05, n); s.size = g.uniform(0.0045, 0.009, n); s.wh = g.integers(0, 3, n)
        s.o, s.dust = grains(sc, n, mat("grain", "#8f6a3a", 0.8))

    def x(s, t):                                                            # where the rover is
        if t < 3.7: return s.start_x + (s.stuck_x - s.start_x) * soft((t - 0.5) / 1.7)
        return s.stuck_x + (s.start_x - s.stuck_x) * soft((t - 3.7) / 2.3)

    def dug(s, t): return soft((t - 1.3) / 1.7)                             # how deep the three hollows are

    def ground(s, t, x, face=1.0):
        x = np.asarray(x, float); d = s.deep * s.dug(t); z = 0.0012 * np.sin(x * 140) * np.sin(x * 57 + 1.0)
        for w in s.WHEELS:
            q = x - (s.stuck_x + w)
            z = z - d * face * np.exp(-(q / 0.058) ** 2) + 0.55 * d * np.exp(-((q + 0.085) / 0.032) ** 2)
        return z

    def key(s, t): return (round(s.x(t), 5), round(s.dug(t), 5), round(s.spin(t), 4), t if 1.6 < t < 4.3 else 0)

    def spin(s, t): return 7.0 * min(max(t - 1.6, 0), 1.4)                  # turns without getting anywhere

    def set(s, t):
        dx = s.x(t); h = [float(s.ground(t, dx + w)) for w in s.WHEELS]; zz = sum(h) / 3; th = -math.atan2(h[2] - h[0], 0.36)
        s.rv.root.matrix_basis = Matrix.Translation((dx - 0.088, s.back_, zz)) @ Matrix.Rotation(th, 4, "Y") @ Matrix.Translation((0.088, 0, 0)) @ s.base
        rolled = (dx - s.start_x) / 0.072 + s.spin(t)
        for i, (o, c) in enumerate(s.rv.wheels): o.matrix_basis = Matrix.Translation(Vector(c) / 1000) @ Matrix.Rotation(rolled + 0.4 * i, 4, "Y")
        s.sand.set(s.ground(t, s.sand.x, 0.34))
        age = t - s.born; on = (age > 0) & (age < 1.0); w = np.array(s.WHEELS)[s.wh]; a = np.maximum(age, 0)
        x = s.stuck_x + w - 0.05 + s.v * np.cos(s.ang) * a; z = 0.0 + s.v * np.sin(s.ang) * a - G_EARTH / 2 * a ** 2; on &= z > s.ground(t, x, 0.34) - 0.002
        P = np.c_[x, s.y, z]; move_verts(s.dust, (s.o[None] * np.where(on, s.size, 0.0)[:, None, None] + P[:, None]).reshape(-1, 3))

    def back(s, W, H): return sky(W, H, (108, 160, 214), (214, 226, 236))

    def draw(s, im, t, square):
        W, H = im.size; k = H / 720; c = 0.5; px = 1280 / s.W * k; y0 = H / 2 + s.C[1] * px * math.cos(math.radians(9))
        al = int(255 * ramp(t, 2.4, 2.9))
        if al:                                                              # where the ground was
            Ld = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(Ld); x = W * 0.08
            while x < W * 0.92: d.line([(x, y0), (x + 16 * k, y0)], fill=(255, 255, 255, al), width=max(2, int(4 * k))); x += 30 * k
            im.alpha_composite(Ld)
        words(im, "Stuck? Stop.", c, 0.12, 76 * k, ramp(t, 2.9, 3.2) * (1 - ramp(t, 3.8, 4.1)), (255, 150, 110))
        words(im, "Back straight out", c, 0.12, 70 * k, ramp(t, 4.0, 4.3))
        words(im, "free!", c, 0.25, 80 * k, ramp(t, 6.0, 6.3), (130, 230, 120))
        a = int(255 * ramp(t, 4.0, 4.3) * (1 - ramp(t, 5.8, 6.1)))
        if a:
            Lr = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(Lr); y = 0.25 * H; x0, x1 = W * 0.5 + 110 * k, W * 0.5 - 110 * k
            d.line([(x0, y), (x1 + 20 * k, y)], fill=(255, 196, 70, a), width=int(16 * k)); d.polygon([(x1 - 14 * k, y), (x1 + 30 * k, y - 28 * k), (x1 + 30 * k, y + 28 * k)], fill=(255, 196, 70, a)); im.alpha_composite(Lr)


class Blade:
    """a small V shaped plough laid on dry sand, pulled level by a rope: its point digs down and it stops"""
    name, sec, blend = "blade", 8.0, 0.6
    W, C = 0.72, (-0.01, 0.0)
    L_, half = 0.17, 0.062

    def build(s, sc):
        a = math.radians(30); c = Vector((s.C[0], 0, s.C[1])); sc.camera.location = c + Vector((0, -math.cos(a), math.sin(a))) * 6.0; sc.camera.rotation_euler = (math.radians(90) - a, 0, 0)
        s.sand = Slab("sand", -0.55, 0.65, -0.30, grainy("top", "#a98550", "#d9b77c", 330.0), grainy("cut", "#8a6a3e", "#c49f6a", 300.0), deep=0.17)
        orange = mat("plough", "#ff6a13", 0.38); steel = mat("eye", "#3b3f46", 0.4, metal=0.8)
        s.e = bpy.data.objects.new("plough", None); sc.collection.objects.link(s.e); l, w, th = s.L_, s.half, 0.008
        # two wings that meet in a ridge along the middle, the point towards the pull (+x); the back is open like a V
        top = [(l * 0.5, 0, 0.0), (-l * 0.5, -w, 0.030), (-l * 0.5, -w * 0.10, 0.006), (-l * 0.14, 0, 0.004), (-l * 0.5, w * 0.10, 0.006), (-l * 0.5, w, 0.030)]
        V = top + [(x, y, z - th) for x, y, z in top]; n = 6
        F = [[0, 3, 2, 1], [0, 5, 4, 3], [6, 7, 8, 9], [6, 9, 10, 11]] + [[i, (i + 1) % n, (i + 1) % n + n, i + n] for i in range(n)]
        obj("wings", V, F, orange, s.e); cylinder("shank", (-0.005, -0.004, 0.002), (0.010, -0.004, 0.038), 0.006, orange, s.e); cylinder("eye", (0.010, -0.016, 0.038), (0.010, 0.008, 0.038), 0.008, steel, s.e)
        s.rope = Line("rope", mat("rope", "#f5b400", 0.5), 0.0038, 12)
        g = np.random.default_rng(3); n = s.n = 800
        s.born = np.sort(g.uniform(0.9, 4.3, n)); s.v = g.uniform(0.08, 0.34, n); s.ang = np.radians(g.uniform(40, 140, n)); s.y = g.uniform(-0.085, 0.06, n); s.size = g.uniform(0.0016, 0.004, n)
        s.o, s.dust = grains(sc, n, mat("grain", "#a5824e", 0.85))

    def run(s, t): u = lin((t - 0.9) / 3.5); return 1 - (1 - u) ** 2.4       # slower and slower, then still

    def pose(s, t):
        u = s.run(t); x = -0.085 + 0.17 * u; z = 0.010 - 0.072 * soft(u * 1.05); th = math.radians(20) * math.sin(math.pi * min(u * 0.8, 1.0)) + math.radians(6) * u
        return x, z, th

    def ground(s, t, x):
        px, pz, th = s.pose(t); u = s.run(t); q = x - px
        return 0.0010 * np.sin(x * 170) * np.sin(x * 63 + 2.0) + 0.026 * u * np.exp(-((q - 0.055) / 0.038) ** 2) - 0.012 * u * np.exp(-((q + 0.085) / 0.060) ** 2)

    def key(s, t): return (round(s.run(t), 5), t if 0.9 < t < 5.2 else 0)

    def set(s, t):
        x, z, th = s.pose(t); M = Matrix.Translation((x, -0.001, z)) @ Matrix.Rotation(th, 4, "Y"); s.e.matrix_basis = M
        s.sand.set(s.ground(t, s.sand.x))
        p = M @ Vector((0.010, -0.004, 0.038)); a = Vector((0.55, -0.004, 0.030)); sag = 0.02 * (1 - ramp(t, 0.4, 0.9))
        s.rope.set([p.lerp(a, i / 11) + Vector((0, 0, -sag * math.sin(math.pi * i / 11))) for i in range(12)])
        age = t - s.born; on = (age > 0) & (age < 0.7); a_ = np.maximum(age, 0); b = [s.pose(q) for q in s.born]
        gx = np.array([q[0] for q in b]) + 0.06 + s.v * np.cos(s.ang) * a_; gz = 0.006 + s.v * np.sin(s.ang) * a_ - G_EARTH / 2 * a_ ** 2; on &= gz > s.ground(t, gx) - 0.001
        P = np.c_[gx, s.y, gz]; move_verts(s.dust, (s.o[None] * np.where(on, s.size, 0.0)[:, None, None] + P[:, None]).reshape(-1, 3))

    def back(s, W, H): return sky(W, H, (108, 160, 214), (214, 226, 236))

    def draw(s, im, t, square):
        W, H = im.size; k = H / 720; a = ramp(t, 0.3, 0.7)
        words(im, "Point digs down", 0.5, 0.12, 70 * k, a * (1 - ramp(t, 4.3, 4.6)))
        words(im, "It stops.", 0.5, 0.12, 76 * k, ramp(t, 4.5, 4.8), (130, 230, 120))
        b = ramp(t, 5.0, 5.4)
        words(im, "a university team measured about 75 N", 0.5, 0.83, (36 if square else 48) * k, b, (255, 222, 160))
        words(im, "with a 250 g plough", 0.5, 0.91, (36 if square else 48) * k, b, (255, 222, 160))
        al = int(255 * ramp(t, 0.3, 0.7))
        if al:                                                              # the same plough seen from above: a V
            Lv = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(Lv); cx, cy, u = W * (0.15 if square else 0.10), H * 0.28, 78 * k
            d.rounded_rectangle([cx - 1.25 * u, cy - u, cx + 1.25 * u, cy + u], radius=16 * k, fill=(30, 22, 16, int(al * 0.55)))
            d.polygon([(cx + u * 0.75, cy), (cx - u * 0.75, cy - u * 0.62), (cx - u * 0.75, cy - u * 0.26), (cx - u * 0.05, cy), (cx - u * 0.75, cy + u * 0.26), (cx - u * 0.75, cy + u * 0.62)], fill=(255, 106, 19, al))
            d.line([(cx + u * 0.15, cy), (cx + u * 1.2, cy)], fill=(245, 180, 0, al), width=max(2, int(6 * k))); im.alpha_composite(Lv)
        al = int(255 * ramp(t, 1.0, 1.4) * (1 - ramp(t, 4.3, 4.7)))
        if al:                                                              # the pull is level
            Lr = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(Lr); x0, x1, y = W * 0.70, W * 0.88, H * 0.30
            d.line([(x0, y), (x1, y)], fill=(255, 196, 70, al), width=int(14 * k)); d.polygon([(x1 + 34 * k, y), (x1 - 6 * k, y - 26 * k), (x1 - 6 * k, y + 26 * k)], fill=(255, 196, 70, al)); im.alpha_composite(Lr)


L.LOOPS.clear(); L.LOOPS.update(reverse=Reverse, blade=Blade)

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True); names = list(L.LOOPS) if sys.argv[1] == "all" else [sys.argv[1]]; spp = next((int(a[4:]) for a in sys.argv if a.startswith("spp=")), 0)
    L.HERE = HERE
    for name in names:
        if "sheet" in sys.argv: L.sheet(name, spp or 8)
        else: L.film(name, spp or 20)
