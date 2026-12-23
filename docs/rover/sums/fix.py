"""What the fixing points between the launcher's deck and the rover carry. The deck is a stiff plate that can only press on the rover
(springs that push, never pull); screws, ties or lashings pull. Launcher frame, mm, N."""
import json, math, numpy as np
from model import *
import pull as PU
hol = json.load(open(H + "/holes.json"))
B = [(x, y) for n in ("frame_deck_1", "frame_deck_2") for x, y, d in hol[n]["holes"] if 6.0 < d < 6.2]
mb, cb, _ = total(rows())
gx, gy = np.meshgrid(np.linspace(FP[0] + 3, FP[1] - 3, 13), np.linspace(FP[2] + 3, FP[3] - 3, 15)); GP = np.c_[gx.ravel(), gy.ravel()]
def solve(F, P, bolts, kb=600.0, kc=400.0, weight=True):
    """F at P (world) -> pull on every fixing point, and the push on the rover"""
    F = np.array(F, float); P = np.array(P, float); r0 = np.array([cb[0], cb[1], DECK_BOT])
    f = F[2] - (mb * 9.81 if weight else 0); M = np.cross(P - r0, F)        # weight acts at r0: no moment
    b = np.array(bolts) - r0[:2]; g = GP - r0[:2]; on_b, on_g = np.ones(len(b), bool), np.ones(len(g), bool)
    def row(q): return np.c_[np.ones(len(q)), q[:, 1], -q[:, 0]]             # lift = z + rx*y - ry*x
    for it in range(200):
        A = kb * row(b[on_b]).T @ row(b[on_b]) + kc * row(g[on_g]).T @ row(g[on_g]) + 1e-6 * np.eye(3)
        q = np.linalg.solve(A, np.array([f, M[0], M[1]])); ub, ug = row(b) @ q, row(g) @ q
        nb, ng = ub > 0, ug < 0
        if (nb == on_b).all() and (ng == on_g).all(): break
        on_b, on_g = nb, ng
        if not on_g.any(): on_g[np.argmin(ug)] = True
        if not on_b.any(): on_b[np.argmax(ub)] = True
    sh = math.hypot(F[0], F[1]); tw = M[2]                                    # sideways push and twist, shared by all points
    c = b.mean(0); d = b - c; Js = (d ** 2).sum(); t = tw - ((c[0]) * F[1] - (c[1]) * F[0]) ; s = np.c_[-d[:, 1], d[:, 0]] * t / Js + F[:2] / len(b)
    return np.maximum(0, kb * ub), np.hypot(s[:, 0], s[:, 1]), float(np.maximum(0, -kc * ug).sum())
s0 = PU.setup()
E_ = np.array([math.cos(PU.th), 0, math.sin(PU.th)])
CASES = {"nothing pulls, standing": (np.zeros(3), ROPE0 := PU.ROPE)}
for T in (40, 50):
    for az in (0, 20, 45, 90, -45, -90): CASES[f"rope {T} N, {abs(az)} deg {'left' if az>0 else 'right' if az<0 else ''}"] = (T * PU.rope_dir(s0, 3., az), PU.ROPE)
CASES["the small gear's fuse breaks, 139 N"] = (139 * PU.rope_dir(s0, 3., 0), PU.ROPE)
CASES["shot pushes back, 3 springs, 120 N"] = (-120.3 * E_, np.array([75., 140, 144]))
CASES["sled hits the soft rings, 3 springs, 560 N"] = (560 * E_, np.array([74., 139, 126]))
CASES["2 springs, 467 N"] = (467 * E_, np.array([74., 139, 126]))
CASES["1 spring, 295 N"] = (295 * E_, np.array([74., 139, 126]))
CASES["picked up by the rail with the rover hanging, 10 kg"] = (np.array([0, 0, 100. + mb * 9.81]), np.array([30, 140, 150.]))
corner = [B[i] for i in range(len(B)) if (B[i][0] in (-175.5, 43.5)) and (B[i][1] in (-73.0, 186.0, 159.0))]
FOUR = [(-27., 121.), (-27., 159.), (-65., 121.), (-65., 159.)]
SEVEN = [b for b in B if b not in ((-100.0, 67.0), (-65.0, 121.0), (-65.0, 159.0), (-175.5, 186.0))]      # reachable with the electronics box on (reach.py)
SETS = {"all 11": B, "7 reachable": SEVEN, "4 corners": corner, "4 round the bridges": FOUR, "6: corners and front": sorted(set(corner + [(43.5, 74.0), (-27., 121.)]))}
if __name__ == "__main__":
    print("holes", B, "\ncorners", corner); out = {}
    for nm, bs in SETS.items():
        print("\n" + nm)
        for k, (F, P) in CASES.items():
            t, s, press = solve(F, P, bs); i = int(np.argmax(t)); out[f"{nm}|{k}"] = (round(float(t.max())), round(float(s.max())), round(float(t.sum())))
            print(f"  {k:52s} hardest pull {t.max():5.0f} N at {bs[i]}   all together {t.sum():5.0f}   sideways each up to {s.max():4.0f} N")
    json.dump(out, open(H + "/fix.json", "w"), indent=1)
