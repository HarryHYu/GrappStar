"""The second build, part BASE (bu2b_launcher, bu3b_drop). First: simple models of the electronics that our launcher model does not have.
Sizes as in base/spec/ASSUMPTIONS.md (Jetson 103 x 90.5 x 35, control board 63 x 25.4, motor driver 50 x 50 with a 22 mm cooler) and docs/build/SYSTEM_ELECTRICAL.md.
All in millimetres in the launcher's own frame: x forward, z up, -173 is the top of the rover's deck (shots.GZ).
  python film_base.py OUT.png      a still of the launcher with the electronics, to look at"""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.dirname(HERE), HERE]
import numpy as np
import gs_models as D, gs_mats as G, shots as SH

GZ = SH.GZ
# what the launcher's own model draws of these things, to be left out when the ones here are used
REPLACED = ("base_jetson", "frame_pcb_esp32", "frame_pcb_bts7960")


def _mats():
    P = G.plain
    return dict(green=G.M("pcb_green"), blue=G.M("pcb_blue"), ic=G.M("ic"), gold=G.M("gold"), tin=G.M("tin"), black=G.M("black"),
                alu=P("el_alu", (0.55, 0.57, 0.60, 1), 0.32, 0.6, metal_=0.9), cool=P("el_cool", (0.016, 0.016, 0.018, 1), 0.34, 0.6, metal_=0.6),
                term=P("el_term", "#1f7a3a", 0.4), cap=P("el_cap", "#1b3f9e", 0.3, coat=0.3), white=P("el_white", "#e8e8e4", 0.4),
                wrap=P("el_wrap", "#1556b0", 0.3, coat=0.4), label=P("el_label", "#e9b200", 0.35), red=P("el_red", "#c4140c", 0.35),
                yellow=P("el_yellow", "#f0b000", 0.35), case=P("el_case", (0.030, 0.032, 0.036, 1), 0.36, 0.55, metal_=0.4))


def computer(m):
    """main computer: carrier board, module, ribbed aluminium cooler with a fan, sockets at the front. 90.5 x 103 x 35"""
    b = D.Build(); x0, x1, y0, y1, z = -43.2, 47.3, -55.0, 48.0, -165.0
    for x in (x0 + 5, x1 - 5):
        for y in (y0 + 5, y1 - 5): b.cyl((x, y, z), (x, y, z + 6), 2.8, m["gold"])
    b.box((x0, y0, z + 6), (x1, y1, z + 7.8), m["green"], 0.5)
    top = z + 7.8
    b.box((x0 + 17, y0 + 24, top), (x1 - 27, y1 - 24, top + 5), m["ic"], 0.6)
    b.box((x0 + 13, y0 + 20, top + 5), (x1 - 23, y1 - 20, top + 9), m["alu"], 0.6)
    for k in range(13):                                                             # ribs of the cooler
        y = y0 + 21 + k * (y1 - y0 - 43.6) / 12
        b.box((x0 + 14, y, top + 9), (x1 - 24, y + 1.6, top + 24), m["alu"], 0.3)
    cx, cy = (x0 + x1) / 2 - 5, (y0 + y1) / 2
    b.cyl((cx, cy, top + 24), (cx, cy, top + 27.2), 23.0, m["black"], seg=40); b.cyl((cx, cy, top + 27.2), (cx, cy, top + 27.6), 8.0, m["alu"])
    for k in range(9):
        a = 2 * math.pi * k / 9
        b.cyl((cx + 8 * math.cos(a), cy + 8 * math.sin(a), top + 27.3), (cx + 20 * math.cos(a + 0.45), cy + 20 * math.sin(a + 0.45), top + 27.3), 1.5, m["case"])
    for y, w, h in ((y0 + 6, 15, 16), (y0 + 25, 15, 16), (y0 + 45, 17, 14), (y1 - 34, 16, 7), (y1 - 14, 9, 11)):      # sockets at the front edge
        b.box((x1 - 17, y, top), (x1 + 1.0, y + w, top + h), m["alu"] if y < y1 - 20 else m["black"], 0.7)
        b.box((x1 + 0.9, y + 2, top + 2), (x1 + 1.3, y + w - 2, top + h - 2), m["black"], 0.1)
    for k in range(20):                                                             # pin row at the back edge
        y = y0 + 25 + 2.54 * k
        for x in (x0 + 4, x0 + 6.6): b.box((x - 0.35, y - 0.35, top), (x + 0.35, y + 0.35, top + 8), m["gold"], 0.1)
        b.box((x0 + 3, y - 1.2, top), (x0 + 7.6, y + 1.2, top + 2.4), m["black"], 0.1)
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


RX_AERIALS = ((126.0, 88.0), (126.0, 142.0))


def receiver(m):
    """video receiver: a flat metal box with two short aerials, a small display and the yellow picture plug"""
    b = D.Build(); x0, x1, y0, y1, z = 62.0, 130.0, 75.0, 155.0, GZ
    b.box((x0, y0, z), (x1, y1, z + 16), m["case"], 2.5)
    b.box((x0 + 12, y0 + 22, z + 16), (x0 + 34, y1 - 22, z + 16.5), m["ic"], 0.2)
    for k in range(3): b.box((x0 + 17, y0 + 27 + 9 * k, z + 16.4), (x0 + 29, y0 + 31 + 9 * k, z + 16.8), m["red"], 0.1)
    for y in (y0 + 14, y1 - 14): b.cyl((x0 + 44, y, z + 16), (x0 + 44, y, z + 18.5), 3.2, m["tin"])
    for (x, y), lean in zip(RX_AERIALS, (-1, 1)):
        b.cyl((x1 - 1, y, z + 8), (x1 + 6, y, z + 8), 3.6, m["gold"]); b.cyl((x1 + 6, y, z + 5), (x1 + 6, y, z + 20), 4.4, m["black"])
        p, q = np.array((x1 + 6, y, z + 20.0)), np.array((x1 + 14, y + lean * 16, z + 92.0))
        b.cyl(p, q, 3.0, m["black"]); b.cyl(q, q + (q - p) * 0.16, 4.8, m["black"]); b.ball(q + (q - p) * 0.16, 4.8, m["black"])
    b.cyl((x0 - 6, y0 + 16, z + 8), (x0, y0 + 16, z + 8), 4.2, m["yellow"])
    return b


BAT = (-252.0, -204.0, -32.0, 106.0)                                               # x0, x1, y0, y1 of the battery on the deck behind the launcher's plate


def battery(m):
    """battery: the 3-cell pack in its blue wrap, a label, and the thick red and black leads with the yellow plug"""
    b = D.Build(); x0, x1, y0, y1 = BAT; z = GZ
    b.box((x0, y0, z), (x1, y1, z + 35), m["wrap"], 4.0, 3)
    b.box((x0 + 6, y0 + 24, z + 34.6), (x1 - 6, y1 - 30, z + 35.4), m["label"], 0.2)
    for k, w in enumerate((30, 22, 26)): b.box((x0 + 14 + 8 * k, y0 + 34, z + 35.3), (x0 + 17 + 8 * k, y0 + 34 + w * 1.6, z + 35.6), m["black"], 0.05)
    b.box((x0 + 2, y0 - 2, z + 6), (x1 - 2, y0 + 2, z + 30), m["black"], 1.0)
    return b


def wire(name, pts, r, mat, parent):
    p = D.smooth_path(np.array(pts, float), 10); v, f = D.tube(p, r, 10)
    return D.obj(name, D.mesh(name, v * D.MM, f, mat, smooth=80), "BASE", parent)


MAKERS = dict(computer=computer, control=control, driver=driver, receiver=receiver, battery=battery)


def electronics(root):
    """builds them all as children of the launcher's root -> {name: [objects]}; each list moves as one part"""
    m = _mats(); out = {k: [f(m).make("el_" + k, "BASE", root)] for k, f in MAKERS.items()}
    x0, x1, y0, y1 = BAT; z = GZ
    plug = D.Build(); plug.box((x1 - 6, y1 + 26, z), (x1 + 10, y1 + 44, z + 9), m["yellow"], 1.5); out["battery"].append(plug.make("el_plug", "BASE", root))
    for name, c, dy in (("el_red", m["red"], 0), ("el_blk", m["black"], 8)):
        out["battery"].append(wire(name, [(x0 + 18 + dy, y1 - 1, z + 22), (x0 + 20 + dy, y1 + 24, z + 18), (x1 - 8 + dy, y1 + 34, z + 5), (x1 + 2, y1 + 30 + dy, z + 5)], 2.6, c, root))
    out["receiver"].append(wire("el_av", [(56, 91, z + 8), (44, 88, z + 6), (50, 62, z + 6), (58, 30, z + 6), (49, 12, -148)], 2.0, m["yellow"], root))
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


if __name__ == "__main__": os.environ.setdefault("GS_REPO", os.path.abspath(os.path.join(HERE, "../../../.."))); still(os.path.abspath(sys.argv[1]))
