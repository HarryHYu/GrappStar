"""The second half of the build: bu2c_launcher (the launcher clicks together, then its electronics) and bu3c_drop (it drops onto the big rover).
Built on film_build.py: its take(), its clock (0 = the drop of the song, at(n) = beat n), its camera. Here: the electronics that our launcher model does not have, and the plan of these two shots, beats 24 to 50.
Sizes as in base/spec/ASSUMPTIONS.md (Jetson 103 x 90.5 x 35, control board 63 x 25.4, motor driver 50 x 50 with a 22 mm cooler) and docs/build/SYSTEM_ELECTRICAL.md. Webcam and video receiver: film_gear.py.
The main computer is NVIDIA's own model, if it is on this machine (~/gs_render/private/jetson.npz, or $GS_JETSON): their file must not be in this repository, so without it a hand-built stand-in of the same size is used.
All in millimetres in the launcher's own frame: x forward, z up, -173 is the top of the rover's deck (shots.GZ).
  python film_base.py OUT.png      a still of the launcher with the electronics, to look at"""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.dirname(HERE), HERE]
os.environ.setdefault("GS_REPO", os.path.abspath(os.path.join(HERE, "../../../..")))
from film_build import *
import film_gear

GZ = SH.GZ
# what the launcher's own model draws of these things, to be left out when the ones here are used
REPLACED = ("base_jetson", "frame_pcb_esp32", "frame_pcb_bts7960")


def _mats():
    P = G.plain
    return dict(green=G.M("pcb_green"), blue=G.M("pcb_blue"), ic=G.M("ic"), gold=G.M("gold"), tin=G.M("tin"), black=G.M("black"),
                alu=P("el_alu", (0.55, 0.57, 0.60, 1), 0.32, 0.6, metal_=0.9), cool=P("el_cool", (0.016, 0.016, 0.018, 1), 0.34, 0.6, metal_=0.6),
                term=P("el_term", "#1f7a3a", 0.4), cap=P("el_cap", "#1b3f9e", 0.3, coat=0.3), white=P("el_white", "#e8e8e4", 0.4),
                wrap=P("el_wrap", (0.022, 0.024, 0.028, 1), 0.45, 0.3), plate=P("el_plate", (0.040, 0.043, 0.049, 1), 0.50, 0.45, coat=0.05), label=P("el_label", "#e9b200", 0.35), red=P("el_red", "#c4140c", 0.35),
                yellow=P("el_yellow", "#f0b000", 0.35), case=P("el_case", (0.030, 0.032, 0.036, 1), 0.36, 0.55, metal_=0.4))


JETSON = os.environ.get("GS_JETSON", os.path.expanduser("~/gs_render/private/jetson.npz"))
class Real:
    """NVIDIA's own model of the board, painted like the real one (black board, black cooler, bright sockets)"""
    def __init__(s, m):
        P = G.plain; s.q = np.load(JETSON); L = dict(plastic=P("jt_plastic", (0.014, 0.014, 0.016, 1), 0.50, 0.45), cooler=P("jt_cooler", (0.050, 0.052, 0.057, 1), 0.40, 0.6, metal_=0.75, bev=0.0003), pcb=P("jt_pcb", (0.012, 0.013, 0.016, 1), 0.34, 0.55, coat=0.35, bev=0.0001), tin=P("jt_tin", (0.66, 0.67, 0.69, 1), 0.24, 0.6, metal_=0.95, bev=0.0002), gold=P("jt_gold", (0.62, 0.45, 0.18, 1), 0.28, 0.6, metal_=0.95, bev=0.0001),
            ic=P("jt_ic", (0.020, 0.020, 0.023, 1), 0.42, 0.5, bev=0.0001), brown=P("jt_brown", (0.30, 0.19, 0.10, 1), 0.45, bev=0.0001), white=P("jt_white", (0.78, 0.78, 0.76, 1), 0.45, bev=0.0002), steel=P("jt_steel", (0.42, 0.42, 0.43, 1), 0.33, 0.6, metal_=0.95, bev=0.0001), logo=P("jt_logo", (0.115, 0.118, 0.125, 1), 0.36, 0.6, metal_=0.5, bev=0.0), fan=P("jt_fan", (0.016, 0.016, 0.018, 1), 0.44, 0.5, bev=0.0003)); s.m = [L[str(k)] for k in s.q["mats"]]
    def make(s, name, col, parent=None, matrix=None): return D.obj(name, D.mesh(name, s.q["v"] * D.MM, s.q["f"], s.m, s.q["m"], smooth=32), col, parent, matrix)


def computer(m):
    if os.path.exists(JETSON): return Real(m)
    return stand_in(m)


def stand_in(m):
    """main computer, drawn by us from what public pictures of the Jetson Orin Nano developer kit show: black plate under it, dark board, a tall black finned cooler with a fan sunk into its top,
    a row of silver sockets at the front edge (power, DisplayPort, 4 x USB, Ethernet, USB-C), black pin strips. No logo. 90.5 x 103 x 35.5, the place and height of the real one"""
    P = G.plain; b = D.Build(); x0, x1, y0, y1, z = -43.2, 47.3, -55.0, 48.0, -165.0
    black = P("cp_plastic", (0.012, 0.012, 0.014, 1), 0.50, 0.45); pcb = P("cp_pcb", (0.008, 0.019, 0.015, 1), 0.34, 0.55, coat=0.35, bev=0.0001)
    cool = P("cp_cooler", (0.030, 0.032, 0.036, 1), 0.38, 0.6, metal_=0.7, bev=0.0002); steel = P("cp_steel", (0.55, 0.56, 0.58, 1), 0.28, 0.6, metal_=0.95, bev=0.0002)
    hole = P("cp_hole", (0.004, 0.004, 0.005, 1), 0.60, 0.2); blue = P("cp_usb", (0.010, 0.040, 0.200, 1), 0.40, 0.5)
    b.box((x0 + 1, y0 + 1, z), (x1 - 1, y1 - 1, z + 3.0), black, 1.2)                                       # the plate it stands on, and its four posts
    for x in (x0 + 5, x1 - 5):
        for y in (y0 + 5, y1 - 5): b.cyl((x, y, z + 2.8), (x, y, z + 6), 3.2, black)
    b.box((x0, y0, z + 6), (x1, y1, z + 7.8), pcb, 0.5)
    top = z + 7.8
    for x in (x0 + 5, x1 - 5):
        for y in (y0 + 4, y1 - 4): b.cyl((x, y, top), (x, y, top + 1.0), 2.4, steel, seg=20)

    hx0, hx1, hy0, hy1 = x0 + 10.0, x0 + 70.0, y0 + 10.0, y1 - 12.0                                         # the module and its cooler
    b.box((hx0 + 3, hy0 + 4, top), (hx1 - 2, hy1 - 4, top + 3.0), black, 0.4)
    b.box((hx0 + 1, hy0 + 2, top + 3.0), (hx1 - 1, hy1 - 2, top + 4.4), pcb, 0.2)
    b.box((hx0, hy0, top + 4.4), (hx1, hy1, top + 9.0), cool, 0.8)
    cx, cy, R = (hx0 + hx1) / 2, (hy0 + hy1) / 2, 24.0                                                      # the fan's middle and the radius of its well
    n = 22; pitch = (hy1 - hy0 - 1.1) / (n - 1)
    for k in range(n):                                                                                      # thin fins, cut down where the fan sits
        y = hy0 + k * pitch; d = abs(y + 0.55 - cy)
        if d >= R: b.box((hx0, y, top + 9), (hx1, y + 1.1, top + 26), cool, 0.25)
        else:
            w = math.sqrt(R * R - d * d)
            b.box((hx0, y, top + 9), (cx - w, y + 1.1, top + 26), cool, 0.25); b.box((cx + w, y, top + 9), (hx1, y + 1.1, top + 26), cool, 0.25)
    b.cyl((cx, cy, top + 9), (cx, cy, top + 16), R - 0.5, hole, seg=48)
    for k in range(56):                                                                                     # the rim of the well
        p, q = [(cx + (R - 0.2) * math.cos(2 * math.pi * i / 56), cy + (R - 0.2) * math.sin(2 * math.pi * i / 56), top + 26.0) for i in (k, k + 1)]
        b.cyl(p, q, 1.0, black, seg=10)
    for k in range(11):                                                                                     # the blades: thin, curved, set on a slant
        v = []
        for i in range(9):
            t = i / 8; r = 8.5 + 14.0 * t; a = 2 * math.pi * k / 11 + 0.75 * t ** 1.5; c = 0.34 + 0.08 * t
            for q, h in ((a, 25.0), (a + c / 2, 23.6), (a + c, 21.0)): v.append((cx + r * math.cos(q), cy + r * math.sin(q), top + h))
        b._add(v, [(3 * i + j, 3 * i + j + 3, 3 * i + j + 4, 3 * i + j + 1) for i in range(8) for j in range(2)], black)
    b.cyl((cx, cy, top + 16), (cx, cy, top + 26.6), 9.0, black, seg=40); b.cyl((cx, cy, top + 26.6), (cx, cy, top + 27.0), 7.0, black, seg=40)
    for x in (hx0 + 4, hx1 - 4):                                                                            # screws of the cooler
        for y in (hy0 + 3.5, hy1 - 3.5): b.cyl((x, y, top + 26), (x, y, top + 27.0), 2.2, steel, seg=16); b.cyl((x, y, top + 27.0), (x, y, top + 27.2), 1.0, hole, seg=10)

    f = x1 + 1.0                                                                                            # the sockets at the front edge
    def shell(y, w, depth, h): b.box((x1 - depth, y, top), (f, y + w, top + h), steel, 0.6)
    def mouth(y, w, za, zb, mat=hole): b.box((f - 0.05, y, top + za), (f + 0.25, y + w, top + zb), mat, 0.1)
    y = y0 + 4.0                                                                                            # DC power: black, with a round hole and its pin
    b.box((x1 - 13, y, top), (f, y + 9.5, top + 11), black, 0.6); b.cyl((f - 0.1, y + 4.75, top + 6), (f + 0.2, y + 4.75, top + 6), 3.2, hole, seg=24); b.cyl((f, y + 4.75, top + 6), (f + 0.3, y + 4.75, top + 6), 1.0, steel, seg=12)
    y = y0 + 16.5; shell(y, 17.0, 14, 7.5); mouth(y + 1.2, 14.6, 1.5, 6.2); mouth(y + 2.5, 12.0, 3.2, 4.2, black)          # DisplayPort
    for y in (y0 + 36.5, y0 + 51.5):                                                                        # two pairs of USB
        shell(y, 14.2, 18, 16.0)
        for za in (1.6, 9.0): mouth(y + 1.0, 12.2, za, za + 5.4); mouth(y + 2.0, 10.2, za + 2.9, za + 4.6, blue)
    y = y0 + 69.0; shell(y, 16.0, 21, 13.5); mouth(y + 2.2, 11.6, 2.0, 9.5); mouth(y + 5.0, 6.0, 9.4, 11.0)                 # Ethernet
    for k in range(8): b.box((f + 0.2, y + 3.6 + 1.2 * k, top + 7.6), (f + 0.3, y + 4.2 + 1.2 * k, top + 9.3), m["gold"], 0.05)
    y = y0 + 89.0; shell(y, 9.2, 8, 3.4); mouth(y + 0.9, 7.4, 0.8, 2.6); mouth(y + 2.0, 5.2, 1.5, 1.9, black)              # USB-C

    def pins(xa, ya, nx, ny):                                                                               # a black strip with gold pins
        b.box((xa - 1.27, ya - 1.27, top), (xa + 2.54 * (nx - 1) + 1.27, ya + 2.54 * (ny - 1) + 1.27, top + 2.5), black, 0.15)
        for i in range(nx):
            for j in range(ny):
                x, y = xa + 2.54 * i, ya + 2.54 * j; b.box((x - 0.32, y - 0.32, top + 2.4), (x + 0.32, y + 0.32, top + 8.5), m["gold"], 0.1)
    pins(x0 + 3.0, y0 + 22.0, 2, 20); pins(x0 + 16.0, y1 - 4.0, 12, 1)
    for x, y, w, h, t, mat in ((x0 + 74, y0 + 12, 6, 6, 1.2, "ic"), (x0 + 73, y0 + 27, 4, 7, 2.6, "ic"), (x0 + 74, y0 + 82, 5, 5, 1.0, "ic"), (x0 + 50, y1 - 8, 7, 5, 1.4, "ic"),   # parts on the board
                             (x0 + 62, y1 - 7, 3, 3, 3.0, "alu"), (x0 + 20, y0 + 3, 14, 4, 2.6, "white"), (x0 + 42, y0 + 3, 8, 4, 2.6, "white")):
        b.box((x, y, top), (x + w, y + h, top + t), m[mat], 0.2)
    for k in range(14): b.box((x0 + 12 + 4.6 * k, y1 - 10.5, top), (x0 + 13.6 + 4.6 * k, y1 - 9.6, top + 0.6), m["tin"] if k % 3 else m["ic"], 0.05)
    return b


def control(m):
    """control board (the ESP32 board): small board, metal can of the radio part, two USB sockets, two rows of pins"""
    b = D.Build(); x0, x1, y0, y1, z = -178.0, -115.0, 145.6, 171.0, -143.5
    b.box((x0, y0, z + 4), (x1, y1, z + 5.6), m["green"], 0.4); top = z + 5.6
    b.box((x0 + 2, y0 + 4, top), (x0 + 27, y1 - 4, top + 3.2), m["alu"], 0.6)
    b.box((x0 + 0.4, y0 + 4, top), (x0 + 2, y1 - 4, top + 0.8), m["ic"], 0.1)
    for y in (y0 + 3.5, y1 - 12.5): b.box((x1 - 7.5, y, top), (x1 + 1, y + 9, top + 3.4), m["tin"], 0.9)
    b.box((x0 + 36, y0 + 8, top), (x0 + 43, y0 + 15, top + 1.4), m["ic"], 0.15); b.box((x0 + 46, y0 + 13, top), (x0 + 50, y0 + 18, top + 1.2), m["ic"], 0.15)
    for x in (x0 + 36, x0 + 46): b.box((x, y1 - 8, top), (x + 4, y1 - 5, top + 1.6), m["white"], 0.3)
    for y in (y0 + 1.6, y1 - 1.6):
        b.box((x0 + 6, y - 1.3, z + 1.6), (x1 - 8, y + 1.3, z + 4), m["black"], 0.15)
        for k in range(19):
            x = x0 + 8 + 2.54 * k
            b.box((x - 0.35, y - 0.35, z - 1), (x + 0.35, y + 0.35, top + 1.2), m["gold"], 0.1)
    return b


def driver(m):
    """motor driver (BTS7960 board): blue board, black ribbed cooler, green screw terminals, two capacitors, pins"""
    b = D.Build(); x0, x1, y0, y1, z = -119.5, -70.1, 74.0, 124.0, -160.0
    b.box((x0, y0, z + 2), (x1, y1, z + 3.8), m["blue"], 0.5); top = z + 3.8
    b.box((x0 + 1, y0 + 5, top), (x0 + 25, y1 - 5, top + 5), m["cool"], 0.5)
    for k in range(9):
        y = y0 + 5 + k * (y1 - y0 - 11.6) / 8
        b.box((x0 + 1, y, top + 5), (x0 + 25, y + 1.6, top + 27), m["cool"], 0.3)
    for y in (y0 + 6, y0 + 28):                                                    # terminals with their screws
        b.box((x1 - 9.5, y, top), (x1 - 0.5, y + 16, top + 11), m["term"], 0.6)
        for q in (y + 4, y + 12): b.cyl((x1 - 5, q, top + 11), (x1 - 5, q, top + 11.8), 2.6, m["tin"]); b.box((x1 - 7.4, q - 0.4, top + 11.6), (x1 - 2.6, q + 0.4, top + 12), m["black"], 0.05)
    for y in (y0 + 16, y0 + 34): b.cyl((x0 + 33, y, top), (x0 + 33, y, top + 13), 5.0, m["alu"]); b.cyl((x0 + 33, y, top + 13), (x0 + 33, y, top + 13.4), 5.05, m["cap"])
    for k in range(8):
        y = y0 + 16 + 2.54 * k
        b.box((x0 + 41.6, y - 0.35, top), (x0 + 42.3, y + 0.35, top + 8), m["gold"], 0.1)
    b.box((x0 + 40.7, y0 + 14.6, top), (x0 + 43.2, y0 + 35.3, top + 2.4), m["black"], 0.1)
    return b


AV = film_gear.AV                                                                  # the picture plug of the receiver: x, height above the deck
BAT = (-168.0, -30.0, 196.5, 242.5)                                               # x0, x1, y0, y1 of the battery: flat beside the launcher's plate, touching it
UNDER = 3.0                                                                        # thickness of the thin plate under everything (mm)
BASE = (-190.0, 148.0, -90.0, 250.0)                                               # x0, x1, y0, y1 of that plate: the launcher's plate, receiver, camera post and battery stand on it


def battery(m):
    """battery: the 3-cell pack in a dark grey wrap, lying flat along the plate, with a small yellow plug at its rear end"""
    b = D.Build(); x0, x1, y0, y1 = BAT; z = GZ
    b.box((x0, y0, z), (x1, y1, z + 35), m["wrap"], 4.0, 3)
    b.box((x0 + 30, y0 + 7, z + 34.6), (x1 - 24, y1 - 7, z + 35.4), m["case"], 0.2)
    b.box((x0 - 2, y0 + 3, z + 6), (x0 + 2, y1 - 3, z + 30), m["black"], 1.0)
    b.box((x0 - 16, y1 - 15, z), (x0 - 2, y1 - 1, z + 11), m["yellow"], 1.2)
    return b


def base(m):
    """one thin plate, the colour of the rover's deck, under everything"""
    b = D.Build(); x0, x1, y0, y1 = BASE; b.box((x0, y0, GZ - UNDER), (x1, y1, GZ), m["plate"], 1.0); return b


def wire(name, pts, r, mat, parent):
    p = D.smooth_path(np.array(pts, float), 10); v, f = D.tube(p, r, 10)
    return D.obj(name, D.mesh(name, v * D.MM, f, mat, smooth=80), "BASE", parent)


MAKERS = dict(computer=computer, control=control, driver=driver, receiver=film_gear.receiver, battery=battery, base=base)


def electronics(root):
    """builds them all as children of the launcher's root -> {name: [objects]}; each list moves as one part"""
    m = _mats(); out = {k: [f(m).make("el_" + k, "BASE", root)] for k, f in MAKERS.items()}
    x0, x1, y0, y1 = BAT; z = GZ
    for name, c, d in (("el_red", m["red"], 0), ("el_blk", m["black"], 6)):              # short cable from the plug up into the box
        out["battery"].append(wire(name, [(x0 - 9, y1 - 11 + d, z + 10), (x0 - 16 - d, y1 - 14, z + 30), (x0 - 16 - d, y0 + 10, z + 40), (x0 - 8 - d, 190, z + 34)], 2.4, c, root))
    out["receiver"] += film_gear.cables(m, root)                    # the yellow picture cable, along the deck. It touches nothing on its way: check_wires.py
    return out


def dress(L, up=0.0):
    """for the scenes after the build: puts on the launcher what it carries at the end of bu2c (box with lid is the model's own; main computer, the boards in the box, receiver with its cable,
    battery with its leads, the thin plate under it all), everything a child of L.root, and takes away the model's three stand-ins so that nothing is there twice. Call it once, after D.Launcher(...)"""
    for n in REPLACED:
        o = L.O.pop(n, None)
        if o: bpy.data.objects.remove(o)
    out = electronics(L.root)
    for o in out["receiver"] + out["battery"]: o.location.z = up / 1000                    # up (mm): where a scene holds the rover a little high, what stands beside the launcher goes up with its deck
    out["base"][0].location.z = (up + 1.0) / 1000                                          # here the machine stands right on the deck: the plate 1 mm up, so that it is not inside it
    return out


def still(q, w=1280, h=720, cam_at=(0.42, -0.34, 0.36), to=(-0.07, 0.045, -0.14), lens=62):
    import bpy, gs_render as Rr, gs_env as E
    Rr.clean(); Rr.setup(w, h, 8, noise=0.1, exposure=0.0, look="AgX - Medium High Contrast")
    L = D.Launcher(SH.DATA, jetson=False)
    for n in REPLACED:
        o = bpy.data.objects.get("base_" + n)
        if o: o.hide_render = True
    electronics(L.root)
    E.world((0.5, 0.55, 0.62), 0.7); E.sun_sky(200, 40, 3.0) if False else None
    E.area("key", (0.6, -0.5, 0.8), (-0.07, 0.04, -0.14), 0.5, 14.0); E.area("fill", (-0.7, 0.6, 0.5), (-0.07, 0.04, -0.14), 0.7, 6.0, (0.8, 0.88, 1))
    D.Build().box((-600, -500, GZ - 8), (500, 600, GZ), G.pla("deck", "#3a3d42", 0.5), 1).make("floor", "ENV")
    cam = E.camera(cam_at, to, lens); bpy.context.scene.camera = cam
    bpy.context.scene.render.filepath = q; bpy.ops.render.render(write_still=True)



# ------------------------------------------------------------------ the two shots: what comes when. at(n) = beat n
DOWN = at(32)                                                        # the launcher's body is set down on its plate
FALL = LAND - 0.5; HIT = LAND                                       # it falls half a second (that is what 1.62 m/s2 does with 20 cm); the song holds its breath meanwhile and comes back on this hit


def extra(L, lo):
    """the three stand-ins of the launcher's model give way to the electronics here"""
    for n in REPLACED:
        for o in lo.pop(n, []): bpy.data.objects.remove(o)
    return {"el_" + k: v for k, v in electronics(L.root).items()}


def plan_launcher(ids, group):
    """beats 25 to 43, four to a bar, as in film_build.plan_dart: small things on 1, 2, 3, a big one on 4; screws, pins and clips half a beat later. 24: the dart whirls over to the rail; 32: the body is set down (DOWN); 36: the mechanism makes room; 44: it is back; 47: the dart slides in (DART_IN)"""
    P = Part; X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1); k = lambda *pre: sorted(i for i in ids if i.startswith(pre)); t = at; side = lambda y: [i for i in k("s:rail screw") if i.endswith(f"side {y}")]; coil = lambda *q: [i for a in q for i in k(f"launch_spring_{a}") + [f"coil_{a}"]]
    f = np.array(group("launch way")); al = lambda d: tuple(f * d)
    dg = lambda az, el, n=60.0: (n * math.cos(math.radians(az)) * math.cos(math.radians(el)), n * math.sin(math.radians(az)) * math.cos(math.radians(el)), n * math.sin(math.radians(el)))
    gear = list(group("motor unit")) + ["motor_disc_screws", "motor_shear_pins"]
    return [
        P("plate", ["el_base", "frame_deck_1", "frame_deck_2"] + k("i:foot", "i:stand", "i:motor"), t(25), [(0, 0, -60)], 0.75, (-0.3, -0.95), (Z, 70), 20),
        P("side R", ["launch_side_r"], t(26), [(0, -90, 0)], 0.9, (0.9, 0.4), (Y, 80), 25), P("rails", group("rear rail") + group("front rail"), t(27), [(0, 110, 0)], 1.1, (0.4, 0.95), (Y, -70), 25, True),
        P("big gear", group("big gear"), t(28), [(0, 90, -40), (0, 0, -40)], 1.0, (-0.9, 0.7), (Y, 160), 30), P("gear axle", group("gear axle") + k("s:gear axle"), t(29), [(0, -110, 0)], 0.9, (0.8, -0.3), (Y, 200), 25),
        P("drive gear", group("drive gear"), t(28.5), [(0, 90, -40), (0, 0, -40)], 0.95, (0.9, 0.7), (Y, 160), 30), P("sleeve", ["launch_sleeve"], t(29.5), [(0, -130, 0)], 0.75, (-0.8, -0.3), (Y, 90), 25), P("rings", ["launch_spacer_big", "launch_spacer_drive"], t(28.8), [(0, 60, 0)], 0.75, (-0.9, 0.3), (Y, 90), 25),
        P("side L", ["launch_side_l"], t(29), [(0, 120, 0)], 1.0, (0.6, 0.95), (Y, 80), 25), P("rail screws R", side("-1"), t(26.5), [(0, -60, 0)], 0.7, (0.7, 0.1), (Y, 0), 20, turns=2), P("rail screws L", side("1"), t(29.5), [(0, 60, 0)], 0.7, (0.7, 0.9), (Y, 0), 20, turns=2),
        P("bumper L", ["launch_bumper_l"], t(30), [(-58, 60, -39.1), (-58, 0, -39.1)], 0.68, (-0.95, 0.1), (Y, 60), 25), P("bumper R", ["launch_bumper_r"], t(29.5), [(-58, -60, -39.1), (-58, 0, -39.1)], 0.8, (-0.7, -0.6), (Y, 60), 25), P("bumper screw L", ["s:bumper side +1"], t(30.5), [(0, 45, 0)], 0.6, (0.6, 0.9), (Y, 0), 20, turns=2), P("bumper screw R", ["s:bumper side -1"], t(30), [(0, -45, 0)], 0.6, (0.7, 0.1), (Y, 0), 20, turns=2),
        P("sled", group("sled with yoke"), t(30), [al(-1.7)], 1.1, (-0.95, -0.2), (X, 40), 60),
        P("last screws", k("s:launcher foot"), t(32.5), [(60, 0, 50), (0, 0, 50)], 0.6, (0.5, 0.9), (Z, 0), 20, turns=2),
        P("spring 1", coil("r"), t(31), [dg(195, 45)], 1.1, (0.8, 0.4), (Y, 50), 25), P("springs", coil("l"), t(31), [dg(165, 45)], 1.1, (0.5, 0.95), (Y, -50), 25), P("spring 3", coil("m"), t(31), [dg(195, 45)], 1.1, (0.85, 0.7), (Y, 60), 25, True),
        P("pins R", k("launch_pin_gate_r", "launch_pin_yoke_r"), t(31), [(0, -110, 0)], 0.8, (0.9, 0.2), (Y, 90), 25), P("pins L", k("launch_pin_gate_l", "launch_pin_yoke_l"), t(31), [(0, 110, 0)], 0.8, (0.9, 0.9), (Y, 90), 25), P("pin screws", k("s:spring pin"), t(31.5), [(-25.2, 0, 37.3)], 0.6, (0.8, 0.8), (Z, 0), 15, turns=2),
        # motor, gears, drum
        P("winch", group("winch") + group("square blocks") + ["winch_line_pack"] + k("s:winch frame"), t(33), [(-74.6, 0, -50.3)], 0.62, (-0.95, -0.4), (Y, 150), 30),
        P("stand", ["winch_bracket"], t(33), [(0, -110, 4), (0, 0, 4)], 0.62, (0.3, -0.95), (Y, 70), 25), P("lever 1", group("left: dart"), t(33), [dg(150, 15)], 0.62, (-0.3, 0.9), (Y, 70), 25), P("lever 2", group("right: sled"), t(33), [dg(210, 15)], 0.62, (0.4, -0.8), (Y, 70), 25),
        P("stand screws", k("s:gear stand"), t(33.5), [(0, -60, 45), (0, 0, 45)], 0.6, (-0.6, 0.5), (Z, 0), 20, turns=2),
        P("winch gear", ["winch_gear", "s:winch gear hub"], t(34), [(0, -70, 0)], 1.0, (-0.9, 0.2), (Y, 180), 25), P("gears", [f"winch_idler_{n}" for n in (1, 2, 3)], t(34), [(0, -70, 0)], 1.0, (-0.7, 0.8), (Y, 200), 25), P("bar", ["winch_idler_bar"] + k("s:gear bar"), t(34.5), [(0, -75, 75), (0, -28, 0)], 0.9, (-0.7, 0.8), (Y, 60), 25),
        P("motor", gear, t(35), [(0, -150, 0)], 1.15, (0.85, -0.6), (Y, 80), 40, True), P("motor screws", k("s:motor foot"), t(35.5), [(58, 15, 50), (0, 0, 50)], 0.6, (0.8, 0.3), (Z, 0), 20, turns=2),
        P("lever 3", group("third lever"), t(35.5), [(109.2, -1.3, -64), (9.2, -1.3, -64), (-20.8, -1.3, -12), (0, -1.3, 0)], 0.7, (0.8, -0.8), (Y, 0), 10),
        # electronics, one after the other
        P("box", [i for i in group("electronics box") if i not in REPLACED], t(37), [(-6.5, 160, 0), (-6.5, 0, 0)], 0.62, (-0.2, 0.95), (Z, 60), 10),
        P("computer", ["el_computer"], t(39), [(120, 0, 4), (0, 0, 4)], 0.85, (0.95, -0.7), (Z, 80), 10, True),
        P("control", ["el_control"], t(38), [(0, 0, 90)], 0.8, (-0.5, 0.9), (Z, 90), 12),
        P("driver", ["el_driver"], t(38), [(0, 0, 90)], 0.8, (0.6, 0.9), (Z, -90), 12),
        P("receiver", ["el_receiver"], t(40), [(90, 0, 4), (0, 0, 4)], 0.85, (0.95, 0.3), (Z, 70), 10),
        P("box lid", ["frame_ebay_lid"], t(43), [(0, 0, 70)], 0.8, (-0.6, 0.95), (Z, 50), 20, True), P("box screws", ["s:box tab", "s:box lid"], t(43.5), [(0, 0, 45)], 0.6, (-0.5, 0.9), (Z, 0), 20, turns=2),
        P("watch", ["watch"], t(41), [(20, -150, 0)], 0.85, (0.95, 0.6), (Z, 100), 25),
        P("battery", ["el_battery"], t(42), [(0, 0, 90)], 0.8, (-0.95, -0.5), (Z, 80), 12)]


def ids():
    """all pieces of the plan, as take() has them"""
    return [i for i in launcher_ids() if i not in REPLACED] + ["el_" + k for k in MAKERS]


LABELS = {**LABELS, **{k: (p, at(a), at(b)) for k, (p, a, b) in dict(                    # the first ones: of the dart (film_build.py)
    rail=("launch_rail_rear", 27, 30.4), sled=("launch_carriage", 30, 31.9), springs=("coil_m", 31, 32.8),
    drum=("winch_drum", 33, 35.75), gears=("winch_idler_2", 34, 35.85), motor=("motor_gearbox", 35, 36.0),
    fuse=("frame_fuse_20a", 37, 39.9), sensor=("frame_perfboard", 37, 39.9), control=("el_control", 38, 39.6), driver=("el_driver", 38, 39.6), computer=("el_computer", 39, 40.4),
    receiver=("el_receiver", 40, 43.0), watch=("watch", 41, 43.6), battery=("el_battery", 42, 43.9)).items()}}


def body_off(t):
    """the body is put together above its plate, then set down (as on the building page)"""
    a = (DOWN - t) * 1.25
    if a <= 0: return np.zeros(3), 0.0
    k = path([(0.0, 22.2, LIFT, 0.0), (0.45, 22.2, LIFT * 0.93, 1.2), (0.85, 22.2, 0.65, 2.45), (1.03, 0.2, 0.05, 2.45), (1.15, 0.0, 0.0, 0.0)])(1.15 - a); return V3(k[0], 0, k[1]), float(k[2])


def dust(floor, hit):
    """the machine lands on the rover's deck: a small ring of dust round its plate"""
    c = world(V3(OFF[0] - 66, OFF[1] + 55, OFF[2] - 173) / 1000); deck = lambda x, y: np.full(np.shape(x), float(PIV[2]))
    return [Ring("ring_deck", (c[0], c[1]), (0.052, 0.062), deck, hit, 2600, 11, v=(0.08, 0.30), size=(0.0004, 0.0014))]


ON_PLATE = ("plate", "box", "computer", "control", "driver", "receiver", "box lid", "box screws", "watch", "battery")      # everything else is the mechanism
AWAY = (0.0, -0.55, 0.45)                                            # while the electronics go in, the mechanism waits there (m, its own metres), out of the way of the eye


BACK = at(44)                                                       # it is back on its plate: a clunk
def aside(t):
    """where the mechanism is, out of its place (m): first straight up, then away; back the same way"""
    u = soft((t - at(35.95)) / 0.70) * (1 - rush((t - BACK + 0.62) / 0.62)); return Vector((AWAY[0] * u, AWAY[1] * u ** 2.2, AWAY[2] * (1 - (1 - u) ** 1.6)))


def dimmer(fr):
    """-> set(t): the machine in its deep colours, the same all the time (deep() in film_build.py). The materials of the dart are wired for this by take() already, the others here"""
    wires = dict(el_av="el_receiver", el_av_end="el_receiver", el_red="el_battery", el_blk="el_battery", el_plug="el_battery")
    def id_(o): n = o.name; return wires.get(n) or ("watch" if n.startswith("base_watch") else n[5:] if n.startswith("base_") else n)      # object -> id in the plan
    dart = [x for q in fr.PD for x, *_ in q.items]; named = {x: id_(x) for q in fr.PL for x, *_ in q.items}
    done = {m for o in dart if o.type in ("MESH", "CURVE") for m in o.data.materials}
    from types import SimpleNamespace as N
    looks([N(type="MESH", data=N(materials=[m for m in o.data.materials if m and m not in done])) for o in named if o.type in ("MESH", "CURVE")])
    def set_(t):
        for o in named: look_of(o, dull=deep(t))                     # the dart: dart_looks()
    return set_


KEY = 18.0                                                            # strength of that lamp (in the machine's own metres)


def height(t):
    """of the machine above the deck (m): it comes to rest on the thin plate under it"""
    if t < FALL: return HIGH
    return max(HIGH - G0 * (t - FALL) ** 2 / 2, UNDER / 1000)


def lifted(t0):
    """take() of film_build, and on top of it: the mechanism and the dart go out of the way for the electronics and come back"""
    O2.SOLAR = True                                                    # solar cells on the deck from the build on: the rover comes into sight only at its end, nobody sees them appear
    fr = take(t0, sys.modules[__name__]); size = bpy.data.objects["size"]; up_ = []
    def lifter(name, parent):
        e = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(e); e.parent = parent; up_.append(e); return e
    o = fr.PD[0].items[0][0]
    while o.parent != size: o = o.parent
    droot = o; lroot = fr.PL[0].items[0][0].parent; a = lifter("lift_l", lroot); b = lifter("lift_d", size)
    for o in [x for q in fr.PL if q.name not in ON_PLATE for x, *_ in q.items] + [x for x in lroot.children if x.name.startswith("rope")]: o.parent = a
    droot.parent = b
    dim_ = dimmer(fr); rim2 = bpy.data.objects["rim_l"]
    # a soft lamp on the launcher only, front left of the eye wherever it goes (the same recipe as BUILD's lamp on the dart)
    key = E.area("key_l", (0, 0, 0), (0, 0, 1), 0.8, 1.0, (1.0, 0.98, 0.95)); FI.only(key, [x for q in fr.PL for x, *_ in q.items]); key.data.use_shadow = False; key.parent = size
    def light(t):
        v = camera_at(t); p, c = Vector(v[:3]), Vector(v[3:6]); az = math.atan2(p.y - c.y, p.x - c.x) - math.radians(42); el = math.radians(36)
        key.location = c + Vector((math.cos(az) * math.cos(el), math.sin(az) * math.cos(el), math.sin(el))); E.look_at(key, c)
        key.data.energy = KEY * SZ ** 2 * soft((t - B2 - 0.2) / 2.0) + 1e-4; rim2.data.energy *= 2.0
        for o in (key, rim2): o.hide_render = o.data.energy < 0.002
    def both(i):
        t = t0 + i / FPS; h = 0.25 / FPS; at = lambda q: Matrix.Translation(aside(q))
        for e in up_: move(e, i, at(t - h), at(t + h), at(t))
        fr(i); dim_(t); light(t)
    both.marks, both.PL, both.PD = fr.marks, fr.PL, fr.PD; return both


@shot("bu1c_dart", spp=8, noise=0.1)                                    # no quick=: parts and eye are keyed, the renderer blurs them itself
def bu1c_dart(o): return lifted(B1)


@shot("bu2c_launcher", spp=8, noise=0.1)
def bu2c_launcher(o): return lifted(B2)


@shot("bu3c_drop", spp=10, noise=0.1)
def bu3c_drop(o): return lifted(B3)
