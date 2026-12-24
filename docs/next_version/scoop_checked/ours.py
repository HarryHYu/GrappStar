"""Our two old drag sums (C: teams' ../anchor_c, A: ../anchor_a, joined in ../one_scoop) asked the questions of SCOOP_IN_WORDS.md.  python ours.py > ours.txt"""
import os, sys, copy; H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H+'/../light_launcher/round2'); sys.dont_write_bytecode = True
from way import *; from smallest import geo
CM = (.2, .4, .66, 1.2); MID = {**geo(.8125)[0]}
def job(x):
    sim, p, i, e, nm = x; q = {a: v for a, v in {**p, 'edge': e}.items() if a != 'k'}
    if sim == 'C':
        a = modC(**q); S = soilC(nm, i); r = design.pull(a, S, 1.2, start=simC.on_ground(a), stop=150.); T, w = np.asarray(r['T']), np.asarray(r['pull']); up = []
        k = min(int(.66/.0015), len(T)-1); st = (-r['depth'][k], np.radians(r['shank'][k]), np.radians(r['fluke'][k]))
        for g in (0, 5, 10, 20): b = copy.copy(a); b.line_d = 0.; y = simC.simulate(b, S, .3, start=st, dist=-1., height=np.radians(g), step=.001, stop=150.); up.append(float(np.max(y['T'])))
    else: r = simA.run(modA(**q), SOILA[nm][i], 1.2, .002, line0=3.5, start=.002); T, w = r[:, 1], r[:, 0]; up = [np.nan]*4
    return [T[w <= c].max(initial=0) for c in CM]+[T[w >= .6].max(initial=0)]+up
if __name__ == '__main__':
    p7, _ = var(.7, 'keel 1.5 x')
    with Pool(4) as pool:
        for nm in ('dry sand', 'damp sand', 'dug bed'):
            for name, p in (('104 g', p7), ('141 g', MID)):
                for sim, n in (('C', 80), ('A', len(SOILA[nm]))):
                    R = np.minimum(np.array(pool.map(job, [(sim, dict(p), i, .0003, nm) for i in range(n)], chunksize=2)), 150.); f = lambda v: '%.0f (%.0f to %.0f)' % tuple(np.percentile(v, (50, 10, 90)))
                    print(f'{nm:9s} {name} sum {sim}: highest so far 20 / 40 / 66 / 120 cm: '+' | '.join(f(R[:, k]) for k in range(4))+f' | never 5 N: {100*np.mean(R[:, 3] < 5):.0f} %'+('' if sim == 'A' else ' | after 66 cm, line 0 / 5 / 10 / 20 deg up: '+' / '.join(f'{np.median(R[:, 5+k]):.0f}' for k in range(4))+' N, share left '+' / '.join('%.2f' % np.median((R[:, 5+k]/np.maximum(R[:, 5], .1))[R[:, 2] > 5]) for k in range(1, 4))), flush=True)
