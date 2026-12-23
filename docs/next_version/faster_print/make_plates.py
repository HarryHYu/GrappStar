"""The four plates of the proposal as Bambu Studio projects, from the shapes of the ready files. Changes no existing file.
   BAMBU_STUDIO=... BAMBU_WORK=... python make_plates.py          (see base/tools/ready_to_print.py for these two)
Every shape is taken from base/print_sets/ready triangle by triangle, only moved on the plate. The big deck tile (an OPTION, not the recommendation) gets 6 walls, 30 % cubic,
5 closed layers below and above, and solid blocks (Bambu Studio calls them modifiers) round everything that is pulled."""
import os, sys, json, math, zipfile, tempfile, re
import xml.etree.ElementTree as ET
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path[:0] = [os.path.join(ROOT, "base"), os.path.join(HERE, "sums")]
from tools import ready_to_print as R
from islands import islands
import trimesh
SRC = R.S.replace("print_sets/", "print_sets/ready/")
LIGHT = dict(wall_loops="6", sparse_infill_density="30%", sparse_infill_pattern="cubic", bottom_shell_layers="5", top_shell_layers="5")
SOLID = dict(sparse_infill_density="100%", sparse_infill_pattern="zig-zag")
P5, P7, P2 = "1_launcher_by_hand_PLA_5_of_7_with_brim.3mf", "1_launcher_by_hand_PLA_7_of_7_with_brim.3mf", "1_launcher_by_hand_PLA_2_of_7.3mf"
# new file: [(part, from which ready file, moved by x, y)], brim
PLATES = {
 "F1_rear_rail_and_red_bar_PLA_with_brim.3mf": ([("launch_rail_rear", P7, 0, 0), ("safety_bar", P7, 0, 0)], "plate"),
 "F2_front_rail_and_yoke_PLA_with_brim.3mf": ([("launch_rail_front", P5, 0, 0), ("launch_carriage_yoke", P5, 0, 0)], "plate"),
 "F3_small_deck_tile_and_dummy_PLA_with_brim.3mf": ([("frame_deck_2", P5, 0, 0), ("dummy_dart", P7, -90, 42)], "plate"),
 "OPTION_big_deck_tile_lighter_PLA.3mf": ([("frame_deck_1", P2, 0, 0)], None)}

def tile_frame(tile, v):
    """turn (deg) and shift that bring the tile's own print frame onto the plate, found from the shape itself."""
    from scipy.spatial import cKDTree
    s = np.asarray(trimesh.load(f"{ROOT}/base/out/d51/pack/stl/frame_deck_{tile}.stl").vertices)
    best = None
    for a in range(0, 360, 15):
        c, q = math.cos(math.radians(a)), math.sin(math.radians(a))
        w = s @ np.array([[c, q, 0], [-q, c, 0], [0, 0, 1]]); t = v.min(0) - w.min(0)
        e = cKDTree(v).query(w + t)[0].max()
        if best is None or e < best[0]: best = (e, a, t)
    assert best[0] < 0.01, best
    return best[1], best[2]

def blocks(name, v):
    """solid blocks on the plate: [(vertices, triangles)]"""
    if name != "frame_deck_1": return []                    # only the big tile gets lighter
    tile = int(name[-1]); a, t = tile_frame(tile, v); c, q = math.cos(math.radians(a)), math.sin(math.radians(a)); out = []
    for x0, x1, y0, y1 in islands(tile):
        b = trimesh.creation.box(bounds=[[x0, y0, -0.5], [x1, y1, 37.0]])
        out.append((np.asarray(b.vertices) @ np.array([[c, q, 0], [-q, c, 0], [0, 0, 1]]) + t * [1, 1, 0], np.asarray(b.faces)))
    return out

def add_blocks(fn, parts):
    """puts the solid blocks into the project: a mesh each in the tile's own file, a component each, a part entry each"""
    with zipfile.ZipFile(fn) as z: files = {n: z.read(n) for n in z.namelist()}
    main, ms = files["3D/3dmodel.model"].decode(), files["Metadata/model_settings.config"].decode(); nid = 1000
    for k, (name, v, t) in enumerate(parts):
        bl = blocks(name, v)
        if not bl: continue
        c = (v.min(0) + v.max(0)) / 2; path = f"3D/Objects/object_{k+1}.model"; sub = files[path].decode(); comp = conf = ""; mesh = ""
        for i, (bv, bt) in enumerate(bl):
            nid += 1
            mesh += f'  <object id="{nid}" p:UUID="{nid:08x}-81cb-4c03-9d28-80fed5dfa1dc" type="model">\n   <mesh>\n    <vertices>\n' \
                + "".join('     <vertex x="%.6g" y="%.6g" z="%.6g"/>\n' % tuple(q) for q in bv - c) + "    </vertices>\n    <triangles>\n" \
                + "".join('     <triangle v1="%d" v2="%d" v3="%d"/>\n' % tuple(q) for q in bt) + "    </triangles>\n   </mesh>\n  </object>\n"
            comp += f'    <component p:path="/{path}" objectid="{nid}" p:UUID="{nid:08x}-b206-40ff-9872-83e8017abed1" transform="1 0 0 0 1 0 0 0 1 0 0 0"/>\n'
            conf += f'    <part id="{nid}" subtype="modifier_part">\n      <metadata key="name" value="solid block {i+1}"/>\n      <metadata key="matrix" value="1 0 0 0 0 1 0 0 0 0 1 0 0 0 0 1"/>\n' \
                + "".join(f'      <metadata key="{a}" value="{b}"/>\n' for a, b in SOLID.items()) \
                + f'      <mesh_stat face_count="{len(bt)}" edges_fixed="0" degenerate_facets="0" facets_removed="0" facets_reversed="0" backwards_edges="0"/>\n    </part>\n'
        files[path] = sub.replace(" </resources>", mesh + " </resources>").encode()
        o = f'<object id="{2*k+2}"'; i = main.index(o); j = main.index("   </components>", i); main = main[:j] + comp + main[j:]
        i = ms.index(o); j = ms.index("  </object>", i); ms = ms[:j] + conf + ms[j:]
    files["3D/3dmodel.model"], files["Metadata/model_settings.config"] = main.encode(), ms.encode()
    R.save(fn, files)

def parts_of(new):
    out = []
    for n, f, dx, dy in PLATES[new][0]:
        v, t = next((v, t) for m, v, t in R.read(os.path.join(ROOT, SRC, f)) if m == n)
        out.append((n, v + [dx, dy, 0], t))
    return out

def job_of(new):
    return R.Job(new, "PLA", PLATES[new][1], out=os.path.relpath(os.path.join(HERE, "plates"), ROOT))

_own = R.part_settings
R.part_settings = lambda job, name: {**_own(job, name), **(LIGHT if name == "frame_deck_1" else {})}

def make(new):
    """our project, opened and written again by the real program (so that it is in the program's own form)"""
    parts, job = parts_of(new), job_of(new); fn = R.outer(job)
    with tempfile.TemporaryDirectory(dir=R.workdir()) as d:
        pics = R.picture(parts, R.COLOUR["PLA"]); a = os.path.join(d, "in.3mf")
        R.write(a, parts, job, pics); add_blocks(a, parts)
        R.studio(d, "--arrange", "0", "--orient", "0", "--export-3mf", "out.3mf", "--outputdir", d, a)
        with zipfile.ZipFile(os.path.join(d, "out.3mf")) as z: files = {n: z.read(n) for n in z.namelist()}
        for n, b in pics.items(): files.setdefault(n, b)
        R.save(fn, files)
    return fn

if __name__ == "__main__":
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(2) as ex:
        for f in ex.map(make, PLATES): print("written", os.path.relpath(f, ROOT))
