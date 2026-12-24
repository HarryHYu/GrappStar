"""The leg test without a motor: the plastic dart, its leg held at a fixed angle by a thread between leg and nose end (a force INSIDE the dart, like the motor's), laid on its back and let go. When does it tip onto its belly?
CALCULATED with ../flip.py (mujoco, real shapes of kedge/out37).   python leg_table.py > leg_table.txt     about 5 minutes
A cord pulled by hand from outside adds a force that the motor does not have. So no cord here: grams come from the scale under the leg's end, the angle from a thread that is tied to the dart itself."""
import math, os, sys
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(H, "..")]
import flip as F, mujoco
RHO = F.RHO; REAL = 252.5; REAL_X = 82.3; EDGE, FOOT, ARM = 18., 156., .123       # nose edge and leg's end that touch the table when it lies on its back; lever of the leg's end round its shaft
def weigh(coins, cx, cz=0.):
    """hull without the leg: the sum of flip.py has the leg motor (13 g) and no soft nose; here two card rolls (1 g each) instead of the motor, all covers on"""
    P = [(abs(F.M(n).volume) * RHO, F.M(n).center_mass) for n in F.BODY + ["cover_belly"] + F.ARMS] + [(2., np.array([42., 0, -1.])), (4., F.M("screws").centroid), (1.7, F.M("inserts").centroid)] + ([(coins, np.array([cx, 0, cz]))] if coins else [])
    m = sum(p for p, _ in P); return m, sum(p * c for p, c in P) / m
LEG = abs(F.M("righting_leg").volume) * RHO, F.M("righting_leg").center_mass
def total(coins, cx): m, c = weigh(coins, cx); return m + LEG[0], (m * c[0] + LEG[0] * LEG[1][0]) / (m + LEG[0])
def coins_for(): m, x = total(0, 0); q = REAL - m; return q, (REAL * REAL_X - m * x) / q
def share(m, x, slope=0., h=22.): a = math.radians(slope); return m * (math.cos(a) * (x - EDGE) + math.sin(a) * h) / (FOOT - EDGE)
def held(angle, coins=0., cx=0., cz=0., roll=0., mu=.4, T=7., slope=0.):
    """leg turned slowly to the angle and held there"""
    keep, lim = F.weigh, math.radians(angle); F.weigh = lambda a, b: weigh(coins, cx, cz)
    try:
        r, tr = RUN(mu=mu, stall=9., belly=True, roll=roll, slope=slope, T=T, stop=lim)
    finally: F.weigh = keep
    return r["ok"], r["upz"]
exec(compile(__import__("inspect").getsource(F.run).replace("def run(", "def RUN(stop=9., ", 1).replace("th < math.radians(178)", "th < stop").replace("or stuck > 3.", ""), "run", "exec"), F.__dict__); RUN = F.__dict__["RUN"]
def job(a): return a, held(**a)
if __name__ == "__main__":
    from multiprocessing import Pool
    for a in (90, 120, 135, 165):                                                         # thread from the leg's end to the lower edge of the nose end (x 18, z -15): its lever round the shaft
        w = math.radians(a); p = np.array([33 + 123 * math.cos(w), 14.5 + 123 * math.sin(w)]) - [0, 0]; e = np.array([18., -15.]); s = np.array([33., 14.5]); d = (e - p) / np.linalg.norm(e - p); lev = abs((s - p)[0] * d[1] - (s - p)[1] * d[0]); print(f"thread at {a} degrees: lever {lev:.0f} mm, at most {.142 / lev * 1000:.1f} N with coins, {.069 / lev * 1000:.1f} N bare; its length from the leg's end to the nose edge {np.linalg.norm(e - p):.0f} mm")
    q, cx = coins_for(); m, x = total(0, 0); print(f"plastic dart, no motors: {m:.0f} g, middle of the weight {x:.0f} mm behind the nose end. Coins to stand for the rest: {q:.0f} g at {cx:.0f} mm")
    for n, (mm, xx) in dict(bare=(m, x), coins=total(q, cx)).items(): g = share(mm, xx); print(f"  on its back, leg's end on the scale, nose end on a book: {n} {g:.0f} g = {g / 1000 * 9.81 * ARM:.3f} N m at the shaft = a bag of {g * ARM * 10:.0f} g on the 10 cm arm of ONE_MOTOR step 0; coins 1 cm too far back {(share(*total(q, cx + 10)) if n == 'coins' else g) - g:+.0f} g; slopes 10 / 15 degrees, tail downhill {share(mm, xx, 10):.0f} / {share(mm, xx, 15):.0f} g")
    B = -24.                                                                          # the bag of coins lies flat under the belly
    J = [dict(angle=a, coins=c, cx=cx, cz=B, roll=5, mu=u) for c in (0., q) for u in (.2, .6) for a in (60, 90, 105, 110, 115, 120, 125, 130, 135, 150, 165, 178)] + [dict(angle=a, coins=q, cx=cx + d, cz=B, roll=5) for d in (-15, 15) for a in (105, 115, 120, 125, 135, 165)]
    J += [dict(angle=a, coins=q, cx=cx, cz=B, roll=5, slope=s) for s in (-15, -10, 10, 15) for a in (90, 105, 115, 125, 135, 150, 165)] + [dict(angle=a, coins=q, cx=cx, cz=B, roll=r) for r in (90, -90) for a in (1, 90, 178)]
    with Pool(4) as p: R = p.map(job, J, chunksize=1)
    G = {}
    for a, (ok, uz) in R: k = f"coins {a['coins']:.0f} g at {a['cx']:.0f} mm, laid down turned {a['roll']} degrees from its back" + (f", slope {a['slope']}" if a.get("slope") else "") + (f", grip {a['mu']}" if "mu" in a else ""); G.setdefault(k, []).append((a["angle"], "BELLY" if ok else f"no ({uz:+.1f})"))
    for k, v in G.items(): print(k); print("    " + "  ".join(f"{a}: {b}" for a, b in v))
