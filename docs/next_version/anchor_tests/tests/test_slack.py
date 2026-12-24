"""SLACK.md and ONE_OR_TWO say what slack.py calculates, and the extra rounds clash with nothing.   python -m pytest docs/next_version/anchor_tests/tests/test_slack.py"""
import json, os, re, sys
import numpy as np, pytest
H = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); sys.path.insert(0, H)
import slack as S, garden_order
rd = lambda f: open(os.path.join(H, f), encoding="utf-8").read(); J = json.loads(rd("slack.json")); T, O = rd("SLACK.md"), rd("ONE_OR_TWO.md")


def test_table():
    for k, n in S.P.SOILS.items():
        l = next(l for l in T.splitlines() if l.lower().startswith("| " + n)).split("|")[2:6]
        for c, s in zip(l, ("0.1", "0.5", "1", "2")): assert [float(x) for x in re.findall(r"\d\.\d\d", c)] == pytest.approx([J[k][s][0], J["none_left"][k][s]], abs=.0051), (n, s)
    assert min(J["none_left"][k]["0.1"] for k in S.P.SOILS if k != "lawn_hard") > .845 and "We keep 0.85" in T


def test_sentences():
    assert [round(J["pre"][k]) for k in ("sand_dry", "bed_dug", "sand_damp", "loam_settled")] == [100, 82, 72, 0] and "dug bed in 82 of 100, in damp sand in 72" in T
    assert [round(J["sag_mm"][b]) for b in ("1", "2", "3")] == [1, 4, 10] and round(J["high_groove_mm"]) == 5 and "5 mm of slack" in T
    c = J["scoops"]; assert round(c["side_deg"]) == 5 and "adds 8 % at most" in T and round(c["stick_adds"]) == 8 and (round(c["one_of_two"]), round(c["both"])) == (98, 72) and "holds in 98, and both in 72" in T
    assert [round(x) for x in (2 * 13.65, 3 * 13.65)] == [27, 41]; w = J["wins"]; assert round(w["luck6"]) == 6 and round(w["true6"]) == 87 and w["low"] < 1.7 < 2 < w["high"]
    assert [round(f(J[k]["way"][1] for k in S.P.SOILS)) for f in (min, max)] == [10, 19]


def test_sum_itself():
    F = np.minimum(S.X / .005, 1.); assert S.share(F, F, 0) == pytest.approx(1) and S.share(F, F, 1.) == pytest.approx(.5)      # tough ground: full sum; never tight: one stick


def test_extra_rounds_clash_with_nothing():
    r = [int(x) for x in re.findall(r"^\| (\d+) \|", O, re.M)]; assert r == list(range(71, 78)) and not set(r) & set(garden_order.ORDER)
    s = [int(x) for x in re.findall(r"slip (\d+):", O)]; assert sorted(s) == list(range(201, 215))
    for l in re.findall(r"^\| \d+ \|.*$", O, re.M): a, b = (int(x) for x in re.findall(r"slip (\d+)", l)); assert (a < b) == ("ONE, TWO" in l)
    assert "Only after round 12" in O and "Stop at 15 kg" in O and "adult is there above 5 kg" in O and "Do not type these pulls into the phone page" in O and "\u2014" not in O + T


def test_half_a_page():
    import subprocess
    x = subprocess.run(["pdftotext", "-bbox", os.path.join(H, "ONE_OR_TWO.pdf"), "-"], capture_output=True, text=True, check=True).stdout; h = [float(v) for v in re.findall(r'<page [^>]*height="([\d.]+)"', x)]; w = re.findall(r'yMax="([\d.]+)">([^<]*)</word>', x); t = " ".join(v for _, v in w)
    assert len(h) == 1 and max(float(y) for y, _ in w) < h[0] / 2 and all(f"slip {n}" in t for n in range(201, 215))
