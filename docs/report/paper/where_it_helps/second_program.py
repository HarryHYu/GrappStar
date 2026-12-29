"""Second, independent program, written from INPUTS.md only. One case at a time.
The changes 1 and 2 at the end of INPUTS.md were put in afterwards by the writer of the first program, line by line in this other style."""
import csv, math, sys
from multiprocessing import Pool
import numpy as np

KG = [2, 3, 5, 7, 10, 15, 20, 30, 45, 60]
#            s1 (mid, low, high)  d1 (mid, low, high)  T low, high   g   d1 grows for small rovers
GROUND = {
    "dry sand":    ((1.3, .5, 2.3), (.65, .3, 1.2),  (.09, .35), 9.81, False),
    "moist sand":  ((1.0, .5, 2.0), (.50, .25, 1.0), (.14, .45), 9.81, False),
    "garden soil": ((0.9, .4, 1.8), (.55, .25, 1.1), (.10, .40), 9.81, False),
    "mud":         ((1.0, .5, 2.0), (.80, .4, 1.6),  (0., .40), 9.81, True),
    "Moon dust":   ((1.3, .5, 2.3), (.65, .3, 1.2),  (.09, .35), 1.62, False)}
ANCHOR = {6: (.4, .8), 40: (.8, 1.5), 75: (.8, 2.0), 200: (1.5, 4.), 1000: (5., 12.)}
ANCHOR_MUD = {6: (.4, .8), 40: (.8, 1.5), 75: (1., 2.5), 200: (2., 5.), 1000: (6., 14.)}
LOOKS = {"base": (None, 1/3), "rope 0.55 m up": (.55, 1/3), "limit one half": (None, .5),
         "no limit": (None, 1e9), "CHECK: the first, wrong sign in tipping": (None, 1/3)}


def spread(mid, low, high, z):
    return mid * (high/mid)**(z/1.645) if z > 0 else mid * (mid/low)**(z/1.645)


def curve(at03, at1, d):
    if d <= 1:
        v = at03 + (at1 - at03) * ((d - .3)/.7)**1.5
    else:
        v = at1 * (1 + (d - 1)/.5)
    return max(v, at03)


def draw(r):
    """All random numbers of one rover and its five anchors."""
    c = dict(d=r.uniform(.3, 1.5))
    c["b"] = math.radians(r.uniform(0, 2) if r.random() < .5 else r.uniform(2, 20))
    c["dead"] = r.random() < .15
    c["zs"], c["zd"] = r.normal(), r.normal()
    c["d0"], c["uT"], c["k"], c["h"] = r.uniform(.05, .20), r.random(), r.uniform(.6, 1.1), r.uniform(.15, .5)
    c["anchors"] = {a: (r.random(), r.normal(), r.random()) for a in ANCHOR}
    return c


def play(ground, M, c, talk=False):
    """None if not stuck, else (wheels only, {(look, anchor): (rope only, rope and wheels)})."""
    s1t, d1t, Tt, g, grows = GROUND[ground]
    small = (5/M)**.15
    s0 = spread(.72, .5, .97, c["zs"])
    s1 = spread(*s1t, c["zs"]) * small
    S = curve(s0, s1, c["d"])
    d1 = spread(*d1t, c["zd"]) * (small if grows else 1)
    D = curve(c["d0"], d1, c["d"])
    T = Tt[0] + (Tt[1] - Tt[0]) * c["uT"]
    x = D - T
    cb, sb = math.cos(c["b"]), math.sin(c["b"])
    if not c["dead"] and x*cb + sb <= 0:
        return None
    wheels = (not c["dead"]) and c["k"]*D*cb - T*cb - sb <= 0
    L = .30 * (M/5)**(1/3)
    out = {}
    for look, (height, carry) in LOOKS.items():
        for a, (um, z, usit) in c["anchors"].items():
            lo, hi = (ANCHOR_MUD if ground == "mud" else ANCHOR)[a]
            m = lo + (hi - lo)*um
            sits = usit < (.85 if ground == "dry sand" else .70)
            W = (M + m) * g
            need_rope = W * (S*cb + sb)
            need_both = need_rope if c["dead"] else min(need_rope, W * (x*cb + sb))
            hold = a * math.exp(.55*z) if sits else .1*a
            hold = hold * (1 - math.tan(c["b"])/math.tan(math.radians(35)))
            h = c["h"]*L if height is None else height
            sink = c["d"] * .06*(M/5)**.29
            h = max(h - sink, 0) + .6 * sink
            sign = -1 if look.startswith("CHECK") else 1
            tip = W * (.5*L*cb + sign*.35*L*sb) / h * 2/3
            can = min(hold, 1.25*a, tip)
            ok = m <= carry*M
            out[look, a] = (ok and can >= need_rope, ok and can >= need_both)
            if talk and look == "base":
                print(f"   anchor {a}: m={m:.3f} hold={hold:.2f} winch={1.25*a:.2f} tip={tip:.2f} "
                      f"N_rope={need_rope:.2f} N_both={need_both:.2f} carries={ok} -> {out[look, a]}")
    if talk:
        print(f"   s0={s0:.4f} s1={s1:.4f} S={S:.4f} d1={d1:.4f} D={D:.4f} T={T:.3f} x={x:.4f} L={L:.4f} wheels_only={wheels}")
    return wheels, out


def box(job):
    ground, M, n, seed = job
    r = np.random.default_rng([seed, list(GROUND).index(ground), M])
    got = tried = nw = ndead = 0
    cnt = {(l, a): [0, 0, 0] for l in LOOKS for a in ANCHOR}
    while got < n:
        c = draw(r); tried += 1
        res = play(ground, M, c)
        if res is None:
            continue
        got += 1; ndead += c["dead"]
        w, out = res
        nw += w
        for key, (ro, rw) in out.items():
            cnt[key][0] += ro; cnt[key][1] += rw; cnt[key][2] += (ro or rw) and not w
    return ground, M, 100*nw/n, {k: [100*v/n for v in vs] for k, vs in cnt.items()}, got/tried, ndead/n


def checks():
    q = {a: (.5, 0., 0.) for a in ANCHOR}
    base = dict(d=1., b=0., dead=False, zs=0., zd=0., d0=.1, uT=.5, k=.75, h=.3, anchors=q)
    for name, g, M, ch in [
        ("1 dry sand 5 kg, axles, level, all middles", "dry sand", 5, {}),
        ("2 same with d=1.5, b=10 deg", "dry sand", 5, dict(d=1.5, b=math.radians(10))),
        ("3 mud 20 kg, d=0.65, zs=1.645, zd=-1.645, b=5 deg, dead", "mud", 20,
         dict(d=.65, zs=1.645, zd=-1.645, b=math.radians(5), dead=True)),
        ("4 Moon dust 10 kg, axles, 40 N does not sit", "Moon dust", 10,
         dict(anchors={**q, 40: (.5, 0., 1.)})),
        ("5 garden soil 30 kg, d=0.3, b=15 deg, T=0.15: backs out", "garden soil", 30,
         dict(d=.3, b=math.radians(15), uT=0.)),
        ("6 moist sand, d=0.3, level: not stuck", "moist sand", 5, dict(d=.3))]:
        print(name); r = play(g, M, {**base, **ch}, True)
        if r is None: print("   not stuck")


if __name__ == "__main__":
    if sys.argv[1:] == ["check"]:
        checks(); sys.exit()
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 2000
    name = sys.argv[2] if len(sys.argv) > 2 else "second.csv"
    seed = int(sys.argv[3]) if len(sys.argv) > 3 else 20261229
    with Pool(2) as p:
        res = p.map(box, [(g, M, n, seed) for g in GROUND for M in KG], chunksize=1)
    with open(name, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow("ground,kg,anchor_N,wheels_only,rope_only,rope_and_wheels,only_because_of_anchor".split(","))
        for g, M, nw, cnt, *_ in res:
            for a in ANCHOR:
                w.writerow([g, M, a] + [round(v, 3) for v in [nw] + cnt["base", a]])
    print("means over 50 boxes: rope only, rope+wheels, only because of anchor")
    for l in LOOKS:
        for a in ANCHOR:
            print(f"{l:26s}{a:5d}", *("%6.2f" % np.mean([x[3][l, a][i] for x in res]) for i in range(3)))
    for g in GROUND:
        q = [x for x in res if x[0] == g]
        print(f"{g:12s} wheels {np.mean([x[2] for x in q]):.1f} stuck share {np.mean([x[4] for x in q]):.3f} dead among stuck {np.mean([x[5] for x in q]):.3f}")
        for a in ANCHOR:
            print(f"   {a:5d} only because:", *("%5.1f" % x[3]["base", a][2] for x in q))
