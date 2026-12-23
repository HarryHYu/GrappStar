"""The dart's building steps in pictures (KEDGE_v37_build_in_pictures.pdf): one picture per step, the numbers of the run sheet's section 4, the new part in
orange, an arrow the way it goes in (the directions check37 --slides checks). .venv/bin/python buildsheet37.py OUT PACK [step,step to draw only these]"""
import sys, os, json, math
import numpy as np, trimesh
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "base"))
from tools import stage_kit as K
OUT, PK = sys.argv[1], sys.argv[2]; ONLY = set(sys.argv[3].split(",")) if len(sys.argv) > 3 else None
IMG = os.path.join(OUT, "review", "build"); os.makedirs(IMG, exist_ok=True)
SL = json.load(open(f"{PK}/slices.json"))
PJ = {p["name"]: p for p in json.load(open(f"{OUT}/parts.json"))["parts"]}
NEW, NEW2, ARROW = "#ef8f3a", "#f2c14e", "#d0021b"
COL = dict(frame="#8b9199", deck="#c5ccd4", deck2="#c5ccd4", leg_carrier="#aab2bb", cell_1="#7fb685", cell_2="#7fb685", bms_2s="#90be6d", tail_plate="#6f767e", nose="#5f6670",
           righting_leg="#a5adb6", hatch="#cfe3f2", cover_top="#dceaf5", cover_belly="#dceaf5")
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
IN = ["frame"] + E0
P = {}
P["1"] = pic("1", ["frame"], [("contacts_front_spring", (0, 0, 26)), ("contacts_rear_plate", (0, 0, 26))], (100, 0, 6), 300, 62, 38,
             [((61, 0, 34), (61, 0, 20)), ((138, 0, 34), (138, 0, 20))], [("spring (front)", (300, 60), (61, 0, 22)), ("plate (rear)", (880, 60), (138, 0, 22))])
hold = ["leg_carrier", "n20_leg", "leg_shaft"]
P["3"] = pic("3", IN, [("leg_carrier", (0, 0, -34)), ("n20_leg", (0, 0, -34), NEW2), ("leg_shaft", (0, 0, -34), "#8f979f"), (screw_near((23, 0, -14)), (0, 0, -52), "#8f979f")], (52, 0, -14), 270, 240, -14,
             [((45, 0, -44), (45, 0, -26))], [("motor in its holder", (260, 640), (33, 0, -40)), ("1 screw", (560, 700), (23, 0, -62))])
IN += hold
P["4"] = pic("4", IN, [("n20_deploy", (0, 0, 40), NEW2), ("deploy_shaft", (0, 0, 40), "#8f979f")], (62, 0, 14), 260, 62, 32,
             [((74, 0, 50), (74, 0, 26))], [("second right-angle motor, box end up", (820, 60), (50, 0, 48))])
IN += ["n20_deploy", "deploy_shaft"]
P["5"] = pic("5", IN, [("cell_1", (0, 0, 30), "#7fb685"), ("cell_2", (0, 0, 30), "#7fb685"), ("cell_pad_1", (0, 1, 44)), ("cell_pad_2", (0, -1, 44))], (98, 0, 12), 300, 62, 40,
             [((142, 0, 58), (142, 0, 36))], [("clamp 1: right side", (240, 60), tuple(M("cell_pad_1").centroid + np.array([0, 1, 44]))), ("clamp 2: left side", (930, 60), tuple(M("cell_pad_2").centroid + np.array([0, -1, 44])))])
IN += ["cell_1", "cell_2", "cell_pad_1", "cell_pad_2", "bms_2s"]
P["7"] = pic("7", IN, [("jst_loop", (24, 0, 0)), ("jst_charge", (24, 0, 0)), ("capacitor", (0, 0, 22), NEW2)], (146, 0, 0), 190, 38, 34,
             [((190, 14, -13), (170, 14, -13)), ((144, 12, 34), (144, 12, 16))], [("2-pin (left)", (930, 640), tuple(M("jst_loop").centroid + np.array([24, 0, 0]))), ("3-pin (right)", (420, 700), tuple(M("jst_charge").centroid + np.array([24, 0, 0]))),
                                                ("capacitor", (300, 60), tuple(M("capacitor").centroid + np.array([0, 0, 22])))])
IN += ["jst_loop", "jst_charge", "capacitor"]                 # (jst_plug, the ON switch, goes in for the last picture)
D1 = ["deck", "vtx", "ina219", "bno085"]; D2 = ["deck2", "mp1584", "drv8833_1", "drv8833_2", "xiao"]
P["9"] = pic("9", IN, [(n, (92, 0, 0), NEW if n.startswith("deck") else "#4f8fd0") for n in D1 + D2], (146, 0, 0), 400, 52, 26,
             [((206, 0, 26), (176, 0, 26))], [("both trays together, from the tail", (820, 70), (215, 0, 12))], r=1.4)
IN += D1 + D2
P["13"] = pic("13", IN, [("coupler_L", (0, 24, 0)), ("coupler_R", (0, -24, 0))], (56, 0, 8), 230, 40, 34, [((50, 78, 11), (50, 60, 11)), ((50, -78, 11), (50, -60, 11))],
              [("flat side UP", (860, 80), tuple(M("coupler_L").centroid + np.array([0, 24, 4])))])
IN += ["coupler_L", "coupler_R"]
# 14: the drill, apart along its own axis
piv = np.array(PJ["drill_leg_L"]["pos"], float); X = lambda d: (d, 0, 0)
nut = sorted(M("drill_leg_L_nut").split(only_watertight=False), key=lambda m: m.centroid[0])
P["14"] = pic("14", [], [("drill_leg_L", (0, 0, 0), "#a5adb6"), ("drill_leg_L_motor", X(42), NEW2), ("drill_leg_L_shaft", X(42), "#8f979f"), ("drill_leg_L_nut", X(42)), ("drill_leg_L_auger", X(100), "#b9c0c8"),
                           ("drill_leg_L_wire", (100, 0, 26), "#d0021b")], (116, 31, 12), 350, 90, 24, (),
               [("arm", (1090, 130), (52, 34, 14)), ("drill motor", (820, 90), (102, 34, 14)), ("nut and brass insert", (640, 560), tuple(M("drill_leg_L_nut").centroid + np.array([42, 0, 0]))),
                ("drill", (220, 560), (205, 34, 11)), ("bent paperclip", (420, 60), tuple(M("drill_leg_L_wire").centroid + np.array([100, 0, 26])))], h=700)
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
P["18"] = pic("18", [], [(cut_level(M("frame"), -3.0), (0, 0, 0), "#aab2bb"), ("tow_line", (0, 0, 0), "#d0021b")], (153, 0, -3), 66, 0, 62, (), [("the post, part of the frame", (300, 60), (154.4, 0, -3)), ("out here", (200, 420), (157, -4.4, -3)), ("in here (the left hole)", (1000, 420), (157, 4.4, -3)), ("knot", (1000, 640), (166.5, 1.5, -1))], h=700)
sL, sR = screw_near((158, 14.85, 3.4)), screw_near((158, -14.85, 3.4))
P["19"] = pic("19", IN + ["tow_line"], [("tail_plate", (24, 0, 0)), (sL, (46, 0, 0), "#8f979f"), (sR, (46, 0, 0), "#8f979f")], (158, 0, 0), 230, 34, 20, [((206, 0, 16), (190, 0, 16))],
              [("2 screws", (980, 560), tuple(sL.centroid + np.array([46, 0, 0]))), ("rope out of the middle slot", (280, 690), (190, 1.5, -3))])
IN += ["tail_plate"]
P["20a"] = pic("20a", IN, [("righting_leg", (0, 0, 24))], (85, 0, 14), 340, 58, 34, [((60, 0, 60), (60, 0, 44))], [("the leg, from above", (900, 70), (70, 0, 44))])
cp = M("leg_coupler_L")
OFFL = [n for n in IN if n != "cap_L"]
P["20b"] = pic("20b", OFFL + ["righting_leg"], [(cp, (0, 24, 0))], (38, 10, 12), 150, 66, 34,
               [((33, 52, 14.5), (33, 43, 14.5))], [("small six-sided piece", (300, 60), tuple(cp.centroid + np.array([0, 24, 0]))), ("straight in through this groove", (840, 60), (33, 20, 15))])
P["20c"] = pic("20c", OFFL + ["righting_leg", "leg_coupler_L", "leg_coupler_R", "leg_shaft"], [("cap_L", (0, 26, 0)), (cL, (0, 46, 0), "#8f979f")], (42, 14, 8), 190, 52, 30,
               [((66, 66, 6), (66, 48, 6))], [("cap", (930, 90), (46, 55, 13)), ("its finger goes into the groove", (260, 60), (33, 40, 15)), ("1 screw", (820, 700), tuple(cL.centroid + np.array([0, 46, 0])))])
IN += ["righting_leg", "leg_coupler_L", "leg_coupler_R"]
P["21"] = pic("21", IN, [("nose", (-34, 0, 0)), ("camera", (-16, 0, 0), "#4f8fd0")], (52, 0, 0), 330, 128, 20, [((-30, 0, 24), (-8, 0, 24))], [("soft nose, clicks on", (900, 80), (-26, 0, 12)), ("camera (later)", (900, 700), (0, 0, -8))], r=1.2)
IN += ["nose", "screws", "tow_line", "jst_plug"]
P["22a"] = pic("22a", IN, [], (80, 0, 2), 330, 128, 24, h=600)
DEP = [n for n in IN if PJ[n].get("parent") not in ("drill_leg_L", "drill_leg_R", "righting_leg") and n not in ("drill_leg_L", "drill_leg_R", "righting_leg")]
def moved(n):
    q = PJ[PJ[n]["parent"]] if PJ[n].get("parent") else PJ[n]; a = max(q["deg"], key=abs); return turned(M(n), q["pos"], a, q.get("sgn", 1))
P["22b"] = pic("22b", DEP, [(moved(n), (0, 0, 0), COL.get(n, "#ef8f3a" if "auger" in n else "#a5adb6")) for n in IN if n not in DEP], (62, 0, -6), 400, 128, 16, h=640)

T, Dp = (SL[k] for k in ("T_PLA_test_build", "D_TPU_nose_clamps"))
hm = lambda h: "%d h %02d min" % (int(h + 1 / 120), round((h + 1 / 120) % 1 * 60 // 5 * 5)) if h >= 1 else "%d min" % (round(h * 12) * 5)
def step(n, title, img, w, txt): return [("h", f"{n}  {title}")] + ([("img", P[i], w_, None) for i, w_ in ([(img, w)] if isinstance(img, str) else img)] if img else []) + [("p", txt)]
bl = [
 ("p", "Every building step as a picture. Orange and yellow is what goes in now, the red arrow is the way it goes. **Left and right:** put the dart on its belly with the nose pointing at you. Its left is on your left. "
       "The step numbers are the same as in section 4 of the run sheet; look there for the small print."),
 ("t", [["Test build in PLA", "The real build"],
        ["The files 3_dart_test_build (everything hard, one plate) and 3_dart_soft_parts. No wires, no electronics. It shows whether everything slides together and swings.", "The files 4 and 5 (real parts), with the drills and the soft parts you already have. After the test build is good. All steps, with the wiring."],
        ["Do the steps marked test, twice: first without the two right-angle motors, so the drills and the leg swing by hand, then with all four motors (no wires).", "Do every step. 8, 10, 11 and 12 have no picture: they are soldering and switching on."]], [87, 87]),
 ("p", f"Printing: the test build takes {hm(T['time_h'])}, the soft parts {hm(Dp['time_h'])}. You need 5 screws M3 x 8, 7 brass inserts, 2 M3 nuts, 3 paperclips and the small tools (they are on the test build's plate). From the drawer: a soldering iron, pliers, side cutters, tweezers, a sharp knife, a fine flat file, a small hacksaw, the 2.5 mm key for the screws, a caliper, one of the two small round battery cells (never the big flat battery) and two thin wires, a bit of card. No glue."),
 ("p", "**Before you start:** do the sheet \"The big dart plate is done. Now what?\" first (KEDGE_v37_after_the_print): cleaning, five measurements, trying every joint dry."),
 ("h", "0  Brass inserts first (test and real)"),
 ("p", "Already done after the cleaning sheet? Go on. Else: melt five inserts into the frame: one on each side where the caps go, two at the tail beside the opening, one from below in the front block. Soldering iron at 220 C for PLA, 280 C for the black PPA-CF. Slowly, until level. "
       "The other two inserts stay cold, they belong to the drills (step 14)."),
 *step(1, "Battery contacts (real only)", "1", 118, "Solder their wires first. The spring goes to the front, the flat plate to the back. Each drops into its rim from above."),
 ("h", "2  The two right-angle motors: tabs and flat sides (test and real)"),
 ("p", "Cut the two metal tabs on the back of both motors to about 2 mm and bend them flat, pointing outward, away from the little round bump in the middle. Uncut they stand in the way and the motor does not go into its pocket. Real build: solder a thin wire on each tab first, the wire leaving toward the bump."),
 ("p", "**Then turn the flat side of both shafts up, now, while the motors are still outside.** You cannot turn these shafts by hand (never try with pliers, it breaks the gears). Hold two thin wires from one small round battery to the two tabs for a moment, again and again, the wires never touching each other, until the flat side looks up when the motor stands with its box end up."),
 ("p", "**Before you cut any shaft:** drop each motor into the motor gauge (the small open tower from the same plate), round end down, box end up. It must hang on its shaft, and a strip of paper must slide under it. If not: stop, cut nothing, send a photo."),
 *step(3, "Leg motor (test and real)", "3", 118, "Cut its two shaft ends to 9.5 mm from the motor's middle. The motor stands in the holder with the shaft up. Push the holder up into the frame from below, then one screw up through its foot. "
       "In the real build the two wires go out at the back of the holder and up the passage behind it."),
 *step(4, "Second right-angle motor (test and real)", "4", 118, "It lowers the drills. Straight down into its pocket, box end up. Do not cut its shaft. For now it stands 0.3 mm low on two small ledges; the two round shafts of step 13 lift it to its height. Real build: the wires go out under it, to the front and up behind the leg motor."),
 *step("5, 6", "Batteries and their clamps (test and real)", "5", 118, "In the test build the bare batteries go in too, only to see that they fit. Battery 1 (front): flat end to the spring. Battery 2: button to the rear plate. Then the two soft clamps: hold each one 1 mm toward the battery, push it down between battery and wall, then outward under the lip into its seat. The batteries must not rattle. Real build: the thin battery board goes in BEFORE the batteries, on edge on the left: down a little further in, then 3 mm out to the wall."),
 *step(7, "Sockets and capacitor (real only)", "7", 112, "Solder the capacitor's two wires on first and let them hang out of the tail on the right. The two white sockets go in from the tail, pins first, the side with the two slots toward the middle, until 1 mm still stands out. (Their wires go out through the square holes first and are soldered on outside.)"),
 *step(9, "The two trays (test: empty trays)", "9", 140, "Real build: wire them on the table first, held apart by the two open frames (tray racks). Then push both in from the tail together, until the upper one sits firm."),
 ("p", "**11 and 12 (real only): switch on now**, while everything is open. Test which way each motor turns, then turn both motor shafts until their flat sides look up."),
 *step(13, "Two round shafts (test and real)", "13", 112, "They are the same part. Push them onto the motor's shaft from both sides at the same time, flat side up. **In the first round there is no motor between them:** put a strip of card, 11 mm wide and rolled up, in the middle, so that they cannot slide inward."),
 *step(14, "The two drills, on the table (test and real)", "14", 140, "**One small dimple on the drill's thick end is the LEFT drill, two dimples the RIGHT one.** **Which arm is left?** Hold the arm with its long flat finger down and the tube pointing away from you: the tube to the left of the round head is the LEFT arm. The two hinge caps are mirror images as well: only the right one lets its long finger go into the groove. Test and real: cut and fold the motor's two metal tabs. Real build: push the wires down through the hole in the arm and solder them on, then mark them with a pen (the run sheet has the lengths). "
       "Left drill: nut first, then the insert screwed tight against it. Right drill: insert first, then the nut (the two nut gauges set how far: one notch for left, two notches for right; the block with the slit turns the insert). Motor into the arm, back end first. Drill over it. The bent paperclip goes in through the small hole near the drill's thick end and round inside: now the drill turns but cannot come off."),
 *step(15, "Drills onto the dart (test and real)", [("15a", 128), ("15b", 112)], None, "The arm onto the round shaft, then its cap (the long finger goes into the empty groove) and one screw. Real build: the two wires first go in from outside through the narrow upright slot, one above the other. From inside pull each one until its pen mark sits at the slot. Then lay the spare loop, solder them on the upper tray's rear small board and test that both drills turn the right way."),
 ("p", "**Now the corner test (test build, first round):** turn the drill a little, swing the arm out by hand, back, turn a little more, swing again, once all the way round. If the thread catches at the body's rear corner, file that corner to a slope, as the cleaning sheet shows. In about half of all positions it does catch when the corner is not filed."),
 *step(16, "Lid (test and real)", "16", 112, "Down first, then 4 mm forward. If it does not go down, a flat side is not looking up."),
 *step(17, "Covers (test and real)", "17", 140, "Both slide on from the tail along the rails, the belly cover first."),
 *step(18, "Rope (test and real)", "18", 100, "Seen from above, cut open. The rope goes in at one hole, round the thick post that is part of the frame, and out at the other hole. Pull it through with a half ring: bend a paperclip round the small round post."),
 *step(19, "Tail cover (test and real)", "19", 118, "Both rope ends through the slot in the middle, cover on, two screws. Then tie the rope to itself close behind the dart. In the test build pull no more than 4 kg."),
 *step(20, "Righting leg (test and real)", [("20a", 118), ("20b", 112), ("20c", 118)], None, "Leg down into its groove. Then one side after the other: take that cap off again (one screw). Push the small six-sided piece straight in from the side, through the leg and onto the motor's shaft (screw an M3 screw a few turns into its end as a handle). Rock the leg a little until it slips on. Cap back on: its long finger now stands behind the small piece, so the one screw holds both the drill arm and the leg."),
 *step(21, "Nose (test and real)", "21", 112, "Push it on until it clicks."),
 ("h", "22  Done"),
 ("img", P["22a"], 118, "Folded, as it flies."), ("img", P["22b"], 118, "On the ground: the leg has turned it over, the drills are down."),
 ("h", "What to check on the test build"),
 ("n", ["First round, without the two right-angle motors (step 3: only the empty holder). They would hold the shafts so firmly that you cannot turn them by hand.",
        "Drills: down until they hit their stop, back until they lie flat along the body. Leg: from flat on the back to far over the nose. Nothing scrapes.", "Second round: take the leg, the drills, the lid and the round shafts off again, put the motors in and close it once more.", "The covers, the lid and the tail cover go on and off by hand.", "The nose clicks and comes off again.",
        "Shake it: nothing rattles that should sit firm.", "Write down every place that is too tight, too loose or that broke, with a photo."]),
]
K.sheet(f"{PK}/KEDGE_v37_build_in_pictures.pdf", "The dart: how it goes together", bl)
print("wrote", f"{PK}/KEDGE_v37_build_in_pictures.pdf")
