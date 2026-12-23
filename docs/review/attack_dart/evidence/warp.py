"""Second attack (2): bend or twist the body in the mesh and try to put the parts in their final place. Each part stays stiff and may shift
(0.5 mm) and tilt (1 deg) from the bent body's own place to find its best place (search for the least overlap). Overlap in mm3; what the straight body already has is taken off.
The control (warp_fat.py) must fail at 2 and 4 mm. python warp.py"""
import json, sys, numpy as np, manifold3d as m3
from multiprocessing import Pool
from scipy.optimize import minimize
O = 'kedge/out38/'; P = json.load(open(O+'parts.json')); P = {p['name']: p for p in (P if isinstance(P, list) else P['parts'])}
def M(n):
    d = np.load(O+n+'.npz'); return m3.Manifold(m3.Mesh(np.asarray(d['v'], np.float32), np.asarray(d['f'], np.uint32))).translate([float(x) for x in P[n]['pos']])
L, XM = 141., 85.5
def warp(kind, s):
    def f(v):
        v = np.array(v, float); u = (v[:, 0]-XM)/L
        if kind == 'z': v[:, 2] += 4*s*u*u          # s > 0: ends up (lifting off the bed)
        if kind == 'y': v[:, 1] += 4*s*u*u
        if kind == 't': a = np.radians(s*u); y, z = v[:, 1].copy(), v[:, 2].copy(); v[:, 1] = y*np.cos(a)-z*np.sin(a); v[:, 2] = y*np.sin(a)+z*np.cos(a)
        return v
    return f
PARTS = ['deck', 'deck2', 'cover_belly', 'cover_top', 'leg_carrier', 'n20_leg', 'n20_deploy', 'cell_1', 'bms_2s', 'camera', 'righting_leg', 'tail_plate', 'nose', 'hatch', 'cap_L', 'drill_leg_L']
GROUP = {'leg_carrier': ('leg_carrier', 'n20_leg'), }
CASES = [('straight', 'z', 0.)]+[(f'{n} {s:+.1f}', k, s) for n, k in (('ends up', 'z'),) for s in (.3, .5, .8)]+[('ends down 0.5', 'z', -.5), ('sideways 0.3', 'y', .3), ('sideways 0.5', 'y', .5), ('sideways 0.8', 'y', .8), ('twist 1 deg', 't', 1.)]
def job(n):
    m = M(n); b = m.bounding_box(); c = np.array([(b[i]+b[i+3])/2 for i in range(3)]); m0 = m.translate(list(-c)); F = M('frame'); out = {}
    for nm, k, s in CASES:
        lo = [b[i]-4 for i in range(3)]; hi = [b[i+3]+4 for i in range(3)]; box = m3.Manifold.cube([h-l for l, h in zip(lo, hi)]).translate(lo)
        W = (F.warp_batch(warp(k, s)) if s else F) ^ box
        def vol(q): return (W ^ m0.rotate([q[3]*3, q[4]*3, q[5]*3]).translate([c[0]+q[0]*.0, c[1]+q[1], c[2]+q[2]])).volume()
        u = (c[0]-XM)/L; q0 = np.zeros(6)
        if k == 'z': q0[2] = 4*s*u*u+s*((b[3]-b[0])/L)**2/3; q0[4] = -np.degrees(8*s*u/L)/3
        if k == 'y': q0[1] = 4*s*u*u+s*((b[3]-b[0])/L)**2/3; q0[5] = np.degrees(8*s*u/L)/3
        if k == 't': q0[3] = s*u/3; a = np.radians(s*u); q0[1] = -c[2]*a; q0[2] = c[1]*a
        LIM = np.array([1, .5, .5, 1/3, 1/3, 1/3]); cost = lambda q: vol(q)+200*np.maximum(0, abs(q-q0)-LIM).sum()+1e-4*abs(q-q0).sum()
        best = vol(q0)
        if best > .05:
            for sg in (1, -1):
                S = np.vstack([q0]+[q0+d for d in np.diag(sg*np.array([.01, .15, .15, .1, .06, .06]))]); r = minimize(cost, q0, method='Nelder-Mead', options=dict(maxfev=80, initial_simplex=S, fatol=.005, xatol=1e-3)); best = min(best, r.fun)
                if best < .05: break
        out[nm] = round(float(best), 2)
    return n, out
if __name__ == '__main__':
    with Pool(4) as po: R = dict(po.imap_unordered(job, PARTS, chunksize=1))
    base = {n: R[n]['straight'] for n in PARTS}; print('overlap mm3 above the straight body (0.3 or less = it goes in)'); print('%-13s' % 'part', ' '.join('%13s' % c[0] for c in CASES[1:]))
    for n in PARTS: print('%-13s' % n, ' '.join('%13.2f' % (R[n][c[0]]-base[n]) for c in CASES[1:]), '  straight', base[n])
    json.dump(R, open('docs/review/attack_dart/evidence/warp.json', 'w'), indent=0)
