"""Paper, both phone pages and the programs take and refuse the same numbers: the limits of ../limits.json.   python -m pytest docs/next_version/anchor_tests/tests/test_limits.py"""
import json, os, re, subprocess, sys
import pytest
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import probe, readers as X, number_limits as M, garden_analyse as GA, from_phone as FP
ASKED = probe.asks()


@pytest.mark.parametrize("key", M.L)
def test_every_reader_takes_the_same(key):
    V, w = probe.want(key); assert True in w and False in w and len(ASKED[key]) >= 2
    for reader, a in ASKED[key].items(): assert [(t, x) for t, x in zip(V, a, strict=True)] == list(zip(V, w)), (key, reader)


def test_wrong_units_are_named():
    assert "0.35 kg are 350 g" in M.why("drill_push_g", "0,35") and "0.5 cm are 5 mm" in M.why("drill_mm", "0.5") and not M.why("drill_mm", "50") and M.why("hour_push_kg", "900") and M.why("garden_kg", "59")
    a = open(os.path.join(X.R, "testkit/tools/enter_app.js"), encoding="utf-8").read(); assert "In grams, please: " in a and "Millimetres? " in a and "c.gap" in a          # 5 mm and still going: is it 5 cm?


def test_schema_says_the_same():
    sc = {t["id"]: {c["name"]: c for c in t["columns"]} for t in json.load(open(os.path.join(X.R, "testkit/schema.json"), encoding="utf-8"))["tests"]}
    for key, (t, col, *_) in probe.KIT.items():
        for c in (("mm10", "mm20", "mm40") if col == "mm40" else (col,)): assert {k: sc[t][c].get(k) for k in ("min", "max", "gap")} == {k: M.L[key].get(k) for k in ("min", "max", "gap")}, (key, c)
        assert {"degrees": "deg"}.get(M.L[key]["unit"], M.L[key]["unit"]) == sc[t][col]["unit"], key


def twelve(void):
    o = []
    for r in range(1, 13):
        for p in ("thick stick", "long screw", "middle stick"): o.append(f"settled soil,{r},{p},{'' if r in void and p == 'long screw' else '6'},,{'stone' if r in void and p == 'long screw' else 'out'},")
    return o


@pytest.mark.parametrize("void,again,whole", [((), 0, 12), ((4, 9), 0, 10), ((4, 9), 2, 12), ((12,), 0, 11), ((1, 2, 3, 4), 0, 8), ((1, 2, 3, 4, 5), 0, 7)])
def test_twelve_rounds_of_which_two_are_void(void, again, whole, tmp_path):
    L = twelve(void) + [f"settled soil,{12 + k},{p},6,,out," for k in range(1, again + 1) for p in ("thick stick", "long screw", "middle stick")]; f = tmp_path / "t.csv"; f.write_text(X.G + "\n".join(L)); pulls, _ = GA.read(str(f))
    js = json.loads(subprocess.run(["node", "-e", "const c=require(process.argv[1]),r=c.read(require('fs').readFileSync(0,'utf8'));console.log(JSON.stringify([c.wholeRounds(r.pulls),c.early(r.pulls)]))", os.path.join(X.A_, "results/core.js")], input=X.G + "\n".join(L), capture_output=True, text=True, check=True).stdout)
    a = GA.whole_rounds(pulls); assert a[0] == whole and list(a) == list(js[0] if isinstance(js[0], list) else js[0].values()) and GA.early(pulls) == js[1] and (js[1] == "") == (whole >= GA.NEED) and (f"only {whole} are whole" in js[1]) == (whole < GA.NEED)          # all 12 are pulled: at least 8 whole ones are enough
    _, P, _ = FP.clean(X.G + "\n".join(L)); assert GA.whole_rounds(P)[0] == whole


def test_the_page_for_the_reader():
    t = open(M.OUT, encoding="utf-8").read(); assert t == M.page(), "run python number_limits.py"; assert "\u2014" not in t


def test_paper_says_the_same_stops():
    import subprocess
    t = " ".join(subprocess.run(["pdftotext", os.path.join(X.R, "docs/build/thin/THIN_FOLDER.pdf"), "-"], capture_output=True, text=True, check=True).stdout.split())
    for w in ("Never more than 1 kg", "Stop at 3 kg", "0 to 20 kg: thick stick", "4.5+"): assert w in t, w
    assert M.L["drill_push_g"]["max"] > 1000 and M.L["drill_pull_kg"]["max"] > 3 and M.L["garden_kg"]["max"] > 15 and M.L["wheel_cup_g"]["max"] > 650          # a pull that went over the stop must still be writable: it is the truth


# ---- after 4 January
@pytest.mark.parametrize("key", M.LATER)
def test_later_every_reader_takes_the_same(key):
    V, w = probe.want(key); assert True in w and False in w and ASKED[key]
    for reader, a in ASKED[key].items(): assert [(t, x) for t, x in zip(V, a, strict=True)] == list(zip(V, w)), (key, reader)


def test_later_schema_says_the_same():
    sc = {t["id"]: {c["name"]: c for c in t["columns"]} for t in json.load(open(os.path.join(X.R, "testkit/schema.json"), encoding="utf-8"))["tests"]}
    for key, (t, col, _) in probe.LATER_KIT.items():
        for c in ([col[:-1] + str(i) for i in range(1, 7)] if t == "T8" and col[-1] == "1" else [col]): assert {k: sc[t][c].get(k) for k in ("min", "max", "gap")} == {k: M.LATER[key].get(k) for k in ("min", "max", "gap")}, (key, c)


def test_what_the_page_says_about_slips_of_the_pen():
    """the table "what happens" in NUMBERS_YOU_WRITE.md, line by line"""
    n = lambda k, *t: [bool(M.why(k, x)) for x in t]
    assert n("winch_kg", "0", "0.0") + n("t1_depth_mm", "0") == [False] * 3 and all(n("spring_kg", "0") + n("rover_kg", "0") + n("t1_push_g", "0") + n("table_g", "0"))
    assert all(M.why(k, "-1") for k in M.EVERY if not M.EVERY[k].get("signed")) and not M.why("eye_cm", "-1") and not M.why("slip_came_cm", "-1") and M.number("0,35") == .35
    assert n("winch_kg", "62", "18", "1800") == [True, False, True] and "0.35 kg are 350 g" in M.why("t1_push_g", "0,35") and "0.08 A are 80 mA" in M.why("motor_ma", "0.08") and n("t1_depth_mm", "0.5", "5") == [True, False] and M.why("winch_cm", "450")
    assert all(M.why(k, t) for k in M.EVERY for t in ("", "nan", "1e1", "abc"))


def test_an_empty_line_is_no_try():
    one = dict(round="1", true_cm="30", came_cm="30", seconds="", saw_percent="", word="", light="", counts="yes"); none = dict(one, came_cm=""); assert len(X.EYE.check([one, none])) == 1 and "1 of 5 pushes" in X.EYE.words(X.EYE.check([one, none]))[0]
    s = dict(round="1", wheel_cm="60", came_cm="58", slip_percent="3", counts="yes"); assert len(X.SLIP.check([s, dict(s, came_cm="")])) == 1 and not X.CLUB.num("") and X.AT.own_test("motor", "bag_g,past_level,ma,note\n82,yes,,\n")


def test_the_scorer_leaves_out_what_cannot_be_and_says_so(tmp_path):
    (tmp_path / "measured.csv").write_text("id,value,tries,note\nTABLE-bag-back,0.18,3,\nTABLE-bag-out,180,3,\nMOONTABLE-digs,12,1,\n"); d = X.SCORE.Data(str(tmp_path / "none"), str(tmp_path)); assert set(d.hand) == {"TABLE-bag-out"} and len(d.notes) == 2 and "0.18 kg are 180 g" in d.notes[0]
