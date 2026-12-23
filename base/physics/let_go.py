"""The hand lets go of the crank while springs are drawn: what would soften the hit on the brake (paper study, spec/LET_GO.md). Calculated, nothing measured.

    GRAPPSTAR_BUILD=D51 ../kedge/.venv/bin/python -m physics.let_go

Same model as physics/backstop.blow: the springs push sled, big gear, dart and crank back through the play; sled and gear (0.236 kg at the teeth) hit the brake."""
import math
import os
import sys

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [BASE, os.path.join(BASE, "cad", "parts")]

HITS, ALONG, FRICTION = 0.236, 0.733, 10.0        # kg at the teeth; N


def peak(F, mm, drag=0.0, k=190.0):
    """N at the teeth. drag: N at the teeth that a brake on the crank would take."""
    e = max(F - FRICTION - drag, 0.0) * mm * HITS / (HITS + ALONG)
    return F + math.sqrt(F * F + 2 * k * e)


def main():
    import launch_d54 as D
    from physics import backstop as B
    from tools.params import load_params
    P = load_params()
    rb = D.L(P)["rb"]
    q = D.slot_fits(P)
    out, pocket, inn = q[0][3], math.degrees(0.4 / 25.0), q[2][3]
    mm = lambda deg: math.radians(deg) * rb
    sleeve = lambda x: x / 0.567
    print(f"play: nose in the slot {out:.2f}, key in the pocket {pocket:.2f}, rib in the bore {inn:.2f} degrees of the big gear = {mm(out + pocket + inn):.1f} mm of the sled = {sleeve(mm(out + pocket + inn)):.1f} degrees of the crank")
    cases = [("as built", out + pocket + inn, 0.0), ("rib without play (tape on its free side)", out + pocket, 0.0), ("rib, nose and pocket without play", 0.0, 0.0), ("friction brake 1 N m on the crank", out + pocket + inn, 1000.0 / 32.5),
             ("ratchet with 24 teeth on the crank", min(out + pocket + inn, 15.0 * 0.567 / rb * 180 / math.pi), 0.0)]
    for n in (1, 2, 3):
        F = 34.0 * n
        for nm, deg, drag in cases:
            pk = peak(F, mm(deg), drag)
            lo, hi = peak(F, mm(deg), drag, 100.0), peak(F, mm(deg), drag, 400.0)
            rib = [min(r["sf"] for r in B.rows(P, torque_nmm=pk * rb, err=e) if r["what"].startswith("rib of the axle against")) for e in (0.0, None)]
            print(f"  {n} springs, {nm:44s} {mm(deg):4.1f} mm  {pk:4.0f} N ({pk / F:.1f} times; {lo / F:.1f} to {hi / F:.1f} for a softer or stiffer machine)  rib x{rib[0]} as drawn, x{rib[1]} printed 0.2 thin")


if __name__ == "__main__":
    main()
