"""The small line sketches of the test sheets. Each one is a list of simple shapes in millimetres (x to the right, y up),
drawn once into the PDF (reportlab) and once as an SVG for the Markdown pages. Black lines on white, nothing else."""
import math

W, H = 82.0, 62.0          # size of every sketch, mm
K = 1.045                  # a little larger on the PDF page, so that it fills its column


class Sk:
    def __init__(self):
        self.o = []

    def line(self, *pts, w=0.35, dash=False):
        self.o.append(("poly", [tuple(p) for p in pts], False, None, w, dash))

    def poly(self, *pts, fill=None, w=0.35):
        self.o.append(("poly", [tuple(p) for p in pts], True, fill, w, False))

    def rect(self, x, y, w_, h_, fill=None, w=0.35):
        self.poly((x, y), (x + w_, y), (x + w_, y + h_), (x, y + h_), fill=fill, w=w)

    def circle(self, x, y, r, fill=None, w=0.35):
        self.o.append(("circle", x, y, r, fill, w))

    def text(self, x, y, s, size=2.9, anchor="start", bold=False):
        self.o.append(("text", x, y, s, size, anchor, bold))

    def arrow(self, a, b, w=0.35, both=False, head=2.0):
        self.line(a, b, w=w)
        for p, q in ((a, b), (b, a)) if both else ((a, b),):
            t = math.atan2(q[1] - p[1], q[0] - p[0])
            self.poly(q, (q[0] - head * math.cos(t - 0.32), q[1] - head * math.sin(t - 0.32)),
                      (q[0] - head * math.cos(t + 0.32), q[1] - head * math.sin(t + 0.32)), fill="0", w=0.1)

    def ground(self, x0, x1, y):
        self.line((x0, y), (x1, y), w=0.5)
        x = x0 + 1
        while x < x1 - 1:
            self.line((x, y), (x - 1.6, y - 1.8), w=0.2)
            x += 3.2

    def turned(self, cx, cy, deg, pts):
        c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
        return [(cx + x * c - y * s, cy + x * s + y * c) for x, y in pts]

    # ---- things that come back in several sketches
    def dart(self, cx, cy, deg=0, k=1.0, drills=False, leg=True, flip=False, plain=False):
        """Side view, nose to the right, middle at (cx, cy), 20 mm long times k."""
        m = -1 if flip else 1
        q = lambda pts: self.turned(cx, cy, deg, [(x * k, m * y * k) for x, y in pts])
        self.poly(*q([(-10, -2.5), (6.5, -2.5), (9, -1.6), (10, 0), (9, 1.6), (6.5, 2.5), (-10, 2.5)]), fill="1")
        if leg and not plain:
            self.poly(*q([(-7, 2.5), (6.2, 2.5), (6.2, 3.7), (-7, 3.7)]), fill="0.75", w=0.25)
        if drills:
            self.drill(*q([(3.7, -1.1)])[0], deg + (180 + 50 if not flip else 130), 12 * k, 1.15 * k)
        elif not plain:
            self.drill(*q([(3.7, -1.1)])[0], deg + (180 if not flip else 180), 12 * k, 1.15 * k)

    def drill(self, x, y, deg, length, r):
        q = lambda pts: self.turned(x, y, deg, pts)
        self.poly(*q([(0, -r * 0.6), (length * 0.88, -r * 0.6), (length, 0), (length * 0.88, r * 0.6), (0, r * 0.6)]), fill="0.55", w=0.25)
        n = 6
        for i in range(n):
            a = length * (0.12 + 0.72 * i / (n - 1))
            self.line(*q([(a, -r * 1.35), (a + length * 0.06, r * 1.35)]), w=0.35)

    def scale(self, x, y, deg=0):
        """Luggage scale, its hook at (x, y), body away from the hook."""
        q = lambda pts: self.turned(x, y, deg, pts)
        self.line(*q([(0, 0), (2.2, 0)]), w=0.5)
        self.poly(*q([(2.2, -2.2), (10, -2.2), (10, 2.2), (2.2, 2.2)]), fill="1")
        self.poly(*q([(4, -1.1), (8.2, -1.1), (8.2, 1.1), (4, 1.1)]), fill="0.85", w=0.2)
        self.line(*q([(10, -1.6), (12.4, -1.6), (12.4, 1.6), (10, 1.6)]), w=0.5)

    def bottle(self, x, y, h=11, w_=4.6, upside=False):
        """Standing bottle, foot at (x, y) in the middle."""
        s = -1 if upside else 1
        self.poly((x - w_ / 2, y), (x + w_ / 2, y), (x + w_ / 2, y + s * h * 0.66), (x + w_ * 0.17, y + s * h * 0.86),
                  (x + w_ * 0.17, y + s * h), (x - w_ * 0.17, y + s * h), (x - w_ * 0.17, y + s * h * 0.86), (x - w_ / 2, y + s * h * 0.66), fill="0.92")

    def phone(self, x, y, w_=4, h=7):
        self.rect(x, y, w_, h, fill="1", w=0.5)
        self.circle(x + w_ / 2, y + h - 1.4, 0.6, fill="0")


def t0():
    s = Sk()
    s.line((3, 58), (25, 58), w=0.8)
    s.scale(14, 42, 90)
    s.line((14, 54.4), (14, 58), w=0.5)
    s.line((14, 42), (9.5, 35)); s.line((14, 42), (18.5, 35))
    s.poly((7, 35), (21, 35), (19.5, 22), (8.5, 22), fill="1")
    s.bottle(11.6, 23); s.bottle(16.4, 23)
    s.text(14, 17.5, "bottles weighed", anchor="middle"); s.text(14, 14, "on the kitchen scale", anchor="middle")
    s.ground(34, 80, 8)
    s.line((44, 8), (44, 58), w=0.8)
    for i in range(11):
        s.line((44, 8 + 4.6 * i), (46, 8 + 4.6 * i), w=0.25)
    s.circle(51, 55.4, 1.4, fill="1"); s.arrow((51, 53), (51, 47))
    s.circle(51, 9.4, 1.4, fill="0.6")
    s.line((46, 54), (57, 54), dash=True, w=0.25); s.text(58, 53, "100 cm: let go")
    s.line((46, 49.4), (57, 49.4), dash=True, w=0.25); s.text(58, 47.6, "90 cm: start")
    s.text(58, 44.2, "to count")
    s.text(54, 9.6, "floor: stop")
    s.phone(70, 24); s.text(72, 20, "phone, 2 m", anchor="middle"); s.text(72, 16.6, "away", anchor="middle")
    return s


def t1():
    s = Sk()
    s.text(1, 58, "One drill in your hand", bold=True)
    s.ground(2, 80, 36)
    s.drill(47, 49.7, 225, 19.4, 2.0)
    s.poly(*s.turned(47, 49.7, 45, [(0, -1.8), (7, -1.8), (7, 1.8), (0, 1.8)]), fill="1")
    s.arrow((58, 60.7), (53, 55.7), w=0.6)
    s.text(55, 52, "push 20, 150"); s.text(55, 48.4, "or 300 g")
    s.text(55, 43.4, "lean 45 degrees,"); s.text(55, 39.8, "later also 20")
    s.text(1, 28.5, "The whole dart", bold=True)
    s.ground(2, 80, 11)
    s.dart(57, 14.2, 0, 1.25, drills=True)
    s.line((44.6, 14.2), (16.4, 17), w=0.45)
    s.scale(16.4, 17, 174)
    s.arrow((57, 21.5), (49, 21.5)); s.text(58, 20.6, "it creeps back")
    s.text(3, 22.5, "200 to 300 g")
    return s


def t2():
    s = Sk()
    s.ground(2, 80, 21)
    s.dart(68, 24.0, 0, 1.0, drills=True)
    s.line((58, 24), (33, 31.4), w=0.45)
    s.scale(33, 31.4, 169)
    s.line((20.8, 33.8), (4, 36.5), w=0.45)
    s.line((4, 19), (4, 42), w=1.0); s.text(1, 43.5, "stake")
    s.line((33, 21), (33, 42), w=0.6); s.text(34.5, 40, "stick with a mark at 40 cm")
    s.poly((38.2, 30.4), (40.2, 30), (40.2, 27.6), (39.2, 26.3), (38.2, 27.6), fill="0.15"); s.text(41.5, 32, "flag of tape")
    s.rect(8, 21, 6, 3.4, fill="1"); s.rect(24, 21, 6, 3.4, fill="1")                         # two boxes, the tape measure on them
    s.rect(6, 24.4, 33.2, 1.5, fill="1", w=0.25)
    for i in range(13):
        s.line((39.2 - 2.6 * i, 25.9), (39.2 - 2.6 * i, 25.3 if i % 2 else 24.7), w=0.2)
    s.text(39.2, 21.6, "0", anchor="middle")
    s.text(1, 15.4, "tape measure on boxes")
    s.arrow((33, 14.5), (58, 14.5), both=True, head=1.6); s.text(45.5, 10.8, "4 m along the ground", anchor="middle")
    s.arrow((12, 48.5), (2, 48.5), w=0.7); s.text(14, 47.5, "pull slowly, half a kilo more each second")
    s.arrow((75, 33), (80, 37)); s.text(72, 34.8, "nose up?", anchor="end"); s.text(66, 4.5, "arms fully down?", anchor="middle"); s.line((64.5, 7.5), (65, 14.5), w=0.25)
    s.text(1, 56.5, "You stand beside the rope, never in line with it.", size=2.9)
    return s


def t3():
    s = Sk()

    def end(cx, cy, roll):
        """The dart seen from its tail: body, two folded drills, leg on the back."""
        q = lambda pts: s.turned(cx, cy, roll, pts)
        s.poly(*q([(-3.2, -4), (3.2, -4), (4.4, -2.5), (4.4, 2.6), (3, 4.2), (-3, 4.2), (-4.4, 2.6), (-4.4, -2.5)]), fill="1")
        for x in (-6.0, 6.0):
            c = q([(x, 0.6)])[0]
            s.circle(c[0], c[1], 1.7, fill="0.55")
        s.poly(*q([(-3, 4.2), (3, 4.2), (3, 5.4), (-3, 5.4)]), fill="0.75", w=0.25)
    data = [("1 belly", 0, 4.1), ("2 leaning left", 40, 6.0), ("3 left side", 90, 7.7), ("4 right side", -90, 7.7), ("5 back", 180, 5.5)]
    pos = [(14, 40), (41, 40), (68, 40), (14, 11), (41, 11)]
    for (lab, roll, h), (x, y) in zip(data, pos):
        s.ground(x - 11, x + 11, y)
        end(x, y + h, roll)
        s.text(x, y - 6, lab, anchor="middle")
    s.line((57, 15.5), (80, 9), w=0.5)
    for i in range(6):
        x = 59.5 + 3.8 * i
        s.line((x, 15.5 - (x - 57) * 0.283), (x - 1.8, 13.8 - (x - 57) * 0.283), w=0.2)
    s.dart(68.5, 16.3, -15.8, 0.85, flip=True)
    s.text(68.5, 5, "6 back, nose down", anchor="middle")
    s.text(1, 58, "From the tail (6: from the side). Dark: drills. Grey: leg.", size=2.9)
    return s


def t4():
    s = Sk()
    s.text(1, 58, "Seen from above", bold=True)
    s.rect(6, 23, 14, 16, fill="0.92"); s.rect(8, 29.5, 13, 3, fill="1")
    s.text(13, 18.8, "launcher", anchor="middle")
    s.line((20, 31), (79, 31), dash=True, w=0.3)
    s.text(37, 32.4, "string, straight ahead", anchor="middle")
    s.rect(54, 16, 20, 30, w=0.3); s.text(64, 48, "towel and flour", anchor="middle")
    s.line((62, 24.5), (65, 27.5), w=0.7); s.line((62, 27.5), (65, 24.5), w=0.7)
    s.arrow((20, 13), (63.5, 13), both=True, head=1.6); s.line((63.5, 13), (63.5, 24), dash=True, w=0.25)
    s.line((20, 13), (20, 23), dash=True, w=0.25)
    s.text(41, 9, "distance to the first touch", anchor="middle")
    s.arrow((69, 31), (69, 26), both=True, head=1.4); s.text(75.5, 25.6, "side"); s.line((69.6, 28.5), (75, 26.6), w=0.2)
    s.text(1, 51.5, "Everybody behind the launcher."); s.text(1, 3.5, "Free: 20 m ahead, 10 m wide.")
    s.circle(3.4, 42, 1.3, fill="0"); s.text(6, 41, "you, left and behind")
    return s


def t5():
    s = Sk()
    s.text(1, 55, "Seen from the camera", bold=True)
    s.ground(2, 80, 9)
    s.poly(*s.turned(8, 15, 34, [(-6, 0), (16, 0), (16, 3), (-6, 3)]), fill="0.92")
    s.rect(3, 9, 12, 3, fill="0.92")
    s.dart(29, 32.5, 32, 0.8, plain=True)
    pts = [(29 + 2.2 * i, 32.5 + 1.4 * i - 0.05 * i * i) for i in range(4, 18)]
    s.line(*pts, dash=True, w=0.3)
    s.rect(30, 18, 46, 2, fill="1")
    for i in range(6):
        x = 32 + 8.4 * i
        s.rect(x - 0.6, 18, 1.2, 2, fill="0", w=0.1)
        s.text(x, 14.6, str(10 * i), size=2.6, anchor="middle")
    s.line((36.2, 9), (36.2, 18), w=0.5); s.line((69.8, 9), (69.8, 18), w=0.5)
    s.text(55, 22, "level stick, marks every 10 cm", anchor="middle")
    s.text(54, 11, "cm", size=2.6, anchor="middle")
    s.text(1, 4, "Phone on a stand, 3 m to the side, as high as the stick.")
    return s


def t6():
    s = Sk()
    s.text(1, 58, "A: lift a bottle", bold=True)
    s.rect(3, 45, 34, 2, fill="0.92"); s.line((6, 45), (6, 36), w=0.6); s.line((33, 45), (33, 36), w=0.6)
    s.circle(13, 50, 2.8, fill="1"); s.circle(13, 50, 0.6, fill="0"); s.line((13, 50), (9, 53.5), w=0.6)
    s.line((13, 52.8), (38, 47.4), w=0.4); s.line((38, 47.4), (38, 40), w=0.4)
    s.bottle(38, 29.5); s.arrow((44, 31), (44, 38)); s.text(46, 33.5, "nobody's feet under it")
    s.text(1, 24, "C: scale against the screen", bold=True)
    s.ground(2, 80, 6)
    s.rect(4, 6, 10, 4, fill="0.92"); s.circle(9, 12.8, 2.8, fill="1")
    s.line((9, 15.6), (37, 12.6), w=0.4)
    s.line((49.4, 12.4), (52, 12.4), w=0.4)
    s.scale(37, 12.5, 0)
    x = 52
    pts = [(x, 12.4)]
    for i in range(8):
        pts.append((x + 1 + i * 1.8, 12.4 + (1.6 if i % 2 else -1.6)))
    pts.append((x + 15.4, 12.4)); s.line(*pts, w=0.4)
    s.line((67.4, 12.4), (71, 12.4), w=0.4); s.rect(71, 6, 3, 14, fill="0.75")
    s.text(59.5, 16.4, "bungee", anchor="middle"); s.text(72.5, 21, "post", anchor="middle"); s.text(43, 16.4, "scale", anchor="middle")
    s.text(22, 17.2, "5 m", anchor="middle")
    return s


def t7():
    s = Sk()
    s.rect(4, 14, 14, 38, fill="1", w=0.5); s.rect(5.5, 52, 11, 3, fill="0.85")
    s.rect(4, 14, 14, 9, fill="0.6", w=0.25); s.rect(4, 23, 14, 6, fill="0.78", w=0.25); s.rect(4, 29, 14, 3, fill="0.9", w=0.25)
    s.line((4, 49), (18, 49), w=0.25)
    s.text(19.5, 17.4, "sand"); s.text(19.5, 25, "silt"); s.text(19.5, 29.6, "clay")
    s.text(3, 9, "jar: 2 days,"); s.text(3, 5.4, "do not move it")
    s.ground(29, 49, 14)
    s.rect(35, 6.5, 8, 7.5, fill="0.6"); s.line((33, 14.9), (45, 14.9), w=0.6)
    s.text(39, 21, "tin, pushed in,", anchor="middle"); s.text(39, 17.5, "cut level", anchor="middle")
    s.ground(56, 80, 14)
    s.line((68, 27), (68, 47), w=1.0); s.bottle(68, 42, h=13, w_=5.4)
    s.line((68, 14), (68, 8), w=1.0)
    s.arrow((62.5, 14), (62.5, 27), both=True, head=1.6); s.text(61.5, 20, "50 cm", anchor="end")
    s.text(68, 57.5, "rod and bottle", anchor="middle")
    s.arrow((72.5, 40), (72.5, 31)); s.text(73.6, 34.5, "let go")
    s.arrow((74, 14), (74, 8), both=True, head=1.3); s.text(66.5, 4, "depth", anchor="start")
    return s


def t8():
    s = Sk()
    s.rect(6, 54, 40, 2.4, fill="0.75")
    s.line((26, 54), (26, 51.5), w=0.5); s.circle(26, 50.3, 1.3)
    y = 49
    pts = []
    for i in range(23):
        pts.append((26 + (2.2 if i % 2 else -2.2), y - 1.05 * i))
    s.line(*pts, w=0.45)
    s.circle(26, 24.4, 1.3); s.line((26, 23.1), (26, 20.5), w=0.5)
    s.line((26, 20.5), (21.5, 15.5)); s.line((26, 20.5), (30.5, 15.5))
    s.poly((19, 15.5), (33, 15.5), (31.5, 4), (20.5, 4), fill="1"); s.bottle(23.6, 5, h=9.4); s.bottle(28.4, 5, h=9.4)
    s.line((28, 51.6), (42, 51.6), dash=True, w=0.25); s.line((28, 23.1), (42, 23.1), dash=True, w=0.25)
    s.arrow((40, 23.1), (40, 51.6), both=True, head=1.8)
    s.text(43, 41, "from the outside"); s.text(43, 37.4, "of one hook to"); s.text(43, 33.8, "the outside of"); s.text(43, 30.2, "the other")
    s.text(37, 9, "bag with bottles,"); s.text(37, 5.4, "10 cm over a cushion")
    return s


def t9():
    s = Sk()
    s.ground(2, 80, 30)
    s.rect(57, 9, 5, 42, fill="0.88", w=0.5)
    s.line((57, 30), (62, 30), w=0.9)
    s.line((57, 31.4), (24, 31.4), w=0.45); s.rect(56.4, 30.6, 6.2, 1.6, fill="0.3", w=0.2)
    s.scale(24, 31.4, 180)
    s.arrow((23, 39), (9, 39), w=0.7); s.text(3, 42.5, "pull level and slowly")
    s.text(18, 24.5, "loop right at the ground"); s.line((50, 26.5), (56.4, 30.9), w=0.2)
    s.arrow((67, 9), (67, 30), both=True, head=1.6); s.text(69, 18.5, "100 mm")
    s.arrow((50, 47), (57, 47), head=1.4); s.arrow((69, 47), (62, 47), head=1.4); s.text(65, 50.5, "20 mm thick")
    s.line((57, 9), (46, 9), dash=True, w=0.25); s.text(30, 7.8, "flat end", anchor="start")
    s.text(1, 56.5, "A round wooden stick, upright in the ground")
    return s


ALL = dict(T0=t0, T1=t1, T2=t2, T3=t3, T4=t4, T5=t5, T6=t6, T7=t7, T8=t8, T9=t9)


def svg(name):
    s = ALL[name]()
    k = 4.0
    f = lambda v: f"{v * k:.1f}"
    grey = lambda g: "none" if g is None else "#%02x%02x%02x" % ((round(255 * float(g)),) * 3)
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W * k:.0f}" height="{H * k:.0f}" viewBox="0 0 {W * k:.0f} {H * k:.0f}" '
           'font-family="Arial, Liberation Sans, sans-serif">', '<rect width="100%" height="100%" fill="#ffffff"/>']
    for o in s.o:
        if o[0] == "poly":
            _, pts, closed, fill, w, dash = o
            d = " ".join(f"{f(x)},{f(H - y)}" for x, y in pts)
            tag = "polygon" if closed else "polyline"
            out.append(f'<{tag} points="{d}" fill="{grey(fill) if closed else "none"}" stroke="#000" stroke-width="{w * k:.2f}" stroke-linejoin="round"'
                       + (' stroke-dasharray="6 4"' if dash else "") + "/>")
        elif o[0] == "circle":
            _, x, y, r, fill, w = o
            out.append(f'<circle cx="{f(x)}" cy="{f(H - y)}" r="{f(r)}" fill="{grey(fill)}" stroke="#000" stroke-width="{w * k:.2f}"/>')
        else:
            _, x, y, t, size, anchor, bold = o
            t = t.replace("&", "&amp;").replace("<", "&lt;")
            out.append(f'<text x="{f(x)}" y="{f(H - y)}" font-size="{f(size)}" text-anchor="{anchor}"' + (' font-weight="bold"' if bold else "") + f">{t}</text>")
    out.append("</svg>")
    return "\n".join(out) + "\n"


def flowable(name):
    from reportlab.lib.colors import Color
    from reportlab.lib.units import mm
    from reportlab.platypus import Flowable

    class F(Flowable):
        def wrap(self, *a):
            return W * mm * K, H * mm * K

        def draw(self):
            c = self.canv
            c.saveState()
            c.scale(K, K)
            c.setLineJoin(1)
            c.setStrokeColor(Color(0, 0, 0))
            for o in ALL[name]().o:
                if o[0] == "poly":
                    _, pts, closed, fill, w, dash = o
                    c.setLineWidth(w * mm)
                    c.setDash([1.5 * mm, 1 * mm] if dash else [])
                    if fill is not None:
                        c.setFillColor(Color(*(float(fill),) * 3))
                    p = c.beginPath()
                    p.moveTo(pts[0][0] * mm, pts[0][1] * mm)
                    for x, y in pts[1:]:
                        p.lineTo(x * mm, y * mm)
                    if closed:
                        p.close()
                    c.drawPath(p, stroke=1, fill=1 if fill is not None else 0)
                elif o[0] == "circle":
                    _, x, y, r, fill, w = o
                    c.setLineWidth(w * mm)
                    c.setDash([])
                    if fill is not None:
                        c.setFillColor(Color(*(float(fill),) * 3))
                    c.circle(x * mm, y * mm, r * mm, stroke=1, fill=1 if fill is not None else 0)
                else:
                    _, x, y, t, size, anchor, bold = o
                    c.setFillColor(Color(0, 0, 0))
                    c.setFont("Sans-Bold" if bold else "Sans", size * mm)
                    {"start": c.drawString, "middle": c.drawCentredString, "end": c.drawRightString}[anchor](x * mm, y * mm, t)
            c.restoreState()
    return F()
