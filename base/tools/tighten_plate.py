"""When the packer (print_sets) finds no layout with the whole brim 3 mm inside the bed: take the layout that is there and push the parts together,
half a millimetre and a few degrees at a time.      python -m tools.tighten_plate FILE.3mf OUT.json [seeds]      (needs shapely)
OUT.json: {part: [turn in degrees, x, y]}, measured from where the part lies in FILE. print_sets.make('strong') uses base/print_sets/places_strong.json."""
import json, math, os, random, sys, time
from concurrent.futures import ProcessPoolExecutor
import numpy as np
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE)
BED, EDGE, BRIM, APART = 256.0, 3.05, 8.0, 14.5          # APART: nearest two parts may stand, as in the plates before (their brims may touch, a brim never touches a part)


def outlines(fn):
    import manifold3d as m3
    from shapely import Polygon, union_all
    from tools import ready_to_print as R
    out = {}
    for n, v, t in R.read(fn):
        P = m3.Manifold(m3.Mesh(np.asarray(v, np.float32), np.asarray(t, np.uint32))).project().to_polygons()
        P = sorted((Polygon(np.asarray(p)).buffer(0) for p in P if len(p) > 2), key=lambda q: -q.area)
        out[n] = Polygon(union_all(P[:1]).exterior).simplify(0.05)          # holes do not matter for the room between parts
    return out


def one(arg):
    from shapely.affinity import rotate, translate
    S, seed, secs = arg
    rnd, names = random.Random(seed), list(S)
    lo, hi = EDGE + BRIM, BED - EDGE - BRIM
    pos = {n: [0.0, 0.0, 0.0] for n in names}
    at = lambda n, p: translate(rotate(S[n], p[0], origin="centroid"), p[1], p[2])
    now = {n: S[n] for n in names}

    def cost(n, g):
        b = g.bounds
        c = 3 * sum(max(0.0, q) ** 2 for q in (lo - b[0], lo - b[1], b[2] - hi, b[3] - hi))
        for m in names:
            if m != n:
                o = now[m].bounds
                if b[0] - o[2] < APART and o[0] - b[2] < APART and b[1] - o[3] < APART and o[1] - b[3] < APART:
                    c += max(0.0, APART + 0.02 - g.distance(now[m])) ** 2 + (50 + g.intersection(now[m]).area if g.intersects(now[m]) else 0)
        return c
    end, T, k = time.time() + secs, 4.0, 0
    while time.time() < end:
        k += 1
        T = 4.0 * max(0.002, (end - time.time()) / secs) ** 2
        n = rnd.choice(names)
        p = list(pos[n])
        w = rnd.choice((0.5, 2.0, 8.0))
        p[1] += rnd.gauss(0, w)
        p[2] += rnd.gauss(0, w)
        if rnd.random() < 0.4:
            p[0] += rnd.choice((rnd.gauss(0, 4), rnd.gauss(0, 30), 90, 180))
        if rnd.random() < 0.03:                              # a small part jumps anywhere
            p[1:] = [p[1] + rnd.uniform(-200, 200), p[2] + rnd.uniform(-200, 200)]
        g = at(n, p)
        d = cost(n, g) - cost(n, now[n])
        if d <= 0 or rnd.random() < math.exp(-d / T):
            pos[n], now[n] = p, g
        if k % 300 == 0 and sum(cost(q, now[q]) for q in names) == 0:
            return 0.0, seed, {q: [round(a, 3) for a in pos[q]] for q in names}
    return sum(cost(q, now[q]) for q in names), seed, {q: [round(a, 3) for a in pos[q]] for q in names}


if __name__ == "__main__":
    S = outlines(sys.argv[1])
    first, many, secs = (int(x) for x in (sys.argv[3] if len(sys.argv) > 3 else "0:8:50").split(":"))
    with ProcessPoolExecutor(4) as ex:
        best = min(ex.map(one, [(S, s, secs) for s in range(first, first + many)]), key=lambda r: r[0])
    print("left over", round(best[0], 3), "seed", best[1])
    if best[0] == 0:
        json.dump({n: [*p, *[round(q, 4) for q in S[n].centroid.coords[0]]] for n, p in best[2].items()}, open(sys.argv[2], "w"), indent=1)
        print("written", sys.argv[2])
