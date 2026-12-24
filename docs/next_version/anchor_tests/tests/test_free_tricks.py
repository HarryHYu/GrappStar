"""FREE_TRICKS.md says what free_tricks.py calculates.   python -m pytest docs/next_version/anchor_tests/tests/test_free_tricks.py"""
import subprocess, json, os, re, sys
import pytest
H = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); sys.path.insert(0, H)
import free_tricks as F, howmany
J = json.load(open(os.path.join(H, "free_tricks.json"))); T = open(os.path.join(H, "FREE_TRICKS.md"), encoding="utf-8").read(); PRED = json.load(open(os.path.join(H, "prediction.json")))["pieces"]
line = lambda a: next(l for l in T.splitlines() if l.startswith("| " + a) or l.startswith("| **" + a)); nums = lambda s: [float(x) for x in re.findall(r"\d+\.?\d*", s)]


def test_group_factors_of_the_sources():
    assert [round(x, 2) for x in F.rows(3.53 * F.D)] == [.83, .66]                  # the worked example of the Utah report, page IS-3
    assert [round(F.pair(n * F.D)[1], 2) for n in (2, 4, 6)] == [.52, .82, .93]
    d = [f"group_{c}cm" for c in (5, 10, 15, 20, 25)]
    for a, k in (("Curves", "rows"), ("Two 18 mm", "pair"), ("We count", "counts")): assert nums(line(a).split("|", 2)[2].replace("15 %", ""))[-5:] == pytest.approx([J[x][k] for x in d], abs=.0051), a
    assert J["group_25cm"]["counts"] == pytest.approx(1.7) and J["wedge_cm"][2] < 25 and "11 to 22 cm" in T and [round(J["wedge_cm"][i]) for i in (0, 2)] == [11, 22]


def test_how_sure():
    for a, k in (("Dry sand", "sand_dry"), ("Damp sand", "sand_damp"), ("Dug bed", "bed_dug"), ("Settled soil", "loam_settled")):
        o = J["thick_stick_" + k]; v = nums(line(a).replace("of 100", "")); assert v[:2] == pytest.approx([o["one"], o["two"]], abs=.051) and v[2:] == pytest.approx([o["one_holds"], o["two_holds"]], abs=.51), a
        assert o["plan"] == pytest.approx(PRED["thick_stick"][k]["best"] / 9.81, rel=.16)
    s = [J["long_screw_" + k] for k in F.KINDS[:4]]; assert [round(f(x[k] for x in s)) for k in ("one_holds", "two_holds") for f in (min, max)] == [42, 46, 74, 85] and "one 42 to 46, two 74 to 85" in T


def test_small_things():
    w = {"Stick 1 cm": "1 cm not", "Stick 2 cm": "2 cm not", "Top 2 cm": "top 2 cm"}
    for a, b in w.items(): lo, hi = next(v for k, v in J["set"].items() if k.startswith(b)); assert f"{lo:.0f} to {hi:.0f} %" in line(a)
    assert all(74 < x < 77 for x in J["set"]["cord slipped 2 cm up"]) and all(.4 < x < .6 for x in J["peg"].values())
    assert f"loses {J['angle_loss'][0]:.0f} to {J['angle_loss'][2]:.0f} %, middle {J['angle_loss'][1]:.0f} %" in T
    assert "70 to 95 %" in line("Head leaning 15 degrees away") and "113 to 152 %" in line("Head leaning 15 degrees towards") and (min(F.LEAN["away"]), max(F.LEAN["to_the_pull"])) == (.70, 1.52)
    assert J["lean_sum"]["-15"] < J["lean_sum"]["-5"] < 1 < J["lean_sum"]["5"] < J["lean_sum"]["15"]
    assert howmany.need(1.7, round(howmany.scatter(), 2)) == 7 and "in 7 rounds" in T and "87 of 100" in T and f"{100 * J['own_scatter']:.0f} %" in T


def test_program_gives_the_file():
    o, t = F.many("loam_settled", "thick_stick"), F.many("loam_settled", "thick_stick", .25); x = J["thick_stick_loam_settled"]
    assert float(F.np.percentile(o, 10)) == pytest.approx(x["one"]) and float(F.np.percentile(t, 10)) == pytest.approx(x["two"])


def test_plain_page(): assert "\u2014" not in T and "Not in rounds 1 to 12" in T and "We have pulled nothing yet" in T and not [p for p in re.findall(r"\]\(([^)h][^)]*)\)", T) if not os.path.exists(os.path.join(H, p)) and not subprocess.run(["git", "-C", H, "ls-files", p], capture_output=True, text=True).stdout]          # GitHub's own test copy comes without the pictures, but git knows them
