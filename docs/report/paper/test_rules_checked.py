"""python3 -m pytest -q docs/report/paper/test_rules_checked.py     are the numbers of RULES_CHECKED.md those of the program, and do the sheets still say these rules?"""
import os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.join(H, "..", "..", ".."); sys.path[:0] = [H, os.path.join(H, "garden_pulls")]
import rules_checked as C, two_steps as TS
M = open(os.path.join(H, "RULES_CHECKED.md"), encoding="utf-8").read(); P = lambda f: round(100 * f)
def row(name): l = next(x for x in M.splitlines() if x.startswith("| **" + name)); return [c.strip().replace("*", "") for c in l.strip("|").split("|")]
def first(t): return int(re.match(r"\d+", t).group(0))
def test_counted_tests():
    for name, f in (("Small screw, first hour", C.first_hour), ("Drill by hand", C.drill), ("One motor", C.motor_mended), ("Scoop dropped", C.drops_mended), ("Hand winch", C.winch)): r = row(name); assert (first(r[2]), first(r[3])) == (P(f(.5)), 100 - P(f(.9))), name
    assert P(C.first_hour_three_ways(.5)) == 5 and P(C.motor_two(.5)) == 31 and P(C.drops_mended(.7)) == 51 and 100 - P(C.first_hour(.8)) == 39 and P(C.atleast(3, 2, .5) ** 2) == 25
    before = [[int(x.strip(" *")) for x in l.strip("|").split("|") if x.strip(" *").isdigit()] for l in M.splitlines() if l.startswith(("| One motor |", "| Scoop dropped |"))]; assert before == [[P(a(.5)), 100 - P(a(.9)), P(b(.5)), 100 - P(b(.9))] for a, b in ((C.motor, C.motor_mended), (C.drops, C.drops_mended))]
def test_a_counted_rule_by_dice():
    import numpy as np; r = np.random.default_rng(1); x = r.random((200000, 20)) < .5; k = x[:, :10].sum(1); assert abs(((k >= 8) | ((k >= 6) & (k <= 7) & (x.sum(1) >= 15))).mean() - C.drops_mended(.5)) < .003
def test_divided_tests():
    near = lambda a, b: abs(a - b) <= 1
    for name, ratio, k in (("Sand day, locked / turned", 2.9, C.CART), ("Sand day, locked / free", 1.8, C.CART), ("Sand day, free / turned", 1.6, C.CART), ("Sand day, scoop / locked", 1.1, {})): r = row(name); assert near(first(r[2]), C.rounds(1., .3, **k)[0]) and near(first(r[3]), 100 - C.rounds(ratio, .3, **k)[0]), name
    r = row("Wheel test at the table"); assert near(first(r[2]), C.table_wheels(1., .3)[0]) and near(first(r[3]), 100 - C.table_wheels(2., .3)[0]) and near(14, 100 - C.table_wheels(1.8, .3)[0])
    r = row("Sand day, door"); assert near(first(r[2]), C.door(3.3, .3)[0]) and near(first(r[3]), C.door(1.7, .3)[1]); r = row("Big scoop"); assert near(first(r[2]), C.scoop_average(3.4, .3)) and near(first(r[3]), 100 - C.scoop_average(5.5, .3))
    assert near(43, 100 - C.rounds(1.8, .3)[0]) and near(60, 100 - C.rounds(1.8, .3, n=10, yes=10)[0]) and near(34, C.rounds(1., .3, **C.CART)[2]) and near(25, C.rounds(1.8, .3, mark=2.)[0])
def test_garden_line(): assert row("Garden, screw")[3].startswith(" / ".join(f"{100 - TS.play(TS.THICK, s)[0]:.0f}" for s in (.2, .28, .4)))
def test_the_sheets_still_say_these_rules():
    T = lambda f: re.sub(r"\s+", " ", open(os.path.join(R, "docs", f), encoding="utf-8").read()).replace("*", "")
    for f, q in (("next_version/set_before/machine/FIRST_HOUR.md", "8 of 10 hold it: go on"), ("report/after_the_drill_test/PLAN_YES.md", "Under 5 of 10? Plan HALF"), ("next_version/drill_bite/BITE_TEST.md", "1 cm deeper than the wrong way"), ("next_version/which_ground/SAND_DAY.md", "over 1 in at least 5 of 6 rounds and 1.5 or more in the middle one"), ("next_version/which_ground/SAND_DAY.md", "yes = over 1 in all 5 and 1.5 or more in the middle one"), ("next_version/one_scoop/ONE_SCOOP.md", "8 or more of 10. With 6 or 7 do ten more: 15 of all 20"), ("build/one_motor/page.py", "three more tries, and all three must go up"), ("next_version/which_ground/SAND_DAY.md", "Between 2.1 and 2.9 it is too close to call"), ("next_version/which_way/WHEELS_WHILE_PULLING.md", "over 1 in all 5 rounds, middle one 1.5 or more")): assert q in T(f), (f, q)
