"""The picture sheet of the dart's fit test plates 0 and 0b (KEDGE_v37_fit_test_sheet.pdf): the plate as it lies on the printer with a letter
on every piece, one plain sentence per test, a table to write the answers in. Letters = the rows of coupon37.py and the run sheet's section 0.
.venv/bin/python fitsheet37.py OUT PACK"""
import sys, os, json, math
import numpy as np, trimesh
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "base"))
from tools import stage_kit as K
from platenames37 import FILES, path
import round37 as R
OUT, PK = sys.argv[1], sys.argv[2]
IMG = os.path.join(OUT, "review", "fit"); os.makedirs(IMG, exist_ok=True)
PR = json.load(open(f"{PK}/print_report.json"))["plates"]
for k_, v_ in json.load(open(f"{PK}/slices.json")).items():         # the real slicer hours
    if k_ in PR: PR[k_].update(grams=v_["grams"], est_hours=v_["time_h"])
GREY, ORANGE, BLUE, YEL, DARK, STEEL = "#c9ccd1", "#ef8f3a", "#4f8fd0", "#e0b040", "#5a5f66", "#8f979f"

def plate(name):
    s = trimesh.load(path(PK, name)); o = {}
    for n in s.graph.nodes_geometry:
        T, g = s.graph[n]; m = s.geometry[g].copy(); m.apply_transform(T); o[n.replace("coupon_", "")] = m
    return o
def vf(m): return (np.asarray(m.vertices, float), np.asarray(m.faces))
def stl(n): return trimesh.load(f"{PK}/coupon/coupon_{n}.stl")
def at(m, x=0, y=0, z=0, rx=0, ry=0, rz=0):
    m = m.copy()
    for a, ax in ((rx, [1, 0, 0]), (ry, [0, 1, 0]), (rz, [0, 0, 1])):
        if a: m.apply_transform(trimesh.transformations.rotation_matrix(math.radians(a), ax))
    lo = m.bounds[0]; m.apply_translation([x - lo[0], y - lo[1], z - lo[2]]); return m

# the letters on the plate -------------------------------------------------------------------------------------------------------------------
LET = {"bar_A_B_C": "A B C", "bar_B_C_vertical": "B C", "pin_D9": "pin A B", "pin_D6": "pin A B", "bar_D_well": "D", "bar_D_can_tube": "D", "plug_12x10": "D",
       "bar_E_tray": "E", "bar_E_hook": "E", "strip_1p2": "E", "hook": "E", "F_spigot_1": "F", "F_spigot_2": "F", "F_spigot_3": "F", "G_stub_1": "G", "G_stub_2": "G",
       "G_ring_1": "G", "G_ring_2": "G", "bar_H_press": "H", "bar_M_socket": "M", "bar_J_snug": "J", "wall_K_lead_grip": "K", "motor_gauge": "L",
       "nut_gauge_L": "tool 1", "nut_gauge_R": "tool 2", "insert_wrench": "tool 3", "paperclip_former": "tool 4", "line_threader_1": "tool 5", "line_threader_2": "tool 5", "tray_rack_1": "tool 6", "tray_rack_2": "tool 6"}
MALE = ("pin_D9", "pin_D6", "plug_12x10", "strip_1p2", "hook")

def plate_shot(name, fn, letters, w):
    ms = plate(name); lo = np.min([m.bounds[0] for m in ms.values()], axis=0); hi = np.max([m.bounds[1] for m in ms.values()], axis=0)
    W, H = hi[0] - lo[0] + 16, hi[1] - lo[1] + 24; k = w / W; cx, cy = (lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2 + 4
    miss = [n for n in ms if n not in letters]
    assert not miss, miss
    v = K.view(fn, (cx, cy, 0), 900, -90, 90, w=w, h=int(H * k), shadow=160, ortho=H, light=[-200, 0, 700]); v["up"] = [0, 1, 0]
    K.shots([(n, vf(m), ORANGE if n in MALE else BLUE if n == "motor_gauge" else YEL if "tpu" in n else GREY) for n, m in ms.items()], [v])
    marks = []
    for n, m in ms.items():
        a, b = m.bounds; x, y = (a[0] + b[0]) / 2, b[1] + 4.6           # the letter stands just above its piece
        marks.append((letters[n], ((x - cx) * k + w / 2, int(H * k) / 2 - (y - cy) * k), None))
    K.label_image(fn, marks, size=int(w / 52))
    return fn

P0 = plate_shot("0_PLA_fit_coupon", f"{IMG}/plate0.jpg", LET, 1500)
P0b = plate_shot("0b_TPU_fit_coupon_rings", f"{IMG}/plate0b.jpg", {f"F_tpu_ring_{i}": "F" for i in (1, 2, 3)}, 1100)

# the close-ups: the two halves of a test, apart ----------------------------------------------------------------------------------------------
PJ = json.load(open(f"{OUT}/parts.json"))
def dart(n):
    d = np.load(f"{OUT}/{n}.npz"); kv = "v" if "v" in d else list(d)[0]; kf = "f" if "f" in d else list(d)[1]; return trimesh.Trimesh(d[kv], d[kf], process=False)
def shot(fn, ms, a, dist, az, el, marks=(), w=1100, h=760, size=30):
    v = K.view(f"{IMG}/{fn}", a, dist, az, el, w=w, h=h, shadow=140); K.shots(ms, [v])
    if marks: K.label_view(v, marks, size=size)
    return K.trim(f"{IMG}/{fn}")

# L: the right-angle motor over the gauge (the dart's own deploy motor, its long axis along z, box end up)
def rod(d, l, c, axis):                                             # a round rod of length l centred at c along x / y / z
    m = trimesh.creation.cylinder(radius=d / 2, height=l, sections=48)
    if axis != "z": m.apply_transform(trimesh.transformations.rotation_matrix(math.pi / 2, [1, 0, 0] if axis == "y" else [0, 1, 0]))
    m.apply_translation(c); return m
mo = dart("n20_deploy"); b = mo.bounds; g = stl("motor_gauge"); gb = g.bounds
def motor(x, top, y=0):                                             # the motor upright, its box's free end at height top, with its shaft (4.0 below)
    m = mo.copy(); m.apply_translation([x - (b[0][0] + b[1][0]) / 2, y - (b[0][1] + b[1][1]) / 2, top - b[1][2]])
    return trimesh.util.concatenate([m, rod(3.0, 29.97, [x, y, top - 4.0], "y")])
g2 = g.copy(); g2.apply_translation([34, 0, 0])
shot("L.jpg", [("g", vf(g), BLUE), ("m", vf(motor(0, 78)), STEEL), ("g2", vf(g2), BLUE), ("m2", vf(motor(34, gb[1][2] - 0.2)), STEEL)], (17, 0, 38), 250, -62, 16, h=1000)
# A and B: the two pins over the bar and the plate
ba, bv = stl("bar_A_B_C"), at(stl("bar_B_C_vertical"), 0, -52, 0)
p9 = at(stl("pin_D9"), 2, -20, 2.6, rx=90); p6 = at(stl("pin_D6"), 14.6, -20, 3.2); p9b = at(stl("pin_D9"), 2.6, -49.6, 14); p6b = at(stl("pin_D6"), 69.5, -20, 3.2)
shot("AB.jpg", [("a", vf(ba), GREY), ("v", vf(bv), GREY), ("p", vf(p9), ORANGE), ("q", vf(p6), ORANGE), ("r", vf(p9b), ORANGE), ("s", vf(p6b), ORANGE)], (56, -22, 4), 330, -72, 40,
     [("A: 3 big round holes", (150, 60), (6.5, 0, 12)), ("A: 3 holes with a pointed roof", (520, 60), (39.5, 0, 9)), ("B: 3 six sided holes", (870, 60), (82.5, 0, 9)), ("C", (1040, 150), (109, 0, 9)),
      ("B: 3 big holes with one flat side", (240, 700), (8, -40, 6)), ("C", (560, 700), (50, -46, 6))], size=26)
# D: the block and the straight motor (its gearbox end out, as in the arm)
bw, bt = stl("bar_D_well"), at(stl("bar_D_can_tube"), 66, 0, 0); pl = at(stl("plug_12x10"), 3, 3, 16)
dm = dart("drill_leg_L_motor"); ax = int(np.argmax(dm.extents))
dm = at(dm, rz={0: -90, 1: 180, 2: 0}[ax], rx=90 if ax == 2 else 0); e = dm.extents
dm.apply_translation([75 - (dm.bounds[0][0] + dm.bounds[1][0]) / 2, -4 - dm.bounds[1][1], 6.75 - (dm.bounds[0][2] + dm.bounds[1][2]) / 2])
sh = rod(2.84, 30, [75, dm.bounds[0][1] - 15, 6.75], "y")
shot("D.jpg", [("w", vf(bw), GREY), ("t", vf(bt), GREY), ("p", vf(pl), ORANGE), ("m", vf(dm), STEEL), ("s", vf(sh), STEEL)], (56, -12, 6), 270, -66, 36,
     [("orange block into the 3 pockets", (230, 50), (9, 8, 20)), ("a drill motor into the 3 tubes, back end first", (760, 50), (91, 0, 12))], h=640, size=26)
# the notches, close up: the end of the long bar (row C) from above, as in the picture of the plate
from PIL import Image, ImageDraw
nv = K.view(f"{IMG}/N.jpg", (109, 7.4, 14), 900, -90, 90, w=1100, h=190, shadow=0, ortho=4.2, light=[-200, 0, 700]); nv["up"] = [0, 1, 0]; K.shots([("n", vf(stl("bar_A_B_C")), "#aab0b8")], [nv])
im = Image.open(f"{IMG}/N.jpg").convert("RGB"); q = 190 / 4.2
for x, n in ((102.5, 1), (109.5, 2), (116.5, 3)):                    # the notches dark, where coupon37.notches cuts them
    for k in range(n): ImageDraw.floodfill(im, (int(550 + (x - 1.3 + 1.4 * k - 109) * q), int(95 - (7.7 - 7.4) * q)), (60, 64, 70), thresh=20)
im.save(f"{IMG}/N.jpg", quality=92)
K.label_image(f"{IMG}/N.jpg", [(t, (550 + (x - 109) * q, 30), None) for t, x in (("1 notch: tight", 101.4), ("2 notches", 109.0), ("3 notches: loose", 116.6))], size=34)
# E: strip and hook
shot("E.jpg", [("t", vf(stl("bar_E_tray")), GREY), ("h", vf(at(stl("bar_E_hook"), 92, 0, 0)), GREY), ("s", vf(at(stl("strip_1p2"), -44, 1.4, 3.05)), ORANGE),
     ("k", vf(at(stl("hook"), 76, 2.6, 2.05, ry=90)), ORANGE)], (48, 4, 4), 330, -58, 34, [("strip through the 3 channels", (240, 40), (-20, 3, 4)), ("hook under the 3 lips", (800, 40), (84, 6, 6))], h=560, size=26)
# J, K, H
wr = [rod(1.1, 26, [57, -9, 5.5 + dz], "y") for dz in (-0.6, 0.6)]
shot("JK.jpg", [("j", vf(stl("bar_J_snug")), GREY), ("k", vf(at(stl("wall_K_lead_grip"), 44, -3, 0)), GREY), ("m", vf(motor(5.5, 8, -21)), STEEL)] + [(f"w{i}", vf(w), c) for i, (w, c) in enumerate(zip(wr, ("#222222", "#c03030")))],
     (34, -8, -2), 230, -66, 24, [("J: the shaft of a right-angle motor", (290, 60), (5.5, -7, 4)), ("K: two motor wires, one above the other", (800, 60), (57, -6, 6))], h=620, size=26)
hb = stl("bar_H_press")
bm = at(stl("bar_M_socket"), -34, 0, 0)
shot("H.jpg", [("h", vf(hb), GREY), ("mm", vf(bm), GREY)], (10, 5, 4), 235, 62, 38, [("H: the motor's shaft", (220, 60), (40, 10, 3)), ("H: the capacitor", (560, 60), (32.5, 5, 9)), ("M: the white plug socket", (880, 60), tuple(bm.centroid + np.array([0, 3, 3])))], h=560, size=26)
# F and G
def ring(k): return at(stl(f"F_spigot_{k}"), 0, 0, 0), at(stl(f"F_tpu_ring_{k}"), -1.5, -1.5, 12)
sp, tr = ring(2)
s1, r1 = at(stl("G_stub_2"), 62, 9, 0), at(stl("G_ring_2"), 92, 9, 0.3, ry=90)
shot("FG.jpg", [("s", vf(sp), GREY), ("t", vf(tr), YEL), ("g", vf(s1), GREY), ("r", vf(r1), GREY)], (48, 18, 8), 260, -62, 34, [("F: soft ring over hard ring", (200, 40), (19, -1, 15)), ("G: ring over the stub, then the paperclip", (780, 40), (96, 12, 18))], h=620, size=26)

# the sheet ------------------------------------------------------------------------------------------------------------------------------------
gc = json.load(open(f"{PK}/slices.json"))["0c_PLA_socket_test"]; g0, h0 = PR["0_PLA_fit_coupon"]["grams"], PR["0_PLA_fit_coupon"]["est_hours"]; g1, h1 = PR["0b_TPU_fit_coupon_rings"]["grams"], PR["0b_TPU_fit_coupon_rings"]["est_hours"]
def tm(h): return "about %d min" % (round(h * 60 / 5) * 5) if h < 1 else "about %d h %02d min" % (int(h), round((h % 1) * 60 / 5) * 5 % 60) if round((h % 1) * 60 / 5) * 5 < 60 else "about %d h" % (int(h) + 1)
bl = ([("box", "Round " + R.rnd(PK) + ": this fit test is the same as in the last round. Printed and answered already? Then you do not need this sheet.")] if R.ten(PK) else []) + [
 ("p", "This is the first dart print. It is one plate of small test pieces. You push them together (and your real motors into them) and write down which size "
       "feels right. The big dart parts are then made to fit your printer, so they do not have to be printed twice."),
 ("t", [["File", "Material", "Settings", "Time, weight"],
        [FILES["0_PLA_fit_coupon"] + ".3mf", "PLA", "0.2 mm layers, 100 % infill, tree supports, build plate only", "%s, %.0f g" % (tm(h0), g0)],
        [FILES["0b_TPU_fit_coupon_rings"] + ".3mf", "TPU (the rubbery one)", "0.2 mm layers, 100 % infill, no supports, slow", "%s, %.0f g" % (tm(h1), g1)],
        [FILES["0c_PLA_socket_test"] + ".3mf", "PLA", "0.2 mm layers, 100 % infill, no supports. **Only if you printed the fit test before 23 December:** test M was too small then", "%s, %.0f g" % (tm(gc["time_h"]), gc["grams"])]], [70, 24, 54, 26]),
 ("p", "**How to read it.** Almost every test has three sizes. The size is the number of little notches cut in the edge: one is tight, two is what the dart uses now, three "
       "is loose. Write down 1, 2 or 3 for each letter. If none is good, write what is wrong (too tight at 3, too loose at 1). Do not file or sand anything: too tight is a result too."),
 ("img", f"{IMG}/N.jpg", 80, None),
 ("img", P0, 142, "The plate as it lies on the printer, seen from above. Orange pieces are the ones you push into the others. Keep the tools in a bag, they are used when the dart is built (names on the last page)."),
 ("pb",),
 ("h", "L. Do this one first: does the motor fit?"),
 ("img", f"{IMG}/L.jpg", 56, None),
 ("p", "Take one of the two right-angle motors (the shaft comes out of both sides of the box). **First** clean its round end: take the old wires off, cut the two metal tabs to about 2 mm and bend them flat, "
       "pointing outward, away from the little round bump. Then drop it into the blue tower, round end down, box end up. **Good:** it goes in by hand and hangs by its shaft: the two little round collars at the shaft's "
       "roots lie in the two notches, a strip of paper still slides under the round end, and the top of the box is just under the rim. If it does not hang (it stands on its round end), or sticks out at the top, say which and by "
       "how much. Please send one photo from the front. This matters most: the big black frame has exactly this pocket."),
 ("h", "A, B and C: the pins and the brass inserts"),
 ("img", f"{IMG}/AB.jpg", 140, None),
 ("n", ["**A.** The thick orange pin in the three big round holes, the six sided pin in the three holes with a pointed roof. **Good:** turns easily, no wobble you can feel.",
        "**B.** The thick pin in the three big holes with one flat side (short plate), the six sided pin in the three six sided holes. **Good:** slides in by hand and cannot turn.",
        "**C.** First hold one brass insert to a ruler: how wide across, how long? Write both down (I assumed 4 mm wide, 5 mm long). Then melt an insert into each of the three small holes of the long bar and of the short plate (soldering iron at about 220 °C for this PLA, slowly, until it is level). **The iron burns: hold only its handle, put it back in its stand, open a window.** Then drive an M3 x 8 screw in. "
        "**Good:** the insert sits straight and does not turn with the screw."]),
 ("h", "D: the block and a drill motor"),
 ("img", f"{IMG}/D.jpg", 150, None),
 ("p", "**Good:** the block drops into the pocket without rattling. The drill motor (the straight one with the long thread) slides into the tube by hand, back end first, and does not wiggle in it."),
 ("h", "E: the strip and the hook"),
 ("img", f"{IMG}/E.jpg", 125, None),
 ("p", "**Good:** both slide the whole way with a light push and do not rattle. This is how the trays and the outer covers slide on."),
 ("h", "J and K: the thin shaft and the wires"),
 ("img", f"{IMG}/JK.jpg", 120, None),
 ("n", ["**J.** Push the shaft of a right-angle motor into the three small holes (turn the flat side of the shaft to the flat side of the hole). **Good:** goes on by hand, does not wiggle when you turn it, comes off by hand.",
        "**K.** Pull the two wires of a drill motor through the three upright slots, one wire above the other. **Good:** they come through with a firm pull and stay where they are when you wave them about."]),
 ("h", "H and M: things that must hold by themselves"),
 ("img", f"{IMG}/H.jpg", 110, None),
 ("p", "**H.** The shaft of a right-angle motor, and the capacitor (the small round can with two legs). **Good:** pushes in by hand and does not fall out when you shake it. Two answers. **M.** The white two-pin socket, its pins first, until 1 mm of it still stands out. **Good:** goes in by hand and does not wobble. It may slide out again: in the dart the tail cover holds it."),
 ("h", "F and G: with the TPU pieces and a paperclip"),
 ("img", f"{IMG}/FG.jpg", 150, None),
 ("n", ["**F.** Push each soft ring over the hard ring with the same number of notches. **Good:** it clicks, holds when you pull a little, comes off with a firm pull. This is how the nose stays on.",
        "**G.** Slide a thin ring over the round stub with the same notches, the ring's notched side away from the plate. Straighten a normal paperclip, bend it round a marker pen, round its tip, and push it through the "
        "hole in the ring's side and on round the groove inside. **Good:** the wire goes about three quarters of the way round, the ring still turns freely and does not come off when you pull hard. This holds the drills on."]),
 ("h", "Your answers"),
 ("t", [["Test", "Best size (1, 2 or 3 notches)", "Anything odd"]] + [[t, "", ""] for t in (
        "L  motor in the tower (yes / no)", "A  thick pin / six sided pin", "B  thick pin / six sided pin", "C  long bar / short plate; insert: width, length", "D  block / drill motor", "E  strip / hook",
        "F  nose rings", "G  paperclip (1 or 2)", "H  shaft / capacitor", "M  white socket", "J  thin shaft", "K  wires")], [62, 56, 56]),
 ("p", "Send a photo of this table, or just type the letters and numbers. If you only have ten minutes: do L, A, B, D and J."),
 ("h", "The tools on this plate (keep them)"),
 ("n", ["**Tools 1 and 2, nut gauges** (flat blocks with a slot, one notch and two notches): they set how far the nut sits on each drill motor's long thread.",
        "**Tool 3, insert wrench** (small block with a split hole): slips over a brass insert so pliers can turn it.",
        "**Tool 4, paperclip post** (a round post on a square foot): bend a paperclip round it to make the half ring that pulls the rope through the frame.",
        "**Tool 5, two curved needles**: spares for that paperclip.",
        "**Tool 6, two tray racks** (open square frames): they hold the two electronics trays one above the other while you solder."]),
]
K.sheet(R.pdf(PK, "fit_test_sheet"), "The dart's fit test (print this first)", bl)
print("wrote", R.pdf(PK, "fit_test_sheet"))
