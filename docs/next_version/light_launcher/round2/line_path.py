"""Does the loose line catch on a ring, a stop, the leg or the scoop's own corners?  The line is a chain of small links, pushed out of boxes and bars, no rubbing, no knots.
Three ways to lay it, 12 or more slightly different layings each (way 0, the notch, belongs to an older front leg: it caught in 2 or 3 of 12).  python line_path.py [picture]     Frame of the rail, mm.  STROKE=241 for the long one"""
import math, os, sys, numpy as np
from concurrent.futures import ProcessPoolExecutor
import parts as P
sys.path.insert(0, P.H+"/../../one_scoop"); import scoop_cad as SC
SEG, R, DT = 8., 1.0, 1e-4; A = P.LEG_X; S_ = P.STOP_X; T = P.T
def boxes():
    """name, lower and upper corner; still parts first, then those that move with the sled"""
    f = [("rail", (P.X0, -26, -24), (P.X1, 26, 0)), ("stop", (S_, -40, -18), (S_+10, 40, 0)), ("stop foot", (S_+10, -34, -16), (S_+26, 34, 0)), ("ring", (S_-24, -40, -17), (S_, -16, -5)), ("ring", (S_-24, 16, -17), (S_, 40, -5)),
         ("leg", (A-4, -27, -45), (A+4, -14.8, -3.5)), ("leg", (A-4, 14.8, -45), (A+4, 27, -3.5)), ("hooks", (-33, -26, 0), (-5, 26, 12)), ("hook arm", (-20, -20, 12), (3, -11, 46)), ("hook arm", (-20, 11, 12), (3, 20, 46))]
    m = [("sled", (0, -30, -13), (90, 30, 4)), ("pusher", (0, -9, 4), (54, 9, 36))]
    return f, m
def scoop_bars(s):
    """the scoop as fat bars and a flat blade: ends and radius, with the rear end of the blade at x = lead"""
    p = SC.par(s, keelx=1.5); lead = {.6: 127, .7: 141}[s]; z0 = P.FLOOR+p["keel"]*1.5; X = lambda q: np.array([lead-6-q[0], -q[1], z0+q[2]]); w = p["W"]/2; a = math.radians(p["ang"]); d = np.array([math.cos(a), 0, math.sin(a)]); h = np.array([p["hinge"], 0, 0]); e = h+d*p["Ls"]
    f = math.radians(p["hoop"]+p["lean"]); Hh = p["hoopz"]/math.cos(math.radians(p["hoop"])); ap = np.array([Hh*math.cos(f), 0, Hh*math.sin(f)]); q = h+d*p["Ls"]*p["sat"]
    B = [(X(h), X(e), 5.), (X((0, w-3, 0)), X(ap), 3.), (X((0, -w+3, 0)), X(ap), 3.), (X(ap), X(q), 2.5), (X((0, -w, 1)), X((0, w, 1)), 4.)]
    for k in (-1, 1): B += [(X((0, k*w, 0)), X((p["rear"]*p["L"], k*w, 0)), 1.5), (X((p["rear"]*p["L"], k*w, 0)), X((p["L"], k*2, 0)), 1.5), (X((p["rear"]*p["L"]*.6, k*w*.5, 0)), X((p["L"]*.8, k*4, 0)), 3.)]
    return B, X(e), lead
def lay(points, L):
    """a chain along the corner points, one point every SEG mm; what is left over lies in zigzags in the tray"""
    q = [np.array(points[0], float)]
    for b in points[1:]:
        a = q[-1]; n = max(1, int(np.linalg.norm(np.array(b)-a)/SEG)); q += [a+(np.array(b)-a)*i/n for i in range(1, n+1)]
    return q
def run(job):
    way, s, seed, keep = job; g = np.random.default_rng(seed); F, M = boxes(); B, eye, lead = scoop_bars(s); w = SC.par(s)["W"]/2
    t0 = np.array([P.X1+20, 5., -205. if P.D == 0 else -170.]); side = -(w+8+g.uniform(0, 12)); zz = [t0+np.array([g.uniform(-22, 22), y, 0]) for y in np.linspace(-15, 30, 9)]
    if way == "notch": path = [eye, (eye[0]+30, side, 40), (lead+10, side, 14), (A, -77, -7)]
    elif way == "over the top": path = [eye, (lead-60, -4, 125), (lead+20, 0, 40), (P.X1+4, g.uniform(-15, 15), 4)]
    elif way == "over the top, then right of the bar": path = [eye, (lead-60, -5, 125), (lead-5, -34+g.uniform(-6, 4), 50), (lead+45, -36+g.uniform(-6, 6), 12), (S_, g.uniform(-28, -10), 6), (P.X1+4, g.uniform(-15, 10), 4)]
    else: path = [eye, (eye[0]+30, -35, 40), (lead-40, side, -30), (lead+40, -44, -35), (A-20, -50, -60)]          # simply hanging down on the right
    q = np.array(lay([*path, *zz], 0)); q[1:-1] += g.normal(0, 2, (len(q)-2, 3)); v = np.zeros_like(q); l = np.full(len(q)-1, SEG*1.0); d0 = np.linalg.norm(np.diff(q, axis=0), axis=1); l = d0*(1+g.uniform(.0, .06)); G = np.array([-math.sin(T), 0, -math.cos(T)])*9810.
    vm = 5000. if P.D else 7000.; tt = 0; acc = vm*vm/2/P.HOME; x = 0.; vel = 0.; up = np.zeros(3); hit = {}; frames = []; worst = 0.
    def push(q, name, lo, hi, off):
        a, b = np.array(lo)-R+off, np.array(hi)+R+off; i = np.where(((q > a) & (q < b)).all(1))[0]
        if len(i): u, o = q[i]-a, b-q[i]; m = np.concatenate([u, o], 1).argmin(1); r_ = np.arange(len(i)); ax = m % 3; q[i, ax] = np.where(m < 3, a[ax], b[ax]); hit[name] = hit.get(name, 0)+len(i); return set(i)
        return set()
    n = 0; touch = set()
    while x < 760:
        tt += DT; n += 1
        if x < P.HOME: vel += acc*DT
        x += vel*DT; off = np.array([x, 0, -max(0, x-P.HOME)**2/vm**2*.5*9810*math.cos(T)]); sl = np.array([min(x, P.HOME), 0, 0]); old = q.copy(); v[1:-1] += G*DT; v[1:-1] *= .999; floor = q[:, 2].copy(); q = q+v*DT
        q[0] = eye+off; rest = old[:, 0] > P.X1+0; low = -205. if P.D == 0 else -170.; q[(q[:, 2] < low), 2] = low
        for k in range(24):
            for o in (0, 1):
                i = np.arange(o, len(l), 2); D = q[i+1]-q[i]; L = np.linalg.norm(D, axis=1)+1e-9; c = np.maximum(0, L-l[i])/L; wa = np.where(i == 0, 0, .5); wb = np.where(i == 0, 1, .5); e = np.where(i+1 == len(q)-1, 0, 1); q[i] += (wa*c)[:, None]*D; q[i+1] -= (wb*c*e)[:, None]*D
            if k % 4 == 3:
                touch = set()
                for nme, lo, hi in F: t_ = push(q, nme, lo, hi, 0); touch |= {(nme, j) for j in t_}
                for nme, lo, hi in M: push(q, nme, lo, hi, sl)
                for a, b, r in B:
                    a, b = a+off, b+off; u = b-a; f = np.clip(((q-a)@u)/(u@u), 0, 1); c = a+f[:, None]*u; dd = q-c; L = np.linalg.norm(dd, axis=1); i = np.where((L < r+R) & (np.arange(len(q)) > 1))[0]; q[i] = c[i]+dd[i]/(L[i][:, None]+1e-9)*(r+R)
        v = (q-old)/DT; st = np.linalg.norm(np.diff(q, axis=0), axis=1)/l; worst = max(worst, st[:-6].max())
        if len(frames) < len(keep) and x >= keep[len(frames)]: frames.append((x, q.copy(), off.copy(), sl.copy()))
        if np.linalg.norm(q[0]-q[-1]) > l.sum()*.97: break                                                    # the line is out
    D = q[-1]-q[0]; caught = sorted({nme for nme, j in touch if 2 < j < len(q)-14 and nme not in ("rail",)}); return way, s, seed, caught, worst, frames, x
WAYS = ("notch", "over the top", "over the top, then right of the bar", "hanging down")
if __name__ == "__main__":
    N = int(os.environ.get("N", 6)); W = [WAYS[int(a)] for a in sys.argv[1:]] or WAYS[1:]; J = [(w, s, k, ()) for w in W for s in (.6, .7) for k in range(N)]
    with ProcessPoolExecutor(4) as e: res = list(e.map(run, J))
    for w in W:
        r = [x for x in res if x[0] == w]; bad = [x for x in r if x[3] or x[4] > 1.3]; print(f"draw {P.STROKE:.0f}, {w}: hangs in {len(bad)} of {len(r)}, on {sorted(set(sum((x[3] for x in r), [])))}; most a link was stretched {max(x[4] for x in r):.2f}")
    k = (.60, 0); keep = (.05, P.HOME*.5, P.HOME, P.HOME+130, P.HOME+400); fr = run((WAYS[1], *k, keep))[5]
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    F, M = boxes(); B, _, _ = scoop_bars(.6); f, ax = plt.subplots(5, 1, figsize=(10, 13), dpi=100); C_ = {"rail": "#8fa3b5", "stop": "#5f7386", "stop foot": "#5f7386", "ring": "#222222", "leg": "#6f8396", "sled": "#e08a2b", "pusher": "#f0b060", "hooks": "#c8372d"}
    for a, (x, q, off, sl) in zip(ax, fr):
        for n, lo, hi in F+[(n, np.array(lo)+sl, np.array(hi)+sl) for n, lo, hi in M]:
            if n in C_ and n != "leg": a.add_patch(plt.Rectangle((lo[0], lo[1]), hi[0]-lo[0], hi[1]-lo[1], fc=C_[n], ec="none", alpha=.8, zorder=1 if n == "rail" else 2))
        for p0, p1, r_ in B: a.plot([p0[0]+off[0], p1[0]+off[0]], [p0[1], p1[1]], color="#6b8e4e", lw=max(1.5, r_), zorder=3)
        a.plot(q[:, 0], q[:, 1], color="#d11a8a", lw=1.8, zorder=4); a.set_xlim(-60, 860); a.set_ylim(-75, 75); a.set_aspect("equal"); a.axis("off"); a.set_title(f"sled and scoop {x:.0f} mm on" if x > 1 else "drawn", loc="left", fontsize=12)
    f.suptitle("From above, front is right. Pink: the loose line. Calculated, no rubbing.", fontsize=12); f.tight_layout(); f.savefig(P.H+"/img/line.png"); plt.close(f)
