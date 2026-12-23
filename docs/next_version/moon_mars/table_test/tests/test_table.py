"""python -m pytest -q tests      (numpy only for the comparison with the project's own formulas)"""
import math, os, subprocess, sys, pytest
D = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(D, ".."), os.path.join(D, *[".."] * 5, "kedge", "soil")]
import table_test as t
g = 9.81
def test_moon_length(): assert t.LMOON == pytest.approx(520 / 1500 / 1.62)
def test_column_by_hand():                                # 90 mm, 100 g, carries 120 g: 0.09 x 1.7 / 4.289
    L = t.column(90, 100, 120); assert L == pytest.approx(.09 * 1.7 / 4.2890, rel=1e-3); assert t.scale(L) == pytest.approx(918 / (90 * (120 / 100 + .5)), rel=2e-3)
def test_column_gives_back_a_known_powder():
    c, rho, d, h = 300., 800., .042, .09; A = math.pi * d * d / 4; col = rho * A * h * 1e3; load = c * t.factor() * A / g * 1e3 - col / 2
    assert t.column(h * 1e3, col, load) == pytest.approx(c / rho / g)
def test_same_as_project_formulas():
    s = pytest.importorskip("soil")
    for d, w, c, p, y in ((.033, .0168, 300, 40, 8000), (.2, .1, 520, 42, 2430), (.1, .1, 0, 34, 15500)):
        assert t.wedge(d, w, c, p, y) == pytest.approx(s.wedge(d, w, 45, p, 0, c, y)[0], rel=1e-6)
        assert t.broms(d, w, c, p, y) == pytest.approx(s.broms(d, w, p, c, y) , rel=1e-6) and t.hansen(d, w, c, p, y) == pytest.approx(s.hansen(d, w, p, c, y), rel=1e-6)
def test_measured_plough_comes_back(): assert t.plough(t.D0, .08, 0, 34, 1580 * g) == pytest.approx((75, 75), rel=1e-6)
@pytest.mark.parametrize("k", t.SIZES)
@pytest.mark.parametrize("rho", (600, 1500))
def test_model_rule(k, rho):                              # small model and big one: same force after scaling, whatever the powder weighs
    L = t.LMOON / k; m = t.MOON; w = t.WIDE / 1e3; big = t.plough(2 * w, w, m["c"], 40, m["rho"] * m["g"]); small = t.plough(2 * w / k, w / k, L * rho * g, 40, rho * g)
    for a, b in zip(big, small): assert t.to_moon(b, k, rho) == pytest.approx(a, rel=1e-6)
def test_low_bound():
    assert t.low_bound(10, 10) == pytest.approx(.1 ** .1, rel=1e-4) and t.low_bound(0, 10) == 0 and .4 < t.low_bound(7, 10) < .5
HEAD = open(os.path.join(D, "..", "empty_table.csv")).read()
def run(tmp_path, lines): f = tmp_path / "INVENTED.csv"; f.write_text(HEAD + "\n".join(lines)); return t.verdict(t.read(f))
row = lambda depth, before=1000, low=900, load=120: f"plough,6,90,100,{load},200,250,{before},{low},{depth},"
def test_verdicts(tmp_path):
    assert run(tmp_path, [row(30)] * 7 + [row(5)] * 3)[-1].startswith("GO ON"); assert run(tmp_path, [row(30)] * 6 + [row(5)] * 4)[-1].startswith("STOP"); assert "no verdict" in run(tmp_path, [row(30)] * 9)[-1]
def test_wrong_powder_is_left_out(tmp_path): r = run(tmp_path, [row(30)] * 9 + [row(30, load=900)]); assert "left out" in r[0] and "no verdict" in r[-1]
def test_moon_force_by_hand(tmp_path): assert t.to_moon(.1 * g, 6, 1250) == pytest.approx(.981 * 216 * 2430 / (1250 * g))
@pytest.mark.parametrize("bad", (row(30, 900, 1000), row(30).replace("250", "2,5"), row(30).replace("200,250", "200,900")))
def test_bad_lines_stop(tmp_path, bad):
    with pytest.raises(SystemExit): run(tmp_path, [bad])
def test_command_line():
    r = subprocess.run([sys.executable, os.path.join(D, "..", "table_test.py"), "powder", "90", "100", "120", "200", "250"], capture_output=True, text=True); assert "take plough 6" in r.stdout, r.stdout + r.stderr
