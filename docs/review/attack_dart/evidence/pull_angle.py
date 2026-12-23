"""Attack: the rope does not pull straight back. 3D statics of the whole anchored dart (rigid), linear program for the largest pull.
Same soil law as kedge/soil/dart_hold.py (wedge / Hansen side pressure, skin friction along the drill), but each drill on its own and the
side force free to point anywhere square to the drill. Round 10 sizes. side = angle of the rope to the left/right, up = angle upward."""
import sys, math, json, numpy as np
sys.path.insert(0, 'kedge/soil')
import dart_hold as dh
from scipy.optimize import linprog
R = math.radians
D = dict(dh.DART, tip=106.63, w=.013, m=.2517, cg=(80.0, 18.1))
def hold3(so, side, up, mu=None, n=10, nd=8):
    mu = so['mu']; th = D['theta']; a = np.array([math.cos(R(th)), 0, -math.sin(R(th))]); e1 = np.array([math.sin(R(th)), 0, math.cos(R(th))]); e2 = np.array([0, 1., 0])
    piv = D['piv'][1]/1e3; s0 = piv/math.sin(R(th)); s1 = D['tip']/1e3; Le = s1-s0; ds = Le/n
    cols, ub = [], []; Au, bu = [], []
    def add(p, f, hi): cols.append(np.r_[f, np.cross(p, f)]); ub.append(hi); return len(cols)-1
    r = np.array([math.cos(R(side))*math.cos(R(up)), math.sin(R(side))*math.cos(R(up)), math.sin(R(up))]); add(np.array([.160, 0, .018]), r, None); groups = []
    for y in (-.023, .023):
        for i in range(n):
            s = s0+(i+.5)*ds; p = np.array([D['piv'][0]/1e3+a[0]*s, y, piv+a[2]*s]); z = -p[2]; red = min(1., max(.15, (s1-s)/.014))
            cap = dh.capacity(z, th, so, D, 'low')*ds*red; ax = (so['c']*.8+so['g']*z*math.tan(R(so['phi'])))*math.pi*D['w']*red*ds
            g = [(add(p, math.cos(q)*e1+math.sin(q)*e2, None), 1/cap) for q in np.arange(nd)*2*math.pi/nd]+[(add(p, sg*a, None), 1/ax) for sg in (1, -1)]; groups.append(g)
    con = []
    for x in np.linspace(.021, .155, 6):
        for y in (-.008, .008):
            k = add(np.array([x, y, 0]), np.array([0, 0, 1.]), None); con.append([k]+[add(np.array([x, y, 0]), np.array([math.cos(q), math.sin(q), 0]), None) for q in np.arange(6)*math.pi/3])
    N = len(cols)
    for g in groups: q = np.zeros(N); [q.__setitem__(k, w) for k, w in g]; Au.append(q); bu.append(1)
    for c in con: q = np.zeros(N); q[c[1:]] = 1; q[c[0]] = -mu; Au.append(q); bu.append(0)
    W = D['m']*9.81; cg = np.array([D['cg'][0]/1e3, 0, D['cg'][1]/1e3]); w = np.array([0, 0, -W]); b = -np.r_[w, np.cross(cg, w)]; c = np.zeros(N); c[0] = -1
    A = np.array(cols).T; s = linprog(c, A_ub=np.array(Au), b_ub=bu, A_eq=A*np.array([[1]*3+[100]*3]).T, b_eq=b*np.array([1]*3+[100]*3), bounds=[(0, h) for h in ub], method='highs')
    return s.x[0] if s.status == 0 else 0.
if __name__ == '__main__':
    S = dh.S; soils = dict(loam=S(5, 28, 18, .55, d=10), dug_bed=S(2, 28, 13, .55, d=10), dry_sand=S(0, 34, 16, .55, d=12)); out = {}
    print('check against the plane program (round 10 sizes, 6 deg up, level dart):', {k: round(dh.hold(s, D)['T'], 1) for k, s in soils.items()})
    for k, s in soils.items():
        t = [[hold3(s, sd, up) for sd in (0, 15, 30, 45, 60, 90)] for up in (0, 6, 15, 25, 35)]; out[k] = t; print(k, ' rows up 0 6 15 25 35, columns side 0 15 30 45 60 90'); print(np.round(t, 1))
    json.dump(out, open('docs/review/attack_dart/evidence/pull_angle.json', 'w'))
