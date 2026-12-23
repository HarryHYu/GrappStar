"""Table 2 of HARDNESS.md: the five soils with my old guessed hardness and with the hardness from the literature. Run: python books.py (about a minute)"""
from model import *
from multiprocessing import Pool
P2 = lambda v: "%.1f (%.1f to %.1f)" % tuple(np.percentile(v, (50, 10, 90)))
def line(nm, r):
    P = lambda v: "%.0f (%.0f to %.0f)" % tuple(np.percentile(v, (50, 10, 90)))
    print(f"{nm:13s} q {np.percentile(r['q'],10):.2f}/{np.median(r['q']):.2f}/{np.percentile(r['q'],90):.2f} MPa")
    for kind, t in ((0, "strict"), (1, "kind  ")):
        d = r["dart"]; f = r["fork"][kind]
        print(f"   {t} dart both drills in: slack {share(d['slack',kind])} %, 200 g {share(d['200 g',kind])} %, 300 g {share(d['300 g',kind])} % (stopped by turning force {share(d['300 g',kind],'turning force')} %), middle way in {1e3*np.median([x[0] for x in d['300 g',kind]]):.0f} mm, usable pull {P(r['dart_N',kind])}"
              f" | fork lands {1e3*np.median([x[0] for x in f]):.0f} mm, in {share(f)} % (turning force {share(f,'turning force')} %; without hammer in {share(r['fork','plain',kind])} %), middle {1e3*np.median([x[1] for x in f]):.0f} mm, hold {P(r['fork_N',kind])} | hand screw feeds from {np.median(r['hand'][kind]):.0f} mm, share from 90 mm {100*np.mean(np.array(r['hand'][kind])<=90):.0f} %")
    print("   push one of today's drills needs, N (it has 0.2 slack, 1.15 at 200 g, 1.6 at 300 g): strict " + P2(r["need"][0]) + ", kind " + P2(r["need"][1]))
    print(f"   dart, if on the stops: {P(r['dart_full'])} N")
if __name__ == "__main__":
    jobs = [(nm, dict(rng_q=Q[nm], top=top), 60, tie) for Q, tie, top in ((GUESS, False, 1.), (BOOKS, True, .5), (BOOKS, False, .5)) for nm in SOILS]
    with Pool() as p: R_ = p.map(job, jobs, chunksize=1)
    for i, t in enumerate(("OLD GUESS of anchor_b", "BOOKS, hard soil also stickier", "BOOKS, cohesion as before")):
        print("\n== " + t)
        for nm, r in R_[5 * i:5 * i + 5]: line(nm, r)
    print("\n== which hardness lets them in? share of soils in %, strict / kind; hard soil also stickier. Beds and loam: same hardness from the top down. Sand: the value at 100 mm depth")
    qs = (.05, .1, .15, .2, .3, .4, .6, .8, 1.2, 1.7, 2.5); jobs = [(nm, dict(rng_q=(q, q * 1.0001), top=1.), 40, True) for nm in ("dug bed", "settled loam", "dry sand", "damp sand") for q in qs if not (nm.endswith("sand") and q in (.15, .3, .8, 2.5))]
    with Pool() as p: R_ = p.map(job, jobs, chunksize=1)
    for (nm, a, *_), (_, r) in zip(jobs, R_): q = a["rng_q"][0]; print(f"   {nm:13s} {q:.2f} MPa = {q/.780:.2f} kg on a 4 mm rod, {q/.195:.2f} kg on 8 mm: dart 300 g {share(r['dart']['300 g',0])}/{share(r['dart']['300 g',1])}, fork no hammer {share(r['fork','plain',0])}/{share(r['fork','plain',1])}, fork {share(r['fork'][0])}/{share(r['fork'][1])} (deeper than 60 mm {100*np.mean([x[1]>.06 for x in r['fork'][0]]):.0f}/{100*np.mean([x[1]>.06 for x in r['fork'][1]]):.0f}, hold {np.median(r['fork_N',0]):.0f}/{np.median(r['fork_N',1]):.0f} N), hand screw from 90 mm {100*np.mean(np.array(r['hand'][0])<=90):.0f}/{100*np.mean(np.array(r['hand'][1])<=90):.0f}; push one drill needs {np.median(r['need'][0]):.1f}/{np.median(r['need'][1]):.1f} N")
