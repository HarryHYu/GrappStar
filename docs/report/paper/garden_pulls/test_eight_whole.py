"""Twelve rounds pulled, at least 8 whole: is that number safe, and does the program of the garden do the same sum?   Invented gardens only."""
import math, os, re, sys
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, os.path.join(H, "../../../next_version/anchor_tests")]
import eight_whole as E, garden_analyse as A
def test_the_number_is_the_same_everywhere(): assert (E.NEED, E.N1) == (A.NEED, A.PLANNED)
def test_eight_whole_rounds_are_not_fooled_more_often():
    for sd in E.SCATTER:
        full = {r: E.play(r, sd, E.WAYS[0], 120000, all_good=True)[12][1] for r in E.RATIOS}
        for w in E.WAYS[:2]:
            assert E.band(E.play(1., sd, w, 120000), E.NEED, 11)[1] < full[1.] + .35 and E.band(E.play(1., sd, w, 120000), E.NEED, 11)[1] < 5.2
            for r in (1.2, 1.5): assert E.band(E.play(r, sd, w, 120000), E.NEED, 11)[1] < full[r] + .2
def test_the_garden_program_gives_the_same_range():
    x, ok = E.gardens(1.2, .28, E.WAYS[1], 400, 3); n, lo, m, hi = E.look(x[:, :12, 0] - x[:, :12, 1], ok[:, :12].all(2)); seen = set()
    for g in range(400):
        P = [dict(soil="dug bed", round=r + 1, piece=p, kg=math.exp(x[g, r, j]), end="out" if ok[g, r, j] else "stone") for r in range(12) for j, p in enumerate(("long screw", "thick stick"))]; c = A.compare(P, "long screw", "thick stick", steps=False)
        assert ("ratio" in c) == (n[g] >= E.NEED) == (A.early(P) == "")
        if "ratio" in c: seen.add(c["rounds"]); assert np.allclose(np.log([c["low"], c["ratio"], c["high"]]), [lo[g], m[g], hi[g]], atol=2e-3)
    assert {8, 9, 10, 11} <= seen
def test_the_verdict_of_the_real_program_is_true():
    """known truth, clean and with mishaps: a false sentence in at most 5 of 100, and the numbers printed in README.md"""
    import whole_way as W
    for rough, right in ((False, 45), (True, 28)): v = W.play(1., 1.21, .28, rough, 1500, 4); assert v[0] < 6 and abs(v[3] - right) < 5, v
    for st, sm in ((1 / 1.4, 1 / 1.4 * 1.21), (1.4, 1.4 * 1.21)): assert W.play(st, sm, .28, True, 600, 4)[0] < 1.5
def test_rain_weakens_all_pieces_alike_and_a_swap_makes_no_false_answers():
    import swap_and_rain as R
    for m in ("hansen", "broms"): a, b = R.pulls(1., 20, m), R.pulls(.57, 20, m); assert .5 < b[0] / a[0] < .7 and abs(a[0] / a[1] / (b[0] / b[1]) - 1) < .02
    v = R.swaps(1., 1.21, .28, 1, 600); assert 18 < v[0] < 32 and v[2] < 7
