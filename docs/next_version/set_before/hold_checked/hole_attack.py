"""Attack on machine/deeper.py: "6 mm hole made first: 10 cm deep, 100 of 100 hold 1.5 kg".  The hold there uses soil as strong as before the hole.  Here: softened soil, the scatter of the formula, wall lost at the top.  python hole_attack.py > hole_attack.txt"""
import os, sys, math, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H+'/../machine'); sys.dont_write_bytecode = True
import holds as h, deeper as d; mo, G = h.mo, 9.81; r = np.random.default_rng(3)
D6 = [x for x, _ in [(i, 0) for i, v in enumerate(d.V) if v[0].startswith('hole 6')]][0]
for nm in ('settled loam', 'dug bed'):
    so = [s for s, _ in mo.soils(nm, rng_q=mo.BOOKS[nm], N=d.N)]; print(f"{h.NAMES[nm]}: cohesion, kPa (10 / 50 / 90)", np.percentile([s['c']/1e3 for s in so], (10, 50, 90)).round(1), ' left when kneaded', round(float(np.median([s['rem'] for s in so])), 2))
    L = np.concatenate([[x[0] for x in d.go((nm, D6, .9*G, w))[1]] for w in (0, 1)])/1e3; S = so+so
    for t, soft, lose, sc in (('as in deeper.py', 1, 0, 0), ('+ scatter of the formula (0.22)', 1, 0, .22), ('soil keeps 0.7 of its stickiness', .7, 0, .22), ('soil keeps 0.5', .5, 0, .22), ('soil keeps 0.3', .3, 0, .22), ('0.5, and the top 1 cm carries nothing', .5, .01, .22), ('0.3, and the top 2 cm carries nothing', .3, .02, .22)):
        o = []
        for l, s in zip(L, S): l2 = l-lose; e = .006+(.1-l)+lose; lev = (math.hypot(l2+2*e, l2)-(l2+2*e))/((math.sqrt(2)-1)*l2); o.append(h.FIT*float(h.stick(l2, .0115, s['c']*soft, s['phi'], s['g'], 'hansen'))*lev*math.exp(sc*r.standard_normal())/G)
        o = np.array(o); print(f"  {t:42s} middle {np.median(o):4.1f} kg | holds 1.5 kg {100*np.mean(o >= 1.5):3.0f}, 1.8 kg {100*np.mean(o >= 1.8):3.0f}, 2.5 kg {100*np.mean(o >= 2.5):3.0f} of 100 | with a stone in 1 of 5 holes, 2.5 kg {80*np.mean(o >= 2.5):3.0f}")
