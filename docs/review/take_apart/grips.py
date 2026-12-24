"""Can a hand get a part out? For a part (or a group) that leaves along d, with the parts round it that are still there:

  push finger / pencil / driver   from behind: a round stick stands on a face that looks against d (radius 7 / 3.9 / 1.6 mm, 45 / 110 / 75 long)
  pull fingers                    two finger tips (radius 6, 25 long) on two opposite sides of the part
  hook finger                     a finger tip (radius 6) from the side under an edge that looks against d
  pull pliers                     two jaws (radius 2.2, 45 long along d) on two opposite sides, at most 25 mm apart, 5 mm deep

  lever driver                    a thin blade (radius 0.8, straight in from 130 mm away: 40 would also fit inside a closed hollow) that comes in from the side or slantwise from the way out and stands under an edge that looks against d

Points are thrown on the surface of the part. A grip counts when nothing is in its way (2 mm3). The number is how many places were found: 1 or 2 = hardly, 0 = none.
It says nothing about how HARD the part sits."""
import numpy as np
import manifold3d as m3

MESH = lambda s: (lambda q: (np.asarray(q.vert_properties)[:, :3].astype(float), np.asarray(q.tri_verts)))(s.to_mesh())


def frame(a):
    a = np.asarray(a, float) / np.linalg.norm(a)
    t = np.eye(3)[np.argmin(np.abs(a))]
    u = np.cross(a, t); u /= np.linalg.norm(u)
    return u, np.cross(a, u), a


def stick(p, a, r, l):
    u, v, w = frame(a)
    M = np.c_[u, v, w, p]
    return m3.Manifold.cylinder(l, r, r, 14).transform(M)


def cut(s, c, R):
    lo, hi = np.array(s.bounding_box()[:3]), np.array(s.bounding_box()[3:])
    if (lo > c + R).any() or (hi < c - R).any():
        return None
    return s


def grips(Q, fixed, d, n=500, seed=1):
    """Q one solid, fixed a list of solids"""
    rng = np.random.default_rng(seed)
    d = np.asarray(d, float) / np.linalg.norm(d)
    V, F = MESH(Q)
    T = V[F]
    N = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])
    A = np.linalg.norm(N, axis=1)
    N = N / np.maximum(A, 1e-12)[:, None]
    lo, hi = np.array(Q.bounding_box()[:3]) - 125, np.array(Q.bounding_box()[3:]) + 125
    box = m3.Manifold.cube(tuple(hi - lo)).translate(tuple(lo))
    fx = [q for q in (cut(f, (lo + hi) / 2, (hi - lo) / 2) for f in fixed) if q is not None]
    bb = [(np.array(f.bounding_box()[:3]), np.array(f.bounding_box()[3:]), f) for f in [*fx, Q]]

    def free(s):
        a, b = np.array(s.bounding_box()[:3]), np.array(s.bounding_box()[3:])
        return all((l > b).any() or (h < a).any() or (s ^ f).volume() < 2.0 for l, h, f in bb)

    def pick(mask, k):
        w = np.where(mask, A, 0.0)
        if w.sum() < 1e-6:
            return np.zeros((0, 3)), np.zeros((0, 3))
        i = rng.choice(len(A), k, p=w / w.sum())
        a, b = rng.random((2, k))
        f = a + b > 1
        a[f], b[f] = 1 - a[f], 1 - b[f]
        return T[i, 0] + a[:, None] * (T[i, 1] - T[i, 0]) + b[:, None] * (T[i, 2] - T[i, 0]), N[i]
    out = dict(push_finger=0, push_pencil=0, push_driver=0, hook_finger=0, pull_fingers=0, pull_pliers=0, lever_driver=0)
    P, _ = pick(N @ d < -0.75, n // 2)
    for p in P:
        for k, r, l in (("push_finger", 7.0, 45), ("push_pencil", 3.9, 110), ("push_driver", 1.6, 75)):
            if free(stick(p - 0.15 * d, -d, r, l)):
                out[k] += 1
        u, v, _ = frame(d)
        for a in np.arange(0, 2 * np.pi, np.pi / 6):
            e = np.cos(a) * u + np.sin(a) * v
            if free(stick(p - 6.2 * d - 4.0 * e, e, 6.0, 34)):
                out["hook_finger"] += 1
                break
        if lever(p, d, u, v, free):
            out["lever_driver"] += 1
    P, M = pick(np.abs(N @ d) < 0.35, n)
    fi = [k for k in range(len(P)) if free(stick(P[k] + 0.15 * M[k], M[k], 6.0, 25))]
    for i in fi:
        for j in fi:
            w = P[j] - P[i]
            if j > i and M[i] @ M[j] < -0.8 and -w @ M[i] > 0 and 1 < -(w @ M[i]) < 80 and np.linalg.norm(w + (-(w @ M[i])) * M[i]) < 10:
                out["pull_fingers"] += 1
                break
    pl = [k for k in range(len(P)) if free(stick(P[k] + 2.4 * M[k] - 5.0 * d, d, 2.2, 45))]
    for i in pl:
        for j in pl:
            w = P[j] - P[i]
            if j > i and M[i] @ M[j] < -0.8 and 0.5 < -(w @ M[i]) < 25 and np.linalg.norm(w + (-(w @ M[i])) * M[i]) < 5:
                out["pull_pliers"] += 1
                break
    return out


def lever(p, d, u, v, free):
    for up in (0.0, 0.5, 0.87):
        for a in np.arange(0, 2 * np.pi, np.pi / 6):
            e = up * d + (1 - up * up) ** 0.5 * (np.cos(a) * u + np.sin(a) * v)
            q = p - 0.95 * d                                              # the tip lies under the edge, the blade goes out along e and has to miss the part itself
            if free(stick(q, e, 0.8, 130)):
                return True
    return False


def words(g):
    k = {k: v for k, v in g.items() if v > 0}
    return ", ".join(f"{a.replace('_', ' ')} {b}" for a, b in k.items()) or "NOTHING GETS THERE"
