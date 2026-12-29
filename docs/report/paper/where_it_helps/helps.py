"""Where does an anchor plus winch free a stuck rover that its own wheels do not? Rules and sources: INPUTS.md. CALCULATED FROM GUESSES, nothing was tested.
python helps.py  -> map.csv, looks.csv, numbers.txt. Needs numpy only. The picture: picture.py. The check in the rescue yard: yard_check.py."""
import csv, os, sys, numpy as np
H = os.path.dirname(os.path.abspath(__file__))
KG = (2, 3, 5, 7, 10, 15, 20, 30, 45, 60); SIZE = (6, 40, 75, 200, 1000)
# ground: gravity, wheels still in to the axles s1, drag of turning wheels d1, own push T, d1 grows for small rovers
GROUND = {"dry sand": (9.81, (1.3, .5, 2.3), (.65, .3, 1.2), (.09, .35), 0), "moist sand": (9.81, (1., .5, 2.), (.5, .25, 1.), (.14, .45), 0),
          "garden soil": (9.81, (.9, .4, 1.8), (.55, .25, 1.1), (.10, .40), 0), "mud": (9.81, (1., .5, 2.), (.8, .4, 1.6), (0., .40), 1), "Moon dust": (1.62, (1.3, .5, 2.3), (.65, .3, 1.2), (.09, .35), 0)}
KIT = {6: (.4, .8), 40: (.8, 1.5), 75: (.8, 2.), 200: (1.5, 4.), 1000: (5., 12.)}; MUD = {75: (1., 2.5), 200: (2., 5.), 1000: (6., 14.)}
BASE = dict(sits=None, carry=1/3, back=(.6, 1.1), rope=None, dead=.15, spread=.55, tipping=2/3, need=1., slope=None, depth=(.3, 1.5), drag=1., push=1.)


def span(mid, z):
    """middle, 5 % and 95 % -> draw"""
    a, b, c = mid; return np.where(z > 0, a*(c/a)**(z/1.645), a*(a/b)**(z/1.645))


def grow(d, a, b, over):
    """share of the weight at depth d (wheel radii): a at 0.3, b in to the axles, over times b at 1.5"""
    t = np.clip((d-.3)/.7, 0, 1)**1.5; return np.where(d <= 1, a+(b-a)*t, b*(1+(over-1)*(d-1)/.5))


def stuck(kg, ground, n, r, **o):
    """n rovers that cannot drive on. All that does not depend on the anchor"""
    q = dict(BASE, **o); g, s1, d1, push, small = GROUND[ground]; keep = []; have = drawn = 0
    while have < n:
        k = 2*n; f = (5/kg)**.15
        d = r.uniform(*q["depth"], k); b = np.radians(np.where(r.random(k) < .5, r.uniform(0, 2, k), r.uniform(2, 20, k))) if q["slope"] is None else np.full(k, np.radians(q["slope"]))
        z = r.standard_normal(k); s0 = span((.72, .5, .97), z); S = np.maximum(grow(d, s0, f*span(s1, z), 2), s0)
        D = grow(d, r.uniform(.05, .2, k), q["drag"]*(f if small else 1)*span(d1, r.standard_normal(k)), 2); T = q["push"]*r.uniform(*push, k)
        x = D-T; dead = r.random(k) < q["dead"]; back = (r.uniform(*q["back"], k)*D-T)*np.cos(b)-np.sin(b); is_ = dead | (x*np.cos(b)+np.sin(b) > 0)
        w = dict(d=d, b=b, S=S, x=x, dead=dead, own=~dead & (back <= 0)); i = np.flatnonzero(is_)
        if have+len(i) >= n: i = i[:n-have]; drawn += (i[-1]+1)
        else: drawn += k
        keep.append({a: v[i] for a, v in w.items()}); have += len(i)
    w = {a: np.concatenate([p[a] for p in keep]) for a in keep[0]}; w["share_stuck"] = n/drawn; w["g"] = g; w["ground"] = ground; w["kg"] = kg; w["r"] = r; w["q"] = q
    w.update(zh=r.standard_normal(n), usit=r.random(n), um=r.random(n), uh=r.uniform(.15, .5, n)); return w


def pull(w, size):
    """same rovers, one anchor: (rope only frees, rope and turning wheels free, limit N, need N of the best way)"""
    q, kg, b = w["q"], w["kg"], w["b"]; lo, hi = MUD.get(size, KIT[size]) if w["ground"] == "mud" else KIT[size]; m = lo+(hi-lo)*w["um"]; W = (kg+m)*w["g"]; L = .3*(kg/5)**(1/3); c, s = np.cos(b), np.sin(b)
    p = q["sits"] or (.85 if w["ground"] == "dry sand" else .7); hold = np.where(w["usit"] < p, size*np.exp(q["spread"]*w["zh"]), .1*size)*(1-np.tan(b)/np.tan(np.radians(35))); sunk = w["d"]*.06*(kg/5)**.29; h = np.maximum((w["uh"]*L if q["rope"] is None else q["rope"])-sunk, 0)+.6*sunk
    tip = W*(.5*L*c+.35*L*s)/h*q["tipping"]; F = np.minimum(np.minimum(hold, 1.25*size), tip)
    F = np.where(m <= q["carry"]*kg, F, -1.); A = q["need"]*W*(w["S"]*c+s); B = np.where(w["dead"], A, np.minimum(A, q["need"]*W*(w["x"]*c+s))); w["parts"] = (hold, tip, m, W); return F >= A, F >= B, F, B


def box(kg, ground, n, seed, **o):
    r = np.random.default_rng([seed, kg, list(GROUND).index(ground)]); w = stuck(kg, ground, n, r, **o); out = []
    for size in SIZE:
        a, t, F, B = pull(w, size); out.append(dict(ground=ground, kg=kg, anchor_N=size, wheels_only=100*w["own"].mean(), rope_only=100*a.mean(), rope_and_wheels=100*t.mean(), only_because_of_anchor=100*((a | t) & ~w["own"]).mean(), need_middle_N=float(np.median(B)), can_carry=100*(F >= 0).mean(), share_stuck=100*w["share_stuck"]))
    return out


def table(n, seed=1, **o): return [q for g in GROUND for kg in KG for q in box(kg, g, n, seed, **o)]
def mean(t, k="only_because_of_anchor", **w): v = [q[k] for q in t if all(q[a] in (b if isinstance(b, tuple) else (b,)) for a, b in w.items())]; return float(np.mean(v))
LOOKS = [("as written in INPUTS.md", {}), ("thrown as today: sits in 15 of 100", dict(sits=.15)), ("sits always", dict(sits=1.)), ("rope 0.55 m up, as our launcher of today", dict(rope=.55)), ("carries half of its weight", dict(carry=.5)), ("carries anything", dict(carry=1e9)),
         ("tipping never matters", dict(tipping=1e9)), ("level ground", dict(slope=0)), ("15 degrees uphill", dict(slope=15)), ("wheels in 0.3 to 0.7 of the radius", dict(depth=(.3, .7))), ("wheels in to the axles and deeper", dict(depth=(1., 1.5))), ("motors never dead", dict(dead=0.)), ("motors always dead", dict(dead=1.)),
         ("drag of turning wheels 1.5 times", dict(drag=1.5)), ("drag of turning wheels two thirds", dict(drag=2/3)), ("own push of the wheels half", dict(push=.5)), ("backing out easier, k 0.3 to 0.8", dict(back=(.3, .8))), ("backing out harder, k 0.7 to 1.1", dict(back=(.7, 1.1))), ("all needed pulls 1.5 times", dict(need=1.5)), ("all needed pulls two thirds", dict(need=2/3))]
if __name__ == "__main__":
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 4000; t = table(n)
    with open(H+"/map.csv", "w", newline="") as f: w = csv.DictWriter(f, t[0]); w.writeheader(); w.writerows({k: round(v, 1) if isinstance(v, float) else v for k, v in q.items()} for q in t)
    o = [f"{n} stuck rovers in each of {len(GROUND)*len(KG)} boxes = {n*len(GROUND)*len(KG)} rovers, each with {len(SIZE)} anchors and 3 ways. CALCULATED FROM GUESSES.", "", "OF 100 STUCK ROVERS, FREE ONLY BECAUSE OF THE ANCHOR"]
    for s in SIZE:
        o.append(f"\nanchor holds {s} N       "+"".join(f"{k:>5}" for k in KG)+"  kg")
        for g in GROUND: o.append(f"  {g:20s} "+"".join(f"{mean(t, ground=g, kg=k, anchor_N=s):5.0f}" for k in KG))
    o.append("\nTHREE WAYS, mean of all weights: wheels only | "+" | ".join(f"{s} N rope only / with wheels" for s in SIZE))
    for g in GROUND: o.append(f"  {g:14s} {mean(t, 'wheels_only', ground=g):3.0f} | "+" | ".join(f"{mean(t, 'rope_only', ground=g, anchor_N=s):3.0f} / {mean(t, 'rope_and_wheels', ground=g, anchor_N=s):3.0f}" for s in SIZE))
    o.append("\nneeded pull, middle, N, light set (40 N): "+"  ".join(f"{g}: "+"/".join(f"{mean(t, 'need_middle_N', ground=g, kg=k, anchor_N=40):.0f}" for k in (5, 10, 30, 60)) for g in GROUND)+"  at 5/10/30/60 kg")
    o.append("\nIF ONE THING IS DIFFERENT: free only because of the anchor, mean over all grounds and weights | the same for 5 to 15 kg in dry sand"); L = []
    for nm, k in LOOKS:
        u = table(max(n//4, 1000), 2, **k); a = [mean(u, anchor_N=s) for s in SIZE]; b = [mean(u, anchor_N=s, ground="dry sand", kg=(5, 7, 10, 15)) for s in SIZE]; L.append([nm]+[round(x, 1) for x in a+b]); o.append(f"  {nm:42s}"+"".join(f"{x:5.0f}" for x in a)+"  |"+"".join(f"{x:5.0f}" for x in b))
    with open(H+"/looks.csv", "w", newline="") as f: w = csv.writer(f); w.writerow(["look"]+[f"all_{s}N" for s in SIZE]+[f"drysand_5to15kg_{s}N" for s in SIZE]); w.writerows(L)
    open(H+"/numbers.txt", "w").write("\n".join(o)+"\n"); print("\n".join(o))
