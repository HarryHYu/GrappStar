"""3. How hard can the rover pull before the dart moves? Plane statics of the whole dart (weight, belly, tail, both drills, rope), solved as a
linear program: the largest rope pull T for which some set of allowed soil forces keeps the dart still. Nothing from the project's soil models is used.
Axes: x aft (toward the rover), z up, ground z = 0, metres. The dart may stand nose up by `pitch` about its tail edge (it does so when it yields)."""
import math, numpy as np
from scipy.optimize import linprog
from soil import *
DART = dict(piv=(50, 32), tip=102.63, w=.016, gap=.046, theta=49.75, m=.2551, cg=(80.1, 17.8), rope=(160, 18), tail=156, nose=21)   # mm above the ground, from geom.py and mass_props

def capacity(z, th, soil, D, model):
    """largest side pressure force on ONE drill per metre of drill at depth z (N/m), for a drill leaning th deg. wedge = slope of the wedge force with depth"""
    w, gap = D["w"], D["gap"]; c, ph, g = soil["c"], soil["phi"], soil["g"]; a = min(th, 90)
    dz = .002
    def H(d):
        if d <= 0: return 0.0
        one = wedge(d, w, a, ph, soil.get("d", 0), c, g)[0]; both = wedge(d, w + gap, a, ph, soil.get("d", 0), c, g)[0] / 2
        return min(one, both)
    f = lambda d: H(d) / math.sin(R(a) + R(soil.get("d", 0))) * math.cos(R(soil.get("d", 0)))          # normal force on the drill
    pw = (f(z + dz) - f(max(z - dz, 0))) / (dz + min(z, dz)) * math.sin(R(a))                            # per metre along the drill
    k = hansen_K(ph, z / w); ph_ = (k[0] * g * z + k[1] * c) * w
    kp = math.tan(R(45 + ph / 2)) ** 2; pb = (3 * kp * g * z + min(3 + .5 * z / w, 9) * c) * w
    return dict(wedge=pw, hansen=ph_, broms=pb, low=min(pw, ph_))[model]
# capacity is the part of the soil force square to the drill; a rough drill (soil["d"] > 0) also gets the drag along itself

def hold(soil, D=DART, pitch=0.0, rope_up=6.0, model="low", mu=None, full=False, n=14, spade=None, extra=None):
    mu = soil.get("mu", .5) if mu is None else mu
    p = math.radians(pitch); X0 = D["tail"]
    def T(x, z): dx, dz = x - X0, z; return ((X0 + dx * math.cos(p) + dz * math.sin(p)) / 1e3, (-dx * math.sin(p) + dz * math.cos(p)) / 1e3)   # nose up about the tail edge
    piv = T(*D["piv"]); th = D["theta"] + pitch; a = np.array([math.cos(R(th)), -math.sin(R(th))]); nf = np.array([-math.sin(R(th)), -math.cos(R(th))])
    s0 = piv[1] / math.sin(R(th)); s1 = D["tip"] / 1e3; Le = s1 - s0
    if Le <= .002: return dict(T=0, depth=0)
    cols, ub, lb, tag = [], [], [], []
    def add(name, pt, f, hi, lo=0.0): cols.append([f[0], f[1], pt[0] * f[1] - pt[1] * f[0]]); ub.append(hi); lb.append(lo); tag.append(name)
    r = T(*D["rope"]); add("rope", r, (math.cos(R(rope_up)), math.sin(R(rope_up))), None)
    ds = Le / n; diam = []
    for i in range(n):
        s = s0 + (i + .5) * ds; pt = (piv[0] + a[0] * s, piv[1] + a[1] * s); z = -pt[1]
        fromtip = s1 - s; red = min(1.0, max(.15, fromtip / .014))                                     # the point is thinner than the thread
        cap = 2 * capacity(z, th, soil, D, model) * ds * red
        K = 1.0; tau = soil["c"] * .8 + K * soil["g"] * z * math.tan(R(soil["phi"])); ax = 2 * tau * math.pi * D["w"] * red * ds
        k = len(cols); dl = R(soil.get("d", 0)); fr = nf - a * math.tan(dl); add("front", pt, fr, cap); add("back", pt, -nf, cap); add("in", pt, -a, ax); add("out", pt, a, ax); diam.append((k, cap, ax))
    tipb = 2 * (soil["c"] * 9 + soil["g"] * -(piv[1] + a[1] * s1) * 20) * math.pi * .003 ** 2; add("tip", (piv[0] + a[0] * s1, piv[1] + a[1] * s1), -a, tipb)
    con = []
    if pitch < .5: xs = np.linspace(D["nose"], X0 - 1, 12)
    else: xs = np.linspace(X0 - 60, X0 - 1, 8)
    for x in xs:                                                                                     # the round belly bears where it touches; 4 mm of sinking allowed
        sink = .004; wid = 2 * math.sqrt(2 * .021 * sink); L = (X0 - D["nose"]) / 12e3 if pitch < .5 else 60 / 8e3
        qb = soil["c"] * NC(soil["phi"]) * 1.2 + soil["g"] * sink * NQ(soil["phi"]) + .4 * soil["g"] * wid * NG(soil["phi"])
        k = len(cols); add("ground", (x / 1e3, 0), (0, 1), qb * wid * L); add("slide+", (x / 1e3, 0), (1, 0), None); add("slide-", (x / 1e3, 0), (-1, 0), None); con.append(k)
    if spade: k = len(cols); add("spade", spade[0], spade[1], spade[2])
    A = np.array(cols).T; W = D["m"] * 9.81; cg = T(*D["cg"]); b = [0, W, cg[0] * W]
    Au, bu = [], []
    for k, h, ax in diam: q = np.zeros(len(cols)); q[k] = q[k + 1] = 1 / max(h, 1e-9); q[k + 2] = q[k + 3] = 1 / max(ax, 1e-9); Au.append(q); bu.append(1)
    for k in con: q = np.zeros(len(cols)); q[k + 1] = q[k + 2] = 1; q[k] = -mu; Au.append(q); bu.append(0)
    cc = np.zeros(len(cols)); cc[0] = -1
    s = linprog(cc, A_ub=np.array(Au), b_ub=bu, A_eq=A, b_eq=b, bounds=list(zip(lb, ub)), method="highs")
    if s.status: return dict(T=0.0, depth=-(piv[1] + a[1] * s1) * 1e3, note=s.message)
    x = s.x; o = dict(T=x[0], depth=-(piv[1] + a[1] * s1) * 1e3)
    if full:
        t = np.array(tag); F = {k: float(x[t == k].sum()) for k in set(tag)}; o.update({k: round(v, 1) for k, v in F.items()})
        o["drill_max"] = round(sum(h for _, h, _ in diam), 1)
    return o
def NQ(ph): return math.exp(math.pi * math.tan(R(ph))) * math.tan(R(45 + ph / 2)) ** 2
def NC(ph): return 5.14 if ph < .5 else (NQ(ph) - 1) / math.tan(R(ph))
def NG(ph): return 2 * (NQ(ph) + 1) * math.tan(R(ph)) if ph > .5 else 0

def block(soil, D=DART, pitch=0.0, rope_up=6.0):
    """the other way to fail: dart and soil wedge leave together, the tail rides on the wedge (all inner forces cancel)"""
    p = pitch; th = D["theta"] + p; piv_z = D["piv"][1] * math.cos(R(p)) + (D["tail"] - D["piv"][0]) * math.sin(R(p)); d = (D["tip"] * math.sin(R(th)) - piv_z) / 1e3
    if d < .002: return 0
    best = 1e9
    for b in range(10, 60):
        bb, ph = R(b), R(soil["phi"])
        if bb + ph > R(86): break
        a = R(th); w = D["w"] + D["gap"]; s = d * math.sqrt(cot(bb) ** 2 + 2 * cot(a) * cot(bb)); r = d * (cot(a) + cot(bb))
        Wt = soil["g"] * d * r / 2 * (w + 2 * s / 3) + D["m"] * 9.81
        C = soil["c"] * d * (1 + cot(bb) * cot(bb + ph)) * (w + s); k = math.tan(bb + ph)
        best = min(best, (Wt + C) * k / (math.cos(R(rope_up)) + math.sin(R(rope_up)) * k))
    return best
S = lambda c, ph, g, mu=.5, **k: dict(c=c * 1e3, phi=ph, g=g * 1e3, mu=mu, **k)
if __name__ == "__main__":
    print("one soil, all formulas: largest rope pull in N at nose-up angles 0, 3, 6, 10, 15 deg; last column dart and wedge leaving together (0, 6)")
    for name, so in (("the project's own loam, c 5 phi 28", S(5, 28, 18, .55)), ("the project's own dry sand, phi 32", S(0, 32, 16, .55)), ("firm dry sand, phi 38", S(0, 38, 17, .55))):
        print(name)
        for m, dl in (("broms", 0), ("hansen", 0), ("wedge", 0), ("wedge", so["phi"] / 2), ("wedge", so["phi"] * .67)):
            q = dict(so, d=dl); print(f"   {m:7s} drill friction {dl:4.1f} deg:", "  ".join(f"{hold(q, pitch=p, model=m)['T']:6.1f}" for p in (0, 3, 6, 10, 15)))
        print("   dart + wedge together:", "  ".join(f"{block(so, pitch=p):.1f}" for p in (0, 6)))
