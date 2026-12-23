"""Builds every part, writes STL files (printed parts) and a cache for the checks and pictures.  python build.py [cache folder]"""
import sys, os, json, time
from concurrent.futures import ProcessPoolExecutor
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, here)
import parts_screw, parts_carriage, parts_mast, parts_winch
from build123d import export_stl, Compound
GROUPS = dict(screw=parts_screw.parts, carriage=parts_carriage.parts, slide=parts_mast.parts_slide, winch=parts_winch.parts, fixed=parts_mast.parts_fixed)
PRINTED = "thread_low thread_top neck cup funnel housing gear_big gear_small pulley_top foot fingers plate yoke pulley_foot end_block_L end_block_R drum pawl".split()
CACHE = sys.argv[1] if len(sys.argv) > 1 else os.path.join(here, "..", ".cache")
def one(g):
    out = {}
    for n, (s, col) in GROUPS[g]().items():
        bb = s.bounding_box(); f = os.path.join(CACHE, f"{g}__{n}.stl")
        export_stl(s, f, tolerance=.05, angular_tolerance=.25)
        if n in PRINTED: export_stl(s, os.path.join(here, "..", "stl", n + ".stl"), tolerance=.06, angular_tolerance=.3)
        out[f"{g}__{n}"] = dict(group=g, name=n, colour=col, volume=s.volume, solids=len(s.solids()), valid=bool(s.is_valid), size=[round(v, 1) for v in bb.size], printed=n in PRINTED)
    return out
if __name__ == "__main__":
    t = time.time(); os.makedirs(CACHE, exist_ok=True); info = {}
    with ProcessPoolExecutor(4) as ex:
        for r in ex.map(one, GROUPS): info.update(r)
    json.dump(info, open(os.path.join(CACHE, "info.json"), "w"), indent=1)
    for k, v in info.items(): print(f"{k:34s} {v['volume']/1000:7.1f} cm3 solids {v['solids']} valid {v['valid']} {v['size']}", "TOO BIG" if v["printed"] and max(v["size"]) > 256 else "")
    print(round(time.time() - t), "s")
