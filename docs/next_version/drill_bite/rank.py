"""Three points, three soils, two ways: how much push does ONE turning drill need along itself to pass the first 20 mm? A RANKING, not a promise.
Points: TODAY = the printed drill of kedge/pack_v37 (16 mm thread), GIMLET = c_thin_core (long thin point, slow thread), FISH TAIL = d_cutting_lips.
Way 1 (bite.py): balance of forces with the thread's own soil displacement, turning leaves 40 to 80 % of the core's push; strict and kind, sticky or not, one quarter of the tries each.
Way 2 (second opinion): hardness x core x what turning leaves (10 to 50 %) minus part of the thread's pull; the thread itself costs nothing, cutting does not help.
The SAME random soil is used for all three points in each try, so the order can be counted. Run: python rank.py (under a minute)"""
import bite
from bite import *
import model
def r9():
    c = np.interp(S, [0, 14, 57, 200], [.6, 5.8, 9.6, 9.6]); o = np.where(S < 1.2, 0, np.minimum(16., np.interp(S, [1.2, 14], [3.2, 16.]))); return D_(c, o)
PT = {"TODAY": r9(), "GIMLET": DES["c thin core, thread from the tip"], "FISH TAIL": DES["d two cutting lips, open thread"]}
SO = ("dug bed", "settled moist soil", "dry hard soil"); Ls = np.arange(1., 20.5, 1.)
def hard(N, tie, seed=5):
    """dry hard ground: 2 to 5 MPa (SOIL_CHECK.md 4.3, an estimate of this project), cohesion 15 to 40 kPa, friction 30 to 38 degrees: GUESSED"""
    r = np.random.default_rng(seed); o = []
    for _ in range(N):
        u = lambda a, b: r.uniform(a, b); q = 2 * 2.5 ** u(0, 1) * 1e6; o.append((dict(c=u(15e3, 40e3), phi=u(30, 38), g=u(15e3, 18e3), q=q, turn=u(.4, .8), rem=u(.5, 1), sand=False, zs=np.array([0., .05]), qs=np.array([.8 * q, q])), {}))
        if tie: so = o[-1][0]; so["c"] *= max(1., q / 48 / so["c"]) ** u(0, 1)
    return o
def way1(soil, N=50):
    W = {n: [] for n in PT}
    for kind in (0, 1):
        for tie in (True, False):
            D = hard(N, tie) if soil == SO[2] else soils("dug bed" if soil == SO[0] else "settled loam", rng_q=BOOKS["dug bed" if soil == SO[0] else "settled loam"], tie=tie, N=N)
            for so, _ in D:
                for n, d in PT.items(): W[n].append(max(0., needs(so, d, SL45, kind, Ls)[0].max()))
    return {n: np.array(v) for n, v in W.items()}
def way2(soil, N=4000):
    r = np.random.default_rng(3); U = lambda a, b: r.uniform(a, b, N); LU = lambda a, b: np.exp(r.uniform(math.log(a), math.log(b), N)); lo, hi = {SO[0]: (.1, .5), SO[1]: (.3, 1.1), SO[2]: (1.6, 5.)}[soil]
    q, R_, part = LU(lo, hi), LU(.1, .5), U(.15, .6); tau = .8 * q / U(25, 50); W = {}; k = (S >= 1.5) & (S <= 20)
    for n, d in PT.items():
        a = np.maximum.accumulate(math.pi / 4 * d["c"] ** 2)[k]; cyl = np.cumsum(math.pi * d["o"] * .5)[k]; W[n] = np.maximum(0, (q[:, None] * a * R_[:, None] - (part * tau)[:, None] * cyl).max(1))
    return W
def job(a): return a, (way1 if a[1] == 1 else way2)(a[0])
if __name__ == "__main__":
    with Pool() as p: r = dict(p.map(job, [(s, w) for s in SO for w in (1, 2)], chunksize=1))
    out = {}
    print("push along ONE drill, grams, to pass 20 mm: middle (10 % to 90 % of the random soils); then how often each point needs the LEAST push")
    for s in SO:
        print("== " + s)
        for w in (1, 2):
            W = r[s, w]; A = np.array([W[n] for n in PT]); m = A.min(0); tie = (A <= m + .1); first = (tie / tie.sum(0)).mean(1) * 100; less = {n: 100 * np.mean(W[n] < W["TODAY"] - .1) for n in PT}; more = {n: 100 * np.mean(W[n] > W["TODAY"] + .1) for n in PT}
            for i, n in enumerate(PT): g = np.percentile(W[n], (50, 10, 90)) / .00981; out[f"{s}|{w}|{n}"] = [round(float(x)) for x in g] + [round(float(first[i]))]; print(f"  way {w} {n:10s} {g[0]:5.0f} ({g[1]:.0f} to {g[2]:.0f}) g   first in {first[i]:3.0f} %   less than today in {less[n]:.0f} %, more in {more[n]:.0f} %")
            if w == 1:
                for k, t in ((0, "soil of the core must be pressed aside"), (1, "soil rides up the thread")): h = slice(100 * k, 100 * k + 100); print(f"      only '{t}': " + ", ".join(f"{n} {np.median(W[n][h])/.00981:.0f}" for n in PT))
    json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "rank.json"), "w"), indent=0)
