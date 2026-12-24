#!/usr/bin/env python3
"""How strong is the black dart when it is damp or hot?   python3 docs/review/dart11/dry_wet_hot.py  -> prints the tables of DRY_WET_HOT.md. All calculated.
Loads: kedge/phys39/calc37.json (75 N of rope, scaled) and kedge/round11/socket/SOCKET.md (the drill's socket at 40 N, stronger shape of 24 December). Strengths: the sheets named in DRY_WET_HOT.md."""
import json, os
S = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../kedge/phys39/calc37.json")))["stresses_75N_and_landing"]
g = lambda n: next(v for k, v in S.items() if k.startswith(n)); R = 40 / 75
# MPa, dry, 23 degrees: the lowest and the highest sheet. Along: 110 (Raise3D CF25, not annealed) to 168 (Bambu). Across: 30 (Raise3D, one wall) to 58 (Raise3D CF25; Bambu 57)
ALONG, ACROSS = (110., 168.), (30., 58.)
# what is left of it, lowest to highest. See the page: sheets and one paper for the first two; both together is GUESSED
LEFT = {"dry, 23 degrees": ((1., 1.), (1., 1.)), "a month in damp air, 23 degrees": ((.6, .9), (.8, 1.)), "dry, 50 degrees": ((.7, .9), (.7, .9)), "damp and 50 degrees": ((.4, .75), (.5, .8))}
# place: (along or across, lowest and highest stress at 40 N, both drills hold; None: the drawing does not load it that way)
PLACES = {"Drill's socket": {"across": (8., 10.), "along": (29., 34.)}, "Bar in the tail, where the rope is tied": {"across": (g("line tie post, \u00d85.8")["sigma_peak_MPa"] * R, g("line tie post, the range")["sigma_pinned_MPa"] * R), "along": None},
          "Arm's stop": {"across": None, "along": (g("arm horn root")["sigma_MPa"] * R,) * 2}, "Holes of the arm's axle": {"across": None, "along": (g("cap bore")["p_MPa"] * R,) * 2}}


def strength(way, state): lo, hi = (ALONG, ACROSS)[way == "across"]; a, b = LEFT[state][way == "across"]; return lo * a, hi * b
def factor(place, way, state): q = PLACES[place][way]; s = strength(way, state); return s[0] / q[1], s[1] / q[0]
def rope(state, want=2., most=10.): return 40 * strength("across", state)[0] / want / most           # the rope pull at which the socket still has `want` times, everything at its worst


if __name__ == "__main__":
    f = lambda x: f"{x:.1f}" if x < 10 else f"{x:.0f}"
    print("| At 40 N of rope, both drills hold | Presses or pulls, MPa | " + " | ".join(s[0].upper() + s[1:] for s in LEFT) + " |\n|" + "---|" * (len(LEFT) + 2))
    for p, ways in PLACES.items():
        for w, q in ways.items():
            if q: print(f"| {p}, {w} the layers | {f(q[0])}" + (f" to {f(q[1])}" if q[0] != q[1] else "") + " | " + " | ".join("{} to {}".format(*map(f, factor(p, w, s))) for s in LEFT) + " |")
    print("\nstrength, MPa"); [print(f"  {s:34s} along {strength('along', s)[0]:.0f} to {strength('along', s)[1]:.0f}, across {strength('across', s)[0]:.0f} to {strength('across', s)[1]:.0f}") for s in LEFT]
    print("\nrope pull with 2 times left in the socket, everything at its worst: " + ", ".join(f"{s} {rope(s):.0f} N" for s in LEFT))
    print("the same with the Bambu sheet's 57 across: " + ", ".join(f"{s} {rope(s) * 57 / 30:.0f} N" for s in LEFT))
    print("badly dried roll, 12 MPa (GUESSED), at 40 N: socket {:.1f} to {:.1f}, bar {:.1f} to {:.1f} times".format(12 / 10, 12 / 8, *(12 / x for x in PLACES["Bar in the tail, where the rope is tied"]["across"][::-1])))
    print("one drill alone, 11 to 14 MPa at 40 N: " + ", ".join("{} {:.1f} to {:.1f}".format(s, strength("across", s)[0] / 14, strength("across", s)[1] / 11) for s in LEFT))
    print("at 20 N of rope, socket: " + ", ".join("{} {:.1f} to {:.1f}".format(s, *(2 * x for x in factor("Drill's socket", "across", s))) for s in LEFT))
