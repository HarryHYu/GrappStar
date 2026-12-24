"""What breaks first, dart round 11? CALCULATED from the team's own stresses (kedge/phys39/calc37.json, kedge/round11/checks/ring_wall.txt), limits across the layers: black 20, PLA 15 MPa; in the layers 80 / 40.
G = GUESSED. Nothing measured.  python loads.py > out/loads.txt"""
import math
print("ROPE PULL AT WHICH EACH PLACE REACHES ITS LIMIT, N on the rope, both drills holding / one drill holding alone")
ring11, ring9 = 23.4/75, 14.9/40                                    # MPa per N of rope, wall 0.75 (round 11) and 0.61 (the printed plastic dart)
horn, post = 28.8/75, 12.1/75
for nm, a, lim, one in (("drill's sleeve over the wire groove, black, new (0.75)", ring11, 20, 2), ("the same, new drill printed in PLA", ring11, 15, 2), ("the same, OLD drill in PLA (0.61)", ring9, 15, 2),
                        ("arm's stop horn, black", horn, 80, 2), ("arm's stop horn, PLA", horn, 40, 2), ("rope post, black, ends free to turn", post, 20, 1), ("rope post, PLA", post, 15, 1)):
    print(f"   {nm:58s} {lim/a:5.0f}  /  {lim/a/one:5.0f}")
print("   (sleeve: the dart team's own sum is lower and counts: 40 to 57 / 20 to 29 N, kedge/round11/checks/SLEEVE_OWN.md)")
print("   the program stops the winch at 40 N, never over 50; without it: pull_chain.py. The sheets allow 40 N on PLA, 80 N on black\n")
print("WHAT 4 kg ON THE PLASTIC DART SAY ABOUT 8 kg ON THE BLACK ONE")
print(f"   rope post: 40 N use {post*40/15*100:.0f} % of the PLA's limit, 80 N use {post*80/20*100:.0f} % of the black one's. To say the same the plastic post would have to hold {post*80/20*15/post:.0f} N")
print(f"   sleeve: old PLA at 40 N {ring9*40/15*100:.0f} %, black at 80 N {ring11*80/20*100:.0f} %")
print("   pull ALONG the drill (second evening, number 11), 2 kg: ring behind the groove %.2f MPa across the layers. The real load is SIDEWAYS: %.1f MPa at 4 kg of rope\n" % (2.93*20/100, ring9*40))
print("THE ROPE STOPS THE DART IN FLIGHT (a knot, a loop on the drum, the end of the rope)")
m = .253; EA = 25000                                                 # thin braided Dyneema 1 mm: about 900 N at 3.6 % (G)
for v in (4.24, 6.83, 8.16):
    print(f"   {v:.1f} m/s: " + ", ".join(f"after {L} m of rope {v*math.sqrt(EA*m/L):.0f} N" for L in (2, 5, 8)) + f"   (post: limit black {20/post:.0f} N, PLA {15/post:.0f} N)")
print(f"   the soft drum finger brakes with a few newtons: no problem. Rope needed to stop 8.2 m/s gently, at 40 N: {m*8.16**2/2/40*1000:.0f} mm of give\n")
print("LEG: links of the chain, black, the held peak (0.31 N m a side is asked): six sided piece on the steel shaft 0.38 N m with friction, 0.18 without; leg's ring factor 1.61 with 70 % on one side")
print("   in PLA half of it: the piece gives at about 0.19 with friction, 0.09 without. A rounded piece in plastic says nothing about the black one")
print("   one six sided piece forgotten: the other carries all, twice the load: it turns on its shaft at once in black too")
