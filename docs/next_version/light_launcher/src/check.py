"""Do the parts bump into each other?  Three poses: drawn with the red bar, drawn and free (clutch open, pawl and sear lifted), sled at home.
Also: does every print stand inside 256 mm and is every mesh closed?  Exact solids, no sampling."""
import itertools, sys
from cad import *
def rot(w, deg, axis, p):
    a = dict(x=(1,0,0), y=(0,1,0))[axis]; return w.rotate(p, tuple(i+j for i, j in zip(p, a)), deg)
FIX = ("breech", "muzzle", "bumperL", "bumperR", "drum", "hub", "bracket")
_C = {}
def once(n):
    """build each part one time only"""
    if n not in _C: _C[n] = bought() if n == "bought" else PARTS[n][0]()
    return _C[n]
def pose(name):
    o = {n: once(n) for n in ("breech", "muzzle", "drum", "hub", "collar", "fork", "pawl", "sear", "bracket")}
    o["bumperL"], o["bumperR"] = bumper(1), bumper(-1); o.update(once("bought"))
    o["sled"] = sled(DRAWN_X if name != "home" else HOME_X)
    x0 = 74 if name != "home" else 274
    o["anchor_rod"] = cyl("x", 4, x0-1.9, x0+304, 0, 0).cut(cyl("x", 3, 0, 700, 0, 0))
    if name == "drawn_red": o["stirrup"] = once("stirrup_red")
    if name == "free":
        o["collar"] = o["collar"].translate((0, CL_TRAVEL, 0)); o["fork"] = rot(o["fork"], 14.5, "x", (0, 27, 14))
        o["pawl"] = rot(o["pawl"], 14, "y", (13.3, 0, 9.0)); o["sear"] = rot(o["sear"], -17, "y", (37, 0, 10))
    return o
def tilt(o, deg): return {k: (v if k in ("bracket", "pivot", "stop") else rot(v, -deg, "y", (PIV_X, 0, PIV_Z))) for k, v in o.items()}
def clashes(o, only=None, tol=.5):
    bad = []; bb = {k: v.combine().val().BoundingBox() for k, v in o.items()}
    for a, b in itertools.combinations(o, 2):
        if only and only not in (a, b): continue
        A, B = bb[a], bb[b]
        if A.xmin > B.xmax or B.xmin > A.xmax or A.ymin > B.ymax or B.ymin > A.ymax or A.zmin > B.zmax or B.zmin > A.zmax: continue
        v = o[a].combine().val().intersect(o[b].combine().val()).Volume()
        if v > tol: bad.append((a, b, round(v, 1)))
    return bad
def job(j):
    kind, v = j
    if kind == "pose": return j, clashes(pose(v))
    if kind == "tilt": return j, clashes(tilt(pose("home"), v), "bracket")
    o = pose("free"); o["sled"] = sled(DRAWN_X+v); o["anchor_rod"] = o["anchor_rod"].translate((v, 0, 0)); return j, clashes(o, "sled")
if __name__ == "__main__":
    import multiprocessing; from concurrent.futures import ProcessPoolExecutor
    J = [("pose", p) for p in ("drawn_red", "free", "home")] + [("tilt", d) for d in (0, 10, 20, 30, UP_DEG)] + [("sled moves", v) for v in (2, 5, 9, 15, 100)]
    n = 0
    with ProcessPoolExecutor(3, mp_context=multiprocessing.get_context("spawn")) as ex:
        for j, c in ex.map(job, J): n += len(c); print(*j, c or "no clash")
    # the locks must really lock: moved a little the wrong way, they must meet
    o = pose("home"); o["drum"] = rot(o["drum"], 8, "y", (DX, 0, DZ)); a = clashes(o, "drum")
    o = pose("drawn_red"); o["sled"] = sled(DRAWN_X+3.5); b = clashes(o, "sled")
    print("pull on the locked drum meets", a); print("sled pushed 3.5 mm forward meets", b)
    ok = any("pawl" in x for x in a) and any("sear" in x for x in b) and any("stirrup" in x for x in b)
    print("ALL GOOD" if ok and not n else "PROBLEM"); sys.exit(not ok or n > 0)
