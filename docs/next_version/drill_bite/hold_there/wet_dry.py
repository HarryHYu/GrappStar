"""Settled garden soil after long rain, moist (all our other sums), after some dry days, in a dry summer: how deep, and how much hold? Same two sums as hold.py, same drawn soils.
Only the stickiness c, the hardness q and the weight of the soil change. MEASURED BY OTHERS: c of seven undisturbed ploughed fields, drained to 30, 100 and 300 hPa of suction
(Schjonning 1991, report S 2176, appendix 12, https://dcapub.au.dk/pub/S_beretning_2176_1991.pdf). We use only how much c CHANGES against 100 hPa; its height was measured another way than ours.
GUESSED: hardness goes with c to the power 0.5 to 1; the dry summer (c 2 to 5 times: nobody we could open has measured it); friction angle stays (the report finds no clear trend).
Run: python wet_dry.py > wet_dry.txt (about 2 minutes)"""
import os, sys, json, types; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:] = [p for p in sys.path if os.path.abspath(p or ".") != HERE]          # another folder has a hold.py too
_ = types.ModuleType("hold_there"); _.__file__ = HERE + "/hold.py"; sys.modules["hold_there"] = _; exec(compile(open(_.__file__, encoding="utf-8").read(), _.__file__, "exec"), _.__dict__); globals().update({k: v for k, v in vars(_).items() if k[:2] != "__" and k != "HERE"})
import ranges, soil
C30 = (23.6, 25.3, 18.9, 32.1, 44.4, 33.7, 33.4); C100 = (25.1, 44.5, 34.9, 56.6, 62.3, 58.2, 77.3); C300 = (19.8, 68.9, 59.1, 98.6, 92.9, 76.9, 43.9)
WET = [a / b for a, b in zip(C30, C100)]; DRYER = [a / b for a, b in zip(C300, C100)]
STATE = {"after long rain": (lambda r: WET[r.integers(7)], 1e3), "moist": (lambda r: 1., 0.), "some dry days": (lambda r: DRYER[r.integers(7)], -3e2), "dry summer": (lambda r: math.exp(r.uniform(math.log(2), math.log(5))), -1.5e3)}
def turn(so, st, r):
    f, dg = STATE[st]; k = f(r); so = dict(so); so["c"] *= k; q = k ** r.uniform(.5, 1); so["q"] *= q; so["qs"] = so["qs"] * q; so["g"] += dg; return so
def there(a):
    st, sec = a; o = []; r2 = np.random.default_rng(4); r3 = np.random.default_rng(8)
    for so, kind, c, k, mu, rng in draws("settled loam", sec, 200, 400):          # 800 soils: with 80, as in hold.py, the middle of the second sum jumps between 3 and 10 N
        so = turn(so, st, r3); P5 = prep(so, kind, sec, rng); F = tab(so, kind, sec, c, k); L = t.one((F, P5, mu, (90., True)))[0][-1][1]; h = second if sec else first; tp = 20 * r2.random(); o.append((L, h(so, L, tp), h(so, 20, tp)))
    return a, np.array(o)
def deep(st):
    dart_hold.wedge = soil.wedge; rng = np.random.default_rng(1); r3 = np.random.default_rng(8); o = []
    for _ in range(400): so, kw = ranges.draw(rng, "settled moist loam"); f, dg = STATE[st]; loss = rng.uniform(0, 8); so = dict(so, c=so["c"] * f(r3), g=so["g"] + dg); o.append(ranges.force(so, kw, DART, loss))
    return st, np.array(o)
if __name__ == "__main__":
    print("stickiness against 100 hPa, seven fields: 30 hPa", [round(x, 2) for x in WET], "300 hPa", [round(x, 2) for x in DRYER])
    with Pool() as p: A = dict(p.map(there, [(s, k) for s in STATE for k in (0, 1)], chunksize=1)); D = dict(p.map(deep, STATE, chunksize=1))
    J = {}; q = lambda v: [round(float(x), 1) for x in np.percentile(v, (10, 50, 90))]
    for s in STATE:
        J[s] = dict(deep=q(D[s]), sums=[dict(past20=round(float(100 * (A[s, k][:, 0] >= 20).mean())), full=round(float(100 * (A[s, k][:, 0] >= 55).mean())), mm=q(A[s, k][:, 0]), there=q(A[s, k][:, 1]), at20=q(A[s, k][:, 2])) for k in (0, 1)])
        print(f"== {s}\n   all the way in: {J[s]['deep']} N")
        for k in (0, 1): print("   " + ("first ", "second")[k], J[s]["sums"][k])
    json.dump(J, open(HERE + "/wet_dry.json", "w"), indent=0)
