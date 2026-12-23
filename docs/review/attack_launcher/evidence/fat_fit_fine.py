"""The fits that fat_fit.py cannot judge (it used 0.5 to 1 mm layers there and the steps on round and slanted walls gave false touches): again with the real 0.2 mm layers, only the piece round the fit."""
import sys, concurrent.futures as cf
from fat_fit import *
import common
def piece(n, d, lo, hi, dz=0.2):
    s = common.model(n); lo = np.array(lo, float); hi = np.array(hi, float)
    s = s ^ Manifold.cube(tuple(hi - lo)).translate(tuple(lo))
    P = np.array(PART[n]["print_tf"], float); q = T(P, s)
    if d:
        b = q.bounding_box(); out = []
        for i in range(int(np.ceil((b[5] - b[2]) / dz))):
            cs = q.slice(b[2] + (i + .5) * dz).offset(d)
            if not cs.is_empty(): out.append(cs.extrude(dz * 1.0005).translate((0, 0, b[2] + i * dz)))
        q = Manifold.batch_boolean(out, __import__("manifold3d").OpType.Add)
    return T(np.linalg.inv(P), q)
def job2(a):
    k, d = a
    if k == "lugs":
        r = {}
        for rn, u0, u1 in (("rear", -52, 34), ("front", 36, 116)):
            pl = piece("launch_side_l", d, (u0, 27, 36), (u1, 51, 58)); ra = piece("launch_rail_" + rn, d, (u0, 28.02, 36), (u1, 51, 58))
            r[f"{rn} rail's two lugs in a side plate"] = min((ra ^ T(Tr(x, 0, w), pl)).volume() for x in (-.03, 0, .03) for w in (-.03, 0, .03))
        return d, r
    Md = Tr(*R["winch_drum"]) @ np.array([[1,0,0,0],[0,0,1,0],[0,-1,0,0],[0,0,0,1.]]); W = np.array(PART["winch_frame"]["place"]); r = {}
    B = T(np.linalg.inv(Md) @ np.array(PART["winch_bushing"]["place"]), common.model("winch_bushing", d))
    sh = common.model("winch_shaft", d)
    for nm, y0, y1, o in (("shaft in the wall at the crank", -92, -83, sh), ("shaft in the middle wall", -57, -48, sh), ("round plate in the outer wall", 14, 24, B)):
        F = T(np.linalg.inv(Md) @ W, piece("winch_frame", d, (-261, y0, 32), (-210, y1, 84)))
        o2 = o ^ Manifold.cylinder(200, 19.0, 19.0, 64) if nm.startswith("round") else o
        r[nm] = min((F ^ T(Tr(x, y, 0), o2)).volume() for x in (-.05, 0, .05) for y in (-.05, 0, .05))
    return d, r
if __name__ == "__main__":
    out = {}; D2 = (0, .05, .10, .15)
    with cf.ProcessPoolExecutor(4) as ex:
        for d, r in ex.map(job2, [(k, d) for k in ("lugs", "winch") for d in D2]):
            for n, v in r.items(): out.setdefault(n, {})[d] = v
    print("overlap in mm3 (under 1 = goes together), d ="); print(" " * 40, *[f"{d:7.2f}" for d in D2])
    for n, v in out.items(): print(n.ljust(40), *[f"{v[d]:7.1f}" for d in D2])
