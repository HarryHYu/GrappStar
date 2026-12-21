"""KEDGE v37 build-day run sheet PDF (plain black, Arial-metric font, for a first build).  python3 runsheet37.py out37 pack_v37
Step 0 is the fit coupon: print it first and pick the clearances before the big parts."""
import json, sys, os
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
E += [p("KEDGE dart v37: build day run sheet", H1),
      p(f"Dart: one PPA-CF frame carries every load; translucent PETG covers slide on from the tail; TPU nose. 160 long, {2 * 32.4:.1f} wide with the pods folded. "
        f"Mass about {fo['mass_g']:.0f} g with the bought parts, no putty (everything printed at 100 %). Righting leg 0 to {P['LEG_DEG']:.0f}°, drill pods hinged at x 50, 0 to {P['DEPLOY_DEG']}°. "
        "v37 is the version from your PLA fit test: more clearance everywhere, the line tied to the frame, the motors held by screws or their shafts, "
        "trays that seat firmly without a click, a nose that snaps on, no glue anywhere. Every part was checked on the exact CAD meshes "
        "(nothing touches, the pods and the leg swing clear at 1° steps, the hard stops catch them, every slide in this sheet's order goes in clear: check37 CLEAN)."),
      p("Rules for the whole day: the power loop plug stays OUT while you solder, move a wire or plug in USB. Never let the two cells touch metal "
        "together. One step at a time; each step says what you should see before you move on. Detailed wiring help: firmware/dart/WIRING.md and BENCH_TEST.md.")]
E += [p("0. Fit coupon FIRST (about 1 hour PLA plus a few minutes of TPU)", H2),
      p("Your printer decides the fits, so test them before the long prints. Print plate 0 (PLA) and plate 0b (three small TPU rings). Each test has three "
        "versions marked with 1, 2 or 3 notches (1 = tightest). For each row write down the notch count that works best, then send the list to Claude: "
        "the generator has ONE fit table and every joint of the dart takes its clearance from it, so the big parts come out right for your printer.")]
cr = [["Row", "What to try", "Versions (1 / 2 / 3)", "Good fit", "Now set"],
      ["A run", "Ø9 D pin through the three Ø9 holes, Ø6 D pin through the three Ø6 holes (the pod axle and the leg pin)", "+0.3 / +0.4 / +0.5", "turns freely, no wobble you can feel", "+%.2f" % FIT.get("run", 0.4)],
      ["B key", "the same pins in the D holes (the arm head and the leg cheek on their couplers)", "+0.1 / +0.2 / +0.3", "slides on by hand, no turning play", "+%.2f" % FIT.get("key", 0.2)],
      ["C insert", "heat-set an M3 x 4 x 5 insert in each hole (iron 290 to 300 °C for PPA-CF; ~220 °C for this PLA test)", "Ø3.9 / 4.0 / 4.1", "goes in straight, does not turn when an M3 screw is tightened", "Ø%.1f" % P.get("INS_D", 4.0)],
      ["D pocket", "12 x 10 plug in the three pockets (the leg motor holder in its well); a drill motor in the three D tubes", "+0.2 / +0.3 / +0.4 a side; tubes +0.10 / 0.15 / 0.25", "plug drops in with no rattle; motor slides in by hand, no play", "+%.2f" % FIT.get("pocket", 0.3)],
      ["E slide", "the 1.2 strip in the three tray channels; the hook under the three lips (the covers)", "gap 1.4 / 1.6 / 1.8; hook +0.2 / 0.3 / 0.4", "slides the full length with a light push, no rattle", "+%.2f" % FIT.get("slide", 0.3)],
      ["F snap", "push each TPU ring over the PLA ring with the same number of notches", "bead 0.30 / 0.45 / 0.60", "clicks in, holds when you pull by hand, comes off with a firm pull", "%.2f" % FIT.get("snap", 0.45)],
      ["G wire", "drill lock wire: each hub ring on the stub with the same notches, a straightened paperclip pushed in through the ring's hole, tail bent into the hole", "play 0.10 / 0.20 a side", "goes round the groove, ring spins freely, does not come off when you pull hard", "%.2f" % FIT.get("wire", 0.10)]]
E += [tbl(cr, [14, 62, 33, 38, 16], 7.4)]
E += [p("1. Print (after the coupon is done and the fit table is set)", H2),
      p("Plate B first: its small parts check your PPA-CF settings before the long frame print. Dry the PPA-CF (it takes up water) and use a hardened nozzle. "
        "Every part at 100 % infill, all materials. Hours are estimates; the slicer decides. Print from the 3MF / STL files: they carry the "
        "0.6 chamfers on every outer edge; the STEP files are the CAD solids without those chamfers.")]
rows = [["Plate", "Material", "Parts", "Grams", "Hours (est.)"]]
order = ["0_PLA_fit_coupon", "0b_TPU_fit_coupon_rings", "B_PPA-CF_parts", "A_PPA-CF_frame", "C_PETG_case", "D_TPU_nose_clamps", "E_PLA_augers_leg"]
for k in order:
    if k not in PR["plates"]: continue
    v = PR["plates"][k]; rows.append([k.split("_", 1)[0], v["material"], ", ".join(v["parts"]) if not k.startswith("0") else "%d coupon pieces" % len(v["parts"]), "%.0f" % v["grams"], "%.1f" % v["est_hours"]])
rows.append(["", "", "Total (without the coupon)", "%.0f" % PR["totals"]["grams"], "%.1f" % PR["totals"]["est_hours"]])
E += [tbl(rows, [12, 18, 105, 14, 20])]
E += [p("How each part lies on the bed (every part has a flat face on the bed; the layer directions were chosen for the loads):", B)]
ori = [["Part", "Lies on the bed", "Supports"]]
txt = {"frame": "belly down on the keel strip (layers flat: the tow and the rail bending run in the layers)",
       "tail_plate": "flat on its inner face, the pusher face up", "deck": "flat", "deck2": "flat",
       "leg_carrier": "upright on its flat bottom (the box and the screw foot share it)", "cover_top": "standing on its tail end, 8 mm brim", "cover_belly": "standing on its tail end, 8 mm brim (135 tall, 1.2 thick)", "hatch": "on its flat underside",
       "nose": "tip down", "cell_pad_1": "on its flat inner face (TPU)", "cell_pad_2": "on its flat inner face (TPU)", "cap_L": "outer face down", "cap_R": "outer face down", "drill_leg_L": "on the head's flat inner (horn) face (not on the round shoulder)", "drill_leg_R": "on the head's flat inner (horn) face (not on the round shoulder)",
       "coupler_L": "on its D flat", "coupler_R": "on its D flat", "leg_coupler_L": "on its D flat", "leg_coupler_R": "on its D flat",
       "leg_plug_L": "inner face down", "leg_plug_R": "inner face down", "drill_leg_L_auger": "standing on its base, sharp point up (slow last layers so the point stays sharp)", "drill_leg_R_auger": "standing on its base, sharp point up",
       "righting_leg": "upside down (blade crown on the bed), brim 5 mm"}
SUP = {"frame": "tree supports, BUILD PLATE ONLY: they go under the belly-cover lips along both rails (1.5 overhang, 4 above the bed), the "
               "lobes' lower faces, the nose seat's lower edge and the camera tube's underside (in front). Nothing inside: the deck ledges and lips, JST pocket roofs, the holder "
               "well's roof, the camera tube's roof and the tie bar's underside are short flat ceilings the printer bridges",
       "tail_plate": "none (the deck tongue pockets' roofs are 1.6 bridges)", "deck": "none", "deck2": "none",
       "leg_carrier": "none (the screw head's seat and the lead slot are short bridges)", "hatch": "none (the hump's roof bridges 10 mm)",
       "nose": "tree supports, build plate only (TPU: slow, 100 %)", "cell_pad_1": "none", "cell_pad_2": "none",
       "cap_L": "none or tree supports, build plate only (the bosses rise from the bed face)", "cap_R": "none or tree supports, build plate only (the bosses rise from the bed face)",
       "drill_leg_L": "tree supports, build plate only, under the bushing (the round tube that holds the motor)", "drill_leg_R": "tree supports, build plate only, under the bushing (the round tube that holds the motor)",
       "coupler_L": "none (the round rises from the flat)", "coupler_R": "none (the round rises from the flat)", "leg_coupler_L": "none", "leg_coupler_R": "none",
       "leg_plug_L": "none", "leg_plug_R": "none", "drill_leg_L_auger": "none (the thread's lower face is 45 deg)", "drill_leg_R_auger": "none (the thread's lower face is 45 deg)",
       "righting_leg": "tree supports, build plate only, under the ends of the pad arch",
       "cover_top": "none (prismatic, standing on its tail end)", "cover_belly": "none (prismatic, standing on its tail end)"}
for n, t in txt.items():
    r = PR["parts"].get(n)
    if r is None: continue
    s_ = SUP.get(n) or ("none" if r["overhang_mm2"] < 25 else "tree supports, build plate only")
    ori.append([n, t, s_])
E += [tbl(ori, [32, 80, 57], 7.5), PageBreak()]
E += [p("2. Parts you need besides the prints", H2)]
bought = [["Part", "Qty", "Note"],
          ["XIAO ESP32S3, DRV8833 carrier, INA219, BNO085, MP1584 buck", "1, 2, 1, 1, 1", "MP1584 set to 5.04 V before it is connected"],
          ["OTOTEC 2S stick BMS, 18350 cells", "1, 2", "BMS stands on edge in the left corridor beside cell 1"],
          ["N20 worm gearmotor (deploy, righting leg)", "2", "deploy N20 stubs NOT trimmed; leg N20 stubs trimmed to 10.8 each side"],
          ["Drill gearmotor (threaded M3 shaft) and M3 nut", "2 + 2", "nut pressed into the auger's hex pocket"],
          ["Paperclips (Ø1.0 steel wire), straightened", "2 (+1 for the coupon)", "the drill lock wires, about 50 mm each"],
          ["M3 x 4 x 5 brass heat-set inserts", "5", "see the screw table below"],
          ["M3 x 8 cap screws / M3 x 8 countersunk", "3 / 2", "see the screw table below"],
          ["Battery spring, contact plate, BM strip", "1 each", "they drop into U rims on the bulkheads (no glue)"],
          ["JST-XH 2-pin socket + shorting plug, JST-XH 3-pin socket", "1 + 1, 1", "pressed into pockets in the tail bay floor, plugs from the tail face"],
          ["Schottky 1N5817 or SS14; electrolytic 470 to 1000 uF, 10 V or more (Ø8 x 12)", "1, 1", "the capacitor presses into its cup in the tail bay"],
          ["Tow line (1.2 Dyneema or similar)", "", "tied round the frame's tie bar, through the tail cover"],
          ["Caddx Ant, Zeus VTX, u.FL antenna", "1 each", "optional for the first build: fit them, do not wire them yet"],
          ["Wire 22/24/26/28 AWG (silicone for the drill and leg leads), heat shrink", "", "cut list in section 6. No glue anywhere in v37 (threadlocker on the drill shafts is optional)"]]
E += [tbl(bought, [72, 22, 75], 8)]
E += [p("Screws and inserts (all M3 x 8 into M3 x 4 x 5 inserts, holes Ø4.0 x 6 as the launcher's; every one reachable from outside)", B)]
sc = [["Where", "Insert", "Screw", "Reach it", "Holds"],
      ["Pod caps (left, right)", "in each lobe, from the cap side (x 37, z 9.5)", "M3 x 8 cap, through the cap", "from the side, pods on", "the cap on its lobe (its bosses carry the load)"],
      ["Tail cover (2)", "in the frame's tie bar bosses, from the tail (y +-9, z -3.4)", "M3 x 8 countersunk, flush in the pusher face", "from the tail", "the tail cover (it carries no tow)"],
      ["Leg motor holder (1)", "in the front block above the holder's foot, from below (x 23, y 0)", "M3 x 8 cap, up through the foot", "from below, belly cover off", "the holder up in its well"]]
E += [tbl(sc, [30, 46, 36, 27, 30], 7.4)]
E += [p("3. Heat-set inserts (before anything else goes into the frame)", H2)]
E += steps(["The holes are Ø4.0 (or what row C picked) and 6 deep (the holder's 5.8: it sits under the camera lead hole); the insert is 5 long, the rest is melt room. Iron with an insert tip at 290 to 300 °C for PPA-CF. Practise on the coupon first.",
            "Two inserts go into the lobes (one each side, from the side the pod caps sit on). Two go into the tie bar bosses from the tail end. One goes up into the front block from below, above the holder's foot pocket.",
            "Stand the insert on the hole, put the iron in it, let it sink with light pressure, straight. Stop when it is flush. Hold a flat steel part on it for 10 s while it cools.",
            "Check: an M3 x 8 screw goes in by hand, straight, and the insert does not turn."])
E += [p("4. Assembly order (each slide in this order was checked clear on the CAD)", H2)]
E += steps(["Battery contacts: solder their leads first (wires 1 to 3). Drop the spring's plate into the U rim on the front bulkhead and the contact plate into the U rim on the rear bulkhead (the rims hold them; the cells press them).",
            "Leg N20: trim its stubs to 10.8 each side, solder its two leads (leave 40 mm slack) and lead them out of the back of the holder's slot. Set the motor in the holder (worm box on top), push the holder UP into its well from below (chamfered top edge first: it only goes in straight), lead the wires up the passage behind it, then one M3 x 8 cap screw up through the holder's foot into the insert. The holder is now held; it cannot drop out.",
            "Deploy N20: solder its two leads, lower it into its cradle from above (motor pointing down, worm box on the cradle walls); its leads go forward under the cradle's front wall into the same passage. Do not trim its stubs.",
            "Couplers (no glue): push each Ø9 coupler in from outside through the rail bore onto the deploy stub, D flats lined up; it is a press fit on the stub and the cap keeps it in.",
            "Cells: cell 1 base to the front spring, cell 2 button to the rear plate, both in the saddles. BMS on edge in the left corridor beside cell 1.",
            "TPU cell clamps: clamp 1 goes on the RIGHT of cell 1, clamp 2 on the LEFT of cell 2. Hold each one 1 mm in from the rail, push its blade down past the cell's shoulder, then push it out against the rail between its two stops. You should feel the cell pressed down and sideways; it no longer rattles.",
            "JST headers and capacitor: press the 2-pin header (left) and the 3-pin header (right) into their pockets in the tail bay floor from the tail, the capacitor into its cup.",
            "Deck 1 (VTX, INA219, BNO085 already wired) slides in from the tail: its edges go under the rails' lips and ride over the cell clamps; push until its front tongue is in the front bulkhead's slot. No click: it is held by the lips, the clamps push it up against them.",
            "Deck 2 (MP1584, both DRV8833, XIAO with USB-C at the tail) slides in from the tail on the rails' ledges; push it firmly home: its chamfered front jams in the wedge seat at the front (whatever the print, it seats where the slot is as thick as the deck).",
            "Drill leads out of the two small holes in the rails (x 59.5, z 12), with a 40 mm service loop outside each (so a pod can come off without cutting).",
            "Deploy lid: drop it in over the deploy N20, 3.5 mm back, then push it forward so its two front tongues go under the front block's roof.",
            "Belly cover: slide it on from the tail until it stops at the nose. Top cover: slide it on from the tail; its front end sits on the lid's rear tabs.",
            "The line: thread it in through the tail cover's UPPER hole from behind, over the frame's tie bar, round its rounded front, back under it and out of the LOWER hole. Put the tail cover on (its pockets take the two decks' tail tongues), two M3 x 8 countersunk screws. Tie the two ends to each other behind the cover (the knot sits in the launcher pusher's Ø14 hole). The pull goes into the frame's bar; the cover only guides the line.",
            "Righting leg: lay its cheeks in the side pockets of the front block (blade in the top cover's groove), push each Ø6 leg coupler in from outside through the plug hole, through the cheek, onto the stub (D flats lined up: press fits, no glue), then press a leg plug into each hole, flat top up. To take a plug out later: thread an M3 screw into its small hole and pull.",
            "Pods: drill motor into each arm's tube (can flats keyed, back end on the small post), M3 nut in the auger's hex pocket, screw the auger on until its base touches the shoulder, back off a quarter turn. LOCK WIRE (keeps the auger on the arm when it bites and pulls): straighten a paperclip (Ø1.0; or 1 mm steel wire), push it into the small hole near the auger's base and on round the groove inside until it stops (about three quarters of a turn, 40 mm). Cut it 3 mm outside the hole and bend that end down into the hole's mouth: nothing may stick out past the auger. Spin the auger by hand: it turns freely. Pull it hard: it moves 0.3 mm and stops. To take it off: lift the bent end with a knife tip and pull the wire out with pliers. Slide the arm head onto the coupler (D flat) with the pod folded along the flank. Cap on: its two bosses into the lobe's pockets, one M3 x 8 cap screw into the insert.",
            "Nose: camera in its pocket if fitted, then push the TPU nose straight onto the frame's seat until its bead clicks into the groove. To take it off: pull it straight off by hand. The real nose is open at the top over its last 5 mm (the leg's flute), so it grips less than the coupon's full ring: if it pulls off easily, ask for the next tighter snap."])
E += [img(OUT + "/review/r07_exploded.png", 120), PageBreak()]
E += [p("5. Wiring rules (read before you solder)", H2)]
E += steps(["XIAO 3V3 goes to the DRV8833 SLP / nSLEEP / EEP pad, never VCC or VIN (meter check: the pad must not beep to VM).",
            "The Schottky diode sits at the XIAO: MP1584 OUT+ to its anode, its striped end (cathode) to XIAO 5V.",
            "The capacitor goes on the XIAO side of the diode: long leg to XIAO 5V (the diode's striped end), striped leg to XIAO GND (wires 47, 48).",
            "DRV#2 A drives both drills; the LEFT drill's leads are swapped on purpose (the pods counter-rotate).",
            "Deploy direction as v35/v36: key 1 must turn the deploy stub anticlockwise seen from the left. If it turns the other way, swap the deploy N20's two leads at DRV#1 AOUT1 / AOUT2.",
            "Motor leads run in the right channel and the lead passage, never across the belly cover's hook path (new in v37: in v36 they crossed it).",
            "The camera, VTX and antenna are optional for the MVP: fit them, leave their wires out on the first build."])
E += [p("6. Wire cut list (lengths include 30 mm for the joints)", H2)]
wr = [["#", "From", "To", "Colour", "Gauge", "mm", "Note"]] + [[w["n"], w["fr"], w["to"], w["col"], w["g"].replace(" AWG", ""), w["len"], w["note"]] for w in WJ["wires"]]
E += [tbl(wr, [7, 40, 40, 14, 10, 9, 52], 6.8), PageBreak()]
E += [p("7. First power-up", H2)]
E += steps(["Nothing powered: meter in beep mode. VM to GND on each DRV8833: no steady beep. BMS P+ to P-: no steady beep. 5V to GND at the XIAO: no steady beep.",
            "MP1584 alone on a bench supply (or the cells before the BMS goes in): set 5.04 V with its screw, then switch off.",
            "Power loop plug out, cells in. USB: take the tail cover off (two screws) if your USB plug's body does not fit the window, and plug into the XIAO; flash firmware/dart (Board XIAO_ESP32S3, USB CDC On Boot Enabled). Serial Monitor 115200: you should see the KEDGE ready line.",
            "Type z: the I2C scan should list 0x40 (INA219) and 0x4A (BNO085). Type i: current near zero. Type b: attitude changes when you tilt the dart.",
            "Unplug USB, cover back on. Power loop plug in. The XIAO starts from the cells; the WiFi KEDGE appears; the web page at 192.168.4.1 shows the battery voltage (6.0 to 8.4 V)."])
E += [p("8. Motor direction test (pods off, leg off first; then again with them on)", H2)]
E += steps(["Key 2 (hold): the leg N20 stubs turn the way that lifts the leg up over the nose. Key @ turns them back. If wrong, swap the leg N20's leads at DRV#1 BOUT1 / BOUT2.",
            "Key 1: the deploy stubs turn anticlockwise seen from the left (the pods will swing down). Key ! turns them back. If wrong, swap the deploy leads at DRV#1 AOUT1 / AOUT2.",
            "Key 3: each drill turns so its auger screws INTO the ground (left pod left-hand auger, right pod right-hand). Key # backs them out. If one is wrong, swap that motor's two leads only.",
            "With the pods and leg fitted: run each key in short bursts. The pods stop on their deploy stops at %.2f° and on their fold stops at 0°; the leg stops on its groove floor folded and in the nose flute at the far rest." % P["DEPLOY_DEG"],
            "Then the yard pull test: kedge/DART_PULLTEST.md (luggage scale)."])
E += [p("Checks behind this sheet: check37 CLEAN at 1° (pods and leg), hard stops deploy +2.5° %.1f mm3 and fold -3° %.1f mm3 of overlap (they catch), every slide clear (incl. the cell clamps, the leg couplers and plugs); walls 1.2 and up; launcher fit with the dart 8 mm forward; STEP files reimport valid." %
        (C["stops"]["deploy_+2.5"], C["stops"]["fold_-3"]), S)]
doc = SimpleDocTemplate(PK + "/KEDGE_v37_run_sheet.pdf", pagesize=A4, leftMargin=14 * mm, rightMargin=14 * mm, topMargin=12 * mm, bottomMargin=12 * mm, title="KEDGE v37 run sheet", author="")
doc.build(E); print("wrote", PK + "/KEDGE_v37_run_sheet.pdf")
