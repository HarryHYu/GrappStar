"""Does the scoop bite?  The strict sum (with_wedge.py, WMODE 2) set right by the one thing that was MEASURED: the thrown plough of others went under in 20 of 20 pulls in dry, unprepared beach sand.   python bite.py > bite.txt   (about 5 minutes)
`edge` = share of the hardness that the front edge really meets.  Slides = never 5 N in 66 cm (plough: never 15 N in 60 cm). keel = 0: the real rib is in as a wedge, the blunt rib of the blind sum must be out, as in edge_check.py."""
import os; os.environ['WMODE'] = '2'
import numpy as np, with_wedge as w, json; from multiprocessing import Pool
N = 60
def slides(p, sc, soil, k, lim=5., way=.66): z = {**w.BASE, 'edge': k, 'keel': 0.}; L = np.array([a[0] for a in w.batch(p, tuple(sc), soil, z, False)]); i = int(round(way / w.DT)) - 1; return int(round(100 * np.mean(L[:, :i + 1, 0].max(1) < lim))), float(np.median(L[:, i, 0]))
def var(nm, edge=.3, more=0., end=0., ang=None, W=1., L=1.):
    s = list(w.SC[nm]); s[4] = edge / 1e3; s[10] += (more + end) / 1e3; s[11] += more / 1e3; s[12] += end / 1e3; s[1] *= W
    if ang: s[13] = ang * w.R
    return s
if __name__ == '__main__':
    w.one((w.SC['light 104 g'], w.soils('dry sand', 1)[0], w.BASE, False, .01)); S = w.soils('dry sand', N); D = w.soils('damp sand', N); l, m, r = list(w.SC)[:3]; out = {}
    with Pool(4) as p:
        print('1. THE PLOUGH, 250 g: slides in x of 100 dry sands. MEASURED: 0 of 20'); K = (1., .7, .5, .35, .25, .15)
        for e in (.5, 1., 1.5, 2.):
            s = list(w.SC[r]); s[4] = e / 1e3; q = [slides(p, s, S, k, 15., .6)[0] for k in K]; out[f'plough {e}'] = q; print(f'  front edge {e} mm (nobody told us), edge meets {K} of the hardness: {q}', flush=True)
        print('\n2. OUR SCOOPS with the same shares: slides in x of 100')
        for nm in (l, m):
            for e in (.3, .5): q = [slides(p, var(nm, e), S, k)[0] for k in K]; out[f'{nm} {e}'] = q; print(f'  {nm}, edge {e} mm: {q}', flush=True)
        print('\n3. WHAT HELPS, dry sand: slides, hold after 66 cm. Strict (1) and half (0.5)')
        for nm in (l, m):
            for t, a in (('as printed, 0.5 mm', {}), ('+ 10 g at the nose', dict(more=10)), ('+ 25 g at the nose', dict(more=25)), ('+ 50 g at the nose', dict(more=50)), ('+ 100 g at the nose', dict(more=100)), ('+ 25 g at the line end', dict(end=25)), ('24 degrees', dict(ang=24)), ('32 degrees', dict(ang=32)), ('37 degrees', dict(ang=37)), ('blade 30 % narrower', dict(W=.7)), ('edge filed to 0.3 mm', dict(edge=.3))):
                q = [slides(p, var(nm, **{'edge': .5, **a}), S, k) for k in (1., .5)]; out[f'{nm} {t}'] = q; print(f'  {nm:13s} {t:24s} strict {q[0][0]:3d} ({q[0][1]:.0f} N)   half {q[1][0]:3d} ({q[1][1]:.0f} N)', flush=True)
        print('\n4. DAMP SAND')
        for nm in (l, m):
            for t, a in (('0.5 mm', dict(edge=.5)), ('0.3 mm', {}), ('0.3 mm + 50 g nose', dict(more=50))): q = [slides(p, var(nm, **a), D, k) for k in (1., .5)]; out[f'damp {nm} {t}'] = q; print(f'  {nm:13s} {t:20s} strict {q[0][0]:3d}   half {q[1][0]:3d}', flush=True)
    json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'bite.json'), 'w'), indent=0)
