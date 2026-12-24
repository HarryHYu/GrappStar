"""Photos with a known answer: the white card with a pretended wiper motor, and small things on white paper beside a ruler. Drawn as a phone would take
them: lens bend, tilt, blur, noise, shadow, JPEG, parts with real height and rounded edges, a card that was printed a little too small.

Nothing here is a real photo. The sizes in MOTOR are not the project's guesses for the motor (base/spec/params.py), on purpose.
World: mm, x to the right, y away, z up, table at z = 0. Painter's way: every part is a stack of slices, painted from below."""
import math

import cv2
import numpy as np

import card as MP

SS = 2                                                                    # drawn twice as large, then halved


def ring(x, y, r, n=240, wob=None):
    t = np.linspace(0, 2 * math.pi, n, False)
    rr = r + (wob(t) if wob else 0.0)
    return np.c_[x + rr * np.cos(t), y + rr * np.sin(t)]


def box(x, y, w, h, deg=0.0, n=30):
    a = math.radians(deg)
    c = np.array([(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)])
    p = np.concatenate([np.linspace(c[i], c[(i + 1) % 4], n, False) for i in range(4)])
    return p @ np.array([[math.cos(a), math.sin(a)], [-math.sin(a), math.cos(a)]]) + (x, y)


class Shot:
    """One photo. dist = lens to the middle of the scene (mm), tilt = degrees away from straight down, turn = where it leans to, zoom 1 or 2."""

    def __init__(s, at, dist, tilt=0.0, turn=0.0, zoom=1.0, size=(4032, 3024), roll=0.0, k1=0.0, seed=0, table=70, dark=1.0):
        s.rng, (s.W, s.H) = np.random.default_rng(seed), size
        f35 = 26.0 * zoom
        s.f35, f = f35, f35 / 36.0 * s.W * 1.0
        s.K = np.array([[f, 0, s.W / 2 + s.rng.normal(0, 6)], [0, f, s.H / 2 + s.rng.normal(0, 6)], [0, 0, 1]])
        s.dist = np.array([k1, 0, 0, 0, 0], float)
        t, u = math.radians(tilt), math.radians(turn)
        z = -np.array([math.sin(t) * math.cos(u), math.sin(t) * math.sin(u), math.cos(t)])
        s.pos = np.array([at[0], at[1], 0.0]) - z * dist
        up = np.array([-math.sin(math.radians(roll)), math.cos(math.radians(roll)), 0.0])
        x = np.cross(z, up)
        x /= np.linalg.norm(x)
        s.R = np.stack([x, np.cross(z, x), z])
        s.im = np.full((s.H * SS, s.W * SS), float(table), np.float32)
        s.light, s.dark = s.rng.uniform(0, 2 * math.pi), dark               # dark: 1 = one lamp at the side, 0.3 = a cloudy sky

    def px(s, xy, z):
        X = np.c_[np.asarray(xy, float), np.broadcast_to(z, len(xy))]
        return cv2.projectPoints(X.reshape(-1, 1, 3), cv2.Rodrigues(s.R)[0], -s.R @ s.pos, s.K, s.dist)[0].reshape(-1, 2)

    def mask(s, xy, z):
        m = np.zeros(s.im.shape, np.uint8)
        cv2.fillPoly(m, [np.round(((s.px(xy, z) + 0.5) * SS - 0.5) * 16).astype(np.int32)], 255, cv2.LINE_8, 4)
        return m

    def fill(s, xy, z, c, clip=None):
        q = np.round(((s.px(xy, z) + 0.5) * SS - 0.5) * 16).astype(np.int32)
        if clip is None:
            cv2.fillPoly(s.im, [q], float(c), cv2.LINE_8, 4)
        else:
            m = np.zeros(s.im.shape, np.uint8)
            cv2.fillPoly(m, [q], 255, cv2.LINE_8, 4)
            s.im[(m & clip) > 0] = c

    def shadow(s, xy, z0, z1, deep=0.45, soft=2.5, clip=None):
        """what a window at the side throws beside a part"""
        k = 0.7 * (z1 - z0)
        m = s.mask(xy, z0)
        for j in range(1, 7):
            m |= s.mask(np.asarray(xy) + k * j / 6 * np.array([math.cos(s.light), math.sin(s.light)]), z0)
        x, y, w, h = cv2.boundingRect(m)
        ppm = np.linalg.norm(np.diff(s.px([(0, 0), (1, 0)], z0), axis=0)) * SS
        g = int(4 * soft * ppm)
        x0, y0, x1, y1 = max(0, x - g), max(0, y - g), min(m.shape[1], x + w + g), min(m.shape[0], y + h + g)
        q = cv2.GaussianBlur(m[y0:y1, x0:x1].astype(np.float32) / 255, (0, 0), soft * ppm / 2)
        if clip is not None:
            q *= clip[y0:y1, x0:x1] > 0
        s.im[y0:y1, x0:x1] *= 1 - deep * s.dark * q

    def solid(s, outline, z0, z1, top, side, edge=0.0, clip=None, dark=None):
        """outline(shrink) -> points. edge = rounded edge in mm, as bright as half way between side and top."""
        for z in np.linspace(z0, z1 - edge, 16):
            s.fill(outline(0.0), z, side, clip)
        for a in np.linspace(0, math.pi / 2, 6)[1:] if edge else ():
            s.fill(outline(edge * (1 - math.cos(a))), z1 - edge + edge * math.sin(a), side + (top - side) * math.sin(a) ** 2, clip)
        s.fill(outline(edge), z1, top, clip)

    def finish(s, fn, blur=1.2, noise=4.0, quality=88, shrink=1.0, lens_number=True):
        """gradient of the light, blur, noise, JPEG. shrink < 1: a chat program made the picture smaller."""
        im = cv2.resize(s.im, (s.W, s.H), interpolation=cv2.INTER_AREA)
        yy, xx = np.mgrid[0:s.H, 0:s.W].astype(np.float32)
        im *= 1 + 0.18 * ((xx / s.W - 0.5) * math.cos(s.light) + (yy / s.H - 0.5) * math.sin(s.light)) - 0.25 * ((xx / s.W - 0.5) ** 2 + (yy / s.H - 0.5) ** 2)
        im = cv2.GaussianBlur(im, (0, 0), blur) + s.rng.normal(0, noise, im.shape).astype(np.float32)
        if shrink != 1.0:
            im = cv2.resize(im, None, fx=shrink, fy=shrink, interpolation=cv2.INTER_AREA)
        im = np.clip(im, 0, 255).astype(np.uint8)
        cv2.imwrite(fn, cv2.cvtColor(im, cv2.COLOR_GRAY2BGR), [cv2.IMWRITE_JPEG_QUALITY, int(quality)])
        if shrink == 1.0 and lens_number:                                     # the phone writes its lens number into the file, a chat takes it out
            import PIL.Image as I
            a, ex = I.open(fn), I.Exif()
            ex.get_ifd(0x8769)[41989] = int(round(s.f35))
            a.save(fn, exif=ex.tobytes(), quality="keep")


# ---------------------------------------------------------------------------------------------- the pretended motor (x, y, height over the table, across)
MOTOR = dict(rim=(78.0, 104.0, 31.0, 73.0), rim_in=(78.0, 104.0, 31.0, 67.4), ear1=(88.2, 141.6, 31.0, 3.4), ear2=(39.3, 101.0, 31.0, 3.4), ear3=(105.6, 75.8, 31.0, 3.4),
             wheel=(81.2, 105.1, 23.4, 56.2), pin=(81.2, 105.1, 27.0, 6.3))


def lay(m, at=(95.0, 104.0), rim=31.0, slack=2.0):
    """A motor in the names of base/spec/params.py MOTOR (seen from the wheel's pin) -> laid into the card, its can out of the open side, not quite straight.
    Returns circles like MOTOR and "can": (x, y, height, across, direction, length)."""
    a = math.radians(90.0 + slack - m["can_dir_deg"])
    R = np.array([[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]])
    pin = np.array(at) - R @ (m["rim_dx"], m["rim_dy"])
    q = lambda x, y, below, d: (*(pin + R @ (x, y)), rim - below, d)
    o = dict(rim=q(m["rim_dx"], m["rim_dy"], 0, m["rim_d"]), rim_in=q(m["rim_dx"], m["rim_dy"], 0, m["rim_in_d"]))
    o.update({f"ear{i + 1}": q(x, y, 0, d) for i, (x, y, d) in enumerate(m["ears"])})
    o.update(wheel=q(0, 0, m["wheel_below_rim"], m["wheel_d"]), pin=q(0, 0, m["pin_below_rim"], m["pin_d"]))
    if m.get("crank"):
        c = math.radians(m.get("crank_at_deg", 200.0))                       # the wheel stopped somewhere
        o["crank"] = q(m["crank_r"] * math.cos(c), m["crank_r"] * math.sin(c), m["crank_below_rim"], m["crank_d"])
    d = math.radians(m["can_dir_deg"])
    u, n = np.array([math.cos(d), math.sin(d)]), np.array([-math.sin(d), math.cos(d)])
    c = pin + R @ (n * m["can_offset"] + u * (18.0 + 0.5 * (m["can_len"] + 18.0)))
    o["can"] = (*c, rim - 1.0, m["can_d"], 90.0 + slack, m["can_len"] + 18.0)
    return o


def motor_photo(fn, shot, card_scale=1.0, dots=None, motor=None, **how):
    """The card (printed card_scale times its size, dots = small errors of the holes) with the motor in it (MOTOR, or one from lay()). Returns the true
    edge pixels of every circle, and of the can's two long sides when the motor comes from lay()."""
    P, D = MP.pattern()
    mid = np.array([105.0, 90.0])
    real = lambda p: (np.asarray(p, float) - mid) * card_scale + mid
    P2 = real(P + (dots if dots is not None else 0))
    a, b = 210 + 9.5, 180 + 9.5
    s, tab = shot, float(shot.im[0, 0])
    edge = lambda x0, y0, x1, y1: real(np.concatenate([np.linspace(p, q, 60, False) for p, q in (((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0)))]))
    s.shadow(edge(-9.5, -9.5, a, b), 0, 1.2, 0.3, 0.6)
    for z in (0.0, 0.6, 1.2):
        s.fill(edge(-9.5, -9.5, a, b), z, 226)
    for z, c in ((1.2, 150), (0.0, tab)):                                   # the wall of the opening, then the table in it
        q = s.mask(edge(24.5, 24.5, 185.5, b + 1), 1.2)
        s.fill(edge(24.5, 24.5, 185.5, b + 1), z, c, q)
    for (x, y), d in zip(P2, D):
        top = s.mask(ring(x, y, d / 2 * card_scale, 90), 1.2)
        s.im[top > 0] = 140
        s.fill(ring(x, y, d / 2 * card_scale, 90), 0.0, tab, top)
    # the motor: can, gearbox with three ears, white wheel, pin. Its place is the true one, its edges are rounded
    M = dict(motor or MOTOR)
    cx, cy, ch, cd, cdeg, cl = M.pop("can", (104.0, 212.0, 30.0, 38.0, 90.0, 120.0))
    ears = sorted(n for n in M if n.startswith("ear"))
    can = lambda k: box(cx, cy, cd - 2 * k, cl, cdeg - 90.0)
    s.shadow(can(0), 0, ch, 0.45, 4)
    s.solid(can, 2, ch, 150, 80, 8.0)
    x, y, h, d = M["rim"]
    s.shadow(ring(x, y, d / 2), 0, h, 0.5, 4)
    s.solid(lambda k: ring(x, y, d / 2 - k), 0, h - 6, 120, 70)
    for n in ears:
        ex, ey, eh, ed = M[n]
        s.solid(lambda k: ring(ex, ey, 5.4 - k, 90), h - 6, eh, 172, 95, 0.5)
    s.solid(lambda k: ring(x, y, d / 2 - k), h - 6, h, 176, 85, 0.5)
    for n in ears:
        ex, ey, eh, ed = M[n]
        hole = s.mask(ring(ex, ey, ed / 2, 60), eh)
        s.im[hole > 0] = 60
        s.fill(ring(ex, ey, ed / 2, 60), 0, 35, hole)
    open_ = s.mask(ring(x, y, M["rim_in"][3] / 2), h)
    s.im[open_ > 0] = 92
    s.fill(ring(x, y, M["rim_in"][3] / 2), 14, 48, open_)
    wx, wy, wh, wd = M["wheel"]
    teeth = lambda t: -0.55 + 0.55 * np.cos(46 * t)                         # tips reach the size, roots 1.1 lower
    s.solid(lambda k: ring(wx, wy, wd / 2 - k, 1500, teeth), 15, wh, 236, 150, 0.2, open_)
    s.shadow(ring(x, y, d / 2), h, h, 0.0)
    px_, py_, ph, pd = M["pin"]
    s.shadow(ring(px_, py_, pd / 2, 90), wh, ph, 0.35, 0.8, open_)
    s.solid(lambda k: ring(px_, py_, pd / 2 - k, 90), wh, ph, 130, 60, 0.3)
    if "crank" in M:
        kx, ky, kh, kd = M["crank"]
        s.shadow(ring(kx, ky, kd / 2, 90), wh, kh, 0.35, 0.8, open_)
        s.solid(lambda k: ring(kx, ky, kd / 2 - k, 90), wh, kh, 138, 60, 0.3)
    s.finish(fn, **how)
    px = {n: s.px(ring(q[0], q[1], q[3] / 2, 72), q[2]) for n, q in M.items()}
    if motor:
        a = math.radians(cdeg)
        u, n = np.array([math.cos(a), math.sin(a)]), np.array([-math.sin(a), math.cos(a)])
        for k, t in (("can_edge_a", 0.5), ("can_edge_b", -0.5)):
            px[k] = s.px([np.array([cx, cy]) + n * t * cd + u * v * cl for v in (-0.05, 0.12)], 0.6 * M["rim"][2])
    return px


# ---------------------------------------------------------------------------------------------- small things on white paper, a ruler beside them
def things_scene(rng):
    """name -> (kind, x, y, deg, sizes). True sizes differ a little from the catalogue, so that nobody can guess them."""
    j = lambda s: rng.normal(0, s)
    return dict(bearing=dict(x=-62 + j(4), y=18 + j(4), od=47 + j(.1), hole=20 + j(.1), h=14.0),
                insert_lying=dict(x=0 + j(4), y=34 + j(3), deg=rng.uniform(0, 180), d=rng.choice([4.0, 4.2, 4.6, 5.0]) + j(.05), l=rng.choice([4.0, 5.0, 5.7]) + j(.05)),
                insert_standing=dict(x=24 + j(4), y=34 + j(3), d=rng.choice([4.0, 4.2, 4.6, 5.0]) + j(.05), h=5.0),
                screw_lying=dict(x=4 + j(3), y=4 + j(3), deg=rng.uniform(-30, 30), d=2.95 + j(.02), l=rng.choice([6.0, 8.0, 10.0]) + j(.1), head=5.5 + j(.05), k=3.0),
                board=dict(x=66 + j(4), y=18 + j(4), deg=rng.uniform(-15, 15), w=21.0 + j(.1), l=17.8 + j(.1), h=1.2))


def lying(s, x, y, deg, d, l, top, side, z_mid=None):
    """a round bar that lies on the paper: slices as wide as the circle is at that height"""
    r = d / 2
    zm = r if z_mid is None else z_mid
    for z in np.linspace(-r * 0.98, r * 0.98, 18):
        s.fill(box(x, y, l, 2 * math.sqrt(r * r - z * z), deg), zm + z, side + (top - side) * max(0.0, z / r))


def things_photo(fn, shot, sc, **how):
    """White A4 paper on a table, a steel ruler, the small things. Returns pixels a reader would point at (exact)."""
    s = shot
    s.shadow(box(0, 0, 297, 210), 0, 0.1, 0.2, 1.0)
    s.fill(box(0, 0, 297, 210), 0, 232)
    ry = -42.0
    s.shadow(box(0, ry, 215, 26), 0, 1.0, 0.35, 0.8)
    s.solid(lambda k: box(0, ry, 215, 26), 0, 1.0, 186, 110)
    for m in range(0, 201):                                                  # millimetre marks at its upper edge
        ln = 10 if m % 10 == 0 else 7 if m % 5 == 0 else 5
        s.fill(box(-100 + m, ry + 13 - ln / 2, 0.22, ln, n=3), 1.0, 40)
    q = sc["bearing"]
    c = lambda r, k=0: ring(q["x"], q["y"], r - k)
    s.shadow(c(q["od"] / 2), 0, q["h"], 0.5, 3)
    s.solid(lambda k: c(q["od"] / 2, k), 0, q["h"], 178, 95, 0.6)
    s.fill(c(q["od"] / 2 - 5.5), q["h"], 90)
    s.fill(c(q["hole"] / 2 + 4.0), q["h"], 178)
    m = s.mask(c(q["hole"] / 2 + 0.6), q["h"])
    s.im[m > 0] = 140
    m = s.mask(c(q["hole"] / 2), q["h"] - 0.6)
    s.im[m > 0] = 85
    s.fill(c(q["hole"] / 2), 0, 190, m)
    q = sc["insert_lying"]
    s.shadow(box(q["x"], q["y"], q["l"], q["d"], q["deg"]), 0, q["d"], 0.4, 1)
    lying(s, q["x"], q["y"], q["deg"], q["d"], q["l"], 170, 90)
    q = sc["insert_standing"]
    s.shadow(ring(q["x"], q["y"], q["d"] / 2, 90), 0, q["h"], 0.4, 1)
    s.solid(lambda k: ring(q["x"], q["y"], q["d"] / 2 - k, 90), 0, q["h"], 165, 85, 0.2)
    s.fill(ring(q["x"], q["y"], 1.5, 60), q["h"], 45)
    q = sc["screw_lying"]
    u = np.array([math.cos(math.radians(q["deg"])), math.sin(math.radians(q["deg"]))])
    s.shadow(box(q["x"], q["y"], q["l"] + q["k"], q["head"], q["deg"]), 0, q["head"] / 2, 0.35, 1)
    p = np.array([q["x"], q["y"]])
    lying(s, *(p + u * q["k"] / 2), q["deg"], q["d"], q["l"], 85, 40, q["head"] / 2)
    lying(s, *(p - u * q["l"] / 2), q["deg"], q["head"], q["k"], 80, 35)
    q = sc["board"]
    s.shadow(box(q["x"], q["y"], q["w"], q["l"], q["deg"]), 0, q["h"], 0.4, 0.8)
    s.solid(lambda k: box(q["x"], q["y"], q["w"], q["l"], q["deg"]), 0, q["h"], 48, 90)
    s.finish(fn, **how)
    t = {}
    q = sc["bearing"]
    t["bearing_od"] = s.px(ring(q["x"], q["y"], q["od"] / 2, 72), q["h"] - 0.3)
    t["bearing_hole"] = s.px(ring(q["x"], q["y"], q["hole"] / 2, 72), q["h"] - 0.3)
    q = sc["insert_standing"]
    t["insert_standing_d"] = s.px(ring(q["x"], q["y"], q["d"] / 2, 72), q["h"])
    ends = lambda x, y, deg, a, b: np.array([(x, y)]) + np.array([[-a / 2, 0], [a / 2, 0], [0, -b / 2], [0, b / 2]]) @ np.array([[math.cos(math.radians(deg)), math.sin(math.radians(deg))], [-math.sin(math.radians(deg)), math.cos(math.radians(deg))]])
    q = sc["insert_lying"]
    e = s.px(ends(q["x"], q["y"], q["deg"], q["l"], q["d"]), q["d"] / 2)
    t["insert_lying_l"], t["insert_lying_d"] = e[:2], e[2:]
    q = sc["screw_lying"]
    t["screw_all"] = s.px([p - u * (q["k"] + q["l"]) / 2, p + u * (q["k"] + q["l"]) / 2], q["head"] / 2)          # with its head
    n = np.array([-u[1], u[0]])
    t["screw_head"] = s.px([p - u * q["l"] / 2 - n * q["head"] / 2, p - u * q["l"] / 2 + n * q["head"] / 2], q["head"] / 2)
    q = sc["board"]
    e = s.px(ends(q["x"], q["y"], q["deg"], q["w"], q["l"]), q["h"])
    t["board_w"], t["board_l"] = e[:2], e[2:]
    t["paper"] = s.px([(-148.5, -105), (148.5, -105), (148.5, 105), (-148.5, 105)], 0.0)
    t["ruler"] = s.px([(-100, ry + 12.5), (100, ry + 12.5)], 1.0)
    return t


def things_truth(sc):
    """name -> (true mm, height of the edge that is seen over the paper)"""
    b, a, st, w, o = (sc[k] for k in ("bearing", "insert_lying", "insert_standing", "screw_lying", "board"))
    return dict(bearing_od=(b["od"], b["h"]), bearing_hole=(b["hole"], b["h"]), insert_standing_d=(st["d"], st["h"]), insert_lying_l=(a["l"], a["d"] / 2), insert_lying_d=(a["d"], a["d"] / 2),
                screw_all=(w["l"] + w["k"], w["head"] / 2), screw_head=(w["head"], w["head"] / 2), board_w=(o["w"], o["h"]), board_l=(o["l"], o["h"]))
