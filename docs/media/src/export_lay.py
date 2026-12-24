"""How the scoop moves in the film s_lay_scoop: laid down and let go, then laid down again, drawn 10 cm by hand and pulled.  Writes data/lay_scoop.npz
    python export_lay.py [sand=N]        (Python packages: docs/next_version/anchor_c/requirements.txt)
The same sum as docs/next_version/scoop_grains/fall_back.py (scoop_tips/tip3d.py, 140 g scoop with 120 g of coins at the rear bar, loosened dry sand), which writes down the whole pose at every step.
"fall": nobody holds it for 1.5 s. "pull": held, 10 cm drawn by a hand half a metre in front and 5 cm high, then pulled from 2 m away, hand 1 cm high, 20 cm/s.
In "hand" a finger on the line end keeps it from rising (a soft stop, new here; fall_back.py leaves the finger out). Taken is the middle one of the 100 sands by its pull at the end. Frame: x = the way of the pull, z up, metres, ground at 0. CALCULATED, nothing tried."""
import os, sys, inspect
HERE = os.path.dirname(os.path.abspath(__file__)); NV = os.path.join(HERE, "..", "..", "next_version"); TIPS = os.path.join(NV, "scoop_tips"); sys.path.insert(0, TIPS); sys.dont_write_bytecode = True
OPT = dict(a.split("=", 1) for a in sys.argv[1:] if "=" in a); sys.argv = sys.argv[:1]
import numpy as np, tip3d
from numba import njit
src = open(os.path.join(TIPS, "tip3d.py")).read(); a = src.index("@njit(cache=True)\ndef res("); b = src.index("def body("); q = src[a:b]
for x, y in (("def res(", "def res_f("), ("    o[:3] = F[:3]-M", "    P = .5*(X2[2]+r[2]-sp[10]); P = sp[9]*(P+math.sqrt(P*P+1e-9)); F[2] -= P; F[3] -= r[1]*P; F[4] += r[0]*P; sp[11] = P\n    o[:3] = F[:3]-M"), ("def pull(", "def pull_p(HZ, "), ("e[1], .01, 9.", "e[1], HZ, 9."), ("(e[2]-.01)**2", "(e[2]-HZ)**2"), ("np.zeros((n0+n, 6))", "np.zeros((n0+n, 19))"), ("log[i, 5] = b\n", "log[i, 5] = b; log[i, 6:9] = X; log[i, 9:12] = R[0]; log[i, 12:15] = R[1]; log[i, 15:18] = R[2]; log[i, 18] = sp[11]\n")):
    assert q.count(x) == 1, x; q = q.replace(x, y)
q = q.replace("@njit(cache=True)", "@njit").replace("T = res(", "T = res_f(").replace("T2 = res(", "T2 = res_f(").replace("; res(y2,", "; res_f(y2,"); assert "= res(" not in q
exec(compile(q, "tip3d with the pose", "exec"), tip3d.__dict__)
from coins import *
DT = .002


def run(b, k):
    so, cut, st, mu = sand(k, "stirred"); sp = np.array([st, so[0], .5, mu, so[3], so[4], cut, 1., 0., 0., 9., 0.]); A = (b["C"], b["N"], b["A"], b["E"], b["EN"]); T = (b["eye"], b["M"], b["IB"], sp, DT, .2)
    X, R = start(b, 0., .001); fall = tip3d.pull_p(.01, *A, X, R, *T, int(1.5 / DT), 1, 2., b["tip"])[0]
    X, R = start(b, 0., .001); F = sp.copy(); F[9] = 3000.; F[10] = (X + R @ b["eye"])[2]          # the finger: a soft stop on top of the line end, it only pushes down
    hand, X1, R1 = tip3d.pull_p(.05, *A, X, R, b["eye"], b["M"], b["IB"], F, DT, .2, 0, int(.10 / .2 / DT), .5, b["tip"]); rope = tip3d.pull_p(.01, *A, X1, R1, *T, 0, int(.40 / .2 / DT), 2., b["tip"])[0]; return fall, hand, rope


if __name__ == "__main__":
    b = body(SC.par(.8125, edge=.32), extra=tray(38, 60, 60)); G_ = [run(b, k) for k in range(100)]; end = np.array([g[2][-25:, 1].mean() for g in G_]); deep = np.array([g[2][-25:, 3].mean() for g in G_])
    k = int(OPT.get("sand", np.argsort(end)[50])); f, h, r = G_[k]; print(f"sand {k}: pull at the end {end[k]:.0f} N (all: {np.percentile(end, 10):.0f} to {np.percentile(end, 90):.0f}), nose {deep[k]*1e3:.0f} mm deep (all: {np.percentile(deep, 10)*1e3:.0f} to {np.percentile(deep, 90)*1e3:.0f})")
    tilt = lambda l: np.degrees(np.arctan2(l[:, 15], l[:, 9])); up = lambda l, t: l[min(len(l) - 1, int(t / DT))]
    for nm, l in (("fall", f), ("hand", h), ("rope", r)): print(nm); [print(f"   {t:4.2f} s  tilt {tilt(l)[min(len(l)-1, int(t/DT))]:6.1f}  nose {up(l, t)[3]*1e3:5.1f} mm deep  line end {up(l, t)[4]*1e3:5.1f} mm high  middle at {up(l, t)[6]*1e3:6.1f}  roll {up(l, t)[2]:5.1f}  pull {up(l, t)[1]:5.1f} N  finger {up(l, t)[18] / 9.81 * 1000:4.0f} g  error {up(l, t)[5]:.0e}") for t in (0, .05, .1, .2, .3, .4, .5, .75, 1., 1.25, 1.49, 2.)[:12 if nm == "rope" else 11 if nm == "fall" else 8]]
    np.savez_compressed(os.path.join(HERE, "data", "lay_scoop.npz"), dt=DT, com=b["com"], eye=b["eye"], tip=b["tip"], fall=f.astype(np.float32), hand=h.astype(np.float32), rope=r.astype(np.float32), sand=k)
