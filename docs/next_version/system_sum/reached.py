"""How deep does the set-before screw really get, and what does it hold THERE? Two ways of getting in: the kit's (strict / kind mixed) and mine (turning leaves
0.1 to 0.5 of the push, the thread pulls with 0.15 to 0.6 of its skin near the top, all of it from 50 mm on). Soils and hardness: soil_hardness (books). python reached.py"""
import sys, os, math, json, numpy as np
sys.dont_write_bytecode = True
for p in ('docs/next_version/system_sum', 'docs/next_version/soil_hardness', 'docs/next_version/set_before', 'kedge/soil'): sys.path.insert(0, p)
import system as S; from multiprocessing import Pool
OUT, CORE = 11.5, 8.4
def shp(core, out, taper): import model as mo; return mo.shape(lambda s: 2e-3*(1+(core/2-1)*min(1, s*1e3/taper)), lambda s: 2e-3*(1+(core/2-1)*min(1, s*1e3/taper)+(out/2-core/2)*min(1, max(0, (s*1e3-3)/9))), 0, .1)
def mine(so, sh, Lm, push, Tm, r):
    """r = random numbers of this soil"""
    import model as mo; s = mo._s; R_ = .1*5**r[0]; part = .15+.45*r[1]; L = .002; tau0 = .8*so['c']*so['rem']; tp = math.tan(math.radians(so['phi']))
    while L < Lm-1e-6:
        m = s <= L; z = L-s[m]; c, D = sh['core'][m], sh['out'][m]; tau = tau0+so['g']*z*tp*.6; q = mo.q_at(so, z); a = np.maximum.accumulate(c); dA = np.diff(np.r_[0, a])*a*math.pi/2
        grip = (tau*math.pi*D*np.clip(part+(1-part)*z/.05, part, 1)*.5e-3).sum(); T = (tau*math.pi*D**2/2*.5e-3).sum()
        if T > Tm: return L
        if (q*dA).sum()*R_-grip > push: return L
        L += .002
    return Lm
def job(a):
    import model as mo; from stick import stick
    nm, push, Tm, core, taper, out = a; sh = shp(core, out, taper); so_ = mo.soils(nm, rng_q=mo.BOOKS[nm], N=60); rg = np.random.default_rng(7); o = []
    for so, _ in so_:
        r = rg.uniform(size=3); d = {'kit': mo.run(so, sh, .002, .1, push, Tm, 1., bool(r[2] > .5))[0], 'mine': mine(so, sh, .1, push, Tm, r)}
        for k, L in d.items(): o.append((k, L, stick(max(L, .003), out/1e3, so['c'], so['phi'], so['g'], 'hansen')))
    return a, o
def stat(o, need, w=None):
    out = {}
    for w_ in ('kit', 'mine'):
        x = [q for q in o if q[0] == w_ ]; L = np.array([q[1] for q in x])*1e3; H = np.array([q[2] for q in x]); f = np.random.default_rng(3).triangular(.35, 1., 1.4, (400, len(H))); out[w_] = (float(np.median(L)), float((L > 98).mean()), float(np.median(H)), *[float((f*H >= n).mean()) for n in need])
    return out
if __name__ == '__main__':
    fr = .010; J = []
    V = {'as the kit is': (.087-fr, 8.4, 48), 'motor at 12 V, stop at 0.13': (.13-fr, 8.4, 48), 'by hand crank': (.5, 8.4, 48), 'thin core 6 mm, 12 V': (.13-fr, 6, 48), 'long thin point, core 8.4 only after 80 mm, 12 V': (.13-fr, 8.4, 80)}
    PU = {'2 kg, rear': (2, 7), '3 kg, rear': (3, 9.5), '5 kg, rear': (5, 15.4), '5 kg, stands over it': (5, 45)}
    for nm in ('settled loam', 'dug bed', 'damp sand'):
        for v, (Tm, c, t) in V.items():
            for m, pu in PU.values(): J.append((nm, pu, Tm, c, t, OUT))
        for pu in (10, 15.8, 23): J.append((nm, pu, .087-fr, 8.4, 48, OUT))
    J = list(dict.fromkeys(J))
    with Pool(4) as po: R = dict(po.map(job, J, chunksize=2))
    print('asked for: push 10 / 15.8 / 23 N, kit as it is. middle depth mm, share all the way in, middle hold N   (kit way | my way)')
    for nm in ('settled loam', 'dug bed', 'damp sand'):
        for pu in (10, 15.8, 23): q = stat(R[(nm, pu, .087-fr, 8.4, 48, OUT)], []); print(f'  {nm:12s} {pu:5.1f} N: '+' | '.join('%3.0f mm %3.0f %% %3.0f N' % (q[w][0], 100*q[w][1], q[w][2]) for w in q))
    print('\nneed of the rover, wheels turning, set 0.45 kg, N: level', [round(S.G*(m+.45)*.3) for m in (2, 3, 5)], '15 deg uphill', [round(S.G*(m+.45)*.559) for m in (2, 3, 5)]); out = {}
    print('two thirds of the push at the rear. chance = the hold at the REACHED depth covers the need: level / 15 deg uphill')
    for nm in ('settled loam', 'dug bed', 'damp sand'):
        for v, (Tm, c, t) in V.items():
            r = []
            for k, (m, pu) in PU.items():
                q = stat(R[(nm, pu, Tm, c, t, OUT)], [S.G*(m+.45)*.3, S.G*(m+.45)*.559]); out[f'{nm}|{v}|{k}'] = q; r.append(k+': '+' | '.join('%2.0f mm %2.0f N %.2f/%.2f' % (q[w][0], q[w][2], q[w][3], q[w][4]) for w in q))
            print(f'  {nm}, {v}\n      '+'\n      '.join(r))
    json.dump(out, open('docs/next_version/system_sum/reached.json', 'w'), indent=0)
