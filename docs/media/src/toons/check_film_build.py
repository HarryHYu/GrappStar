"""Does a part go through another one while the machine comes together in bu1 and bu2? The exact shapes, on the exact ways of film_build.py (with the turning), 40 looks a second; counted is what two parts share on the way MORE than at home (screws cut their thread).
    python check_film_build.py dart | launcher | labels [every n-th picture]      (needs manifold3d)"""
import sys, os, math, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.dirname(HERE), HERE]
_a = sys.argv
import numpy as np, film, gs_render as Rr, film_build as B, importlib.util, toon as K
_s = open(os.path.join(os.path.dirname(HERE), "check_build.py")).read().split("\nfor a in sys.argv")[0]; C = type(sys)("shapes"); C.__file__ = os.path.join(os.path.dirname(HERE), "check_build.py"); exec(compile(_s, "check_build.py", "exec"), C.__dict__); sys.argv = _a
from mathutils import Matrix, Vector
LIMIT = 2.0
def about_axis(seat, deg):
    """the dart turned round its own long axis, in the frame of the launcher (mm)"""
    c = (seat.to_translation() - Vector(B.OFF / 1000) - Vector((0, 0, B.HIGH))) * 1000; q = seat.to_3x3(); return Matrix.Translation(c) @ (q @ Matrix.Rotation(math.radians(deg), 3, "X") @ q.transposed()).to_4x4() @ Matrix.Translation(-c)
def main(what):
    Rr.clean(); K._m.clear(); fr = B.take(0.0); plan = fr.PD if what == "dart" else fr.PL; S = C.dart_shapes() if what == "dart" else C.launcher_shapes(); own = {}; T0, T1 = (0.0, 23.7) if what == "dart" else (B.B2, B.DART_IN)
    if what == "launcher":
        import json; M0 = {k: np.array(p["M0"], float) for k, p in json.load(open(os.path.join(C.BP.DATA, "base.json")))["parts"].items()}
        for q in plan:
            for o, base, P, Pi, body in q.items:
                k = o.name[5:].split(".")[0]
                if k in S and k in M0: m = np.array(P @ base); m[:3, 3] *= 1000; m = m @ np.linalg.inv(M0[k]); S[k] = S[k].transform(m[:3])                          # joints as in the film
    if what == "launcher":
        from film_launch import EYE_AT, SH; m = C.m3.Manifold; x, y, _ = EYE_AT; g = SH.GZ; S["watch"] = m.cube((38, 36, 7)).translate((x - 24, y - 18, g)) + m.cylinder(200, 6.5).translate((x - 6, y, g + 4)) + m.cube((41, 70, 46)).translate((x - 21, y - 35, g + 200))      # the camera on its post, plain blocks
    for q in plan:
        for i in q.ids:
            if i in S: own[i] = q
    body = set(B.page()("launcher")) | {"winch_line_pack"}; ids = [i for i in S if i in own] + (["dart"] if what == "launcher" else []); print(what, len(ids), "shapes, not looked at:", sorted(set(S) - set(ids)))
    seat = np.array(fr.seat.to_3x3()); ax = -seat[:, 0]
    def pose(i, t):
        if i == "dart":
            if t < B.B2 + 2.4: return None
            if t < B.DART_IN - 1.7: return np.array((Matrix.Translation(Vector(ax * B.far_at(t) * 1000)) @ about_axis(fr.seat, 360 * B.soft((t - B.B2 - 2.3) / 5.9))))[:3]
            c = B.DART_IN; gap = 0.030; far = gap if t > c - 0.23 else B.FAR - (B.FAR - gap) * B.soft((t - c + 1.7) / 1.47); far = gap * (1 - B.rush((t - c + 0.16) / 0.16)) if t > c - 0.16 else far; return np.c_[np.eye(3), ax * far * 1000]
        q = own[i]; on, o, a = q.off(t)
        if not on: return None
        c = q.c * 1000; X = Matrix.Translation(Vector(o) + c) @ Matrix.Rotation(math.radians(q.spin[1]) * a, 4, Vector(q.spin[0]).normalized()) @ Matrix.Translation(-c)
        if i in body:
            b, n = B.body_off(t); c = Vector((-37, 0, -165)); X = Matrix.Translation(Vector(b) + c) @ Matrix.Rotation(math.radians(n), 4, (0, -1, 0)) @ Matrix.Translation(-c) @ X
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


def labels(step=2, a=0, b=None):
    """bu1b without rendering: every label against every point of the dart that is to be seen, against the other labels and the edge; and is the point a label shows really in sight (nothing before it, glass does not count)?"""
    import bpy, over_build as V, anim as A, json
    Rr.clean(); K._m.clear(); sc = Rr.setup(640, 360, 1, threads=4, noise=0.1, exposure=0.0, look="AgX - Medium High Contrast", persistent=False, blur=False); fr = B.take(0.0); cam = sc.camera; W, H = 1920, 1080; bad = {}; stand = {}; n = 0
    for i in range(a, b or int(B.B2 * 24), step):
        t = i / 24; on = [k for k in V.L if V.L[k][0] <= t <= V.L[k][1] + 0.1 and V.L[k][0] < B.B2]
        if not on: continue
        fr(i); sc.frame_set(i + 10); bpy.context.view_layer.update(); n += 1; dg = bpy.context.evaluated_depsgraph_get(); m = fr.marks(i); P = {}
        fly = {o.name for q in fr.IT if q.click - q.dur <= t < q.click for o, *_ in q.items}
        for o in bpy.data.objects:
            if o.type == "MESH" and not o.hide_render and (o.name.startswith("dart") or o.name == "dart_rope") and o.data.vertices:
                v = B.FI.verts(o); v = v[:: max(1, len(v) // 400)]; M = np.array(o.matrix_world); v = v @ M[:3, :3].T + M[:3, 3]; q = np.array([A.seen(cam, x) for x in v]); P[o.name] = q[:, :2] * (W, H)
        bx = {k: V.box(k, W, H) for k in on}; miss = lambda key: bad.setdefault(key, []).append(round(t, 2))
        for k, c in bx.items():
            if c[0] < 40 or c[1] < 30 or c[2] > W - 40 or c[3] > H - 30: miss((k, "outside"))
            for o, d in bx.items():
                if o > k and c[0] < d[2] and d[0] < c[2] and c[1] < d[3] and d[1] < c[3]: miss((k, "on label " + o))
            for o, q in P.items():
                h = ((q > (c[0] - 8, c[1] - 8)) & (q < (c[2] + 8, c[3] + 8))).all(1).sum()
                if h: miss((k, ("a flying " if o in fly else "on ") + o))
            for e in (k, k + "2"):
                if e not in m: continue
                p = m[e]; s_ = A.seen(cam, p)
                if not (0.02 < s_[0] < 0.98 and 0.02 < s_[1] < 0.98): miss((e, "its part is outside the picture"))
                own_ = B.LABELS[e][0][2:]; at = cam.matrix_world.translation.copy(); d = (Vector(p) - at); far = d.length; d.normalize(); got = None
                for _ in range(40):
                    hit, loc, _n, _f, ob, _m = sc.ray_cast(dg, at + d * 1e-5, d)
                    if not hit or (loc - cam.matrix_world.translation).length > far + 0.004: break
                    if ob.get("ghost", 0) > 0.6 or ob.name == "dart_cover_top" or ob.hide_render: at = loc; continue
                    got = ob.name; break
                if t > V.L[k][0] + 0.3 and got and own_ not in got: miss((e, "hidden behind " + got))
        if len(on) > 4: miss(("all", "more than four"))
    print(n, "pictures looked at;", len(bad), "faults"); [print("  ", *k, " %d pictures, %.2f to %.2f s" % (len(v), v[0], v[-1])) for k, v in sorted(bad.items())]
if sys.argv[1] == "labels": labels(int(sys.argv[2]) if len(sys.argv) > 2 else 2)
else: main(sys.argv[1])
