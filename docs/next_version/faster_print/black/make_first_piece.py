"""The first black print: one piece of the launcher's black fit test (base/stages/1_fit_test/1b_fit_test_PPACF.3mf, "the short plug with a rib"),
alone on the plate, as a Bambu Studio project with the settings of the big black plates. BAMBU_STUDIO=... BAMBU_WORK=... python make_first_piece.py"""
import os, sys, json, shutil, tempfile, zipfile
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.dirname(H)]
import check_plates as C
R, ROOT = C.R, C.ROOT
SRC, NEW = "base/stages/1_fit_test/1b_fit_test_PPACF.3mf", "FIRST_BLACK_PIECE_PPACF_with_brim.3mf"
if __name__ == "__main__":
    n, v, t = next(p for p in R.read(os.path.join(ROOT, SRC)) if p[0] == "stub")
    c = (v.min(0) + v.max(0)) / 2; part = [("short_plug", v + [128 - c[0], 128 - c[1], 0], t)]
    job = R.Job(NEW, "PPA-CF", "plate", out=os.path.relpath(H, ROOT)); fn = R.outer(job)
    with tempfile.TemporaryDirectory(dir=R.workdir()) as d:
        pics = R.picture(part, R.COLOUR["PPA-CF"]); R.write(os.path.join(d, "in.3mf"), part, job, pics)
        R.studio(d, "--arrange", "0", "--orient", "0", "--export-3mf", "out.3mf", "--outputdir", d, os.path.join(d, "in.3mf"))
        with zipfile.ZipFile(os.path.join(d, "out.3mf")) as z: f = {k: z.read(k) for k in z.namelist()}
        for k, b in pics.items(): f.setdefault(k, b)
        R.save(fn, f)
    with tempfile.TemporaryDirectory(dir=R.workdir()) as d:
        got = R.read(fn); b = C.bambu(shutil.copy(fn, os.path.join(d, "ready.3mf")), None, d); use, lines, gc, _ = R.gcode(b["gcode"]); lines = [(1, *q[1:]) for q in lines]
        br, feet, pic = R.first_layer(lines, {1: "short_plug"}, 8.0); pic.save(os.path.join(H, "first_piece_first_layer.png"))
        r = dict(minutes=round(b["h"] * 60), grams=b["g"], warnings=b["warnings"], moved_mm=float(R.same_place(part, got)), volume_off=abs(R.volume(got[0][1], got[0][2]) / R.volume(v, t) - 1),
                 stands_on_mm2=round(feet["short_plug"]), brim=br["short_plug"], outside=b["outside"], **{k: gc.get(k) for k in ("filament_settings_id", "nozzle_temperature", "textured_plate_temp", "chamber_temperatures", "sparse_infill_density", "wall_loops", "enable_support")})
        json.dump(r, open(os.path.join(H, "first_piece.json"), "w"), indent=1); print(r)
