"""How far can the old "laid by hand it holds in 86 to 100 of 100" fall with inputs that are still fair?   python how_sure.py > how_sure.txt, how_sure.json     CALCULATED, tip3d.py
The 140 g scoop, 100 sands, 50 cm of pulling, up to 5 degrees off straight, as in holds.py. One input changed at a time, then several together.
Holds = the nose is under (more than a third of the blade) and the line carries at least half of what the straight scoop carries in the middle in the same kind of sand with the old inputs (fixed, so that a change can not move its own goal)."""
import json, os, sys, time; sys.dont_write_bytecode = True
from thrown import *
KIND = ("stirred", "skin x0.4", "skin x1.0"); B1 = {}
#        roll: degrees off straight at most, edge: mm, firm: strength of the sand x, skin: hardness against the edge x, mu: added friction, pitch: weight left out, slow: cm/s
CH = {"as on the page": {}, "laid up to 10 degrees off": dict(roll=10), "laid up to 15 degrees off": dict(roll=15), "edge 0.4 mm (blobs, worn)": dict(edge=.4), "edge 0.5 mm (old file)": dict(edge=.5),
      "sand 1.5 times as firm": dict(firm=1.5), "sand twice as firm (not loosened)": dict(firm=2.), "surface twice as hard for the edge": dict(skin=2.), "half as firm": dict(firm=.5),
      "more friction, 0.45 to 0.65": dict(mu=.1), "less friction, 0.25 to 0.45": dict(mu=-.1), "10 g less weight at the nose": dict(nose=.01), "pulled at 5 cm/s": dict(U=.05, dt=.008), "pressing down twice as strong": dict(shape=2.), "nose pressed 20 mm in": dict(sink=.02), "nose pressed 30 mm in": dict(sink=.03),
      "TOGETHER: 10 degrees, edge 0.4": dict(roll=10, edge=.4), "TOGETHER: 10 degrees, 1.5 times as firm": dict(roll=10, firm=1.5), "TOGETHER: 10 degrees, edge 0.4, 1.5 times as firm": dict(roll=10, edge=.4, firm=1.5),
      "TOGETHER, the same, 120 g of coins on the blade": dict(roll=10, edge=.4, firm=1.5, coins=1), "TOGETHER, the same, nose pressed 30 mm in": dict(roll=10, edge=.4, firm=1.5, sink=.03)}


def job(a):
    ch, k, kind = a; q = dict(CH[ch]); key = (q.pop("edge", .32), q.pop("nose", None), q.pop("coins", 0))
    if key not in B1: B1[key] = body(SC.par(.8125, edge=key[0], **({"nose_g": key[1]} if key[1] else {})), extra=((120., (75., 0, 5.)),) if key[2] else ())
    so, cut, st, mu = sand(k, kind); firm = q.pop("firm", 1.); h = q.pop("skin", 1.); m = mu + q.pop("mu", 0.); r = q.pop("roll", 5); so = (*so[:3], so[3] * h * firm, so[4] * h * firm, so[5]); b = B1[key]
    l, _, _ = go(b, so, np.random.default_rng(k).uniform(-r, r), k=st * firm, cut=cut, mu=m, way=.5, **q); return l[-25:, 1].mean(), l[-25:, 3].mean() / b["L"], l[:, 5].max()


if __name__ == "__main__":
    o = {}; goal = {}; t0 = time.time(); print("holds, of 100: stirred / a skin, counted 0.4 / a skin, counted in full")
    with Pool(4) as p:
        for ch in CH:
            v = []
            for kind in KIND:
                r = np.array(p.map(job, [(ch, k, kind) for k in range(N)], chunksize=5)); goal.setdefault(kind, .5 * np.median(r[:, 0])); v.append(int(round(100 * np.mean((r[:, 0] >= goal[kind]) & (r[:, 1] > 1 / 3)))))
            o[ch] = v; print(f"   {ch:52s} {v[0]:3d} / {v[1]:3d} / {v[2]:3d}", flush=True)
    json.dump(o, open(H + "/how_sure.json", "w"), indent=1); print(f"{time.time() - t0:.0f} s", file=sys.stderr)
