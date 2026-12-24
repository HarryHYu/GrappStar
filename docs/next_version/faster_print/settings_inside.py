"""Puts the print settings INTO a 3MF that has only shapes: printer X2D, layers, walls, infill, brim. Shapes and places stay.
from settings_inside import add; add("x.3mf", layer=.28, walls=4, infill=100, brim=5)      (BAMBU_STUDIO, BAMBU_WORK: then the real program opens and writes it once)"""
import os, sys, tempfile, zipfile
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..")); sys.path.insert(0, ROOT + "/base")
def add(fn, plastic="PLA", layer=.2, walls=4, infill=100, brim=0, **more):
    from tools import ready_to_print as R
    parts = R.read(fn); assert len({n for n, *_ in parts}) == len(parts), "two parts with the same name"
    if layer != .2: more["layer_height"] = str(layer)
    job = R.Job(os.path.relpath(fn, ROOT), plastic, "plate" if brim else None, walls=walls, infill=infill, brim_mm=float(brim or 5), more=more)
    with tempfile.TemporaryDirectory(dir=R.workdir()) as d:
        pics = R.picture(parts, R.COLOUR[plastic]); a = os.path.join(d, "in.3mf"); R.write(a, parts, job, pics)
        if os.environ.get("BAMBU_STUDIO"):
            R.studio(d, "--arrange", "0", "--orient", "0", "--export-3mf", "out.3mf", "--outputdir", d, a)
            with zipfile.ZipFile(d + "/out.3mf") as z: f = {n: z.read(n) for n in z.namelist()}
            for n, b in pics.items(): f.setdefault(n, b)
            R.save(a, f)
        assert R.same_place(parts, R.read(a)) < .002; open(fn, "wb").write(open(a, "rb").read())
    print("settings inside:", os.path.basename(fn), plastic, layer, "mm,", walls, "walls,", infill, "%, brim", brim)
if __name__ == "__main__":          # the four files whose sheets ask for settings by hand
    N = ROOT + "/docs/next_version/"
    for f, b in (("anchor_tests/GARDEN_PULL_TEST_plate_PLA.3mf", 5), ("anchor_tests/do_not_print/LONG_SCREW_TEST_plate_PLA.3mf", 8), ("drill_bite/plate/DRILL_ENDS_1_with_knob_PLA.3mf", 5), ("drill_bite/plate/DRILL_ENDS_2_real_hub_PLA.3mf", 5)): add(N + f, layer=.28, brim=b)
