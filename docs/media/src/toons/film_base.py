"""The second build, part BASE: bu2b_launcher (the launcher clicks together, then its electronics) and bu3b_drop (it drops onto the big rover).
Built on film_build.py (BUILD): its take(), its parts and its clock; here are the times, the plan and the camera of these two shots. First: simple models of the electronics that our launcher model does not have.
Sizes as in base/spec/ASSUMPTIONS.md (Jetson 103 x 90.5 x 35, control board 63 x 25.4, motor driver 50 x 50 with a 22 mm cooler) and docs/build/SYSTEM_ELECTRICAL.md.
All in millimetres in the launcher's own frame: x forward, z up, -173 is the top of the rover's deck (shots.GZ).
  python film_base.py OUT.png      a still of the launcher with the electronics, to look at"""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.dirname(HERE), HERE]
os.environ.setdefault("GS_REPO", os.path.abspath(os.path.join(HERE, "../../../..")))
from film_build import *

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


MAKERS = dict(computer=computer, control=control, driver=driver, receiver=receiver, battery=battery, base=base)


def electronics(root):
    """builds them all as children of the launcher's root -> {name: [objects]}; each list moves as one part"""
    m = _mats(); out = {k: [f(m).make("el_" + k, "BASE", root)] for k, f in MAKERS.items()}
    x0, x1, y0, y1 = BAT; z = GZ
    for name, c, d in (("el_red", m["red"], 0), ("el_blk", m["black"], 6)):              # short cable from the plug up into the box
        out["battery"].append(wire(name, [(x0 - 9, y1 - 11 + d, z + 10), (x0 - 16 - d, y1 - 14, z + 30), (x0 - 16 - d, y0 + 10, z + 40), (x0 - 8 - d, 190, z + 34)], 2.4, c, root))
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



# ------------------------------------------------------------------ the two shots: what comes when (t = seconds after the beginning of bu2b)
DOWN = B2 + 3.5                                                      # the launcher's body is set down on its plate
DART_IN = B2 + 8.5                                                   # the dart is home in the rail
FALL = B3 + 1.0; HIT = FALL + 0.5                                  # on a beat of the music, as every click


def extra(L, lo):
    """the three stand-ins of the launcher's model give way to the electronics here"""
    for n in REPLACED:
        for o in lo.pop(n, []): bpy.data.objects.remove(o)
    return {"el_" + k: v for k, v in electronics(L.root).items()}


def plan_launcher(ids, group):
    """groups: rail and springs (0 .. 4.2), motor, gears, drum (7.4 .. 8.8), electronics (11.6 .. 13), lid, camera and battery (16). Between them everything stands still under its labels"""
    P = Part; X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1); k = lambda *pre: sorted(i for i in ids if i.startswith(pre)); t = lambda q: B2 + q; side = lambda y: [i for i in k("s:rail screw") if i.endswith(f"side {y}")]; coil = lambda *q: [i for a in q for i in k(f"launch_spring_{a}") + [f"coil_{a}"]]
    f = np.array(group("launch way")); al = lambda d: tuple(f * d)
    dg = lambda az, el, n=60.0: (n * math.cos(math.radians(az)) * math.cos(math.radians(el)), n * math.sin(math.radians(az)) * math.cos(math.radians(el)), n * math.sin(math.radians(el)))
    gear = list(group("motor unit")) + ["motor_disc_screws", "motor_shear_pins"]
    return [
        P("plate", ["el_base", "frame_deck_1", "frame_deck_2"] + k("i:foot", "i:stand", "i:motor"), t(1.0), [(0, 0, -60)], 0.8, (-0.3, -0.95), (Z, 70), 20, True),
        P("side R", ["launch_side_r"], t(1.5), [(0, -90, 0)], 1.0, (0.9, 0.4), (Y, 80), 25), P("rails", group("rear rail") + group("front rail"), t(1.5), [(0, 110, 0)], 1.1, (0.4, 0.95), (Y, -70), 25, True),
        P("big gear", group("big gear"), t(1.5), [(0, 90, -40), (0, 0, -40)], 1.1, (-0.9, 0.7), (Y, 160), 30), P("gear axle", group("gear axle") + k("s:gear axle"), t(2.0), [(0, -110, 0)], 1.0, (0.8, -0.3), (Y, 200), 25),
        P("drive gear", group("drive gear"), t(2.0), [(0, 90, -40), (0, 0, -40)], 1.1, (0.9, 0.7), (Y, 160), 30), P("sleeve", ["launch_sleeve"], t(2.0), [(0, -130, 0)], 1.0, (-0.8, -0.3), (Y, 90), 25), P("rings", ["launch_spacer_big", "launch_spacer_drive"], t(2.0), [(0, 60, 0)], 1.0, (0.1, 0.95), (Y, 90), 25),
        P("side L", ["launch_side_l"], t(2.5), [(0, 120, 0)], 1.1, (0.6, 0.95), (Y, 80), 25, True), P("rail screws R", side("-1"), t(2.0), [(0, -60, 0)], 0.8, (0.7, 0.1), (Y, 0), 20, turns=2), P("rail screws L", side("1"), t(2.5), [(0, 60, 0)], 0.8, (0.7, 0.9), (Y, 0), 20, turns=2),
        P("bumper L", ["launch_bumper_l"], t(2.5), [(-58, 60, -39.1), (-58, 0, -39.1)], 0.9, (-0.5, 0.9), (Y, 60), 25), P("bumper R", ["launch_bumper_r"], t(2.5), [(-58, -60, -39.1), (-58, 0, -39.1)], 0.9, (-0.7, -0.6), (Y, 60), 25), P("bumper screw L", ["s:bumper side +1"], t(3.0), [(0, 45, 0)], 0.6, (0.6, 0.9), (Y, 0), 20, turns=2), P("bumper screw R", ["s:bumper side -1"], t(3.0), [(0, -45, 0)], 0.6, (0.7, 0.1), (Y, 0), 20, turns=2),
        P("sled", group("sled with yoke"), t(3.0), [al(-1.7)], 1.2, (-0.95, -0.2), (X, 40), 60, True),
        P("last screws", k("s:launcher foot"), t(4.0), [(60, 0, 50), (0, 0, 50)], 0.7, (0.5, 0.9), (Z, 0), 20, turns=2),
        P("spring 1", coil("r"), t(4.0), [dg(195, 45)], 1.1, (0.8, 0.4), (Y, 50), 25), P("springs", coil("l"), t(4.0), [dg(165, 45)], 1.1, (0.5, 0.95), (Y, -50), 25), P("spring 3", coil("m"), t(4.0), [dg(195, 45)], 1.1, (0.85, 0.7), (Y, 60), 25, True),
        P("pins R", k("launch_pin_gate_r", "launch_pin_yoke_r"), t(4.0), [(0, -110, 0)], 0.8, (0.9, 0.2), (Y, 90), 25), P("pins L", k("launch_pin_gate_l", "launch_pin_yoke_l"), t(4.0), [(0, 110, 0)], 0.8, (0.9, 0.9), (Y, 90), 25), P("pin screws", k("s:spring pin"), t(4.5), [(-25.2, 0, 37.3)], 0.6, (0.8, 0.8), (Z, 0), 15, turns=2),
        # motor, gears, drum
        P("winch", group("winch") + group("square blocks") + ["winch_line_pack"] + k("s:winch frame"), t(7.5), [(-74.6, 0, -50.3)], 0.6, (-0.95, -0.4), (Y, 150), 30, True),
        P("stand", ["winch_bracket"], t(7.5), [(0, -110, 4), (0, 0, 4)], 0.6, (-0.8, -0.8), (Y, 70), 25), P("lever 1", group("left: dart"), t(7.5), [dg(150, 15)], 0.6, (-0.3, 0.9), (Y, 70), 25), P("lever 2", group("right: sled"), t(7.5), [dg(210, 15)], 0.6, (0.4, -0.8), (Y, 70), 25),
        P("stand screws", k("s:gear stand"), t(8.0), [(0, -60, 45), (0, 0, 45)], 0.6, (-0.6, 0.5), (Z, 0), 20, turns=2),
        P("winch gear", ["winch_gear", "s:winch gear hub"], t(8.0), [(0, -70, 0)], 1.0, (-0.9, 0.2), (Y, 180), 25), P("gears", [f"winch_idler_{n}" for n in (1, 2, 3)], t(8.0), [(0, -70, 0)], 1.0, (-0.7, 0.8), (Y, 200), 25), P("bar", ["winch_idler_bar"] + k("s:gear bar"), t(8.5), [(0, -80, 0)], 0.9, (-0.9, -0.3), (Y, 60), 25),
        P("motor", gear, t(8.5), [(0, -150, 0)], 1.2, (0.85, -0.6), (Y, 80), 40, True), P("motor screws", k("s:motor foot"), t(9.0), [(58, 15, 50), (0, 0, 50)], 0.6, (0.8, 0.3), (Z, 0), 20, turns=2),
        P("lever 3", group("third lever"), t(9.0), [(109.2, -1.3, -64), (9.2, -1.3, -64), (-20.8, -1.3, -12), (0, -1.3, 0)], 0.9, (0.8, -0.8), (Y, 0), 10),
        # electronics, one after the other
        P("box", [i for i in group("electronics box") if i not in REPLACED], t(12.0), [(-6.5, 160, 0), (-6.5, 0, 0)], 0.6, (-0.2, 0.95), (Z, 60), 10),
        P("computer", ["el_computer"], t(12.0), [(120, 0, 4), (0, 0, 4)], 0.6, (0.95, -0.7), (Z, 80), 10, True),
        P("control", ["el_control"], t(12.5), [(0, 0, 90)], 0.8, (-0.5, 0.9), (Z, 90), 12, True),
        P("driver", ["el_driver"], t(12.5), [(0, 0, 90)], 0.8, (0.6, 0.9), (Z, -90), 12, True),
        P("receiver", ["el_receiver"], t(13.0), [(90, 0, 4), (0, 0, 4)], 0.8, (0.95, 0.3), (Z, 70), 10, True),
        P("box lid", ["frame_ebay_lid"], t(16.0), [(0, 0, 70)], 0.55, (-0.6, 0.95), (Z, 50), 20), P("box screws", ["s:box tab", "s:box lid"], t(16.5), [(0, 0, 45)], 0.6, (-0.5, 0.9), (Z, 0), 20, turns=2),
        P("watch", ["watch"], t(16.0), [(20, -150, 0)], 0.6, (0.95, -0.35), (Z, 100), 25, True),
        P("battery", ["el_battery"], t(16.5), [(0, 0, 90)], 0.55, (-0.95, -0.5), (Z, 80), 12, True)]


def ids():
    """all pieces of the plan, as take() has them"""
    return [i for i in launcher_ids() if i not in REPLACED] + ["el_" + k for k in MAKERS]


LABELS = {k: (p, B2 + a, B2 + b) for k, (p, a, b) in dict(
    rail=("launch_rail_rear", 4.55, 6.9), springs=("coil_m", 4.7, 6.9),
    motor=("motor_gearbox", 9.0, 11.4), gears=("winch_idler_2", 9.15, 11.4), drum=("winch_drum", 9.3, 11.4),
    computer=("el_computer", 13.15, 15.5), control=("el_control", 13.25, 15.5), driver=("el_driver", 13.35, 15.5), receiver=("el_receiver", 13.45, 15.5),
    watch=("watch", 16.6, 19.0), battery=("el_battery", 16.65, 19.0)).items()}


def dart_pose(t, seat):
    """the dart waits where bu1b left it (C1), goes to the front of the rail and in"""
    mid = Vector((0.080, 0, 0)); q0 = (R("Z", 165) @ R("X", -12)).to_quaternion(); q1 = seat.to_quaternion() @ R("X", 360 * soft((t - B2 - 2.3) / 5.0)).to_quaternion(); u = soft((t - B2 - 0.5) / 2.0)
    ax = -(seat.to_3x3() @ Vector((1, 0, 0))); s1 = seat @ mid; wait = s1 + ax * far_at(t); p = Vector(C1).lerp(wait, u); p.z += 0.10 * 4 * u * (1 - u); p.y += -0.10 * 4 * u * (1 - u)
    c = DART_IN; gap = 0.030
    if t > c - 1.7:
        v = (t - c + 1.7) / (1.7 - 0.23); far = FAR - (FAR - gap) * soft(v) if t < c - 0.23 else gap
        if t > c - 0.16: far = gap * (1 - rush((t - c + 0.16) / 0.16))
        if t >= c: far = 0.0
        p = s1 + ax * far
    q = q0.slerp(q1, soft((t - B2) / 2.4)); M = Matrix.Translation(p) @ q.to_matrix().to_4x4(); return M @ Matrix.Translation(-mid)


def far_at(t): return FAR + 0.12 * (1 - soft((t - DOWN - 0.1) / 1.2))


def body_off(t):
    """the body is put together above its plate, then set down (as on the building page)"""
    a = DOWN - t
    if a <= 0: return np.zeros(3), 0.0
    k = path([(0.0, 22.2, LIFT, 0.0), (0.45, 22.2, LIFT * 0.93, 1.2), (0.85, 22.2, 0.65, 2.45), (1.03, 0.2, 0.05, 2.45), (1.15, 0.0, 0.0, 0.0)])(1.15 - a); return V3(k[0], 0, k[1]), float(k[2])


def P_(x, y, z):
    """a place in the launcher's frame (mm) while the machine hangs -> the frame of the machine (m)"""
    return V3(OFF[0] + x, OFF[1] + y, OFF[2] + z + HIGH * 1000) / 1000


_cam = None
def camera_at(t):
    """place, target, lens, f-number, sharp at. The keys are round a target (degrees round, degrees up, distance), so that the camera goes round the machine and not through it"""
    global _cam
    if _cam is None:
        K_ = []
        def k(t, c, az, el, dist, lens, f=7.5): K_.append((B2 + t, *c, az, el, dist, lens, f))
        c0 = C1 + V3(0, 0, 0.012)
        k(-1.0, c0, *SEAM); k(0.0, c0, *SEAM)
        k(0.6, c0, -96, 15, 1.15, 70); k(2.0, P_(-30, 0, -5), -98, 16, 1.00, 45)
        k(4.3, P_(-20, 0, 12), -100, 17, 0.97, 45); k(6.8, P_(-20, 0, 12), -103, 17, 0.95, 45)
        k(9.0, P_(-60, -20, -30), -118, 20, 0.90, 45); k(11.3, P_(-60, -20, -30), -123, 20, 0.88, 45)
        k(12.6, P_(12, 20, -140), 55, 50, 0.93, 52, 9); k(15.5, P_(12, 20, -140), 66, 50, 0.90, 52, 9)
        k(16.5, P_(-75, 50, -50), 66, 20, 1.10, 45); k(19.0, P_(-75, 50, -50), 69, 20, 1.08, 45)
        mid = own((-1.02, 0.0, 0.11))                                # the middle of the big rover, a little above its deck
        k(19.8, P_(-50, 20, -150), 62, 11, 1.85, 42); k(20.55, P_(-50, 20, -150), 60, 11, 1.85, 42)      # low and still: the machine hangs, then drops
        k(22.2, (mid + P_(-40, 0, 0)) / 2, -15, 7, 2.9, 34, 11)
        k(23.8, mid * 0.6 + P_(-40, 0, 80) * 0.4, -55, 9, 3.9, 34, 11); k(25.0, mid * 0.6 + P_(-40, 0, 90) * 0.4, -66, 9, 4.0, 34, 11)
        _cam = path(K_)
    v = _cam(t); c, az, el, d, lens, f = v[:3], math.radians(v[3]), math.radians(v[4]), v[5], v[6], v[7]
    T = t - B2; w = soft((T - 0.45) / 0.45) * (1 - soft((T - 1.5) / 0.9))      # the eye follows the dart from where bu1b left it to the rail
    if w > 0: u = soft((T - 0.5) / 2.0); q = C1 * (1 - u) + P_(120, 20, 60) * u + V3(0, -0.4, 0.4) * u * (1 - u); c = c * (1 - w) + q * w
    p = c + d * V3(math.cos(az) * math.cos(el), math.sin(az) * math.cos(el), math.sin(el)); a = np.r_[p, c, lens, f, c]; a[2] += quake(t, HIT, 0.004, 0.45)[2]; return a


def dust(floor, hit):
    """the machine lands on the rover's deck: a small ring of dust round its plate"""
    c = world(V3(OFF[0] - 66, OFF[1] + 55, OFF[2] - 173) / 1000); deck = lambda x, y: np.full(np.shape(x), float(PIV[2]))
    return [Ring("ring_deck", (c[0], c[1]), (0.052, 0.062), deck, hit, 2600, 11, v=(0.08, 0.30), size=(0.0004, 0.0014))]


ON_PLATE = ("plate", "box", "computer", "control", "driver", "receiver", "box lid", "box screws", "watch", "battery")      # everything else is the mechanism
AWAY = (0.0, -0.55, 0.45)                                            # while the electronics go in, the mechanism waits there (m, its own metres), out of the way of the eye


def aside(t): return soft((t - B2 - 11.45) / 0.75) * (1 - soft((t - B2 - 15.45) / 0.65))


# while a group's labels stand, everything they do not name goes darker (as in bu1b): (from, to, the parts that stay bright), seconds after the beginning of bu2b
LIT = [(4.55, 6.9, ("launch_rail", "launch_carriage", "launch_spring", "coil_")),
       (9.0, 11.4, ("motor_", "winch_idler", "winch_gear", "launch_big_gear", "launch_drive_gear", "winch_drum", "winch_line_pack")),
       (13.15, 15.5, ("el_computer", "el_control", "el_driver", "el_receiver")),
       (16.6, 19.0, ("watch", "el_battery"))]


def dimmer(fr):
    """-> set(t): darkens what is not named. The materials of the dart are wired for this by take() already, the others here"""
    wires = dict(el_av="el_receiver", el_red="el_battery", el_blk="el_battery", el_plug="el_battery")
    def id_(o): n = o.name; return wires.get(n) or ("watch" if n.startswith("base_watch") else n[5:] if n.startswith("base_") else n)      # object -> id in the plan
    dart = [x for q in fr.PD for x, *_ in q.items]; named = {x: id_(x) for q in fr.PL for x, *_ in q.items}
    done = {m for o in dart if o.type in ("MESH", "CURVE") for m in o.data.materials}
    from types import SimpleNamespace as N
    looks([N(type="MESH", data=N(materials=[m for m in o.data.materials if m and m not in done])) for o in named if o.type in ("MESH", "CURVE")])
    def set_(t):
        u = [(soft((t - B2 - a + 0.1) / 0.35) * (1 - soft((t - B2 - b + 0.15) / 0.35)), keep) for a, b, keep in LIT]; all_ = max(x for x, _ in u)
        for o, i in named.items(): look_of(o, dull=0.62 * max([x for x, keep in u if not i.startswith(keep)] or [0.0]))
        for o in dart: look_of(o, dull=0.62 * all_)
    return set_


KEY = 18.0                                                            # strength of that lamp (in the machine's own metres)


def height(t):
    """of the machine above the deck (m): it comes to rest on the thin plate under it"""
    if t < FALL: return HIGH
    return max(HIGH - G0 * (t - FALL) ** 2 / 2, UNDER / 1000)


def lifted(t0):
    """take() of film_build, and on top of it: the mechanism and the dart go out of the way for the electronics and come back"""
    O2.SOLAR = True                                                    # solar cells on the deck from bu2b on: the rover comes into sight only later, nobody sees them appear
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
        t = t0 + i / FPS; h = 0.25 / FPS; at = lambda q: Matrix.Translation(Vector(AWAY) * aside(q))
        for e in up_: move(e, i, at(t - h), at(t + h), at(t))
        fr(i); dim_(t); light(t)
    both.marks, both.PL, both.PD = fr.marks, fr.PL, fr.PD; return both


def flights():
    """the pictures of bu2b in which something shoots through: each is blended from 4 moments (film.py, rule 13)"""
    on = [(p.click - p.dur - B2, p.click - B2) for p in plan_launcher(ids(), page())] + [(11.45, 12.2), (15.45, 16.1)]; out = []
    for a, b in sorted((int(a * FPS), int(math.ceil(b * FPS))) for a, b in on):
        if out and a <= out[-1][1] + 1: out[-1][1] = max(out[-1][1], b)
        else: out.append([a, b])
    return [(a, b, 4) for a, b in out]


@shot("bu2b_launcher", spp=8, noise=0.1, quick=flights())
def bu2b_launcher(o): return lifted(B2)


@shot("bu3b_drop", spp=10, noise=0.1, quick=[(2, 19, 4), (24, 40, 8)])
def bu3b_drop(o): return lifted(B3)
