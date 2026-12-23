"""The bought electronics. In the drawings they are plain boxes; here the same boxes carry what such a board carries (chips, pads,
plugs, cans), so that they look like boards. The outer size and place are the ones of the drawings, the inside is set dressing."""
import numpy as np

GREEN, BLUEB, BLACKB, PURPLE, REDB = "#0c4a2a", "#0d3268", "#101214", "#3a1a58", "#7a1512"
CHIP, SILVER, GOLD, CREAM = "#141416", "#c3c6ca", "#d9a83c", "#e8e2cf"


class Kit:
    def __init__(self):
        self.g = {}

    def _put(self, key, v, f):
        a = self.g.setdefault(key, [[], [], 0])
        a[0].append(v)
        a[1].append(np.asarray(f) + a[2])
        a[2] += len(v)

    def box(self, m, c, lo, hi, ch=0.12):
        lo, hi = np.array(lo, float), np.array(hi, float)
        if ch <= 0.06 and (hi - lo).max() < 2.5:                             # a crumb of a part: five faces are enough
            x0, y0, z0, x1, y1, z1 = *lo, *hi
            v = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]
            return self._put((m, c), np.array(v), [(4, 5, 6), (4, 6, 7), (0, 1, 5), (0, 5, 4), (1, 2, 6), (1, 6, 5), (2, 3, 7), (2, 7, 6), (3, 0, 4), (3, 4, 7)])
        ch = min(ch, *(0.45 * (hi - lo)))
        pts = []
        for z, e in ((lo[2], ch), (lo[2] + ch, 0), (hi[2] - ch, 0), (hi[2], ch)):
            x0, x1, y0, y1 = lo[0] + e, hi[0] - e, lo[1] + e, hi[1] - e
            k = ch
            pts += [(x0 + k, y0, z), (x1 - k, y0, z), (x1, y0 + k, z), (x1, y1 - k, z), (x1 - k, y1, z), (x0 + k, y1, z), (x0, y1 - k, z), (x0, y0 + k, z)]
        f = [(0, i + 1, i) for i in range(1, 7)] + [(24, 24 + i, 24 + i + 1) for i in range(1, 7)]
        for r in range(3):
            for i in range(8):
                a, b = r * 8 + i, r * 8 + (i + 1) % 8
                f += [(a, b, b + 8), (a, b + 8, a + 8)]
        self._put((m, c), np.array(pts), f)

    def cyl(self, m, c, p, r, h, axis=2, n=18, ch=0.15):
        a = np.arange(n) * 2 * np.pi / n
        if ch <= 0.06 or n <= 8:                                               # flat little discs and pads: one rim and a top
            v = np.array([(r * np.cos(t), r * np.sin(t), z) for z in (0, h) for t in a] + [(0, 0, h)])
            f = [t for i in range(n) for t in ((i, (i + 1) % n, (i + 1) % n + n), (i, (i + 1) % n + n, i + n), (2 * n, n + i, n + (i + 1) % n))]
            v = {2: v, 0: v[:, [2, 0, 1]], 1: v[:, [1, 2, 0]]}[axis]
            return self._put((m, c), v + np.array(p, float), f)
        rings = [(r - ch, 0), (r, ch), (r, h - ch), (r - ch, h)]
        v = [(q * np.cos(t), q * np.sin(t), z) for q, z in rings for t in a] + [(0, 0, 0), (0, 0, h)]
        f = []
        for k in range(3):
            for i in range(n):
                x, y = k * n + i, k * n + (i + 1) % n
                f += [(x, y, y + n), (x, y + n, x + n)]
        f += [(4 * n, (i + 1) % n, i) for i in range(n)] + [(4 * n + 1, 3 * n + i, 3 * n + (i + 1) % n) for i in range(n)]
        v = np.array(v)
        v = {2: v, 0: v[:, [2, 0, 1]], 1: v[:, [1, 2, 0]]}[axis]
        self._put((m, c), v + np.array(p, float), f)

    def out(self, name, g, joint=None):
        return [dict(id=f"{name}:{i}", g=g, m=k[0], c=k[1], v=np.vstack(a[0]), f=np.vstack(a[1]), joint=joint) for i, (k, a) in enumerate(self.g.items())]


def smd(K, rng, x0, x1, y0, y1, z, n):
    """a handful of tiny resistors and capacitors in rows"""
    for _ in range(n):
        x, y = rng.uniform(x0, x1), rng.uniform(y0, y1)
        x, y = round(x / 0.9) * 0.9, round(y / 0.9) * 0.9
        w, d = (0.5, 0.28) if rng.random() < .5 else (0.28, 0.5)
        K.box("chip", ["#2a2623", "#8a6a48", "#c9b28c"][int(rng.integers(3))], (x - w, y - d, z), (x + w, y + d, z + 0.42), 0.05)
        e = 0.16
        if w > d:
            K.box("steel", SILVER, (x - w - .02, y - d, z), (x - w + e, y + d, z + .45), .03)
            K.box("steel", SILVER, (x + w - e, y - d, z), (x + w + .02, y + d, z + .45), .03)
        else:
            K.box("steel", SILVER, (x - w, y - d - .02, z), (x + w, y - d + e, z + .45), .03)
            K.box("steel", SILVER, (x - w, y + d - e, z), (x + w, y + d + .02, z + .45), .03)


def chip(K, x, y, z, w, d, h, legs="x", pitch=0.65):
    K.box("chip", CHIP, (x - w / 2, y - d / 2, z + .08), (x + w / 2, y + d / 2, z + h), .1)
    K.cyl("chip", "#3a3a3e", (x - w / 2 + .55, y - d / 2 + .55, z + h - .02), .22, .04, n=10, ch=.01)
    n = int((w if legs == "x" else d) / pitch)
    for i in range(n):
        o = (i - (n - 1) / 2) * pitch
        for s in (-1, 1):
            if legs == "x":
                a, b = y + s * d / 2, y + s * (d / 2 + .75)
                K.box("steel", SILVER, (x + o - .13, min(a, b), z), (x + o + .13, max(a, b), z + .22), .03)
            else:
                a, b = x + s * w / 2, x + s * (w / 2 + .75)
                K.box("steel", SILVER, (min(a, b), y + o - .13, z), (max(a, b), y + o + .13, z + .22), .03)


def pads(K, x0, x1, y, z, n, r=.55, along="x"):
    for i in range(n):
        o = x0 + (x1 - x0) * i / max(1, n - 1)
        K.cyl("brass", GOLD, (o, y, z - .01) if along == "x" else (y, o, z - .01), r, .06, n=10, ch=.02)
        K.cyl("steel", SILVER, (o, y, z + .02) if along == "x" else (y, o, z + .02), r * .62, .28, n=7, ch=.12)


def dart():
    rng = np.random.default_rng(4)
    out = []
    for k, x0, x1 in ((1, 83.06, 103.37), (2, 104.57, 124.88)):                       # motor drivers
        K = Kit()
        z = 10.2
        K.box("pcb", REDB, (x0, -6.35, 9.2), (x1, 6.35, z), .05)
        chip(K, (x0 + x1) / 2, 0, z, 5.0, 4.4, 1.1)
        pads(K, x0 + 1.4, x1 - 1.4, -5.3, z, 8)
        pads(K, x0 + 1.4, x1 - 1.4, 5.3, z, 8)
        smd(K, rng, x0 + 1.5, x1 - 1.5, -3.6, 3.6, z, 9)
        K.box("chip", "#c98a2a", (x0 + 1.6, -1.6, z), (x0 + 3.4, 1.6, 12.7), .15)
        out += K.out(f"drv8833_{k}", "tray_low")
    K = Kit()                                                                          # current sensor
    z = 2.6
    K.box("pcb", BLUEB, (102.2, -10.16, 1.6), (127.89, 10.16, z), .05)
    K.box("plastic", "#1d5fae", (103.0, -4.6, z), (110.2, 4.6, 6.3), .25)
    for y in (-2.3, 2.3):
        K.cyl("steel", SILVER, (106.6, y, 6.0), 1.5, .3, n=16)
    chip(K, 117, 0, z, 3.2, 2.8, 1.1)
    K.box("chip", "#1b1b1c", (112.2, -3.2, z), (114.2, 3.2, z + .7), .1)
    smd(K, rng, 118, 124, -6, 6, z, 9)
    pads(K, -6.4, 6.4, 126.4, z, 6, along="y")
    out += K.out("ina219", "tray_low")
    K = Kit()                                                                          # motion sensor
    K.box("pcb", BLACKB, (128.64, -11.39, 1.6), (154.36, 11.39, z), .05)
    K.box("chip", CHIP, (138.9, -2.2, z), (144.1, 1.6, z + 1.1), .1)
    smd(K, rng, 132, 151, -7, 7, z, 14)
    pads(K, 131.5, 151.5, -10.1, z, 9)
    for y in (-1, 1):
        K.box("plastic", CREAM, (129.2 if y < 0 else 149.8, -2.6, z), (133.2 if y < 0 else 153.8, 2.6, 5.6), .2)
    K.cyl("steel", SILVER, (151, 9.0, z), 1.2, .15, n=16, ch=.05)
    out += K.out("bno085", "tray_low")
    K = Kit()                                                                          # small voltage changer
    z = 10.2
    K.box("pcb", BLUEB, (59.6, -7.98, 9.2), (81.86, 8.98, z), .05)
    K.box("chip", "#2c2c2f", (65.5, -3.6, z), (72.9, 3.9, 13.18), .5)
    K.cyl("steel", "#7a7c80", (69.2, .15, 13.05), 2.5, .12, n=24, ch=.04)
    chip(K, 76.4, 0, z, 3.9, 3.0, 1.2)
    K.cyl("steel", SILVER, (62.4, 5.6, z), 1.4, 1.3, n=14)
    K.cyl("brass", GOLD, (62.4, 5.6, z + 1.2), .8, .2, n=12, ch=.05)
    smd(K, rng, 61, 80, -6.4, 7.2, z, 12)
    for x in (61, 80.4):
        for y in (-6.6, 7.6):
            K.cyl("steel", SILVER, (x, y, z), .8, .3, n=12)
    out += K.out("mp1584", "tray_up")
    K = Kit()                                                                          # picture sender
    z = 2.6
    K.box("pcb", BLACKB, (59.2, -7.65, 1.6), (101.4, 7.65, z), .05)
    K.box("steel", "#aeb2b6", (70.5, -6.4, z), (92.5, 6.4, 6.2), .3)
    for i in range(6):
        for j in range(4):
            K.cyl("chip", "#26282b", (74 + 3 * i, -4 + 2.7 * j, 6.17), .45, .06, n=8, ch=.01)
    K.box("plastic", CREAM, (60, -4.2, z), (64.6, 4.2, 6.6), .25)
    chip(K, 97, 0, z, 4.2, 4.2, 1.1, "y")
    K.cyl("brass", GOLD, (98.4, 5.4, z), 1.3, 5.0, n=16)
    smd(K, rng, 65.5, 69.5, -6, 6, z, 8)
    out += K.out("vtx", "tray_low")
    K = Kit()                                                                          # battery guard, stands on its edge
    K.box("pcb", GREEN, (66.4, 9.8, -7.8), (107.2, 10.7, .2), .05)
    for x in (72, 77.4, 88, 93.4):
        K.box("chip", CHIP, (x - 1.9, 10.7, -6.0), (x + 1.9, 11.9, -2.2), .1)
        for i in range(4):
            K.box("steel", SILVER, (x - 1.5 + i, 10.7, -6.7), (x - 1.2 + i, 10.95, -6.0), .03)
            K.box("steel", SILVER, (x - 1.5 + i, 10.7, -2.2), (x - 1.2 + i, 10.95, -1.5), .03)
    for x in (68, 82.7, 99, 105.4):
        K.box("brass", GOLD, (x - 1.2, 10.7, -6), (x + 1.2, 10.95, -1.6), .04)
    out += K.out("bms_2s", "cells")
    K = Kit()                                                                          # the small computer
    z = 10.2
    K.box("pcb", BLACKB, (132.55, -8.87, 9.2), (153.4, 8.87, z), .05)
    K.box("steel", "#b9bcc0", (133.6, -5.6, z), (145.4, 5.6, 12.4), .25)
    K.box("steel", "#caccd0", (147.9, -4.5, z), (155.3, 4.5, 13.4), .7)
    K.box("chip", "#0a0a0b", (155.0, -3.6, z + .7), (155.32, 3.6, 12.7), .1)
    pads(K, 134, 151, -7.9, z, 7)
    pads(K, 134, 151, 7.9, z, 7)
    for y in (-6.1, 6.1):
        K.box("steel", SILVER, (148.4, y - .9, z), (150.6, y + .9, z + .9), .1)
        K.cyl("plastic", "#e9e6da", (149.5, y, z + .85), .55, .35, n=12, ch=.05)
    out += K.out("xiao", "tray_up")
    return out


def launcher():
    rng = np.random.default_rng(9)
    out = []
    K = Kit()                                                                          # the small computer in the box: frame z is the box floor
    z = -136.6
    K.box("pcb", BLACKB, (-179.1, 145.6, z - 1.5), (-109.3, 171, z), .1)
    K.box("steel", "#b9bcc0", (-150, 149.3, z), (-128, 167.3, z + 3.1), .3)
    K.box("steel", "#caccd0", (-179.1, 153.6, z), (-171.6, 162.6, z + 3.2), .6)
    chip(K, -160, 158.3, z, 7, 7, 1.2, "x")
    chip(K, -118.5, 158, z, 5, 4, 1.4, "y", 1.0)
    pads(K, -176, -112, 147.2, z, 22, .8)
    pads(K, -176, -112, 169.4, z, 22, .8)
    smd(K, rng, -168, -114, 150, 166, z, 26)
    out += K.out("esp32", "box")
    K = Kit()                                                                          # the motor driver with its cooling fins
    z = -150
    K.box("pcb", BLUEB, (-119.5, 74.3, z - 1.6), (-70.1, 124, z), .1)
    K.box("cast", "#2b2d30", (-117, 78, -160), (-73, 120, -157), .2)
    for i in range(11):
        K.box("cast", "#2b2d30", (-116.5 + i * 4.2, 78, -157.2), (-115.1 + i * 4.2, 120, -151.7), .1)
    for x in (-106, -86):
        K.box("chip", CHIP, (x - 5, 94, z), (x + 5, 103, z + 4.4), .3)
        for i in range(7):
            K.box("steel", SILVER, (x - 4.4 + 1.4 * i, 90, z), (x - 3.7 + 1.4 * i, 94, z + .8), .06)
    K.box("plastic", "#1c7a3a", (-112, 75, z), (-78, 86, -138), .4)
    for i in range(4):
        K.cyl("steel", SILVER, (-107 + 8 * i, 80.5, -138.2), 2.2, .5, n=18)
    for x in (-104, -92, -80):
        K.cyl("wrap", "#1d2c66", (x, 114, z), 4, 11, n=24, ch=.5)
        K.cyl("steel", SILVER, (x, 114, z + 10.9), 3.4, .15, n=24, ch=.04)
    smd(K, rng, -116, -74, 104, 109, z, 16)
    out += K.out("bts7960", "box")
    K = Kit()                                                                          # board on edge and the fuse
    K.box("pcb", GREEN, (-173.1, 85, -143), (-171.5, 140, -112), .1)
    for i in range(3):
        K.box("plastic", "#1d5fae", (-171.5, 90 + 15 * i, -141), (-165.5, 100 + 15 * i, -133), .3)
    out += K.out("perfboard", "box")
    K = Kit()
    K.box("plastic", "#1a1b1d", (-167.5, 83, -160), (-141.5, 138, -148), .8)
    K.box("glass", "#c7a21c", (-161, 98, -148.4), (-148, 122, -144), .6)
    for y in (89, 132):
        K.cyl("brass", GOLD, (-154.5, y, -148.3), 4, 3, n=6, ch=.2)
    out += K.out("fuse20", "box")
    K = Kit()                                                                          # the rover's own computer under the launcher
    z = -157
    K.box("pcb", GREEN, (-43.2, -48, z - 1.6), (47.3, 48, z), .2)
    for x in (-39, 43):
        for y in (-44, 44):
            K.cyl("brass", GOLD, (x, y, -165), 2.6, 6.6, n=6, ch=.2)
            K.cyl("steel", SILVER, (x, y, z), 2.7, 1.4, n=20, ch=.3)
    K.box("cast", "#202224", (-26, -24, z), (30, 30, -149), .4)
    for i in range(15):
        K.box("cast", "#202224", (-26 + i * 3.93, -24, -149.2), (-25 + i * 3.93, 30, -139.5), .15)
    K.box("plastic", "#121214", (-22, -19, -139.6), (26, 25, -130), 1.0)
    K.cyl("chip", "#060607", (2, 3, -130.3), 20.5, .35, n=48, ch=.1)
    K.cyl("plastic", "#1c1c20", (2, 3, -130.1), 8, .8, n=36, ch=.2)
    for i in range(7):
        a = 2 * np.pi * i / 7
        for r in (10, 13, 16):
            x, y = 2 + r * np.cos(a + r * .035), 3 + r * np.sin(a + r * .035)
            K.box("plastic", "#1c1c20", (x - 1.9, y - 1.9, -130.1), (x + 1.9, y + 1.9, -129.9 + .2), .1)
    for x, w, h in ((-38, 15, 14), (-20, 14, 16), (-3, 14, 16), (14, 12, 7), (29, 14, 11)):
        K.box("steel", "#bfc3c7", (x, -55, z), (x + w, -36, z + h), .4)
        K.box("chip", "#070708", (x + 1.4, -55.1, z + 1.6), (x + w - 1.4, -54.6, z + h - 1.6), .1)
    for i in range(20):
        K.box("brass", GOLD, (-24 + 2.54 * i, 42, z), (-23.3 + 2.54 * i, 42.7, z + 8), .08)
        K.box("brass", GOLD, (-24 + 2.54 * i, 44.6, z), (-23.3 + 2.54 * i, 45.3, z + 8), .08)
    K.box("plastic", "#101012", (-25.2, 41, z), (26, 46.4, z + 2.4), .15)
    smd(K, rng, -36, 42, 33, 40, z, 24)
    out += K.out("jetson", "jetson")
    return out
