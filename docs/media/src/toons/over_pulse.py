"""What is written and drawn on ea4b_flight and ea5b_flip. Needs no Blender. Every ring, dot and line sits on a point of the scene (fr.marks of film_pulse.py), so all of it can be changed without rendering again."""
import json, math, os
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter
import over_flight as OF
from over_flight import text, soft, pop, bend, raw, torn, font, SUN, MINT, LINE, BOX
HERE = os.path.dirname(os.path.abspath(__file__)); SHOTS = ["ea4b_flight", "ea5b_flip"]
CUT1, CUT2 = 3.0, 7.0; SENT, HIT = (7.9, 9.55, 11.1), (9.0, 10.6, 12.1)       # as in film_pulse.py
RED, ORANGE, GREEN = (255, 58, 44), (255, 164, 36), (74, 236, 98); COL = (RED, RED, ORANGE, GREEN); GLOW = (255, 240, 170); SEEN = 5.0      # SEEN: it notices the stone
_D = {}


def data():
    if not _D: _D.update(json.load(open(os.path.join(HERE, "pulse_map.json"))))
    return _D


def mix(a, b, u): return tuple(int(round(p + (q - p) * u)) for p, q in zip(a, b))
def layer(im): L = Image.new("RGBA", im.size, (0, 0, 0, 0)); return L, ImageDraw.Draw(L)
def lay(im, L): return Image.alpha_composite(im.convert("RGBA"), L).convert("RGB")
def dim(L, a): return L if a >= 1 else (L.putalpha(L.getchannel("A").point(lambda v: int(v * max(a, 0)))) or L)


def planned(im, x, y, a):
    """the word planned in a thin frame; x, y: left end of its foot line (parts of the picture)"""
    return im                                                       # the student took all these tags out (27 Dec)
    if a <= 0: return im
    W, H = im.size; k = H / 1080; L, d = layer(im); f = font(34 * k, False); b = d.textbbox((x * W, y * H), "planned", font=f, anchor="ls"); p = 11 * k; d.rounded_rectangle((b[0] - p, b[1] - p, b[2] + p, b[3] + p), 9 * k, fill=(14, 16, 18, 90), outline=(255, 255, 255, 191), width=max(1, round(2 * k))); d.text((x * W, y * H), "planned", font=f, anchor="ls", fill=(255, 255, 255, 191)); return lay(im, dim(L, a))


def width(words, px, bold=True): return font(px, bold).getlength(words) / 1920


def hoop(d, P, c, k, a=1.0, cross=0.0, w=8.0, fill=0.16):
    """a ring on the ground; P: its points in the picture (pixels), cross: how strongly it is crossed out"""
    if len(P) < 12: return
    al = lambda q: int(255 * min(max(a * q, 0), 1)); d.polygon(P, fill=(*c, al(fill))); Q = P + P[:2]; d.line(Q, fill=(12, 14, 16, al(0.55)), width=max(1, round((w + 5) * k)), joint="curve"); d.line(Q, fill=(*c, al(1)), width=max(1, round(w * k)), joint="curve")
    if cross > 0:
        n = len(P)
        for j in (n // 8, n // 8 + n // 4): p, q = P[j], P[(j + n // 2) % n]; m = ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2); e = lambda z: (m[0] + (z[0] - m[0]) * cross, m[1] + (z[1] - m[1]) * cross); d.line([e(p), e(q)], fill=(*c, al(1)), width=max(1, round(w * k)))


def dots(d, P, c, k, a=1.0, step=22.0, r=3.4, phase=0.0):
    """a dotted line through the points P"""
    if len(P) < 2: return
    P = np.array(P); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    for q in np.arange(phase * step * k, L[-1], step * k): x, y = np.interp(q, L, P[:, 0]), np.interp(q, L, P[:, 1]); b = (r + 1.6) * k; d.ellipse((x - b, y - b, x + b, y + b), fill=(12, 14, 16, int(120 * a))); b = r * k; d.ellipse((x - b, y - b, x + b, y + b), fill=(*c, int(255 * a)))


def hull(P):
    P = sorted(set(P)); f = lambda Q: [None]
    def half(Q):
        h = []
        for p in Q:
            while len(h) > 1 and (h[-1][0] - h[-2][0]) * (p[1] - h[-2][1]) - (h[-1][1] - h[-2][1]) * (p[0] - h[-2][0]) <= 0: h.pop()
            h.append(p)
        return h[:-1]
    return half(P) + half(P[::-1])


def above(P, tail, nose, R, H):
    """only the part of the dart that stands out of the ground hides the ring: cut off beyond the middle of the ring"""
    T, N, C = (np.mean(q, 0) for q in (tail, nose, R)); e = (N - T) / (np.linalg.norm(N - T) + 1e-6); end = float((C - T) @ e) + 0.012 * H; s = [float((np.array(p) - T) @ e) - end for p in P]; o = []
    for j in range(len(P)):
        (p, a), (q, b) = (P[j - 1], s[j - 1]), (P[j], s[j])
        if a * b < 0: u = a / (a - b); o.append((p[0] + (q[0] - p[0]) * u, p[1] + (q[1] - p[1]) * u))
        if b <= 0: o.append(q)
    return o if len(o) > 2 else P


# ------------------------------------------------------------------ 1: it feels
def feels(t, im, M):
    a = soft((t - 0.95) / 0.35) * (1 - soft((t - 2.65) / 0.25)); W, H = im.size; k = H / 1080
    if a > 0 and "S" in M:
        x, y = M["S"][0] * W, M["S"][1] * H; u, v = M["U"][0] * W - x, M["U"][1] * H - y; n = math.hypot(u, v) or 1; u, v = u / n, v / n; l = 215 * k * max(pop((t - 0.95) / 0.45), 0); G, g = layer(im); r = 44 * k; g.ellipse((x - r, y - r, x + r, y + r), fill=(*MINT, 210)); g.line((x, y, x + u * l, y + v * l), fill=(*MINT, 200), width=round(20 * k)); im = lay(im, dim(G.filter(ImageFilter.GaussianBlur(15 * k)), a * 0.8))
        L, d = layer(im); r = 11 * k; e = (x + u * l, y + v * l); h = 34 * k
        for c, w in (((12, 14, 16, 190), 7), ((*MINT, 255), 0)):
            q = r + w * k / 2; d.ellipse((x - q, y - q, x + q, y + q), fill=c); d.line((x, y, e[0] - u * h * 0.6, e[1] - v * h * 0.6), fill=c, width=round((11 + w) * k)); z = w * k * 0.9; d.polygon([(e[0] + u * z * 1.5, e[1] + v * z * 1.5), (e[0] - u * (h + z) - v * (h * 0.62 + z), e[1] - v * (h + z) + u * (h * 0.62 + z)), (e[0] - u * (h + z) + v * (h * 0.62 + z), e[1] - v * (h + z) - u * (h * 0.62 + z))], fill=c)
        im = lay(im, dim(L, a))
    a = soft((t - 0.55) / 0.25) * (1 - soft((t - 2.85) / 0.12)); return planned(text(im, 0.045, 0.905, "It feels how it flies.", 72, a), 0.045 + width("It feels how it flies.", 72) + 0.022, 0.900, a)


# ------------------------------------------------------------------ 2: through its own camera
def on_map(p, W, H, box, t):
    X0 = -5.45 + 1.9 * soft((t - 3.9) / 1.8); s = (box[3] - box[1]) * H * 0.93 / (1.5 - X0); return (box[0] + box[2]) / 2 * W - (p[1] - 0.05) * s, box[3] * H - (box[3] - box[1]) * H * 0.035 - (p[0] - X0) * s


def noted(x, y): return x < 0.40 and 0.905 < y < 0.990                 # here join.py writes its small note: no marks under it


def sees(t, im, marks):
    W, H = im.size; k = H / 1080; s = t - CUT1; im = raw(im, t)
    if s < 0.29:                                                         # the camera switches itself on: a bright line opens
        o = soft((s - 0.04) / 0.16); B = Image.new("RGB", im.size, (3, 3, 4)); h = int(H * max(o, 0.006) / 2)
        if s >= 0.035: B.paste(Image.blend(Image.new("RGB", im.size, (226, 240, 236)), im, soft((s - 0.10) / 0.18)).crop((0, H // 2 - h, W, H // 2 + h)), (0, H // 2 - h))
        im = B
    D = data(); P = D["points"]; o = soft((s - 0.42) / 0.30); box = tuple(b + (0.30 * (1 - o) if j % 2 == 0 else 0) for j, b in enumerate(BOX)); L, d = layer(im); w = lambda q: max(1, int(round(q * k))); bad = soft((t - SEEN) / 0.12); beat = 0.5 + 0.5 * math.cos((t - SEEN) * 2 * math.pi * 1.6) if t > SEEN else 0
    for key, (x, y, z) in marks.items():
        if key[0] == "R": continue
        g = P[int(key)]; a = t - g["s"]; x, y = bend(x, y, W, H)
        if a < 0 or not (0 < x < 0.72 and 0 < y < 1) or z <= 0 or noted(x, y): continue
        c = SUN if g["kind"] == "stone" else MINT; X, Y = x * W, y * H; r = (11 + 34 * (1 - soft(a / 0.16))) * k; al = int(255 * min(1, a / 0.06) * (1 - 0.55 * bad)); d.ellipse((X - r - 2 * k, Y - r - 2 * k, X + r + 2 * k, Y + r + 2 * k), outline=(10, 14, 16, int(al * 0.55)), width=w(7)); d.ellipse((X - r, Y - r, X + r, Y + r), outline=(*c, al), width=w(3.5)); q = 3.6 * k; d.ellipse((X - q, Y - q, X + q, Y + q), fill=(*c, al))
    R = [bend(marks[f"R0_{j}"][0], marks[f"R0_{j}"][1], W, H) for j in range(36) if f"R0_{j}" in marks]; a = soft((t - 4.0) / 0.2)      # where it is going to land
    if a > 0 and len(R) == 36:
        m = np.mean(R, 0); z = 1 + 1.6 * (1 - pop((t - 4.0) / 0.4)) + 0.10 * bad * beat; low = 0.36 * (max(y for _, y in R) - min(y for _, y in R)); hoop(d, [((m[0] + (x - m[0]) * z * 1.10) * W, (m[1] + low + (y - m[1]) * z * 1.45) * H) for x, y in R], mix((255, 255, 255), RED, bad), k, a, 0.0, 7 + 3 * bad, 0.10 + 0.16 * bad)
    G, g_ = layer(im)
    if o > 0:
        q = [box[0] * W, box[1] * H, box[2] * W, box[3] * H]; g_.rounded_rectangle(q, 18 * k, fill=(9, 14, 18, int(212 * o)), outline=(*mix((235, 245, 245), RED, bad * beat), int(170 * o)), width=w(2.5 + 2 * bad)); now = [np.interp(t, [a_[0] for a_ in D["at"]], [a_[j] for a_ in D["at"]]) for j in (1, 2, 3)]; way = [p for p in D["way"] if p[0] < now[0]] + [now]; rx, ry = on_map(D["rover"], W, H, box, t); a_, b = 30 * k, 45 * k; g_.rounded_rectangle((rx - a_, ry - b, rx + a_, ry + b), 5 * k, fill=(120, 126, 134, int(255 * o)))
        for sx in (-1, 1):
            for sy in (-0.72, 0, 0.72): g_.rounded_rectangle((rx + sx * (a_ + 4 * k) - 5 * k, ry + sy * b - 9 * k, rx + sx * (a_ + 4 * k) + 5 * k, ry + sy * b + 9 * k), 3 * k, fill=(70, 76, 82, int(255 * o)))
        xy = [on_map(p, W, H, box, t) for p in way]; g_.line(xy, fill=(*LINE, int(255 * o)), width=w(5), joint="curve"); sx, sy = on_map(D["spot"], W, H, box, t); a = soft((t - 4.25) / 0.2); c = mix((255, 255, 255), RED, bad); dots(g_, [xy[-1], (sx, sy)], c, k, a * o * 0.9, 15, 2.4, 0.9)
        if a > 0:
            if bad > 0: g_.polygon([(sx + 15 * k * math.cos(q) * (1 + 0.16 * math.sin(3 * q)), sy + 13 * k * math.sin(q)) for q in np.arange(12) / 12 * 6.2832], fill=(*SUN, int(255 * bad)))
            r = (30 + 40 * (1 - soft((t - 4.25) / 0.25)) + 4 * bad * beat) * k; g_.ellipse((sx - r, sy - r, sx + r, sy + r), outline=(*c, int(255 * a)), width=w(5))
        for g in P:
            a = t - g["s"] - 0.52
            if a >= 0: x, y = on_map(g["p"], W, H, box, t); c = SUN if g["kind"] == "stone" else MINT; r = (4.6 + 7 * (1 - soft(a / 0.2))) * k; g_.ellipse((x - r, y - r, x + r, y + r), fill=(*c, int(255 * o)))
        x, y = xy[-1]; g_.polygon([(x + r_ * k * math.cos(b - math.pi / 2), y + r_ * k * math.sin(b - math.pi / 2)) for r_, b in ((21, 0), (15, 2.5), (7, math.pi), (15, -2.5))], fill=(255, 255, 255, int(255 * o)), outline=(20, 20, 20, int(255 * o)))
    B = [int(round(v)) for v in (box[0] * W, box[1] * H, min(box[2], 1) * W, box[3] * H)]
    if B[2] > B[0]: L.paste(Image.alpha_composite(L.crop(B), G.crop(B)), B[:2])
    for g in P:
        a = (t - g["s"] - 0.14) / 0.38
        if 0 < a < 1 and o > 0.3: x0, y0 = bend(*g["from"], W, H); x1, y1 = on_map(g["p"], W, H, box, t); c = SUN if g["kind"] == "stone" else MINT; f = lambda u: (lambda v: (x0 * W + (x1 - x0 * W) * v, y0 * H + (y1 - y0 * H) * v - 70 * k * math.sin(math.pi * v)))(soft(u)); d.line([f(max(0, a - 0.16 + 0.04 * j)) for j in range(5)], fill=(*c, 120), width=w(3)) if not noted(f(max(0, a - 0.16))[0] / W, f(max(0, a - 0.16))[1] / H) else None; x, y = f(a); r = 5.5 * k; d.ellipse((x - r, y - r, x + r, y + r), fill=(*c, 0 if noted(x / W, y / H) else 255))
    o = soft((t - 3.40) / 0.2) * (1 - soft((t - SEEN + 0.12) / 0.1)); im = planned(text(lay(im, L), 0.045, 0.150, "The dart's own camera", 72, o), 0.045 + width("The dart's own camera", 72) + 0.022, 0.145, o); a = soft((t - SEEN) / 0.1)
    if a > 0:                                                             # red edge, and the words
        L, d = layer(im); d.rectangle((0, 0, W - 1, H - 1), outline=(*RED, int(255 * (0.35 + 0.5 * beat) * a)), width=w(16)); im = lay(im, L); z = 1 + 0.35 * (1 - pop((t - SEEN) / 0.3)); b = soft((t - SEEN - 0.45) / 0.2); w = "Hidden from the rover by a hump."; im = planned(text(im, 0.045, 0.185, "A stone! Too hard.", 104 * z, a), 0.055, 0.330, a); im = text(im, 0.047, 0.258, w, 54, b)
    return im


# ------------------------------------------------------------------ 3 and 4: from the side
PUFF = 15.42                                                       # the nose meets the slope (HITS in film_pulse.py)


def haze(t, im, M):
    """dry dust where the dart goes in: rises at once, about as high as the dart and twice as wide, thins out, gone at the end of the shot. After three pictures the dart is clear in front of it"""
    a = (t - PUFF) / 0.54
    if not 0 < a < 1 or "D0_0" not in M: return im
    W, H = im.size; k = H / 1080; P = lambda j: np.array([(M[f"D{j}_{q}"][0] * W, M[f"D{j}_{q}"][1] * H) for q in range(10)]); n0, n2 = P(0).mean(0), P(2).mean(0); c = n0 * 0.78 + n2 * 0.22; r = np.random.default_rng(8); go = 1 - (1 - min(a / 0.42, 1.0)) ** 2.2; up = go + 0.10 * a
    x0, y0, x1, y1 = [int(v) for v in (max(c[0] - 320 * k, 0), max(c[1] - 330 * k, 0), min(c[0] + 320 * k, W), min(c[1] + 90 * k, H))]; m = Image.new("L", (x1 - x0, y1 - y0), 0); lit = Image.new("L", m.size, 0)
    for i in range(46):                                               # soft balls, higher in the middle than at the sides
        f = r.uniform(-1, 1); s = k * (9 + 36 * go) * r.uniform(0.6, 1.25); x, y = c[0] - x0 + f * 165 * k * go, c[1] - y0 + 10 * k - r.uniform(0.0, 1.0) * (1 - 0.72 * f * f) * 185 * k * up; b = Image.new("L", m.size, 0); ImageDraw.Draw(b).ellipse((x - s, y - 0.85 * s, x + s, y + 0.85 * s), fill=int(r.uniform(90, 185))); b = b.filter(ImageFilter.GaussianBlur(0.80 * s)); m = ImageChops.screen(m, b); lit = ImageChops.screen(lit, ImageChops.offset(b, int(-0.35 * s), int(-0.40 * s)))
    g = np.asarray(m, float) / 255; l = np.asarray(lit, float) / 255; n = np.asarray(Image.fromarray(np.uint8(r.uniform(0, 255, (12, 17)))).resize(m.size, Image.BICUBIC), float) / 255; g = g * (0.62 + 0.55 * n) * 0.88 * min(1.0, a / 0.07) * (1 - soft((a - 0.16) / 0.84)) ** 1.25
    d = Image.new("L", im.size, 0); ImageDraw.Draw(d).polygon(hull([tuple(p) for p in np.vstack([P(0), P(1), P(2)])]), fill=255); d = np.asarray(d.filter(ImageFilter.GaussianBlur(3 * k)).crop((x0, y0, x1, y1)), float) / 255; g = np.clip(g * (1 - d * (0.35 + 0.45 * soft((a - 0.08) / 0.2))), 0, 1)[..., None]
    col = np.array([176, 146, 112.0]) + (np.array([238, 214, 178.0]) - [176, 146, 112]) * np.clip(1.25 * l - 0.15, 0, 1)[..., None]; im = im.convert("RGB"); B = np.asarray(im.crop((x0, y0, x1, y1)), float); im.paste(Image.fromarray(np.uint8(B * (1 - g) + col * g)), (x0, y0)); return im


def pulls(t, im, M):
    W, H = im.size; k = H / 1080; D = data(); at = lambda q: (M[q][0] * W, M[q][1] * H); L, d = layer(im); n = sum(t >= h for h in HIT); now = D["clock"][min(int(round(t * 24)), len(D["clock"]) - 1)]; T = D["T"]; a0 = soft((t - 7.15) / 0.3); ok = lambda q: q in M and M[q][2] > 0.05
    ring = lambda j: [at(f"R{j}_{q}") for q in range(36) if ok(f"R{j}_{q}")]; way = lambda j, t0: [at(f"W{j}_{q}") for q in range(97) if q / 96 * T[j] >= t0 and ok(f"W{j}_{q}")]; fade = 1 - soft((t - 14.6) / 0.8)
    if n: hoop(d, ring(0), (235, 235, 235), k, a0 * 0.42 * fade, 0.0, 4, 0.0); dots(d, way(0, D["when"][0]), (245, 245, 245), k, 0.70 * fade)      # the old way stays
    u = 1.0 if n == 0 else pop((t - HIT[n - 1]) / 0.32); c = COL[n] if n == 0 else mix(COL[n - 1], COL[n], soft((t - HIT[n - 1]) / 0.2)); R = ring(n)
    if n and u != 1: q = ring(n - 1); R = [(x0 + (x1 - x0) * u, y0 + (y1 - y0) * u) for (x0, y0), (x1, y1) in zip(q, R)] if len(q) == len(R) else R
    f = way(n, now + 0.012)
    if len(f) > 1 and t < 15.6: (dots(d, f, c, k, a0) if n == 0 else d.line(f, fill=(*c, int(235 * a0)), width=max(1, round(5 * k)), joint="curve"))
    flash = max(0, 1 - (t - HIT[n - 1]) / 0.5) if n else 0; hoop(d, R, c, k, a0, 1.0 if n < 2 else 0.0, 8 + 7 * flash, 0.20 + 0.35 * flash)
    B = [at(q) for q in M if q[0] == "D" and M[q][2] > 0]; m = Image.new("L", im.size, 0)
    if len(B) > 5: ImageDraw.Draw(m).polygon(above(hull(B), [at(f"D2_{q}") for q in range(10)], [at(f"D0_{q}") for q in range(10)], R, H), fill=255); L.putalpha(Image.composite(Image.new("L", im.size, 0), L.getchannel("A"), m))       # the dart is in front of all lines
    im = lay(im, L); G, g = layer(im); L, d = layer(im)                                        # the waves glow
    for j in range(3):
        a = soft((t - SENT[j]) / 0.15) * (1 - soft((t - HIT[j]) / 0.2)); P = [(q, at(f"H{j}_{q}")) for q in range(41) if ok(f"H{j}_{q}")]
        if a <= 0 or len(P) < 3: continue
        for (q, p0), (_, p1) in zip(P, P[1:]): z = a * math.exp(-((q - 20) / 11.0) ** 2); g.line((p0, p1), fill=(*GLOW, int(230 * z)), width=max(1, round(20 * k))); d.line((p0, p1), fill=(*GLOW, int(255 * z)), width=max(1, round(7 * k)))
    im = lay(lay(im, G.filter(ImageFilter.GaussianBlur(9 * k))), L)
    if n and t - HIT[n - 1] < 0.45 and len(B) > 5:                                             # the jerk: short strokes at its tail
        a = (t - HIT[n - 1]) / 0.45; tail = np.mean([at(f"D2_{q}") for q in range(10)], 0); nose = np.mean([at(f"D0_{q}") for q in range(10)], 0); e = (tail - nose) / (np.linalg.norm(tail - nose) + 1e-6); L, d = layer(im)
        for b in (-62, -22, 22, 62): b = math.radians(b); v = np.array([e[0] * math.cos(b) - e[1] * math.sin(b), e[0] * math.sin(b) + e[1] * math.cos(b)]); p, q = tail + v * k * (22 + 50 * brake(a)), tail + v * k * (48 + 62 * brake(a)); d.line((*p, *q), fill=(255, 255, 255, int(255 * (1 - a))), width=max(1, round(7 * k)))
        im = lay(im, L)
    out = 1 - soft((t - 12.85) / 0.2); a = soft((t - 7.8) / 0.2) * out; im = text(im, 0.045, 0.832, "The rope pulses.", 72, a); a = soft((t - 9.1) / 0.2) * out; w = "Every pulse slows it down."; im = text(im, 0.045, 0.912, w, 72, a); im = planned(im, 0.045 + width("The rope pulses.", 72) + 0.022, 0.827, soft((t - 7.8) / 0.2) * out)
    a = soft((t - 13.1) / 0.2); return planned(text(im, 0.045, 0.912, "So it lands short, in the soft spot.", 72, a), 0.045 + width("So it lands short, in the soft spot.", 72) + 0.022, 0.907, a)


def brake(u): return 1 - (1 - min(max(u, 0), 1)) ** 2
def ea4b_flight(t, im, marks): t += 1e-6; return feels(t, im, marks) if t < CUT1 else sees(t, im, marks) if t < CUT2 else haze(t, pulls(t, im, marks), marks)
def got_up(im, a):
    """goes on over the cut into ea6, so that there is time to read it"""
    return text(text(im, 0.5, 0.835, "It got up again in 1,409 of 1,410 simulated landings.", 58, a, "ms"), 0.5, 0.890, "on flat ground", 38, a, "ms", bold=False)


def ea5b_flip(t, im, marks): return got_up(text(im, 0.5, 0.165, "What if it falls on its back?", 76, 1 - soft((t - 2.4) / 0.2), "ms"), soft((t - 6.45) / 0.2))
