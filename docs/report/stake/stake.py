"""A stake set by hand before the drive, pulled level at the ground: what does it hold, is it enough for a stuck 5 kg cart? Makes stake.txt.  python docs/report/stake/stake.py   (numpy, under a minute)
CALCULATED with the project's own stick formula (kedge/soil/stick.py, Brinch Hansen 1961, its soils and its ranges) and compared with pulls of others. Nothing measured by us."""
import csv, os, sys; sys.dont_write_bytecode = True
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H + "/../../../kedge/soil"); import stick as K
G = 9.81; rng = np.random.default_rng(1); N = 20000; out = []; say = lambda *a: (print(*a), out.append(" ".join(map(str, a)))); tri = lambda lo, mid, hi: rng.triangular(lo, mid, hi, N)
SOIL = dict(sand_dry="dry sand", sand_damp="damp sand", bed_dug="dug bed", loam_settled="settled soil", lawn_hard="firm lawn")
PEG = {"thin steel peg 6 mm": .006, "wooden stick or wide sand peg 20 mm": .020, "broomstick 25 mm": .025}
TURN, DEAD, SCOOP = (0, 1.5, 4.0), (3.9, 6.1, 11.6), (0, 3.1, 5.6)      # kg for 5 kg: HOW_HARD and TWO_ROVERS. Scoop of 104 g laid down straight, dry sand


def bend(L, w, c, ph, g, e=0.):                       # largest bending moment in the stick when the soil gives way, N m
    F = K.stick(L, w, c, ph, g, "hansen", e); z, p = K._p(L, w, c, ph, g, "hansen", 80); P = np.r_[0, np.cumsum(p)]; i = int(np.searchsorted(P, (F + P[-1]) / 2)); i0 = int(np.searchsorted(P, F)); return F * (z[i0 - 1] + e) - float((p[:i0] * (z[i0 - 1] - z[:i0])).sum())


H20 = {}
say("HOLD on a luggage scale in kg, upright, 20 cm deep, cord at the ground: best (low to high)")
for n, w in PEG.items():
    for k in SOIL: s = K.spread(k, .2, w, 160); H20[n, k] = tuple(s[x] / G for x in ("low", "best", "high")); say(f"  {n}, {SOIL[k]}: " + "%.1f (%.1f to %.1f)" % (H20[n, k][1], H20[n, k][0], H20[n, k][2]))
say("\nDEPTH AND HEIGHT, dry sand, 20 mm, best"); b = lambda L, w, e=0.: K.spread("sand_dry", L, w, 160, e)["best"] / G
say("  depth 8 / 15 / 20 / 25 / 30 cm: " + " / ".join("%.1f" % b(L, .02) for L in (.08, .15, .2, .25, .3))); say("  20 cm deep, cord 0 / 5 / 10 cm above the ground: " + " / ".join("%.1f" % b(.2, .02, e) for e in (0, .05, .1)))
say("\nENOUGH for a stuck 5 kg cart in how many of 100 draws (triangles, need and hold drawn on their own), wheels turning / dead; and holds more than 1.5 / 3.0 (careful) / 5.0 kg")
for n in PEG:
    for k in ("sand_dry", "sand_damp"): h = tri(*H20[n, k]); say(f"  {n}, {SOIL[k]}: {100 * np.mean(h >= tri(*TURN)):.0f} / {100 * np.mean(h >= tri(*DEAD)):.0f}; " + " / ".join(f"{100 * np.mean(h > x):.0f}" for x in (1.5, 3, 5)))
s = tri(*SCOOP); say(f"  scoop 104 g laid by hand, dry sand: {100 * np.mean(s >= tri(*TURN)):.0f} / {100 * np.mean(s >= tri(*DEAD)):.0f}; " + " / ".join(f"{100 * np.mean(s > x):.0f}" for x in (1.5, 3, 5)))
for n in PEG: say(f"  {n} holds more than the scoop, dry sand: {100 * np.mean(tri(*H20[n, 'sand_dry']) > tri(*SCOOP)):.0f} of 100")
say("\nCORRECTED for dry sand: pulls of others at this depth are 0.7 of our best in the middle (see CHECK), so best x 0.7, low x 0.7, high as it is")
for n in PEG:
    l, m, h = H20[n, "sand_dry"]; t = (.7 * l, .7 * m, h); v = tri(*t); say(f"  {n}: {t[1]:.1f} ({t[0]:.1f} to {t[2]:.1f}); enough {100 * np.mean(v >= tri(*TURN)):.0f} / {100 * np.mean(v >= tri(*DEAD)):.0f}; more than 1.5 / 3 / 5 kg: " + " / ".join(f"{100 * np.mean(v > x):.0f}" for x in (1.5, 3, 5)) + f"; more than the scoop {100 * np.mean(v > tri(*SCOOP)):.0f}")
say("  20 mm, 25 / 30 cm deep: " + " / ".join("%.1f" % (.7 * b(L, .02)) for L in (.25, .3)))
say("\nBENDING when the soil gives way, middle soil: stress in MPa (mild steel bends at about 250 to 400, dry wood breaks at about 50)")
for n, w in PEG.items():
    for k in ("sand_dry", "sand_damp", "loam_settled"): (c, p, g) = [np.mean([x[i] for x in K.soils(k, 200)]) for i in range(3)]; say(f"  {n}, {SOIL[k]}: {bend(.2, w, c, p, g) / (np.pi * w ** 3 / 32) / 1e6:.0f}")
say("\nCHECK on pulls of others in dry sand, 14 to 25 cm deep: measured kg, our formula best (low to high)"); r = []
for x in csv.DictReader(open(H + "/../is_it_normal/pulls_of_others.csv")):
    v = list(x.values())
    if v[0].startswith(("Christensen", "Jugder")) and float(v[8]) <= 250:
        m = [float(q) for q in v[14:15]][0]; L, w = float(v[8]) / 1e3, float(v[7]) / 1e3; s = K.spread("sand_dry", L, w, 80, .05 if v[0].startswith("Chr") else 0.); r.append(m / s["best"]); say(f"  {v[0].split()[0]} {v[1]}, {w * 1e3:.0f} mm, {L * 1e3:.0f} deep, {v[10][:60]}: {m / G:.1f}, {s['best'] / G:.1f} ({s['low'] / G:.1f} to {s['high'] / G:.1f})" + ("" if s["low"] <= m <= s["high"] else "  OUTSIDE"))
say(f"  measured / best: {min(r):.1f} to {max(r):.1f}, middle {np.median(r):.1f}, {len(r)} lines")
open(H + "/stake.txt", "w").write("\n".join(out) + "\n")
