"""Sum 4: landing energy, bounce, torque of the leg. The dart is a stiff outline in the swing plane of the leg (x, z);
the leg turns slowly, the dart always settles into the lowest place it can reach. Torque = d(height energy)/d(angle)."""
import math
import a_spring_shot_flight as A
G, M = 9.81, 0.255
CG = (82.3, 1.4)
HINGE, PAD = (33.0, 14.5), 122.8                         # pad end x 153.6-158 with the leg folded -> 121 to 125 from the hinge
HULL = [(0, -5), (0, 5), (3, 12), (3, -14), (12, 19), (12, -19), (20, 21), (20, -21), (156, -21), (160, -15), (160, 19.5), (157, 22), (20, 22)]
A_FOLD = math.degrees(math.atan2(4.5, PAD))              # pad lies about 4.5 mm above the hinge


def height(theta, phi):
    """height of the balance point when the dart is turned by phi and rests on its lowest point (mm), who touches"""
    a = math.radians(A_FOLD + theta)                      # 0 = to the tail, 90 = straight up from the back
    pad = (HINGE[0] + PAD * math.cos(a), HINGE[1] + PAD * math.sin(a))
    c, s = math.cos(phi), math.sin(phi)
    lo = min(p[0] * s + p[1] * c for p in HULL + [pad])
    return CG[0] * s + CG[1] * c - lo


sm = []


def run():
    """start on the back (phi 180), follow the local minimum of height while theta grows to 178"""
    phi, hold, peak = math.pi, None, (0, 0)
    st = math.radians(0.05)
    for i in range(0, 1781):
        th = i / 10
        h = height(th, phi)
        while True:
            a, b = height(th, phi - st), height(th, phi + st)
            if a < h - 1e-12 and a <= b:
                phi, h = phi - st, a
            elif b < h - 1e-12:
                phi, h = phi + st, b
            else:
                break
        if hold is not None and h > hold:
            t = M * G * (h - hold) / 1000 / math.radians(0.1)
            sm.append(t)
            avg = sum(sm[-10:]) / len(sm[-10:])
            if avg > peak[0]:
                peak = (avg, th)
        hold = h
        if i % 200 == 0:
            print("   leg %3.0f deg, dart turned %4.0f deg, balance point %.0f mm up" % (th, math.degrees(phi), h))
    return peak


if __name__ == "__main__":
    for n, v in ((1, 4.6), (2, 6.4), (3, 7.3)):
        vz = math.sqrt((v * v) - (A.shot(n)["v"] * math.cos(A.RAIL) * .9) ** 2)
        print(n, "springs: %.1f J at the ground, falling at %.1f m/s, bounce for rebound 0.1 / 0.3 / 0.5: %.0f / %.0f / %.0f mm" % (
            .5 * M * v * v, vz, *[1000 * (e * vz) ** 2 / 2 / G for e in (.1, .3, .5)]))
    p = run()
    print("on its back: slow torque peak %.3f N m at leg %.0f deg" % p)
    arm = PAD / 1000
    print("first push by hand: weight %.2f N x share on the pad x arm = %.3f N m" % (M * G, M * G * .0823 / .1558 * .1228))
    # rolling round the long axis: round belly r 21, side pod corner (32.4, 1.65), balance point 1.36 above the axis
    lo, hi = 0.0, 1.2
    for _ in range(60):
        m = (lo + hi) / 2
        lo, hi = (m, hi) if 32.4 * math.sin(m) - 1.65 * math.cos(m) < 21 else (lo, m)
    print("belly side: comes to rest leaning %.0f deg on a pod; rolls back with %.4f N m" % (math.degrees(lo), M * G * .00136 * math.sin(lo)))
    print("on its side: the pod's side face is z 1.65 to 18, balance point z 1.36: outside the face, it falls to the belly side by itself")
    print("with 30 %% more for rubbing pad and grass (guess): %.2f N m" % (p[0] * 1.3))
    # worm motor of the leg: 27 rpm at 12 V; 0.025 A free, 0.18 A held at 8 V
    for V in (7.4, 8.4):
        R = 8 / .18
        w = 27 * V / 12 * 2 * math.pi / 60
        ke = (V - .025 * R) / w
        print("motor at %.1f V: ideal %.2f N m, with 30 to 45 %% through the worm %.2f to %.2f N m" % (V, (V / R - .025) * ke, .30 * (V / R - .025) * ke, .45 * (V / R - .025) * ke))
