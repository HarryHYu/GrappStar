"""Six loops for talks, in the style of loops.py. Computer pictures only, nothing here is tested or filmed.

    python loops_talk.py toolate|double|kitchen|contest|y1986|mars|all [sheet] [spp=24]
"""
import os, sys, math, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import loops as L
from loops import *

K = 2                                                                      # flat drawings are made twice as fine and made small


class Flat:
    """a drawing in flat colours on a 1280 x 720 page; what matters stays inside the middle 720 x 720"""
    def __init__(s, top=(108, 160, 214), bottom=(214, 226, 236)):
        s.im = sky(1280 * K, 720 * K, top, bottom); s.d = ImageDraw.Draw(s.im, "RGBA")
    def p(s, pts): return [(x * K, y * K) for x, y in pts]
    def poly(s, pts, col, edge=(36, 26, 20), w=3): s.d.polygon(s.p(pts), fill=col, outline=edge if w else None, width=int(w * K))
    def box(s, x0, y0, x1, y1, col, r=0, edge=(36, 26, 20), w=3): s.d.rounded_rectangle([x0 * K, y0 * K, x1 * K, y1 * K], radius=r * K, fill=col, outline=edge if w else None, width=int(w * K))
    def dot(s, x, y, r, col, edge=(36, 26, 20), w=3): s.d.ellipse([(x - r) * K, (y - r) * K, (x + r) * K, (y + r) * K], fill=col, outline=edge if w else None, width=int(w * K))
    def line(s, pts, col, w): s.d.line(s.p(pts), fill=col, width=int(w * K), joint="curve")
    def done(s): return s.im.resize((1280, 720), Image.LANCZOS)


def both(flat):
    wide = flat.done(); return wide, wide.crop((280, 0, 1000, 720))


def rot(pts, piv, a):
    c, s = math.cos(a), math.sin(a); return [(piv[0] + (x - piv[0]) * c - (y - piv[1]) * s, piv[1] + (x - piv[0]) * s + (y - piv[1]) * c) for x, y in pts]


class Kitchen:
    """the rope rule on the kitchen table: the same toy car, the thread tied high or low (docs/report/paper/where_it_helps/rope_rule/ROPE_RULE.md)"""
    name, sec, blend = "kitchen", 8.0, 0.6

    def frames(s, times, spp):
        for t in times:
            f = Flat((246, 232, 208), (232, 212, 184)); tips = []
            for lane, (hi, grams) in enumerate(((True, 155), (False, 735))):
                y = 285 if lane == 0 else 596; edge = 815
                f.box(0, y, edge, y + 34, (176, 122, 74)); f.box(0, y + 34, edge - 40, y + 46, (140, 96, 58))
                f.box(668, y - 14, 690, y, (245, 190, 40), r=4)                                    # the pencil the front wheels lean on
                load = min(1.0, max(t - 1.0, 0) / (1.6 if lane == 0 else 4.2)); tip = lin((t - 2.6) / 0.9) if hi else 0.35 * lin((t - 5.3) / 1.0); a = math.radians(62) * tip ** 2
                piv = (668, y - 14)
                def R_(pts): return rot(pts, piv, a)                                       # the car turns over where its front wheel touches the pencil
                hy = y - 205 if hi else y - 52
                if hi: f.poly(R_([(622, y - 210), (636, y - 210), (636, y - 62), (622, y - 62)]), (214, 172, 120))
                f.poly(R_([(455, y - 82), (650, y - 82), (668, y - 66), (668, y - 40), (455, y - 40)]), (214, 70, 58))
                f.poly(R_([(490, y - 82), (515, y - 118), (590, y - 118), (615, y - 82)]), (150, 200, 232))
                for wx in (493, 635):
                    c = R_([(wx, y - 33)])[0]; f.dot(c[0], c[1], 33, (38, 38, 42)); f.dot(c[0], c[1], 12, (190, 195, 205))
                    f.line([(c[0] - 26, c[1] - 14), (c[0] + 26, c[1] + 14)], (255, 214, 90, 255), 8)      # tape: the wheel cannot turn
                h = R_([(629, hy)])[0]; f.dot(h[0], h[1], 8, (255, 122, 26))
                cup = y + 50 + 22 * tip
                f.line([h, (edge, hy), (edge + 14, hy + 8), (edge + 16, cup)], (255, 122, 26, 255), 6); f.dot(edge, hy + 8, 9, (120, 125, 135))
                if hy + 8 < y: f.box(edge - 7, hy + 16, edge + 3, y, (140, 96, 58))
                f.poly([(edge - 8, cup), (edge + 40, cup), (edge + 34, cup + 62), (edge - 2, cup + 62)], (255, 255, 255, 235))
                lv = load * (0.22 if lane == 0 else 1.0) * 56
                if lv > 2: f.poly([(edge - 4, cup + 62 - lv), (edge + 36, cup + 62 - lv), (edge + 34, cup + 60), (edge - 2, cup + 60)], (90, 165, 235, 255), w=0)
                if t > 1.0 and ((lane == 0 and t < 2.6) or (lane == 1 and t < 5.2)): f.line([(edge + 16, cup - 70), (edge + 16, cup + 60 - lv)], (90, 165, 235, 200), 5)
                tips.append(int(round(grams * load / 5) * 5) if load < 1 else grams)
            f.line([(0, 360), (1280, 360)], (60, 40, 28, 255), 5)
            wide, sq = both(f)
            for im, square in ((wide, False), (sq, True)):
                words(im, "Thread high", 0.04, 40 / 720, 44, 1.0, anchor="lm"); words(im, "Thread low", 0.04, 396 / 720, 44, 1.0, anchor="lm")
                words(im, f"{tips[0]} g", 0.04, 98 / 720, 62, ramp(t, 1.0, 1.3), (255, 214, 90), anchor="lm"); words(im, f"{tips[1]} g", 0.04, 454 / 720, 62, ramp(t, 1.0, 1.3), (255, 214, 90), anchor="lm")
                words(im, "tips!", 0.04, 162 / 720, 58, ramp(t, 3.2, 3.5), (255, 112, 80), anchor="lm"); words(im, "tips only now", 0.04, 692 / 720, 52, ramp(t, 5.4, 5.7), (130, 230, 120), anchor="lm")
                words(im, "by our sums", 0.975, 40 / 720, 28, 1.0, anchor="rm")
            yield wide, sq


class Contest:
    """the class contest: three small anchors in salt, water runs into a cup (testkit/classroom: plate 85, screw 40, peg 25 g by our sums)"""
    name, sec, blend = "contest", 8.0, 0.6
    lanes = (("peg", 25), ("screw", 40), ("plate", 85))

    def frames(s, times, spp):
        for t in times:
            f = Flat((246, 232, 208), (226, 206, 178)); grams = []
            poured = 85 * lin((t - 0.1) / 4.6)
            for i, (name, holds) in enumerate(s.lanes):
                y = 84 + i * 200; g = min(poured, holds); grams.append(g); gone = lin((t - 0.1 - 4.6 * holds / 85) / 0.35); slip = 70 * soft(gone)
                f.box(432, y + 52, 855, y + 170, (170, 200, 215, 90), r=8)
                f.box(438, y + 76, 849, y + 164, (238, 238, 232), r=4, w=0)
                ax = 540 + slip; top = y + 46
                f.box(ax - 9, top, ax + 9, y + 140, (60, 140, 220)); f.dot(ax, top, 15, (60, 140, 220))
                if name == "plate": f.box(ax - 30, y + 90, ax + 32, y + 160, (40, 110, 200), r=5, w=4)
                elif name == "screw":
                    for k in range(3): f.poly([(ax - 34 + 4 * k, y + 88 + k * 23), (ax + 34 - 4 * k, y + 104 + k * 23), (ax + 28 - 4 * k, y + 115 + k * 23), (ax - 28 + 4 * k, y + 99 + k * 23)], (40, 110, 200), w=3)
                else: f.poly([(ax - 14, y + 118), (ax + 14, y + 118), (ax, y + 162)], (40, 110, 200))
                f.line([(615, y + 76), (615, y + 40)], (196, 150, 100, 255), 6)                          # the toothpick: stop here
                cup = y + 92 + (slip if gone else 0); edge = 862
                f.line([(ax, y + 58), (edge, y + 52), (edge + 18, y + 60), (edge + 20, cup)], (255, 122, 26, 255), 9)
                f.poly([(edge - 6, cup), (edge + 48, cup), (edge + 41, cup + 66), (edge + 1, cup + 66)], (255, 255, 255, 235))
                lv = 58 * g / 85
                if lv > 2: f.poly([(edge - 2, cup + 66 - lv), (edge + 44, cup + 66 - lv), (edge + 41, cup + 64), (edge + 1, cup + 64)], (90, 165, 235, 255), w=0)
                if t > 0.1 and gone == 0: f.line([(edge + 34, y + 20), (edge + 34, cup + 62 - lv)], (90, 165, 235, 255), 11)
                if name == "plate" and t > 5.8: f.box(425, y + 30, 940, y + 182, None, r=14, edge=(255, 170, 30), w=7)
            wide, sq = both(f)
            for im, square in ((wide, False), (sq, True)):
                words(im, "Which holds most?", 0.5, 38 / 720, 66, 1.0 - ramp(t, 5.6, 5.9)); words(im, "The plate!", 0.5, 38 / 720, 72, ramp(t, 5.9, 6.2), (255, 214, 90))
                for i, (name, holds) in enumerate(s.lanes):
                    y = 84 + i * 200; x = 0.03 if square else 0.235
                    words(im, f"{int(round(grams[i]))} g", x, (y + 108) / 720, 70 if square else 80, 1.0, (255, 214, 90), anchor="lm")
                words(im, "by our sums", 0.975, 700 / 720, 28, 1.0, anchor="rm")
            yield wide, sq


class Y1986:
    """drawn after the words about the German patent DE 36 17 566 (docs/README_long.md): a vehicle that cannot climb a river bank throws an anchor on a rope,
    legs stand it up, a screw is driven in by a powder charge, the winch pulls the vehicle up"""
    name, sec, blend = "y1986", 8.0, 0.6
    BANK = [(0, 560), (620, 560), (790, 360), (1280, 360)]                  # river bed, the bank, the top

    def frames(s, times, spp):
        for t in times:
            f = Flat((120, 172, 220), (222, 232, 238))
            f.poly(s.BANK + [(1280, 720), (0, 720)], (140, 104, 70)); f.line([(790, 360), (1280, 360)], (112, 150, 70, 255), 16)
            u = soft((t - 3.9) / 2.8)                                        # the way up
            if u < 0.4: a = u / 0.4; x, y, th = 455 + 165 * a, 560, 0.0
            else: a = (u - 0.4) / 0.6; x, y = 620 + 100 * a, 560 - 118 * a; th = -math.radians(49) * min(1.0, a * 2.2)
            piv = (x, y)
            def V(pts): return rot([(x + px, y + py) for px, py in pts], piv, th)
            f.poly(V([(-135, -105), (55, -105), (90, -70), (90, -40), (-135, -40)]), (96, 112, 66))
            f.poly(V([(-60, -138), (10, -138), (24, -105), (-72, -105)]), (112, 130, 78))
            for wx in (-95, -20, 55):
                c = V([(wx, -32)])[0]; f.dot(c[0], c[1], 32, (36, 36, 40)); f.dot(c[0], c[1], 11, (170, 175, 185))
            winch = V([(72, -112)])[0]; f.dot(winch[0], winch[1], 15, (200, 204, 212))
            fly = lin((t - 0.9) / 1.0); tx, ty = 935, 360
            ax = winch[0] + (tx - winch[0]) * fly if fly < 1 else tx; ay = (winch[1] + (ty - 14 - winch[1]) * fly - 210 * 4 * fly * (1 - fly)) if fly < 1 else ty - 14
            stand = soft((t - 2.0) / 0.6); shot = lin((t - 2.9) / 0.15); ang = math.radians(-90) * (1 - stand); base = (ax, ay)
            if t > 0.9:
                body = rot([(ax - 15, ay - 62), (ax + 15, ay - 62), (ax + 15, ay + 2), (ax - 15, ay + 2)], base, ang)
                for sd in (-1, 1): f.line([(ax, ay - 44), (ax + sd * (16 + 44 * stand), ay + 12 * stand)], (60, 64, 72, 255), 9)     # the legs open and stand it up
                f.poly(body, (150, 156, 168))
                if shot > 0:
                    deep = 74 * shot; f.line([(ax, ay), (ax, ay + deep)], (70, 72, 80, 255), 11)
                    for k in range(4):
                        yy = ay + 16 + k * 17
                        if yy < ay + deep: f.line([(ax - 17, yy - 6), (ax + 17, yy + 6)], (70, 72, 80, 255), 8)
                eye = rot([(ax, ay - 56)], base, ang)[0]
                sag = 30 * (1 - ramp(t, 3.4, 3.9)); mid = ((winch[0] + eye[0]) / 2, (winch[1] + eye[1]) / 2 + sag - 40 * max(0.0, 1 - ramp(t, 1.9, 2.3)))
                pts = [winch, mid, eye] if t < 3.0 else [winch, eye]
                if t >= 3.0 and winch[0] < 790 and winch[1] + (eye[1] - winch[1]) * (790 - winch[0]) / (eye[0] - winch[0]) > 348: pts = [winch, (790, 350), eye]      # the rope lies over the edge
                f.line(pts, (255, 122, 26, 255), 6)
                puff = lin((t - 2.9) / 0.7)
                if 0 < puff < 1:
                    for k in range(7):
                        a_ = math.pi * (k + 0.5) / 7; rr = 22 + 80 * puff; f.dot(ax + rr * math.cos(a_), ay - 6 - rr * 0.6 * math.sin(a_), 20 * (1 - puff * 0.5), (240, 240, 236, int(235 * (1 - puff))), w=0)
            wv = 8 * math.sin(t * 2 * math.pi / 2.0)
            f.poly([(0, 500)] + [(i * 40, 500 + 5 * math.sin(i * 1.3 + t * math.pi)) for i in range(17)] + [(671, 500), (620, 560), (0, 560)], (70, 140, 200, 120), w=0)
            wide, sq = both(f)
            for im, square in ((wide, False), (sq, True)):
                words(im, "1986", 0.5, 0.10, 92, 1.0 - ramp(t, 5.9, 6.2), (255, 214, 90))
                words(im, "This idea is 40 years old.", 0.5, 0.10, 50 if square else 62, ramp(t, 6.2, 6.5))
                words(im, "We try it small.", 0.5, 0.20, 50 if square else 62, ramp(t, 6.7, 7.0), (130, 230, 120))
                words(im, "drawn after DE 36 17 566", 0.5, 0.955, 28, 1.0)
            yield wide, sq


class TooLate:
    """a rover drives into soft ground; from "half of the way lost" to standstill: 1.1 s (docs/report/paper/alarm_study: 12 events, recordings of others)"""
    name, sec, blend = "toolate", 8.0, 0.6
    W, C = 1.15, (0.0, 0.12)
    T0, V, HALF = 0.5, 0.06, 1.1                                           # the wheels keep turning; the way over ground is lost from T0 on, all of it 2 x 1.1 s later

    def x(s, t):
        a = 0.03; t1 = 0.2
        d = s.V * (min(max(t - t1, 0), s.T0 - t1))
        u = min(max(t - s.T0, 0), 2 * s.HALF); return a + d + s.V * (u - u * u / (4 * s.HALF))

    def dug(s, t): return lin(t / 3.2) ** 0.7

    def ground(s, t, x, face=1.0):
        x = np.asarray(x, float); d = 0.075 * s.dug(t); z = 0.0012 * np.sin(x * 140) * np.sin(x * 57 + 1.0); stop = s.x(9)
        for w in (-0.268, -0.088, 0.092):
            q = x - (stop + w); z = z - d * face * np.exp(-(q / 0.058) ** 2) + 0.55 * d * np.exp(-((q + 0.085) / 0.032) ** 2)
        return z

    def turning(s, t): return max(min(t, 6.0), 0) * 0.45                    # spinning: much faster than it gets along

    def set(s, t):
        dx = s.x(t); h = [float(s.ground(t, dx + w)) for w in (-0.268, -0.088, 0.092)]; zz = sum(h) / 3; th = -math.atan2(h[2] - h[0], 0.36)
        s.rv.root.matrix_basis = Matrix.Translation((dx - 0.088, 0.23, zz)) @ Matrix.Rotation(th, 4, "Y") @ Matrix.Translation((0.088, 0, 0)) @ s.base
        for i, (o, c) in enumerate(s.rv.wheels): o.matrix_basis = Matrix.Translation(Vector(c) / 1000) @ Matrix.Rotation(s.turning(t) / 0.072 + 0.4 * i, 4, "Y")
        s.sand.set(s.ground(t, s.sand.x, 0.34))
        age = t - s.born; on = (age > 0) & (age < 1.0); a = np.maximum(age, 0); x = s.x(9) + s.wh - 0.05 + s.v * np.cos(s.ang) * a; z = s.v * np.sin(s.ang) * a - G_EARTH / 2 * a ** 2
        on &= z > s.ground(t, x, 0.34) - 0.002; P = np.c_[x, s.y, z]; move_verts(s.dust, (s.o[None] * np.where(on, s.size, 0.0)[:, None, None] + P[:, None]).reshape(-1, 3))

    def frames(s, times, spp):
        sc = start(1280, 720, spp, s.W, s.C); s.rv = Q.rover0(0.0); s.base = s.rv.root.matrix_basis.copy()
        s.sand = Slab("sand", -0.9, 0.9, -0.33, grainy("top", "#96713f", "#c9a066"), grainy("cut", "#7c5a33", "#bb9360"), deep=0.62)
        back = sky(1280, 720, (108, 160, 214), (214, 226, 236)); last = raw = None; p = os.path.join(OUT, "toolate_raw.png")
        g = np.random.default_rng(9); n = 900; o = np.array([(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)], float); fc = [(0, 2, 4), (2, 1, 4), (1, 3, 4), (3, 0, 4), (2, 0, 5), (1, 2, 5), (3, 1, 5), (0, 3, 5)]
        s.born = g.uniform(-0.3, 5.6, n); s.ang = np.radians(g.uniform(112, 165, n)); s.v = g.uniform(0.4, 1.0, n); s.y = g.uniform(-0.01, 0.06, n); s.size = g.uniform(0.005, 0.010, n); s.wh = np.array((-0.268, -0.088, 0.092))[g.integers(0, 3, n)]
        s.o = o; s.dust = obj("dust", np.zeros((6 * n, 3)), [[6 * i + q for q in t] for i in range(n) for t in fc], mat("grain", "#8f6a3a", 0.8))
        for t in times:
            tm = min(t, 6.0)
            if tm != last: s.set(tm); raw = back.copy(); raw.alpha_composite(shoot(sc, p)); last = tm
            wide = raw.copy(); sq = wide.crop((280, 0, 1000, 720)); half = s.T0 + s.HALF; clock = min(max(t - half, 0), s.HALF)
            for im, square in ((wide, False), (sq, True)):
                on = ramp(t, half - 0.15, half)
                gone = 1 - ramp(t, 5.0, 5.3)
                words(im, "half the way lost", 0.5, 0.09, 62, on * (1 - ramp(t, half + s.HALF - 0.1, half + s.HALF)), (255, 214, 90))
                words(im, "standstill", 0.5, 0.09, 74, ramp(t, half + s.HALF, half + s.HALF + 0.2) * gone, (255, 112, 80))
                words(im, f"{clock:.1f} s", 0.5, 0.25, 150, on)
                words(im, "Too late?", 0.5, 0.11, 110, 1 - ramp(t, half - 0.4, half - 0.2), (255, 112, 80))
                words(im, "Mostly, yes.", 0.5, 0.09, 74, ramp(t, 5.3, 5.6), (255, 150, 110))
                words(im, "12 events, recordings of others", 0.5, 0.93, 36, ramp(t, 5.3, 5.6))
            yield wide, sq


class Double:
    """an anchor that holds twice as much: the high rope still tips the rover, the low rope gets it out (docs/report/paper/where_it_helps/note: by our sums)"""
    name, sec, blend = "double", 8.0, 0.6

    def frames(s, times, spp):
        r = L.Rope(); sc = start(1280, 720, spp, r.W, r.C); r.build(sc); iron = mat("big", "#ffb020", 0.4, metal=0.5)
        for l in r.lanes:                                                     # the second anchor, beside the first: twice the hold
            a = l["a"]; cylinder("stake2", (a[0] + 0.115, 0, l["z"] - 0.05), (a[0] + 0.08, 0, l["z"] + 0.045), 0.011, iron); cylinder("ring2", (a[0] + 0.08, -0.015, l["z"] + 0.035), (a[0] + 0.08, 0.015, l["z"] + 0.035), 0.018, iron)
            cylinder("tie", (a[0], 0, a[2] + 0.008), (a[0] + 0.08, 0, l["z"] + 0.035), 0.0055, iron)
        back = r.back(1280, 720); last = raw = None; p = os.path.join(OUT, "double_raw.png")
        for t in times:
            tr = max(t - 0.9, 0.0)                                            # one quiet second first
            if r.key(tr) != last: r.set(tr); raw = back.copy(); raw.alpha_composite(shoot(sc, p)); last = r.key(tr)
            wide = raw.copy(); sq = wide.crop((280, 0, 1000, 720))
            for im, square in ((wide, False), (sq, True)):
                x = 0.04 if square else 0.035
                words(im, "Rope high", x, 0.075, 46, 1.0, anchor="lm"); words(im, "Rope low", x, 0.685, 46, 1.0, anchor="lm")
                words(im, "anchor ×2", 0.83 if square else 0.76, 0.075, 44, ramp(t, 0.3, 0.6), (255, 196, 70))
                words(im, "still tips", 0.83 if square else 0.76, 0.26, 56, ramp(t, 4.0, 4.3), (255, 112, 80))
                words(im, "out!", 0.83 if square else 0.76, 0.69, 66, ramp(t, 4.6, 4.9), (130, 230, 120))
                words(im, "by our sums", 0.975, 0.965, 26, 1.0, anchor="rm")
            yield wide, sq


class Mars:
    """the start of a talk: a rover is stuck on Mars, a person far away hears of it minutes later (radio: about 3 to 22 minutes one way)"""
    name, sec, blend = "mars", 8.0, 0.6
    W, C = 1.50, (-0.03, 0.20)

    def plate(s, spp):
        sc = start(1280, 720, spp, s.W, s.C, tilt=9.0); rv = Q.rover0(0.0); base = rv.root.matrix_basis.copy()
        g = Slab("g", -0.9, 0.9, -0.40, grainy("top", "#8a4226", "#c06a42"), grainy("cut", "#6e331d", "#a4552f"), deep=0.62)
        def z(x):
            x = np.asarray(x, float); out = 0.0012 * np.sin(x * 140) * np.sin(x * 57)
            for w in (-0.268, -0.088, 0.092): q = x - (0.14 + w); out = out - 0.02 * np.exp(-(q / 0.058) ** 2) + 0.032 * np.exp(-((q + 0.085) / 0.032) ** 2)
            return out
        g.set(z(g.x)); rv.root.matrix_basis = Matrix.Translation((0.14, 0.23, -0.040)) @ Matrix.Rotation(math.radians(4), 4, "Y") @ base
        im = sky(1280, 720, (170, 116, 82), (228, 190, 150)); im.alpha_composite(shoot(sc, os.path.join(OUT, "mars_raw.png"))); return im

    def frames(s, times, spp):
        plate = s.plate(spp)
        for t in times:
            u = lin((t - 1.2) / 5.0); mins = int(round(22 * u))
            f = Flat(); f.im = plate.resize((1280 * K, 720 * K), Image.LANCZOS).convert("RGBA"); f.d = ImageDraw.Draw(f.im, "RGBA")
            ex, ey = 840, 205; f.dot(ex, ey, 34, (80, 150, 230)); f.poly([(ex - 18, ey - 16), (ex + 2, ey - 22), (ex + 8, ey - 2), (ex - 6, ey + 14), (ex - 20, ey + 4)], (100, 180, 100), w=0)
            f.box(880, 165, 996, 279, (30, 34, 48, 225), r=14)                      # the person, far away
            f.dot(920, 203, 15, (240, 200, 160), w=2); f.box(902, 221, 938, 255, (90, 120, 190), r=10, w=2); f.box(945, 221, 985, 247, (190, 230, 255), r=4, w=2); f.line([(902, 259), (988, 259)], (190, 150, 110, 255), 7)
            sx, sy = 545, 395                                                       # the news on its way
            for k in range(26):
                a = k / 25; x, y = sx + (ex - 40 - sx) * a, sy + (ey + 25 - sy) * a - 60 * math.sin(math.pi * a); on = a <= u
                f.dot(x, y, 5 if on else 3, (255, 214, 90) if on else (255, 255, 255, 110), w=0)
            if 0 < u < 1:
                x, y = sx + (ex - 40 - sx) * u, sy + (ey + 25 - sy) * u - 60 * math.sin(math.pi * u)
                for r_ in (14, 24): f.dot(x, y, r_, None, edge=(255, 214, 90), w=4)
            cx, cy = 395, 175; f.dot(cx, cy, 66, (245, 245, 240), w=6)                # the clock
            f.d.pieslice([(cx - 58) * K, (cy - 58) * K, (cx + 58) * K, (cy + 58) * K], -90, -90 + 360 * mins / 60, fill=(255, 160, 60, 210))
            a = math.radians(-90 + 360 * 22 * u / 60); f.line([(cx, cy), (cx + 52 * math.cos(a), cy + 52 * math.sin(a))], (40, 30, 24, 255), 8); f.dot(cx, cy, 8, (40, 30, 24), w=0)
            wide, sq = both(f)
            for im, square in ((wide, False), (sq, True)):
                words(im, "Stuck on Mars.", 0.5, 46 / 720, 56, ramp(t, 0.4, 0.8), anchor="mm")
                words(im, f"{mins} min", 0.5 if not square else 115 / 720, 285 / 720, 72, ramp(t, 1.2, 1.5), (255, 214, 90)) if square else words(im, f"{mins} min", 395 / 1280, 285 / 720, 72, ramp(t, 1.2, 1.5), (255, 214, 90))
                words(im, "radio: 3 to 22 minutes", 0.5, 0.93, 40, ramp(t, 6.2, 6.5))
            yield wide, sq


LOOPS = dict(toolate=TooLate, double=Double, kitchen=Kitchen, contest=Contest, y1986=Y1986, mars=Mars)


def encode(folder, path, fps=L.FPS):
    for crf in (23, 26, 29, 32, 35):
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-framerate", str(fps), "-i", os.path.join(folder, "%04d.png"), "-c:v", "libx264", "-preset", "slow", "-crf", str(crf), "-pix_fmt", "yuv420p", "-movflags", "+faststart", "-an", path], check=True)
        if os.path.getsize(path) < 7.8e5: break
    print(path, os.path.getsize(path) // 1024, "kB, crf", crf, flush=True)


def sheet(name, spp):
    s = LOOPS[name](); times = [0.6, 1.8, 2.9, 4.0, 5.4, s.sec - s.blend - 0.1]; im = Image.new("RGB", (2160, 1080))
    for i, (a, b) in enumerate(s.frames(times, spp)):
        im.paste(a.convert("RGB").resize((640, 360), Image.LANCZOS), ((i % 3) * 640, (i // 3) * 360)); im.paste(b.convert("RGB").resize((360, 360), Image.LANCZOS), (i * 360, 720))
    im.save(os.path.join(OUT, f"sheet_{name}.png")); print(os.path.join(OUT, f"sheet_{name}.png"))


L.HERE = HERE; L.LOOPS.update(LOOPS); L.encode = encode
L.pictures = lambda name, times, W, H, spp: LOOPS[name]().frames(times, spp)

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True); names = list(LOOPS) if sys.argv[1] == "all" else sys.argv[1].split(","); spp = next((int(a[4:]) for a in sys.argv if a.startswith("spp=")), 0)
    for name in names:
        if "sheet" in sys.argv: sheet(name, spp or 8)
        else: L.film(name, spp or 14)
