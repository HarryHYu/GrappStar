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


def test_what_the_weeks_can_answer():
    t = open(os.path.join(PR, "WHAT_IS_TESTED.md"), encoding="utf-8").read(); L = collect.lines(); old = collect.OLD_()
    assert t == collect.table() and collect.whole() in t
    assert not any(collect.page(r) for r in L if r["id"] in old)
    for k, v in collect.PAGE.items(): assert any(collect.page(r) == str(k) for r in L), k
    r = next(r for r in L if not collect.page(r) and r["id"] not in old); was = collect.whole(); keep = collect.page
    try: collect.page = lambda q: "4" if q["id"] == r["id"] else keep(q); assert collect.whole() != was          # nobody can say afterwards that a line did not count
    finally: collect.page = keep


def one(id, ok): r = next(r for r in collect.lines() if r["id"] == id); return dict(r, ok=ok)


def test_good_or_only_wide():
    A, B = "EXPECT-ordinary-150-A", "EXPECT-ordinary-150-B"; q, = score.once([one(A, True), one(B, False)])
    assert q["ok"] == .5 and q["chance"] == 80
    d, = score.once([one("DIGIN-SCOOP-30cm-2", True), one("DIGIN-3D-A", True)]); assert d["several"] == 2
    ids = ["GARDEN-long_screw_by_thick_stick-settled_soil", "GARDEN-long_screw_by_middle_stick-settled_soil", "GARDEN-thick_stick_by_middle_stick-settled_soil", "SAND-two-locked_by_turned", "SAND-last_by_first", "DOOR-yes", "FIRSTHOUR-900-depth", "SAND-turned", "FIRSTHOUR-600-depth", "BITE-ordinary-1000"]
    say = lambda ok: score.fair_words(score.once([one(i, ok) for i in ids]))
    assert "**Better than blind.**" in say(True) and "not sure enough" in say(True) and "too sure" in say(False) and "Not shown to be better" in say(False)
    wide = score.fair(score.once([one("EXPECT-ordinary-150-A", True)])); assert .85 < wide["blind"] < 1          # 4 to 61 mm on a ruler of 61 mm: easy
    assert "Too early to say" in score.fair_words(score.once([one(ids[0], True)]))


def test_a_pull_that_ends_where_the_range_ends():
    r = one("DRILLPULL-1000", 0); assert score.judge(r, 3, True, 3)[0] == "inside" and score.judge(dict(r, question="", measured=""), 3, True, 3)[0] == "stopped too early to say"


def test_sand_morning_of_page_12(tmp_path):
    head = "# helper_push_kg=0.7\nsoil,round,piece,kg_first_5cm,kg_60_to_120cm,end,note\n"; p = lambda r, k, x: f"dry sand,{r},cart {k},{x},,out,\n"
    say = lambda t: (tmp_path/"sand_short.csv").write_text(t) and {q["id"]: q for q in score.score(score.Data(str(tmp_path/"no"), str(tmp_path)))}
    o = say(head+p(1, "locked", 4)+"".join(p(i, "turned", 1.3) for i in range(1, 7))+p(6, "locked", 5))
    assert o["SAND-two-locked"]["value"] == 4.5 and o["SAND-two-locked_by_turned"]["value"] == 2.25 and o["SAND-last_by_first"]["value"] == 1.25 and o["SAND-under-A"]["ok"] and not o["SAND-under-B"]["ok"]
    o = say(head+p(1, "locked", 4)+"".join(p(i, "turned", 1.3) for i in range(1, 4))); assert not any(q["judged"] for k, q in o.items() if k.startswith("SAND-") and k != "SAND-push")          # three rounds: nobody looks yet


def test_a_drill_test_of_that_day_does_not_count_for_the_newest_lines(tmp_path):
    import csv; src = score.rows_of(os.path.join(PR, "pretend/testkit/PRETEND_S2.csv"))[:3]; kit = tmp_path/"kit"; kit.mkdir()
    for day, n in (("2026-12-24", False), ("2026-12-26", True)):
        with open(kit/"PRETEND_S2.csv", "w", newline="") as f: w = csv.DictWriter(f, list(src[0])); w.writeheader(); w.writerows(dict(r, date=day, lean_deg=20) for r in src)
        o = {q["id"]: q for q in score.score(score.Data(str(kit), str(tmp_path)))}; assert (o["FLAT-ordinary-150-A"]["value"] is not None) == n


def test_the_page_carries_the_mark_of_the_list():
    pypdf = pytest.importorskip("pypdf"); r = pypdf.PdfReader(os.path.join(PR, "PREDICTIONS.pdf")); t = " ".join(p.extract_text() for p in r.pages)
    assert len(r.pages) == 1 and collect.whole() in t.replace(" ", "")+t
