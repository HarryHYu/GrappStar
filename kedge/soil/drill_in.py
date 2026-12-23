"""6. Going in: torque needed against torque there is, how deep each soil lets the drills go, what the dart then holds, and whether the point bites."""
import math, numpy as np
from ranges import *
OD, L0, PIV = .016, .0607, 32.0
STALL = (.13, .182)                      # N m a motor: calc37 (bench current, 8 V) and dart_model (7.4 V); the firmware stops at 67 % of the stall current
def torque(L, th, c, ph, g, rem=1.0, alpha=.8):
    """skin of the soil plug between the thread tips, tau = alpha c + g z tan(phi), over the embedded length L; the last 14 mm (point) count 40 %"""
    zm = L * math.sin(R(th)) / 2; tau = rem * alpha * c + g * zm * math.tan(R(ph)); Le = max(0, L - .014) + .4 * min(L, .014)
    return tau * math.pi * OD ** 2 * Le / 2
def angle_for(L): return math.degrees(math.asin(min(1, PIV / (102.63 - L * 1e3))))
def reach(c, ph, g, lim, rem):
    for L in np.arange(L0, .004, -.0005):
        if torque(L, angle_for(L), c, ph, g, rem) <= lim: return L
    return 0
if __name__ == "__main__":
    print("torque per drill at full depth (N m) and depth reached before the 67 % guard and before stall; soil loosened by the screw keeps 50 to 100 % of its cohesion")
    for nm, c, ph, g in (("dry sand", 0, 32, 16), ("damp sand", 1.2, 34, 17), ("dug bed", 2, 28, 13), ("model loam", 5, 28, 18), ("settled loam", 8, 30, 17), ("firm lawn", 12, 32, 17), ("rooted / dry lawn", 18, 32, 17)):
        r = []
        for rem in (.5, 1.0):
            c_ = c * 1e3; T = torque(L0, 49.75, c_, ph, g * 1e3, rem); a = reach(c_, ph, g * 1e3, .67 * STALL[0], rem); b = reach(c_, ph, g * 1e3, STALL[1], rem)
            def holds(L):
                if L < .004: return 0
                th = angle_for(L); return force(S(c, ph, g, .55, d=ph / 3), dict(pitch=5, rope_up=6), dict(DART, theta=th))
            da, db = [L * 1e3 * math.sin(R(angle_for(L))) for L in (a, b)]
            r.append(f"T {T:.3f}; guard: {a*1e3:.0f} mm in, {da:.0f} deep, holds {holds(a):.0f} N; stall: {b*1e3:.0f} in, {db:.0f} deep, holds {holds(b):.0f} N")
        print(f"  {nm:18s} c {c:4.1f}:  soft {r[0]}\n{'':30s}hard {r[1]}")
    print("\npush the point needs until its thread has a grip (4 mm in, core about 2.1 wide, area 3.5 mm2; turning halves the push), against 0.2 N slack, 1.3 N at 2 N line pull, 1.8 N at 3 N")
    for nm, q in (("dug loose bed", (.1, .3)), ("moist lawn", (.5, 1.5)), ("dry hard dirt", (2, 5))): print(f"  {nm:14s} cone {q} MPa: {q[0]*3.5/2:.2f} to {q[1]*3.5:.1f} N")
    print("\nthread pull once it grips: 3 turns of thread, cylinder shear in c 2 / 5 kPa: %.1f / %.1f N" % tuple(.8 * c * math.pi * OD * .02 for c in (2e3, 5e3)))
    W = 2.5; print("\none drill jams, the other runs free: net twist up to %.2f to %.2f N m along the drill; roll part %.2f, yaw part %.2f; the dart's weight on the pods resists roll with %.3f N m"
        % (STALL[0] - .03, STALL[1] - .03, .13 * math.cos(R(49.75)), .13 * math.sin(R(49.75)), W * .023), "; force pair on the two drills %.1f N" % (.1 * math.cos(R(49.75)) / .046))
    print("sideways line pull that rolls the dart before the drills hold: %.1f N" % (W * 23 / 18))
