"""One straight peg, screw or blade in the ground, pulled by a line. My own balance, with the soil formulas of kedge/soil/soil.py.
Axes: x toward the rover, z up, ground at 0, metres, newtons. Largest pull T for which the soil can still hold the peg (linear program)."""
import math, numpy as np
from scipy.optimize import linprog
from soil import hansen_K, wedge
R = math.radians
_B = np.radians(np.arange(8, 80, .25))
def fast_wedge(d, w, alpha, phi, delta, c, g):
    """same sum as soil.wedge(), all slip angles at once"""
    if d <= 0: return 0.0
    a, ph, ab = R(alpha), R(phi), R(alpha) + R(delta); b = _B[_B + ph < math.pi / 2 - .02]
    ca, cb = 1 / math.tan(a), 1 / np.tan(b); r = d * (ca + cb); s = d * np.sqrt(np.maximum(0, cb ** 2 + 2 * ca * cb)); k = 1 / np.tan(b + ph)
    H = (g * d * r / 2 * (w + 2 * s / 3) + c * d * (1 + cb * k) * (w + s)) / (1 / math.tan(ab) + k)
    H = H[H > 0]; return float(H.min()) if len(H) else 0.0
def cap(z, th, so, w, model="low", dz=.002):
    """largest side force per metre of peg at depth z: the slope of the wedge force, capped by Brinch Hansen; or Broms"""
    c, ph, g, de = so["c"], so["phi"], so["g"], so.get("d", 0); a = min(th, 90.)
    if model == "broms":
        kp = math.tan(R(45 + ph / 2)) ** 2; return (3 * kp * g * z + min(3 + .5 * z / w, 9) * c) * w
    k = hansen_K(ph, z / w); ph_ = (k[0] * g * z + k[1] * c) * w
    if model == "hansen": return ph_
    f = lambda d: fast_wedge(d, w, a, ph, de, c, g) / math.sin(R(a) + R(de)) * math.cos(R(de))
    pw = (f(z + dz) - f(max(z - dz, 0))) / (dz + min(z, dz)) * math.sin(R(a)); return min(pw, ph_)
def stake(so, L, w, th=90., zp=0., psi=8., W=0., model="low", n=20, wfun=None, detail=False):
    """L length in the ground, w width, th lean (90 upright, less = top leans away from the rover), zp depth where the line is tied, psi line angle up, W weight on top"""
    a = np.array([math.cos(R(th)), -math.sin(R(th))]); nf = np.array([-math.sin(R(th)), -math.cos(R(th))]); de = R(so.get("d", 0))
    cols, ub, Au, bu = [], [], [], []
    def add(pt, f, hi): cols.append([f[0], f[1], pt[0] * f[1] - pt[1] * f[0]]); ub.append(hi)
    add(a * zp / math.sin(R(th)), (math.cos(R(psi)), math.sin(R(psi))), None); ds = L / n; dia = []
    for i in range(n):
        s = (i + .5) * ds; pt = a * s; z = -pt[1]; ww = wfun(s) if wfun else w
        h = cap(z, th, so, ww, model) * ds; ax = (.8 * so["c"] + so["g"] * z * math.tan(R(so["phi"]))) * math.pi * ww * ds; k = len(cols)
        add(pt, nf - a * math.tan(de), h); add(pt, -nf, h); add(pt, -a, ax); add(pt, a, ax); dia.append((k, max(h, 1e-9), max(ax, 1e-9)))
    for k, h, ax in dia: q = np.zeros(len(cols)); q[k:k + 2] = 1 / h; q[k + 2:k + 4] = 1 / ax; Au.append(q); bu.append(1)
    c = np.zeros(len(cols)); c[0] = -1; A = np.array(cols).T
    r = linprog(c, A_ub=np.array(Au), b_ub=bu, A_eq=A, b_eq=[0, W, 0], bounds=[(0, u) for u in ub], method="highs")
    if r.status: return (0.0, None) if detail else 0.0
    if not detail: return float(r.x[0])
    f = np.array([(r.x[k] - r.x[k + 1]) for k, _, _ in dia]); s = (np.arange(n) + .5) * ds
    M = [float((f[s < q] * (q - s[s < q])).sum() - r.x[0] * math.cos(R(psi)) * max(0, q - zp)) for q in s]   # bending along the peg (upright peg)
    return float(r.x[0]), max(abs(m) for m in M)
