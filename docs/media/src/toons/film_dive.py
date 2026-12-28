"""tr1_dive, three seconds from GRAPPSTAR on the Moon to the field: silence, up and away, the camera whips round to the Earth and dives, Australia, the coast, the suburb, the field.
Real pictures from above (dive_fetch.py gets them and says whose they are), laid on a ball and looked at from straight above. No Blender: fr gives finished pictures.
The place in the middle and the finished pictures of this scene are not in the public project: the place stands only in ~/gs_render/dive/place.json ([longitude, latitude])."""
import json, math, os, subprocess, functools
import numpy as np
from PIL import Image
import timeline as TL
from film import shot
FPS = 24; D = os.path.join(os.path.expanduser("~"), "gs_render", "dive"); RE, RM = 6371.0, 1737.4      # km
TAN = 0.364                                                          # half the height of the picture, one unit away
HOLD, UP, WHIP, DIVE, LAND, END = 0.20, (0.20, 1.12), (0.92, 1.42), (1.28, 2.74), (2.64, 2.96), TL.SEC["tr1_dive"]
W0, STEPS, PX = 2600.0, 12, 2400; KM = 6378.137
MOON = (-20.0, 6.0)                                                  # what of the Moon is in the middle (near Copernicus)
lin = lambda u: min(max(u, 0.0), 1.0)
soft = lambda u: lin(u) ** 2 * (3 - 2 * lin(u))
softer = lambda u: lin(u) ** 3 * (lin(u) * (lin(u) * 6 - 15) + 10)


def take(a, y, x):
    """picture a at the places y, x (rows, columns), smooth between the pixels; a: float32 (h, w, 3)"""
    h, w = a.shape[:2]; y, x = np.clip(y, 0, h - 1.001).astype(np.float32), np.clip(x, 0, w - 1.001).astype(np.float32); i, j = y.astype(np.int32), x.astype(np.int32); v, u = (y - i)[..., None], (x - j)[..., None]; f = a.reshape(-1, 3); k = i * w + j
    p = f.take(k, 0); q = f.take(k + 1, 0); r = f.take(k + w, 0); s = f.take(k + w + 1, 0); p += (q - p) * u; r += (s - r) * u; p += (r - p) * v; return p


def load(n): return (np.asarray(Image.open(os.path.join(D, n + ".jpg")).convert("RGB"), np.float32) / 255) ** 2.2
def half(a): h, w = a.shape[0] // 2 * 2, a.shape[1] // 2 * 2; a = a[:h, :w]; return (a[0::2, 0::2] + a[1::2, 0::2] + a[0::2, 1::2] + a[1::2, 1::2]) / 4
def low(a):
    """the colours of a square without its details, 300 pixels wide"""
    from scipy.ndimage import gaussian_filter
    while a.shape[0] > 300: a = half(a)
    return gaussian_filter(a, (27, 27, 0), mode="nearest")
def big(b, n): return np.stack([np.asarray(Image.fromarray(b[..., c]).resize((n, n), Image.BILINEAR)) for c in range(3)], -1)


def sea(a):
    """one calm sea: the satellite pictures were put together out of many days and the open water has seams. The sea is what one meets in every row from the right edge up to the coast, not the dark bush up the rivers"""
    from scipy.ndimage import gaussian_filter, binary_closing, median_filter
    b = a
    while b.shape[0] > 600: b = half(b)
    m = np.pad((b[..., 2] > b[..., 0] * 1.35) & (b[..., 2] > b[..., 1]) & (b.sum(-1) < 0.22), 8, mode="edge"); m = binary_closing(m, iterations=4)[8:-8, 8:-8]; n = m.shape[1]
    c = np.where(m.all(1), 0, n - np.argmin(m[:, ::-1], 1)); c = np.maximum(c, median_filter(c, 151, mode="nearest") - 6) + 3; g = gaussian_filter((np.arange(n)[None] >= c[:, None]).astype(np.float32), 2.0)
    return a + (np.array([0.012, 0.030, 0.075], np.float32) - a) * big(np.repeat(g[..., None], 3, 2), a.shape[0])


@functools.lru_cache(1)
def layers():
    """the squares, from the smallest to the largest, each with its half, quarter and eighth: one kind of picture turns into the next, and at its edge each one has the colours of the next larger one"""
    a = {}
    for k in range(STEPS):
        q = [load("%s_%02d" % (n, k)) for n in ("air", "sat", "far") if os.path.exists(os.path.join(D, "%s_%02d.jpg" % (n, k)))]
        if k == 4: q = q[1:]                                         # the wide aerial picture has holes in the sea
        a[k] = q[0] if len(q) == 1 else (q[0] + q[1]) / 2
        if 4 <= k <= 8: a[k] = sea(a[k])
        if k in (2, 3): c = big(low(a[k]), PX); a[k] = np.clip(0.88 * c + 1.4 * (a[k] - c), 0, 1)      # these two are hazy
    g = np.linspace(-1, 1, PX, dtype=np.float32); r = np.maximum(abs(g)[None], abs(g)[:, None]); w = np.clip((r - 0.30) / 0.62, 0, 1); w = (w * w * (3 - 2 * w))[..., None]
    for k in range(STEPS - 2, -1, -1):
        b = a[k + 1][PX // 4:PX * 3 // 4, PX // 4:PX * 3 // 4]; A, B = low(a[k]), low(b); a[k] = np.clip(a[k] * (1 + (w if k not in (2, 3) else 0.35 + 0.65 * w) * (big((B + 0.004) / (A + 0.004), PX) - 1)), 0, 1)
    out = []
    for k in range(STEPS): m = [a.pop(k)]; [m.append(half(m[-1])) for _ in range(3)]; out.append(m)
    return out


@functools.lru_cache(4)
def ball(n):
    m = [load(n)]; [m.append(half(m[-1])) for _ in range(2)]; return m


@functools.lru_cache(1)
def place(): return json.load(open(os.path.join(D, "place.json")))


def soft_(u): return u * u * (3 - 2 * u)


def look(what, h, W, H, ox=0.0, turn=0.0, sun=(0.55, 0.35, 0.75), light=1.0):
    """the ball from h km above the spot in the middle; ox: moved to the right (half heights); turn: degrees. (picture, how much it covers)"""
    R = RE if what == "earth" else RM; lo, la = place() if what == "earth" else MOON; lo, la = math.radians(lo), math.radians(la); a = math.radians(turn)
    y, x = np.mgrid[0:H, 0:W]; u = ((x + 0.5 - W / 2) / (H / 2) - ox); v = -(y + 0.5 - H / 2) / (H / 2); u, v = (u * math.cos(a) - v * math.sin(a)) * TAN, (u * math.sin(a) + v * math.cos(a)) * TAN
    n = 1 / np.sqrt(u * u + v * v + 1); b = (R + h) * n; q = b * b - (2 * R * h + h * h); hit = q > 0; s = (2 * R * h + h * h) / (b + np.sqrt(np.maximum(q, 0))); px, py, pz = u * n * s, v * n * s, R + h - n * s
    lat = np.arcsin(np.clip((py * math.cos(la) + pz * math.sin(la)) / R, -1, 1)); dl = np.arctan2(px, pz * math.cos(la) - py * math.sin(la)); T = ball(what); px_km = 2 * h * TAN / H                 # km a pixel in the middle
    tex = T[0]; per = 2 * math.pi * R / tex.shape[1]; m = int(min(max(round(math.log2(max(px_km / per, 1e-9))), 0), len(T) - 1)); tex = T[m]; hh, ww = tex.shape[:2]; col = take(tex, (0.5 - lat / math.pi) * hh - 0.5, ((lo + dl) / (2 * math.pi) + 0.5) % 1 * ww - 0.5)
    if what == "earth":
        col = col * 1.25; mx = KM * dl; my = KM * (np.arctanh(np.sin(lat)) - math.atanh(math.sin(la)))      # Mercator, km from the middle
        far = math.hypot(W / H, 1) * TAN * h * 1.25; mk = 1 / math.cos(la)                        # what the picture's corner sees
        for k in range(STEPS - 1, -1, -1):
            w = W0 / 1000 * 2 ** k; on = w / mk / px_km                                    # so many pixels wide on the picture
            if on < 260 or (k > 0 and W0 / 1000 * 2 ** (k - 1) / 2 * 0.84 > far * mk): continue
            r = np.maximum(abs(mx), abs(my)) / (w / 2); al = np.clip((1 - r) / 0.16, 0, 1) * soft((on - 260) / 400) * hit; al = al * al * (3 - 2 * al); ok = al > 0
            if not ok.any(): continue
            lev = int(min(max(round(math.log2(PX / on)), 0), 3)); t = layers()[k][lev]; s_ = t.shape[0]; c = take(t, (0.5 - my[ok] / w) * s_ - 0.5, (0.5 + mx[ok] / w) * s_ - 0.5); col[ok] += (c - col[ok]) * al[ok][:, None]
    # light: a real sun from the side while one sees the whole ball, plain daylight near the ground
    S = np.array(sun) / np.linalg.norm(sun); nl = (px * S[0] + py * S[1] + pz * S[2]) / R; sh = np.clip((nl + 0.08) / 0.75, 0, 1); f = light * soft((math.log10(max(h, 1)) - 2.6) / 1.0); col = col * (1 - f + f * sh)[..., None].astype(np.float32)
    cov = np.clip(np.sqrt(np.maximum(q, 0)) / (R * 0.035), 0, 1) * hit
    if what == "earth":
        air = np.array([0.20, 0.42, 0.95], np.float32); up = np.clip(1 - np.sqrt(np.maximum(q, 0)) / (R * 0.75), 0, 1) ** 2.2 * f * sh * hit; col = col * (1 - 0.55 * up)[..., None] + air * (0.75 * up)[..., None]
        d = np.sqrt(np.maximum((R + h) ** 2 * (1 - n * n), 0)) / R - 1; glow = np.exp(-np.maximum(d, 0) / 0.022) * f * np.clip(nl + 0.35, 0, 1) * (1 - cov); return col.astype(np.float32) * cov[..., None].astype(np.float32) + (air * (0.8 * glow)[..., None]).astype(np.float32), np.clip(cov + 0.5 * glow, 0, 1)
    return (col * 2.1 * cov[..., None]).astype(np.float32), cov


@functools.lru_cache(2)
def stars(W, H):
    r = np.random.default_rng(4); w = W * 3; a = np.zeros((H, w), np.float32); n = 700; y, x = r.integers(1, H - 1, n), r.integers(1, w - 1, n); b = r.uniform(0.05, 1, n) ** 3
    for i, j, q in zip(y, x, b): a[i, j] += q; a[i - 1:i + 2, j] += q * 0.25; a[i, j - 1:j + 2] += q * 0.25
    return a


def small(im, W, H, s, blur=0):
    """picture im, s times as large, in the middle; with how much it covers (soft edges)"""
    h, w = im.shape[:2]; y, x = np.mgrid[0:H, 0:W]; u = ((x + 0.5 - W / 2) / s + W / 2) * w / W - 0.5; v = ((y + 0.5 - H / 2) / s + H / 2) * h / H - 0.5; r = np.hypot((x + 0.5 - W / 2) / (W / 2), (y + 0.5 - H / 2) / (H / 2)) / s
    return take(im, v, u), np.maximum(np.abs((x + 0.5 - W / 2) / (W / 2)), np.abs((y + 0.5 - H / 2) / (H / 2))) / s, r


def edge(name, i, W, H, src):
    p = os.path.join(D, "%s_%d.png" % (name, H))
    if not os.path.exists(p): subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-vf", "select='eq(n,%d)',scale=%d:%d:flags=lanczos" % (i, W, H), "-frames:v", "1", p], check=True)
    return (np.asarray(Image.open(p).convert("RGB"), np.float32) / 255) ** 2.2


def one(t, W, H, title, field):
    """the sharp picture at second t"""
    if t <= HOLD: return title
    if t >= LAND[1]: return field
    out = np.zeros((H, W, 3), np.float32); p = softer((t - WHIP[0]) / (WHIP[1] - WHIP[0])); far = 4.6
    if t < DIVE[1]:
        k = soft((t - UP[0]) / 0.7) * (1 - soft((t - 1.7) / 0.35))
        if k > 0: s = stars(W, H); o = int(W * 0.95 * p + 0.03 * W * soft((t - UP[0]) / 1.2)); out += (s[:, o:o + W, None] * k)
    if t < WHIP[1]:
        u = lin((t - UP[0]) / (UP[1] - UP[0])); L = math.log(6170 / 180); e = (0.35 * u ** 2 + 0.65 * soft(u)); h = 180 * math.exp(L * e); m, c = look("moon", h, W, H, -far * p, sun=(-0.62, 0.25, 0.70)); out = out * (1 - c[..., None]) + m
        z = math.exp(-L * e)
        if z > 0.05: a, sq, r = small(title, W, H, z); q = soft((1 - z) / 0.30); al = (soft_(np.clip((1.0 - sq) / max(6 * (1 - z), 1e-4), 0, 1)) if z < 0.35 or 6 * (1 - z) < 1 else soft_(np.clip(1.0 - sq, 0, 1))) * (1 - q) + soft_(np.clip((1.05 - r) / 0.75, 0, 1)) * (sq < 1) * q; al = al * (1 - soft((-math.log(z) - 0.35) / 1.1)); out += (a - out) * al[..., None].astype(np.float32)
    if t > WHIP[0]:
        u = lin((t - DIVE[0]) / (DIVE[1] - DIVE[0])); e = 0.10 * u + 0.90 * softer(u ** 0.96); h = 16450 * math.exp(-math.log(16450 / 1.545) * e); m, c = look("earth", h, W, H, far * (1 - p), turn=-32 * (1 - soft(u * 1.1))); out = out * (1 - c[..., None]) + m
    if t > LAND[0]:
        u = lin((t - LAND[0]) / (LAND[1] - LAND[0])); a, _, _ = small(field, W, H, 1 + 0.9 * (1 - u) ** 2.2); al = soft(u * 1.15); out += (a - out) * al
    return out


def rate(t):
    """how fast the picture grows (log a second) and slides (half heights a second) at second t"""
    d = 1e-3; up = lambda t: math.log(6170 / 180) * (lambda u: 0.35 * u ** 2 + 0.65 * soft(u))(lin((t - UP[0]) / (UP[1] - UP[0]))); dn = lambda t: -math.log(16450 / 1.545) * (lambda u: 0.10 * u + 0.90 * softer(u ** 0.96))(lin((t - DIVE[0]) / (DIVE[1] - DIVE[0]))); f = up if t < (WHIP[0] + WHIP[1]) / 2 else dn
    p = lambda t: softer((t - WHIP[0]) / (WHIP[1] - WHIP[0])); return -(f(t + d) - f(t - d)) / (2 * d), -4.6 * (p(t + d) - p(t - d)) / (2 * d)


def smear(x, t, step):
    """fills the gaps between the moments of one picture, step seconds apart: otherwise fast things stand there as rows of dots. x: light, (h, w, 3)"""
    g, v = rate(t); H, W = x.shape[:2]; far = max(abs(g) * step * W / 2, abs(v) * step * H / 2); n = min(int(far / 1.5) + 1, 16)
    if n < 2: return x
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); S = 0
    for j in range(n): q = (j + 0.5) / n - 0.5; k = math.exp(-g * step * q); S = S + take(x, (yy - H / 2) * k + H / 2, (xx - W / 2) * k + W / 2 - v * step * q * H / 2)
    return S / n


@shot("tr1_dive")
def tr1_dive(o):
    import join as J
    W, H = o["w"], o["h"]; pic = {}
    def ends():
        if not pic: p = min(J.parts("ea1b_stuck")); pic["a"] = edge("title", TL.pictures("bu4_title") - 1, W, H, os.path.join(J.OUT, "bu4_title.mp4")); pic["b"] = edge("field", 0, W, H, p[2])
        return pic["a"], pic["b"]
    def fr(i):
        t = i / FPS; a, b = ends(); n = 1 if t < HOLD - 0.03 or t > LAND[1] + 0.03 else 14; S = 0
        for j in range(n): S = S + one(t + ((j + 0.5) / n - 0.5) * 0.62 / FPS * (n > 1), W, H, a, b)
        S = smear(np.float32(S / n), t, 0.62 / FPS / n) if n > 1 else S / n; x = np.clip(S, 0, 1) ** (1 / 2.2) * 255; return Image.fromarray(np.uint8(np.clip(x + np.random.default_rng(i).uniform(0, 1, x.shape[:2])[..., None], 0, 255)))
    fr.marks = lambda i: {}; return fr
