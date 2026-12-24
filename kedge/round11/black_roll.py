#!/usr/bin/env python3
"""Is one black roll enough? Writes BLACK_ROLL.md.   python3 kedge/round11/black_roll.py
GRAMS: what Bambu Studio 02.09.02.65 said on 24 December 2026 for the ready files (100 % full, supports and brim inside), each opened and sliced here.
Launcher: base/print_sets/ready/ready.json; its fit test from the paper base/stages/1_fit_test (an older slicer). START_G and WASTE_G are guesses."""
import json, os
H = os.path.dirname(os.path.abspath(__file__)); R = H + "/../.."
START_G, WASTE_G = 3, 10          # GUESSED: line and cleaning at each start; end of the roll that can not be used
D = [  # what, prints, grams, hours each
    ("First small black piece (peel test)", 1, 10.0, 0.72), ("Go 1: leg, six-sided pieces, round shafts", 1, 8.4, .85), ("Go 2: arms, caps, trays, tail cover, motor holder", 1, 23.0, 1.72), ("Go 3, last: the body", 1, 49.7, 3.56),
    ("Two drills: first the bucket, then the dart", 1, 12.8, 1.13), ("Two more drills, the spare pair", 1, 12.8, 1.13), ("Spare leg", 1, 5.1, 0.64)]
X = [("Body once more (longest print, corners can lift)", 1, 49.7, 3.56), ("Leg once more (its ring is the weakest if the roll is damp)", 1, 5.1, 0.64), ("Two drills once more, if one breaks in the bucket", 1, 12.8, 1.13)]
PARTS = [("body", 49.7), ("both arms", 8.6), ("two trays, tail cover, motor holder, caps, round shafts, six-sided pieces with 2 spares", 17.7), ("leg", 5.1)]
j = json.load(open(R + "/base/print_sets/ready/ready.json")); g = lambda n: (j[n]["grams"], j[n]["time_h"])
L = [("Launcher's black fit test", 1, 47.0, 2.25)] + [(t, 1, *g(n)) for t, n in (("Launcher: sled and small parts", "5_launcher_strong_parts_PPACF_a_sled_and_small_parts.3mf"), ("Launcher: tall parts", "5_launcher_strong_parts_PPACF_b_tall_parts.3mf"), ("Launcher: motor side", "5_launcher_strong_parts_PPACF_c_motor_side.3mf"), ("Launcher: three parts on the wiper motor", "6_motor_strong_parts_PPACF.3mf"))]
s = lambda q: sum(n * (w + START_G) for _, n, w, _ in q); h = lambda q: sum(n * t for _, n, _, t in q)
hm = lambda t: f"{int(t)} h {round(t % 1 * 60):02d}" if round(t % 1 * 60) < 60 else f"{int(t) + 1} h 00"
rows = lambda q: [f"| {a} | {w:.0f} g | {hm(t)} |" for a, n, w, t in q]
d, x, l5, l6 = s(D), s(X), s(L[:4]), s(L[4:])
yes = lambda need, roll: f"yes, {roll - WASTE_G - need:.0f} g left" if need <= roll - WASTE_G else f"**no, {need + WASTE_G - roll:.0f} g short**"
C = [("Dart, nothing goes wrong", d), ("**Dart, with the three reprints**", d + x), ("The same, and the launcher's fit test and strong parts", d + x + l5), ("All of it, with the wiper motor's parts too", d + x + l5 + l6), ("Everything black, not one reprint", d + l5 + l6)]
o = ["# Is one black roll enough?", "", f"24 December 2026. Made by `black_roll.py`. **Weights and hours: calculated by the real Bambu Studio** from the ready files, supports and brim inside. Nothing black has been printed. {START_G} g for each start and {WASTE_G} g at the end of the roll are guessed.", "",
     f"**Answer: for the dart yes, also with reprints: about {d + x:.0f} g, less than half of a 500 g roll. For dart and launcher together no: 500 g is far too little, and 750 g ends before the last launcher parts.**", "",
     "## Enough for what?", "", "| | Needs | Roll of 500 g | Roll of 750 g |", "|---|---|---|---|"] + [f"| {a} | {w:.0f} g | {yes(w, 500)} | {yes(w, 750)} |" for a, w in C]
o += ["", "**So: dart first,** and its black parts in three goes ([WHICH_BLACK_DART](WHICH_BLACK_DART.md)), the next only when the one before fits: a wrong size then costs 8 g, not 81. Then weigh the roll again before every launcher print, and start only when it holds the grams of that print and 20 g more.", "", "## The dart, print by print", "", "| Print | Plastic | Printer |", "|---|---|---|"] + rows(D) + [f"| **Together, {h(D):.1f} hours, with {START_G} g for each start** | **{d:.0f} g** | **{hm(h(D))}** |"] + rows(X) + [f"| **With these reprints** | **{d + x:.0f} g** | **{hm(h(D + X))}** |"]
o += ["", "The three goes, 81 g: " + ", ".join(f"{a} {w:.0f} g" for a, w in PARTS) + ". Of these 5.5 g are supports. Before every print day come 12 hours of drying.", "",
      "**Which parts are most likely to fail is judged, not measured.** The body: the longest print, and its brim stands on only a third of its edge, because supports take the place. The leg: if the layers stick badly, its ring breaks first.", "", "## The launcher", "", "| Print | Plastic | Printer |", "|---|---|---|"] + rows(L) + [f"| **Together, with {START_G} g for each start** | **{l5 + l6:.0f} g** | **{hm(h(L))}** |"]
o += ["", "## How much is on your roll?", "", "1. **New and closed:** the box or the label on the spool says it: \"net weight\" or \"N.W.\", 0.5 kg, 0.75 kg or 1 kg. That is the plastic alone, without the spool.", "2. **Opened:** put it on the kitchen scale with its spool. Write down the grams and take a photo of the label.",
      "   - You weighed it when it was new? New minus now is what is gone.", "   - Not weighed? The label or the maker's page may say what the empty spool weighs. If not, do not guess: send the photo and the grams.", "3. **After every black print weigh again** and write the number on the box. Clearly more gone than in the table: something printed badly, look at the parts.", "",
      "**The body again?** Print go 3 once more. **The leg again?** Go 1 once more, 8 g with its small pieces.", "", "Weigh the roll dry, right after drying. The scale must carry 1 kg or more."]
open(H + "/BLACK_ROLL.md", "w").write("\n".join(o) + "\n"); print("\n".join(o[4:14]))
