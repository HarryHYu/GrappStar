"""What is written on ea2b_scan, and the times that picture, writing and sound share. Needs no Blender.
Display lines and fish eye as in the old ea2_aim (over_launch.py)."""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
SHOTS = ["ea2b_scan"]
# ------------------------------------------------------------------ times (seconds in the shot)
SWEEP0, SWEEP1 = 0.90, 3.90                 # the running line of light: from, to (near to far)
BLINK0, BLINK1 = 4.50, 5.90                 # three possible places blink
PICK, LINE1, CUT, NOD = 5.90, 6.70, 8.40, 9.00
CAND = 3                                    # number of places that blink; the first one is the one it picks
RING = 24                                   # points of a ring on the ground
LINE = 24                                   # points of the line from the machine
# ------------------------------------------------------------------ writing
_f = {}
def font(px, bold=False):
    k = (int(px), bold)
    if k not in _f: _f[k] = ImageFont.truetype("/usr/share/fonts/truetype/liberation/LiberationSans-%s.ttf" % ("Bold" if bold else "Regular"), k[0])
    return _f[k]
def ease(u): u = min(max(u, 0.0), 1.0); return u * u * (3 - 2 * u)
def seen(t, a, b, d=0.22): return ease((t - a) / d) * ease((b - t) / d)


def text(im, s, x, y, px=58, a=1.0, anchor="lm", bold=True):
    """white with a thin dark edge; x, y parts of the picture, px at full HD"""
    if a <= 0.01: return im
    W, H = im.size; k = W / 1920; L = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(L); f = font(max(px * k, 7), bold); e = max(1, round(px * k * 0.055)); d.multiline_text((x * W, y * H), s, font=f, fill=(255, 255, 255, 255), anchor=anchor, stroke_width=e, stroke_fill=(18, 20, 24, 235), spacing=px * k * 0.28)
    sh = L.filter(ImageFilter.GaussianBlur(5 * k)); sh = Image.merge("RGBA", [Image.new("L", im.size, 0)] * 3 + [sh.getchannel("A").point(lambda v: int(v * 0.45))]); im = im.convert("RGBA")
    for q in (sh, L): q.putalpha(q.getchannel("A").point(lambda v: int(v * a))); im = Image.alpha_composite(im, q)
    return im.convert("RGB")


def layer(im, draw, a=1.0, ss=2):
    """draw(d, k): with smooth edges, k = scale to full HD"""
    W, H = im.size; L = Image.new("RGBA", (W * ss, H * ss), (0, 0, 0, 0)); draw(ImageDraw.Draw(L), W * ss / 1920); L = L.resize((W, H), Image.LANCZOS)
    if a < 1: L.putalpha(L.getchannel("A").point(lambda v: int(v * a)))
    return Image.alpha_composite(im.convert("RGBA"), L).convert("RGB")


def planned(im, x, y, a):
    """the small word planned in a thin rounded frame, white at 75 %; x, y = left middle"""
    if a <= 0.01: return im
    def draw(d, k):
        f = font(30 * k); w = d.textlength("planned", font=f); X, Y = x * 1920 * k, y * 1080 * k
        d.rounded_rectangle([X, Y - 25 * k, X + w + 32 * k, Y + 25 * k], 14 * k, fill=(14, 16, 20, 120), outline=(255, 255, 255, 191), width=max(1, int(2.4 * k))); d.text((X + 16 * k + w / 2, Y), "planned", font=f, fill=(255, 255, 255, 191), anchor="mm")
    return layer(im, draw, a)


# ------------------------------------------------------------------ the display of the camera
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


def ea2b_scan(t, im, m):
    if t >= CUT:
        a = seen(t, CUT + 0.15, 11.3); im = text(im, "It only looks straight ahead.\nA bigger one would sit on a turntable.", 0.045, 0.885, 40, a, "lm", False); return planned(im, 0.045, 0.800, a)
    im = fisheye(im); at = lambda n: bent(m[n][0], m[n][1]); ok = lambda n: n in m and m[n][2] > 0.05; a0 = ease((t - 0.15) / 0.3)
    def hud(d, k):
        w = int(3 * k)
        for x, y, u, v in ((60, 60, 1, 1), (1860, 60, -1, 1), (60, 1020, 1, -1), (1860, 1020, -1, -1)): d.line([((x + 64 * u) * k, y * k), (x * k, y * k), (x * k, (y + 64 * v) * k)], fill=(255, 255, 255, 215), width=w)
        for u in (-1, 1): d.line([((960 + 14 * u) * k, 540 * k), ((960 + 42 * u) * k, 540 * k)], fill=(255, 255, 255, 110), width=w); d.line([(960 * k, (540 + 14 * u) * k), (960 * k, (540 + 42 * u) * k)], fill=(255, 255, 255, 110), width=w)
    im = layer(im, hud, a0)

    def ring(d, k, c, col, w, fill=None):
        if not all(ok(f"r{c}_{q}") for q in range(RING)): return
        p = [(at(f"r{c}_{q}")[0] * 1920 * k, at(f"r{c}_{q}")[1] * 1080 * k) for q in range(RING)]
        if fill: d.polygon(p, fill=fill)
        d.line(p + p[:2], fill=(20, 22, 26, 170), width=int((w + 5) * k), joint="curve"); d.line(p + p[:2], fill=col, width=int(w * k), joint="curve")

    if BLINK0 <= t < PICK:                   # it thinks: the three places light up one after the other
        def think(d, k):
            for c in range(CAND):
                on = 0.5 + 0.5 * math.cos((t - BLINK0) * 2 * math.pi * 2.6 - c * 2.1); ring(d, k, c, (255, 255, 255, int(70 + 185 * on ** 2)), 5 + 3 * on)
        im = layer(im, think, ease((t - BLINK0) / 0.15))
    if t >= PICK:
        u = ease((t - PICK) / (LINE1 - PICK)); P = [at(f"l{q}") for q in range(LINE) if ok(f"l{q}")]; n = u * (len(P) - 1); Q = P[:int(n) + 1]
        if n > int(n): p, q = P[int(n)], P[int(n) + 1]; Q = Q + [(p[0] + (q[0] - p[0]) * (n - int(n)), p[1] + (q[1] - p[1]) * (n - int(n)))]
        def chosen(d, k):
            if len(Q) > 1:
                pts = [(x * 1920 * k, y * 1080 * k) for x, y in Q]; d.line(pts, fill=(20, 22, 26, 150), width=int(9 * k), joint="curve"); d.line(pts, fill=(255, 255, 255, 255), width=int(5 * k), joint="curve")
            s = t - PICK; ring(d, k, 0, (255, 255, 255, 255), 7)
            if s < 0.5 and ok("goal"):
                gx, gy = at("goal"); r = 40 + 240 * s; d.ellipse([(gx * 1920 - r) * k, (gy * 1080 - r * 0.4) * k, (gx * 1920 + r) * k, (gy * 1080 + r * 0.4) * k], outline=(255, 255, 255, int(230 * (1 - s / 0.5))), width=int(4 * k))
        im = layer(im, chosen)
        if ok("goal"): gx, gy = at("goal"); im = text(im, "4.8 m", gx + 0.050, gy - 0.085, 66, ease((t - LINE1 + 0.25) / 0.25))
    for s, a, b in (("It scans the ground ahead.", 0.35, 3.10), ("Red: stones. Green: soft soil.", 3.15, 5.85), ("It picks the best spot itself.", 5.90, CUT + 0.3)):
        im = text(im, s, 0.060, 0.125, 62, seen(t, a, b, 0.18))
    return planned(im, 0.060, 0.205, ease((t - 0.6) / 0.25))
