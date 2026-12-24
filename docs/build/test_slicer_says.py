"""The table "what did he change?": made from the sliced numbers, the same as the print list, and it tells the dangerous change from all others.   python3 -m pytest -q docs/build/test_slicer_says.py"""
import importlib.util
import json
import os

F = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "next_version/faster_print")
s = importlib.util.spec_from_file_location("slicer_page", F + "/what_did_he_change/page.py"); P = importlib.util.module_from_spec(s); s.loader.exec_module(P)
HOLLOW = {k for k in P.WHAT if k not in P.FINE}


def test_the_page_is_new():
    assert open(F + "/what_did_he_change/SLICER_SAYS.md", encoding="utf-8").read() == P.paper(), "run what_did_he_change/page.py"


def test_unchanged_files_are_the_ones_in_the_zip():
    L = {p["file"][:-4]: p for p in json.load(open(F + "/print_these_next/list.json"))["plates"]}
    for r in P.SAID:
        if r["did"] == "nothing": assert abs(r["min"] - L[r["file"]]["minutes"]) <= 1 and abs(r["g"] - L[r["file"]]["grams"]) < .3, (r["file"], "sliced anew since: run slice.py, then page.py")


def test_hollow_pieces_are_never_taken_for_good_ones():
    for r in P.SAID:
        if not r["file"].startswith("03"):
            L = set(P.fits(r["file"], r["min"], r["g"])); assert r["did"] in L and (L <= HOLLOW if r["did"] in HOLLOW else not L & HOLLOW), (r, L)
            assert (r["infill"] == "15%") == (r["did"] in HOLLOW)


def test_the_example_of_the_job_and_nothing_made_up():
    assert P.fits("01a", 125, 96) == [] and set(P.fits("01a", 133, 112)) == {"basic", "basic+support"} and "matte" in P.fits("01a", 132, 120)
