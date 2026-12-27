"""What is written on the build (bu1c_dart, bu2c_launcher, bu3c_drop): labels with a thin line to their part, and a very small star of light at every click.
EVERY part has a label: what it is and, under it, what it is made of or exactly which one our prototype uses. The list with the times is in build_labels.py, which also finds a free place for each and writes build_labels.json.
python over_build.py test     stops if a label lies on another label or outside the picture, or if its line leaves the picture"""
import os, sys, json, glob, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
import timeline as TL, beat
B2 = TL.SEC["bu1c_dart"]; B3 = B2 + TL.SEC["bu2c_launcher"]; T0 = dict(bu1c_dart=0.0, bu2c_launcher=B2, bu3c_drop=B3); SHOTS = list(T0); FD = "/usr/share/fonts/truetype/liberation/LiberationSans-"; _f = {}
def font(px, bold=True):
    k = (round(px * 4) / 4, bold); _f.setdefault(k, ImageFont.truetype(FD + ("Bold" if bold else "Regular") + ".ttf", k[0])); return _f[k]
soft = lambda u: (lambda u: u * u * (3 - 2 * u))(min(max(u, 0.0), 1.0))
HERE = os.path.dirname(os.path.abspath(__file__)); L = json.load(open(os.path.join(HERE, "build_labels.json")))      # every part: words, from, to (seconds on the clock of the build), place, and where its lines go in every picture (build_labels.py)
HEAD, LINE = 44 / 1080, 34 / 1080


def box(k, W, H):
    """the writing of a label with its edge, pixels"""
    q = L[k]; f, g = font(HEAD * H), font(LINE * H, False); w = max(f.getlength(q["h"]), g.getlength(q["s"]) if q["s"] else 0); e = 6 * H / 1080; return q["x"] * W - e, q["y"] * H - 0.82 * HEAD * H, q["x"] * W + w + e, q["y"] * H + (0.012 + (1.30 * LINE if q["s"] else 0)) * H


def label(d, k, t, ends, W, H):
    """writing, bar under the name and a thin line with a dot to each piece, into the drawing d"""
    q = L[k]; z = H / 1080; go = soft((t - q["a"]) / 0.30); f, g = font(HEAD * H), font(LINE * H, False); X, Y = q["x"] * W, q["y"] * H; b = box(k, W, H); w = b[2] - b[0] - 12 * z; hy = Y + 0.010 * H
    for (x, y), a, ring in zip(ends, q["late"], q["ring"]):
        gn = soft((t - a) / 0.30)
        if gn <= 0: continue
        px, py = x * W, y * H
        if X < px < X + w: sx, sy = px, b[1] - 3 * z if py < Y else b[3] + 3 * z if q["s"] else hy      # straight up or down
        else: sx, sy = X + w if px > X else X, hy
        l_ = max(math.dist((sx, sy), (px, py)), 1); gl = gn * (max(0, 1 - 15 * z / l_) if ring else 1); ex, ey = sx + (px - sx) * gl, sy + (py - sy) * gl
        for c, wd in (((0, 0, 0, 120), 5.5), ((255, 255, 255, 255), 2.3)): d.line([(sx, sy), (ex, ey)], fill=c, width=max(1, round(wd * z)))
        if gn > 0.95 and not ring: r = 6 * z; d.ellipse((ex - r, ey - r, ex + r, ey + r), fill=(255, 255, 255, 255), outline=(0, 0, 0, 150), width=max(1, round(1.5 * z)))
        elif gn > 0.95:                                                          # a ring: the part sits inside, behind what one sees
            for c, wd in (((0, 0, 0, 130), 5.5), ((255, 255, 255, 255), 2.6)): r = 13 * z + wd * z / 2; d.ellipse((px - r, py - r, px + r, py + r), outline=c, width=max(1, round(wd * z)))
    d.line([(X, hy), (X + w * go, hy)], fill=(255, 255, 255, 255), width=max(1, round(2.3 * z))); st = max(1, round(2 * z)); d.text((X, Y), q["h"], font=f, fill="white", anchor="ls", stroke_width=st, stroke_fill=(10, 10, 12, 255))
    if q["s"]: d.text((X, Y + 1.24 * LINE * H), q["s"], font=g, fill=(236, 238, 242, 255), anchor="ls", stroke_width=st, stroke_fill=(10, 10, 12, 255))


def labels(im, s, i, t):
    W, H = im.size; key = f"{s}|{i}"; full, rest = [], []
    for k, q in L.items():
        if key not in q["way"]: continue
        u = soft((t - q["a"]) / 0.22) * (1 - soft((t - q["b"]) / 0.25)); (full if u > 0.996 else rest if u > 0.004 else []).append((k, u))
    for group, u in ([(full, 1.0)] if full else []) + [([r], r[1]) for r in rest]:
        lay = Image.new("RGBA", (2 * W, 2 * H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)                 # drawn twice as large, then made smaller: smooth lines
        for k, _ in group: label(d, k, t, L[k]["way"][key], 2 * W, 2 * H)
        lay = lay.resize((W, H), Image.BOX); u < 1 and lay.putalpha(lay.getchannel("A").point(lambda v: int(v * u))); im = Image.alpha_composite(im.convert("RGBA"), lay).convert("RGB")
    return im


def glint(im, x, y, s):
    """a very small star of light, added to the picture"""
    W, H = im.size; k = 3; r = int(H * 0.034 * (0.45 + 0.55 * s)); S = Image.new("L", (2 * r * k // 3 + 1,) * 2, 0); c = S.size[0] / 2; d = ImageDraw.Draw(S)
    for a in (0, 90): n = math.radians(a + 12); u, v = math.cos(n), math.sin(n); q = c * 0.028; d.polygon([(c + u * c, c + v * c), (c - v * q, c + u * q), (c - u * c, c - v * c), (c + v * q, c - u * q)], fill=int(255 * min(1, s * 1.1)))
    S = ImageChops.add(S.filter(ImageFilter.GaussianBlur(H / 1080 * 1.2)), S.filter(ImageFilter.GaussianBlur(H / 1080 * 7)).point(lambda v: min(255, int(v * 1.6)))); A = Image.new("RGB", im.size); A.paste(Image.merge("RGB", (S, S.point(lambda v: int(v * 0.97)), S.point(lambda v: int(v * 0.90)))), (int(x * W - c), int(y * H - c))); return ImageChops.screen(im, A)


def draw(s, t, im, m):
    i = round(t * 24); t += T0[s]
    if "glint" in m and m["glint"][2] > 0:
        import film_base as B
        if not hasattr(draw, "q"): draw.q = B.plan_dart() + B.more_clicks() + B.plan_launcher(B.ids(), B.page())
        g = max([B.shine(t, p) for p in draw.q] or [0]) * 0.8
        if g > 0.02: im = glint(im, m["glint"][0], m["glint"][1], g)
    return labels(im, s, i, t)


def bu1c_dart(t, im, m): return draw("bu1c_dart", t, im, m)
def bu2c_launcher(t, im, m): return draw("bu2c_launcher", t, im, m)
def bu3c_drop(t, im, m): return draw("bu3c_drop", t, im, m)


def test():
    W, H = 1920, 1080; bad = {}; most = 0; pics = sorted({p for q in L.values() for p in q["way"]}, key=lambda p: (p.split("|")[0], int(p.split("|")[1]))); hit = lambda a, b: a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]; B_ = {k: box(k, W, H) for k in L}
    for p in pics:
        s, i = p.split("|"); t = T0[s] + int(i) / 24; on = [k for k, q in L.items() if p in q["way"] and q["a"] < t < q["b"] + 0.25]; most = max(most, sum(L[k]["a"] <= t <= L[k]["b"] for k in on))
        for k in on:
            b = B_[k]; say = lambda *w: bad.setdefault((s, k, *w), []).append(int(i))
            if b[0] < 40 or b[1] < 30 or b[2] > W - 40 or b[3] > H - 30: say("outside")
            for (x, y), a in zip(L[k]["way"][p], L[k]["late"]):
                if t > a and not (0.005 < x < 0.995 and 0.005 < y < 0.995): say("its part is outside the picture")
            for o in on:
                if o > k and hit(b, B_[o]): say("on label " + o)
    print(len(pics), "pictures looked at,", len(L), "labels, at most", most, "at once;", len(bad), "faults"); [print("  ", *b, q[:3], "to", q[-1], len(q)) for b, q in list(bad.items())[:60]]; return not bad


if __name__ == "__main__": sys.exit(0 if test() else 1)
