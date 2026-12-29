"""Slice the plates for real with PrusaSlicer (needs `prusa-slicer`) -> slices.json.   python slice.py [plate_x.3mf ...] [--keep DIR]
0.4 nozzle, 0.2 layers, 2 walls, 15 % infill, PLA, 256 mm bed, no supports, brim for thin upright parts (3 mm, outer).
Speeds are the project's Bambu-like ones (base/tools/stage_kit.py). Times and grams are PrusaSlicer's, not Bambu Studio's."""
import glob, json, os, re, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
CFG = dict(nozzle_diameter=0.4, filament_diameter=1.75, bed_shape="0x0,256x0,256x256,0x256", max_print_height=256, layer_height=0.2, first_layer_height=0.2,
           perimeters=2, top_solid_layers=4, bottom_solid_layers=4, fill_density="15%", fill_pattern="gyroid", perimeter_generator="arachne", support_material=0,
           brim_width=3, brim_type="outer_only", skirts=0, perimeter_speed=150, external_perimeter_speed=80, small_perimeter_speed=40, infill_speed=200,
           solid_infill_speed=150, top_solid_infill_speed=100, bridge_speed=30, travel_speed=400, first_layer_speed=50, default_acceleration=6000,
           external_perimeter_acceleration=3000, machine_max_acceleration_x=10000, machine_max_acceleration_y=10000, machine_max_acceleration_extruding=10000,
           machine_max_acceleration_travel=12000, machine_max_feedrate_x=500, machine_max_feedrate_y=500, slowdown_below_layer_time=8, min_print_speed=15,
           gcode_flavor="marlin2", use_relative_e_distances=1, layer_gcode="G92 E0", filament_density=1.24, temperature=215, first_layer_temperature=220,
           bed_temperature=60, filament_max_volumetric_speed=16, gcode_comments=0)

def slice_one(f, keep=None):
    with tempfile.TemporaryDirectory() as d:
        open(f"{d}/c.ini", "w").write("\n".join(f"{k} = {v}" for k, v in CFG.items()) + "\n")
        out = os.path.join(keep or d, os.path.basename(f)[:-4] + ".gcode")
        r = subprocess.run(["prusa-slicer", "-g", "--load", f"{d}/c.ini", "--dont-arrange", "--output", out, f], capture_output=True, text=True, timeout=1500)
        log = r.stdout + r.stderr
        if not os.path.exists(out): raise SystemExit(f"{f}\n{log[-1500:]}")
        g = open(out).read()
    m = re.search(r"Detected print stability issues:(.*?)Consider", log, re.S)
    said = [x.strip() for x in m.group(1).splitlines() if x.strip()] if m else []
    said += [x.strip() for x in log.splitlines() if re.search(r"\[error\]|empty layer|outside", x, re.I)]
    t = re.search(r"estimated printing time \(normal mode\) = (.*)", g).group(1)
    grams = float(re.search(r"total filament used \[g\] = ([\d.]+)", g).group(1)) if "total filament used [g]" in g else float(re.search(r"filament used \[g\] = ([\d.]+)", g).group(1))
    return dict(time=t, grams=grams, layers=g.count(";LAYER_CHANGE"), support="Support material" in g, slicer_said=said)

if __name__ == "__main__":
    a = sys.argv[1:]; keep = None
    if "--keep" in a: i = a.index("--keep"); keep = a[i + 1]; del a[i:i + 2]; os.makedirs(keep, exist_ok=True)
    files = a or sorted(glob.glob(os.path.join(HERE, "plate_*.3mf"))) + [os.path.join(HERE, "keyring_dart.3mf")]
    ver = subprocess.run(["prusa-slicer", "--help"], capture_output=True, text=True).stdout.split("\n")[0]
    res = dict(slicer=ver)
    for f in files:
        res[os.path.basename(f)] = q = slice_one(f, keep); print(os.path.basename(f), q, flush=True)
    if not a: json.dump(res, open(os.path.join(HERE, "slices.json"), "w"), indent=1)
