"""Round 11, battery cells: which way of holding them keeps the contact closed? CALCULATED, nothing tested.
The body's braking is the reviewer's (docs/review/attack_dart/evidence/landing_real.py: 30 landings, dug bed to firm lawn), the launch is 21 g for 45 ms.
Both cells are one lump (54 g, guessed) that slides on two rubbing clamps between a front and a rear end. x > 0 = moved to the nose.
Unknowns are swept: battery spring 1, 3, 8 N; clamp 3, 6 N a cell; rubbing 0.2, 0.4, 0.6; soft plastic 10, 26, 50 MPa (ring 15 N/mm and cushion 9 N/mm at 26).
Run from the top folder:  kedge/.venv/bin/python kedge/round11/checks/cells_compare.py"""
import sys, json, itertools, os, numpy as np
from multiprocessing import Pool
sys.path.insert(0, "docs/review/attack_dart/evidence"); import landing as L
M = .054; DT = 1e-5; PRE = float(os.environ.get("PRE", 1.2))         # PRE: how far the cushion is squeezed when the cells sit on the front seat (mm)
def trace(j):
    q, v, p, b = j; r, tr = L.land(v, p, b - p, q, T=.25, dt=2e-5, trace=True); return np.array([t[3] for t in tr])
def ring(d, k):                                   # soft ring squeezed by d (mm): bends, and is solid after 1.7
    return 0. if d <= 0 else k * d + (400. * (d - 1.7) if d > 1.7 else 0.)
def run(opt, g, sp, cl, mu, E):
    """g(t) in g, >0 pushes the cells to the nose. Returns ms open, longest gap ms, mm left open at the end, peak force on the front end N"""
    k = 15. * E / 26.; fr = 2 * mu * (2 * cl + .26); n = len(g); x = v = 0.; op = run_ = best = 0; pk = 0.
    if opt == "lighter clamp along": fr /= 3
    HARD = 1500.                                  # N/mm, metal on plastic wall
    for a in g:
        f = M * 9.81 * a
        if opt in ("today", "lighter clamp along"): fe = sp + .8 * x + (HARD * (x - 2.1) if x > 2.1 else 0) if 1 else 0; re = HARD * -x if x < 0 else 0.; opened = x > .02
        elif opt == "ring at the nose end": fe = sp + .8 * x + ring(1.2 + x, k); re = HARD * -x if x < 0 else 0.; opened = x > .02
        elif opt == "soft pad behind the rear plate": fe = sp * (x > -1.5) + (HARD * x if x > 0 else 0.); re = ring(PRE - x, k * .6); opened = x > PRE
        elif opt == "turned round, no ring": fe = HARD * x if x > 0 else 0.; re = sp - .8 * x + (HARD * (-x - 2.1) if x < -2.1 else 0); opened = x < -.02
        else: fe = HARD * x if x > 0 else 0.; re = sp - .8 * x + ring(1.2 - x, k); opened = x < -.02     # turned round + ring
        fe = max(fe, 0.); re = max(re, 0.); dr = f - fe + re - (30. * v if abs(x) < .05 else 0)
        if abs(v) < 2e-3 and abs(dr) < fr: v = 0.
        else:
            s = np.sign(v) if abs(v) >= 2e-3 else np.sign(dr); v2 = v + (dr - s * fr) / M * DT; v = 0. if v * v2 < 0 and abs(dr) < fr else v2; x += v * DT * 1e3
        pk = max(pk, fe); 
        if opened: op += 1; run_ += 1; best = max(best, run_)
        else: run_ = 0
    left = max(0., x if opt in ("today", "lighter clamp along", "ring at the nose end") else (x - PRE if "pad" in opt else -x)); return op * DT * 1e3, best * DT * 1e3, left if left > .03 else 0., pk
OPT = ["today", "lighter clamp along", "ring at the nose end", "soft pad behind the rear plate", "turned round, no ring", "turned round + ring at the tail end"]
def job(a):
    i, opt, sp, cl, mu, E = a; return a, run(opt, G[i], sp, cl, mu, E)
if __name__ == "__main__":
    J = [(q, v, 47, b) for q in (.15, .5, 1.5) for v in (6.1, 7.3) for b in (48, 62, 78)]          # 18 of the 30, evenly spread
    with Pool(4) as p: T = p.map(trace, J)
    lau = -np.r_[np.linspace(0, 21, 500), np.full(3500, 21.), np.linspace(21, 0, 500), np.zeros(500)]        # 21 g for 45 ms, cells pushed to the tail
    G = []
    for g in T:                                   # 0.6 ms average (body not infinitely stiff), 60 ms window round the first hit, then the rest thinned
        g = np.convolve(g, np.ones(30) / 30, "same")[:3000]; G.append(np.r_[np.repeat(g, 2), np.zeros(1000)])
    G.append(lau)
    prm = [(1., 3., .6, 26.), (3., 6., .4, 26.), (3., 6., .6, 26.), (8., 6., .4, 26.), (8., 3., .2, 26.), (3., 6., .4, 10.), (3., 3., .2, 10.), (1., 3., .2, 10.), (3., 6., .4, 50.)]
    jobs = [(i, o, *q) for i in range(len(G)) for o in OPT for q in prm]
    with Pool(4) as p: R = p.map(job, jobs, chunksize=8)
    out = {}; print("%-36s | %-46s | %s" % ("", "18 landings x 9 guesses of the unknowns", "launch, 21 g, 9 guesses")); print("%-36s | %7s %12s %11s %12s | %7s %12s" % ("way", "opens", "longest ms", "stays off", "front end N", "opens", "longest ms"))
    for o in OPT:
        A = [r for a, r in R if a[1] == o and a[0] < len(G) - 1]; B = [r for a, r in R if a[1] == o and a[0] == len(G) - 1]
        d = out[o] = dict(landings=len(A), opens=sum(r[0] > .1 for r in A), longest_ms=round(max(r[1] for r in A), 1), stays_off=sum(r[2] > 0 for r in A), front_N=round(max(r[3] for r in A)), launch_opens=sum(r[0] > .1 for r in B), launch_longest_ms=round(max(r[1] for r in B), 1), launch_of=len(B))
        print("%-36s | %3d/%3d %12.1f %7d/%3d %12d | %3d/%2d %12.1f" % (o, d["opens"], d["landings"], d["longest_ms"], d["stays_off"], d["landings"], d["front_N"], d["launch_opens"], d["launch_of"], d["launch_longest_ms"]))
    print("peak braking of the cells in these landings: %.0f to %.0f g" % (min(g.max() for g in G[:-1]), max(g.max() for g in G[:-1])))
    json.dump(out, open("kedge/round11/checks/cells_compare.json", "w"), indent=1, default=float)
