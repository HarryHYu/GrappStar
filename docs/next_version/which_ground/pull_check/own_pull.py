"""My own estimate, written before reading WHICH_GROUND.md / pull.py. Pull needed to move a rover whose wheels are sunk to the axles in dry loose sand.
Method: resistive force theory (Li, Zhang, Goldman, Science 2013): each piece of the wheel's rim feels a stress that grows with depth and depends on how
the piece is tilted (beta) and which way it moves (gamma). The shape of that law was measured by them in dry grains; its strength zeta (N/cm3) depends on
the sand: loose dry sand here 0.25 / 0.45 / 0.9 (from bearing theory, friction 30 / 33 / 37 deg: GUESS for our sand).
The wheel may rise while it is pulled: its weight decides the direction in which it leaves the hole. Coefficients from memory of the paper: checked below."""
import numpy as np, json, math, sys
A = {(0,0):.206,(1,0):.169}; B = {(1,1):.212,(0,1):.358,(-1,1):.055}; C = {(1,1):-.124,(0,1):.253,(-1,1):.007}; Dd = {(1,0):.088}
def alpha(b, g):
    f = lambda m, n: 2*np.pi*(m*b/np.pi+n*g/(2*np.pi))
    return (sum(v*np.cos(f(*k)) for k, v in A.items())+sum(v*np.sin(f(*k)) for k, v in B.items()), sum(v*np.cos(f(*k)) for k, v in C.items())+sum(v*np.sin(f(*k)) for k, v in Dd.items()))
def stress(b, g):
    """upward and backward stress per depth for a piece tilted b (-90..90) moving at g below level, motion in +x"""
    s = np.where(np.cos(g) < 0, -1., 1.); g2 = np.where(s < 0, np.pi-g, g); b2 = b*s; b2 = (b2+np.pi/2) % np.pi-np.pi/2; g2 = (g2+np.pi) % (2*np.pi)-np.pi
    z, x = alpha(b2, g2); return z, x*s
TH = np.linspace(0, 2*np.pi, 121)[:-1]
def wheel(R, w, z, vx, vz, om):
    """force on the wheel (N per zeta 1): F back (against +x), F up. z = depth of the lowest point (m), om > 0 drives it forward"""
    px, pz = R*np.sin(TH), -R*np.cos(TH); depth = z-R-pz; v_x = vx+om*pz; v_z = vz-om*px                    # rim at the bottom moves back
    n = np.stack([np.sin(TH), -np.cos(TH)]); k = (depth > 0) & (v_x*n[0]+v_z*n[1] > 0)                         # only faces that push into the sand
    b = np.arctan2(-np.sin(TH)*np.sign(np.cos(TH)+1e-12), np.abs(np.cos(TH)))  # tilt: leading edge up = negative
    g = np.arctan2(-v_z, v_x); az, ax = stress(b, g); dA = R*(TH[1]-TH[0])*w*1e4; q = depth*100*dA*k
    return float((ax*q).sum()), float((az*q).sum())
def pull(R, w, z, load, zeta, om=0.):
    """rover creeps forward at v = 1 cm/s; find the climb speed at which the sand carries the load; pull = horizontal force"""
    lo, hi = -1.5, 6.; f = lambda t: zeta*wheel(R, w, z, .01, t*.01, om)[1]-load
    ts = np.linspace(lo, hi, 26); v = [f(t) for t in ts]
    for a, b, p, q in zip(ts, ts[1:], v, v[1:]):
        if p > 0 >= q:
            for _ in range(10): m = (a+b)/2; a, b = (m, b) if f(m) > 0 else (a, m)
            return zeta*wheel(R, w, z, .01, a*.01, om)[0], a
    return zeta*wheel(R, w, z, .01, (hi if v[-1] > 0 else lo)*.01, om)[0], hi if v[-1] > 0 else lo
def start_and_peak(R, w, load, zeta, om=0.):
    z = R; x = 0; F = []
    while x < 3*R:
        p, t = pull(R, w, z, load, zeta, om); F.append(p); d = R/15; x += d; z = min(max(z-t*d, .001), 2*R)
    return F[0], max(F), F[-1], z
MD = {2: .10, 5: .12, 10: .15, 30: .20}
def need(m, n=4, slope=0, zeta=.45, wr=.45, belly=.2, driven=False, D=None):
    """belly = part of the weight that lies on the rover's belly and slides (rubbing 0.5)"""
    D = D or MD[m]; W = m*9.81; c, s = math.cos(math.radians(slope)), math.sin(math.radians(slope)); L = W*c*(1-belly)/n; om = (3.*.01/(D/2)) if driven else 0.      # rim 3 times as fast as the rover
    a, pk, end, z = start_and_peak(D/2, wr*D, L, zeta, om); return n*pk+W*s+.5*belly*W*c, n*end+W*s+.5*belly*W*c, n*a
if __name__ == '__main__':
    print('check of the law: flat plate pushed down / dragged flat face on (per zeta):', [round(float(v), 2) for v in (alpha(np.array(0.), np.array(np.pi/2))[0], alpha(np.array(np.pi/2), np.array(0.))[1])], 'the paper scales to about 1 and 0.4')
    from multiprocessing import Pool
    J = [(m, n, a, z, .45, .2, d) for d in (False, True) for n in (4, 6) for m in MD for a in (0, 10, 20, 30) for z in (.45,)]
    K = {('zeta', x): dict(zeta=x) for x in (.25, .6, .9)} | {('width / diameter', x): dict(wr=x) for x in (.3, .65)} | {('part of weight on the belly', x): dict(belly=x) for x in (0., .5)} | {('diameter m', x): dict(D=x) for x in (.10, .20)}
    with Pool(4) as po:
        R = po.starmap(need, J, chunksize=2); S = {(k, d): po.apply_async(need, (10,), dict(v, driven=d)) for k, v in K.items() for d in (False, True)}; S = {k: v.get() for k, v in S.items()}
        lo = {m: po.apply_async(need, (m,), dict(zeta=.25, wr=.35, belly=.4)) for m in MD}; hi = {m: po.apply_async(need, (m,), dict(zeta=.7, wr=.6, belly=.2)) for m in MD}; lo = {m: v.get()[0] for m, v in lo.items()}; hi = {m: v.get()[0] for m, v in hi.items()}
    T = dict(zip([(j[6], j[1], j[0], j[2]) for j in J], R)); out = {}
    for d in (False, True):
        for n in (4, 6):
            print('wheels turning, rim 3 times as fast as the rover' if d else 'wheels dead (locked)', '|', n, 'wheels | highest pull N at 0 / 10 / 20 / 30 deg')
            for m in MD: r = [T[d, n, m, a][0] for a in (0, 10, 20, 30)]; out[f'{"turning" if d else "dead"} {n} {m}'] = [round(x) for x in r]; print(f'  {m:3d} kg, wheel {MD[m]*100:.0f} cm:', ' '.join('%5.0f' % x for x in r), '  %.2f x weight; once it moves %.0f N' % (r[0]/m/9.81, T[d, n, m, 0][1]))
    print('dead, 4 wheels, level, soft end / hard end of the guesses:', {m: (round(lo[m]), round(hi[m]), '%.2f to %.2f x weight' % (lo[m]/m/9.81, hi[m]/m/9.81)) for m in MD}); out['dead level lo'] = lo; out['dead level hi'] = hi
    print('10 kg, 4 wheels, level: what moves it (dead / turning)'); [print('  ', k, round(S[k, False][0]), '/', round(S[k, True][0])) for k in K]
    kp = lambda p: math.tan(math.pi/4+math.radians(p)/2)**2
    print('hand check, wall of sand in front of each wheel, 10 kg: 4 x half x 15000 x 0.075^2 x Kp x (width + 0.7 depth) + rubbing 0.45 x weight =', [round(4*.5*15000*.075**2*kp(p)*(.0675+.7*.075)+.45*98) for p in (28, 32, 36)], 'N for friction 28 / 32 / 36 deg')
    json.dump(out, open('own_pull.json', 'w'), indent=0)
