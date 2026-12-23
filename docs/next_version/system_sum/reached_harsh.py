"""reached.py once more, harsh: hard soil is NOT stickier (class values only) and the top 15 mm do not hold (dry, loosened by the screw). Verdicts for SYSTEM_SUM.md.
yes = both ways of getting in >= 80 % AND harsh >= 60 %; no = both under 20 %; else open. python reached_harsh.py"""
import sys, json, numpy as np
sys.dont_write_bytecode = True; sys.path.insert(0, 'docs/next_version/system_sum'); import reached as Q, system as S; from multiprocessing import Pool
def harsh(a):
    import model as mo; from stick import stick
    nm, push, Tm, core, taper, out = a; _, o = Q.job(a); b = mo.soils(nm, rng_q=mo.BOOKS[nm], N=60, tie=False)
    return a, o, [(k, L, stick(max(L-.015, .002), out/1e3, b[i//2][0]['c'], b[i//2][0]['phi'], b[i//2][0]['g'], 'hansen')) for i, (k, L, _) in enumerate(o)]
if __name__ == '__main__':
    K = {'kit as it is (stop 0.087)': (.077, 8.4, 48), 'same, motor at 12 V (stop 0.13)': (.12, 8.4, 48), 'long thin point + 12 V': (.12, 8.4, 80)}; PU = {2: 7, 3: 9.5, 5: 15.4}
    J = [(nm, PU[m], *K[k], Q.OUT) for nm in ('settled loam', 'dug bed', 'damp sand') for k in K for m in PU]
    with Pool(4) as po: R = {a: (o, h) for a, o, h in po.map(harsh, J)}
    res = {}
    for nm in ('settled loam', 'dug bed', 'damp sand'):
        for k in K:
            print(nm, '|', k)
            for m in PU:
                o, h = R[(nm, PU[m], *K[k], Q.OUT)]; need = [S.G*(m+.45)*x for x in (.3, .559)]; q, z = Q.stat(o, need), Q.stat(h, need); r = []
                for i, t in ((3, 'level'), (4, 'uphill')):
                    a = [q[w][i] for w in q]; c = [z[w][i] for w in z]; v = 'yes' if min(a) >= .8 and np.mean(c) >= .6 else 'no' if max(a) < .2 else 'open'; r.append(f'{t} {v} ({min(a):.2f} to {max(a):.2f}, harsh {np.mean(c):.2f})'); res[f'{nm}|{k}|{m}|{t}'] = v
                print(f'   {m} kg: depth {q["kit"][0]:.0f} / {q["mine"][0]:.0f} mm, hold {q["kit"][2]:.0f} / {q["mine"][2]:.0f} N, harsh {z["kit"][2]:.0f} / {z["mine"][2]:.0f} N; '+'; '.join(r))
    json.dump(res, open('docs/next_version/system_sum/reached_harsh.json', 'w'), indent=0)
    print('N20 worm motor: stall 0.21 N m at 8 V (worked out from current), two thirds 0.14; 27 turns a minute at 12 V, about 17 at 7.4 V: 8 turns in %.0f s. 2 in hand, both belong to the dart' % (8/17*60))
