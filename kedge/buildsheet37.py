"""The dart's building steps in pictures (KEDGE_v37_build_in_pictures.pdf): one picture per step, the numbers of the run sheet's section 4, the new part in
orange, an arrow the way it goes in (the directions check37 --slides checks). .venv/bin/python buildsheet37.py OUT PACK [step,step to draw only these]"""
import sys, os, json, math, shutil
import numpy as np, trimesh
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "base"))
from tools import stage_kit as K
import round37 as R
OUT, PK = sys.argv[1], sys.argv[2]; TEN = R.ten(PK); ONLY = set(sys.argv[3].split(",")) if len(sys.argv) > 3 else None
IMG = os.path.join(OUT, "review", "build"); os.makedirs(IMG, exist_ok=True)
SL = json.load(open(f"{PK}/slices.json"))
PJ = {p["name"]: p for p in json.load(open(f"{OUT}/parts.json"))["parts"]}
NEW, NEW2, ARROW, CARD, BLUE = "#ef8f3a", "#f2c14e", "#d0021b", "#c9a06a", "#7fb0e0"
COL = dict(frame="#8b9199", deck="#c5ccd4", deck2="#c5ccd4", leg_carrier="#aab2bb", cell_1="#7fb685", cell_2="#7fb685", bms_2s="#90be6d", tail_plate="#6f767e", nose="#5f6670",
           righting_leg="#a5adb6", hatch="#cfe3f2", cover_top="#dceaf5", cover_belly="#dceaf5")
COL.update({n: BLUE for n in ("vtx", "ina219", "bno085", "mp1584", "drv8833_1", "drv8833_2", "xiao", "capacitor", "jst_loop", "jst_charge", "jst_plug", "drill_lead_L", "drill_lead_R", "drill_lead_L_span",
                              "drill_lead_R_span", "drill_leg_L_lead", "drill_leg_R_lead", "contacts_front_spring", "contacts_mid_strip", "contacts_rear_plate")})     # blue: electronics, not in the plastic build
def M(n):
    p = PJ[n]; d = np.load(f"{OUT}/{n}.npz"); q = PJ[p["parent"]] if p.get("parent") else p
    return trimesh.Trimesh(np.asarray(d["v"], float) + np.array(q.get("pos") or (0, 0, 0)), d["f"], process=False)
def mv(m, d): m = m.copy(); m.apply_translation(d); return m
def turned(m, piv, deg, sgn=1):
    m = m.copy(); m.apply_transform(trimesh.transformations.rotation_matrix(math.radians(sgn * deg), [0, 1, 0], piv)); return m
def vf(m): return (np.asarray(m.vertices, float), np.asarray(m.faces))
def arrow(a, b, r=0.9):                                              # from a to b, the head at b
    a, b = np.array(a, float), np.array(b, float); d = b - a; L = np.linalg.norm(d); h = min(4.2 * r, 0.55 * L)
    c = trimesh.creation.cylinder(radius=r, height=L - h, sections=20); c.apply_translation([0, 0, (L - h) / 2])
    k = trimesh.creation.cone(radius=2.3 * r, height=h, sections=24); k.apply_translation([0, 0, L - h])
    m = trimesh.util.concatenate([c, k]); m.apply_transform(trimesh.geometry.align_vectors([0, 0, 1], d / L)); m.apply_translation(a); return m
def cut_level(m, z):                                                 # everything above z cut away, the cut closed
    import manifold3d as m3
    a = m3.Manifold(m3.Mesh(vert_properties=np.asarray(m.vertices, np.float32), tri_verts=np.asarray(m.faces, np.uint32))).trim_by_plane((0, 0, -1), -z).to_mesh()
    return trimesh.Trimesh(np.asarray(a.vert_properties)[:, :3], np.asarray(a.tri_verts), process=False)
def cut_x(m, x):                                                     # everything towards the tail of x cut away, the cut closed
    import manifold3d as m3
    a = m3.Manifold(m3.Mesh(vert_properties=np.asarray(m.vertices, np.float32), tri_verts=np.asarray(m.faces, np.uint32))).trim_by_plane((-1, 0, 0), -x).to_mesh()
    return trimesh.Trimesh(np.asarray(a.vert_properties)[:, :3], np.asarray(a.tri_verts), process=False)
def spin(m, piv, deg):                                               # round its own long axis
    m = m.copy(); m.apply_transform(trimesh.transformations.rotation_matrix(math.radians(deg), [1, 0, 0], piv)); return m
def flip(m): m = m.copy(); m.apply_transform(np.diag([1.0, -1.0, -1.0, 1.0])); return m      # belly up on the table
def card_roll(x, z0):                                                # stands in for a right-angle motor in the first build: 10 thick, 33 long (checked in the meshes: it fits both pockets, 0.5 of room at the top)
    m = trimesh.creation.annulus(1.2, 5.0, 33.0, sections=40); m.apply_translation([x, 0, z0 + 16.5]); return m
def screws(): return sorted(M("screws").split(only_watertight=False), key=lambda m: tuple(m.centroid))
def fam(s): return [f"drill_leg_{s}"] + [f"drill_leg_{s}_{k}" for k in ("auger", "motor", "shaft", "nut", "wire")]
def pic(tag, have, new, at, dist, az, el, arrows=(), marks=(), w=1200, h=760, r=0.9, seg=(), clip=None, size=27):
    """have: names already in; new: [(name or mesh, offset[, colour])]"""
    fn = f"{IMG}/{tag}.jpg"
    if ONLY and tag not in ONLY and os.path.exists(fn): return fn
    ms = [(n, vf(M(n)), COL.get(n, "#b9c0c8")) for n in have]
    for i, it in enumerate(new):
        m = M(it[0]) if isinstance(it[0], str) else it[0]; ms.append((f"new{i}", vf(mv(m, it[1])), it[2] if len(it) > 2 else NEW))
    ms += [(f"arr{i}", vf(arrow(a, b, r)), ARROW) for i, (a, b) in enumerate(arrows)]
    v = K.view(fn, at, dist, az, el, w=w, h=h, shadow=0, **({"clip": clip} if clip else {})); K.shots(ms, [v])
    if marks: K.label_view(v, marks, size=size)
    print(tag, flush=True); return K.trim(fn)

E0 = ["contacts_front_spring", "contacts_mid_strip", "contacts_rear_plate"]
SC = screws()
def screw_near(p): return min(SC, key=lambda m: np.linalg.norm(m.centroid - np.array(p)))
IN = ["frame"] + E0 + ["bms_2s"]
ELF = "contact_bridge" in PJ                                          # print round 11: soft bridge, soft rings, key, camera dummy
if ELF: IN += ["contact_bridge", "spring_collar"]
P = {}
# what is what: the labelled picture of the plate (filepics37.py), and left or right
P["names"] = f"{IMG}/names.jpg"
if os.path.exists(f"{PK}/pictures/3_dart_test_build_PLA.jpg"): shutil.copy(f"{PK}/pictures/3_dart_test_build_PLA.jpg", P["names"])
P["LRa"] = pic("LRa", [], [(mv(M("cap_L"), (0, 14, 0)), (0, 0, 0)), ("drill_leg_L", (0, 0, 0)), ("drill_leg_R", (0, 0, 0), "#b9c0c8"), (mv(M("cap_R"), (0, -14, 0)), (0, 0, 0), "#b9c0c8")], (50, 0, 6), 165, 180, 25, (),
                [("LEFT cap", (160, 50), (42, 42, 18)), ("LEFT arm", (430, 50), (55, 23, 19)), ("RIGHT arm", (770, 50), (55, -23, 19)), ("RIGHT cap", (1040, 50), (42, -42, 18)), ("flat finger", (600, 640), (45, 16, 2))], h=700)
AL, AR = np.array([60.0, 23, 11]), np.array([60.0, -23, 11])
P["LRb"] = pic("LRb", [], [(mv(spin(M("drill_leg_L_auger"), AL, 90), (0, -8, 0)), (0, 0, 0)), (mv(spin(M("drill_leg_R_auger"), AR, 90), (0, 8, 0)), (0, 0, 0), "#b9c0c8")], (100, 0, 11), 215, -90, 75, (),
                [("LEFT drill: 1 dimple", (170, 60), (70.7, 15, 20)), ("RIGHT drill: 2 dimples", (190, 640), (73, -15, 20))], h=700)
# 0: the five brass inserts
INS = sorted(M("inserts").split(only_watertight=False), key=lambda m: tuple(m.centroid)); ins_near = lambda p: min(INS, key=lambda m: np.linalg.norm(m.centroid - np.array(p)))
P["0a"] = pic("0a", ["frame"], [(q, (0, 0, 0)) for q in INS], (47, 20, 6), 112, 75, 15, (),
              [("insert here, down on the floor of the pocket", (380, 60), (38.5, 24.4, 9.3)), ("this pocket stays empty", (820, 660), (34.7, 25, 6.2)), ("nose", (1110, 380), (18, 20, 0))], h=720)
P["0b"] = pic("0b", ["frame"], [(q, (0, 0, 0)) for q in INS], (152, 0, 0), 125, 25, 22, (), [("two inserts, level", (420, 40), tuple(ins_near((153, 15, 3)).centroid + np.array([2.5, 0, 0])))], w=800, h=700, size=32)
P["0c"] = pic("0c", [], [(flip(M("frame")), (0, 0, 0), COL["frame"])] + [(flip(q), (0, 0, 0)) for q in INS], (44, 0, 6), 175, 238, 50, (),
              [("one insert, on the floor of the hollow", (400, 40), tuple(flip(ins_near((23, 0, -12))).centroid + np.array([0, 0, 2.5]))), ("nose", (110, 420), (15, 0, 8))], w=800, h=700, size=32)
P["1"] = pic("1", ["frame"], [("contacts_front_spring", (0, 0, 26)), ("contacts_rear_plate", (0, 0, 26)), *([("contact_bridge", (0, 0, 26)), ("spring_collar", (0, 0, 14))] if ELF else []), ("bms_2s", (0, -3, 30), NEW2)], (100, 0, 6), 300, 62, 38,
             [((61, 0, 34), (61, 0, 20)), ((138, 0, 34), (138, 0, 20))], [("plate on the soft bridge" if ELF else "plate (rear)", (260, 60), (138, 0, 22)), ("thin battery board, on edge", (600, 60), (88, 8, 27)), ("spring (front)", (960, 60), (61, 0, 22))])
if ELF:                                                               # round 11: both ends of the battery bay close up, and the cells in their order
    ORG = "#f0932b"
    P["1f"] = pic("1f", ["frame"], [("contacts_front_spring", (0, 0, 22), "#8f979f"), ("spring_collar", (9, 0, 22))], (62, 0, 0), 92, 28, 38, [((68, -11, 24), (68, -11, 13))],
                  [("spring, flat side to the wall", (330, 60), (59, 0, 17)), ("soft collar over its thin end", (860, 60), (69.6, 4, 16.5)), ("higher side up, longer corner to the left", (760, 700), (69.6, 8, 14.5))], w=1100, h=760, size=30)
    P["1r"] = pic("1r", ["frame"], [("contact_bridge", (0, 0, 24)), ("contacts_rear_plate", (-9, 0, 24), "#8f979f")], (136, 0, 0), 92, 152, 40, [((131, -11, 24), (131, -11, 13))],
                  [("soft bridge, legs to the wall", (330, 60), (136, 4, 19)), ("flat plate, between its raised edges", (800, 700), (127, 0, 15))], w=1100, h=760, size=30)
    O_ = [("contacts_front_spring", -22, "#8f979f"), ("spring_collar", -16, NEW), ("cell_1", 0, "#7fb685"), ("cell_ring_1", 11, NEW), ("contacts_mid_strip", 19, "#8f979f"), ("cell_2", 29, "#9fcf8f"), ("cell_ring_2", 41, NEW), ("contacts_rear_plate", 49, "#8f979f"), ("contact_bridge", 58, NEW)]
    at_ = lambda n: tuple(M(n).centroid + np.array([dict((a, b) for a, b, _ in O_)[n], 0, 0]))
    P["7o"] = pic("7o", [], [(n, (d, 0, 0), c) for n, d, c in O_], (118, 0, -8), 330, 62, 24, [((40, 0, 22), (14, 0, 22))],
                  [("NOSE this way", (1050, 130), (18, 0, 22)), ("spring", (1130, 330), at_("contacts_front_spring")), ("collar", (1120, 570), at_("spring_collar")), ("cell 1: FLAT end to the spring", (880, 700), (70, 9, -10)), ("soft ring", (690, 90), tuple(M("cell_ring_1").centroid + np.array([11, 0, 6]))),
                   ("strip", (560, 180), tuple(M("contacts_mid_strip").centroid + np.array([19, 0, 6]))), ("cell 2: BUTTON to the plate", (440, 700), (150, 9, -10)), ("soft ring", (330, 230), tuple(M("cell_ring_2").centroid + np.array([41, 0, 6]))), ("plate", (120, 330), at_("contacts_rear_plate")), ("soft bridge", (120, 620), at_("contact_bridge"))], h=760, size=26)
hold = ["leg_carrier", "n20_leg", "leg_shaft"]
P["3"] = pic("3", IN, [("leg_carrier", (0, 0, -34)), ("n20_leg", (0, 0, -34), NEW2), ("leg_shaft", (0, 0, -34), "#8f979f"), (screw_near((23, 0, -14)), (0, 0, -52), "#8f979f")], (52, 0, -14), 270, 240, -14,
             [((45, 0, -44), (45, 0, -26))], [("holder with the motor", (260, 640), (33, 0, -40)), ("1 screw", (560, 700), (23, 0, -62)), ("nose", (160, 330), (15, 0, -5))])
P["3t"] = pic("3t", ["frame"], [("leg_carrier", (0, 0, -34)), (card_roll(33, -14.7 - 34), (0, 0, 0), CARD), (screw_near((23, 0, -14)), (0, 0, -52), "#8f979f")], (52, 0, -14), 270, 240, -14,
              [((45, 0, -44), (45, 0, -26))], [("card roll", (700, 440), (33, 0, -19)), ("holder", (300, 600), (33, 0, -44)), ("foot", (300, 680), (23, 0, -51)), ("1 screw", (560, 720), (23, 0, -62)), ("nose", (160, 330), (15, 0, -5))])
IN += hold
P["4"] = pic("4", IN, [("n20_deploy", (0, 0, 40), NEW2), ("deploy_shaft", (0, 0, 40), "#8f979f")], (62, 0, 14), 260, 62, 32,
             [((74, 0, 50), (74, 0, 26))], [("second right-angle motor, box end up", (820, 60), (50, 0, 48))])
P["4t"] = pic("4t", ["frame", "leg_carrier"], [(card_roll(50, -18.3 + 38), (0, 0, 0), CARD)], (62, 0, 14), 260, 62, 32, [((74, 0, 50), (74, 0, 26))], [("second card roll, standing", (820, 60), (50, 0, 48))])
IN += ["n20_deploy", "deploy_shaft"]
P["5"] = pic("5", IN, [("jst_loop", (24, 0, 0)), ("jst_charge", (24, 0, 0)), ("capacitor", (0, 0, 22), NEW2)], (146, 0, 0), 190, 38, 34,
             [((190, 14, -13), (170, 14, -13)), ((144, 12, 34), (144, 12, 16))], [("2-pin (left)", (930, 640), tuple(M("jst_loop").centroid + np.array([24, 0, 0]))), ("3-pin (right)", (330, 700), tuple(M("jst_charge").centroid + np.array([24, 0, 0]))),
                                                ("capacitor", (300, 60), tuple(M("capacitor").centroid + np.array([0, 0, 22])))])
IN += ["jst_loop", "jst_charge", "capacitor"]                 # (jst_plug, the ON switch, goes in for the last picture)
P["8"] = pic("8", IN, [("cell_1", (0, 0, 30), "#7fb685"), ("cell_2", (0, 0, 30), "#7fb685"), ("cell_pad_1", (0, 1, 44)), ("cell_pad_2", (0, -1, 44))] + ([("cell_ring_1", (0, 0, 30)), ("cell_ring_2", (0, 0, 30))] if ELF else []), (98, 0, 12), 300, 62, 40,
             [((142, 0, 58), (142, 0, 36))], [("clamp 2: left side", (240, 60), tuple(M("cell_pad_2").centroid + np.array([0, -1, 44]))), ("clamp 1: right side", (930, 60), tuple(M("cell_pad_1").centroid + np.array([0, 1, 44])))])
IN += ["cell_1", "cell_2", "cell_pad_1", "cell_pad_2"] + (["cell_ring_1", "cell_ring_2"] if ELF else [])      # the cells go in only now (steps 7 and 8), after the trays were tested on the bench
P["9t"] = pic("9t", ["frame"], [("deck2", (92, 0, 8), NEW2), ("deck", (92, 0, -4))], (146, 0, 2), 400, 52, 30, [((206, 0, 30), (176, 0, 30))],
               [("upper tray: 4 windows", (330, 90), (200, 0, 17)), ("lower tray: broad tongue in front", (420, 700), (215, 6, -2.4)), ("nose", (1080, 230), (20, 0, 10))], r=1.4)
D1 = ["deck", "vtx", "ina219", "bno085"]; D2 = ["deck2", "mp1584", "drv8833_1", "drv8833_2", "xiao"]
P["9"] = pic("9", IN, [(n, (92, 0, 0), NEW if n.startswith("deck") else BLUE) for n in D1 + D2], (146, 0, 0), 400, 52, 26,
             [((206, 0, 26), (176, 0, 26))], [("both trays together, from the tail", (820, 70), (215, 0, 12))], r=1.4)
IN += D1 + D2
P["13"] = pic("13", IN, [("coupler_L", (0, 24, 0)), ("coupler_R", (0, -24, 0))], (56, 0, 8), 230, 40, 34, [((50, 78, 11), (50, 60, 11)), ((50, -78, 11), (50, -60, 11))],
              [("flat side UP", (860, 80), tuple(M("coupler_L").centroid + np.array([0, 24, 4]))), ("this end goes in first (small hole)", (300, 60), (50, -30.5, 11))], size=30)
IN += ["coupler_L", "coupler_R"]
# 14: the drill, apart along its own axis
piv = np.array(PJ["drill_leg_L"]["pos"], float); X = lambda d: (d, 0, 0)
nut = sorted(M("drill_leg_L_nut").split(only_watertight=False), key=lambda m: m.centroid[0])
P["14"] = pic("14", [], [("drill_leg_L", (0, 0, 0), "#a5adb6"), ("drill_leg_L_motor", X(42), NEW2), ("drill_leg_L_shaft", X(42), "#8f979f"), ("drill_leg_L_nut", X(42)), ("drill_leg_L_auger", X(100), "#b9c0c8"),
                           ("drill_leg_L_wire", (100, 0, 26), "#d0021b")], (116, 31, 12), 350, 90, 24, (),
               [("arm", (1090, 130), (52, 34, 14)), ("drill motor", (820, 90), (102, 34, 14)), ("nut and brass insert", (640, 560), tuple(M("drill_leg_L_nut").centroid + np.array([42, 0, 0]))),
                ("drill", (220, 560), (205, 34, 11)), ("bent paperclip", (420, 60), tuple(M("drill_leg_L_wire").centroid + np.array([100, 0, 26])))], h=700)
# 14 in the first build: arm, drill and paperclip only; and the way of the paperclip, cut open
P["14t"] = pic("14t", [], [("drill_leg_L", (0, 0, 0)), ("drill_leg_L_auger", X(42), NEW2), ("drill_leg_L_wire", (42, 0, 26), "#d0021b")], (92, 31, 10), 260, 90, 24, [((112, 30, 33), (92, 30, 33))],
                [("arm", (1010, 140), (52, 34, 14)), ("groove for the paperclip", (860, 640), (60.6, 31, 9)), ("drill", (240, 560), (150, 32, 11)), ("paperclip, bent", (420, 60), tuple(M("drill_leg_L_wire").centroid + np.array([42, 0, 26])))], h=700)
P["14c"] = pic("14c", [], [(cut_x(M("drill_leg_L_auger"), 60.65), (0, 0, 0), "#dfe5ec"), (cut_x(M("drill_leg_L"), 60.65), (0, 0, 0), "#8b9199"), ("drill_leg_L_wire", (0, 0, 0), "#d0021b")], (60.6, 21, 9), 66, 0, 8,
                [((61.2, 2.5, 2.9), (61.2, 13.5, 2.9))], [("1 push it in here", (240, 640), (61, 6, 2.9)), ("2 it runs round inside", (860, 60), (61, 28.6, 16.8)), ("3 bend the end into the slot", (240, 380), (61, 16.0, 6.1)), ("drill", (1000, 640), (61, 31.2, 6.8)),
                ("arm", (900, 340), (61, 25, 13))], h=720, r=0.35)
POD = lambda s: fam(s)
cL, cR = screw_near((40, 30, 9)), screw_near((40, -30, 9))
P["15a"] = pic("15a", IN + POD("R") + ["cap_R"], [(n, (0, 30, 0), NEW if n == "drill_leg_L" else NEW2 if "auger" in n else "#8f979f") for n in POD("L")] + [("cap_L", (0, 62, 0)), (cL, (0, 84, 0), "#8f979f")], (80, 28, 2), 390, 60, 26,
               [((70, 96, 30), (70, 72, 30))], [("the arm slides onto the round shaft", (300, 80), (56, 58, 16)), ("cap", (930, 90), (46, 91, 13)), ("1 screw", (980, 660), tuple(cL.centroid + np.array([0, 84, 0])))])
IN += POD("L") + POD("R") + ["cap_L", "cap_R"]
LD = ["drill_lead_L", "drill_lead_R", "drill_lead_L_span", "drill_lead_R_span"]
P["15b"] = pic("15b", IN, [(n, (0, 0, 0), "#d0021b") for n in LD], (80, 4, 12), 170, 62, 44, (),
              [("in through the narrow slot", (300, 60), (61, 12, 15)), ("spare loop beside the boards", (860, 60), (90, -10, 12.5))])
IN += LD
P["16"] = pic("16", IN, [("hatch", (4, 0, 24))], (60, 0, 12), 210, 48, 36, [((58, 0, 36), (58, 0, 22)), ((70, 0, 20), (60, 0, 20))], [("1 down, 2 forward", (860, 80), (62, 0, 38))])
IN += ["hatch"]
P["17"] = pic("17", IN, [("cover_belly", (70, 0, -26), NEW2), ("cover_top", (70, 0, 26))], (125, 0, 0), 420, 50, 16, [((226, 0, 58), (190, 0, 58)), ((226, 0, -38), (190, 0, -38))],
              [("top cover", (900, 70), (150, 0, 44)), ("belly cover", (900, 700), (150, 0, -46))], r=1.4)
IN += ["cover_belly", "cover_top"]
# 18: the rope round the post, cut level through the tunnel
P["18"] = pic("18", [], [(cut_level(M("frame"), -3.0), (0, 0, 0), "#aab2bb"), ("tow_line", (0, 0, 0), "#d0021b")], (153, 0, -3), 66, 0, 62, (), [("the post, part of the frame", (300, 60), (154.4, 0, -3)), ("out here", (200, 420), (157, -4.4, -3)), ("in here (the dart's left hole)", (1000, 420), (157, 4.4, -3)), ("knot", (1000, 640), (166.5, 1.5, -1))], h=700)
sL, sR = screw_near((158, 14.85, 3.4)), screw_near((158, -14.85, 3.4))
P["19"] = pic("19", IN + ["tow_line"], [("tail_plate", (24, 0, 0)), (sL, (46, 0, 0), "#8f979f"), (sR, (46, 0, 0), "#8f979f")], (158, 0, 0), 230, 34, 20, [((206, 0, 16), (190, 0, 16))],
              [("2 screws", (980, 560), tuple(sL.centroid + np.array([46, 0, 0]))), ("rope out of the middle slot", (280, 690), (190, 1.5, -3))])
IN += ["tail_plate"]
if ELF:
    P["19k"] = pic("19k", [n for n in IN if n not in ("cover_top",)], [("on_key", (17, 0, 0), "#f2c200"), ("jst_plug", (17, 0, 0), "#d0021b")], (164, 1, -9), 105, 28, 22, [((186, 3, 0), (175, 3, 0))],
                   [("thin finger into the slot", (900, 90), tuple(np.array([168, 9, -13]))), ("ON plug, its wire round the key", (820, 700), tuple(M("jst_plug").centroid + np.array([17, 0, 0]))), ("block: covers the charge socket", (270, 700), (175.4, -4, -12))], w=1100, h=760, size=28)
P["20a"] = pic("20a", IN, [("righting_leg", (0, 0, 24))], (85, 0, 14), 340, 58, 34, [((60, 0, 60), (60, 0, 44))], [("the leg, from above", (900, 70), (70, 0, 44))])
cp = M("leg_coupler_L")
OFFL = [n for n in IN if n != "cap_L"]
P["20b"] = pic("20b", OFFL + ["righting_leg"], [(cp, (0, 24, 0)), (cL, (33 - 38.5, 33.75 - 20.05, 14.5 - 9.3), "#8f979f")], (38, 10, 12), 150, 66, 34,
               [((38, 50, 14.5), (38, 40, 14.5))], [("small six-sided piece", (300, 60), tuple(cp.centroid + np.array([0, 24, 0]))), ("straight in through this groove", (840, 60), (33, 20, 15)), ("the cap's screw as a handle", (820, 700), (33, 43, 14.5))])
P["20c"] = pic("20c", OFFL + ["righting_leg", "leg_coupler_L", "leg_coupler_R", "leg_shaft"], [("cap_L", (0, 26, 0)), (cL, (0, 46, 0), "#8f979f")], (42, 14, 8), 190, 52, 30,
               [((66, 66, 6), (66, 48, 6))], [("cap", (930, 90), (46, 55, 13)), ("its finger goes into the groove", (260, 60), (33, 40, 15)), ("1 screw", (820, 700), tuple(cL.centroid + np.array([0, 46, 0])))])
IN += ["righting_leg", "leg_coupler_L", "leg_coupler_R"]
P["21"] = pic("21", IN, [("nose", (-34, 0, 0)), ("camera_dummy", (-16, 0, 0)) if ELF else ("camera", (-16, 0, 0), BLUE)], (52, 0, 0), 330, 128, 20, [((-30, 0, 24), (-8, 0, 24))], [("soft nose, clicks on", (900, 80), (-26, 0, 12)), ("soft dummy (later the camera)" if ELF else "camera (later)", (900, 700), (0, 0, -8))], r=1.2)
IN += ["nose", "screws", "tow_line", "jst_plug"] + (["on_key", "camera_dummy"] if ELF else [])
P["22a"] = pic("22a", IN, [], (80, 0, 2), 330, 128, 24, h=600)
DEP = [n for n in IN if PJ[n].get("parent") not in ("drill_leg_L", "drill_leg_R", "righting_leg") and n not in ("drill_leg_L", "drill_leg_R", "righting_leg")]
def moved(n):
    q = PJ[PJ[n]["parent"]] if PJ[n].get("parent") else PJ[n]; a = max(q["deg"], key=abs); return turned(M(n), q["pos"], a, q.get("sgn", 1))
P["22b"] = pic("22b", DEP, [(moved(n), (0, 0, 0), COL.get(n, "#ef8f3a" if "auger" in n else "#a5adb6")) for n in IN if n not in DEP], (62, 0, -6), 400, 128, 16, h=640)

T, Dp = (SL[k] for k in ("T_PLA_test_build", "D_TPU_nose_clamps"))
hm = lambda h: "%d h %02d min" % (int(h + 1 / 120), round((h + 1 / 120) % 1 * 60 // 5 * 5)) if h >= 1 else "%d min" % (round(h * 12) * 5)
def step(n, title, img, w, *txt):
    """a heading, the picture(s), then the paragraphs; img: a tag, a list of (tag, width) or a dict(side=[(tag, caption), ...], w=total width)"""
    out = [("h", f"{n}  {title}")]
    if isinstance(img, dict): out.append(("imgs", [(P[t], c) for t, c in img["side"]], img["w"]))
    elif img: out += [("img", P[i], w_, None) for i, w_ in ([(img, w)] if isinstance(img, str) else img)]
    return out + [("p", t) for t in txt]
bl = ([("box", R.WARN_DRILLS + " " + R.WARN_WAIT),
       ("p", "**This sheet is for print round " + R.rnd(PK) + "** (the new black parts, covers and drills). The three builds below are something else: the three times you build a dart. "
             "The first and second build are for the first plastic dart with its own drills. The new parts are for the third build. The pictures show the new body; into the first plastic body everything goes the same way."),
       ("p", R.new(PK).replace("<b>", "**").replace("</b>", "**"))] if TEN else []) + [
 ("p", "Every building step as a picture. **Orange and yellow** is what goes in now, the **red arrow** is the way it goes. **Blue and green** are boards, wires and battery cells: they come later, do not look for them in the first build."),
 ("p", "**Left and right:** put the dart on its belly with the nose pointing at you. Its left is on your left."),
 ("p", "**First** clean the new parts and try every joint dry. The run sheet says how (its last pages). The step numbers here are the same as in section 4 of the run sheet, which has the small print." if TEN else
       "**First** do the sheet \"The big dart plate is done. Now what?\" (KEDGE_v37_after_the_print): cleaning and trying every joint dry. The step numbers here are the same as in section 4 of the run sheet, which has the small print."),
 ("h", "You build it three times"),
 ("t", [["", "First build: only the plastic", "Second build: with the four motors", "Third build: the real dart"],
        ["Why", "Does it fit? Does it swing by hand?", "Do the motors fit?", "It works."],
        ["Parts", "The big plate. No rubber parts, no electronics.", "The same plastic, plus the motors. No wires.", "Strong black parts, see-through covers, rubber parts, all boards and wires."],
        ["Steps", "0, 3, 4, 9, 13 to 20, 22", "2, 3, 4, 13 to 17, 19, 20, 22", "All of them, only after the first and second build are good"]], [16, 48, 50, 60]),
 ("h", "First build: only the plastic (for the first plastic dart)" if TEN else "First build: only the plastic. Start here"),
 ("p", "**You need:** the cleaned plastic parts, 5 screws M3 x 8 and the key that fits them, 5 brass inserts, the soldering iron, 3 paperclips, thin card (a cereal box), tape, pliers, side cutters, a knife, a fine flat file, a caliper. "
       "**Not today:** motors, nuts, battery cells, boards, glue. **Not printed yet, and not needed today:** the soft nose and the two soft battery clamps."),
 ("t", [["Step", "Do this in the first build", "Screws"],
        ["0", "Melt five brass inserts into the big body (the frame).", ""],
        ["3", "Push the leg motor's holder in, with a card roll in it instead of the motor.", "1"],
        ["4", "Stand the second card roll into the other motor pocket.", ""],
        ["9", "Slide in both trays, empty.", ""],
        ["13", "Push in the two thick round shafts.", ""],
        ["14", "Put each drill on its arm, with a paperclip. No motor, no nut.", ""],
        ["15", "Arms and hinge caps onto the body. Then the corner test.", "2"],
        ["16, 17", "Lid, belly cover, top cover.", ""],
        ["18", "The rope. You may leave it out today.", ""],
        ["19", "Tail cover.", "2"],
        ["20", "The leg. (It uses the two cap screws again.)", ""],
        ["22", "Swing everything by hand. Write down what is not right.", ""]], [20, 134, 20]),
 ("p", "**Skip today:** 1, 2, 5, 6, 7, 8, 10, 11, 12 and 21. **How to take it apart again** is after step 22."),
 ("p", "**If a part stops:** push with your thumbs only, never with a hammer. Take it out again, look for the shiny spot, file a little there, try again. The table \"Too tight or too loose?\" in the cleaning sheet" + (" of the first plastic dart (KEDGE_v37_after_the_print)" if TEN else "") + " says where to file. "
       "**Screws:** stop as soon as the part lies flat. A screw must never pull a part into its place."),
 *([("p", "**The black dart is first built DRY as well, exactly like this,** with the two card rolls and the rope. In that state come the bucket for each drill, the 8 kg on the rope and the first drops (run sheet section 9, page FIRST_DROPS). Then it comes apart once, and the third build starts.")] if ELF else []),
 ("h", "What is what"),
 ("img", P["names"], 150, "The big plate, seen from the front of the printer. The six-sided pieces are all the same, two are spares. In the first build the only small tool you need is the small round post (step 18)."),
 *([("p", "**Third build: the parts come from smaller files, the black ones in three goes, the body last.** The black parts, the covers and the drills look as above. New, and only for the third build:"),
      ("imgs", [(f"{PK}/pictures/3_dart_soft_parts_TPU.jpg", "The soft parts. The soft collar goes over the battery spring, the soft rings on the cells' buttons."), (f"{PK}/pictures/3_dart_key_of_the_ON_plug_PLA.jpg", "The key of the ON plug, printed twice: one is the spare.")], 174),
      ("p", "**No metal tool near the spring or the cells**, only fingers and a wooden stick.")] if ELF else []),
 ("h", "Left or right?"),
 ("imgs", [(P["LRa"], "Nose pointing at you, tubes away from you. The arm's flat finger hangs down on the side of the body."), (P["LRb"], "One small dimple is left, two are right. The threads also lean the other way.")], 174),
 ("p", "Arms and caps are mirror images: a left one does not fit on the right. **The drills are mirror images too, but a drill fits on the wrong arm and nothing stops you:** count the small dimples. Write L and R on all of them with a pen now. The two round shafts are the same part, and so are the six-sided pieces."),
 # ------------------------------------------------------------------------------------------------ the steps
 *step(0, "Five brass inserts (first and third build)", [("0a", 112)], None,
       "**One on each side, where the hinge caps go.** There are two round pockets close together. The insert goes into the one nearer to the tail, the one with a deep hole in its floor. **Push it down until it is level with the floor of the pocket. That is 2 mm deeper than the outside of the body.** If it stands higher, the cap can never lie flat."),
 ("imgs", [(P["0b"], "The tail: one left, one right of the opening, level with the surface."), (P["0c"], "Belly up: one near the nose, in front of the deep square hole. Level with the floor of its hollow.")], 174),
 ("p", "**First hold one insert to a ruler.** The holes are 4 mm wide, made for an insert about 4 mm wide and 5 mm long. **Is yours about 5 mm wide? Then melt nothing in, and send the number in the chat.** It can split the plastic. The holes are then drawn new."),
 ("p", "**The iron burns:** hold only its handle, put it back in its stand each time, open a window, glasses on, an adult at home. **How:** soldering iron at 220 °C (280 °C for the black parts of the third build). Stand the insert straight on the hole, put the iron into it and let it sink slowly, with almost no force. Then hold something flat and metal on it for 10 seconds; the flat head of a screw fits into the side pockets. **Right when** a screw goes in straight by hand and the insert does not turn. Keep the other two inserts cold, they belong to the drills (step 14, second build)."),
 *step(1, "Battery contacts, battery board, the body's own wires (third build)", "1", 118,
       "Solder their wires on first. The spring goes to the front, the flat plate to the back, each drops into its rim from above. The thin battery board stands on edge at the left wall: let it down 3 mm further in, then move it out to the wall. The wires of the two white sockets go out through the square holes at the tail, the sockets are soldered on out there. **No battery cells yet.** They go in at step 7, keep their place in the middle free of wires."),
 *([("imgs", [(P["1f"], "The front wall: spring and soft collar, both from above."), (P["1r"], "The rear wall: soft bridge first, then the flat plate.")], 174)] if ELF else []),
 ("h", "2  The two right-angle motors, on the table (second and third build)"),
 ("p", "**Tabs:** cut the two metal tabs on the back of both motors to about 2 mm and bend them flat, pointing outward, away from the little round bump in the middle. Uncut they stand in the way and the motor does not go into its pocket. Third build: solder a thin wire on each tab too, the wire leaving toward the bump."),
 ("p", "**Flat sides up:** each shaft has one flat side. It must look up when the motor stands with its box end up. You cannot turn these shafts by hand (never try with pliers, it breaks the gears). Hold two thin wires from **one normal AA battery (1.5 V, as in a TV remote)** to the two tabs for a moment, again and again, until the flat side looks up. **Never use a battery cell of the dart or the big battery of the rover for this:** they can burn when the two wires touch. The AA battery is too weak to turn the motor? Then use the small helper converter, as in docs/build/ELECTRONICS_BUILD.pdf, section 4.0 A."),
 ("p", "**Gauge:** drop each motor into the motor gauge (the small open tower from the same plate), round end down, box end up. It must hang on its shaft, and a strip of paper must slide under it. If not: stop, cut no shaft, send a photo in the chat."),
 *step(3, "Holder of the leg motor (all three builds)", dict(side=[("3t", "First build: a card roll in the holder"), ("3", "Second and third build: the leg motor")], w=174), None,
       "**First build, two card rolls:** cut two strips of thin card, 33 mm wide and about 15 cm long. Roll each one up tight until it is 10 mm thick (not more than 10.4) and tape it. The rolls take the place of the two right-angle motors. Without them the shafts slide inward, and with real motors you could not swing anything by hand.",
       "Stand one roll in the holder. The foot with the screw hole points to the nose. Push the holder straight up into the deep square hole until the foot lies in its hollow. Then one screw up through the foot. **Right when** the holder does not wobble and you can see the end of the roll through the two side openings near the nose. **If it stops half way,** there is still support plastic in the hole.",
       "**Second and third build, the motor:** first cut both ends of its shaft shorter, so that 4.5 mm stands out of the box on each side. Tip to tip it is then 19 mm. You cannot undo this, so do the gauge in step 2 first. **Safety glasses on.** Small hacksaw, hold the shaft end in the pliers, never the motor, and keep the metal dust away from it. The motor stands in the holder with the shaft up, its flat side up. Third build: the two wires go out at the back of the holder and up the passage behind it."),
 *step(4, "The second motor pocket (all three builds)", dict(side=[("4t", "First build: the second card roll"), ("4", "Second and third build: the motor that lowers the drills")], w=174), None,
       "**First build:** the card roll straight down into the pocket. **Right when** its top is about 2 mm lower than the long walls beside it.",
       "**Second and third build:** the motor straight down, box end up, flat side up. **Do not cut its shaft.** For now it stands 0.3 mm low on two small ledges, the two round shafts of step 13 lift it to its height. Third build: the wires go out under it, to the front and up behind the leg motor."),
 *step(5, "Sockets and capacitor (third build)", "5", 108, "Solder the capacitor's two wires on first and let them hang out of the tail on the right. The two white sockets go in from the tail, pins first, the side with the two slots toward the middle, until 1 mm still stands out."),
 ("h", "6  Wire the trays and test them on the table (third build)"),
 ("p", "No picture: this is soldering, the run sheet and the wiring guide show it. The two open frames (tray racks) hold the trays apart. Then the meter check, then the first power of the two trays alone, from the bench supply. **The bench supply and the battery cells are never connected at the same time.**"),
 *step("7, 8", "Battery cells and their soft clamps (third build)", [("7o", 150), ("8", 100)] if ELF else "8", 112,
       "**Why only now:** from here on the battery board and the 3-pin socket are live, even with the loop plug out, and one small computer already died because it was wired with the battery on.",
       "**Loop plug out, bench supply unplugged and taken away. USB out.** **7:** cell 1 (front), flat end to the spring. Then the thin metal strip. Cell 2, button to the rear plate. **8:** the two soft clamps: hold each one 1 mm toward the cell, push it down between cell and wall, then outward under the lip into its seat. **Right when** nothing rattles. Then the voltage check (run sheet).",
       "**Charging:** only as in docs/build/ELECTRONICS_BUILD.pdf, section 4.10, and on docs/safety/BATTERY_CARD.pdf. The 3-pin socket is the bare cells, with no fuse: two of its pins joined can start a fire."),
 *step(9, "The two trays (first and third build)", dict(side=[("9t", "First build: empty"), ("9", "Third build: with the boards on")], w=174), None,
       "The small corner marks look up, the broad tongue of the lower tray points to the nose. First build: slide in the lower tray first, under the lower pair of lips, then the upper tray, under the upper pair. The upper one jams at the very end: that is right, it is a wedge. **Right when** the small tongues of both trays stand about 1.5 mm out of the tail. If not, scrape the undersides of the lips again. Do not push on the thin tongues, push beside them.",
       "Third build: both together, wired. Tape over the 3-pin socket and the battery board's pads first."),
 ("p", "**10, 11 and 12 (third build):** the last joints with the loop plug out, then switch on while everything is open. Test which way each motor turns, then turn both motor shafts until their flat sides look up."),
 *step(13, "Two thick round shafts (all three builds)", "13", 112,
       "They are the same part. The end with the small hole goes in first, the flat side looks up. Push both in at the same time, one against the other. **Right when** about 15 mm stand out on each side. (First build: they touch the card roll and turn easily. Second and third build: they sit tight on the motor's shaft. In the pictures the blue boards are already on the tray, in the first build it is empty.)"),
 *step(14, "The two drills, on the table (all three builds)", "14t", 128,
       "**First build: only arm, drill and paperclip.** Left drill to left arm, right drill to right arm. Slide the drill over the arm's tube until it touches the shoulder. It must turn easily. If not, sand the tube where the support was.",
       "**The paperclip** stops the drill from coming off. Take a normal one, wire about 1 mm thick, not a jumbo clip. Straighten it, file one end round and bend it in a gentle curve round a thick marker pen."),
 ("img", P["14c"], 100, "The left drill cut open, seen from its tip. The right one is the mirror image."),
 ("p", "There is one small slanted hole near the drill's thick end (the dimples are only marks, they do not go through). Push the round end of the wire in along the slant and keep pushing, it runs round in a groove inside. Turning the drill a little helps. After about 40 mm it stops. Cut it 3 mm outside the hole and bend that end into the small slot beside the hole: nothing may stick out. **Right when** the drill turns freely and you cannot pull it off the arm. **If it stops after 10 mm:** the drill is not pushed on all the way, or there is still support plastic in the groove."),
 *step("14", "with the motor (second and third build)", "14", 128,
       "Cut the motor's two metal tabs to about 2 mm and fold them flat. Third build: first push the wires down through the hole in the arm, solder them on and mark them with a pen (the run sheet has the lengths).",
       "**Left motor:** hold the nut gauge with ONE notch round the shaft, flat against the motor. Turn a nut down onto the gauge, take the gauge off. Screw a cold brass insert on, down against the nut.",
       "**Right motor:** first screw a cold insert on, all the way to the motor. Then the gauge with TWO notches, flat against the motor, over the insert. Turn the nut down onto the gauge, take the gauge off. Turn the insert back up against the nut.",
       "**Tighten both:** pliers hold the nut. The block with the slit goes over the insert, squeeze it with other pliers and turn. Then the motor into the arm, back end first, the drill over it (the nut slips into a six-sided hole inside the drill) and the paperclip as above."),
 *step(15, "Arms and drills onto the body (all three builds)", "15a", 128,
       "The drill lies back along the body, its point to the tail. Then the arm slides onto the round shaft, flat side on flat side. Then the hinge cap: its long finger points inward and goes into the open groove on the nose side, its two round feet go into the two pockets, its big round hole goes over the end of the shaft. One screw. **Right when** the cap lies flat on the body and the arm still swings. **If the cap does not lie flat:** the insert stands too high (step 0), or the round feet need a little filing."),
 ("p", "**Now the corner test. First build: by hand. Second build: skip it. Third build: the motor swings the arms.** First build: turn the drill a little, swing the arm out by hand, back, turn a little more, swing again, once all the way round. The new body has a slope on both tail corners: the thread must not catch in any position. "
       "Does it catch? Then stop and look: a new drill on the first plastic body does that. As soon as the motors are in, they hold the arms: **never swing them by hand then.** In the third build the motor swings them (run sheet, section 9), a few times, the drill turned a little further each time, loop plug out while your hand is at the drill." if TEN else
       "**Now the corner test (first build):** turn the drill a little, swing the arm out by hand, back, turn a little more, swing again, once all the way round. If the thread catches at the rear corner of the body, file that corner to a slope, as the cleaning sheet shows. Without filing it catches in about half of all positions."),
 ("img", P["15b"], 104, "Third build only: the drill's two wires."),
 ("p", "Third build: the two wires go in from outside through the narrow upright slot, one above the other. From inside pull each one until its pen mark sits at the slot. Then lay the spare loop, solder them on the upper tray's rear small board and test that both drills turn the right way."),
 *step(16, "Lid (all three builds)", "16", 112, "The two thin tongues point to the nose. Swing both arms back along the body first. Then the lid goes down, and 4 mm forward: the tongues slip under the edge of the front block. **If it does not go down,** one of the round shafts does not have its flat side up. Never press on the tongues, they snap."),
 *step(17, "Covers (all three builds)", "17", 140, "The belly cover first (the smooth one), then the top cover (the one with the long groove). The end that stood on the printer's bed stays at the tail, the other end goes in first. Hook both long edges behind the lips of the body and push from the tail. **Right when** the end is level with the tail of the body. **If the last 4 mm do not go,** the thin rim from printing is still on."),
 *step(18, "Rope (first and third build)", "18", 100, "Seen from above, cut open, the nose is at the top of the picture. **The dart's left is on your right here.** You need thin rope, up to about 1.5 mm. No rope today? Leave it out, it can also go in later. It goes in at the left hole, round the thick post that is part of the body, and out at the right hole.",
       "**How:** bend the third paperclip round the small round post into a half ring and cut the rest off. Lay the last 6 mm of the rope along the outside of the ring and wrap thin tape round both. Push the free end of the ring into the left hole and keep following the curve until it comes out on the right. Pull the rope through, about 15 cm. (The two printed rope needles do the same job, they are the spares.)"),
 *step(19, "Tail cover (all three builds)", "19", 118, "The two deep round pockets for the screw heads are outside, the big opening is at the bottom. Rope in? Both ends go through the slot in the middle first. The small tongues of the trays go into the cover. Two screws. **Right when** it lies flat all round. If not, a tray or a cover is not pushed in all the way.",
       "Then tie the rope to itself close behind the dart, with a loop knot that does not slip (a bowline). On the test dart pull no more than 4 kg." + (" **The black dart gets weaker when it is warm or damp. Keep it in the shade and in a closed box, never in a car. Warmer than your hand, or a month in the open? Then pull 2 kg at most, not 4.**" if ELF else "")),
 *([("img", P["19k"], 100, "Third build: the ON plug sits in its key. The key goes in only with the tail cover on."),
      ("p", "**Key in: the dart is ON** and the charge socket is covered. So not now: only when the run sheet says so. Key out: the cap goes on the charge socket. **Look at the thin finger every time.** Bent or broken: throw the key away, take the spare.")] if ELF else []),
 *step(20, "Righting leg (all three builds)", "20a", 104, "Lay the leg down from above: the wide end over the tail, the two ears into the gaps at the front. The caps stay on for this."),
 ("img", P["20b"], 104, None),
 ("p", "**Now one side after the other.** Unscrew that hinge cap and pull it straight out; hold the arm, it stays on its shaft. Turn the same screw 3 or 4 turns into the small hole of a six-sided piece: now it is a handle. Push the piece straight in along the open groove, through the leg's ear, the end with the bigger hole first. "
       "**Second and third build:** rock the leg a little until the piece slips the last 4 mm onto the motor's shaft. If it does not, pull it out, turn it one side further and try again."),
 ("img", P["20c"], 104, None),
 ("p", "Unscrew the handle. Put the cap back on with the same screw: its long finger now stands behind the small piece. So this one screw holds the arm and the leg. **Right when** the cap lies flat again. **If it does not,** the small piece is not in far enough: do not pull it in with the screw, take the cap off and push the piece again. Then the other side."),
 *step(21, "Soft nose (third build)", "21", 108, f"Print the soft parts first (3_dart_soft_parts_TPU, about {hm(Dp['time_h'])}). Got them? Then you can try the nose on the plastic dart too. Push it on until it clicks, a firm pull takes it off again."),
 ("h", "22  Done: what to check"),
 ("imgs", [(P["22a"], "Folded, as it flies."), (P["22b"], "On the ground: the leg has turned it over, the drills are down.")], 174),
 ("p", "**After the first build, all by hand:**"),
 ("n", ["Swing both arms down until they stop (about 50 degrees) and back until they lie along the body. Nothing scrapes. Turn the drills a little and do it again.",
        "Lift the leg off the tail, up and over the nose, until it lies almost straight out in front. There it stops by itself. Do not push further.",
        "Shake it. The empty trays and the card rolls may rattle a little (the soft battery clamps are not in yet). Everything else sits firm.",
        "Write down every place that is too tight, too loose or that broke, with a photo."]),
 ("p", "**After the second build:** the motors now hold the arms and the leg. **Do not swing them by hand any more, that breaks the gears.** Check that everything closes as in the first build and that only the empty trays rattle."),
 ("pb",),
 ("h", "Taking it apart again"),
 ("p", "**Third build: loop plug out first, USB out, the cap on the 3-pin socket. The cells stay live inside.** Then follow the run sheet, section 5: it has the wires too. The list here is for the first and second build."),
 ("n", ["Nothing is glued. Something sticks? First look for a screw you forgot. Rope: untie it and pull one end.",
        "Leg, one side after the other: cap off (one screw, pull it straight out). Turn that screw 3 or 4 turns into the six-sided piece. With a motor inside, stop when you feel the shaft. Pull the piece straight out with pliers.",
        "Both pieces out? The leg lies flush, no finger gets under it. Turn the dart over, the leg falls into your hand.",
        "Slide the arms off sideways. Pull the two round shafts straight out (pliers, with tape round the shaft).",
        "Tail cover: two screws, pull it back.", "Both covers: slide them off over the tail.", "Lid: 4 mm back, then up. Do not lever at its tongues.",
        "Lift the card roll or the motor out of its pocket.", "Holder: one screw from below. Then hook a small screwdriver into the open slot at the nose end of its foot and lever it out.",
        "Trays: push the front edge of the upper tray toward the tail with a small screwdriver, then pull it out. The lower one the same way. Never pull at the thin tongues at the tail, they snap.",
        "Drill off its arm: lift the end of the paperclip out of its slot with a knife tip and pull the wire out with pliers."]),
 ("p", "**From the first build to the second build:** do all of this, only the trays may stay in. Then start the second build at step 2. The five inserts stay in. If a paperclip wire breaks, take a new one. The black body of the third build needs five new inserts."),
]
if TEN: bl = R.swap(bl, R.PICTURES)
if R.elf(PK): bl = R.swap(bl, R.picture_words(PK))
K.sheet(R.pdf(PK, "build_in_pictures"), "The dart, round %s: how it goes together" % R.rnd(PK) if TEN else "The dart: how it goes together", bl)
print("wrote", R.pdf(PK, "build_in_pictures"))
