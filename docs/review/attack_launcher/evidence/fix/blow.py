"""The hand lets go of the crank with three springs drawn: how hard does the brake hit? Own model, step by step in time.
Sled, springs' share and gears are one body until the brake grips; the dart only lies against the yoke (it can fly on, it cannot pull);
the crank with sleeve is dragged back through the first one-way bearing and runs on by itself when the gears stop.
    python3 blow.py [fix.pkl]     (shapes of helper/launcher-fix for the turning masses; printed numbers are used when it is missing)"""
import sys, os, math, pickle
import numpy as np
RB, RATIO = 0.050, 40 / 26
def inertias(fn):
    import trimesh
    r = pickle.load(open(fn, "rb")); out = {}
    for k in ("big", "drive", "sleeve", "ext", "crank"):
        t = trimesh.Trimesh(*r[k]); t.density = 1.24e-6; c = t.center_mass; out[k] = (t.moment_inertia[2, 2] + t.mass * (c[0]**2 + c[1]**2)) * 1e-6
    return out
J = inertias(sys.argv[1]) if len(sys.argv) > 1 else dict(big=1.43e-4, drive=1.1e-5, sleeve=7.7e-6, ext=2.5e-6, crank=3.9e-4)
RING = 0.075 * (0.0215 ** 2)                                              # steel outer ring, 75 g GUESSED, r 21.5
m_gear = (J["big"] + RING + (J["drive"] + RING) * RATIO ** 2) / RB ** 2
m_crank = (J["sleeve"] + J["ext"] + J["crank"] + 0.035 * 0.0125 ** 2) * RATIO ** 2 / RB ** 2
def run(n=3, s=3.9e-3, k=190e3, zeta=.08, mu=10., crank=True, dart=True, handv=None):
    """returns the highest force of the brake at the teeth / the springs' pull"""
    F = n * 34.2; ms = 0.152 + 0.03 + m_gear; md = 0.252 if dart else 0; mc = m_crank if crank else 0
    c = 2 * zeta * math.sqrt(k * ms); x = v = 0.0; pk = 0; dt = 1e-6; tog = True; vd = xd = 0.0; ctog = True
    for i in range(80000):
        N = k * (x - s) + c * v if x > s else 0.0; N = max(N, 0.0); pk = max(pk, N)
        m = ms + (md if tog else 0) + (mc if ctog else 0)
        a = (F - N - math.copysign(mu, v or 1.0)) / m
        if tog and a < -3: tog = False                                      # the dart (friction and its own weight on the slope) goes on by itself
        if ctog and a < 0: ctog = False
        v += a * dt; x += v * dt
        if x > s and v <= 0 and N < pk * .6: break
    return pk / F
def play(err_nose, slot):
    """play at the teeth, mm: nose in the slot, key in its pocket, rib in the bore, 1 deg for the sprags to grip (GUESS)"""
    nose = {3: 2.55, 6: 5.55, "3 in 6": 2.55}[slot] - 2 * err_nose; w = 6 if slot == "3 in 6" else slot
    return math.radians(math.degrees((w - nose) / 22.8 + (0.4 + 4 * err_nose) / 25 + (6 - 5.55 + 2 * err_nose) / 10.5) + 1) * 50
if __name__ == "__main__":
    print("turning masses seen at the teeth: gears %.0f g, crank with sleeve %.0f g" % (m_gear * 1e3, m_crank * 1e3))
    for nm, e in (("as drawn", 0), ("printed 0.1 too thin", .1), ("0.2 too thin", .2)): print(f"play {nm}: 3 mm slot {play(e,3):.1f}, 6 mm slot {play(e,6):.1f}, WRONG nose in a 6 mm slot {play(e,'3 in 6'):.1f} mm of sled")
    print("\nhit in times the springs' pull (103 N), hand lets go; stiffness at the teeth 100 / 190 / 400 N/mm")
    row = lambda t, **q: print(f"  {t:58s}", "  ".join(f"{run(k=k, **q):4.1f}" for k in (100e3, 190e3, 400e3)))
    row("likely: as drawn, crank on, dart in", s=play(0, 3) / 1e3)
    row("printed 0.2 too thin, crank on, dart in", s=play(.2, 3) / 1e3)
    row("printed 0.2 too thin, crank came off, no dart", s=play(.2, 3) / 1e3, crank=False, dart=False)
    row("wrong nose in a 6 mm slot, crank on, dart in", s=play(0, "3 in 6") / 1e3)
    row("wrong nose, 0.2 too thin, crank came off, no dart", s=play(.2, "3 in 6") / 1e3, crank=False, dart=False)
    row("one spring, as drawn (times ITS pull, 34 N)", s=play(0, 3) / 1e3, n=1)
    print("\nbrake force in N, crank on, dart in, stiffness 190:", {n: round(run(n=n, s=play(0, 3) / 1e3) * n * 34.2) for n in (1, 2, 3)}, "as drawn;", {n: round(run(n=n, s=play(.2, 3) / 1e3) * n * 34.2) for n in (1, 2, 3)}, "0.2 too thin")
