"""What push does one drill point get, dart standing on NOSE and points (as now) or SITTING ON ITS TAIL and the points? Real shapes of kedge/out37 (the printed drills; DART=out38 for the newest). Two ways:
 A  levers: weight, supports, rope          B  work: lower the points by a hair in the shapes, see how far the balance point sinks (no levers used)
Dart frame: x from nose to tail, z up, belly -21. Run: python sit.py (seconds)"""
import json, math, os, numpy as np, trimesh
from scipy.spatial import ConvexHull
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.environ.get("DART", "out37"); K = os.path.join(HERE, f"../../../../kedge/{OUT}/"); R = math.radians
J = json.load(open(K + "parts.json")); PP = {p["name"]: p for p in J["parts"]}; MP = json.load(open(K + "mass_props.json"))
W = MP["totals"]["deployed"]["mass_g"] * 9.81e-3; CF, CD = [np.array(MP["totals"][k]["cg_mm"])[[0, 2]] for k in ("folded", "deployed")]; PIV = np.array([50., 11.]); TIPL = J["P"]["POD_TIP"]; ROPE = np.array([158., -3.]); STOP = 49.75
def pts(n):
    v = np.array(trimesh.load(K + n + ".stl").vertices); q = n
    while q: v = v + np.array(PP[q]["pos"], float); q = PP[q].get("parent")
    return v
BODY = np.vstack([pts(n) for n in PP if n in ("nose", "cover_belly", "cover_top", "frame", "tail_plate", "cap_L", "cap_R", "deck", "righting_leg", "leg_carrier")])
H2 = BODY[:, [0, 2]][ConvexHull(BODY[:, [0, 2]]).vertices]
def rot(p, g):
    """nose up by g degrees"""
    c, s = math.cos(R(g)), math.sin(R(g)); p = np.asarray(p, float); return np.stack([p[..., 0] * c + p[..., 1] * s, -p[..., 0] * s + p[..., 1] * c], -1)
def tip(th, cut=0.): return PIV + (TIPL - cut) * np.array([math.cos(R(th)), -math.sin(R(th))])
def cg(th): return CF + (CD - CF) * min(1, th / STOP)
def pose(th, tail, sink=0.):
    """pitch at which hull and points (sink mm deep) touch the ground together. tail: nose up solution, else nose down (tail up)"""
    f = lambda g: rot(tip(th), g)[1] - (rot(H2, g)[:, 1].min() - sink); G = np.arange(0.01, 89, .25) if tail else -np.arange(0.01, 60, .25); v = [f(g) for g in G]
    if tail:                                                     # the last crossing = sitting high on the tail
        k = [i for i in range(len(G) - 1) if v[i] * v[i + 1] <= 0]
        if not k: return None
        a, b = G[k[-1]], G[k[-1] + 1]
    else:
        k = next((i for i in range(len(G) - 1) if v[i] * v[i + 1] <= 0), None)
        if k is None: return None
        a, b = G[k], G[k + 1]
    for _ in range(40):
        m = (a + b) / 2
        if f(a) * f(m) <= 0: b = m
        else: a = m
    return m
def levers(th, tail, pull=0., up=8., mu=.5, sink=0.):
    g = pose(th, tail, sink)
    if g is None: return None
    h = rot(H2, g); k = h[:, 1].argmin(); xs, z0 = h[k]; t = rot(tip(th), g); c = rot(cg(th), g); r = rot(ROPE, g) - [0, z0]; px, pz = pull * math.cos(R(up)), pull * math.sin(R(up))
    N = (W * (c[0] - xs) + px * r[1] - pz * (r[0] - xs)) / (t[0] - xs) if not tail else (W * (xs - c[0]) - px * r[1] + pz * (r[0] - xs)) / (xs - t[0])
    Ns = W - pz - N; over = Ns < 0; N = min(N, W - pz); a = th + g; H = max(0, px - mu * max(Ns, 0)); z = (PIV - [0, 0]); arm = (t - rot(PIV, g)) / 1e3
    return dict(nose_up=g, drill_deg=a, down=N / 2, along=(N * math.sin(R(a)) + H * math.cos(R(a))) / 2, share=N / W, over=bool(over), motor=abs(N * arm[0] + H * -arm[1] * 0), cg_h=c[1] - z0, rope_h=r[1], cg_from_support=abs(c[0] - xs), tip_from_support=abs(t[0] - xs), cg_to_tip=t[0] - c[0])
def work(th, tail, d=.02):
    """force straight down on both points = loss of height energy per mm that the points sink"""
    e = [rot(cg(th), g)[1] - rot(H2, g)[:, 1].min() for g in (pose(th, tail, 0.), pose(th, tail, d))]; return W * (e[0] - e[1]) / d / 2
if __name__ == "__main__":
    print(f"weight {W:.2f} N, balance point folded {CF}, arms down {CD}; hull x {H2[:,0].min():.0f} to {H2[:,0].max():.0f}, z {H2[:,1].min():.0f} to {H2[:,1].max():.0f}")
    print("one drill. A levers, B work")
    for tail, nm in ((False, "on NOSE and points, tail in the air (as now)"), (True, "sitting on the TAIL and points, nose in the air")):
        for th in (17.5, 25, 30, 35, 40, 45, STOP):
            q = levers(th, tail)
            if q is None: print(f"  {nm}: arms {th}: no such pose"); continue
            b = work(th, tail); print(f"  {nm}: arms {th:4.1f}: nose {q['nose_up']:+.0f} deg, drill {q['drill_deg']:.0f} deg to the ground, down A {q['down']:.2f} B {b:.2f}, ALONG A {q['along']:.2f} B {b*math.sin(R(q['drill_deg'])):.2f} N, arm motor {q['motor']:.2f} N m, weight {q['cg_from_support']:.0f} of {q['tip_from_support']:.0f} mm from the hull's support")
    print("tail sitting while it goes in (arms on the stops): depth along the drill -> push")
    for s in (0, 5, 10, 15, 20, 30, 40, 46):
        q = levers(STOP, True, sink=s)
        if q: L = s / math.sin(R(min(90, q["drill_deg"]))); print(f"   points {s} mm deep: nose {q['nose_up']:.0f} deg up, drill {q['drill_deg']:.0f} deg, along {q['along']:.2f} N")
    print("rope that tips it back from 'nose and points' (arms on the stops): pull needed when the points hold")
    for th in (30, 40, STOP):
        q = levers(th, False); print(f"   arms {th}: weight {q['cg_to_tip']:.0f} mm in front of the points, rope {q['rope_h']:.0f} mm high: {W*q['cg_to_tip']/(q['rope_h']*math.cos(R(8))-0*1):.1f} N")
    print("rope on 'nose and points':"); 
    for th in (17.5, 30, 40, STOP): print(f"   arms {th}: " + ", ".join(f"{p} N: {q['along']:.2f}{' (nose lifts)' if q['over'] else ''}" for p in (0, 1, 2, 3, 5) for q in [levers(th, False, p)] if q))
