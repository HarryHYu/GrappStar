"""The folder and the zip "Print these next": every setting inside, page and files say the same, nothing older than its source.   python3 -m pytest -q docs/build/test_print_bundle.py
Fails after a print file was changed: run  python docs/next_version/faster_print/print_these_next.py make  (it needs the real Bambu Studio)."""
import json
import os
import subprocess
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "docs/next_version/faster_print"))
pytest.importorskip("numpy")
import print_these_next as B  # noqa: E402


def test_folder_page_and_zip_belong_together():
    assert B.quick() == []


def test_the_check_finds_a_wrong_number(monkeypatch):
    real = B.said()
    monkeypatch.setattr(B, "said", lambda: {**real, "1a": (real["1a"][0] + 20, real["1a"][1])})
    assert any("01a_" in q for q in B.quick())


def test_three_groups_in_this_order():
    P = json.load(open(os.path.join(B.OUT, "list.json")))["plates"]; g = [B.group(p) for p in P]
    assert g == sorted(g) and [p["tag"] for p in P if B.group(p) == 0] == ["1a", "2", "3"], "the first group is what the first two weeks need"
    for p in P: assert p["folder"].split("/")[0] in ("", "wait", "after_15_January") and (B.group(p) != 1 or "/" in p["folder"]), p["file"]          # behind "wait" stands the result
    assert not any("wheels_and_scoops" in p["file"] for p in P) and {"01a_garden_first_three.3mf", "01b_garden_other_six.3mf", "02_small_screw_and_key.3mf", "03_white_card.3mf"} <= {p["file"] for p in P}


def test_every_file_opened_from_the_other_side():
    """one closed body for each part, on the bed, right printer, plate and plastic, no support"""
    for p in json.load(open(os.path.join(B.OUT, "list.json")))["plates"]: assert B.inside_faults(p)[0] == []


def test_nobody_is_sent_to_the_long_screw_plate():
    ls = subprocess.run(["git", "-C", ROOT, "grep", "-l", "LONG_SCREW_TEST_plate", "--", "*.md", "*.html", "docs/build", "docs/student"], capture_output=True, text=True).stdout.split()
    assert [f for f in ls if "/attack/" not in f and f != "docs/build/test_print_bundle.py"] == []
