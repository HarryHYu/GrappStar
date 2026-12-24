"""The one box at the front, played many times.  python play.py -> play.txt
CALCULATED with GUESSED spreads. Stick 0.6 kg and plough 1.1 kg are the sums for damp sand (../sums/predict.json), never measured. A pair is won with 0.1 kg or more."""
import numpy as np; g = np.random.default_rng(7); N = 1000; o = []
def play(n=6, stick=.6, ratio=1.8, sp=.3, step=.05, jerk=0, freeze=0, allfreeze=False, dry=False, know=0., N=N):
    if dry: stick, ratio = .07, 4.
    r = ratio*np.exp(g.normal(0, know, (N, 1))); b = np.exp(g.normal(0, .15, (N, n))); v = np.stack([stick*b*np.exp(g.normal(0, sp, (N, n))), stick*r*b*np.exp(g.normal(0, sp, (N, n)))], 2)
    for k, f in ((jerk, lambda s: g.uniform(1.3, 2., s)), (freeze, lambda s: g.uniform(.3, .9, s))):
        for _ in range(k): i, j = g.integers(0, n, N), g.integers(0, 2, N); v[np.arange(N), i, j] *= f(N)
    if allfreeze: v = v*g.uniform(.3, .9, v.shape)
    v = np.minimum(5, np.round(v/step)*step); d = v[:, :, 1]-v[:, :, 0]; P = (d >= .1-1e-9).sum(1); S = (d <= -.1+1e-9).sum(1); return P, S
def line(t, **k):
    P, S = play(**k); n = k.get("n", 6); L = {6: 6, 12: {12: 10, 11: 10, 10: 9, 9: 8, 8: 8, 7: 7, 6: 6}}[n]; need = np.full(len(P), 6) if n == 6 else np.array([L.get(x, 99) for x in P+S])
    o.append(f"{t:66s} plough clear {(P >= need).sum():4d}, stick clear {(S >= need).sum():3d}, not clear {((P < need) & (S < need)).sum():4d}; {n-1 if n == 6 else ''}{' of 6 for the plough %d;' % (P == 5).sum() if n == 6 else ''} six times '=' {(P+S == 0).sum() if n == 6 else 0}")
o.append("Out of 1000 lessons, six pairs, clear = 6 of 6:")
for sp in (.2, .3, .5): line(f"as calculated, one pull spreads {sp:.0%}", sp=sp)
line("no difference at all between the two", ratio=1.); line("plough only 1.2 times", ratio=1.2); line("plough 2.5 times", ratio=2.5); line("we do not know the plough well (times or divided by 1.6)", know=.47)
line("one pull is jerked (reads 1.3 to 2 times too much)", jerk=1); line("two pulls are jerked", jerk=2); line("the scale freezes once (shows 30 to 90 % of the pull)", freeze=1); line("the scale freezes every time", allfreeze=True)
line("sand too dry (stick 0.07, plough 0.3 kg)", dry=True); line("sand too dry, scale with steps of 0.2 kg", dry=True, step=.2); line("scale with steps of 0.2 kg", step=.2)
o.append("Two classes added up, 12 pairs, clear = 10 of 12 (9 of 10, 8 of 9 when some are '='):")
for sp in (.3, .5): line(f"as calculated, spreads {sp:.0%}", n=12, sp=sp)
line("no difference at all", n=12, ratio=1.); line("one jerk, one freeze", n=12, jerk=1, freeze=1)
print("\n".join(o)); open("play.txt", "w").write("\n".join(o)+"\n")
for name, a in (("quick, 2.6 minutes a pair", 2.6), ("as we expect, 3.2", 3.2), ("as the reader said, 4", 4.)):
    t = a*np.exp(g.normal(0, .2, (N, 6)))*np.exp(g.normal(0, .12, (N, 1))); t[:, 0] += 1.5; c = t.cumsum(1) <= 17; k = c.sum(1)
    m = f"Time (guessed), {name}, the first 1.5 more: pairs done in 17 minutes: 6 in {(k == 6).sum()} of 1000 lessons, 5 in {(k == 5).sum()}, 4 in {(k == 4).sum()}, 3 or fewer in {(k <= 3).sum()}"; print(m); open("play.txt", "a").write(m+"\n")
