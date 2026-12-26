"""What is written on the shots of film_launch.py, and the times that picture, writing and sound share. Needs no Blender."""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
SHOTS = ["ea1_stuck", "ea2_aim", "ea3_shot", "ea7_pull", "ea9_home"]
# ------------------------------------------------------------------ times (seconds in the shot)
BURSTS = ((2.75, 3.60, 1.15), (4.00, 5.00, 1.50), (5.35, 6.50, 1.80)); SIGH = 7.05                    # ea1: full throttle from, to, turns of the wheels; it sags
TAP, LINE0, LINE1, CHECK0, CHECK1, CUT2, NOD = 1.45, 1.95, 2.85, 3.05, 4.55, 5.70, 6.35                # ea2: finger touches, line grows, strip is checked, cut to outside, camera nods
DRAWN, CUT3, GO, LEFT = 3.95, 4.45, 5.25, 7.15                                                       # ea3: springs long, cut, hook lets go, dart leaves the rail
TAUT, HELP, LOOSE = 2.10, 3.10, 4.20; ROLL = ((5.2, 0.075), (6.4, 0.235), (7.6, 0.455), (8.7, 0.655), (9.35, 0.720), (10.0, 0.720))      # ea7: line tight, wheels start, breaks loose; how far it has rolled
CLICK = 5.55                                                                                        # ea9
ROWS, COLS, LINE = 13, 3, 24


def pull(t):
    """kg on the line in ea7"""
    s = lambda a, b: (lambda u: u * u * (3 - 2 * u))(min(max((t - a) / (b - a), 0), 1)); k = 4.0 * (0.22 * s(TAUT - 0.25, TAUT + 0.35) + 0.78 * s(TAUT + 0.3, LOOSE)) - 1.1 * s(LOOSE + 0.15, LOOSE + 1.0) + 0.7 * s(5.4, 6.1) - 2.0 * s(6.9, 8.6) - 1.0 * s(9.0, 9.6); return max(k + (0.05 * math.sin(9 * t) if TAUT < t < 9 else 0), 0) if t > TAUT - 0.25 else 0.0


BAD = {(4, 0), (4, 1), (7, 2), (9, 0)}                                 # cells of the strip (row, column) with a stone in them
def check(stones, x, y):
    """stops if a stone lies in a cell that is painted green"""
    for a, b, r, _ in stones:
        i, j = int(np.searchsorted(x, a) - 1), int(np.searchsorted(y, b) - 1); assert not (0 <= i < ROWS and 0 <= j < COLS) or (i, j) in BAD, (i, j)


# ------------------------------------------------------------------ writing
_f = {}
def font(px, bold=False):
    k = (int(px), bold)
    if k not in _f: _f[k] = ImageFont.truetype("/usr/share/fonts/truetype/liberation/LiberationSans-%s.ttf" % ("Bold" if bold else "Regular"), k[0])
    return _f[k]
def ease(u): u = min(max(u, 0.0), 1.0); return u * u * (3 - 2 * u)
def seen(t, a, b, d=0.22): return ease((t - a) / d) * ease((b - t) / d)


def text(im, s, x, y, px=58, a=1.0, anchor="lm", bold=True, col=(255, 255, 255)):
    """white with a thin dark edge; x, y parts of the picture, px at full HD"""
    if a <= 0.01: return im
    W, H = im.size; k = W / 1920; L = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(L); f = font(max(px * k, 7), bold); e = max(1, round(px * k * 0.055)); d.multiline_text((x * W, y * H), s, font=f, fill=(*col, 255), anchor=anchor, stroke_width=e, stroke_fill=(18, 20, 24, 235), spacing=px * k * 0.28)
    sh = L.filter(ImageFilter.GaussianBlur(5 * k)); sh = Image.merge("RGBA", [Image.new("L", im.size, 0)] * 3 + [sh.getchannel("A").point(lambda v: int(v * 0.45))]); im = im.convert("RGBA")
    for q in (sh, L): q.putalpha(q.getchannel("A").point(lambda v: int(v * a))); im = Image.alpha_composite(im, q)
    return im.convert("RGB")


def layer(im, draw, a=1.0, ss=2):
    """draw(d, k): with smooth edges, k = scale to full HD"""
    W, H = im.size; L = Image.new("RGBA", (W * ss, H * ss), (0, 0, 0, 0)); draw(ImageDraw.Draw(L), W * ss / 1920); L = L.resize((W, H), Image.LANCZOS)
    if a < 1: L.putalpha(L.getchannel("A").point(lambda v: int(v * a)))
    return Image.alpha_composite(im.convert("RGBA"), L).convert("RGB")


def ea1_stuck(t, im, m): return text(im, "First it has to work here.", 0.045, 0.105, 62, seen(t, 0.5, 4.2))


# ------------------------------------------------------------------ ea2: the display of the camera
K1 = 0.20
def bent(x, y, asp=0.5625):
    """slight fish eye: place in the straight picture -> place in the bent one (0..1)"""
    u, v = (x - 0.5) * 2, (y - 0.5) * 2 * asp; R = 1 + K1 * (1 + asp * asp); r = math.hypot(u, v)
    if r < 1e-9: return x, y
    q = r
    for _ in range(12): q = r * R / (1 + K1 * q * q)
    return 0.5 + u * q / r / 2, 0.5 + v * q / r / 2 / asp
def fisheye(im):
    a = np.asarray(im, np.float32); H, W = a.shape[:2]; asp = H / W; y, x = np.mgrid[0:H, 0:W]; u, v = (x + 0.5) / W * 2 - 1, ((y + 0.5) / H * 2 - 1) * asp; r2 = u * u + v * v; k = (1 + K1 * r2) / (1 + K1 * (1 + asp * asp)); X = np.clip((u * k + 1) / 2 * W - 0.5, 0, W - 1.001); Y = np.clip((v * k / asp + 1) / 2 * H - 0.5, 0, H - 1.001); i, j = X.astype(int), Y.astype(int); p, q = (X - i)[..., None], (Y - j)[..., None]
    b = (a[j, i] * (1 - p) + a[j, i + 1] * p) * (1 - q) + (a[j + 1, i] * (1 - p) + a[j + 1, i + 1] * p) * q; b = b * (1 - 0.42 * np.clip(r2 - 0.25, 0, 1) ** 1.3)[..., None] * np.array([0.97, 1.0, 1.0]); return Image.fromarray(np.clip(b, 0, 255).astype(np.uint8))


def finger(im, x, y, press, a=1.0):
    """a low poly finger over the screen, its tip at x, y (parts of the picture). press 0..1: near the glass"""
    W, H = im.size; n, prof = 11, [(0.0, 0.18), (0.05, 0.42), (0.16, 0.64), (0.36, 0.77), (0.80, 0.82), (1.45, 0.88), (1.85, 0.95), (2.25, 0.93), (3.4, 0.98), (4.9, 1.07), (5.5, 1.10), (9.0, 1.16), (22.0, 1.40)]; V = []
    for j, (h, r) in enumerate(prof):
        for i in range(n): w = 2 * math.pi * (i + 0.5) / n; b = 0.10 * h; V.append((r * math.cos(w), h, r * 0.92 * math.sin(w) + b))
    V = np.array(V); F = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(len(prof) - 1) for i in range(n)] + [tuple(range(n))]; ang = math.radians(-33); c, s = math.cos(ang), math.sin(ang); big = 74 * (1.16 - 0.16 * press); P = np.c_[(V[:, 0] * c - V[:, 1] * s) * big, (V[:, 0] * s + V[:, 1] * c) * big, V[:, 2]]; li = np.array([-0.45, -0.55, 0.70]); li /= np.linalg.norm(li); r = np.random.default_rng(3); T = []
    for f in F:
        p = P[list(f)]; q = p * [1 / big, 1 / big, 1]; nn = np.cross(q[1] - q[0], q[2] - q[0]); nn /= np.linalg.norm(nn) + 1e-9; nn = nn if nn[2] > 0 or len(f) > 4 else -nn; T.append((p[:, 2].mean(), p, 0.52 + 0.52 * max(nn @ li, 0) + r.uniform(-0.03, 0.03)))
    T.sort(key=lambda q: q[0]); off = 14 + 46 * (1 - press)
    def shadow(d, k):
        for _, p, _ in T: d.polygon([((x * 1920 + u + off * 0.8) * k, (y * 1080 + v + off) * k) for u, v, _ in p], fill=(0, 0, 0, 255))
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); shadow(ImageDraw.Draw(L), W / 1920); A = L.getchannel("A").filter(ImageFilter.GaussianBlur((6 + 16 * (1 - press)) * W / 1920)).point(lambda v: int(v * 0.42 * a)); im = Image.composite(Image.new("RGB", (W, H), (8, 8, 10)), im, A)
    def draw(d, k):
        for z, p, b in T: c = tuple(int(min(255, 255 * min(1, b * q) ** 0.9)) for q in (0.93, 0.66, 0.50)); d.polygon([((x * 1920 + u) * k, (y * 1080 + v) * k) for u, v, _ in p], fill=(*c, 255), outline=(*c, 255))
        nail = [(-0.42, 0.20), (-0.30, 0.02), (0.0, -0.05), (0.30, 0.02), (0.42, 0.20), (0.45, 0.62), (0.30, 0.86), (-0.30, 0.86), (-0.45, 0.62)]; q = [((x * 1920 + (u * c_ - (v + 0.14) * s_) * big) * k, (y * 1080 + (u * s_ + (v + 0.14) * c_) * big) * k) for u, v in nail for c_, s_ in ((math.cos(ang), math.sin(ang)),)]; d.polygon(q, fill=(250, 205, 184, 255), outline=(214, 150, 124, 255))
    return layer(im, draw, a)


def ea2_aim(t, im, m):
    if t >= CUT2: return text(text(im, "It only looks straight ahead.", 0.045, 0.105, 46, seen(t, CUT2 + 0.35, 9.3)), "A bigger one would sit on a turntable.", 0.045, 0.165, 40, seen(t, CUT2 + 1.3, 9.3), bold=False)
    im = fisheye(im); at = lambda n: bent(m[n][0], m[n][1]); ok = lambda n: n in m and m[n][2] > 0.05; a0 = ease((t - 0.15) / 0.3); goal = at("goal"); row = (t - CHECK0) / (CHECK1 - CHECK0) * ROWS
    def cells(d, k):
        for i in range(ROWS):
            v = min(max(row - i, 0), 1)
            if v <= 0: continue
            for j in range(COLS):
                q = [f"c{i}_{j}", f"c{i}_{j + 1}", f"c{i + 1}_{j + 1}", f"c{i + 1}_{j}"]
                if not all(ok(n) for n in q): continue
                p = [(at(n)[0] * 1920 * k, at(n)[1] * 1080 * k) for n in q]; c = (244, 62, 46) if (i, j) in BAD else (74, 222, 110); flash = 1 + 0.9 * (1 - v); d.polygon(p, fill=(*c, int(min(105 * flash * (1.25 if (i, j) in BAD else 1), 255)))); d.line(p + p[:1], fill=(*c, 225), width=max(1, int(2.6 * k)))
    if row > 0: im = layer(im, cells)
    def hud(d, k):
        w = int(3 * k)
        for x, y, u, v in ((60, 60, 1, 1), (1860, 60, -1, 1), (60, 1020, 1, -1), (1860, 1020, -1, -1)): d.line([((x + 64 * u) * k, y * k), (x * k, y * k), (x * k, (y + 64 * v) * k)], fill=(255, 255, 255, 215), width=w)
        for u in (-1, 1): d.line([((960 + 14 * u) * k, 540 * k), ((960 + 42 * u) * k, 540 * k)], fill=(255, 255, 255, 150), width=w); d.line([(960 * k, (540 + 14 * u) * k), (960 * k, (540 + 42 * u) * k)], fill=(255, 255, 255, 150), width=w)
    im = layer(im, hud, a0); g = (goal[0] * 1920, goal[1] * 1080); u = ease((t - LINE0) / (LINE1 - LINE0))
    if t > LINE0:
        P = [at(f"l{k}") for k in range(LINE) if ok(f"l{k}")]; n = u * (len(P) - 1); Q = P[:int(n) + 1]
        if n > int(n): p, q = P[int(n)], P[int(n) + 1]; Q = Q + [(p[0] + (q[0] - p[0]) * (n - int(n)), p[1] + (q[1] - p[1]) * (n - int(n)))]
        if len(Q) > 1: im = layer(im, lambda d, k: (d.line([(x * 1920 * k, y * 1080 * k) for x, y in Q], fill=(20, 22, 26, 150), width=int(9 * k), joint="curve"), d.line([(x * 1920 * k, y * 1080 * k) for x, y in Q], fill=(255, 255, 255, 255), width=int(5 * k), joint="curve")))
    if t >= TAP:
        s = t - TAP; r = 34 * (1 + 1.2 * math.exp(-7 * s) * math.cos(16 * s)) if s < 1.2 else 34
        def ring(d, k):
            for w, c in ((10, (20, 22, 26, 140)), (6, (255, 255, 255, 255))): d.ellipse([(g[0] - r) * k, (g[1] - r * 0.62) * k, (g[0] + r) * k, (g[1] + r * 0.62) * k], outline=c, width=int(w * k))
            if s < 0.45: q = 34 + 190 * s; d.ellipse([(g[0] - q) * k, (g[1] - q * 0.62) * k, (g[0] + q) * k, (g[1] + q * 0.62) * k], outline=(255, 255, 255, int(230 * (1 - s / 0.45))), width=int(4 * k))
            d.ellipse([(g[0] - 5) * k, (g[1] - 4) * k, (g[0] + 5) * k, (g[1] + 4) * k], fill=(255, 255, 255, 255))
        im = layer(im, ring)
    if t > LINE0: im = text(im, "%.1f m" % (4.8 * u), goal[0] + 0.035, goal[1] - 0.075, 66, ease((t - LINE0) / 0.2))
    f0, f1 = 0.65, TAP + 1.0
    if f0 < t < f1: b = ease((t - f0) / (TAP - 0.12 - f0)) if t < TAP + 0.15 else 1 - ease((t - TAP - 0.15) / 0.80); pr = ease((t - TAP + 0.14) / 0.13) * (1 - ease((t - TAP - 0.12) / 0.16)); im = finger(im, goal[0] + (1 - b) * 0.62 + 0.004, goal[1] + (1 - b) * 0.75 + 0.010 + 0.035 * (1 - pr), pr)
    return text(im, "You tap a spot.", 0.075, 0.125, 62, seen(t, 0.45, 5.4))


def ea3_shot(t, im, m):
    if t < CUT3: return text(im, "14.8 J, about a cricket ball\nat 50 km/h", 0.045, 0.135, 54, seen(t, 2.0, CUT3 + 0.05, 0.2))
    return text(im, "7.2 m/s (26 km/h)", 0.045, 0.105, 62, seen(t, LEFT - 0.35, 9.3))


def ea7_pull(t, im, m):
    im = text(im, "Pull: up to 4 kg", 0.045, 0.105, 58, seen(t, TAUT - 0.2, 6.3)); im = text(im, "Wheels help.", 0.045, 0.105, 58, seen(t, 6.6, 9.4)); a = ease((t - TAUT + 0.35) / 0.3) * ease((9.75 - t) / 0.3); k = pull(t); im = text(im, "%.1f kg" % k, 0.955, 0.105, 76, a, "rm")
    def bar(d, q): x0, x1, y = 1920 * 0.955 - 300, 1920 * 0.955, 1080 * 0.172; d.rounded_rectangle([x0 * q, y * q, x1 * q, (y + 16) * q], 8 * q, fill=(18, 20, 24, 170)); d.rounded_rectangle([x0 * q, y * q, (x0 + max(16, 300 * min(k / 4.2, 1))) * q, (y + 16) * q], 8 * q, fill=(255, 122, 26, 255))
    return layer(im, bar, a) if a > 0.01 else im


def ea9_home(t, im, m): return text(im, "Ready for the next one.", 0.045, 0.105, 62, seen(t, 4.35, 7.0))
