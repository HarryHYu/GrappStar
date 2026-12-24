"""How wide must a bucket be, and what will the pieces hold in it?    python -B walls.py > walls.txt
CALCULATED, nothing was tried. Soil wedge from kedge/soil/soil.py, stick balance from anchor_tests/predict.py. Numbers of filled and tamped garden soil are GUESSES between "dug bed" and "settled soil"."""
import math, os, sys, json
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.abspath(H + "/../../../.."); sys.path[:0] = [R + "/kedge/soil", R + "/docs/next_version/anchor_tests"]
from soil import cot; import predict as P, pieces as Q
rad = math.radians; N = 4000
def soil(n, seed=3):
    r = np.random.default_rng(seed); return np.c_[r.uniform(1, 6, n) * 1e3, r.uniform(26, 33, n), r.uniform(12, 16, n) * 1e3]
def wedge(d, w, ph, c, g, front=9e9, side=9e9):
    """the wedge of soil in front of an upright face d deep and w wide (as kedge/soil/soil.py, smooth), but it may come up no farther than the wall in front, and its side parts end at the side walls. The wall itself pushes back nothing: this only shows from where on the soil cannot break in its own way"""
    b = np.radians(np.arange(8, 80, .25)); p = rad(ph); b = b[b + p < math.pi / 2 - .02]; b = b[d / np.tan(b) <= front]; ct = 1 / np.tan(b); s = np.minimum(d * ct, side)
    if not len(b): return 9e9, 0
    W = g * d * d * ct / 2 * (w + 2 * s / 3); C = c * d * (1 + ct / np.tan(b + p)) * (w + s); F = (W + C) * np.tan(b + p); i = int(F.argmin()); return F[i], d * ct[i]
def up(kind, w, n=N, seed=5):
    """straight up. Stick: soil against plastic. Screw: soil against soil on the outer width, but stirred. N"""
    S = soil(n, 3); r = np.random.default_rng(seed + (kind != "stick")); L = Q.DEEP / 1e3; A = math.pi * w * (L - .009); z = L / 2; c, ph, g = S.T; t = np.tan(np.radians(ph))
    if kind == "stick": return r.uniform(.3, .9, n) * c * A + r.uniform(.6, 2, n) * g * z * r.uniform(.6, .9, n) * t * A + .4
    return r.uniform(.5, 1, n) * c * A + r.uniform(.5, 1.2, n) * g * z * t * A + g * math.pi * w * w / 4 * L + .4
def power(ratio, sd, n, tries=20000, level=2.571):
    r = np.random.default_rng(9); x = r.normal(math.log(ratio), sd * 2 ** .5, (tries, n)); from scipy import stats; t = stats.t.ppf(.975, n - 1); return 100 * float((x.mean(1) - t * x.std(1, ddof=1) / n ** .5 > 0).mean())
def main():
    L = Q.DEEP; print("1. LEVEL PULL. Soil that breaks out in front of the piece, and what a wall closer than that does (sum: the wedge has to come up steeper)")
    for ph, c in ((28, 1.5), (30, 3), (33, 5)):
        for d in (.055, .08):
            f0, x0 = wedge(d, .025, ph, c * 1e3, 14e3); print(f"   friction {ph}, cohesion {c} kPa, pushed over {d*100:.1f} cm: comes up {x0*100:.0f} cm in front. Wall at " + ", ".join(f"{q} cm: {min(999, 100*(wedge(d,.025,ph,c*1e3,14e3,q/100)[0]/f0-1)):+.0f} %" for q in (12, 10, 8, 6, 5, 4)))
    print("\n2. STRAIGHT UP. Farthest that a cone of soil from the point could come up: " + ", ".join(f"{a} degrees: {(12.5 + 80*math.tan(rad(a)))/10:.1f} cm from the middle" for a in (15, 30, 33)))
    print("\n3. CONTAINERS (inside, usual sizes, GUESSED)")
    for n, a, b, h in (("10 litre bucket", 27, 27, 24), ("20 litre bucket", 31, 31, 34), ("planter 40 cm", 37, 37, 33), ("laundry tub", 54, 36, 24), ("wheelbarrow", 80, 55, 18)):
        lev = "enough" if a / 2 >= 14 and b / 2 >= 10 and h >= 23 else "too shallow: 15 cm of soil have to be under the point" if a / 2 >= 14 else "too small"
        ups = 3 if min(a, b) >= 36 and h >= 16 else 1 if min(a, b) >= 17 and h >= 16 else 0; print(f"   {n:<16} {a} x {b} x {h} cm: level, one piece: {lev}. Straight up: room for {ups} piece{'s' * (ups != 1)}, 8.5 cm from the wall and 17 cm apart")
    v = {n: up(k, w) for n, k, w in (("thick stick", "stick", .025), ("long screw", "screw", .025), ("middle stick", "stick", .018))}; pc = lambda x: [float(q) for q in np.percentile(x, (50, 10, 90))]
    print("\n4. STRAIGHT UP in filled garden soil, kg: middle (likely range)"); o = {}
    for n, x in v.items(): o[n] = pc(x / 9.81); print(f"   {n:<13} {o[n][0]:.1f} ({o[n][1]:.1f} to {o[n][2]:.1f})")
    for a, b in (("long screw", "thick stick"), ("long screw", "middle stick"), ("thick stick", "middle stick")): o[a + "/" + b] = pc(v[a] / v[b]); print(f"   {a} / {b}: {o[a+'/'+b][0]:.2f} ({o[a+'/'+b][1]:.2f} to {o[a+'/'+b][2]:.2f}) times")
    print("\n5. HOW MANY ROUNDS find it (of 100, one look, 95 %)")
    for q in (1.2, 1.4, 1.7, 2.): print(f"   {q} times as much: " + "; ".join(f"scatter {100*s:.0f} %: " + " / ".join(f"{power(q, s, n):.0f}" for n in (5, 6, 8, 12)) for s in (.1, .15, .2, .28)) + "   (5 / 6 / 8 / 12 rounds)")
    S = soil(150); lv = [P.balance(.08, lambda z: .025 if z < .062 else .012, s, "hansen", 24)[0] / 9.81 for s in S]; print(f"\n6. LEVEL PULL in the same soil, thick stick, kg: {np.percentile(lv, 50):.1f} ({np.percentile(lv, 10):.1f} to {np.percentile(lv, 90):.1f})")
    json.dump(o, open(H + "/up.json", "w"), indent=1)
if __name__ == "__main__": main()
