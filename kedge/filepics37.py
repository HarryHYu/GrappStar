"""One labelled picture per dart print file, in plain words (PACK/pictures/<file>.jpg), and one page with all of them
(KEDGE_v37_what_is_in_each_file.pdf): what it is, material, settings, time.  .venv/bin/python filepics37.py OUT PACK"""
import sys, os, json, re
import numpy as np, trimesh
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "base"))
from tools import stage_kit as K
from PIL import Image, ImageDraw, ImageFont
from platenames37 import files, BRIM, path
import round37 as R
OUT, PK = sys.argv[1], sys.argv[2]; TEN = R.ten(PK)
D = f"{PK}/pictures"; os.makedirs(D, exist_ok=True)
SL = json.load(open(f"{PK}/slices.json"))
WORD = dict(frame="the frame (main body)", tail_plate="tail cover", deck="lower tray", deck2="upper tray", leg_carrier="holder of the leg motor", cap_L="left hinge cap", cap_R="right hinge cap",
            cover_top="top cover", cover_belly="belly cover", hatch="lid", drill_leg_L="left drill arm", drill_leg_R="right drill arm", drill_leg_L_auger="left drill (1 dimple)",
            drill_leg_R_auger="right drill (2 dimples)", coupler_L="round shaft", coupler_R="round shaft", righting_leg="righting leg", leg_coupler_L="six-sided piece (2 are spares)",
            leg_coupler_R="six-sided piece (2 are spares)", leg_coupler_spare_1="six-sided piece (2 are spares)", leg_coupler_spare_2="six-sided piece (2 are spares)", contact_bridge="soft bridge", cell_ring_1="soft rings", cell_ring_2="soft rings", spring_collar="soft collar", camera_dummy="soft dummy", on_key="key (2, one is the spare)", on_key_spare="key (2, one is the spare)", nose="nose", cell_pad_1="battery clamp", cell_pad_2="battery clamp",
            nut_gauge_L="nut gauges", nut_gauge_R="nut gauges", insert_wrench="block with the slit",
            tray_rack_1="racks for the trays", tray_rack_2="racks for the trays", line_threader_1="curved needles", line_threader_2="curved needles", paperclip_former="small round post", motor_gauge="motor gauge")
TPUC, PLAC, CFC, PETGC = "#e0b040", "#c9ccd1", "#5a5f66", "#bcd3e6"
ABOUT = {      # what it is | settings (tree supports: "build plate only" everywhere)
    "0_PLA_fit_coupon": ("The fit test. Small pieces with three sizes each: it shows which gaps your printer needs. Print this first.", "tree supports, build plate only"),
    "0b_TPU_fit_coupon_rings": ("The rubbery half of the fit test.", "no supports, slow"),
    "0c_PLA_socket_test": ("One tiny block of the fit test. Only if you printed the fit test before 23 December: its square holes were too small then.", "no supports"),
    "E_PLA_augers": ("The two drills, for the garden test and for the real dart.", "tree supports, build plate only, Don't support bridges on, %d mm brim" % BRIM["E"]),
    "T_PLA_test_build": ("The whole test dart on one plate, in cheap PLA: every hard part and the small tools you need to put it together. The orange parts need a brim.", "tree supports, build plate only, %d mm brim on the six orange parts" % BRIM["T"]),
    "D_TPU_nose_clamps": ("The soft parts, for the test build and the real dart.", "no supports, slow"),
    "A_PPA-CF_real": ("The real dart: all the strong black parts on one plate. Only after the test build is good.", "tree supports, build plate only, Don't support bridges on, %d mm brim on the two orange parts, dry filament" % BRIM["A"]),
    "C_PETG_case": ("The real dart, the see-through covers.", "tree supports, build plate only, Don't support bridges on, %d mm brim on both covers" % BRIM["C"]),
}
hm = lambda h: "%d h %02d" % (int(h + 1 / 120), round((h + 1 / 120) % 1 * 60 // 5 * 5)) if h >= 1 else "%d min" % max(5, round(h * 12) * 5)
if TEN:
    ABOUT["0_PLA_fit_coupon"] = ("The fit test, the same as in the last round. Printed already? Then do not print it again.", ABOUT["0_PLA_fit_coupon"][1])
    ABOUT["E_PLA_augers"] = ("The two new drills, only for the new body.", ABOUT["E_PLA_augers"][1])
    ABOUT["T_PLA_test_build"] = ("The whole dart with the new body and the new drills in cheap PLA. You do not have to print it: it is there if you want to try the new shapes in plastic first. **Never a battery cell in it, although it looks like the real one.** The orange parts need a brim.", ABOUT["T_PLA_test_build"][1])
    ABOUT["D_TPU_nose_clamps"] = ("The soft parts, the same as in the last round.", ABOUT["D_TPU_nose_clamps"][1])
    ABOUT["A_PPA-CF_real"] = ("The strong black parts, all on one plate. Only after the five measurements are in.", ABOUT["A_PPA-CF_real"][1])
    if R.elf(PK):
        ABOUT["D_TPU_nose_clamps"] = ("The soft parts: nose and battery clamps as before; new are the soft bridge, the soft collar for the battery spring, two soft rings for the battery cells and the soft dummy for the camera's place. Only the prints: no battery cell now.", "no supports, brim 3 mm, slow")
        ABOUT["E_PLA_augers"] = ("The two new drills, only for the new body. One file for both plastics: <b>black PPA-CF for everything that pulls</b>, PLA only to try them dry or up to 4 kg of pull.".replace("<b>", "**").replace("</b>", "**"), ABOUT["E_PLA_augers"][1])
        ABOUT["K_PLA_key"] = ("The key of the ON plug, twice: one is the spare. A bright colour, never the black plastic: it has carbon in it and sits beside live pins.", "no supports")
    ABOUT["C_PETG_case"] = ("The see-through covers. Only after the five measurements are in.", ABOUT["C_PETG_case"][1])
bl = ([("box", R.WARN_DRILLS + " " + R.WARN_WAIT), ("p", "**These files are new in round %s. They lie in the folder %s and wait there:** " % (R.rnd(PK), R.WAIT) + ", ".join([g[0] for g in R.GOES] * R.elf(PK) + [v for k, v in R.files(PK).items() if R.place(PK, k) == R.WAIT]) + ". The other files are only here to have the set complete."),
       ("p", "**The order:** measure the first plastic dart, send the five sizes, wait for the answer. Then the drills, the strong black parts and the covers. " + ("**The black parts come in three goes: the next go only when the one before fits. The body is the last.** " + R.MUST_BLACK + " " if R.elf(PK) else "") + ("**The soft parts and the key are new and do not wait:** folder print_now. The fit test is the same as before." if R.elf(PK) else "The fit test and the soft parts are the same as in the last round: printed already? Skip them.")),
       *([] if R.elf(PK) else [("p", "**One more small file** lies in another folder: docs/review/attack_wiring/plug_key/on_key_x3_PLA.3mf, the printed key of the plug that switches the dart on. How to print it: FIX_SHEET.pdf beside it.")])] if TEN else []) + [("p", "One picture for each print file of the dart, seen from the front of the printer. " + ("" if TEN else "The number in front of the name is the order. ") + "Everything at 0.2 mm layers and 100 % infill.")]
BIG = ("T_PLA_test_build", "A_PPA-CF_real"); BRIMMED = "#e58a2e"; ONLY = sys.argv[3] if len(sys.argv) > 3 else None                    # ONLY: just this picture, no PDF


def big_plate(key, fn, ms, col):
    """The one big plate: the whole 256 bed from high up, the parts that need a brim in orange, a number on each part and the words under the picture."""
    BR = json.load(open(f"{PK}/plate_one_PLA.json"))["brim_mm"]; w, h = 1800, 1760
    SHORT = {"frame": "main body (frame)", "drill_leg_L_auger": "left drill", "drill_leg_R_auger": "right drill", "leg_coupler_L": "six-sided pieces (4)", "leg_coupler_R": "six-sided pieces (4)",
             "leg_coupler_spare_1": "six-sided pieces (4)", "leg_coupler_spare_2": "six-sided pieces (4)", "nut_gauge_L": "nut gauges (2)", "nut_gauge_R": "nut gauges (2)", "tray_rack_1": "tray racks (2)",
             "tray_rack_2": "tray racks (2)", "line_threader_1": "rope needles (2)", "line_threader_2": "rope needles (2)", "coupler_L": "round shafts (2)", "coupler_R": "round shafts (2)", "leg_carrier": "leg motor holder"}
    v = K.view(fn, (128, 124, 0), 760, -90, 74, w=w, h=h, shadow=200)
    bed = trimesh.creation.box((256, 256, 1)); bed.apply_translation([128, 128, -0.55])
    K.shots([("bed", (np.asarray(bed.vertices, float), np.asarray(bed.faces)), "#f2efe6", {})]
            + [(n, (np.asarray(m.vertices, float), np.asarray(m.faces)), BRIMMED if n in BR else col) for n, m in ms], [v])
    im = Image.open(fn).convert("RGB"); d = ImageDraw.Draw(im); font = lambda q: ImageFont.truetype("/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf", q); NO = {}
    for n, m in sorted(ms, key=lambda q: q[1].bounds[0][1]):                                          # from front to back: a number on each part, the words in a list under the picture
        k = NO.setdefault(SHORT.get(n, WORD[n]), len(NO) + 1); lo, hi = m.bounds
        x, y = K.project(v, [((lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, hi[2] if n not in ("cover_top", "cover_belly") else lo[2])])[0]
        if max(hi[0] - lo[0], hi[1] - lo[1]) < 16: x = K.project(v, [(lo[0], (lo[1] + hi[1]) / 2, hi[2])])[0][0] - 32                 # a tiny part: the number stands beside it
        d.ellipse((x - 25, y - 25, x + 25, y + 25), fill="white", outline="black", width=3); d.text((x, y), str(k), font=font(34), fill="black", anchor="mm")
    im.save(fn, quality=95); K.trim(fn); im = Image.open(fn).convert("RGB"); L = [(k, t) for t, k in NO.items()]; c = 3; rows = -(-len(L) // c)
    full = Image.new("RGB", (im.width, im.height + 20 + 52 * rows), "white"); full.paste(im, (0, 0)); d = ImageDraw.Draw(full)
    for i, (k, t) in enumerate(L): d.text((20 + (i // rows) * (im.width // c), im.height + 20 + 52 * (i % rows)), f"{k}  {t}", font=font(38), fill="black")
    full.save(fn, quality=90)


ITEMS = [q for key, stem in sorted(files(PK).items(), key=lambda t: t[1]) for q in ([(key, g[0], g) for g in R.GOES] if key[0] == "A" and R.elf(PK) else [(key, stem, None)])]          # round 11: the black parts in three goes
for key, stem, go in ITEMS:
    if ONLY and key != ONLY: continue
    s = trimesh.load(path(PK, key)); ms = []
    for n in s.graph.nodes_geometry:
        T, g = s.graph[n]; m = s.geometry[g].copy(); m.apply_transform(T); ms.append((n, m))
    if go: ms = [q for q in ms if q[0] in go[2]]; assert len(ms) == len(go[2])
    lo = np.min([m.bounds[0] for _, m in ms], axis=0); hi = np.max([m.bounds[1] for _, m in ms], axis=0); size = hi - lo
    col = TPUC if "TPU" in key else CFC if "PPA" in key else PETGC if "PETG" in key else PLAC
    fn = f"{D}/{stem}.jpg"; w, h = 1300, 1100
    if key in BIG and not go: big_plate(key, fn, ms, col)
    else:
        c = (lo + hi) / 2; r = max(size[0], 1.25 * size[1], 1.1 * size[2], 30)
        v = K.view(fn, tuple(c), r * 3.0, -94, 46, w=w, h=h, shadow=max(160, r))
        bed = trimesh.creation.box((size[0] + 14, size[1] + 14, 1)); bed.apply_translation([c[0], c[1], lo[2] - 0.55])
        K.shots([("bed", (np.asarray(bed.vertices, float), np.asarray(bed.faces)), "#f2efe6", dict(edges=False))]
                + [(n, (np.asarray(m.vertices, float), np.asarray(m.faces)), col) for n, m in ms], [v])
        if key[0] != "0":                                       # the fit test's letters are on its own sheet
            im = Image.open(fn).convert("RGB"); d = ImageDraw.Draw(im); f = ImageFont.truetype("/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf", 25)
            P = {n: K.project(v, [tuple(m.centroid)])[0] for n, m in ms}; box = K.project(v, [tuple(q) for _, m in ms for q in trimesh.bounds.corners(m.bounds)] + [tuple(q) for q in trimesh.bounds.corners(bed.bounds)])
            y0, y1 = min(q[1] for q in box), max(q[1] for q in box); base = {n: K.project(v, [(m.centroid[0], m.centroid[1], lo[2])])[0][1] for n, m in ms}; mid = (min(base.values()) + max(base.values())) / 2
            G = {}
            for n in P: assert n in WORD, n; G.setdefault(WORD[n], []).append(n)
            BOX = []; rows = {}                                           # one label per word, in rows above (rear parts) and below (front parts) the plate
            for t, ns in sorted(G.items(), key=lambda q: np.mean([P[n][0] for n in q[1]])):
                up = len(set(base.values())) > 1 and max(base.values()) - min(base.values()) > 60 and np.mean([base[n] for n in ns]) < mid
                q = d.textbbox((0, 0), t, font=f, anchor="mm"); hw = (q[2] - q[0]) / 2 + 8; x = min(max(float(np.mean([P[n][0] for n in ns])), hw + 6), w - hw - 6); r_ = 0
                while any(abs(x - x2) < hw + h2 + 8 for x2, h2 in rows.get((up, r_), [])): r_ += 1
                rows.setdefault((up, r_), []).append((x, hw)); y = (y0 - 30 - 38 * r_) if up else (y1 + 30 + 38 * r_)
                for n in ns:
                    d.line([(x, y), tuple(P[n])], fill="#c2210c", width=2); d.ellipse([P[n][0] - 4, P[n][1] - 4, P[n][0] + 4, P[n][1] + 4], fill="#c2210c")
                BOX.append((x, y, t))
            for x, y, t in BOX:                                 # the words over the lines
                q = d.textbbox((x, y), t, font=f, anchor="mm"); d.rectangle((q[0] - 7, q[1] - 5, q[2] + 7, q[3] + 5), fill="white", outline="black"); d.text((x, y), t, font=f, fill="black", anchor="mm")
            im.save(fn, quality=90)
    K.trim(fn)
    mat = "PPA-CF or PLA" if key[0] == "E" and R.elf(PK) else "TPU" if "TPU" in key else "PPA-CF" if "PPA" in key else "PETG" if "PETG" in key else "PLA"; q = dict(time_h=go[4], grams=go[3]) if go else SL[key]
    what = f"{ABOUT[key][0]} **{mat}**, {ABOUT[key][1]}" if not go else f"**Go {R.GOES.index(go) + 1} of 3:** {go[5]}. " + (f"**Go on only when** {go[6]}. Not? Stop, send the size." if go[6] else f"**Only when go 1 and go 2 fit.** It lies in its own folder: {R.LAST.replace('_', ' ')}.") + (" **" + R.TINY + "**" if go is R.GOES[0] else "") + f" **{mat}**, tree supports, build plate only, " + ("no brim" if go is R.GOES[1] else "%d mm brim" % BRIM["A"]) + ", dry filament, all inside the file in the folder ready"
    wd, ht = Image.open(fn).size; wmm = min(178, 178 * wd / ht) if key in BIG and not go else min(150 if key[0] == "E" else 120, (88 if key[0] in "EC" else 62) * wd / ht)
    bl += [("h", (stem if go or not TEN else R.files(PK).get(key, stem)).replace("_", " ")), ("img", fn, wmm, f"{what}, {hm(q['time_h'])}, {q['grams']:.0f} g.")]
    print(stem, flush=True)
if ONLY: sys.exit(0)
K.sheet(R.pdf(PK, "what_is_in_each_file"), "The dart's print files, round " + R.rnd(PK) if TEN else "The dart's print files", bl)
print("wrote", R.pdf(PK, "what_is_in_each_file"))
