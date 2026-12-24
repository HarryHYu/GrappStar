"""One place after another: how deep the 10 cm screw gets and what it holds there, on ONE drawn soil for the rover's machine, the hand test and the ten screws.  python places.py  -> places.npz
New against set_before/hold_checked/new_numbers.py: turning leaves the push that others MEASURED, R = c + (1 - c)/(1 + k u) (drill_bite/turning/TURNING.md), moist loam c 0.13 to 0.50, k 0.3 to 1.1.
u = surface speed of the core / speed down = 3.14 x core / 8 mm for each turn. The kind way (push shrinks to nothing) is refuted there and is out. Two ways are left: how the thread pulls (first team, second team).
Hold: 1.1 x high formula x thread x top as in hold_checked, never more than 49 N (plastic). Machine: public first drawing, line at the screw's neck. Tests: cord tied at the ground, as the sheet says."""
import os, sys, math, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H+'/../set_before/hold_checked', H+'/../set_before/machine', H+'/../../../kedge/soil']; sys.dont_write_bytecode = True
import holds as Q; from new_numbers import hold, mo; from multiprocessing import Pool
G = 9.81; WB = {2: .20, 3: .24, 5: .30, 10: .40, 20: .50}; Q.ROV.update(WB); PLA = 49.
def deep(so, sh, Pmax, Tmax, feed, way, c0, k0, part, turn=None):
    """mm reached and why it stopped"""
    s = mo._s; L = .002; tau0 = .8*so['c']*so['rem']; tp = math.tan(math.radians(so['phi'])); Rl = lambda d: turn if turn is not None else c0+(1-c0)/(1+k0*math.pi*d*1e3/8)
    while L < .1-1e-6:
        m = s <= L; z = L-s[m]; c, D = sh['core'][m], sh['out'][m]; qz = mo.q_at(so, z)
        if way == 0:
            tau = so['rem']*.8*so['c']+so['g']*z*tp*(.5 if so['sand'] else .6); dA = np.diff(np.r_[0, np.maximum.accumulate(c)])*c*math.pi/2; k = D > 0
            need = float((qz*dA*Rl(c)).sum())+(float(mo.q_at(so, float(np.mean(z[k]))))*float((D[k]-c[k]).max(initial=0))/2*.0012*(1 if turn is not None else Rl(OUT)) if k.any() else 0.)
            grip = float((tau*math.pi*D*.5e-3).sum()); T = float((tau*math.pi*np.where(k, D, .5*c)**2/2*.5e-3).sum())
        else:
            tau = tau0+so['g']*z*tp*.6; dA = np.diff(np.r_[0, np.maximum.accumulate(c)])*np.maximum.accumulate(c)*math.pi/2
            need = float((qz*dA*Rl(c)).sum()); grip = float((tau*math.pi*D*np.clip(part+(1-part)*z/.05, part, 1)*.5e-3).sum()); T = float((tau*math.pi*D**2/2*.5e-3).sum())
        P = max(0., need-grip)
        if P > Pmax: return L*1e3, 0
        if T+(Q.feed(P, .009, .3) if feed else .25*2.6e-3*Pmax) > Tmax: return L*1e3, 1
        L += .002
    return 100., 2
OUT = .0115
def one(a):
    seed, nm, ck, kk = a; r = np.random.default_rng(seed); lu = lambda b: math.exp(r.uniform(math.log(b[0]), math.log(b[1]))); o = []
    for so, _ in mo.soils(nm, rng_q=mo.BOOKS[nm], N=60, seed=seed):
        for way in (0, 1):
            c0, k0, part = lu(ck), lu(kk), .15+.45*r.uniform(); x = (so['c'], so['phi'], so['g'], 1.1*math.exp(.22*r.standard_normal()), float(r.uniform(.7, 1)), float(r.uniform(0, .02))); row = [so['c'], so['q'], c0, way]
            for taper in (48, 68):
                sh = Q.shp(taper)
                for m in WB: d, w = deep(so, sh, Q.lift(m)*2/3, Q.STOP, True, way, c0, k0, part); row += [d, w, min(PLA, hold(d/1e3, *x))]                       # the rover's machine
                for P, T in ((14.7, .5), (9.0, .5), (15.8, Q.STOP)): d, w = deep(so, sh, P, T, False, way, c0, k0, part); row += [d, w, min(PLA, hold(d/1e3, *x, neck=False))]   # hand 1.5 kg, hand 0.9 kg, ten screws
            for taper in (48, 68): sh = Q.shp(taper); d, w = deep(so, sh, 5.9, .5, False, way, c0, k0, part); row += [d, w, min(PLA, hold(d/1e3, *x, neck=False))]   # hand 0.6 kg = a 2 kg rover, added at the end so that nothing else moves
            o.append(row)
    return o
def table(n=24, nm='settled loam', ck=(.13, .5), kk=(.3, 1.1)):
    with Pool(4) as p: return np.array(sum(p.map(one, [(100+i, nm, ck, kk) for i in range(n)], chunksize=1), []))
COL = lambda t, who: (52 if t == 48 else 55) if who == 'hand 0.6' else 4+(0 if t == 48 else 24)+3*{2: 0, 3: 1, 5: 2, 10: 3, 20: 4, 'hand': 5, 'hand 0.9': 6, 'ten': 7}[who]
if __name__ == '__main__':
    so = mo.soils('settled loam', rng_q=mo.BOOKS['settled loam'], N=20)                 # control: with the old factor this must give the old depth of way 0
    a = [deep(s, Q.shp(48), 9., .13, True, 0, 0, 0, 0, turn=s['turn'])[0] for s, _ in so]; b = [q[0] for q in Q.go(('settled loam', 48, 9., .13, .009, .3, 0))[1][:20]]; so60 = mo.soils('settled loam', rng_q=mo.BOOKS['settled loam'], N=60); a = [deep(s, Q.shp(48), 9., .13, True, 0, 0, 0, 0, turn=s['turn'])[0] for s, _ in so60]; b = [q[0] for q in Q.go(('settled loam', 48, 9., .13, .009, .3, 0))[1]]; print('control, same as machine/holds.py way 0:', np.allclose(a, b, atol=.01) if len(a) == len(b) else 'left out, holds.py counts in another way now')
    V = {'main': table()}; V.update(low=table(12, ck=(.11, .15)), high=table(12, ck=(.4, .55)), wet=table(12, 'dug bed')); np.savez_compressed(H+'/places.npz', **V); f = lambda v: '%3.0f (%.0f to %.0f)' % tuple(np.percentile(v, (50, 10, 90)))
    for nm, v in V.items():
        print(f"\n{dict(main='settled garden soil', low='the same, turning helps as in stiff clay', high='the same, turning helps little', wet='dug bed')[nm]}, {len(v)} cases"); print('  turning leaves of the push, core 8.4 mm: ', f(100*(v[:, 2]+(1-v[:, 2])/(1+.57*3.3))), '%')
        for t in (48, 68):
            for who in (2, 3, 5, 10, 20, 'hand', 'hand 0.9', 'hand 0.6', 'ten'): c = COL(t, who); print(f"  {'short' if t == 48 else 'long '} point, {str(who)+' kg rover' if isinstance(who, int) else who:12s}: {f(v[:, c])} mm, in {100*np.mean(v[:, c] > 98):3.0f} % | {f(v[:, c+2])} N, 25 N in {100*np.mean(v[:, c+2] >= 25):3.0f} %")
