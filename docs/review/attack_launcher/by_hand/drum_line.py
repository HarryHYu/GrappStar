"""The line on the printed drum under pull: pressure, core, rims, turns that must stay on, does an outer turn bite between two inner ones? By hand, units N and mm (N/mm2 = MPa). Sizes: base/cad/parts/winch.py. Nothing was printed.
   cd GrappStar; python3 docs/review/attack_launcher/by_hand/drum_line.py > docs/review/attack_launcher/by_hand/out_drum.txt"""
from math import pi, exp, log, radians, cos, sin
RI, RO, W, RF, TF, PACK = 13.25, 20.0, 10.0, 31.5, 2.5, 1.15          # bore, core, groove, rim, flat rim's thickness; area a mm of 1 mm line needs, mm2
E, NU = {"PLA": 2700., "PPA-CF": 6000.}, .35
def layers(L, d):
    """[(radius, turns)] of the full layers from the core outwards for L mm of line; area grows with d squared"""
    o, r = [], RO; h = PACK * d          # one layer is that high when the turns lie d apart
    while L > 1: n = min(W / d, L / (2 * pi * (r + h / 2))); o.append((r + h / 2, n)); L -= n * 2 * pi * (r + h / 2); r += h
    return o, h
def core(o, d, T):
    """pressure on the core: every layer presses with T/(R d), carried inwards as force (p R stays). T(k) = pull in layer k. Inner layers go slack under outer ones: left out, so this is the high side"""
    return sum(T(k) / d * min(1, n * d / W) / RO for k, (r, n) in enumerate(o))
def show(name, L, d, T):
    o, h = layers(L, d); p = core(o, d, T); s = 2 * p * RO ** 2 / (RO ** 2 - RI ** 2)          # closed ring under outside pressure (Lame), hoop stress at the bore
    q = lambda x: sum(T(k) / d * min(1, n * d / W) / r for k, (r, n) in enumerate(o) if r - RO > x)          # pressure in the pack, x above the core
    M = {K: sum(K * q(x + .05) * (RO + x) / RO * x * .1 for x in [i * .1 for i in range(int((RF - RO) * 10))]) for K in (.3, 1.)}          # rim held at the core only: bending per mm at its root
    u = {m: s * RI / e for m, e in E.items()}
    print(f"{name}, line {d:g} mm: {len(o)} layers, to radius {(RO ** 2 + L * PACK * d * d / pi / W) ** .5:.1f} of {RF}; core {p:4.1f} MPa outside, hoop at the bore {s:4.1f} MPa; bore gets smaller by {u['PLA']:.2f} (PLA) or {u['PPA-CF']:.2f} mm (PPA-CF) of 0.25 there are, in PLA after hours about double (GUESSED); flat rim bends with {6 * M[.3] / TF ** 2:.0f} to {6 * M[1.] / TF ** 2:.0f} MPa at its root")
for d in (1.0, 1.25, 1.5):
    print(f"line {d:g} mm: {(29.5 ** 2 - RO ** 2) * pi * W / (PACK * d * d) / 1000:.1f} m fit, 2 mm of rim left over")
    show("one bare layer at 40 N", 1200, d, lambda k: 40)
    show("winch evening: 5 m, all lifted at 28 N", 5000, d, lambda k: 28)
    n4 = len(layers(6800, d)[0]); show("9 m: 6.8 m wound with 5 N, 2.2 m pulled in with 40 N on top", 9000, d, lambda k, n4=n4: 5 if k < n4 else 40)
    show("9 m, everything pulled in with 40 N", 9000, d, lambda k: 40)
print("\nturns that must stay on: pull left at the knot = pull x e^(-2 pi mu n)   (Euler)")
for mu, w in ((.05, "wet or waxed, GUESSED"), (.085, "Dyneema on aluminium, measured by others"), (.15, "GUESSED")):
    print(f"  mu {mu:.3f} ({w}): of 40 N at the knot after 1, 3, 5, 7, 10 turns " + ", ".join(f"{40 * exp(-2 * pi * mu * n):.1f}" for n in (1, 3, 5, 7, 10)) + f" N; under 5 N from {log(8) / (2 * pi * mu):.1f} turns on")
print(f"  one turn on the core {2 * pi * 20.5 / 10:.0f} cm, the first layer of 10 turns {2 * pi * 20.5 / 100:.1f} m")
print("\ndoes a turn under pull bite between two turns under it? (round cords, it lies in the valley: pushes each to the side with T/R x tan(30)/2 for each mm)")
for To, Ti in ((28, 5), (40, 5), (40, 2)):
    for mu in (.05, .085, .15):
        side, hold = To / 22 * .5 * (sin(radians(30)) / cos(radians(30))), mu * (Ti / 21 + To / 22 / 2) * 2          # the inner turn is pressed down by its own pull and by half the upper one, rubs above and below
        print(f"  {To} N over {Ti} N, mu {mu:.3f}: pushes {side:.2f} N/mm, rubbing holds {hold:.2f}: " + ("holds by itself" if hold > side else "bites, unless the turns beside it stand rim to rim without a gap"))
