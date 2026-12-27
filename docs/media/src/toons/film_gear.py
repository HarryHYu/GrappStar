"""The two bought things that everybody can recognise: the webcam (Logitech MX Brio, 98 x 44 x 36 mm without its clip) and the video receiver
(RC832, 80 x 65 x 15 mm). Looked at: the maker's photos of the webcam (front, side), a shop photo and a photo of the open board of the receiver. No maker's logo.
  webcam(root)   the camera on the post, instead of the box of film_launch.Watch: same place, same axis, the glass of the lens at the same spot
  receiver(m)    instead of film_base.receiver (a D.Build, millimetres in the launcher's frame); cables(m, root) its yellow picture cable
  python film_gear.py OUTDIR     three stills: still_brio.jpg, still_rc832.jpg, still_gear.jpg (the whole launcher with both)"""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.dirname(HERE), HERE]
os.environ.setdefault("GS_REPO", os.path.abspath(os.path.join(HERE, "../../../..")))
import numpy as np
import gs_models as D, gs_mats as G, shots as SH

GZ = SH.GZ


# ------------------------------------------------------------------ webcam
def _bar(b, m, half, x0, x1, hz, r, c=1.6):
    """the body: a rounded square seen from the side, drawn out along y, the two ends with a small chamfer"""
    def ring(y, inset):
        out = []
        for cx, cz, a0 in ((x1 - r, hz - r, 0), (x0 + r, hz - r, 90), (x0 + r, -hz + r, 180), (x1 - r, -hz + r, 270)):
            for k in range(9):
                a = math.radians(a0 + k * 90 / 8); out.append((cx + (r - inset) * math.cos(a), y, cz + (r - inset) * math.sin(a)))
        return out
    R = [ring(-half, c), ring(-half + c, 0), ring(half - c, 0), ring(half, c)]; n = len(R[0]); v = np.array([p for q in R for p in q])
    faces = [[j * n + k, j * n + (k + 1) % n, (j + 1) * n + (k + 1) % n, (j + 1) * n + k] for j in range(len(R) - 1) for k in range(n)]
    faces += [list(range(n))[::-1], list(range((len(R) - 1) * n, len(R) * n))]
    b._add(v, faces, m)


def webcam_build():
    """the camera in its own frame: x forward, z up, millimetres. 0 is where film_launch.Watch had its 0: the ring's face at x = 19, the lens just behind"""
    P = G.plain; b = D.Build()
    alu = P("brio_alu", (0.135, 0.142, 0.155, 1), 0.34, 0.6, bev=0.0005, metal_=0.85); black = P("brio_black", (0.010, 0.010, 0.012, 1), 0.38, 0.5, bev=0.0004)
    soft = P("brio_soft", (0.022, 0.023, 0.026, 1), 0.55, 0.4, bev=0.0004); glass = P("brio_glass", (0.008, 0.012, 0.035, 1), 0.05, 0.9, coat=1.0, tex=0.0)
    iris = P("brio_iris", (0.015, 0.07, 0.075, 1), 0.12, 0.8, coat=1.0, tex=0.0); led = P("brio_led", (0.9, 0.93, 0.95, 1), 0.3, 0.4, emit=2.5)
    _bar(b, alu, 49.0, -19.0, 9.0, 18.5, 8.0)
    # the big ring: the collar that is turned to shut the lens, finely ribbed
    b.cyl((9.0, 0, 0), (11.0, 0, 0), 20.6, black, seg=64); b.cyl((11.0, 0, 0), (19.0, 0, 0), 21.4, soft, seg=64)
    for k in range(72):
        a = 2 * math.pi * k / 72; y, z = 21.5 * math.cos(a), 21.5 * math.sin(a); b.cyl((11.6, y, z), (17.8, y, z), 0.55, soft, seg=6)

    def torus(x, R, r, mat, n=64):
        for k in range(n):
            a0, a1 = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n; b.cyl((x, R * math.cos(a0), R * math.sin(a0)), (x, R * math.cos(a1), R * math.sin(a1)), r, mat, seg=8)
    torus(19.0, 20.6, 0.8, black); b.cyl((17.0, 0, 0), (18.6, 0, 0), 19.6, black, seg=64)      # the face of the lens barrel
    for R in (17.6, 15.9, 14.2): torus(18.65, R, 0.32, soft, 48)
    # the window with the lens in it
    b.box((18.4, -9.5, -6.8), (19.0, 9.5, 6.8), soft, 0.25); b.box((18.7, -8.7, -6.0), (19.15, 8.7, 6.0), black, 0.15)
    b.cyl((19.0, 0, 0), (19.8, 0, 0), 5.6, soft, r2=5.0); torus(19.8, 4.4, 0.5, black, 40)
    b.ball((19.0, 0, 0), 4.2, glass, (0.45, 1, 1)); b.ball((20.7, 0, 0), 1.7, iris, (0.25, 1, 1)); b.ball((21.0, 1.1, 1.2), 0.45, led, (0.3, 1, 1))
    # on the aluminium front: a slit for a microphone near each end, the small white light beside the ring
    for y in (-41.0, 41.0): b.box((8.7, y - 0.7, -4.2), (9.25, y + 0.7, 4.2), black, 0.5)
    b.box((8.8, 25.5, -0.8), (9.3, 33.0, 0.8), led, 0.5)
    # behind: the plug of its cable; below: the neck that stands on the post
    b.cyl((-19.0, 0, 0), (-27.0, 0, 0), 4.6, soft); b.cyl((-27.0, 0, 0), (-31.0, 0, 0), 3.0, soft)
    b.cyl((-6.0, 0, -18.0), (-6.0, 0, -23.0), 8.0, black); b.box((-15.5, -12.0, -20.2), (3.5, 12.0, -18.0), black, 0.8)
    return b


def webcam(root):
    """builds it where film_launch.Watch holds its camera (the object is called base_watch, as there) and returns the object; Watch.set(nod) moves it"""
    import film_launch as L
    o = webcam_build().make("base_watch", "BASE", root)
    o.matrix_basis = L.Watch.at(type("w", (), {"H": L.Watch.H})(), 0.0)
    return o


# ------------------------------------------------------------------ video receiver
RX = (64.0, 129.0, 75.0, 155.0, 15.0)                  # x0, x1, y0, y1 and height: the 80 mm run along y, the sockets face the computer (-y), the aerial stands at the far end
AV = (RX[0] + 7.5, 7.5)                                # the yellow plug in the socket AV OUT1: x, height above the deck
LEAN = math.radians(38)
SOCKETS = (7.5, 33.0, 57.0)                            # AV OUT1, AV OUT2, DC 12V: from the side at x0
STROKES = {"R": [(0, 0, 0, 2), (0, 2, 1, 2), (1, 2, 1, 1), (1, 1, 0, 1), (0, 1, 1, 0)], "C": [(1, 2, 0, 2), (0, 2, 0, 0), (0, 0, 1, 0)],
           "8": [(0, 0, 1, 0), (1, 0, 1, 2), (1, 2, 0, 2), (0, 2, 0, 0), (0, 1, 1, 1)], "3": [(0, 2, 1, 2), (1, 2, 1, 0), (1, 0, 0, 0), (0, 1, 1, 1)],
           "2": [(0, 2, 1, 2), (1, 2, 1, 1), (1, 1, 0, 1), (0, 1, 0, 0), (0, 0, 1, 0)], "H": [(0, 0, 0, 2), (1, 0, 1, 2), (0, 1, 1, 1)],
           "F": [(0, 0, 0, 2), (0, 2, 1, 2), (0, 1, 0.8, 1)]}


def _write(b, text, x, y, z, h, mat):
    """printed on the lid; reads from the side of the yellow plug: the letters run towards +x, their tops towards +y"""
    w = h * 0.5
    for k, c in enumerate(text):
        for u0, v0, u1, v1 in STROKES[c]:
            b.cyl((x + k * w * 1.55 + u0 * w, y + v0 * h / 2, z), (x + k * w * 1.55 + u1 * w, y + v1 * h / 2, z), h * 0.075, mat, seg=6)


def receiver(m):
    """the RC832: gun metal case; on top the window with the two red digits (band, channel) and two white buttons CH and FR; at one end two AV sockets
    and the 12 V socket; at the other the gold SMA socket with ONE aerial, standing up from its bend"""
    P = G.plain; b = D.Build(); x0, x1, y0, y1, hh = RX; z = GZ; top = z + hh; L = y1 - y0; W = x1 - x0
    case = P("rc_case", (0.085, 0.090, 0.100, 1), 0.40, 0.55, bev=0.0006, metal_=0.75); plate = P("rc_end", (0.055, 0.058, 0.064, 1), 0.36, 0.55, bev=0.0004, metal_=0.75)
    glass = P("rc_glass", (0.012, 0.004, 0.004, 1), 0.08, 0.8, coat=1.0, tex=0.0); red = P("rc_digit", (0.9, 0.04, 0.02, 1), 0.3, 0.3, emit=3.0)
    ink = P("rc_ink", (0.55, 0.57, 0.60, 1), 0.5, 0.3)
    b.box((x0, y0 + 1.6, z), (x1, y1 - 1.6, top), case, 1.6, 3)
    for ya, yb in ((y0, y0 + 1.6), (y1 - 1.6, y1)):
        b.box((x0 + 0.4, ya, z + 0.4), (x1 - 0.4, yb, top - 0.4), plate, 0.5)
    for x in (x0 + 3.0, x1 - 3.0):
        for zz in (z + 2.8, top - 2.8):
            b.cyl((x, y0 - 0.5, zz), (x, y0, zz), 1.5, m["tin"]); b.cyl((x, y1, zz), (x, y1 + 0.5, zz), 1.5, m["tin"])
    # the window: 0.47 of the length from the socket end, towards the side of the aerial
    cx, cy = x0 + 0.33 * W, y0 + 0.50 * L
    b.box((cx - 8.5, cy - 10.0, top - 0.2), (cx + 8.5, cy + 10.0, top + 0.35), glass, 0.3)
    seg = dict(a=(0, 2, 1, 2), b=(1, 2, 1, 1), c=(1, 1, 1, 0), d=(0, 0, 1, 0), e=(0, 0, 0, 1), f=(0, 1, 0, 2), g=(0, 1, 1, 1))
    for dy, lit in ((2.0, "bc"), (-7.6, "abged")):                                 # band 1, channel 2
        for s in lit:
            u0, v0, u1, v1 = seg[s]; b.cyl((cx - 2.4 + u0 * 4.8, cy + dy + v0 * 2.8, top + 0.42), (cx - 2.4 + u1 * 4.8, cy + dy + v1 * 2.8, top + 0.42), 0.42, red, seg=6)
    for f, name in ((0.40, "CH"), (0.58, "FR")):                                   # the two buttons
        bx, by = x0 + 0.75 * W, y0 + f * L
        b.cyl((bx, by, top - 0.2), (bx, by, top + 0.5), 5.2, plate); b.cyl((bx, by, top + 0.4), (bx, by, top + 2.6), 3.9, m["white"])
        _write(b, name, bx + 6.0, by - 2.0, top + 0.25, 4.0, ink)
    _write(b, "RC832", x0 + 9.0, y1 - 15.0, top + 0.25, 8.0, ink)
    # the sockets at the near end
    for k, dx in enumerate(SOCKETS):
        x = x0 + dx; r = 4.2 if k == 2 else 3.5
        b.cyl((x, y0 - 1.0, z + AV[1]), (x, y0 + 0.2, z + AV[1]), r, m["tin"] if k < 2 else m["black"]); b.cyl((x, y0 - 1.15, z + AV[1]), (x, y0 - 0.9, z + AV[1]), r * 0.55, m["ic"])
    # the plug of the picture cable, in AV OUT1
    b.cyl((AV[0], y0 - 3.0, z + AV[1]), (AV[0], y0 - 1.0, z + AV[1]), 2.0, m["tin"]); b.cyl((AV[0], y0 - 10.0, z + AV[1]), (AV[0], y0 - 3.0, z + AV[1]), 3.6, m["black"])
    b.cyl((AV[0], y0 - 5.6, z + AV[1]), (AV[0], y0 - 4.4, z + AV[1]), 3.8, m["yellow"])
    # SMA socket and the aerial: nut, bend, whip
    ax, az = x0 + 9.0, z + 7.5
    b.cyl((ax, y1, az), (ax, y1 + 2.0, az), 4.6, m["gold"], seg=6); b.cyl((ax, y1 + 2.0, az), (ax, y1 + 8.0, az), 3.1, m["gold"])
    for k in range(5): b.cyl((ax, y1 + 2.6 + k * 1.1, az), (ax, y1 + 3.1 + k * 1.1, az), 3.35, m["gold"])
    b.cyl((ax, y1 + 8.0, az), (ax, y1 + 17.0, az), 4.7, m["black"], seg=16)
    for k in range(14):
        a = 2 * math.pi * k / 14; dx, dz = 4.7 * math.cos(a), 4.7 * math.sin(a); b.cyl((ax + dx, y1 + 9.0, az + dz), (ax + dx, y1 + 16.0, az + dz), 0.5, m["black"], seg=5)
    ky = y1 + 21.0
    b.cyl((ax, y1 + 17.0, az), (ax, ky, az), 4.0, m["black"]); b.cyl((ax - 4.6, ky, az), (ax + 4.6, ky, az), 3.6, m["black"])
    at_ = lambda d: (ax + d * math.sin(LEAN), ky, az + d * math.cos(LEAN))                  # the whip leans forward at its bend: upright it would stand in the launcher's left side plate
    b.cyl(at_(0.0), at_(30.0), 4.3, m["black"], r2=4.6); b.cyl(at_(30.0), at_(96.0), 4.6, m["black"], r2=3.7); b.ball(at_(96.0), 3.7, m["black"])
    return b


def cable_points():
    """the yellow cable from the computer's socket to the plug: the same way as before up to the deck, then to AV OUT1"""
    z = GZ; x, h = AV; y = RX[2]
    return [(48.4, 22, -153.7), (56, 22, -153.7), (63, 22.5, -156.5), (68, 26, -165.5), (71, 34, z + 3.0), (73, 45, z + 2.7), (72, 54, z + 3.2), (x, y - 16, z + h - 0.4), (x, y - 9.5, z + h)]


def cables(m, root):
    """-> [the yellow cable, its black plug in the computer], named as film_base names them"""
    import film_base as B
    pts, end = cable_points(), [(48.4, 22, -153.7), (52, 22, -153.7), (56, 22, -153.7)]
    if not os.path.exists(B.JETSON):        # our own drawing of the computer has its USB sockets 18 mm further to the right as seen from in front: the plug goes there, not into its Ethernet socket
        pts = [(48.4, 4, -153.7), (56, 4.5, -153.7), (63, 8, -156.5), (68, 16, -165.5), (71, 30, GZ + 3.0)] + pts[5:]
        end = [(48.4, 4, -153.7), (52, 4, -153.7), (56, 4, -153.7)]
    return [B.wire("el_av", pts, 2.0, m["yellow"], root), B.wire("el_av_end", end, 3.1, m["black"], root)]


# ------------------------------------------------------------------ the stills
def stills(out):
    import bpy, gs_env as E, gs_render as Rr, film_base as B, film_launch as L
    from mathutils import Vector
    B.MAKERS["receiver"] = receiver
    plain_wire = B.wire
    B.wire = lambda name, pts, r, mat, parent: plain_wire(name, cable_points() if name == "el_av" else pts, r, mat, parent)

    def scene(cam_at, to, lens, name, what):
        Rr.clean(); G.MATS.clear(); Rr.setup(1280, 720, 48, noise=0.03, exposure=0.0, look="AgX - Medium High Contrast")
        import toon as K; K._m.clear()
        root = bpy.data.objects.new("root", None); bpy.context.scene.collection.objects.link(root)
        if what == "brio":
            webcam_build().make("base_watch", "BASE", root); floor = -60.0
        elif what == "rc":
            m = B._mats(); receiver(m).make("el_receiver", "BASE", root); floor = GZ
        else:
            la = D.Launcher(SH.DATA, jetson=False); root = la.root
            for n in B.REPLACED:
                o = bpy.data.objects.get("base_" + n)
                if o: o.hide_render = True
            B.electronics(root); w = L.Watch(root); bpy.data.objects.remove(w.o); webcam(root); floor = GZ - B.UNDER
        t = Vector(to)
        E.world((0.55, 0.60, 0.68), 0.75)
        d = (Vector(cam_at) - t).length
        E.area("key", t + Vector((d * 0.9, -d * 0.5, d * 1.2)), t, d * 0.8, 16.0 * (d / 0.5) ** 2); E.area("fill", t + Vector((d * 0.2, d * 1.0, d * 0.5)), t, d, 6.0 * (d / 0.5) ** 2, (0.82, 0.89, 1)); E.area("edge", t + Vector((-d, -d * 0.3, d * 0.7)), t, d * 0.5, 9.0 * (d / 0.5) ** 2)
        D.Build().box((-900, -800, floor - 8), (800, 900, floor), G.pla("table", "#8c8f94", 0.55), 1).make("floor", "ENV")
        cam = E.camera(cam_at, to, lens); cam.data.clip_start = 0.005; bpy.context.scene.camera = cam
        bpy.context.scene.render.filepath = os.path.join(out, name); bpy.ops.render.render(write_still=True)
    scene((0.21, 0.095, 0.060), (-0.004, 0.0, -0.004), 75, "still_brio.png", "brio")
    scene((0.305, -0.200, 0.010), (0.096, 0.130, -0.122), 56, "still_rc832.png", "rc")
    scene((0.80, 0.66, 0.30), (-0.015, 0.045, -0.035), 62, "still_gear.png", "all")
    from PIL import Image
    for n in ("still_brio", "still_rc832", "still_gear"):
        Image.open(os.path.join(out, n + ".png")).convert("RGB").save(os.path.join(out, n + ".jpg"), quality=92); os.remove(os.path.join(out, n + ".png"))


if __name__ == "__main__": stills(os.path.abspath(sys.argv[1]))
