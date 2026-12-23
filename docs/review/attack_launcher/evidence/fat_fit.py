"""What still goes together when every outline prints d mm too wide on each side (holes shrink, shafts and teeth grow)?
Parts are grown layer by layer as they lie on the printer, put back in their place in the machine and overlapped. 0 = fits.
Usage: fat_fit.py winch|gears|launch"""
import sys, concurrent.futures as cf
from common import *
D = [0.0, 0.05, 0.10, 0.15]
def Rz(a): c, s = np.cos(np.radians(a)), np.sin(np.radians(a)); return np.array([[c,-s,0,0],[s,c,0,0],[0,0,1,0],[0,0,0,1.]])
def Tr(x, y, z): M = np.eye(4); M[:3, 3] = x, y, z; return M
LAY = {"launch_rail_rear": 1.0, "launch_rail_front": 1.0, "launch_side_l": 0.5, "launch_side_r": 0.5, "launch_carriage": 0.5, "winch_frame": 0.5, "launch_gear_stub": 0.5, "launch_sleeve": 0.5}
def model(n, d):                                    # coarser layers for the tall straight parts, 0.2 mm where a screw thread or a slope matters
    from common import model as m0; import common
    return common.model(n, 0) if not d else common.model(n, d, LAY.get(n, 0.2))
def minover(a, b, moves):
    """least overlap volume over small free movements (the hand finds the best place)"""
    return min((a ^ T(M, b)).volume() for M in moves)
R = {j["name"]: j["origin"] for j in ASM["joints"]}
def job(a):
    kind, d = a
    if kind == "winch":
        sh, co, dr, bu = (model(n, d) for n in ("winch_shaft", "winch_collar", "winch_drum", "winch_bushing"))
        turn = [Rz(x) for x in np.arange(-3, 3.01, .5)]
        r = {"collar on the coarse screw": minover(sh, co, turn), "drum on the shaft": (sh ^ dr).volume(), "round plate on the shaft": (sh ^ bu).volume(),
             "drum's teeth in the collar's gaps": minover(dr, co, turn)}
        fr = model("winch_frame", d); W = np.array(PART["winch_frame"]["place"]); Md = np.array(Tr(*R["winch_drum"]) @ np.array([[1,0,0,0],[0,0,1,0],[0,-1,0,0],[0,0,0,1.]]))
        F = T(np.linalg.inv(Md) @ W, fr); B = T(np.linalg.inv(Md) @ np.array(PART["winch_bushing"]["place"]), bu)
        r["shaft in the frame's two walls"] = (F ^ sh).volume(); r["round plate in the frame"] = minover(F, B, [Tr(0, 0, t) for t in (0, 2 * d + .01)]); r["drum in the frame"] = (F ^ dr).volume(); r["collar in the frame"] = (F ^ co).volume()
    if kind == "rail":
        sl = model("launch_carriage", d); S0 = np.array(PART["launch_carriage"]["place"]); rr = model("launch_rail_rear", d)
        mv = [Tr(-120, 0, w) @ S0 for w in np.arange(-.3, .31, .05)]
        r = {"sled in the rear rail": min((rr ^ T(M, sl)).volume() for M in mv)}
    if kind == "sides":
        r = {}
        for s in ("l", "r"):
            pl = model("launch_side_" + s, d)
            for rn in ("rear", "front"):
                r[f"{rn} rail's lugs in the {'left' if s=='l' else 'right'} side plate"] = minover(model("launch_rail_" + rn, d), pl, [Tr(0, (1 if s == "l" else -1) * t, 0) for t in (0, 2 * d + .01)])      # the plate may sit 2 d further out: its face is no fit
            r[f"gear axle in the {s} plate"] = (pl ^ T(np.array(PART["launch_gear_stub"]["place"]), model("launch_gear_stub", d))).volume()
            r[f"sleeve in the {s} plate"] = (pl ^ T(np.array(PART["launch_sleeve"]["place"]), model("launch_sleeve", d))).volume()
    return kind, d, r
if __name__ == "__main__":
    out = {}
    with cf.ProcessPoolExecutor(4) as ex:
        for k, d, r in ex.map(job, [(k, d) for k in (sys.argv[1:] or ("rail", "sides", "winch")) for d in D]):
            for n, v in r.items(): out.setdefault(n, {})[d] = v
    print("overlap in mm3 when every outline is d mm fat a side (under 1 = goes together)")
    print(" " * 48, *[f"{d:8.2f}" for d in D])
    for n, v in out.items(): print(n.ljust(48), *[f"{v[d]:8.1f}" for d in D])
