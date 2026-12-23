"""Team C's large scoop (docs/next_version/anchor_c, third version, 121 g, 25 degrees) in MY fitted drag simulation, dry sand. python team_c.py part"""
import sys; from from_cad import *
# from their cad.py: blade 168 x 166 mm, 145.2 cm2, joined 40 mm from the rear, arm 225 mm, 4.5 mm thick, 26 falling to 11 mm high, 20 g at 0.86 of the length,
# bevelled front edge 0.4 mm (0.5 for wear), blade 65 g, arm and horn 36 g
def scoop_c(beta=25, eye=0.0, line=.6e-3, nose=.020):
    mt = nose*(.86*168-40)/128; rest = .0654+.0358+nose-mt+eye; xg = (.0654*27+.0358*80+eye*217)/(rest*225)
    return Anchor("team C", .168, .01452/.168, .0023, .225, .018, .0045, beta, rest, xg, 40/168, line, .06, .22, hp=0, wp=0, mt=mt)
def dry(a, D=1.2, starts=(.0005, .002), line0=3.5, flat=False):
    r = []
    for s in S["dry sand"]:
        for st in starts:
            if flat: b = np.radians(a.beta); r.append(run(a, s, D, .002, line0=line0, psi0=b, bury=.001-(a.aft*0+1)*a.Ls*np.sin(b)+st))
            else: r.append(run(a, s, D, .002, line0=line0, start=st))
    p = np.arange(r[0].shape[0])*.002; f = lambda v: f"{np.median(v):4.0f} ({np.quantile(v,.1):3.0f}-{np.quantile(v,.9):3.0f})"
    at = [x[299, 1] for x in r]; pk = [x[p >= .6, 1].max() for x in r]; T38 = [100*p[np.argmax(x[:, 1] >= 38)] if (x[:, 1] >= 38).any() else 999 for x in r]; T77 = [100*p[np.argmax(x[:, 1] >= 77)] if (x[:, 1] >= 77).any() else 999 for x in r]
    return f"at 60 cm {f(at)} N | highest 60-120 cm {f(pk)} N | way to 38 N {np.median(T38):3.0f} cm | to 77 N {np.median(T77):3.0f} cm | under 15 N at 60 cm {np.mean(np.array(at)<15)*100:3.0f} %"
def middle(eye=0.0):
    """their middle size, 0.8125 times the large one, 70 g"""
    k = .8125; a = scoop_c(eye=eye/k**3); return replace(a, Lf=a.Lf*k, wf=a.wf*k, tf=.0020, Ls=a.Ls*k, hs=a.hs*k, ts=.0041, m=a.m*k**3, mt=a.mt*k**3)
W, _ = anchor(head("wide"))
from check_drag import plough
J = [("team C as drawn", scoop_c(), {}), ("team C, 1 mm line", scoop_c(line=1e-3), {}), ("team C + 16 g at the eye", scoop_c(eye=.016), {}), ("team C, true angle 27", scoop_c(27), {}), ("team C, 30 deg", scoop_c(30), {}), ("team C, 34 deg", scoop_c(34), {}),
     ("team C, no coins", scoop_c(nose=.001), {}), ("team C, nose 5 mm deep", scoop_c(), dict(starts=(.005,))), ("team C, nose 15 mm deep", scoop_c(), dict(starts=(.015,))), ("team C, line 10 deg", scoop_c(), dict(line0=10)), ("team C, line 20 deg", scoop_c(), dict(line0=20)), ("team C, flat, eye in the air", scoop_c(), dict(flat=True)),
     ("my wide head", W, {}), ("my wide head, line 20 deg", W, dict(line0=20)), ("rival plough", plough, {}), ("team C MIDDLE size", middle(), {}), ("team C MIDDLE, 14 g at the eye", middle(.014), {}), ("my wide head at 32 deg", replace(W, beta=32), {})]
if __name__ == "__main__":
    for i, (n, a, k) in enumerate(J):
        if i % 4 == int(sys.argv[1]): print(f"{n:30}", dry(a, **k), flush=True)
