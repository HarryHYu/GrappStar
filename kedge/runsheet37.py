"""KEDGE v37 build-day run sheet PDF (plain black, Arial-metric font, for a first build).  python3 runsheet37.py out37 pack_v37
Step 0 is the fit coupon: print it first and pick the clearances before the big parts."""
import json, sys, os, math
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, Image, KeepTogether
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
OUT, PK = sys.argv[1], sys.argv[2]
_F = [("/System/Library/Fonts/Supplemental/Arial.ttf", "/System/Library/Fonts/Supplemental/Arial Bold.ttf"),
      ("/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf", "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf")]
_reg, _bold = next(f for f in _F if os.path.exists(f[0]))
pdfmetrics.registerFont(TTFont("Arial", _reg)); pdfmetrics.registerFont(TTFont("Arial-Bold", _bold))
J = json.load(open(OUT + "/parts.json")); P = J["P"]; C = json.load(open(OUT + "/check37.json")); MP = json.load(open(OUT + "/mass_props.json"))
PR = json.load(open(PK + "/print_report.json")); WJ = json.load(open(PK + "/wires.json"))
if os.path.exists(PK + "/slices.json"):                            # 22 Dec: real slicer hours and grams (sliceall37.py) instead of the volume estimate
    for k_, v_ in json.load(open(PK + "/slices.json")).items():
        if k_ in PR["plates"]: PR["plates"][k_].update(grams=v_["grams"], est_hours=v_["time_h"])
    PR["totals"] = dict(PR["totals"], **{q: sum(v[q] for k_, v in PR["plates"].items() if k_[0] in "ABCDE") for q in ("grams", "est_hours")})
HW = P["HARDWARE"]                                       # round 3: the bought hardware, counted from the CAD (retired37 checks it)
json.dump(dict(HW, rule="only M3 x 8 screws, M3 x 4 x 5 inserts, 2 M3 nuts, paperclips (Harry, 21 Dec: no buying)"), open(PK + "/hardware.json", "w"), indent=1)
B = ParagraphStyle("b", fontName="Arial", fontSize=9.5, leading=12.5, textColor=colors.black)
S = ParagraphStyle("s", parent=B, fontSize=8, leading=10)
H1 = ParagraphStyle("h1", parent=B, fontName="Arial-Bold", fontSize=15, leading=19, spaceAfter=4)
H2 = ParagraphStyle("h2", parent=B, fontName="Arial-Bold", fontSize=11.5, leading=15, spaceBefore=8, spaceAfter=3)
def p(t, st=B): return Paragraph(t, st)
def tbl(rows, widths, fs=8):
    st = ParagraphStyle("t", parent=B, fontSize=fs, leading=fs + 2)
    data = [[Paragraph(str(c), ParagraphStyle("th", parent=st, fontName="Arial-Bold") if i == 0 else st) for c in r] for i, r in enumerate(rows)]
    t = Table(data, colWidths=[w * mm for w in widths], repeatRows=1)
    t.setStyle(TableStyle([("GRID", (0, 0), (-1, -1), 0.4, colors.black), ("VALIGN", (0, 0), (-1, -1), "TOP"),
                           ("LEFTPADDING", (0, 0), (-1, -1), 3), ("RIGHTPADDING", (0, 0), (-1, -1), 3), ("TOPPADDING", (0, 0), (-1, -1), 2), ("BOTTOMPADDING", (0, 0), (-1, -1), 2)]))
    return t
def img(path, w_mm):
    from PIL import Image as PI
    if not os.path.exists(path): return p("(missing picture: %s)" % os.path.basename(path), S)
    im = PI.open(path); r = im.size[1] / im.size[0]
    return Image(path, width=w_mm * mm, height=w_mm * r * mm)
def steps(items, start=1): return [p("%d. %s" % (i + start, t)) for i, t in enumerate(items)]
fo = MP["totals"]["folded"]; W = {w["n"]: w for w in WJ["wires"]}
def wn(txt): return [w["n"] for w in WJ["wires"] if txt in w["to"] or txt in w["fr"]]
E = []
FIT = P.get("FIT", {})
# round 4: the assembly steps (section 4) by name, so every cross reference follows the order
ST = {k: i + 1 for i, k in enumerate(["contacts", "tabs", "legn20", "deployn20", "cells", "clamps", "jst", "module", "slidein", "joints", "leads", "lid", "covers",
                                      "line", "tailcover", "power", "flats", "dcouplers", "pods", "leg", "nose", "motion"])}
E += [p("KEDGE dart v37: build day run sheet", H1),
      p(f"Dart: one PPA-CF frame carries every load; translucent PETG covers slide on from the tail; TPU nose. 160 long, {2 * 32.4:.1f} wide with the pods folded. "
        f"Mass about {fo['mass_g']:.0f} g with the bought parts, no putty (everything printed at 100 %). Righting leg 0 to {P['LEG_DEG']:.0f}°, drill pods hinged at x 50, 0 to {P['DEPLOY_DEG']}°. "
        "v37 is the version from your PLA fit test: more clearance everywhere, the line round a post printed in the frame (threaded from outside through a U tunnel), the motors held by screws or their shafts, "
        "trays that seat firmly without a click, a nose that snaps on, no glue anywhere, and everything comes apart again (section 5). Every part was checked on the exact CAD meshes "
        "(nothing touches, the pods, the leg and the drill leads swing clear at 1° steps, the hard stops catch them, every slide in this sheet's order goes in and out clear: check37 CLEAN)."),
      p("<b>LEFT and RIGHT in this sheet: put the dart on its belly with the NOSE POINTING AT YOU. Its left is on your left, its right on your right.</b> (Seen from behind it is the other way round.)"),
      p("Rules for the whole day: the power loop plug stays OUT while you solder, move a wire or plug in USB. Never let the two cells touch metal "
        "together. One step at a time; each step says what you should see before you move on. Detailed wiring help: firmware/dart/WIRING.md and BENCH_TEST.md.")]
E += [p("0. Fit coupon FIRST (PLA plate 0, then a small TPU plate 0b)", H2),
      p("Your printer decides the fits, so test them before the long prints. Print plate 0 (PLA) and plate 0b (TPU rings and plugs). Each test has three "
        "versions marked with 1, 2 or 3 notches (1 = tightest). Every feature lies on the bed the way it does in the real part (the frame's holes are horizontal, the arm's can tube lies down). "
        "For each row write down the notch count that works best, then send the list to Claude: "
        "the generator has ONE fit table and every joint of the dart takes its clearance from it, so the big parts come out right for your printer. "
        "The same test with pictures: KEDGE_v37_fit_test_sheet.pdf. Print plate 0 with tree supports, BUILD PLATE ONLY (they hold up the round undersides of row G), 0.2 layers, 100 % infill.")]
cr = [["Row", "What to try", "Versions (1 / 2 / 3)", "Good fit", "Now set"],
      ["A run", "Ø9 D pin through the three horizontal Ø9 holes (the pod axle's journal), the six-sided Ø6 pin through the three horizontal teardrop Ø6 holes (the leg coupler's bore)", "+0.3 / +0.4 / +0.5", "turns freely, no wobble you can feel", "+%.2f" % FIT.get("run", 0.4)],
      ["B key", "the Ø9 D pin in the vertical D holes (the arm head)", "+0.1 / +0.2 / +0.3", "slides on by hand, no turning play", "+%.2f" % FIT.get("key", 0.2)],
      ["C insert", "heat-set an M3 x 4 x 5 insert in each hole: three horizontal (as the caps' and the tail cover's), three vertical (the holder's); iron 290 to 300 °C for PPA-CF, ~220 °C for this PLA", "Ø3.9 / 4.0 / 4.1", "goes in straight, does not turn when an M3 screw is tightened", "Ø%.1f" % P.get("INS_D", 4.0)],
      ["D pocket", "12 x 10 plug in the three pockets (the holder's well); a drill motor in the three D tubes lying down (as the arm prints: the top bridged)", "+0.2 / +0.3 / +0.4 a side; tubes +0.10 / 0.15 / 0.25", "plug drops in with no rattle; motor slides in by hand, no play", "+%.2f" % FIT.get("pocket", 0.3)],
      ["L motor gauge", "the small open tower: a right-angle motor (its tabs cut and folded, step 4.%d) dropped in from above, back end down, shaft up. DO THIS ONE FIRST: it proves the big frame will take your motors" % ST["tabs"], "one", "the tower stands flat on the table, the motor drops in by hand, its shaft sits in the middle of the two round slots, its top is level with the rim", "+%.2f" % FIT.get("pocket", 0.3)],
      ["E slide", "the 1.2 strip in the three tray channels; the hook under the three lips (the covers)", "gap 1.4 / 1.6 / 1.8; hook +0.2 / 0.3 / 0.4", "slides the full length with a light push, no rattle", "+%.2f" % FIT.get("slide", 0.3)],
      ["F snap", "push each TPU ring over the PLA ring with the same number of notches", "bead 0.30 / 0.45 / 0.60", "clicks in, holds when you pull by hand, comes off with a firm pull", "%.2f" % FIT.get("snap", 0.45)],
      ["G wire", "drill lock wire: each hub ring on the lying stub with the same notches, a standard paperclip (pre-curved, tip rounded) pushed in through the ring's one hole round the groove, its tail bent into the slot", "play 0.10 / 0.15 a side", "goes round, ring spins freely, the stub never touches the wire's tail, does not come off when you pull hard", "%.2f" % FIT.get("wire", 0.15)],
      ["H press", "the deploy N20's stub into the three horizontal D sockets; the capacitor into the three cups; the JST-XH 2-pin header into the three pockets (all real parts)", "0.00 / 0.05 / 0.10 under nominal", "pushes in by hand and holds by itself (shake it)", "%.2f" % FIT.get("press", 0.05)],
      ["I grip", "the three TPU leg plugs into the three D bores of the same notch count (flat up)", "+0.10 / 0.15 / 0.20 over the bore", "stays in when shaken; an M3 screw threaded in pulls it out", "%.2f" % FIT.get("grip", 0.15)],
      ["J snug", "the leg N20's stub (the real motor) into the three horizontal D holes of the snug bar (the leg couplers' sockets, flat down); the six-sided Ø6 pin into the three horizontal holes with four flats next to row B (the leg cheeks)", "flat gap 0.02 / 0.03 / 0.05", "slides on by hand with NO turning play you can feel; pulls off by hand", "%.2f" % FIT.get("snug", 0.03)],
      ["K lead grip", "both wires of a drill motor (the ones you will really use), one above the other, through the three upright slots of the thin wall", "slot 0.9 / 1.0 / 1.1 wide", "they come through with a firm pull and stay put when you wave the wires about", "1.0"]]
E += [p("The coupon plate also has the tools you use later: two NUT GAUGES for the drills' nuts (step 4.%d): L (one notch, %.2f thick, with the auger's hex hole and its Ø5 insert bore to try a nut and an insert in) and R (two notches, %.2f thick, a wide slot that passes an insert); "
        "the INSERT WRENCH (a block with a split Ø4.1 hole: squeeze it on a brass insert's knurl to turn it); the PAPERCLIP FORMER (a round post: bend a paperclip round it into the half ring that threads the line) and two printed LINE THREADERS (curved needles, spares for the paperclip). "
        "Rows J and K are new since the last version: J picks how snug the leg couplers sit on the leg motor's shaft, K how hard the frame's slot grips the drill motors' wires." % (ST["pods"], P.get("NUT_SET", 6.4), P.get("NUT_SET_R", 7.5)), S)]
E += [tbl(cr, [14, 66, 31, 36, 16], 7.2)]
FITP = {k: json.load(open(PK + "/plate_%s_PLA_fit_test.json" % k)) for k in ("T", "U") if os.path.exists(PK + "/plate_%s_PLA_fit_test.json" % k)}
E += [p("0a. PLA TEST PRINT first (you print in PLA before the real materials)", H2),
      p("Print in this order and check each plate before the next. Same files, same orientations and supports as the real parts (the frame belly down, "
        "the covers standing on their tail ends, the leg crown down, the arms on the head's flat face, the augers point up); every plate fits your 256 bed with a margin. "
        "The frame and the two covers need an 8 mm BRIM (the file does not carry it: in Bambu Studio select the part, Others, Brim type Outer brim only, width 8): the covers are tall and thin and fall over without it. "
        "Tree supports, build plate only; pull them off SIDEWAYS from thin edges (the leg's pad ends, the frame's lobes), never by levering against a thin wall."),
      p("1) Plate 0 (the fit coupon, PLA, about %.0f g) and 0b (TPU rings): do section 0 and send Claude the notch list. Plates T, U and D are made at version 2 of every row: "
        "if 2 fits best everywhere, print them as they are; if not, Claude resizes them first. Load plate D in the same TPU session if row F and row I both like version 2. "
        "2) Plate T (%s; %.0f x %.0f mm, about %.0f g): check that the covers slide on from the tail and off again, the decks slide in and seat, the leg N20 holder pushes up into its well, "
        "the tail cover fits with its two screws (heat-set inserts in PLA at about 220 °C), and the line threads round the post with the paperclip (step 4.%d; the pull test: 40 N at most on PLA). "
        "3) Plate U (%s; %.0f x %.0f mm, about %.0f g): check that each pod swings on its couplers from folded to its stop, the auger slides on its arm and the lock wire goes round, "
        "the leg swings 0 to 180° on its couplers with no play you can feel at the pad, and the leg and its couplers go in as step 4.%d and come off as section 5 says (leave the TPU plugs out for now: they are on plate D). 4) Plate D in its real TPU (nose, two cell clamps, two leg plugs, about %.0f g): not in PLA, because these parts work by "
        "stretching and a PLA nose can crack at its snap. Check that the nose clicks on and pulls off by hand, the clamps stop the cells rattling and the plugs hold the leg couplers in. "
        "Write down anything that is tight or loose for Claude."
        % (PR["plates"].get("0_PLA_fit_coupon", {}).get("grams", 65),
           ", ".join(FITP.get("T", {}).get("parts", [])), *(FITP.get("T", {}).get("footprint_mm", [0, 0])[:2]), FITP.get("T", {}).get("grams_PLA", 0), ST["line"],
           ", ".join(FITP.get("U", {}).get("parts", [])), *(FITP.get("U", {}).get("footprint_mm", [0, 0])[:2]), FITP.get("U", {}).get("grams_PLA", 0), ST["leg"], PR["plates"].get("D_TPU_nose_clamps_plugs", {}).get("grams", 7)), S)]
E += [p("1. Print (after the coupon is done and the fit table is set)", H2),
      p("Plate B first: its small parts check your PPA-CF settings before the long frame print. Dry the PPA-CF (it takes up water) and use a hardened nozzle. "
        "Every part at 100 % infill, all materials. Hours are estimates; the slicer decides. Print from the 3MF / STL files: they carry the "
        "0.6 chamfers on every outer edge; the STEP files are the CAD solids without those chamfers.")]
rows = [["Plate", "Material", "Parts", "Grams", "Hours (est.)"]]
order = ["0_PLA_fit_coupon", "0b_TPU_fit_coupon_rings", "B_PPA-CF_parts", "A_PPA-CF_frame_leg", "C_PETG_case", "D_TPU_nose_clamps_plugs", "E_PLA_augers"]
for k in order:
    if k not in PR["plates"]: continue
    v = PR["plates"][k]; rows.append([k.split("_", 1)[0], v["material"], ", ".join(v["parts"]) if not k.startswith("0") else "%d coupon pieces" % len(v["parts"]), "%.0f" % v["grams"], "%.1f" % v["est_hours"]])
rows.append(["", "", "Total (without the coupon)", "%.0f" % PR["totals"]["grams"], "%.1f" % PR["totals"]["est_hours"]])
E += [tbl(rows, [12, 18, 105, 14, 20])]
E += [p("Plates B and U also carry two SPARE leg couplers (all four are the same part). How each part lies on the bed (every part has a flat face on the bed; the layer directions were chosen for the loads):", B)]
ori = [["Part", "Lies on the bed", "Supports"]]
txt = {"frame": "belly down on the keel strip (layers flat: the tow and the rail bending run in the layers), 8 mm brim",
       "tail_plate": "flat on its inner face, the pusher face up", "deck": "flat", "deck2": "flat",
       "leg_carrier": "upright on its flat bottom (the box and the screw foot share it)", "cover_top": "standing on its tail end, 8 mm brim", "cover_belly": "standing on its tail end, 8 mm brim (135 tall, 1.2 thick)", "hatch": "upside down on its flat top (the two front tongues lie on the bed)",
       "nose": "tip down", "cell_pad_1": "on its flat inner face (TPU)", "cell_pad_2": "on its flat inner face (TPU)", "cap_L": "outer face down", "cap_R": "outer face down", "drill_leg_L": "on the head's flat inner (horn) face (not on the round shoulder)", "drill_leg_R": "on the head's flat inner (horn) face (not on the round shoulder)",
       "coupler_L": "on its D flat", "coupler_R": "on its D flat", "leg_coupler_L": "on one of its six flats", "leg_coupler_R": "on one of its six flats",
       "leg_plug_L": "inner face down (TPU)", "leg_plug_R": "inner face down (TPU)", "drill_leg_L_auger": "standing on its base, sharp point up (slow last layers so the point stays sharp)", "drill_leg_R_auger": "standing on its base, sharp point up",
       "righting_leg": "upside down (blade crown on the bed), brim 5 mm"}
NOTE = {"frame": "8 mm brim (it stands on the 4.8 wide keel strip). Inside, only the top cover's hook lips (1.8 ledges along both rails) are left as ledges: print them slowly",
        "nose": "TPU: slow, 100 %", "cover_top": "8 mm brim", "cover_belly": "8 mm brim (135 tall, 1.2 thick)", "righting_leg": "5 mm brim; PPA-CF since round 4b: snap the supports under the pad ends off sideways (the pad is 2 mm there)",
        "drill_leg_L_auger": "5 mm brim; the thread's lower face is 45 deg", "drill_leg_R_auger": "5 mm brim; the thread's lower face is 45 deg"}
for n, t in txt.items():                                       # round 3: the supports column is the pack's own figure (no hand text)
    r = PR["parts"].get(n)
    if r is None: continue
    s_ = r["supports"] + ((". " + NOTE[n]) if n in NOTE else "")
    ori.append([n, t, s_])
E += [tbl(ori, [32, 80, 57], 7.5), PageBreak()]
E += [p("2. Parts you need besides the prints", H2)]
bought = [["Part", "Qty", "Note"],
          ["XIAO ESP32S3, DRV8833 carrier, INA219, BNO085, MP1584 buck", "1, 2, 1, 1, 1", "MP1584 set to 5.04 V before it is connected"],
          ["OTOTEC 2S stick BMS, 18350 cells", "1, 2", "BMS stands on edge in the left corridor beside cell 1"],
          ["N20 worm gearmotor (deploy, righting leg)", "2", "deploy N20 stubs NOT trimmed; leg N20 stubs trimmed to %.1f each side (v37 round 3; if you cut them to 10.8 for the last build, cut %.1f more)" % (P["LEG_STUB"], 10.8 - P["LEG_STUB"])],
          ["Drill gearmotor (threaded M3 shaft)", "2", "each drives its auger through one M3 nut, locked by a brass insert"],
          ["M3 nuts (steel, 5.5 across the flats)", "%d" % HW["M3 nut"], "one per drill, on its shaft (a 5.5 spanner or pliers)"],
          ["Standard paperclips (0.9 to 1.0 wire)", "%d" % HW["paperclip"], "2 drill lock wires (about 50 mm each), 1 for coupon row G, 1 bent round the coupon's former into the LINE THREADING half ring (step 4.%d). NOT jumbo clips (1.2 to 1.3): they do not fit" % ST["line"]],
          ["M3 x 4 x 5 brass inserts (you have 40)", "%d (+6 for the coupon)" % HW["M3 x 4 x 5 insert"], "%d heat-set in the frame (screw table below); 2 go on the drill shafts as jam nuts, NOT heat-set" % (HW["M3 x 4 x 5 insert"] - 2)],
          ["M3 x 8 screws", "%d" % HW["M3 x 8 screw"], "the only screws (table below); every seat takes a cap head or a countersunk one (countersunk is neater on the pod caps: 0.45 under the face, a cap head stands 1.75 proud there)"],
          ["Battery spring, contact plate, BM strip", "1 each", "they drop into U rims on the bulkheads (no glue)"],
          ["JST-XH 2-pin socket + shorting plug, JST-XH 3-pin socket", "1 + 1, 1", "pressed into pockets in the tail bay floor, latch side DOWN; the tail cover's lip holds them in"],
          ["Schottky 1N5817 or SS14; electrolytic 470 to 1000 uF, 10 V or more (Ø8 x 12)", "1, 1", "the capacitor presses into its cup in the tail bay"],
          ["Tow line (1.2 Dyneema or similar)", "", "round the post in the frame's tie block (a U tunnel), threaded through the tail cover's window (step 4.%d)" % ST["line"]],
          ["Caddx Ant, Zeus VTX, u.FL antenna", "1 each", "optional for the first build: fit them, do not wire them yet"],
          ["Wire 22/24/26/28 AWG (silicone for the drill and leg leads), heat shrink", "", "cut list in section 7. No glue and no threadlocker anywhere in v37"]]
E += [tbl(bought, [72, 22, 75], 8)]
E += [p("That is all the hardware (Harry, 21 Dec: no buying): M3 x 8 screws, M3 x 4 x 5 brass inserts, two M3 nuts and paperclips. Nothing else.", S)]
E += [p("Screws and inserts (M3 into M3 x 4 x 5 inserts, holes Ø4.0 x 6 as the launcher's; every one reachable from outside)", B)]
sc = [["Where", "Insert", "Screw", "Reach it", "Holds"],
      ["Pod caps (left, right)", "in each lobe, from the cap side (the deeper of the two round pockets)", "M3 x 8, countersunk (0.45 under the face) or cap (1.75 proud)", "from the side, pods on", "the cap on its lobe (its bosses carry the load)"],
      ["Tail cover (2)", "in the tail blocks, from the tail (y +-%.2f, z %.1f), 7.5 deep" % tuple(P["TP_SCREW"]), "M3 x 8, cap or countersunk, heads in counterbores", "from the tail", "the tail cover (it carries no tow)"],
      ["Leg motor holder (1)", "in the front block above the holder's foot, from below (x 23, y 0)", "M3 x 8, cap or countersunk, up through the foot", "from below, belly cover off", "the holder up in its well"],
      ["Drills (2, no screw)", "none: the insert is screwed onto the shaft against the nut, cold", "", "", "the nut on the shaft (a jam nut)"]]
E += [tbl(sc, [27, 48, 36, 24, 34], 7.2)]
E += [p("3. Heat-set inserts (before anything else goes into the frame)", H2)]
E += steps(["The holes are Ø4.0 (or what row C picked); the insert is 5 long, the rest is melt room. Iron with an insert tip at 290 to 300 °C for PPA-CF. Practise on the coupon first.",
            "Two inserts go into the lobes (one each side, from the side the pod caps sit on). Two go into the tail blocks from the tail end (beside the tail opening, high up). One goes up into the front block from below, above the holder's foot pocket. That is all five (the drills' two inserts are not heated: step 4.%d)." % ST["pods"],
            "Stand the insert on the hole, put the iron in it, let it sink with light pressure, straight. Stop when it is flush. Hold a flat steel part on it for 10 s while it cools.",
            "Check: an M3 screw goes in by hand, straight, and the insert does not turn."])
E += [p("4. Assembly order (each slide in this order was checked clear on the CAD, and out again)", H2),
      p("The electronics go in and are TESTED before any coupler, pod or the leg goes on: the deploy and leg motors are self-locking worms, so you set "
        "their stubs' D flats with the motor itself (step 4.%d) before the couplers go on, and a wrong motor direction is found while nothing can jam." % ST["flats"], S)]
E += steps(["Battery contacts: solder their leads first (wires 1 to 3). Wire 3 goes on the TOP edge of the rear contact plate and leaves flat to the LEFT: it lies in the slot above the plate, inside the bulkhead. Drop the spring's plate into the U rim on the front bulkhead and the contact plate into the U rim on the rear bulkhead (the rims hold them; the cells press them).",
            "BOTH small right-angle motors, their back ends first (this is what makes them fit): melt the old solder and wires off the two metal tabs, cut each tab to about 2 mm, bend it flat against the motor's back, pointing OUTWARD, away from the little round bump in the middle, and solder a thin wire (28 AWG) flat along it. Nothing may stand more than 1.2 mm off the motor's back. Pull each wire gently: it holds. Try each motor in the coupon's motor gauge: it drops in and lies on its back end without rocking.",
            "Leg motor: trim its two shaft ends to %.1f from the motor's middle (the leg couplers' sockets are blind). Put it in the holder with the shaft up: its back end stands on the holder's floor, the bump and the tabs over the slot; both wires go through the slot under the motor and out of the holder's back, with 40 mm slack. Push the holder UP into its well from below (chamfered top edge first: it only goes in straight), lead the wires up the passage behind it, then one M3 x 8 up through the holder's foot into the insert." % P["LEG_STUB"],
            "Deploy motor (the one that lowers the drills): lower it into its pocket from above, shaft up, back end down. Look from below: the frame's floor is open there. Lead both wires forward under the motor (the rear one passes beside the bump) into the slot in the floor and up the same passage as the leg motor's. A strip of tape across the slot keeps the wires up while the belly cover slides past. Do not trim its shaft.",
            "Cells: cell 1 base to the front spring, cell 2 button to the rear plate, both in the saddles. BMS on edge in the left corridor beside cell 1.",
            "TPU cell clamps: clamp 1 goes on the RIGHT of cell 1, clamp 2 on the LEFT of cell 2. Hold each one 1 mm in from the rail, push its blade down past the cell's shoulder, then push it out against the rail between its two stops. You should feel the cell pressed down and sideways; it no longer rattles.",
            "JST headers (latch side DOWN, toward the belly) and capacitor: push the 2-pin header (left) and the 3-pin header (right) into their pockets in the tail bay floor from the tail, the capacitor into its cup. The tail cover's lip holds the headers in later.",
            "Boards, on the bench: lay each board on its deck as in the picture in section 7 and hold it with a strip of thin tape over the board, stuck to the deck on both sides (nothing round the deck's long edges: they slide in the frame). DECK 1: VTX (pads to the left), INA219 and BNO085 (pads to the left). DECK 2: MP1584 at the front with its input end forward, DRV#1, DRV#2 (the side with the motor pads to the RIGHT), XIAO at the tail with its USB socket pointing out of the tail. The two small driver boards lie with the end that has two SQUARE pads to the tail. Hold deck 2 over deck 1, 7.6 mm apart (two stacks of 5 coins, or a scrap block), and solder every wire that runs from board to board (all but the ones in step 4.%d). Wires between the decks go through the long windows in both decks, close together." % ST["joints"],
            "Both decks slide in from the tail TOGETHER: deck 1's edges go 0.3 under the rails' lips; where it meets the two TPU clamps press it down a little so it rides over them; deck 2 runs on the rails' ledges. First lay the frame's own wires (8, 12, 39 to 42) up over the front bulkhead and forward, out of the way, and 47 and 48 up along the right rail. Push deck 1 until its front tongue is in the front bulkhead's slot (no click: the clamps push it up against the lips), deck 2 until its chamfered front jams in the short wedge seat (within about 0.5 mm whatever the print). It ends 1.6 short of the tail cover: the cover never pushes it.",
            "The last joints, on TOP of deck 2 with all covers off: 8 (power plug to MP1584 IN+), 12 (BMS P- to MP1584 IN-), 39 and 40 (deploy motor to DRV#1 A), 41 and 42 (leg motor to DRV#1 B), 47 and 48 (capacitor to the XIAO's 5V and GND). To take the decks out later you undo only these and the drill leads (43 to 46).",
            "Drill leads (wires 43 to 46): from DRV#2 forward along deck 2's edge, then aft again beside the boards as a loop of about 35 mm (the SERVICE LOOP: it lets a pod come off later without cutting; lay it flat along deck 2's edge NOW, before the covers go on), then up past the notch in the lid's edge and out through the rail's LEAD SLOT (x %.1f to %.1f, z %.1f to %.1f: a narrow upright slot, the two leads ONE ABOVE THE OTHER; it grips them). Outside, thread each pair down through its ARM's lead hole (from the hole on top of the shoulder, in front of where the auger sits, into the motor tube) and out of the tube's front, and solder them to the drill motor (heat shrink). "
            "SET THE LENGTH NOW (it never changes after this): from each solder joint at the motor measure along the lead and mark it with a pen: LEFT pod upper lead %d mm, lower %d mm; RIGHT pod upper %d mm, lower %d mm. From inside, pull each lead back through the slot until its mark sits at the slot's outer edge. That is the free span the pod needs from folded to deployed (checked over the whole swing with the length fixed). The motors stay OUTSIDE the arms for the tests (steps 4.%d and 4.%d)." % (tuple(P["LEAD_SLOT"]) + tuple(P["LEADS"]["L"]["out_of_slot"][::-1]) + tuple(P["LEADS"]["R"]["out_of_slot"][::-1]) + (ST["power"], ST["flats"])),
            "Deploy lid: drop it in over the deploy N20, 4 mm back, then push it forward so its two front tongues go under the front block's roof (the drill leads stay in its edge notches).",
            "Belly cover: slide it on from the tail until it stops at the nose. Top cover: slide it on from the tail; its two front hooks end just behind the lid's rear tabs, so the lid can no longer slide back.",
            "THE LINE, first time (the tail cover is still OFF; the dart can lie on its belly, nothing needs to be tight). Look at the frame's tail face, low in the middle: TWO ROUND HOLES, left and right (the MOUTHS). They are the two ends of one U-shaped tunnel (Ø%.1f) that runs round a post (Ø%.1f) printed inside the frame. "
            "(a) The tool: bend a standard paperclip round the coupon's FORMER post into a HALF RING (cut off the rest: a straight end will not go round) and file both ends round. (The printed curved threader on the coupon does the same job: it is the spare.) "
            "(b) Lay 6 mm of the line's end along the OUTSIDE of the curve at one end of the half ring and wrap 2 to 3 turns of thin tape round both. "
            "(c) Hold the half ring level, its curve round the post, and push the free end into the LEFT mouth; keep pushing, following the curve, with a finger on each mouth: after half a turn the end comes out of the RIGHT mouth. Take it and pull it on round and out; the tape and the line follow. Untape. "
            "(d) FIRST TIME ONLY, polish: tape a strip of fine sandpaper (about 2 mm wide, grit side out) to the half ring instead and pull it through the same way; hold both ends together about 5 mm behind the tail face's middle (where the knot will sit) and saw back and forth 20 times: that rubs exactly where the line will bear (the post side of the tunnel and the inner lip of each mouth). Then thread the line. "
            "(e) Pull about 150 mm through, so both strands (the long line and its short end) hang out of the mouths." % (P["LINE_TIE"]["bore"], P["LINE_TIE"]["post_d"]),
            "Tail cover: pass BOTH strands of the line through the cover's window (a slot %.0f wide, %.1f tall, low in the middle) from the inside, then slide the cover home (its pockets take deck 1's tail tongues, deck 2's go through), two M3 x 8. "
            "Now tie a BOWLINE outside with the short end round the line itself, the knot about 3 mm behind the tail face (inside the launcher pusher's Ø14 hole), and a stopper knot on the tail end. Pull hard (but see the line pull test in section 9): the post takes it. The line slides round the post when you pull one side (it is a loop, not jammed) and never touches the cover. The pull goes post -> tie block -> the bay floor -> the rails and keel. "
            "FIELD METHOD (a new line later, cover ON): untie, pull the old line out; through the window you see both mouths. Tape the new line to the half ring (or the printed threader), push it into the left mouth through the window and on round with tweezers or a small screwdriver on its outer edge; take its end at the right mouth with tweezers and pull through (checked on the CAD over the whole turn: the tool touches nothing). Tie as above." % (P["LINE_TIE"]["window"][0], P["LINE_TIE"]["window"][2] - P["LINE_TIE"]["window"][1]),
            "FIRST POWER-UP: section 8. Then the DIRECTION TEST (section 9) with the bare stubs and the drill motors on the bench.",
            "SET THE STUB FLATS (power on, everything else off): tap key 1 / key ! in short bursts until BOTH deploy stubs' D flats face straight UP (toward the lid); tap key 2 / key @ until the leg stubs' flats face about UP (within 20° is fine: you rock the leg to match them at step 4.%d). The worms hold them there. Power loop plug OUT." % ST["leg"],
            "Deploy couplers (no glue): push each Ø9 coupler in from outside through the rail bore onto its stub, its D flat UP; it is a press fit on the stub and the cap keeps it in.",
            "Pods. NUT AND JAM INSERT first (one nut and one cold brass insert per drill: the insert locks the nut like a second nut; drilling in pushes each nut into its insert). "
            "CHECK each shaft: run a brass insert down it by hand: it should get to within %.1f mm of the gearbox face. "
            "LEFT drill: nut gauge L (one notch) round the shaft against the gearbox face, run the nut down onto it, gauge off; screw an insert on after the nut, down against it. "
            "RIGHT drill: the insert goes on FIRST, run down to the gearbox face; gauge R (two notches) round the shaft against the face (its wide slot passes over the insert); run the nut down onto the gauge; gauge off; turn the insert back up against the nut (it then sits about %.1f mm off the face). If a smooth collar on the right shaft stopped the insert further out than that (up to 3.2 mm), turn the nut 1.5 turns further out after the gauge (0.75 mm: the auger's pocket lets the nut float 1.2) before the insert comes up; a longer collar: stop there and send a photo. "
            "TIGHTEN each: a 5.5 spanner (or pliers) holds the nut; put the INSERT WRENCH's split hole over the insert, squeeze the block with pliers so it grips the knurl and turn firmly (a hard squeeze, about 0.3 N m). "
            "MOTOR: slide it into its arm's tube from the front, back end first (can flats keyed; first cut its two solder tabs to about 2 mm and fold them flat, as in step 4.%d; its back end stops with the little bump on the pad in the middle). As it goes in, the arm slides along its leads toward the dart: the span outside stays exactly as you set it at step 4.%d (do NOT push the leads in through the slot or pull them out). "
            "AUGER: slide it on: the nut goes into its hex pocket; push it home on the shoulder. LOCK WIRE: take a STANDARD paperclip (0.9 to 1.0; jumbo 1.2 does not fit), straighten it, curve it round something about Ø15 (a marker pen), round its tip with a file; push it in through the ONE small hole near the auger's base and on round the groove inside until it stops (about three quarters of a turn, 40 mm; the hole is made so the wire goes in against the drilling direction: drilling pushes it further in). Cut it 3 mm outside the hole and bend that end into the little slot beside the hole: nothing may stick out past the auger. Spin the auger by hand: it turns freely. Pull it hard: it moves about 0.5 mm and stops. "
            "Slide the arm head onto the coupler (D flat) with the pod folded along the flank. Cap on: its two bosses into the lobe's pockets, one M3 x 8 into the insert." % (P["JAM_SET_GB"], P["JAM_SET_GB"], ST["tabs"], ST["leads"]),
            "Righting leg: lay its cheeks in the side pockets of the front block (blade in the top cover's groove), then lock it with the two small six-sided leg couplers, one from each side (they are the same part, either fits either side; the plate has two spares). HANDLE: turn an M3 x 8 two turns into the coupler's small end hole. The other end has the bigger hole with one flat inside; the outside flat on the same side goes UP. "
            "The coupler cannot go straight in from the side: LOWER it from above into the open groove on top of the front block (just outside the leg), then push it INWARD. It slips into the leg's six-sided hole; then it meets the motor's shaft. Lift the leg a little and rock it gently until the coupler slides the last 4 mm onto the shaft (flat on flat). If it will not, pull it back out of the leg, turn it one flat further and try again: any of the six turns is right as long as it goes on. Never hammer it. Screw out. "
            "Then a TPU leg plug the same way: into the groove from above, flat side up, and push it inward until it is flush. If the leg now sits a little off its groove, hold key @ until it lies down (snug, no turning play: coupon row J).",
            "Nose: camera in its pocket if fitted (the TPU nose's sleeve holds its front, the frame's tube its back), then push the TPU nose straight onto the frame's seat until its bead clicks into the groove. To take it off: pull it straight off by hand.",
            "Motion test with everything on (section 9, step 4)."])
HEAD_UP = P["LEG_STUB"] + 8.0 - math.sqrt(P["R_OUT"] ** 2 - P["LEG_Z"] ** 2)     # round 4: the M3 x 8 bottoms on the leg stub's end, its head this far out
E += [p("5. Taking it apart again (in this order; every joint comes off; check37 checked each path)", H2)]
E += steps(["Power loop plug OUT.",
            "Line: untie the bowline and pull the line back out (it runs round the post: pull one end). Nothing to open.",
            "Tail cover: two M3 x 8; slide it off aft (it locks the covers and holds the JST headers: they stay in their pockets). USB-C: the XIAO's port is behind its window; take the cover off if your plug's body does not fit.",
            "Belly cover: slide it off aft.",
            "Leg couplers: thread an M3 x 8 through each TPU plug's centre hole and on into the leg coupler's pull hole behind it. When the screw stops (its tip on the stub's end, the head about %.1f mm out from the skin), STOP TURNING (more turning pushes against the motor's shaft). With pliers pull the screw straight out sideways by about 6 mm, until it stops, then LIFT it up out of the open groove: the plug and the coupler come out together. If only the plug comes, turn the screw into the coupler by itself and do the same." % HEAD_UP,
            "The leg now turns freely on the bare stubs: lift it by hand to about 90° (standing up).",
            "Top cover: slide it off aft under the raised leg.",
            "Lower the leg back down flat (folded). Undo the holder's screw from below: the holder and the leg N20 drop out downward (the stubs leave the leg's cheeks through their slots; the 40 mm lead slack lets it hang). Lift the leg off upward.",
            "Pod: cap off (one screw), slide the arm head outward off its coupler; pull up to 35 mm of the leads out through the rail slot from the service loop (the slot grips them: a firm, steady pull). Auger: lift the lock wire's tail out of its slot with a knife tip, pull the wire out with pliers, slide the auger off; the motor slides out of the tube's front.",
            "Decks: undo the joints of step 4.%d and the drill leads on DRV#2, then pull both decks aft together (the wedge lets go; lift deck 1's front tongue out of its slot)." % ST["joints"]])
E += [img(OUT + "/review/r07_exploded.png", 120), PageBreak()]
E += [p("6. Wiring rules (read before you solder)", H2)]
E += steps(["XIAO 3V3 goes to the DRV8833 SLP / nSLEEP / EEP pad, never VCC or VIN (meter check: the pad must not beep to VM).",
            "The Schottky diode sits at the XIAO: MP1584 OUT+ to its anode, its striped end (cathode) to XIAO 5V.",
            "The capacitor goes on the XIAO side of the diode: long leg to XIAO 5V (the diode's striped end), striped leg to XIAO GND (wires 47, 48).",
            "DRV#2 A drives both drills; the LEFT drill's leads are swapped on purpose (the pods counter-rotate).",
            "Deploy direction as v35/v36: key 1 must turn the deploy stub anticlockwise seen from the left. If it turns the other way, swap the deploy N20's two leads at DRV#1 AOUT1 / AOUT2.",
            "Motor leads run in the right channel and the lead passage, never across the belly cover's hook path (new in v37: in v36 they crossed it).",
            "The camera, VTX and antenna are optional for the MVP: fit them, leave their wires out on the first build."])
E += [p("7. Wire cut list (lengths measured along each wire's way through the CAD, with 10 % and 25 mm to spare)", H2)]
E += [p("Where each wire goes on the boards. You look down on the two decks, nose at the bottom, pointing at you; the numbers are the wire numbers of the list. * MP1584: the picture is a guess for plus and minus. READ the labels printed on the board (IN+, IN-, OUT+, OUT-) and follow those. "
        "Wires 23 and 24 (SLP) may be left out if you run short of room: this driver board wakes itself up.", S), img(OUT + "/review/boards.png", 150)]
wr = [["#", "From", "To", "Colour", "Gauge", "mm", "Note"]] + [[w["n"], w["fr"], w["to"], w["col"], w["g"].replace(" AWG", ""), w["len"], w["note"]] for w in WJ["wires"]]
E += [tbl(wr, [7, 40, 40, 14, 10, 9, 52], 6.8), PageBreak()]
E += [p("8. First power-up (step 4.%d: decks in, motors connected, NO couplers, pods or leg)" % ST["power"], H2)]
E += steps(["Nothing powered: meter in beep mode. VM to GND on each DRV8833: no steady beep. BMS P+ to P-: no steady beep. 5V to GND at the XIAO: no steady beep.",
            "MP1584 alone on a bench supply (or the cells before the BMS goes in): set 5.04 V with its screw, then switch off.",
            "Power loop plug out, cells in. USB: take the tail cover off (untie the line, two screws) if your USB plug's body does not fit the window, and plug into the XIAO; flash firmware/dart (Board XIAO_ESP32S3, USB CDC On Boot Enabled). Serial Monitor 115200: you should see the KEDGE ready line. (Or power the decks from a bench supply on the power loop socket, 7.4 V, current limit 1 A.)",
            "Type z: the I2C scan should list 0x40 (INA219) and 0x4A (BNO085). Type i: current near zero. Type b: attitude changes when you tilt the dart.",
            "Unplug USB, cover back on. Power loop plug in. The XIAO starts from the cells; the WiFi KEDGE appears; the web page at 192.168.4.1 shows the battery voltage (6.0 to 8.4 V)."])
E += [p("9. Motor direction test (bare stubs first, drill motors on the bench; then again with everything on)", H2)]
E += steps(["Key 2 (hold): the leg N20 stubs turn the way that lifts the leg up over the nose. Key @ turns them back. If wrong, swap the leg N20's leads at DRV#1 BOUT1 / BOUT2.",
            "Key 1: the deploy stubs turn anticlockwise seen from the left (the pods will swing down). Key ! turns them back. If wrong, swap the deploy leads at DRV#1 AOUT1 / AOUT2.",
            "Key 3 (the drill motors still outside their arms, on the bench): seen from each motor's back end, looking along its shaft to the tip, the RIGHT motor's shaft turns CLOCKWISE and the LEFT motor's ANTICLOCKWISE (each auger then screws into the ground: left pod left-hand auger, right pod right-hand). Key # turns them back. If one is wrong, swap that motor's two leads only.",
            "Then set the stub flats (step 4.%d) and finish the assembly. With the pods and leg fitted: run each key in short bursts. The pods stop on their deploy stops at %.2f° and on their fold stops at 0°; the leg stops on its groove floor folded and in the nose flute at the far rest; the drill leads follow the pods without pulling tight (the slot grips them: the span outside keeps its length and bows up and out when the pod folds)." % (ST["flats"], P["DEPLOY_DEG"]),
            "LEG CHECK (once, on the bench): raise the leg to about 90° with the motor, then power OFF. Stand the dart on its tail (nose up) and hold it: the leg now sticks out sideways, level. Hang 0.25 kg (a small 250 ml water bottle on a string) on the leg's pad end for 10 s; then hold the dart nose down and do it again (the weight now pulls the other way). Look at each leg cheek's slot (under the coupler, on the leg's side) with a torch: it must not open, nothing creaks and the leg comes back to where it was. Do not hang more on it: at about 0.5 kg the small leg couplers are meant to slip on the motor's shaft and save the motor. If the leg turns loosely later (after a hard landing, say), that is what happened: reprint the two leg couplers (plate B, 0.1 g each).",
            "LINE PULL TEST (once, before the first launch): hook a luggage scale on the line about 30 cm behind the tail, hold the dart by its body and pull straight back along the dart, slowly, to 40 N (4 kg on the scale) on a PLA test frame, 150 N (15 kg) on the PPA-CF frame; hold 5 s. Nothing may creak; look at the tie block through the window. Never pull more than that.",
            "DRILL BITE TEST (outdoors, 5 minutes, worth doing as soon as ONE drill is printed): one drill motor with its auger in your hand, turning the way that screws in. Practise on a kitchen scale how 20 g, 150 g and 300 g feel. Then lean the drill over, about halfway between flat and 45°, tip on the soil, and press that hard: garden bed, lawn, dry dirt. It should pull itself in within about 5 s at 150 g. If it does not, send a video before printing more. A gentle pull on the line (about 200 to 300 g) helps the whole dart in the same way: its tips point back toward the rover and dig in like a ship's anchor.",
            "Then the yard tests with the whole dart: DART_PULLTEST.md in the docs folder (test 1: do the drills go in, with the line slack and with a gentle pull; test 2: how hard can the rover pull)."])
E += [p("Checks behind this sheet: check37 CLEAN at 1° (pods, leg and the drill leads' free spans), hard stops deploy +2.5° %.1f mm3 and fold -3° %.1f mm3 of overlap (they catch), every slide clear in and out (incl. the cell clamps, the couplers, the leg plugs, the leg N20 and holder coming out downward, the leg lifting off, the top cover past the raised leg); deck 1 clear when the clamps push it up; walls 1.2 and up; launcher fit; STEP files reimport valid." %
        (C["stops"]["deploy_+2.5"], C["stops"]["fold_-3"]), S)]
doc = SimpleDocTemplate(PK + "/KEDGE_v37_run_sheet.pdf", pagesize=A4, leftMargin=14 * mm, rightMargin=14 * mm, topMargin=12 * mm, bottomMargin=12 * mm, title="KEDGE v37 run sheet", author="")
doc.build(E); print("wrote", PK + "/KEDGE_v37_run_sheet.pdf")
