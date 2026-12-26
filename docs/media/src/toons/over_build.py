"""What is written on bu1, bu2, bu3: labels with a thin line to their part, a glint of light at every click, the title.
python over_build.py test     reads the places that film.py has stored beside its pictures (test, small, full) and stops if a label lies on another label, on its part, on the whole dart or machine, or outside the picture"""
import os, sys, json, glob, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
import timeline as TL
B2 = TL.SEC["bu1b_dart"]; B3 = B2 + TL.SEC["bu2b_launcher"]; T0 = dict(bu1b_dart=0.0); SHOTS = list(T0); FD = "/usr/share/fonts/truetype/liberation/LiberationSans-"; _f = {}
def font(px, bold=True):
    k = (round(px * 4) / 4, bold); _f.setdefault(k, ImageFont.truetype(FD + ("Bold" if bold else "Regular") + ".ttf", k[0])); return _f[k]
soft = lambda u: (lambda u: u * u * (3 - 2 * u))(min(max(u, 0.0), 1.0))
# name: (from, to, head, line, x, y of the left end of the head's base line as parts of the picture); seconds on the clock of the whole take
def _times():
    """from .. to of the labels of bu1b stand in film_build.py (LABELS); here only words and places"""
    import film_build as B
    return {k: (v[1], v[2]) for k, v in B.LABELS.items()}
W_ = dict(frame=("Frame", "takes all the force", 0.66, 0.115), charge=("Charge socket", "for charging", 0.055, 0.115), cap=("Capacitor", "covers short power dips", 0.055, 0.865),
          cells=("Two batteries", "run the whole dart", 0.055, 0.865), guard=("Protection board", "looks after them", 0.60, 0.865), conv=("Voltage converter", "5 volts for the brain", 0.66, 0.115),
          brain=("Brain and radio", "talks to the rover by WiFi", 0.055, 0.115), up=("Orientation sensor", "feels which way is up", 0.055, 0.865), ant=("Video antenna", "", 0.72, 0.18), amps=("Current sensor", "feels a stuck drill", 0.60, 0.865),
          vtx=("Video transmitter", "sends the picture live", 0.055, 0.115), camera=("Camera", "looks out of the nose", 0.66, 0.865),
          drv=("Motor drivers", "switch the motors", 0.735, 0.115), legm=("Leg motor", "flips it over", 0.78, 0.18), armm=("Arm motor", "swings the drills down", 0.62, 0.865), drm=("Two drill motors", "turn the drills", 0.055, 0.865),
          drills=("Two drills", "dig it in", 0.36, 0.865), leg=("Leg", "flips it the right way up", 0.055, 0.115), nose=("Soft nose", "takes the landing", 0.70, 0.865), plug=("Power plug", "plug in to switch on", 0.055, 0.865),
          clamps=("Soft clamps", "hold the batteries", 0.325, 0.865), wifi=("WiFi antenna", "", 0.045, 0.485))
_t = _times(); MORE = {3.5: 0.12, 7.0: 0.10, 11.15: 0.35, 14.5: 0.30, 20.4: 0.35}                  # the words stay a little longer than the marks say
OWN = dict(wifi=(8.9, 11.15), clamps=(5.05, 6.95), drv=(15.1, 16.9), drm=(18.0, 20.05))                                  # times that differ from film_build.LABELS: the drivers while they lie free, the drill motors until the drills come
AT2 = dict(drv2=15.45)                                                                       # the second line comes a little later: its part is still on its way
L = {k: (*(OWN[k] if k in OWN else (_t[k][0], _t[k][1] + MORE.get(round(_t[k][1], 2), 0))), *v) for k, v in W_.items()}
WAY = dict(drm2=((0.115, 0.80), (0.115, 0.135), (0.47, 0.135)))                                               # corners of a line that goes round the dart and not across it
RING = ("plug",)                                                                             # small part: a bright ring round it
_places = None
def places(t, m):
    """the places film.py has stored, and on top of them those of over_build_places.json (python places_build.py SRC OUT makes it: parts that got their label after the pictures were made)"""
    global _places
    if _places is None: _places = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "over_build_places.json")))
    return {**{k: v for k, v in m.items() if k.split(".")[0] not in ("drv", "drv2", "drm", "drm2", "plug")}, **_places.get(str(int(round(t * 24))), {})}
HEAD, LINE = 58 / 1080, 46 / 1080


def box(k, W, H):
    """the writing of a label with its edge, pixels"""
    _, _, h, s, x, y = L[k]; f, g = font(HEAD * H), font(LINE * H, False); w = max(f.getlength(h), g.getlength(s) if s else 0); return x * W - 6 * H / 1080, y * H - 0.80 * HEAD * H, x * W + w + 6 * H / 1080, y * H + (0.012 + (1.30 * LINE if s else 0)) * H


def label(im, k, t, m):
    W, H = im.size; a, b, h, s, x, y = L[k]; u = soft((t - a) / 0.22) * (1 - soft((t - b) / 0.25)); go = soft((t - a) / 0.30)
    if u <= 0.004: return im
    size = im.size; W, H = 2 * W, 2 * H                                         # drawn twice as large, then made smaller: smooth lines
    z = H / 1080; lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); f, g = font(HEAD * H), font(LINE * H, False); X, Y = x * W, y * H; w = max(f.getlength(h), g.getlength(s) if s else 0); q = box(k, W, H); hy = Y + 0.012 * H; ends = [n for n in (k, k + "2") if n in m]
    for n in ends:
        gn = soft((t - AT2.get(n, a)) / 0.30)
        if n in WAY:                                                            # in straight pieces along its corners, drawn on bit by bit
            P = [(WAY[n][0][0] * W, q[1] - 4 * z), *[(c[0] * W, c[1] * H) for c in WAY[n][1:]], (m[n][0] * W, m[n][1] * H)]; S_ = [math.dist(u_, v_) for u_, v_ in zip(P, P[1:])]; rest = gn * sum(S_); Q = [P[0]]
            for u_, v_, l_ in zip(P, P[1:], S_):
                if rest <= 0: break
                f_ = min(1, rest / l_); Q.append((u_[0] + (v_[0] - u_[0]) * f_, u_[1] + (v_[1] - u_[1]) * f_)); rest -= l_
            for c_, w_ in (((0, 0, 0, 120), 6), ((255, 255, 255, 255), 2.6)): d.line(Q, fill=c_, width=max(1, round(w_ * z)), joint="curve")
            if gn > 0.95: ex, ey = Q[-1]; r = 6.5 * z; d.ellipse((ex - r, ey - r, ex + r, ey + r), fill=(255, 255, 255, 255), outline=(0, 0, 0, 150), width=max(1, round(1.5 * z)))
            continue
        if gn <= 0: continue
        px, py = m[n][0] * W, m[n][1] * H; over = py < Y; sx = X + w if px > X + w else X if px < X else px; sy = hy if s else hy
        if not over and s: sy = q[3] + 4 * z                                    # the line leaves under the second line, so that it does not cross it
        ex, ey = sx + (px - sx) * gn, sy + (py - sy) * gn
        if over and X < px < X + w: sy = q[1] - 4 * z; ey = sy + (py - sy) * gn
        if over and s and not X < px < X + w: pass
        if n in RING: l_ = max(math.dist((sx, sy), (px, py)), 1); f_ = max(0, min(gn, 1 - 24 * z / l_)); ex, ey = sx + (px - sx) * f_, sy + (py - sy) * f_      # up to the ring, not into it
        d.line([(sx, sy), (ex, ey)], fill=(0, 0, 0, 120), width=max(1, round(6 * z))); d.line([(sx, sy), (ex, ey)], fill=(255, 255, 255, 255), width=max(1, round(2.6 * z)))
        if n in RING and gn > 0.5:
            r = (22 + 26 * (1 - gn) * 2) * z;
            for c_, w_ in (((0, 0, 0, 130), 7), ((255, 255, 255, 255), 3.4)): d.ellipse((px - r - w_ * z / 2, py - r - w_ * z / 2, px + r + w_ * z / 2, py + r + w_ * z / 2), outline=c_, width=max(1, round(w_ * z)))
        elif gn > 0.95: r = 6.5 * z; d.ellipse((ex - r, ey - r, ex + r, ey + r), fill=(255, 255, 255, 255), outline=(0, 0, 0, 150), width=max(1, round(1.5 * z)))
    if ends: d.line([(X, hy), (X + w * go, hy)], fill=(255, 255, 255, 255), width=max(1, round(2.6 * z)))
    st = max(1, round(2 * z)); d.text((X, Y), h, font=f, fill="white", anchor="ls", stroke_width=st, stroke_fill=(10, 10, 12, 255))
    if s: d.text((X, Y + 1.22 * LINE * H), s, font=g, fill=(236, 238, 242, 255), anchor="ls", stroke_width=st, stroke_fill=(10, 10, 12, 255))
    lay = lay.resize(size, Image.LANCZOS); lay.putalpha(lay.getchannel("A").point(lambda v: int(v * u))); return Image.alpha_composite(im.convert("RGBA"), lay).convert("RGB")


def glint(im, x, y, s):
    """a small star of light, added to the picture"""
    W, H = im.size; k = 3; r = int(H * 0.085 * (0.45 + 0.55 * s)); S = Image.new("L", (2 * r * k // 3 + 1,) * 2, 0); c = S.size[0] / 2; d = ImageDraw.Draw(S)
    for a in (0, 90): n = math.radians(a + 12); u, v = math.cos(n), math.sin(n); q = c * 0.028; d.polygon([(c + u * c, c + v * c), (c - v * q, c + u * q), (c - u * c, c - v * c), (c + v * q, c - u * q)], fill=int(255 * min(1, s * 1.1)))
    S = ImageChops.add(S.filter(ImageFilter.GaussianBlur(H / 1080 * 1.2)), S.filter(ImageFilter.GaussianBlur(H / 1080 * 7)).point(lambda v: min(255, int(v * 1.6)))); A = Image.new("RGB", im.size); A.paste(Image.merge("RGB", (S, S.point(lambda v: int(v * 0.97)), S.point(lambda v: int(v * 0.90)))), (int(x * W - c), int(y * H - c))); return ImageChops.screen(im, A)


def title(im, t):
    a = t - B3 - 2.5
    if a <= 0: return im
    W, H = im.size; z = H / 1080; lay = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay); f = font(150 * z); T = "GRAPPSTAR"; gap = (30 + 16 * (1 - (1 - min(a / 1.6, 1)) ** 3)) * z; w = [f.getlength(c) for c in T]; x = (W - sum(w) - gap * (len(T) - 1)) / 2; y = 0.215 * H
    for j, c in enumerate(T): u = soft((a - 0.05 * j) / 0.45); d.text((x, y), c, font=f, fill=(255, 255, 255, int(255 * u)), anchor="ls"); x += w[j] + gap
    u = soft((a - 1.0) / 0.5); d.text((W / 2, y + 74 * z), "an anchor that throws itself", font=font(50 * z, False), fill=(255, 255, 255, int(240 * u)), anchor="ms"); return Image.alpha_composite(im.convert("RGBA"), lay).convert("RGB")


def tag(im, word, a):
    """what is being built, small in the bottom right corner, on the line of the small note"""
    if a <= 0.004: return im
    W, H = im.size; z = H / 1080; lay = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(lay).text((W - 0.035 * H, 0.979 * H), word, font=font(44 * z), fill=(255, 255, 255, int(255 * a)), anchor="rs", stroke_width=max(1, round(2 * z)), stroke_fill=(10, 10, 12, int(255 * a))); return Image.alpha_composite(im.convert("RGBA"), lay).convert("RGB")


def sentence(im, t, a, b, text):
    """a big and a smaller line in the middle under the picture, clear of the small note at the bottom left"""
    u = soft((t - a) / 0.3) * (1 - soft((t - b) / 0.3))
    if u <= 0.004: return im
    W, H = im.size; z = H / 1080; lay = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(lay).text((W / 2, 0.862 * H), text[0], font=font(66 * z), fill=(255, 255, 255, int(255 * u)), anchor="ms", stroke_width=max(1, round(2 * z)), stroke_fill=(10, 10, 12, int(255 * u))); ImageDraw.Draw(lay).text((W / 2, 0.922 * H), text[1], font=font(52 * z, False), fill=(255, 255, 255, int(255 * u)), anchor="ms", stroke_width=max(1, round(2 * z)), stroke_fill=(10, 10, 12, int(255 * u))); return Image.alpha_composite(im.convert("RGBA"), lay).convert("RGB")


def draw(t, im, m):
    m = places(t, m)
    if "glint" in m:
        import film_build as B
        if not hasattr(draw, "q"): draw.q = [(p.click, p) for p in B.plan_dart() + B.more_clicks()] + [(p.click, p) for p in B.CLICKS_L]
        s = max([B.shine(t, p) for _, p in draw.q] or [0])
        if s > 0.02 and m["glint"][2] > 0: im = glint(im, m["glint"][0], m["glint"][1], s)
    for k in L: im = label(im, k, t, m)
    if t < 1.5: import over_moon; im = over_moon.words(im, [("So we designed one that throws itself.", 1 - soft((t - 1.15) / 0.2))], 0.875, 0.056)       # goes on over the cut
    g = soft((t - 26.0) / 0.5) * (1 - soft((t - 29.25) / 0.5))                                     # how big the arrow is, as in film_build.dart_looks
    if "arrow0" in m and g > 0.02:                                                                # the arrow shines a little
        W, H = im.size; S = Image.new("L", im.size, 0); a, b = [(m[k][0] * W, m[k][1] * H) for k in ("arrow0", "arrow1")]; b = (a[0] + (b[0] - a[0]) * g, a[1] + (b[1] - a[1]) * g); ImageDraw.Draw(S).line([a, b], fill=255, width=max(2, round(16 * H / 1080))); S = S.filter(ImageFilter.GaussianBlur(H / 1080 * 16)).point(lambda v: min(255, int(v * 1.1 * g))); im = ImageChops.screen(im, Image.merge("RGB", (S.point(lambda v: int(v * 0.10)), S.point(lambda v: int(v * 0.50)), S)))
    im = sentence(im, t, 26.1, 29.6, ("Orientation sensor", "knows which way is up, however it lands"))
    im = tag(im, "THE DART", soft((t - 1.5) / 0.4) * (1 - soft((t - 29.3) / 0.4)))
    return title(im, t)


def bu1b_dart(t, im, m): return draw(t, im, m)


def test():
    base = os.path.join(os.environ.get("GS_FRAMES") or os.path.expanduser("~/gs_render/frames"), "toons"); bad = []; n = 0; most = 0; W, H = 1920, 1080; hit = lambda a, b: a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]
    for s, t0 in T0.items():
        for p in sorted({os.path.basename(q): q for d in ("test", "small", "") for q in glob.glob(os.path.join(base, d, s, "*.json"))}.values()):
            i = int(os.path.basename(p)[:-5]); t = t0 + i / 24; m = places(t, json.load(open(p))); n += 1; on = {k: box(k, W, H) for k in L if L[k][0] < t < L[k][1] + 0.25}; most = max(most, sum(L[k][0] <= t <= L[k][1] for k in on)); part = {k: (m[k + ".l"][0] * W, m[k + ".t"][1] * H, m[k + ".r"][0] * W, m[k + ".b"][1] * H) for k in list(L) + ["drills2", "drv2", "drm2", "clamps2", "dart", "machine"] if k + ".l" in m}
            for k, b in on.items():
                if k not in m: bad.append((s, i, k, "its part is not known"))
                if b[0] < 40 or b[1] < 30 or b[2] > W - 40 or b[3] > H - 30: bad.append((s, i, k, "outside"))
                bad += [(s, i, k, "on label " + o) for o, c in on.items() if o != k and hit(b, c)] + [(s, i, k, "on " + o) for o, c in part.items() if hit(b, c)]
            tb = (290, 90, 1630, 325 if t > B3 + 3.5 else 240)                                # the title, and from 3.5 s on the line under it
            if t > B3 + 2.5 and "machine" in part and hit(tb, part["machine"]): bad.append((s, i, "title", "on machine", [round(v) for v in part["machine"]]))
            if len(on) > 5: bad.append((s, i, list(on), "more than five"))
    print(n, "pictures looked at, at most", most, "labels at once;", len(bad), "faults"); [print("  ", *b) for b in bad[:40]]; return not bad


if __name__ == "__main__": sys.exit(0 if test() else 1)
