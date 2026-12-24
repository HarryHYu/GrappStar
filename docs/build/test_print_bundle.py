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
    old = "T0_check_tools.pdf: the sheet has changed, run make again"          # Later.zip stays as it was packed on 24 December until it opens: pack it again then and take this line out
    assert [q for q in B.quick() if q != old] == []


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


def small():
    import zipfile
    with zipfile.ZipFile(B.ZIP) as big, zipfile.ZipFile(B.ZIP_SMALL) as z: return {n[len(B.TOP_SMALL):]: z.read(n) for n in z.namelist()}, {n[len(B.TOP):]: big.read(n) for n in big.namelist()}


def test_the_small_zip_is_a_true_part_of_the_big_one():
    """same bytes; only the first page is its own. What lies in which zip stands in B.content()"""
    s, b = small(); P = json.load(open(os.path.join(B.OUT, "list.json")))["plates"]
    assert sorted(n for n in s if n.endswith(".3mf")) == ["01a_garden_first_three.3mf", "02_small_screw_and_key.3mf", "03_white_card.3mf"] and len(s) == 9
    assert set(s) == {B.PAGE} | {a for a, _, q in B.content(P) if q} and set(b) == {B.PAGE} | {a for a, _, _ in B.content(P)}
    assert [n for n in s if n != B.PAGE and s[n] != b.get(n)] == []


def names_missing(texts, there):
    """every word that looks like the name of a file, and is no file of the small zip"""
    import re
    stems = {os.path.splitext(os.path.basename(n))[0] for n in there}; w = re.compile(r"\b[A-Za-z0-9]+(?:_[A-Za-z0-9]+)+\b(?:\.\w+)?|\b\w+\.(?:pdf|md|py|3mf|html|csv|zip|stl)\b")
    return {n: bad for n, t in texts.items() if (bad := sorted({q for q in w.findall(t) if os.path.splitext(q)[0] not in stems}))}


def test_nothing_in_the_small_zip_names_a_file_that_is_not_in_it(tmp_path):
    s, b = small(); T = {}
    for n in s:
        if n.endswith(".pdf"): (tmp_path / "a.pdf").write_bytes(s[n]); T[n] = subprocess.run(["pdftotext", str(tmp_path / "a.pdf"), "-"], capture_output=True, text=True, check=True).stdout
    assert len(T) == 6 and names_missing(T, s) == {}
    assert names_missing({"x": "Take 05_drill_guide.3mf or STRIP.pdf"}, s) == {"x": ["05_drill_guide.3mf", "STRIP.pdf"]}          # the test can see
    page = T[B.PAGE].lower(); assert not [w for w in ("scoop", " ribs", "sand", "black") if w in page], "the first week needs none of these"
    (tmp_path / "a.pdf").write_bytes(b[B.PAGE]); t = subprocess.run(["pdftotext", str(tmp_path / "a.pdf"), "-"], capture_output=True, text=True, check=True).stdout; assert "Later.zip" in t[:220] and "Which print is next?" in t


def words(f, *a): return " ".join(subprocess.run(["pdftotext", "-raw", *a, f, "-"], capture_output=True, text=True, check=True).stdout.split())


def test_every_launcher_print_waits_for_the_police():
    """10, 09, 11a and 11b are launcher parts"""
    said = {os.path.join(B.H, "PRINT_THESE_NEXT.pdf"): "Only after a yes from the police", os.path.join(B.OUT, B.PAGE_LATER): "Only after the police have answered" if B.LATER_STAYS else "Only after a yes from the police"}
    for f, say in said.items():
        t = words(f); t = t[t.index("Later: nothing in here"):]
        for a, b in (("10_bearing_pieces.3mf", "09_soft"), ("09_soft_bumpers.3mf", "11a_winch"), ("11a_winch_turning_parts.3mf", "11b_winch")): assert say in t[t.index(a):t.index(b, t.index(a))], a
        assert "After 11a" in t[t.index("11b_winch_frame_and_crank.3mf"):] and "Why?" in t[:80]


def test_two_big_zips_and_nothing_that_waits_in_the_first():
    import zipfile
    P = json.load(open(os.path.join(B.OUT, "list.json")))["plates"]; a, b = (zipfile.ZipFile(z).namelist() for z in (B.ZIP, B.ZIP_LATER)); base = os.path.basename
    late = {p["file"] for p in P if B.group(p) == 2}; assert {base(n) for n in b if n.endswith(".3mf")} == late and not late & {base(n) for n in a} and not {base(n) for n in a} & {base(n) for n in b}
    assert late == {"13e_ribs_for_the_cart.3mf", "06_small_dart_plate_hard.3mf", "07_small_dart_plate_soft.3mf", "08_soft_nose_of_the_dart.3mf", "09_soft_bumpers.3mf", "10_bearing_pieces.3mf", "11a_winch_turning_parts.3mf", "11b_winch_frame_and_crank.3mf", "14_first_black_piece.3mf"}
    assert {n[7:] for n, _, _ in B.everything(P) if n.startswith("sheets/") and B.is_late(n)} == set(B.LATE)


def next_print(done, conrad, drill="", sand=False, drops=False):
    """page 1, read as it says: from the top, the first line that fits and has no tick"""
    import re
    t = words(os.path.join(B.OUT, B.PAGE), "-f", "1", "-l", "1"); a, b = t.split("You hand in for Conrad too"); b, c = b.split("Only Diamond:"); done = list(done)
    for f in re.findall(r"(\w+)\.3mf", a) + re.findall(r"(\w+)\.3mf", b if conrad else c):
        k = f.split("_")[0]
        if k in done: done.remove(k); continue
        if k == "12" and drill not in ("HALF", "NO") or k in ("13a", "13b", "13c") and not sand or k == "13d" and not drops: continue
        return k


def test_page_1_leads_to_the_right_file():
    """the parent's two cases, and what must never come out"""
    assert next_print([], True) == "01a" and next_print(["01a"], True) == "02" and next_print(["01a", "02"], True) == "01a"          # 26 December
    first = ["01a", "02", "01a", "03"]
    assert next_print(first + ["13c"], False, "HALF", sand=True) == "13a" and next_print(first + ["13c", "13a", "13b"], False, "HALF", sand=True, drops=True) == "13d" and next_print(first + ["13c", "13a", "13b"], False, "HALF", sand=True) is None          # 5 January, only Diamond
    assert next_print(first, True, "YES") is None and next_print(first, True, "HALF") == "12" and next_print(first, False, "NO") is None
    t = words(os.path.join(B.OUT, B.PAGE), "-f", "1", "-l", "1"); assert not [p["file"] for p in json.load(open(os.path.join(B.OUT, "list.json")))["plates"] if B.group(p) == 2 and p["file"] in t] and len(t.split()) < 290          # a minute on a phone
