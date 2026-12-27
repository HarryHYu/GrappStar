"""What is written on the build (bu1c_dart, bu2c_launcher, bu3c_drop): labels with a thin line to their part, and a very small star of light at every click.
A label says what the part is and, under it, exactly which one our prototype uses (docs/build/SYSTEM_ELECTRICAL.md, ELECTRONICS_BUILD.md). It comes with the click of its part and stays until its bar is over: when, stands in film_build.LABELS and film_base.LABELS.
python over_build.py test     reads the places that film.py has stored beside its pictures (test, small, full) and stops if a label lies on another label, on its part, or outside the picture"""
import os, sys, json, glob, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
import timeline as TL, beat
B2 = TL.SEC["bu1c_dart"]; B3 = B2 + TL.SEC["bu2c_launcher"]; T0 = dict(bu1c_dart=0.0, bu2c_launcher=B2, bu3c_drop=B3); SHOTS = list(T0); FD = "/usr/share/fonts/truetype/liberation/LiberationSans-"; _f = {}
def font(px, bold=True):
    k = (round(px * 4) / 4, bold); _f.setdefault(k, ImageFont.truetype(FD + ("Bold" if bold else "Regular") + ".ttf", k[0])); return _f[k]
soft = lambda u: (lambda u: u * u * (3 - 2 * u))(min(max(u, 0.0), 1.0))
# name: (what it is, which one, x, y of the left end of the upper line as parts of the picture)
TOP, LOW = 0.115, 0.865; A_, M_, Z_ = 0.045, 0.355, 0.675                    # rows and columns
W_ = dict(
    frame=("Frame", "3D printed, PPA-CF", Z_, TOP), cap=("Capacitor", "470 to 1000 \u00b5F", A_, LOW), charge=("Charge socket", "JST-XH", A_, TOP), guard=("Protection board", "OTOTEC 2S 8A", M_, LOW), cells=("Batteries", "2x HIBATT IMR 18350", Z_, LOW),
    camera=("Camera", "Caddx Ant", Z_, TOP), clamps=("Battery clamps", "3D printed, soft TPU", A_, LOW),
    vtx=("Video transmitter", "HGLRC Zeus nano, 5.8 GHz", 0.655, LOW), up=("Orientation sensor", "BNO085", A_, LOW), amps=("Current sensor", "INA219", M_, LOW),
    conv=("Voltage converter", "MP1584, 5 V", Z_, TOP), brain=("Brain and radio", "Seeed XIAO ESP32S3", M_, TOP), ant=("Video antenna", "BetaFPV 5.8 GHz", A_, TOP), drv=("Motor drivers", "2x DRV8833", M_, LOW),
    legm=("Leg motor", "N20 worm gear, 12 V", Z_, TOP), armm=("Arm motor", "N20 worm gear, 12 V", M_, LOW), drm=("Drill motors", "2x N20, 12 V, 100 rpm", A_, LOW),
    drills=("Drills", "3D printed, PPA-CF", A_, TOP), leg=("Leg", "3D printed, PPA-CF", M_, TOP), nose=("Nose", "3D printed, soft TPU", Z_, LOW), plug=("Power plug", "JST-XH", A_, LOW),
    rail=("Rail", "3D printed, PLA", A_, TOP), sled=("Sled", "3D printed, PPA-CF", A_, LOW), springs=("Springs", "3 springs, 14.8 J by our sums", A_, TOP),
    drum=("Rope drum", "9 m of 1 mm Dyneema", A_, LOW), gears=("Gears", "3D printed, PLA and PPA-CF", A_, TOP), motor=("Motor", "12 V car wiper motor", Z_, LOW),
    fuse=("Fuse", "20 A", 0.47, TOP), sensor=("Sensor board", "made by hand", Z_, TOP), control=("Control board", "ESP32-S3 DevKitC-1", Z_, LOW), driver=("Motor driver", "BTS7960", M_, LOW), computer=("Main computer", "NVIDIA Jetson Orin Nano Super", A_, TOP),
    receiver=("Video receiver", "RC832, 5.8 GHz", A_, LOW), watch=("Camera", "Logitech MX Brio, 4K", M_, TOP), battery=("Battery", "Zeee 3S LiPo, 5200 mAh", Z_, TOP))
AT2 = dict(clamps2=beat.at(6))                                                               # the second line comes a little later: its part is still on its way
WAY = {}                                                                                     # corners of a line that has to go round something: name=((x, y), ..)
RING = ("plug", "fuse")                                                                      # small part: a bright ring round it
def _all():
    """name: (from, to, words, place), seconds on the clock of the build"""
    import film_base as B
    miss = {k for k in B.LABELS if not k.endswith("2")} ^ set(W_)
    if miss: raise SystemExit(f"words and labels do not fit together: {sorted(miss)}")
    return {k: (*B.LABELS[k][1:3], *v) for k, v in W_.items()}
L = _all()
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
    """a very small star of light, added to the picture"""
    W, H = im.size; k = 3; r = int(H * 0.034 * (0.45 + 0.55 * s)); S = Image.new("L", (2 * r * k // 3 + 1,) * 2, 0); c = S.size[0] / 2; d = ImageDraw.Draw(S)
    for a in (0, 90): n = math.radians(a + 12); u, v = math.cos(n), math.sin(n); q = c * 0.028; d.polygon([(c + u * c, c + v * c), (c - v * q, c + u * q), (c - u * c, c - v * c), (c + v * q, c - u * q)], fill=int(255 * min(1, s * 1.1)))
    S = ImageChops.add(S.filter(ImageFilter.GaussianBlur(H / 1080 * 1.2)), S.filter(ImageFilter.GaussianBlur(H / 1080 * 7)).point(lambda v: min(255, int(v * 1.6)))); A = Image.new("RGB", im.size); A.paste(Image.merge("RGB", (S, S.point(lambda v: int(v * 0.97)), S.point(lambda v: int(v * 0.90)))), (int(x * W - c), int(y * H - c))); return ImageChops.screen(im, A)


def draw(t, im, m):
    if "glint" in m and m["glint"][2] > 0:
        import film_base as B
        if not hasattr(draw, "q"): draw.q = B.plan_dart() + B.more_clicks() + B.plan_launcher(B.ids(), B.page())
        s = max([B.shine(t, p) for p in draw.q] or [0]) * 0.8
        if s > 0.02: im = glint(im, m["glint"][0], m["glint"][1], s)
    for k in L: im = label(im, k, t, m)
    return im


def bu1c_dart(t, im, m): return draw(t, im, m)
def bu2c_launcher(t, im, m): return draw(t + B2, im, m)
def bu3c_drop(t, im, m): return draw(t + B3, im, m)


def test():
    base = os.path.join(os.environ.get("GS_FRAMES") or os.path.expanduser("~/gs_render/frames"), "toons"); bad = {}; n = 0; most = 0; W, H = 1920, 1080; hit = lambda a, b: a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]
    for s, t0 in T0.items():
        for p in sorted({os.path.basename(q): q for d in ("test", "small", "") for q in glob.glob(os.path.join(base, d, s, "*.json"))}.values()):
            i = int(os.path.basename(p)[:-5]); t = t0 + i / 24; m = json.load(open(p)); n += 1; on = {k: box(k, W, H) for k in L if L[k][0] < t < L[k][1] + 0.25}; most = max(most, sum(L[k][0] <= t <= L[k][1] for k in on)); part = {k: (m[k + ".l"][0] * W, m[k + ".t"][1] * H, m[k + ".r"][0] * W, m[k + ".b"][1] * H) for k in m if k + ".l" in m and k not in ("machine", "dart", "rail", "sled", "frame", "fuse", "sensor")}
            for k, b in on.items():
                say = lambda *w: bad.setdefault((s, k, *w), []).append(i)
                if k not in m: say("its part is not known"); continue
                if b[0] < 40 or b[1] < 30 or b[2] > W - 40 or b[3] > H - 30: say("outside")
                if not (0.01 < m[k][0] < 0.99 and 0.01 < m[k][1] < 0.99): say("its part is outside the picture")
                for o, c in on.items():
                    if o != k and hit(b, c): say("on label " + o)
                for o, c in part.items():
                    if hit(b, c): say("on " + o)
    print(n, "pictures looked at, at most", most, "labels at once;", len(bad), "faults"); [print("  ", *b, q[:12]) for b, q in list(bad.items())[:60]]; return not bad


if __name__ == "__main__": sys.exit(0 if test() else 1)
