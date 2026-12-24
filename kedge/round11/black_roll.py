#!/usr/bin/env python3
"""Is one black roll enough? Writes BLACK_ROLL.md.   python3 kedge/round11/black_roll.py
GRAMS and hours: out of the sliced files, docs/next_version/faster_print/black_roll/sliced (Bambu Studio 02.09.02.65, made by slice_all.py there), read by plan.py. START_G and WASTE_G are guesses."""
import os, sys
H = os.path.dirname(os.path.abspath(__file__)); R = H + "/../.."
sys.path.insert(0, R + "/docs/next_version/faster_print/black_roll"); sys.dont_write_bytecode = True; import plan as P; q_ = lambda t, n: (t, 1, P.grams(n), P.hours(n))
START_G, WASTE_G = P.START, P.END          # GUESSED: line and cleaning at each start; end of the roll that can not be used
D = [q_("First small black piece (peel test)", "piece"), q_("Go 1: leg, six-sided pieces, round shafts", "go1"), q_("Go 2: arms, caps, trays, tail cover, motor holder", "go2"), q_("Go 3, last: the body", "body"), q_("Two drills: first the bucket, then the dart", "drills"), q_("Two more drills, the spare pair", "drills")]
X = [q_("Body once more (longest print, corners can lift)", "body"), q_("Go 1 once more (the leg's ring is the weakest if the roll is damp)", "go1"), q_("Two drills once more, if one breaks in the bucket", "drills")]
PARTS = [("body", 49.7), ("both arms", 10.0), ("two trays, tail cover, motor holder, caps, round shafts, six-sided pieces with 2 spares", 17.7), ("leg", 5.1)]
L = [q_("Launcher's black fit test", "fit"), q_("Launcher: sled and small parts", "sled"), q_("Launcher: yoke and sleeve", "yoke"), q_("Launcher: winch shaft and collar", "shaft"), q_("Launcher: motor side", "motor"), q_("Launcher: three parts on the wiper motor", "wiper")]
s = lambda q: sum(n * (w + START_G) for _, n, w, _ in q); h = lambda q: sum(n * t for _, n, _, t in q)
hm = lambda t: f"{int(t)} h {round(t % 1 * 60):02d}" if round(t % 1 * 60) < 60 else f"{int(t) + 1} h 00"
rows = lambda q: [f"| {a} | {w:.0f} g | {hm(t)} |" for a, n, w, t in q]
d, x, l5, l6 = s(D), s(X), s(L[:5]), s(L[5:])
yes = lambda need, roll: f"yes, {roll - WASTE_G - need:.0f} g left" if need <= roll - WASTE_G else f"**no, {need + WASTE_G - roll:.0f} g short**"
C = [("Dart, nothing goes wrong", d), ("**Dart, with the three reprints**", d + x), ("The same, and the launcher's fit test and strong parts", d + x + l5), ("All of it, with the wiper motor's parts too", d + x + l5 + l6), ("Everything black, not one reprint", d + l5 + l6)]
o = ["# Is one black roll enough?", "", f"24 December 2026. Made by `black_roll.py`. **Weights and hours: calculated by the real Bambu Studio** from the ready files, supports and brim inside. Nothing black has been printed. {START_G} g for each start and {WASTE_G} g at the end of the roll are guessed.", "",
     f"**Answer: for the dart yes, also with reprints: about {d + x:.0f} g, less than half of a 500 g roll. For dart and launcher together no: 500 g is far too little, and 750 g ends before the last launcher parts, but it reaches for the launcher worked by hand.**", "",
     "## Enough for what?", "", "| | Needs | Roll of 500 g | Roll of 750 g |", "|---|---|---|---|"] + [f"| {a} | {w:.0f} g | {yes(w, 500)} | {yes(w, 750)} |" for a, w in C]
assert round(d + x + s(L[:3])) == 620 and round(d + l5 + l6) == 780, "WHICH_BLACK.md must be made again too"
o += ["", f"**The same sums as in WHICH_BLACK.** Its {d + x + s(L[:3]):.0f} g are dart, reprints and the launcher worked by hand; the {d + x + l5:.0f} g here also hold the motor side, {s(L[3:4]):.0f} g."]
o += ["", "**So: dart first,** and its black parts in three goes ([WHICH_BLACK_DART](WHICH_BLACK_DART.md)), the next only when the one before fits: a wrong size then costs 8 g, not 83. Then weigh the roll again before every launcher print, and start only when it holds the grams of that print and 20 g more. **One plate fails: what is still possible?** [WHICH_BLACK](../../docs/next_version/faster_print/black_roll/WHICH_BLACK.md).", "", "## The dart, print by print", "", "| Print | Plastic | Printer |", "|---|---|---|"] + rows(D) + [f"| **Together, {h(D):.1f} hours, with {START_G} g for each start** | **{d:.0f} g** | **{hm(h(D))}** |"] + rows(X) + [f"| **With these reprints** | **{d + x:.0f} g** | **{hm(h(D + X))}** |"]
o += ["", "The three goes, 83 g: " + ", ".join(f"{a} {w:.0f} g" for a, w in PARTS) + ". Of these 5.8 g are supports. Before every print day come 12 hours of drying.", "",
      "**Which parts are most likely to fail is judged, not measured.** The body: the longest print, and its brim stands on only a third of its edge, because supports take the place. The leg: if the layers stick badly, its ring breaks first.", "", "## The launcher", "", "| Print | Plastic | Printer |", "|---|---|---|"] + rows(L) + [f"| **Together, with {START_G} g for each start** | **{l5 + l6:.0f} g** | **{hm(h(L))}** |"]
o += ["", "## How much is on your roll?", "", "1. **New and closed:** the box or the label on the spool says it: \"net weight\" or \"N.W.\", 0.5 kg, 0.75 kg or 1 kg. That is the plastic alone, without the spool.", "2. **Opened:** put it on the kitchen scale with its spool. Write down the grams and take a photo of the label.",
      "   - You weighed it when it was new? New minus now is what is gone.", "   - Not weighed? The label or the maker's page may say what the empty spool weighs. If not, do not guess: send the photo and the grams.", "3. **After every black print weigh again** and write the number on the box. Clearly more gone than in the table: something printed badly, look at the parts.", "",
      "**The body again?** Print go 3 once more. **The leg again?** Go 1 once more, 8 g with its small pieces.", "", "Weigh the roll dry, right after drying. The scale must carry 1 kg or more."]
open(H + "/BLACK_ROLL.md", "w").write("\n".join(o) + "\n"); print("\n".join(o[4:14]))
