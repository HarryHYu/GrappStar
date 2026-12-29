"""The print for the hand test: the drill is the dart's own, unchanged; the cooling ring stands apart; settings inside; no support.
Red: cd docs/next_version/drill_bite/print && python make.py && python make.py page, then python ../../faster_print/print_these_next.py page"""
import importlib.util, json, os, subprocess, sys, zipfile
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); P = ROOT + "/docs/next_version/drill_bite/print/"
sys.path[:0] = [ROOT + "/base"]
from tools import ready_to_print as R          # noqa: E402

FILE = P + "HAND_TEST_one_drill_PLA.3mf"


def test_the_drill_is_the_spare_drill_only_moved_and_the_ring_stands_apart():
    q = importlib.util.spec_from_file_location("hand_test_make", P + "make.py"); M = importlib.util.module_from_spec(q); q.loader.exec_module(M)
    got = {n: (v, t) for n, v, t in R.read(FILE)}
    assert sorted(got) == sorted([M.DRILL, M.TOWER])
    (v, t), (w, s) = got[M.DRILL], M.drill()
    assert v.shape == w.shape and np.array_equal(t, s) and np.abs((v - v.min(0)) - (w - w.min(0))).max() < .002
    ring = got[M.TOWER][0]
    assert ring[:, 0].min() - v[:, 0].max() > 5 and ring[:, 2].max() >= v[:, 2].max() - .5 and abs(ring[:, 2].min()) < .02, "the ring must stand beside the drill and reach its point"


def test_settings_inside_no_support_brim_on_both():
    with zipfile.ZipFile(FILE) as z:
        c, m = json.loads(z.read("Metadata/project_settings.config")), z.read("Metadata/model_settings.config").decode()
    assert (c["layer_height"], c["wall_loops"], c["sparse_infill_density"], c["enable_support"], c["print_sequence"]) == ("0.2", "4", "100%", "0", "by layer")
    assert float(c["slow_down_layer_time"][0]) >= 8 and "X2D" in c["printer_settings_id"]
    assert (c["brim_type"], c["brim_width"]) == ("outer_only", "8") and 'key="enable_support"' not in m and 'key="brim_type"' not in m


def test_the_sheets_name_the_file_and_the_check_is_one_page():
    assert "HAND_TEST_one_drill_PLA" in open(ROOT + "/docs/next_version/drill_bite/BITE_TEST.md", encoding="utf-8").read()
    info = subprocess.run(["pdfinfo", P + "PRINT_CHECK.pdf"], capture_output=True, text=True, check=True).stdout
    assert "Pages:           1\n" in info
