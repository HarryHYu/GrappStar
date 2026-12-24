"""The guesses made before the first test stay as they were (docs/report/predictions).  python -m pytest -q docs/build/test_predictions.py
Red after a change on a test sheet?  Then its guess is not the one that was fixed.  Put the sheet back, or, if that test was not done yet, add a NEW line in collect.py with today's date and replaces="old id"."""
import statistics, csv, os, subprocess, sys
import pytest
HERE = os.path.dirname(os.path.abspath(__file__)); PR = os.path.join(HERE, "../report/predictions"); sys.path.insert(0, PR)
collect = pytest.importorskip("collect"); score = pytest.importorskip("score")


def sheet(r):
    if not os.path.exists(os.path.join(collect.ROOT, r["says_file"])):                # a small checkout: git knows the file, it is only not here
        return subprocess.run(["git", "-C", collect.ROOT, "ls-files", "-t", "--error-unmatch", r["says_file"]], capture_output=True, text=True).stdout.startswith("S")
    return collect.there(r)


def test_every_sheet_still_says_its_guess():
    w = collect.wrong(sheet=sheet)
    assert not w, "\n".join(w)


def test_the_program_and_the_list_are_the_same():
    have = {r["id"]: r for r in collect.lines()}
    assert {r["id"] for r in collect.ROWS} == set(have)
    assert all({k: str(v) for k, v in r.items()} == have[r["id"]] for r in collect.ROWS)


def test_every_line_makes_sense():
    for r in collect.lines():
        lo, hi = float(r["low"]), float(r["high"])
        assert lo <= hi and (r["best"] == "" or lo <= float(r["best"]) <= hi), r["id"]
        assert 0 < float(r["chance"]) < 100 and r["good_if"] in ("more", "less", "neither"), r["id"]


@pytest.mark.parametrize("a, b", [("**5.5 kg (3 to 7)**", "**4.5 kg (3 to 7)**"), ("with the push added **1.7 kg (0.7 to 4.2)**", "with the push added **1.7 kg (0.7 to 5.2)**")])
def test_a_changed_sheet_is_seen(a, b, monkeypatch):
    f = "docs/next_version/which_ground/SAND_DAY.md"; old = collect.text(f)
    assert a in old
    monkeypatch.setattr(collect, "text", lambda p: old.replace(a, b) if p == f else "")
    assert any("does not say it any more" in x for x in collect.wrong([r for r in collect.lines() if r["says_file"] == f and "~~" not in r["says"]]))


def test_a_changed_or_missing_line_is_seen_and_a_new_line_is_allowed(tmp_path, monkeypatch):
    rows = collect.lines(); yes = lambda r: True
    assert any("was changed after" in x for x in collect.wrong([dict(rows[0], high="99")]+rows[1:], yes))
    assert any("taken out" in x for x in collect.wrong(rows[1:], yes))
    new = dict(rows[0], id="NEW", fixed="2026-12-30", replaces=rows[0]["id"], best="12")
    assert any("without its mark" in x for x in collect.wrong(rows+[new], yes))
    lock = tmp_path/"fixed.txt"; lock.write_text(open(collect.LOCK).read()+f"{collect.finger(new)} NEW\n"); monkeypatch.setattr(collect, "LOCK", str(lock))
    assert collect.wrong(rows+[new], lambda r: r["id"] != rows[0]["id"]) == []         # the old line no longer has to stand on the sheet


def test_judging():
    r = dict(low="2", high="6", reading="0.1", tries="3", best="4", good_if="more")
    say = lambda x, least=False, k=3: score.judge(r, x, least, k)[0]
    assert [say(4), say(6.05), say(6.3), say(1.8), say(9, True), say(4, True), say(4, k=2), say(None, k=0), say(None)] == ["inside", "inside", "outside, more", "outside, less", "outside, more", "stopped too early to say", "too few tries", "not measured", "too few rounds"]
    assert score.tilt(r, 2) < 1 < score.tilt(r, 6) and score.tilt(dict(r, good_if="less"), 2) > 1
    assert score.middle([(1, False), (3, False), (9, False)]) == (3, False, 3) and score.middle([(3, True), (3, True), (2, False)])[1]


def test_pretend_run_reads_every_kind_of_file(tmp_path):
    pytest.importorskip("matplotlib")
    o = score.main(["--data", os.path.join(PR, "pretend"), "--out", str(tmp_path)]); seen = {q["id"]: q for q in o if q["value"] is not None}
    for i in ("EXPECT-ordinary-150-A", "BITE-bed-300", "SHOT-far-3-yes", "WINCH-free", "WINCH-works", "GARDEN-thick_stick-settled_soil", "GARDEN-long_screw_by_thick_stick-settled_soil", "SAND-turned", "SAND-free_by_turned", "SAND-scoop_by_locked-2", "ONEMOTOR-82g"):
        assert i in seen, i
    t = (tmp_path/"RESULT.md").read_text(encoding="utf-8")
    assert "> **PRETEND." in t and t == open(os.path.join(PR, "pretend/RESULT.md"), encoding="utf-8").read()
    assert (tmp_path/"result.png").stat().st_size > 10000
    turned = statistics.median(float(r["kg_first_5cm"]) for r in score.rows_of(os.path.join(PR, "pretend/sand_short.csv")) if r["piece"] == "cart turned")
    assert abs(seen["SAND-turned"]["value"]-(turned+.7)) < 1e-9


def test_nothing_measured_nothing_written(tmp_path):
    (tmp_path/"in").mkdir(); score.main(["--data", str(tmp_path/"in"), "--out", str(tmp_path/"out")])
    assert not (tmp_path/"out"/"RESULT.md").exists()


def test_the_page_carries_the_mark_of_the_list():
    pypdf = pytest.importorskip("pypdf"); r = pypdf.PdfReader(os.path.join(PR, "PREDICTIONS.pdf")); t = " ".join(p.extract_text() for p in r.pages)
    assert len(r.pages) == 1 and collect.whole() in t.replace(" ", "")+t
