"""The school's quick print: all nine parts on one bed, 0.4 nozzle, 0.28 mm layers -> slices.json.   python draft.py   (needs prusa-slicer)
Also slices the two 0.2 mm plates. Settings are printed below; everything else as in ../desk_model/slice.py."""
import os, sys, json, subprocess, tempfile
import trimesh
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "desk_model"))
import slice as S
ROVER = dict(perimeters=3, fill_density="20%", fill_pattern="gyroid")
SOLID = dict(perimeters=2, fill_density="100%", fill_pattern="rectilinear")
FINE = dict(S.CFG, layer_height=0.2, first_layer_height=0.2)
DRAFT = dict(S.CFG, layer_height=0.28, first_layer_height=0.28, top_solid_layers=3, bottom_solid_layers=3, brim_width=0, external_perimeter_speed=120, top_solid_infill_speed=150,
             perimeter_speed=200, extrusion_width=0.55, perimeter_extrusion_width=0.55, external_perimeter_extrusion_width=0.5, infill_extrusion_width=0.6, solid_infill_extrusion_width=0.55, top_infill_extrusion_width=0.5,
             slowdown_below_layer_time=5, min_print_speed=20, default_acceleration=10000, external_perimeter_acceleration=5000, filament_max_volumetric_speed=18)
PARTS = dict(rover=["side_wheel_side", "side_pawl_side", "wheels_rear", "wheels_front", "winch", "pawl"], anchors=["anchor_peg", "anchor_screw", "anchor_plate"])

def only(plate, names, path):
    """the named parts of a plate, where they stand, as a plain 3mf (PrusaSlicer cannot open the Bambu kind)"""
    sc = trimesh.load(os.path.join(HERE, plate + ".3mf")); out = trimesh.Scene()
    for node in sc.graph.nodes_geometry:
        T, g = sc.graph[node]; t = sc.geometry[g].copy(); t.apply_transform(T)
        near = min(names + PARTS["rover"] + PARTS["anchors"], key=lambda n: abs(trimesh.load(os.path.join(HERE, "stl", n + ".stl")).volume - t.volume))
        if near in names or (near.startswith("wheels") and any(x.startswith("wheels") for x in names)): out.add_geometry(t)
    out.export(path); return len(out.geometry)

if __name__ == "__main__":
    res = dict(slicer=subprocess.run(["prusa-slicer", "--help"], capture_output=True, text=True).stdout.split("\n")[0])
    jobs = (("plate_1_rover", "plate_1_rover", "rover", dict(FINE, **ROVER)), ("plate_2_anchors", "plate_2_anchors", "anchors", dict(FINE, **SOLID)),
            ("school_rover", "plate_draft_all", "rover", dict(DRAFT, **ROVER)), ("school_anchors", "plate_draft_all", "anchors", dict(DRAFT, **SOLID)))
    for name, plate, group, cfg in jobs:
        S.CFG.clear(); S.CFG.update(cfg)
        with tempfile.TemporaryDirectory() as d:
            f = os.path.join(d, name + ".3mf"); n = only(plate, PARTS[group], f); assert n == len(PARTS[group]), (name, n); res[name] = q = S.slice_one(f)
        print(name, q, flush=True)
    res["note"] = "school = plate_draft_all.3mf: its rover parts (3 walls, 20 %) and its anchors (100 %) sliced apart and added; PrusaSlicer, not Bambu Studio"
    res["draft_settings"] = {k: DRAFT[k] for k in ("layer_height", "brim_width", "support_material", "external_perimeter_speed", "filament_max_volumetric_speed", "extrusion_width")}
    json.dump(res, open(os.path.join(HERE, "slices.json"), "w"), indent=1)
