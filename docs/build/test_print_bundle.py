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


def test_what_must_wait_lies_in_the_wait_folder():
    for p in json.load(open(os.path.join(B.OUT, "list.json")))["plates"]:
        top = p["folder"].split("/")[0]
        assert top in ("", "wait") and (top == "wait") == (p["nr"] > sum(not l[1] for l in B.L)), p["file"]


def test_nobody_is_sent_to_the_long_screw_plate():
    ls = subprocess.run(["git", "-C", ROOT, "grep", "-l", "LONG_SCREW_TEST_plate", "--", "*.md", "*.html", "docs/build", "docs/student"], capture_output=True, text=True).stdout.split()
    assert [f for f in ls if "/attack/" not in f and f != "docs/build/test_print_bundle.py"] == []
