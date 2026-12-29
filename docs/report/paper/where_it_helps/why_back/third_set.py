"""The third sum of WHY_BACK.md as a third set for ../system/chain.py. use(True) switches it on, use(False) off. GUESSES.
Forward: drag = tan(half contact angle) at the full depth. Back: the same, but only for the part deeper than the own track (track 0.1 to 0.3 radii). Push of the wheels 0.20 to 0.45."""
import os, sys, numpy as np; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))+"/../system"); import chain; from why_back import roll
OLD, DRAW = chain.ground, chain.rovers


class Back:
    """stands in the place of k: k x D is the drag on the way back"""
    of = {}
    def __mul__(self, D): return Back.of[id(D)]


def ground(w, d):
    n = {a: b for a, b in w.items() if a != "zg"}; S = OLD(n, d)[0]; s = chain.span((1., .75, 1.33), w["zg"]); T = .2+.25*(w["T"]-.09)/.26; D = roll(d)*s*w.get("more", 1.); track = .1+.2*(w["d0"]-.05)/.15
    Back.of[id(D)] = np.maximum(roll(d-track)*s*w.get("more", 1.), .05); w.setdefault("keep", []).append(D); return np.maximum(S, D), D, T*w.get("grip", 1.)


def rovers(n, seed, q, weights=(5., 7., 10.), two=True, more=1., grip=1.):
    """more, grip: drag and push of the wheels times this. Drawn with the plain numbers of set 1 in it, so the stuck ones are sorted out by the third sum"""
    q = dict(q, drag_turning=1., push=1.); r = np.random.default_rng(seed)
    keep = []; have = 0
    while have < n:
        kg = r.choice(weights, 2*n); k = len(kg); w = dict(kg=kg, d=r.uniform(.3, 1.5, k), b=np.radians(np.where(r.random(k) < .5, r.uniform(0, 2, k), r.uniform(2, 20, k)))*q["slope"]*np.where(r.random(k) < q["down"], -1, 1), d0=r.uniform(.05, .2, k), T=r.uniform(.09, .35, k), zg=r.standard_normal(k), dead=r.random(k) < q["dead"], d1=np.full(k, .65))
        zs = r.standard_normal(k); w["s0"] = chain.span((.72, .5, .97), zs); w["s1"] = (5/kg)**.15*chain.span(chain.S1, zs); w["more"], w["grip"] = np.full(k, more), np.full(k, grip)
        _, D, T = ground(w, w["d"]); w.pop("keep"); i = np.flatnonzero(w["dead"] | ((D-T)*np.cos(w["b"])+np.sin(w["b"]) > 0)); keep.append({a: v[i] for a, v in w.items()}); have += len(i)
    w = {a: np.concatenate([p[a] for p in keep])[:n] for a in keep[0]}
    w.update(ua=r.random(n), ustop=r.uniform(0, 1, n), k=Back(), um=r.random(n), z1=r.standard_normal(n), z2=r.standard_normal((n, 3)), zp=r.standard_normal(n), us=r.random((n, 3)), ul=r.random((n, 3)), uw=r.random((n, 3)), ut=r.uniform(*q["throw_part"], (n, 3)), zd=r.standard_normal((n, 3)), ux=r.random(n), uthere=r.random(n), ul1=r.random(n), guess=r.uniform(.7, 1.4, n), uf=r.random((n, 3)), ua2=r.random((n, 3))); return w


def use(on): chain.ground = ground if on else OLD
if __name__ == "__main__":
    use(True); w = rovers(40000, 1, chain.P); [print(f"{nm:36s}", round(chain.good(chain.pc(chain.play(w, chain.P, **m))), 1)) for nm, m in chain.M.items()]; o = chain.play(w, chain.P, **chain.M["light launcher, cocked by hand"]); print({k: round(float(100*v.mean()), 1) for k, v in o.items()})
