"""New hold of the 11.5 x 100 mm screw with the checked formula.  python new_numbers.py
hold = 1.1 x Brinch Hansen (x/ 1.25, from cases.py: 1.12 x/ 1.29 in soil that sticks and rubs, 1.08 x/ 1.12 in sand)  x thread factor 0.85 (0.7 to 1; a twisted bar held 0.54 to 0.92 of a pipe, our core
is 8.4 of 11.5 mm)  with the top 0 to 20 mm of soil lost (GUESSED: dry, cracked).  Dry sand x 1.2 more, as the thin pipes showed.
Stickiness: THE SAME drawn soil for depth and hold (soil_hardness/model.py: settled soil 3 to 40 kPa, middle 11; seven Danish fields measured 10 to 17). The first version drew half of the
soils anew for the hold, so that depth and hold stood on different soils; found by another team of this project. Soaked: half (tent stake study).
Depth reached: ../machine/holds.py, unchanged."""
import os, sys, math, json, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H+'/../machine', H+'/../../../../kedge/soil']; sys.dont_write_bytecode = True
import holds as Q; from holds import mo, go, lift, NAMES, ROV, EXTRA, STOP; from stick import stick; from multiprocessing import Pool
G = 9.81; OUT = .0115
def hold(L, c, ph, g, k, th, top, neck=True, wet=1.):
    """N. The top 'top' metres hold nothing, so the pull acts that much higher above a shorter stick"""
    e = (.006+.1-L if neck else .006)+top; D = L-top
    return 0. if D < .01 else k*th*stick(D, OUT, wet*c*1.0, ph, g, 'hansen', e, 30)+0.
def one(a):
    nm, taper, m, seed = a; r = np.random.default_rng(seed); o = []; S = [s for s, _ in mo.soils(nm, rng_q=mo.BOOKS[nm], N=60)]
    for w in (0, 1, 2):
        d = go((nm, taper, round(lift(m)*2/3, 2), STOP, .009, .3, w))[1]
        for s, q in zip(S, d):
            c = s['c']
            x = (c, s['phi'], s['g'], 1.1*math.exp(.22*r.standard_normal())*(1.2 if nm == 'dry sand' else 1), float(r.uniform(.7, 1)), float(r.uniform(0, .02))); L = q[0]/1e3
            o.append((q[0], hold(L, *x), hold(L, *x, neck=False), hold(.1, *x), hold(L, *x, wet=.5), *x))
    return a, np.array(o)
if __name__ == '__main__':
    J = [(nm, t, m, 5+i) for i, (nm, t, m) in enumerate((nm, t, m) for nm in NAMES for t in (48, 68) for m in ROV)]
    with Pool(4) as p: R = dict((k[:3], v) for k, v in p.map(one, J, chunksize=1))
    f = lambda v: '%3.0f (%.0f to %.0f)' % tuple(np.percentile(v, (50, 10, 90))); out = {}
    print('hold in N: middle (10 to 90 of 100 cases). neck = line at the head of the screw, as the machine pulls; ground = cord tied at the ground, as in the test sheet; last: soaked soil, neck')
    for nm in NAMES:
        for t in (48, 68):
            for m in ROV:
                v = R[nm, t, m]; need = [100*np.mean(v[:, 1] >= 1.5*s*(m+EXTRA)*G) for s in (.3, .5)]; out[f'{nm} {t} {m}'] = [float(np.percentile(v[:, i], q)) for i in (1, 2) for q in (10, 50, 90)]+[float(100*np.mean(v[:, 1] >= 25)), float(100*np.mean(v[:, 2] >= 25))]
                print(f"  {NAMES[nm]:20s} {'short' if t == 48 else 'long '} point {m} kg: {np.median(v[:, 0]):3.0f} mm deep | neck {f(v[:, 1])} | ground {f(v[:, 2])} | 25 N or more: neck {100*np.mean(v[:, 1] >= 25):3.0f} %, ground {100*np.mean(v[:, 2] >= 25):3.0f} % | 1.5 x need at wheel share 0.3 / 0.5: {need[0]:3.0f} / {need[1]:3.0f} % | soaked {f(v[:, 4])}")
    print('all the way in, 100 mm:', {NAMES[n]: f(R[n, 48, 3][:, 3]) for n in NAMES})
    q = np.vstack([R['settled loam', t, m] for t in (48, 68) for m in ROV]); w = q[q[:, 0] > 98]; print(f'settled soil, only the cases in which the motor gets it all the way in ({100*len(w)/len(q):.0f} of 100): {f(w[:, 2])} N, line at the ground; 25 N or more in {100*np.mean(w[:, 2] >= 25):.0f} of 100, 49 N or more in {100*np.mean(w[:, 2] >= 49):.0f}')
    json.dump(out, open(H+'/new_numbers.json', 'w'), indent=0)
    # which ONE garden measurement narrows the band most: settled soil, short point, 3 kg, line at the neck
    v = np.vstack([R['settled loam', 48, m] for m in ROV]); r = np.random.default_rng(3); v = np.repeat(v, 12, axis=0); n = len(v); h = np.maximum(v[:, 1], .5); L = v[:, 0]; z = lambda s: np.exp(s*r.standard_normal(n)); y = np.log(h)
    c, ph, g, k, th, top = v[:, 5:].T; peg = np.array([k0*stick(.1-t, .010, c0, p0, g0, 'hansen', .006+t, 20) for c0, p0, g0, k0, t in v[::12, [5, 6, 7, 8, 10]]]).repeat(12)
    obs = {'nothing': [np.ones(n)], 'pull the screw itself at the depth it reached, 3 times': [np.log(h*z(.3/3**.5))], 'pull a plain 10 mm stick, 10 cm deep, 3 times': [np.log(peg*z(.3/3**.5))], 'only read how deep the screw goes, 3 times': [np.log(L*z(.05))], 'stickiness of the soil by a shear tool, good to 30 %': [np.log(c*z(.3))], 'dig off the top 2 cm and look how loose it is': [top+.004*r.standard_normal(n)], 'stick pull and depth': [np.log(peg*z(.3/3**.5)), np.log(L*z(.05))]}
    print('\nBAND of the hold, settled soil, line at the neck: how many times the upper end (90) is above the lower end (10) after ONE measurement'); 
    for nm, X in obs.items():
        A = np.column_stack([np.ones(n)]+[q**j for q in X for j in (1, 2)]) if nm != 'nothing' else np.ones((n, 1)); e = y-A@np.linalg.lstsq(A, y, rcond=None)[0]; print(f'  {nm:58s} x {math.exp(np.percentile(e, 90)-np.percentile(e, 10)):.1f}')
