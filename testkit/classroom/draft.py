"""The school's quick print: all nine parts on one bed, 0.4 nozzle, 0.28 mm layers -> slices.json.   python draft.py   (needs prusa-slicer)
Also slices the two 0.2 mm plates. Settings are printed below; everything else as in ../desk_model/slice.py."""
import os, sys, json, subprocess, tempfile
import trimesh
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "desk_model"))
import slice as S
FINE = dict(S.CFG, layer_height=0.2, first_layer_height=0.2, perimeters=2, fill_density="100%", fill_pattern="rectilinear")
DRAFT = dict(S.CFG, layer_height=0.28, first_layer_height=0.28, perimeters=2, fill_density="100%", fill_pattern="rectilinear", top_solid_layers=3, bottom_solid_layers=3, brim_width=0,
             external_perimeter_speed=120, top_solid_infill_speed=150,
             perimeter_speed=200, extrusion_width=0.55, perimeter_extrusion_width=0.55, external_perimeter_extrusion_width=0.5, infill_extrusion_width=0.6, solid_infill_extrusion_width=0.55, top_infill_extrusion_width=0.5,
             slowdown_below_layer_time=5, min_print_speed=20, default_acceleration=10000, external_perimeter_acceleration=5000, filament_max_volumetric_speed=18)

if __name__ == "__main__":
    res = dict(slicer=subprocess.run(["prusa-slicer", "--help"], capture_output=True, text=True).stdout.split("\n")[0])
    for name, cfg in (("plate_1_rover", FINE), ("plate_2_anchors", FINE), ("plate_draft_all", DRAFT)):
        S.CFG.clear(); S.CFG.update(cfg)
        with tempfile.TemporaryDirectory() as d:          # PrusaSlicer cannot open the Bambu kind of 3mf: give it the same shapes in the same places, plain
            f = os.path.join(d, name + ".3mf"); trimesh.load(os.path.join(HERE, name + ".3mf")).export(f); res[name] = q = S.slice_one(f); print(name, q, flush=True)
    res["draft_settings"] = {k: DRAFT[k] for k in ("layer_height", "perimeters", "fill_density", "top_solid_layers", "bottom_solid_layers", "brim_width", "support_material", "external_perimeter_speed", "filament_max_volumetric_speed", "extrusion_width")}
    json.dump(res, open(os.path.join(HERE, "slices.json"), "w"), indent=1)
