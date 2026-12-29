"""Method (a): resistive force theory (RFT) in three dimensions for the dart's true drill. SIMULATED, nothing measured.
Stress on every small piece of surface = xi * alpha(normal, direction of motion) * depth, only on faces that move into the soil.
alpha: Agarwal, Goldman, Kamrin, PNAS 2023, doi 10.1073/pnas.2214017120, supplement (arXiv 2205.14920, table S3, eqs 4 to 12); xi = rho g (894 m^3 - 386 m^2 + 89 m), m = tan(phi), fig. S4.
Second opinion for alpha: Li, Zhang, Goldman, Science 2013, arXiv 1303.7065, table S2 (measured in poppy seeds and glass beads; in one plane).
Cohesion is OUR addition: Caquot's rule of corresponding states (a soil with c and phi behaves like sand under an extra pressure c/tan(phi) on all sides). Not tested in the papers.
Axes: x aft (to the rover), y across, z up, ground z = 0, metres, N."""
import math, os, sys, numpy as np, trimesh
from scipy.optimize import least_squares, brentq
C = np.array("""0.00212 -0.06796 -0.02634 -0.02320 -0.10941 -0.03436 -0.20890 0.04725 0.45256 -0.43083 -0.06914 0.00835 -0.00259 -0.05835 0.02553 0.48872 -0.65880 -1.31290 -0.00415 -0.11985 -0.05532
0.07204 -0.25739 0.06790 -0.02750 -0.26834 -0.16404 -0.08772 0.02692 0.02287 0.01992 -0.00736 0.02927 -0.45961 0.63758 0.95406 0.40799 0.08997 -0.00131 -0.10107 0.21069 -0.11028 -0.06576 0.04748 0.01487
0.05664 0.20406 -0.02730 -0.09269 0.18519 0.10911 0.01892 0.04934 -0.04097 0.01033 0.13527 0.07881 0.15120 -0.33207 -0.27519""".split(), float).reshape(20, 3)
G = np.array([0, 0, -1.0]); g = 9.81
def alpha3(n, v):
    """n outward normals, v unit velocities (rows). returns the generic stress per depth ON THE BODY, faces with n.v < 0 give 0"""
    s = np.where(n @ G >= 0, 1.0, -1.0)[:, None]; m = n * s; p1 = v @ G; p2 = m @ G; p3 = (m * v).sum(1); o = np.ones_like(p1)
    T = np.stack([o, p1, p2, p3, p1**2, p2**2, p3**2, p1*p2, p2*p3, p3*p1, p1**3, p2**3, p3**3, p1*p2**2, p2*p1**2, p2*p3**2, p3*p2**2, p3*p1**2, p1*p3**2, p1*p2*p3], 1); f = T @ C
    return (f[:, :1] * m + f[:, 1:2] * v + f[:, 2:] * G) * ((n * v).sum(1) > 0)[:, None]
def xi(soil): m = math.tan(math.radians(soil["phi"])); return soil["rho"] * g * (894 * m**3 - 386 * m**2 + 89 * m)
def stress(n, v, depth, soil):
    """traction on the body (Pa)"""
    a = alpha3(n, v); an = np.minimum((a * n).sum(1), 0); at = a - (a * n).sum(1)[:, None] * n; tt = np.linalg.norm(at, axis=1) + 1e-12
    k = np.minimum(1, soil["mu"] * -an / tt)[:, None]; m = math.tan(math.radians(soil["phi"])); s0 = soil["c"] / m; X = xi(soil)
    on = (depth > 0) & (an < 0); h = depth + s0 / (soil["rho"] * g)                              # extra pressure as extra depth
    t = X * h[:, None] * (an[:, None] * n + k * at) + s0 * n                                     # minus the pressure that is not really there
    t = t * soil.get("k", 1.0)                                                                       # k: our scale to published shallow tests
    pn = (t * n).sum(1); t = np.where((pn > 0)[:, None], t - pn[:, None] * n, t); return t * on[:, None]
def li(beta, gam):
    """2013 coefficients, generic, N/cm3 for zeta = 1: (alpha_x, alpha_z)"""
    A00, A10, B11, B01, Bm, C11, C01, Cm, D10 = .206, .169, .212, .358, .055, -.124, .253, .007, .088; p = 2 * math.pi; b, q = beta / math.pi, gam / (2 * math.pi)
    az = A00 + A10 * math.cos(p * b) * 1 + B11 * math.sin(p * (b + q)) + B01 * math.sin(p * q) + Bm * math.sin(p * (-b + q))
    return C11 * math.cos(p * (b + q)) + C01 * math.cos(p * q) + Cm * math.cos(p * (-b + q)) + D10 * math.sin(p * b), az
KED = os.path.join(os.environ.get("GS_REPO", os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../..")), "kedge", "out37")
class Body:
    def __init__(s, m): s.p = np.asarray(m.triangles_center) / 1e3; s.n = np.asarray(m.face_normals); s.a = np.asarray(m.area_faces) / 1e6
def drill(kind="thread"):
    """thread = the true mesh; hull = the thread filled with soil that turns or moves with it"""
    m = trimesh.load(os.path.join(KED, "drill_leg_L_auger.stl"))
    if kind == "hull":
        v = m.vertices; r = np.hypot(v[:, 1], v[:, 2]); X = np.array([102.6, 101.4, 100.4, 99.4, 98.4, 96, 92, 89, 60, 30, 9]); Q = [max(r[np.abs(v[:, 0] - x) < 1.2].max(), .3) if x > 89 else 8.0 for x in X]
        m = trimesh.creation.revolve(np.array([[0, X[0]]] + [[q, x] for q, x in zip(Q, X)] + [[0, X[-1]]])[::-1], sections=24); m.apply_transform(np.array([[0, 0, 1, 0], [1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 0, 1.0]]))
        if m.volume < 0: m.invert()
    return Body(m.subdivide_to_size(4.0) if kind == "hull" else m.simplify_quadric_decimation(face_count=2500))
def rot(th): c, s = math.cos(th), math.sin(th); return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])        # drill axis +x -> down and aft by th
# ---- 1. drilling in: one drill, angle th to the ground, tip s metres along its axis under the ground
def bore(B, soil, th, s, adv, w=100 / 60 * 2 * math.pi, pitch=.012, sign=1):
    """adv = advance per turn / pitch. returns push needed along the axis (N, minus = it pulls itself in), torque (N m)"""
    R = rot(th); p = (B.p - [.10263, 0, 0]) @ R.T; n = B.n @ R.T; a = R @ [1, 0, 0]; p = p + a * s; q = -p[:, 2] > 0; p, n, ar = p[q], n[q], B.a[q]
    if not len(p): return 0.0, 0.0
    v = np.cross(sign * w * a, p - a * s) + a * adv * pitch * w / (2 * math.pi); sp = np.linalg.norm(v, axis=1) + 1e-12
    f = stress(n, v / sp[:, None], -p[:, 2], soil) * ar[:, None]; return -float((f @ a).sum()), -sign * float(np.cross(p - a * s, f).sum(0) @ a)
def depth_in(B, soil, th, push=.46, tmax=.087, smax=.061, sign=-1):
    """how far along the axis it goes with this push and torque if it must advance at least 3 % of a pitch in every turn"""
    last = 0.0; why = "all in"; Tm = 0
    for s in np.r_[np.arange(.001, .015, .001), np.arange(.015, smax + 1e-9, .003)]:
        N, T = bore(B, soil, th, s, .03, sign=sign); Tm = max(T, Tm)
        if N > push: why = "push"; break
        if T > tmax: why = "motor"; break
        last = s
    return last, why, Tm
# ---- 2. the whole dart, both drills in the ground, pulled by the rope
D = dict(piv=(.050, .032), th=49.75, y=.023, m=.2551, cg=(.0801, .0178), rope=(.160, .018), tail=.156, nose=.021)
def wrench(B, soil, tw, X0=(0, 0), th=D["th"], piv=D["piv"]):
    """tw = (vx, vz, w) of the dart (w: nose up turning about y, about the point X0); returns Fx, Fz, M(about X0) of BOTH drills"""
    R = rot(math.radians(th)); p = B.p @ R.T + [piv[0], 0, piv[1]]; n = B.n @ R.T; q = p[:, 2] < 0; p, n, a = p[q], n[q], B.a[q]; dx, dz = p[:, 0] - X0[0], p[:, 2] - X0[1]
    v = np.stack([tw[0] + tw[2] * dz, 0 * dx, tw[1] - tw[2] * dx], 1); sp = np.linalg.norm(v, axis=1) + 1e-12
    f = stress(n, v / sp[:, None], -p[:, 2], soil) * a[:, None]; return 2 * f[:, 0].sum(), 2 * f[:, 2].sum(), 2 * float((dz * f[:, 0] - dx * f[:, 2]).sum())
def hold(B, soil, rope=6.0, mu=.5, full=False):
    """largest steady pull: motions in which rope, weight, soil and the ground under the tail balance. least T of the found balances"""
    e = (math.cos(math.radians(rope)), math.sin(math.radians(rope))); W = D["m"] * g; X0 = (D["tail"], 0.0); best = []
    def mom(x, z, fx, fz): return (z - X0[1]) * fx - (x - X0[0]) * fz                                  # same sign rule as in wrench
    r = mom(D["rope"][0], D["rope"][1], *e); mw = mom(D["cg"][0], D["cg"][1], 0, -W); L = .1
    def tail(u):                                                                                     # tail edge slides on the ground, nose may lift: unknown turn, T, N
        T, N = u[1] * 10, u[2] * 10; F = wrench(B, soil, (math.cos(u[0]), 0, math.sin(u[0]) / L), X0); sl = -mu * N * np.tanh(math.cos(u[0]) / .02)
        return [F[0] + T * e[0] + sl, F[1] + T * e[1] + N - W, (F[2] + T * r + mw) / .05]
    def free(u):                                                                                     # the whole dart leaves the ground
        T = u[2] * 10; a, b = u[0], u[1]; F = wrench(B, soil, (math.cos(a) * math.cos(b), math.sin(a) * math.cos(b), math.sin(b) / L), X0); return [F[0] + T * e[0], F[1] + T * e[1] - W, (F[2] + T * r + mw) / .05]
    for f, S in ((tail, [(a, t, .5) for a in (0, .4, .8, 1.2) for t in (.5, 4)]), (free, [(a, b, t) for a in (.3, 1.1) for b in (.2, .9) for t in (1, 5)])):
        for u0 in S:
            q = least_squares(f, u0, x_scale=(.3, 1, 1) if f is tail else (.3, .3, 1), max_nfev=30)
            if max(abs(np.array(q.fun))) > .02 * max(1, 10 * abs(q.x[1 if f is tail else 2])): continue
            T = q.x[1 if f is tail else 2] * 10
            if T <= 0: continue
            if f is tail:
                if q.x[2] < 0 or math.sin(q.x[0]) < -1e-3 or math.cos(q.x[0]) < 0: continue            # tail must press; nose can not go into the ground
                best.append((T, "nose up" if math.sin(q.x[0]) > .05 else "slides", round(math.degrees(q.x[0])), q.x[2] * 10))
            elif math.sin(q.x[0]) * math.cos(q.x[1]) >= 0 and math.sin(q.x[0]) * math.cos(q.x[1]) + math.sin(q.x[1]) / L * (D["tail"] - D["nose"]) >= 0: best.append((T, "lifts out", 0, 0.0))
    F = wrench(B, soil, (1, 0, 0), X0); T = (mu * (W - F[1]) - F[0]) / (e[0] + mu * e[1]); N = W - F[1] - T * e[1]                # slides flat on its belly
    if N > 0 and T > 0:
        xc = X0[0] + (F[2] + T * r + mw) / N
        if D["nose"] <= xc <= D["tail"]: best.append((T, "slides flat", 0, N))
    if not best: return (float("nan"), "no balance", 0, 0) if full else float("nan")
    b = min(best); return b if full else b[0]
S = lambda c, phi, gam, mu=.35: dict(c=c * 1e3, phi=phi, rho=gam * 1e3 / g, mu=mu)
SOILS = {"dry loose sand": S(0, 32, 15.2), "dry firm sand": S(.15, 37.5, 16.4), "damp sand": S(1.25, 35, 17), "dug bed": S(2, 28, 12.5), "settled moist loam": S(5, 30, 16)}
if __name__ == "__main__":
    f = lambda n, v: alpha3(np.array([n], float), np.array([v], float))[0]
    print("flat plate pressed down, generic (paper: about 1 at xi; the 2013 table gives", round(li(0, math.pi / 2)[1], 3), "):", f((0, 0, -1), (0, 0, -1)).round(3)); print("upright plate pushed along: 3D", f((1, 0, 0), (1, 0, 0)).round(3), " 2013 x, z", [round(q, 3) for q in li(math.pi / 2, 0)])
    print("xi at mu .4, rho 3000 (paper .92e6): %.3g" % xi(dict(phi=math.degrees(math.atan(.4)), rho=3000)))
    q = S(0, 38, 14.5); print("plate 30 wide, dry sand, phi 38, measured by others at first .3 .9 1.9 2.9 N, after 25 cm .6 1.8 3.7 6.5; RFT:", [round(float(-stress(np.array([[1., 0, 0]]), np.array([[1., 0, 0]]), np.array([d / 2]), q)[0, 0] * .03 * d), 2) for d in (.01, .02, .03, .04)])
    for k in ("thread", "hull"):
        B = drill(k); print(k, len(B.a), "faces, area mm2 %.0f" % (B.a.sum() * 1e6))
        for nme, so in SOILS.items(): print(f"  {nme:20s}", " | ".join("%4.1f %s" % hold(B, so, a, full=True)[:2] for a in (0, 6, 15, 30)))
