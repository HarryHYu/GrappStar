"""How thin must the front edge be?  And the measured plough of others again.  Real wedge, harsh pressure (with_wedge.py, WMODE 2).  python edge_check.py > edge_check.txt"""
import os; os.environ['WMODE'] = '2'
import numpy as np, with_wedge as w; from multiprocessing import Pool
if __name__ == '__main__':
    w.one((w.SC['light 104 g'], w.soils('dry sand', 1)[0], w.BASE, False, .01)); z = {**w.BASE, 'keel': 0.}; i = int(round(.66/w.DT))-1
    with Pool(4) as p:
        for nm in list(w.SC)[:2]:
            for e in (.2, .3, .4, .5, .7):
                s = list(w.SC[nm]); s[4] = e/1e3; L = np.array([a[0] for a in w.batch(p, tuple(s), w.soils('dry sand', 100), z, False)]); print(f'  {nm}, edge {e} mm: slides (never 5 N) {(L[:,:,0].max(1) < 5).sum()} of 100, after 66 cm {w.m3(L[:, i, 0])}', flush=True)
        w.WMODE = 0.
    os.environ['WMODE'] = '0'
