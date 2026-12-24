"""Spare pieces of the plastic dart: every piece is the very shape on the big plate that is printed, turned the same way. Red: run docs/next_version/faster_print/spares/make.py"""
import json, os, subprocess, sys, zipfile
import numpy as np
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")); F = ROOT + "/docs/next_version/faster_print/"
sys.path[:0] = [F + "supports", ROOT + "/base"]
from sign import sign  # noqa: E402
from tools import ready_to_print as R  # noqa: E402
J = json.load(open(F + "spares/spares.json")); PLATE = {n: (v, t) for n, v, t in R.read(os.path.join(ROOT, J["source"]))}


def same(a, b):
    """same corners at the same places, once both stand in the same corner"""
    return a.shape == b.shape and np.abs((a - a.min(0)) - (b - b.min(0))).max() < .002


def test_every_spare_piece_is_the_piece_on_the_plate():
    for q in J["files"]:
        got = {n: (v, t) for n, v, t in R.read(F + "spares/ready/" + q["file"])}
        assert sorted(got) == sorted(q["pieces"]), q["file"]
        for n, (v, t) in got.items(): assert same(v, PLATE[n][0]) and np.array_equal(t, PLATE[n][1]), (q["file"], n)


def test_the_test_sees_a_changed_piece():
    v = PLATE["hatch"][0]; assert same(v + 5, v) and not same(v * [1, 1, 1.01], v) and not same(v[:, [1, 0, 2]], v)


def test_settings_are_those_of_the_plate_and_nothing_is_old():
    assert sign(os.path.join(ROOT, J["source"])) == J["source_sign"], "the big plate has changed"
    for q in J["files"]:
        f = F + "spares/ready/" + q["file"]; assert sign(f) == q["sign"], q["file"]
        c = json.loads(zipfile.ZipFile(f).read("Metadata/project_settings.config")); assert (c["layer_height"], c["wall_loops"], c["sparse_infill_density"], c["filament_settings_id"][0].split(" @")[0]) == ("0.2", "4", "100%", "Generic PLA"), q["file"]


def test_the_page_says_the_minutes_of_the_slicer():
    t = " ".join(subprocess.run(["pdftotext", "-layout", F + "spares/SPARE_PIECES.pdf", "-"], capture_output=True, text=True, check=True).stdout.split())
    for q in J["files"]: assert f"{q['file'][:-4]}, {q['minutes']} minutes" in t, q["file"]
