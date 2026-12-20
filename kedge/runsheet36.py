"""KEDGE v36 build-day run sheet PDF (plain black, Arial-metric font, for a first build).  python3 runsheet36.py out36 pack_v36"""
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
J = json.load(open(OUT + "/parts.json")); P = J["P"]; C = json.load(open(OUT + "/check36.json")); MP = json.load(open(OUT + "/mass_props.json"))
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
E += [p("KEDGE dart v36: build day run sheet", H1),
      p(f"Dart: one PPA-CF frame carries every load; translucent PETG covers slide on from the tail; TPU nose. 160 long, {2 * 32.4:.1f} wide with the pods folded. "
        f"Mass about {fo['mass_g']:.0f} g with the bought parts, no putty. Righting leg 0 to {P['LEG_DEG']:.0f}°, drill pods hinged at x 50, 0 to {P['DEPLOY_DEG']}°. "
        "Every part was checked on the exact CAD meshes: no part touches another, the pods and the leg swing clear at 1° steps, the hard stops catch them, "
        "and every slide in this sheet's order goes in clear (check36: CLEAN)."),
      p("Rules for the whole day: the power loop plug stays OUT while you solder, move a wire or plug in USB. Never let the two cells touch metal "
        "together. One step at a time; each step says what you should see before you move on. Detailed wiring help: firmware/dart/WIRING.md and BENCH_TEST.md.")]
E += [p("1. Print", H2),
      p("Print in this order. Plate B first: its small parts check your PPA-CF settings and the fits (coupler into the arm head, cap onto its lobe) before the "
        "long frame print. Dry the PPA-CF before printing (it takes up water) and use a hardened nozzle. PPA-CF, PETG and TPU at 100 % infill; PLA 4 walls, 40 % gyroid. "
        "Hours are estimates; the slicer decides.")]
rows = [["Plate", "Material", "Parts", "Grams", "Hours (est.)"]]
order = ["B_PPA-CF_parts", "A_PPA-CF_frame", "C_PETG_case", "D_TPU_nose", "E_PLA_augers_leg"]
for k in order:
    v = PR["plates"][k]; rows.append([k.split("_", 1)[0], v["material"], ", ".join(v["parts"]), "%.0f" % v["grams"], "%.1f" % v["est_hours"]])
rows.append(["", "", "Total", "%.0f" % PR["totals"]["grams"], "%.1f" % PR["totals"]["est_hours"]])
E += [tbl(rows, [12, 18, 105, 14, 20])]
E += [p("How each part lies on the bed (the layer directions were chosen for the loads):", B)]
ori = [["Part", "Lies on the bed", "Supports"]]
txt = {"frame": "belly down on the keel strip (layers flat: the tow and the rail bending run in the layers)",
       "tail_plate": "on its lower edge, tie holes horizontal (the tie web and T-tongues load in the layers)", "deck": "flat, ribs up", "deck2": "flat",
       "leg_carrier": "on its flat side (one long wall on the bed, the two small tongues lie flat): standing on its curved bottom it only touches the bed on a strip and topples", "cover_top": "standing on its tail end, 8 mm brim (tall and thin: no supports needed this way)", "cover_belly": "standing on its tail end, 8 mm brim (135 tall, 1.2 thick)", "hatch": "crown up",
       "nose": "tip down", "cap_L": "outer face down", "cap_R": "outer face down", "drill_leg_L": "on the head's outer face", "drill_leg_R": "on the head's outer face",
       "coupler_L": "on its D flat", "coupler_R": "on its D flat", "leg_coupler_L": "on its D flat", "leg_coupler_R": "on its D flat",
       "leg_plug_L": "outer face up", "leg_plug_R": "outer face up", "drill_leg_L_auger": "standing on its base, sharp point up (print the last layers slowly so the point stays sharp)", "drill_leg_R_auger": "standing on its base, sharp point up (print the last layers slowly so the point stays sharp)",
       "righting_leg": "upside down (blade crown on the bed), brim 5 mm"}
sup = {"frame": "tree supports under the front block's lower sides, the tail blocks and the lobes; none inside", "deck": "none", "deck2": "none", "nose": "none",
       "drill_leg_L_auger": "none, brim 5 mm", "drill_leg_R_auger": "none, brim 5 mm", "coupler_L": "none", "coupler_R": "none", "leg_coupler_L": "none", "leg_coupler_R": "none"}
for n, t in txt.items():
    ori.append([n, t, sup.get(n, "tree supports only where the slicer marks overhangs" if PR["parts"][n]["supports"] != "none" else "none")])
E += [tbl(ori, [32, 80, 57], 7.5), PageBreak()]
E += [p("2. Parts you need besides the prints", H2)]
bought = [["Part", "Qty", "Note"],
          ["XIAO ESP32S3, DRV8833 carrier, INA219, BNO085, MP1584 buck", "1, 2, 1, 1, 1", "as v35; MP1584 set to 5.04 V before it is connected"],
          ["OTOTEC 2S stick BMS, 18350 cells", "1, 2", "BMS stands on edge in the left corridor"],
          ["N20 worm gearmotor (deploy, righting leg)", "2", "deploy N20 stubs NOT trimmed; leg N20 stubs trimmed to 10.8 each side (as v35)"],
          ["Drill gearmotor (threaded M3 shaft) and M3 nut", "2 + 2", "nut pressed into the auger's hex pocket, threadlocker on the shaft"],
          ["M3 x 4 x 5 brass heat-set inserts", "4", "2 in the lobes (pod caps), 2 in the tail boss (tail plate); holes Ø4.0 x 6, as the launcher's"],
          ["M3 x 8 cap screws / M3 x 8 countersunk", "2 / 2", "cap screws hold the pod caps; countersunk screws hold the tail plate"],
          ["Battery spring, contact plate, BM strip", "1 each", "spring on the front bulkhead, plate on the rear bulkhead"],
          ["JST-XH 2-pin socket + shorting plug, JST-XH 3-pin socket", "1 + 1, 1", "glued to the bracket in the tail bay, plugs from the tail face"],
          ["Schottky 1N5817 or SS14; electrolytic 470 to 1000 uF, 10 V or more", "1, 1", "the capacitor goes on the XIAO side of the diode (new in v36)"],
          ["Caddx Ant, Zeus VTX, u.FL antenna", "1 each", "optional for the first build: fit them, do not wire them yet"],
          ["Wire 22/24/26/28 AWG (silicone for the drill and leg leads), heat shrink, CA glue, threadlocker", "", "cut list in section 6"]]
E += [tbl(bought, [72, 22, 75], 8)]
E += [p("3. Heat-set inserts (before anything else goes into the frame)", H2)]
E += steps(["The holes are Ø4.0 and 6 deep, the same as the launcher's (the insert is 5 long; 1 mm is melt room). Soldering iron with an insert tip (or a clean conical tip) at 290 to 300 °C: PPA-CF needs about its print temperature. Practise one on a spare print first.",
            "Two inserts go into the holes in the lobes (one each side, x 37, z 9.5, from the side the pod caps sit on). Two go into the tail boss from the tail end (y +-3, z -14).",
            "Stand the insert on the hole, put the iron in it, let it sink by its own weight with light pressure, straight. Stop when it is flush. Hold a flat steel part on it for 10 s while it cools.",
            "Check: an M3 x 8 screw goes in by hand, straight, and the insert does not turn. Each M3 x 8 gets 4 mm or more of thread in its insert."])
E += [p("4. Assembly order (each slide in this order was checked clear on the CAD)", H2)]
E += steps(["Solder the battery leads first (wires %s): the front spring's tab (B-), the BM strip, the rear plate's tab (B+). Glue the spring onto the front bulkhead's rear face (x 58.6) and the plate onto the rear bulkhead's front face (x 137.2)." % ", ".join(str(n) for n in (1, 2, 3)),
            "Leg N20: trim its stubs to 10.8 each side, solder its two leads (leave 40 mm slack), set it in the leg carrier (worm box on the carrier's walls), and push the carrier UP into its well from below. The stubs rise into their slots; the carrier's tongues close them.",
            "Deploy N20: solder its two leads, lower it into its cradle from above (motor pointing down, worm box resting on the cradle walls), leads out through the notch in the cradle's right wall. Do not trim its stubs.",
            "Couplers: put a drop of CA in each Ø9 coupler's D socket and push it in from outside through the rail bore onto the deploy stub (D flats lined up). Wipe off any CA outside.",
            "Cells: cell 1 base to the front spring, cell 2 button to the rear plate, both in the saddles. BMS on edge in the left corridor beside cell 1. Glue the two JST headers to the bracket in the tail bay (2-pin left, 3-pin right), the capacitor standing in the tail bay.",
            "Deck 1 (VTX, INA219, BNO085 already soldered to their wires) slides in from the tail: ribs over the cells, front tongue into the front bulkhead's slot, rear hook under the bracket's lip.",
            "Deck 2 (MP1584, both DRV8833, XIAO with its USB-C at the tail) slides in from the tail with its edges in the rails' grooves. Wires between the decks go through the slots and windows.",
            "Drill leads out of the two small holes in the rails (x 59.5, z 15), 25 mm loop outside each.",
            "Deploy lid: drop it in over the deploy N20, then push it 3.5 mm forward so its two front tongues go under the front block.",
            "Belly cover: slide it on from the tail along the rails until it stops at the nose. Top cover: slide it on from the tail; its front end locks the lid's rear tabs.",
            "Tail plate: push it UP into the two T-slots in the tail blocks (its plugs fill the slot ends flush), then two M3 x 8 countersunk screws into the tail inserts. Thread the line through the two tie holes and tie it to itself (bowline and a stopper knot) behind the face.",
            "Righting leg: lay its cheeks in the side pockets of the front block (blade in the top cover's groove), push each Ø6 leg coupler in from outside through the counterbore, through the cheek, onto the stub (CA on the stub and in the cheek), then press a leg plug into each counterbore (CA).",
            "Pods: drill motor into each arm's bushing (can flats keyed), M3 nut in the auger's hex pocket, threadlocker on the shaft, screw the auger on until its base touches the shoulder, back off half a turn. Slide the arm head onto the coupler (D flat), with the pod folded along the flank. Cap on: its two bosses into the lobe's pockets, one M3 x 8 cap screw into the insert. No glue on the arm heads: the cap holds them.",
            "Nose: camera in its pocket if fitted, then press the TPU nose onto the frame's conical seat."])
E += [img(OUT + "/review/r07_exploded.png", 120), PageBreak()]
E += [p("5. Wiring rules (read before you solder)", H2)]
E += steps(["XIAO 3V3 goes to the DRV8833 SLP / nSLEEP / EEP pad, never VCC or VIN (meter check: the pad must not beep to VM).",
            "The Schottky diode sits at the XIAO: MP1584 OUT+ to its anode, its striped end (cathode) to XIAO 5V.",
            "v36: the capacitor goes on the XIAO side of the diode: long leg to XIAO 5V (the diode's striped end), striped leg to XIAO GND (wires 47, 48). It keeps the XIAO alive through a short contact bounce at landing.",
            "DRV#2 A drives both drills; the LEFT drill's leads are swapped on purpose (the pods counter-rotate).",
            "Deploy direction is the same as v35 (no firmware change): key 1 must turn the deploy stub anticlockwise seen from the left. If it turns the other way, swap the deploy N20's two leads at DRV#1 AOUT1 / AOUT2.",
            "The camera, VTX and antenna are optional for the MVP: fit them, leave their wires (18 to 22) out on the first build."])
E += [p("6. Wire cut list (lengths include 30 mm for the joints)", H2)]
wr = [["#", "From", "To", "Colour", "Gauge", "mm", "Note"]] + [[w["n"], w["fr"], w["to"], w["col"], w["g"].replace(" AWG", ""), w["len"], w["note"]] for w in WJ["wires"]]
E += [tbl(wr, [7, 40, 40, 14, 10, 9, 52], 6.8), PageBreak()]
E += [p("7. First power-up", H2)]
E += steps(["Nothing powered: meter in beep mode. VM to GND on each DRV8833: no steady beep. BMS P+ to P-: no steady beep. 5V to GND at the XIAO: no steady beep.",
            "MP1584 alone on a bench supply (or the cells before the BMS goes in): set 5.04 V with its screw, then switch off.",
            "Power loop plug out, cells in. Plug USB into the XIAO through the tail plate's window and flash firmware/dart (Board XIAO_ESP32S3, USB CDC On Boot Enabled). Serial Monitor 115200: you should see the KEDGE ready line.",
            "Type z: the I2C scan should list 0x40 (INA219) and 0x4A (BNO085). Type i: current near zero. Type b: attitude changes when you tilt the dart.",
            "Unplug USB. Power loop plug in. The XIAO starts from the cells; the WiFi KEDGE appears; the web page at 192.168.4.1 shows the battery voltage (6.0 to 8.4 V)."])
E += [p("8. Motor direction test (pods off, leg off first; then again with them on)", H2)]
E += steps(["Key 2 (hold): the leg N20 stubs turn the way that lifts the leg up over the nose. Key @ turns them back. If wrong, swap the leg N20's leads at DRV#1 BOUT1 / BOUT2.",
            "Key 1: the deploy stubs turn anticlockwise seen from the left (the pods will swing down). Key ! turns them back. If wrong, swap the deploy leads at DRV#1 AOUT1 / AOUT2.",
            "Key 3: each drill turns so its auger screws INTO the ground (left pod left-hand auger, right pod right-hand). Key # backs them out. If one is wrong, swap that motor's two leads only.",
            "With the pods and leg fitted: run each key in short bursts. The pods stop on their deploy stops at %.2f° and on their fold stops at 0°; the leg stops on its groove floor folded and in the nose flute at the far rest." % P["DEPLOY_DEG"],
            "Then the yard pull test: kedge/DART_PULLTEST.md (luggage scale)."])
E += [p("Checks behind this sheet: check36 CLEAN at 1° (pods %d steps, leg %d steps), hard stops deploy +2.5° %.1f mm3 and fold -3° %.1f mm3 of overlap (they catch), every slide clear; launcher fit with the dart 8 mm forward: fits all 585 base states; STEP files reimport valid." %
        (int(P["DEPLOY_DEG"]) + 2, int(P["LEG_DEG"]) + 2, C["stops"]["deploy_+2.5"], C["stops"]["fold_-3"]), S)]
doc = SimpleDocTemplate(PK + "/KEDGE_v36_run_sheet.pdf", pagesize=A4, leftMargin=14 * mm, rightMargin=14 * mm, topMargin=12 * mm, bottomMargin=12 * mm, title="KEDGE v36 run sheet", author="")
doc.build(E); print("wrote", PK + "/KEDGE_v36_run_sheet.pdf")
