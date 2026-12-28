"""What is written on the shots of film_launch.py, and the times that picture, writing and sound share. Needs no Blender."""
import math, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
SHOTS = ["ea1b_stuck", "ea3b_shot", "ea7b_pull", "ea1_stuck", "ea2_aim", "ea3_shot", "ea7_pull", "ea9_home"]
# ------------------------------------------------------------------ times (seconds in the shot)
BURSTS = ((2.75, 3.60, 1.15), (4.00, 5.00, 1.50), (5.35, 6.50, 1.80)); SIGH = 7.05                    # ea1: full throttle from, to, turns of the wheels; it sags
TAP, LINE0, LINE1, CHECK0, CHECK1, CUT2, NOD = 1.45, 1.95, 2.85, 3.05, 4.55, 5.70, 6.35                # ea2: finger touches, line grows, strip is checked, cut to outside, camera nods
DRAWN, CUT3, GO, LEFT = 3.95, 4.45, 5.25, 7.15                                                       # ea3: springs long, cut, hook lets go, dart leaves the rail
TAUT, HELP, LOOSE = 2.10, 3.10, 4.20; ROLL = ((5.2, 0.075), (6.4, 0.235), (7.6, 0.455), (8.7, 0.655), (9.35, 0.720), (10.0, 0.720))      # ea7: line tight, wheels start, breaks loose; how far it has rolled
# second version (SHOTLIST2.md): slower, heavier
BURSTS_B = ((3.05, 4.00, 0.95), (4.30, 5.40, 1.25), (5.65, 6.75, 1.45)); SIGH_B = 7.05
DRAWN_B, CUT_B, GO_B, LEFT_B = 3.60, 112 / 24, 5.40, 5.92
TAUT_B, HELP_B, LOOSE_B = 1.90, 2.70, 4.10; ROLL_B = ((5.4, 0.070), (6.6, 0.205), (7.8, 0.400), (8.9, 0.585), (9.6, 0.660), (10.0, 0.660))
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


def hand(im, x, y, press, a=1.0):
    """a white cartoon glove that points, tip of the index finger at x, y (parts of the picture). press 0..1: near the glass"""
    W, H = im.size; big = 60 * (1.14 - 0.14 * press); ang = math.radians(-24); c, s = math.cos(ang), math.sin(ang); INK, WHITE, GREY = (24, 26, 32, 255), (252, 252, 250, 255), (214, 219, 228, 255); LW = 0.13
    def draw(d, k, dx=0, dy=0, flat=None):
        P = lambda u, v: ((x * 1920 + dx + (u * c - v * s) * big) * k, (y * 1080 + dy + (u * s + v * c) * big) * k); ink, white, grey = (flat,) * 3 if flat else (INK, WHITE, GREY)
        def cap(p, q, r, col):
            A, B = P(*p), P(*q); R = r * big * k; d.line([A, B], fill=col, width=max(1, int(round(2 * R)))); [d.ellipse([m[0] - R, m[1] - R, m[0] + R, m[1] + R], fill=col) for m in (A, B)]
        def body(p, q, r): cap(p, q, r + LW, ink); cap(p, q, r, white)
        def block(pts, r, col):
            d.polygon([P(*q) for q in pts], fill=col); [cap(p, q, r, col) for p, q in zip(pts, pts[1:] + pts[:1])]
        palm = [(0.02, 3.6), (2.72, 3.9), (2.35, 5.75), (0.35, 5.75)]; cuff = [(0.05, 6.75), (2.55, 6.75), (2.65, 7.45), (-0.05, 7.45)]
        block(palm, 0.50 + LW, ink); body((-1.35, 3.35), (0.10, 4.95), 0.44); body((2.86, 3.05), (2.80, 4.2), 0.40); body((2.02, 2.72), (2.00, 4.2), 0.46); body((1.06, 2.60), (1.06, 4.2), 0.48); body((0, 0.50), (0, 3.9), 0.50); block(palm, 0.50, white)
        if not flat:
            for u in (0.565, 1.605, 2.545): cap((u, 3.30), (u, 3.85), 0.055, ink)                         # between the folded fingers
            cap((-0.30, 4.55), (0.18, 5.10), 0.055, ink); cap((2.92, 4.35), (2.62, 5.75), 0.10, grey)
            for u in (0.75, 1.40, 2.05): cap((u, 4.55), (u - 0.03, 5.15), 0.05, ink)
        block(cuff, 0.26 + LW, ink); block(cuff, 0.26, white)
        if not flat: cap((0.0, 7.42), (2.6, 7.42), 0.09, grey)
    off = 12 + 40 * (1 - press); L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); draw(ImageDraw.Draw(L), W / 1920, off * 0.8, off, (0, 0, 0, 255)); A = L.getchannel("A").filter(ImageFilter.GaussianBlur((6 + 16 * (1 - press)) * W / 1920)).point(lambda v: int(v * 0.42 * a)); im = Image.composite(Image.new("RGB", (W, H), (8, 8, 10)), im, A); return layer(im, draw, a, 3)


def ea2_aim(t, im, m):
    if t >= CUT2: return text(text(im, "It only looks straight ahead.", 0.045, 0.100, 58, seen(t, CUT2 + 0.35, 9.3)), "A bigger one would sit\non a turntable.", 0.045, 0.205, 50, seen(t, CUT2 + 1.3, 9.3))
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
    if f0 < t < f1: b = ease((t - f0) / (TAP - 0.12 - f0)) if t < TAP + 0.15 else 1 - ease((t - TAP - 0.15) / 0.80); pr = ease((t - TAP + 0.14) / 0.13) * (1 - ease((t - TAP - 0.12) / 0.16)); im = hand(im, goal[0] + (1 - b) * 0.62 + 0.004, goal[1] + (1 - b) * 0.75 + 0.010 + 0.035 * (1 - pr), pr)
    return text(im, "You tap a spot.", 0.075, 0.125, 62, seen(t, 0.45, 5.4))


def ea3_shot(t, im, m):
    if t < CUT3: return text(im, "Springs: 14.8 J, like\na cricket ball at 50 km/h", 0.045, 0.135, 54, seen(t, 2.0, CUT3 + 0.05, 0.2))
    return text(im, "7.2 m/s (26 km/h)", 0.045, 0.105, 62, seen(t, LEFT - 0.35, 9.3))


def ea7_pull(t, im, m):
    im = text(im, "Pull: up to 4 kg,\nby our sums", 0.045, 0.135, 54, seen(t, TAUT - 0.2, 6.3)); im = text(im, "Wheels help.", 0.045, 0.105, 58, seen(t, 6.6, 9.4)); a = ease((t - TAUT + 0.35) / 0.3) * ease((9.75 - t) / 0.3); k = pull(t); im = text(im, "%.1f kg" % k, 0.955, 0.105, 76, a, "rm")
    def bar(d, q): x0, x1, y = 1920 * 0.955 - 300, 1920 * 0.955, 1080 * 0.172; d.rounded_rectangle([x0 * q, y * q, x1 * q, (y + 16) * q], 8 * q, fill=(18, 20, 24, 170)); d.rounded_rectangle([x0 * q, y * q, (x0 + max(16, 300 * min(k / 4.2, 1))) * q, (y + 16) * q], 8 * q, fill=(255, 122, 26, 255))
    return layer(im, bar, a) if a > 0.01 else im


def ea9_home(t, im, m): return text(im, "Ready for the next one.", 0.045, 0.105, 62, seen(t, 4.35, 7.0))


# ------------------------------------------------------------------ second version
def ea1b_stuck(t, im, m): return text(im, "First it has to work here.", 0.045, 0.105, 62, seen(t, 0.5, 4.4))


def ea3b_shot(t, im, m):
    im = text(im, "Springs: 14.8 J, as much energy as\na cricket ball at 50 km/h", 0.045, 0.135, 54, seen(t, 0.4, 4.55)); im = text(im, "by our sums", 0.045, 0.222, 38, seen(t, 0.4, 4.55)); return text(im, "The dart leaves at 26 km/h,\nby our sums", 0.045, 0.135, 54, seen(t, 6.4, 9.3))


def pull_b(t):
    """kg on the line in ea7b"""
    s = lambda a, b: (lambda u: u * u * (3 - 2 * u))(min(max((t - a) / (b - a), 0), 1)); k = 4.0 * (0.22 * s(TAUT_B - 0.25, TAUT_B + 0.35) + 0.78 * s(TAUT_B + 0.3, LOOSE_B)) - 0.9 * s(LOOSE_B + 0.2, LOOSE_B + 1.2) + 0.6 * s(5.6, 6.4) - 1.9 * s(7.1, 8.8) - 1.1 * s(9.1, 9.8); return max(k + (0.05 * math.sin(9 * t) if TAUT_B < t < 9 else 0), 0) if t > TAUT_B - 0.25 else 0.0


ROPE_IN = 0.39      # height of the rope in dart_in_ground.jpg, 0 top, 1 bottom
SLOPE = ((2.12, .185), (2.50, .179), (2.88, .173), (3.25, .166), (3.62, .161), (4.00, .157), (4.38, .155), (4.75, .158), (5.12, .159), (5.50, .161), (5.88, .163), (6.25, .170), (6.62, .181), (7.00, .194), (7.38, .210), (7.75, .228), (8.12, .244), (8.50, .257), (8.88, .264), (9.25, .267), (9.62, .268), (10.0, .268))     # second, how steeply the rope falls from the launcher to the window (measured in the pictures)
EDGE_GAP, ROUND = 56, 145      # free space between the window and the edge of the picture, radius of the window (pixels at full HD); the launcher comes as far as x = 1551


def no_rope(im, t, m, x0, a):
    """takes the rope away to the right of x0 (pixels), where it would come out behind the window: finds it by its colour, then fills its place from just above and below"""
    A = np.asarray(im, np.float32); H, W = A.shape[:2]; k = H / 1080; lx, ly = m["lip"][0] * W, m["lip"][1] * H; o = A[..., 0] - 0.5 * (A[..., 1] + A[..., 2]); sl = float(np.interp(t, *zip(*SLOPE))) * H / W; X, Y, N = [], [], []
    for x in range(int(lx + 25 * k), W, max(1, int(3 * k))):
        lo = max(int(ly + sl * (x - lx) - 45 * k), 0); c = o[lo:lo + int(90 * k), x]; w = np.clip(c - np.median(c) - 25, 0, None)
        if w.sum() > 40: X.append(x); Y.append(lo + (w * np.arange(len(w))).sum() / w.sum()); N.append((w > 0).sum())
    if len(X) < 12: return im
    p = np.polyfit(X, Y, 2); h = int(round(min(np.percentile(N, 90) / 2 + 4 * k, 15 * k))) + 1; B = A.copy()
    for x in range(max(int(x0), 0), W):
        y = int(round(np.polyval(p, x))); u, v = y - h, y + h
        if u < 4 or v > H - 5: continue
        q = np.linspace(0, 1, v - u + 1)[:, None]; B[u:v + 1, x] = A[u - 3:u + 1, x].mean(0) * (1 - q) + A[v:v + 4, x].mean(0) * q
    return Image.fromarray(np.uint8(np.clip(A + (B - A) * a + 0.5, 0, 255)))


def far_end(im, t, m):
    """a round window at the right, where the rope goes: the dart in the ground (last picture of ea6), so that both ends of the rope are seen at once. The rope ends at it"""
    a = ease((t - 2.15) / 0.3)
    if a <= 0 or "lip" not in m: return im
    W, H = im.size; k = H / 1080; r = ROUND * k * (0.86 + 0.14 * a); cx = W - (EDGE_GAP + ROUND) * k; lx, ly = m["lip"][:2]; x = (cx - r) / W; y = ly + float(np.interp(t, *zip(*SLOPE))) * (x - lx); q = int(2 * r); im = no_rope(im, t, m, cx, a)
    I = Image.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "dart_in_ground.jpg")).resize((q, q), Image.LANCZOS); cy = y * H + (0.5 - ROPE_IN) * q; w = 5 * k; n = 4; M = Image.new("L", (q * n, q * n), 0); ImageDraw.Draw(M).ellipse((0, 0, q * n - 1, q * n - 1), fill=int(255 * a)); im = im.copy(); im.paste(I, (int(cx - q / 2), int(cy - q / 2)), M.resize((q, q), Image.LANCZOS))
    return layer(im, lambda d, u: d.ellipse([(cx - r) * u / k, (cy - r) * u / k, (cx + r) * u / k, (cy + r) * u / k], outline=(255, 255, 255, 240), width=max(1, int(w * u / k))), a)


def ea7b_pull(t, im, m):
    im = far_end(im, t, m)
    im = text(im, "The rope could hold 60 kg.\nThe dirt lets go at about 4 kg.", 0.045, 0.125, 54, seen(t, TAUT_B - 0.2, 5.8)); im = text(im, "The wheels do most, the rope adds the rest.", 0.045, 0.155, 54, seen(t, 6.0, 9.4)); a = ease((t - TAUT_B + 0.35) / 0.3) * ease((9.75 - t) / 0.3); k = pull_b(t); im = text(im, "%.1f kg" % k, 0.045, 0.250, 76, a); im = text(im, "by our sums", 0.170, 0.257, 38, a)
    def bar(d, q): x0, x1, y = 1920 * 0.045, 1920 * 0.045 + 300, 1080 * 0.312; d.rounded_rectangle([x0 * q, y * q, x1 * q, (y + 16) * q], 8 * q, fill=(18, 20, 24, 170)); d.rounded_rectangle([x0 * q, y * q, (x0 + max(16, 300 * min(k / 4.2, 1))) * q, (y + 16) * q], 8 * q, fill=(255, 122, 26, 255))
    return layer(im, bar, a) if a > 0.01 else im
