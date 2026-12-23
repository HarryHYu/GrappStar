"""python -m pytest -q testkit/sled/tests        All data here is made up."""
import json, os, subprocess, sys
import pytest
H = os.path.dirname(os.path.abspath(__file__)); S = os.path.dirname(H)
sys.path[:0] = [S, os.path.join(S, "cad")]
import sled, sums
HEAD = "date,place,ground,test,kg_total,slope_deg,scale_kg,metres,seconds,result,note,left_out\n"


def go(tmp_path, body, sep=","):
    p = tmp_path / "x.csv"; p.write_text((HEAD + body).replace(",", sep) if sep != "," else HEAD + body); return sled.read(str(p))


def test_made_up_day_by_hand():
    R = sled.results(sled.read(H + "/MADE_UP_grass.csv"))
    assert R["needs"] == pytest.approx(1.5 * 9.81) and R["part"] == pytest.approx(0.15)
    assert R["anchor"] == pytest.approx(3.1 * 9.81) and R["anchor_low"] == pytest.approx(2.4 * 9.81) and not R["anchor_at_least"]
    assert R["tips"] == pytest.approx(3.0 * 9.81) and R["winch"] == pytest.approx(3 * 9.81) and R["cm_s"] == pytest.approx(5.0)
    s = sled.sentence(R, "grass")
    assert s.startswith("MADE UP DATA") and "should come free" in s and "2 of 3 times" in s and "two thirds" in s and s.count(". ") == 1


def test_made_up_mark_only_when_made_up(tmp_path):
    R = sled.results(go(tmp_path, ",garden,grass,needs,10,0,5,,,,,\n,garden,grass,anchor,,,2,,,slipped,,\n"))
    s = sled.sentence(R, "grass"); assert not s.startswith("MADE") and "should NOT come free: the anchor lets go" in s and "tipping was not tested" in s


def test_tipping_comes_first(tmp_path):
    R = sled.results(go(tmp_path, ",g,grass,needs,10,0,2,,,,,\n,g,grass,anchor,,,3.9,,,held,,\n,g,grass,tips,10,0,2.4,,,,,\n"))
    s = sled.sentence(R); assert "NOT come free" in s and "tipping" in s and "at least 38 N" in s


def test_too_close(tmp_path):
    R = sled.results(go(tmp_path, ",g,grass,needs,10,0,2,,,,,\n,g,grass,anchor,,,2.2,,,slipped,,\n")); assert "too close to call" in sled.sentence(R)


def test_only_winch_says_what_is_missing(tmp_path):
    s = sled.sentence(sled.results(go(tmp_path, ",g,,winch,,,2,1,20,,,\n"))); assert "still missing" in s


def test_semicolon_and_comma_numbers(tmp_path):
    p = tmp_path / "y.csv"; p.write_text(HEAD.replace(",", ";") + ";g;grass;needs;10;0;1,5;;;;;\n")
    assert sled.read(str(p))[0]["n"] == pytest.approx(14.715)


@pytest.mark.parametrize("line,word", [(",g,grass,pull,10,0,1,,,,,\n", "test must be"), (",g,grass,needs,10,0,abc,,,,,\n", "not a number"), (",g,grass,needs,,0,1,,,,,\n", "kg_total"),
    (",g,grass,anchor,,,1,,,maybe,,\n", "result must"), (",g,grass,anchor,,,1,,,slipped,,yes\n", "no reason"), (",g,grass,needs,10,0,,,,,,\n", "scale_kg"), ("", "no line"), (",g,,winch,,,1,1,0,,,\n", "0 seconds")])
def test_bad_lines_are_named(tmp_path, line, word):
    with pytest.raises(ValueError, match=word): go(tmp_path, line)


def test_program_run(tmp_path):
    out = str(tmp_path / "a.png")
    r = subprocess.run([sys.executable, S + "/sled.py", H + "/MADE_UP_grass.csv", "--out", out], capture_output=True, text=True)
    assert r.returncode == 0 and "MADE UP DATA" in r.stdout and os.path.getsize(out) > 10000
    p = tmp_path / "two.csv"; p.write_text(HEAD + ",g,grass,needs,10,0,1,,,,,\n,g,sand,needs,10,0,1,,,,,\n")
    r = subprocess.run([sys.executable, S + "/sled.py", str(p)], capture_output=True, text=True); assert r.returncode == 1 and "--ground" in r.stderr


def test_sums_against_the_rover_paper_and_by_hand():
    R = json.load(open(S + "/cad/sums.json"))
    assert abs(R["check_rover_5kg_N"] - 27.1) < 0.3                                  # docs/rover/ROVER_FIT.md, 5.1
    assert sums.need(10, 0.5, 0, dist=1e6) == pytest.approx(49.05, abs=0.01)          # 10 x 9.81 x 0.5
    assert sums.need(10, 0.0, 30, dist=1e6) == pytest.approx(49.05, abs=0.01)         # half the weight at 30 degrees


def test_screws_sit_in_holes_the_deck_really_has():
    d = json.load(open(os.path.join(S, "../../docs/rover/sums/holes.json"))); have = {(x, y) for v in d.values() for x, y, dia in v["holes"] if 6 < dia < 6.2}
    want = {(sums.BAR[k], y) for k in sums.BAR for y in sums.USE[k]}; assert len(want) == 7 and want <= have
    src = open(S + "/cad/clamp.py").read()
    for k in ("front=43.5, middle=-27.0, rear=-175.5", "front=(-73.0, 74.0, 159.0), middle=(121.0, 159.0), rear=(-73.0, 45.0)", "BAR_Y = (-78.5, 191.5)", "24.0, 18.0, 12.0"): assert k in src, k
