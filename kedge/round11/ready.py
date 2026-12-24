"""Round 11's print files with every setting inside (Bambu Studio project for the X2D), made with base/tools/ready_to_print.py (its table is not touched).
Without the real program they are written, not opened: Bambu Studio has to say the last word.   kedge/.venv/bin/python kedge/round11/ready.py"""
import os, shutil, sys, tempfile
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H + "/../../base", H + "/.."]
from tools import ready_to_print as T
import round37 as R37
W, N, J = "kedge/pack_v39/WAIT_for_the_five_sizes/", "kedge/pack_v39/print_now/", T.Job
AUG = ["drill_leg_?_auger"]
TMP = tempfile.mkdtemp()                                      # one drill file for both plastics; ready to print it needs two, each with its own settings
BLACK = "kedge/pack_v39/" + R37.SOURCE + "/round11_strong_black_parts_PPA-CF.3mf"; T.CUT["round11_strong_black_parts_PPA-CF"] = [(g[0], g[2]) for g in R37.GOES]      # three goes from the same shapes, each part at its old place on the plate
JOBS = [*(J(BLACK, "PPA-CF", [n for n in g[2] if n in ("frame", "righting_leg")] or None, "tree, no bridges", out=W + g[1], only=g[2], name=g[0] + ".3mf") for g in R37.GOES), J(W + "round11_covers_PETG.3mf", "PETG", ["cover_*"], "tree, no bridges", centre=True, out=W + "ready"),
        J(TMP + "/round11_drills_PPA-CF.3mf", "PPA-CF", AUG, "tree, no bridges", centre=True, brim_mm=5.0, out=W + "ready"), J(TMP + "/round11_drills_PLA_only_for_dry_tries.3mf", "PLA", AUG, "tree, no bridges", centre=True, brim_mm=5.0, out=W + "ready"),
        J(N + "round11_soft_parts_TPU.3mf", "TPU", ["contact_bridge", "cell_ring_*", "spring_collar", "camera_dummy"], brim_mm=3.0, centre=True, out=N + "ready"), J(N + "round11_key_PLA.3mf", "PLA", centre=True, out=N + "ready"),
        J(N + "round11_try_today_hard_pieces_PLA.3mf", "PLA", out=N + "ready"), J(N + "round11_dummy_cell_alone_PLA.3mf", "PLA", out=N + "ready"), J(N + "round11_try_today_soft_pieces_TPU.3mf", "TPU", "plate", brim_mm=3.0, out=N + "ready")]
if __name__ == "__main__":
    ok = True; JOBS = [j for j in JOBS if len(sys.argv) < 2 or sys.argv[1] in (j.name or j.file)]          # a word from the file name: only that one
    for j in JOBS:
        if j.file.startswith(TMP): shutil.copy(os.path.join(T.REPO, W, "round11_drills_black_PPA-CF_or_PLA.3mf"), j.file)
    for j in JOBS:
        os.makedirs(os.path.join(T.REPO, j.out), exist_ok=True); T.make(j); r = T.check(j); known = [b for b in r["bad"] if j.plastic == "PPA-CF" and "nsupported overhangs" in b and b.count("Model ") == b.count('Model "drill_leg_L"') + b.count('Model "drill_leg_R"')]; bad = [b for b in r["bad"] if b not in known and "NOT OPENED" not in b]      # known: the ceiling in an arm's motor tube, 9 mm at most, the same in both arms and in round 10 (checks/arm_overhang.py)
        go = next((g for g in R37.GOES if j.name == g[0] + ".3mf"), None)
        if go and "grams" in r and (abs(r["grams"] - go[3]) > .3 or abs(r["time_h"] - go[4]) > .1): bad.append(f"round37.GOES says {go[3]} g and {go[4]} h, the program {r['grams']} g and {r['time_h']} h")
        ok &= not bad; print(j.name or os.path.basename(j.file), "OK" if not bad else bad, "(known warning: ceiling in one arm's motor tube)" if known else "", "| opened with Bambu Studio" if os.environ.get("BAMBU_STUDIO") else "| NOT OPENED with Bambu Studio", flush=True)
    sys.exit(0 if ok else 1)
