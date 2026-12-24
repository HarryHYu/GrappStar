"""Where do the coins go, how many, and how sharp must the edge be?  And the light scoop with the same strict count.   python coins.py coins|edge|light|uneven|fall|edge_fall|light_fall > coins_....txt     CALCULATED, tip3d.py
100 sands, 50 cm of pulling. Holds = as in how_sure.py: nose under, and at least half of what the straight scoop of the same size carries in the middle with the old inputs.
Three kinds of sand: loosened / a skin, kind count / a skin, strict count.   Coins: grams on the left and on the right of the arm, their middle x mm in front of the rear edge.   What the sand does when it meets the coins is not in the sum."""
import sys; from thrown import *
KIND = ("stirred", "skin x0.4", "skin x1.0"); GOOD = dict(); BAD = dict(roll=10, edge=.4, firm=1.5)


def tray(x, left, right): return ((left, (x, 38., 2.5)), (right, (x, -38., 2.5)))


BASE = (.8125, (), None); T = {"coins": [], "edge": [], "light": []}
for nm, ex, nose in (("no coins", (), None), ("60 g, middle of the blade, 75 mm", tray(75, 30, 30), None), ("120 g, middle of the blade, 75 mm", tray(75, 60, 60), None), ("120 g, 55 mm", tray(55, 60, 60), None), ("120 g against the rear bar, 38 mm", tray(38, 60, 60), None),
                     ("80 g against the rear bar", tray(38, 40, 40), None), ("120 g there, 70 left and 50 right", tray(38, 70, 50), None), ("40 g more at the nose instead", (), 50.)):
    for w, q in (("as on the page", GOOD), ("edge 0.4", dict(edge=.4)), ("all three bad", BAD)): T["coins"].append((f"{nm} | {w}", .8125, ex, nose, q))
for e in (.25, .28, .32, .36, .40): T["edge"] += [(f"140 g, edge {e:.2f} mm", .8125, (), None, dict(edge=e)), (f"140 g, edge {e:.2f} mm, 120 g of coins at the rear bar", .8125, tray(38, 60, 60), None, dict(edge=e))]
T["uneven"] = [(f"120 g at the rear bar, {60 + d} left and {60 - d} right | {w}", .8125, tray(38, 60 + d, 60 - d), None, q) for d in (2, 5) for w, q in (("as on the page", GOOD), ("edge 0.4", dict(edge=.4)), ("all three bad", BAD))]
k = .70 / .8125
for w, q in (("as on the page", GOOD), ("edge 0.4", dict(edge=.4)), ("sand 1.5 times as firm", dict(firm=1.5)), ("up to 10 degrees off", dict(roll=10)), ("more friction", dict(mu=.1)), ("all three bad", BAD)):
    T["light"] += [(f"104 g | {w}", .70, (), None, q), (f"104 g + 80 g of coins at the rear bar | {w}", .70, tray(38 * k, 40, 40), None, q)]
# rest: seconds between setting it down and the first pull. With coins the scoop falls back in about half a second (../scoop_grains/FALL_BACK.md found it): .2 s, as in the runs above, is in the middle of the fall. So here both ends: held until the cord is tight, and let go
HELD, GO = dict(rest=.002), dict(rest=3.); NAMES = (("no coins", ()), ("60 g, middle of the blade", tray(75, 30, 30)), ("120 g, middle of the blade", tray(75, 60, 60)), ("80 g against the rear bar", tray(38, 40, 40)), ("120 g against the rear bar", tray(38, 60, 60)), ("the same, 62 left and 58 right", tray(38, 62, 58)), ("the same, 65 left and 55 right", tray(38, 65, 55)), ("the same, 70 left and 50 right", tray(38, 70, 50)))
T["fall"] = [(f"{nm} | {w} | {how}", .8125, ex, None, {**q, **h}) for nm, ex in NAMES + (("40 g more at the nose instead", None),) for w, q in (("edge 0.4", dict(edge=.4)), ("all three bad", BAD)) for how, h in (("held", HELD), ("let go", GO))]
T["fall"] = [(a, s_, (), 50., q) if ex is None else (a, s_, ex, n_, q) for a, s_, ex, n_, q in T["fall"]] + [(f"{nm} | as on the page | let go", .8125, ex, None, GO) for nm, ex in NAMES]
T["edge_fall"] = [(f"{a} | let go", s_, ex, n_, {**q, **GO}) for a, s_, ex, n_, q in T["edge"]]; T["light_fall"] = [(f"{a} | {how}", s_, ex, n_, {**q, **h}) for a, s_, ex, n_, q in T["light"] if "80 g" in a for how, h in (("held", HELD), ("let go", GO))]
B3 = {}


def job(a):
    s, ex, nose, q, k, kind = a; q = dict(q); e = q.pop("edge", .32); key = (s, ex, nose, e)
    if key not in B3: B3[key] = body(SC.par(s, edge=e, keelx=1.5 if s < .8 else 1., **({"nose_g": nose} if nose else {})), extra=ex)
    so, cut, st, mu = sand(k, kind); f = q.pop("firm", 1.); r = q.pop("roll", 5); rest = q.pop("rest", .2); m = mu + q.pop("mu", 0.); b = B3[key]
    l, _, _ = go(b, (*so[:3], so[3] * f, so[4] * f, so[5]), np.random.default_rng(k).uniform(-r, r), k=st * f, cut=cut, mu=m, way=.5, rest=rest); return l[-25:, 1].mean(), l[-25:, 3].mean() / b["L"]


if __name__ == "__main__":
    w = sys.argv[1]; goal = {}; print("holds, of 100: loosened / skin, kind count / skin, strict count | middle pull against no coins, loosened")
    with Pool(4) as p:
        run = lambda s, ex, nose, q, kind: np.array(p.map(job, [(s, ex, nose, q, k, kind) for k in range(N)], chunksize=5)); s = T[w][0][1]
        for kind in KIND: goal[kind] = np.median(run(s, (), None, {}, kind)[:, 0])
        for nm, s, ex, nose, q in T[w]:
            R_ = [run(s, ex, nose, q, kind) for kind in KIND]; v = [round(100 * np.mean((r[:, 0] >= .5 * max(goal[kind], .25 * goal["stirred"])) & (r[:, 1] > 1 / 3))) for r, kind in zip(R_, KIND)]
            print(f"   {nm:62s} {v[0]:3d} / {v[1]:3d} / {v[2]:3d} | {np.median(R_[0][:, 0]) / goal['stirred']:.2f}", flush=True)
