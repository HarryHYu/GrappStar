"""Thrown 3 to 5 m and then pulled 50 cm from the front: how many of 100 hold?   python thrown.py > thrown.txt   The big scoop. 100 throws a line, the same throws for every shape.
Landing: 5 to 6.6 m/s, coming down at 35 to 55 degrees, away from the hand.  "tumbling" = any pose, turning up to 10 rad/s.  "rope behind" = the arm's end trails toward the hand, give or take 30 degrees, rolled any way.
On landing the sand also has to be pushed out of the way fast (1.1 x density x speed squared, as others found for fast wheels and plates).  Holds = after 50 cm the line carries at least half of what today's scoop carries when set down straight in the same sand."""
from compare import *; Rt = trimesh.transformations.rotation_matrix; N = 100
S = {"as it is": {}, "120 g of coins on the blade": D["120 g of coins on the middle of the blade"], "flat V + 40 g at the nose": D["V 20 up + 40 g nose"], "two blades, no wrong side": dict(two=1, nose_g=.01), "two blades + 60 g on each": dict(two=1, nose_g=.01, both=60.)}
B_, REF = {}, {}
def make(nm):
    q = {**E, **S[nm]}; ex = list(q.pop("extra", ())); g = q.pop("both", 0); p = SC.par(.8125, **q)
    if g: ex += [(g, (75., 0, 4.)), (g, mirror(p, [[75., 0, 4.]])[0])]
    return body(p, extra=ex)
def sand(k, kind): so, st, mu = sands(N)[k]; return (((*so[:3], 0., so[4], so[5]), 1.) if kind == "stirred" else (so, .4 if kind == "skin x0.4" else 1.)) + (st, mu)
def job(a):
    nm, k, kind, how = a
    if nm not in B_: B_[nm] = make(nm)
    if "as it is" not in B_: B_["as it is"] = make("as it is")
    so, cut, st, mu = sand(k, kind)
    if (k, kind) not in REF: l, _, _ = go(B_["as it is"], so, 0.5, k=st, cut=cut, mu=mu, way=.5); REF[k, kind] = l[-25:, 1].mean()
    b = B_[nm]; r = np.random.default_rng(1000+k); v = r.uniform(5, 6.6); g = math.radians(r.uniform(35, 55)); az = r.normal(0, .07); w = r.normal(size=3); w *= r.uniform(0, 10)/np.linalg.norm(w)
    q = r.normal(size=4); e = r.normal(0, 30/57.3, 2); roll = r.uniform(0, 2*math.pi); R = Rt(0, [1, 0, 0]); R = trimesh.transformations.quaternion_matrix(q/np.linalg.norm(q))[:3, :3]
    if how == "rope behind": al = math.atan2(b["eye"][2], b["eye"][0]); R = (Rt(e[1], [0, 0, 1])@Rt(e[0]-math.radians(20), [0, 1, 0])@Rt(roll, [1, 0, 0])@Rt(al, [0, 1, 0]))[:3, :3]; w *= .3
    X = np.array([0, 0, .002-(b["verts"]@R.T)[:, 2].min()]); y0 = np.array([-v*math.cos(g), v*math.cos(g)*az, -v*math.sin(g), *w]); R = np.ascontiguousarray(R)
    sp = np.array([st, so[0], .5, mu, so[3], so[4], cut, 1., 1.1]); arg = (b["C"], b["N"], b["A"], b["E"], b["EN"])
    l, X, R = pull(*arg, X, R, b["eye"], b["M"], b["IB"], sp, .0005, .2, 1600, 0, 4., b["tip"], y0); up = R[2, 2]; e1 = l[:, 5].max(); lie = np.degrees(math.atan2(R[2, 1], R[2, 2]))
    l, X, R = pull(*arg, X, R, b["eye"], b["M"], b["IB"], sp, .002, .2, 1, 1250, 4., b["tip"]); T = l[-25:, 1].mean(); d = max(-(X+R@b["tip"])[2], -(X+R@b["tip2"])[2] if "two" in nm else -9)
    return T/REF[k, kind], abs(lie), d, max(e1, l[:, 5].max()), up
if __name__ == "__main__":
    for nm in S: print(f"{nm}: {make(nm)['M']*1e3:.0f} g")
    with Pool(4) as p:
        for how in ("tumbling", "rope behind"):
            for nm in S:
                for kind in ("stirred", "skin x0.4", "skin x1.0"):
                    r = np.array(p.map(job, [(nm, k, kind, how) for k in range(N)], chunksize=5)); ok = r[:, 0] >= .5; a = r[:, 1]
                    print(f"{how:12s} {nm:28s} {kind:10s} holds {100*ok.mean():3.0f}, nose under {100*np.mean(r[:,2] > .045):3.0f}; hold when it holds {np.median(r[ok,0]) if ok.any() else 0:.2f}; lies after landing: within 15 degrees of straight {100*np.mean(a<15):.0f}, 15 to 75 {100*np.mean((a>=15)&(a<75)):.0f}, 75 to 120 {100*np.mean((a>=75)&(a<120)):.0f}, on its back {100*np.mean(a>=120):.0f}; balance error {np.percentile(r[:,3],90):.2f}", flush=True)
