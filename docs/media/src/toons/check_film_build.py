"""Does a part go through another one while the machine comes together in bu1c and bu2c? The exact shapes, on the exact ways of film_build.py (with the turning), 40 looks a second; counted is what two parts share on the way MORE than at home (screws cut their thread).
    python check_film_build.py dart | launcher | labels [every n-th picture]      (needs manifold3d)"""
import sys, os, math, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.dirname(HERE), HERE]
_a = sys.argv
import numpy as np, film, gs_render as Rr, film_base as B, importlib.util, toon as K
_s = open(os.path.join(os.path.dirname(HERE), "check_build.py")).read().split("\nfor a in sys.argv")[0]; C = type(sys)("shapes"); C.__file__ = os.path.join(os.path.dirname(HERE), "check_build.py"); exec(compile(_s, "check_build.py", "exec"), C.__dict__); sys.argv = _a
from mathutils import Matrix, Vector
LIMIT = 2.0
def dart_way(seat, t):
    """where the dart is, seen from its place in the rail, in the frame of the launcher (mm): 3 x 4"""
    o = Matrix.Translation(Vector(B.OFF / 1000) + Vector((0, 0, B.HIGH))); M = np.array(o.inverted() @ B.dart_pose(t, seat) @ seat.inverted() @ o); M[:3, 3] *= 1000; return M[:3]
def main(what):
    Rr.clean(); K._m.clear(); fr = B.take(0.0); plan = fr.PD if what == "dart" else fr.PL; S = C.dart_shapes() if what == "dart" else C.launcher_shapes(); own = {}; T0, T1 = (0.0, B.B2) if what == "dart" else (B.B2, B.DART_IN)
    if what == "launcher":
        import json; M0 = {k: np.array(p["M0"], float) for k, p in json.load(open(os.path.join(C.BP.DATA, "base.json")))["parts"].items()}
        for q in plan:
            for o, base, P, Pi, body in q.items:
                k = o.name[5:].split(".")[0]
                if k in S and k in M0: m = np.array(P @ base); m[:3, 3] *= 1000; m = m @ np.linalg.inv(M0[k]); S[k] = S[k].transform(m[:3])                          # joints as in the film
    if what == "launcher":
        from film_launch import EYE_AT, SH; m = C.m3.Manifold; x, y, _ = EYE_AT; g = SH.GZ; S["watch"] = m.cube((38, 36, 7)).translate((x - 24, y - 18, g)) + m.cylinder(200, 6.5).translate((x - 6, y, g + 4)) + m.cube((50, 98, 43)).translate((x - 31, y - 49, g + 204))      # the camera on its post, plain blocks
    for q in plan:
        for i in q.ids:
            if i in S: own[i] = q
    body = fr.body; still = {i for q in fr.PL if q.name in B.ON_PLATE for i in q.ids}; ids = [i for i in S if i in own] + (["dart"] if what == "launcher" else []); print(what, len(ids), "shapes, not looked at:", sorted(set(S) - set(ids)))
    def pose(i, t):
        if i == "dart":
            return None if t < B.GO + 1.75 else dart_way(fr.seat, t) + np.array([[0, 0, 0, x * 1000] for x in B.aside(t)])
        q = own[i]; on, o, a = q.off(t)
        if not on: return None
        c = q.c * 1000; X = Matrix.Translation(Vector(o) + c) @ Matrix.Rotation(math.radians(q.spin[1]) * a, 4, Vector(q.spin[0]).normalized()) @ Matrix.Translation(-c)
        if i in body:
            b, n = B.body_off(t); c = Vector((-37, 0, -165)); X = Matrix.Translation(Vector(b) + c) @ Matrix.Rotation(math.radians(n), 4, (0, -1, 0)) @ Matrix.Translation(-c) @ X
        if what == "launcher" and i not in still: X = Matrix.Translation(B.aside(t) * 1000) @ X
        return np.array(X)[:3]
    worst, rest, last, n, start = {}, {}, {}, 0, time.time(); E = np.eye(4)[:3]
    for t in np.arange(T0, T1, 1 / 40):
        X = {i: x for i in ids for x in [pose(i, t)] if x is not None}; A = {i: S[i].transform(x) for i, x in X.items()}; bb = {i: np.array(a.bounding_box()) for i, a in A.items()}; k = list(X)
        for a in range(len(k)):
            for b in range(a + 1, len(k)):
                u, v = bb[k[a]], bb[k[b]]
                if (u[:3] > v[3:] - 0.02).any() or (v[:3] > u[3:] - 0.02).any() or own.get(k[a], 1) is own.get(k[b], 2): continue
                rel = np.linalg.inv(np.vstack([X[k[a]], [0, 0, 0, 1]])) @ np.vstack([X[k[b]], [0, 0, 0, 1]]); key = (k[a], k[b])
                if np.abs(rel - np.eye(4)).max() < 1e-3 or (key in last and np.abs(last[key] - rel).max() < 0.05): continue
                last[key] = rel; n += 1; rest.setdefault(key, None)
                if rest[key] is None: rest[key] = (S[k[a]] ^ S[k[b]]).volume()
                q = (A[k[a]] ^ A[k[b]]).volume() - rest[key]
                if q > LIMIT: w = worst.setdefault(key, [0, 0, t, t]); w[3] = t; w[:2] = (q, t) if q > w[0] else w[:2]
    print(n, "pairs measured in", round(time.time() - start), "s; go through each other:", len(worst))
    for k, w in sorted(worst.items(), key=lambda q: -q[1][0])[:40]: print("  %s | %s  %.0f mm3 at %.2f s (%.2f to %.2f)" % (*k, *w))


def labels():
    """the labels of the build: each stands free and points into the picture (over_build.py). Where every piece is and what one sees of it: build_places.py; the places of the labels: build_labels.py"""
    import over_build as V
    return V.test()


if sys.argv[1] == "labels": labels()
else: main(sys.argv[1])
