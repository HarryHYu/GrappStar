"""How much push do the drill points get before they bite? Plane statics, final dart, points on hard flat ground (they have not bitten yet).
The arm motor turns the arms, the points lift the tail, the dart stands on nose (or the unfolded leg) and points. Lengths from the meshes."""
import math, numpy as np, trimesh, json
W = .2517*9.81; PIV = np.array([50., 11.]); TIP = 106.63; ROPE = np.array([160., -3.]); OUT = 'kedge/out38/'
R = lambda a: math.radians(a)
P = {p['name']: p for p in (lambda q: q if isinstance(q, list) else q['parts'])(json.load(open(OUT+'parts.json')))}
def pts(n, deg=0):
    p = P[n]; v = np.array(trimesh.load(OUT+n+'.stl').vertices); c, s = math.cos(R(deg*p.get('sgn', 1))), math.sin(R(deg*p.get('sgn', 1)))
    v = np.c_[v[:, 0]*c+v[:, 2]*s, v[:, 1], -v[:, 0]*s+v[:, 2]*c]+p['pos']; return v[:, [0, 2]]
body = np.vstack([pts(n) for n in ('nose', 'cover_belly', 'frame', 'tail_plate')]); leg = pts('righting_leg', 178)
from scipy.spatial import ConvexHull
hull = lambda a: a[ConvexHull(a).vertices]
def stand(theta, out):
    """tail lifted by pitch f (nose down) until the points just touch; returns pitch, support x, tip x, cg x, rope height (ground coordinates)"""
    B = hull(np.vstack([body, leg]) if out else body); f = 0
    tip = PIV+TIP*np.array([math.cos(R(theta)), -math.sin(R(theta))]); cgx = np.array([80.0, 1.2 - 4.1*min(1, theta/49.75)])
    for f in np.arange(0, 45, .02):
        c, s = math.cos(R(f)), math.sin(R(f)); rot = lambda p: np.stack([p[..., 0]*c-p[..., 1]*-s*-1 if False else p[..., 0]*c-p[..., 1]*s, p[..., 0]*s+p[..., 1]*c], -1)   # tail goes up
        b = rot(B); t = rot(tip); z0 = b[:, 1].min()
        if t[1] >= z0-1e-9: k = b[:, 1].argmin(); return f, b[k, 0], t[0], rot(cgx)[0], rot(ROPE)-np.array([0, z0]), rot(PIV)-np.array([0, z0])
def push(theta, out, line, up, mu):
    f, xs, xt, xg, rp, pv = stand(theta, out); a = R(theta-f); px, pz = line*math.cos(R(up)), line*math.sin(R(up))
    N = (W*(xg-xs)+px*rp[1]-pz*(rp[0]-xs))/(xt-xs); Ns = W-pz-N; tip_over = Ns < 0
    if tip_over: N = W-pz; Ns = 0
    H = max(0, px-mu*Ns)                                                  # what the nose's rubbing does not hold pulls the points aft = into the ground
    return dict(tail_up=f, angle=math.degrees(a), down=N/2, along=(N*math.sin(a)+H*math.cos(a))/2, motor=(N*(xt-pv[0])+0)/1e3, H=H/2, tips=tip_over)
if __name__ == '__main__':
    print('W %.2f N. a DRILL (half of the pair). down = straight down, along = along the drill. motor = N m the arm motor needs for both' % W)
    for out in (False, True):
        for th in (17.5, 30, 40, 49.75):
            r = {(l, m): push(th, out, l, 8, m) for l in (0, 1, 3) for m in (.3, .6)}; q = r[0, .6]
            print(f"leg {'out ' if out else 'in  '} arms {th:5.1f}: tail lifted {q['tail_up']:4.1f} deg, drill {q['angle']:4.1f} deg to the ground, motor {q['motor']:.2f} | down " + ', '.join(f"{l} N line {r[l,.6]['down']:.2f}" for l in (0, 1, 3)) + ' | along ' + ', '.join(f"{l} N {r[l,.6]['along']:.2f}-{r[l,.3]['along']:.2f}" for l in (0, 1, 3)) + (' TIPS BACK' if r[3, .6]['tips'] else ''))
    print('ceiling: the whole dart on the two points %.2f N each, on one point %.2f N' % (W/2, W))
