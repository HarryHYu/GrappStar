"""Can a 3 or 5 kg rover set a stake by itself? Makes by_itself.txt.  python docs/report/stake/by_itself.py   (numpy, 10 s). CALCULATED, nothing measured by us.
Hardness of the ground: ranges of docs/next_version/soil_hardness/HARDNESS.md (from measurements of others). Only the point is counted, no rubbing at the sides: too kind.
Hold: kedge/soil/stick.py at the depth reached. Sand grows harder with depth, soil is half as hard at the surface and full from 5 cm on (that page's guess)."""
import math, os, sys; sys.dont_write_bytecode = True
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H + "/../../../kedge/soil"); import stick as K
G = 9.81; out = []; say = lambda *a: (print(*a), out.append(" ".join(map(str, a))))
SOIL = {"dry sand": ("sand_dry", .05, 2.0), "damp sand": ("sand_damp", .12, 1.6), "dug bed": ("bed_dug", .2, 1.0), "settled soil": ("loam_settled", .6, 2.2)}      # MPa
Z = np.arange(0, .2001, .002); mid = lambda a, b: math.sqrt(a * b)
def hard(n, q): return q * 1e6 * (np.minimum(Z / .1, 3) if "sand" in n else np.interp(Z, (0, .05), (.5, 1)))
def need(n, q, w): return hard(n, q) * math.pi * w * w / 4                                    # N at each depth
def reach(n, q, w, push): f = need(n, q, w); i = np.argmax(f > push) if (f > push).any() else len(Z) - 1; return float(Z[i])
def hold(n, w, L): return K.spread(SOIL[n][0], max(L, .005), w, 60)["best"] / G
def blows(n, q, w, push, E): return float(np.clip(need(n, q, w) - push, 0, None).sum() * .002 / E)
say("PRESSED IN by the rover: push 0.3 and 0.5 of its weight. Depth in cm for middle hardness (soft end, hard end), and what the stick holds there in kg (middle)")
for w in (.004, .006, .010, .020):
    for n, (k, a, b) in SOIL.items():
        l = f"  {w * 1e3:.0f} mm, {n}: "
        for m, s in ((3, .3), (3, .5), (5, .3), (5, .5)): p = m * s * G; d = reach(n, mid(a, b), w, p); l += f"| {m} kg x {s}: {d * 100:.0f} ({reach(n, a, w, p) * 100:.0f}, {reach(n, b, w, p) * 100:.0f}) cm, {hold(n, w, d):.1f} kg "
        say(l)
say("\nPUSH for all 20 cm, kg, middle (soft to hard)"); [say(f"  {w * 1e3:.0f} mm: " + "; ".join(f"{n} {need(n, mid(a, b), w).max() / G:.1f} ({need(n, a, w).max() / G:.1f} to {need(n, b, w).max() / G:.1f})" for n, (k, a, b) in SOIL.items())) for w in (.004, .006, .010, .020)]
E = .2 * G * .2 * .5; say(f"\nHAMMER: 200 g falling 20 cm, half of the blow arrives: {E:.2f} J a blow, rover presses with 1 kg. Blows for 20 cm, middle (soft to hard)")
[say(f"  {w * 1e3:.0f} mm: " + "; ".join(f"{n} {blows(n, mid(a, b), w, G, E):.0f} ({blows(n, a, w, G, E):.0f} to {blows(n, b, w, G, E):.0f}), then holds {hold(n, w, .2):.1f} kg" for n, (k, a, b) in SOIL.items())) for w in (.006, .010, .020)]
open(H + "/by_itself.txt", "w").write("\n".join(out) + "\n")
