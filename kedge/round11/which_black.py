#!/usr/bin/env python3
"""Which parts of the dart must be black?  python3 kedge/round11/which_black.py  -> prints the numbers of WHICH_BLACK_DART.md. All calculated.
Loads: phys39/calc37.json (75 N of rope, scaled), socket/SOCKET.md, checks/layers.txt, landing/rank.txt. Plain plastic as the launcher team takes it: 35 MPa along the layers, 15 across, 7.5 shear between them."""
import json, math, os
H = os.path.dirname(os.path.abspath(__file__)); S = json.load(open(H + "/../phys39/calc37.json"))["stresses_75N_and_landing"]
g = lambda n: next(v for k, v in S.items() if k.startswith(n)); AL, AC, SH = 35., 15., 7.5; R4, R8 = 4 * 9.81 / 75, 8 * 9.81 / 75
say = lambda n, load, may: print(f"{n:66s} {load:6.1f} MPa of {may:4.1f}: {may / load:5.2f} times" + ("" if may / load >= 1.5 else "   UNDER 1.5"))
post = g("line tie post, the range")["sigma_pinned_MPa"]; say("body, rope's post, 4 kg", post * R4, AC); say("body, rope's post, 8 kg by hand", post * R8, AC)
for t, m in (("nose on a dug bed, 5 m/s", 5.1), ("nose on a lawn, 5 m/s", 11.1), ("flank on a dug bed, 5 m/s", 29.)): say("body, landing: " + t + " (worst corner)", m, AC)
horn = g("arm horn root")["sigma_MPa"]; say("arm, horn, 4 kg, both drills", horn * R4, AL); say("arm, horn, 4 kg, one drill alone", 2 * horn * R4, AL)
for t, m in (("both drills, best", 8.), ("both drills, worst", 10.), ("one alone, best", 11.), ("one alone, worst", 14.)): say("drill, sleeve, 4 kg, " + t, m, AC)
c = g("leg drive chain")["links"]; ring = c["4 cheek ring (voxel FE, 99.5th percentile, leg crown down)"]["across_layers_tension_MPa"]; say("leg, ring, dart rocks back on it, 70 % on one side", 30 / 1.61, AC); say("leg, ring, motor alone", 30 / 6.55, AC)
b = next(v for k, v in c.items() if k.startswith("1 coupler socket")); print(f"six-sided piece, dart rocks back: black {b['SF_equal']} times without rubbing, {b['SF_equal_with_friction']} with; plain (35 for 80): {b['SF_equal'] * AL / 80:.2f} and {b['SF_equal_with_friction'] * AL / 80:.2f}")
say("round shaft, twist at a hard landing", g("coupler torsion at landing")["tau_MPa"], SH); say("round shaft, bending, 4 kg", g("coupler bending")["sigma_MPa"] * R4, AL)
say("hinge cap, bore pressed, 4 kg", g("cap bore bearing")["p_MPa"] * R4, AL); say("hinge cap, flank on a lawn, 770 N on 183 mm2, pressed only", 770 / 183, AL)
print(f"motor holder: 8 times in plain at 150 g (HOLDER_TURNED.md), at 360 g (hardest nose landing) {8 * 150 / 360:.1f}")
def tray(n, N, L, W, gg): s = N * gg / 150 * W / 8 / (L * 1.2 ** 2 / 6 / 2); say(f"{n}, bent across at {gg} g, half of it cut away by windows", s, AL)
tray("lower tray", g("deck 1")["load_N"], 101, 21.9, 360); tray("upper tray", g("deck 2")["load_N"], 99, 21.7, 360)
F = (g("deck 1")["load_N"] + g("deck 2")["load_N"]) * 256 / 150; say(f"tail cover, tail on a lawn (256 g): both trays push {F:.0f} N, 30 mm between the screws", F * 30 / 4 / (30 * 4 ** 2 / 6), AL)
