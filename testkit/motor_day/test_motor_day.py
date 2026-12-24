"""The whole day with both pretended motors, and the limits one by one. About 8 minutes.   PYTHONPATH=<folder with cv2> kedge/.venv/bin/python -m pytest testkit/motor_day"""
import glob
import json
import math
import os
import subprocess
import sys

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
os.environ["GRAPPSTAR_BUILD"] = "D51"
sys.path[:0] = [HERE, os.path.join(REPO, "base")]
pytest.importorskip("manifold3d")
import pretend  # noqa: E402


@pytest.fixture()
def P():
    from cad.parts import motor as MO
    from tools import stages as S
    P = S._P()
    old = P.MOTOR
    P.MOTOR = dict(P.MOTOR_GUESS)
    MO._PH.clear()
    yield P
    P.MOTOR = old


def clean_tree():
    return subprocess.run(["git", "status", "--porcelain", "base"], cwd=REPO, capture_output=True, text=True).stdout


@pytest.mark.parametrize("which", "AB")
def test_the_day(which, tmp_path):
    pytest.importorskip("cv2")
    import rehearse
    before = clean_tree()
    code, text, got = rehearse.main(which, str(tmp_path))
    want = pretend.MOTORS[which]()
    for k in ("rim_d", "rim_in_d", "wheel_d", "pin_d", "wheel_below_rim", "pin_below_rim", "crank_d", "crank_r", "crank_below_rim"):
        assert abs(got[k] - want[k]) < 0.4, (k, got[k], want[k])
    r = lambda e: sorted(math.hypot(x, y) for x, y, _ in e)
    assert max(abs(a - b) for a, b in zip(r(got["ears"]), r(want["ears"]))) < 0.4
    assert got["can_offset"] * want["can_offset"] > 0, "the mirrored motor was not seen as mirrored"
    assert clean_tree() == before, "the rehearsal wrote into the repository"
    files = {os.path.relpath(f, tmp_path / "day") for f in glob.glob(str(tmp_path / "day" / "**" / "*"), recursive=True) if os.path.isfile(f)}
    said = open(tmp_path / "day" / "answer" / "sentence.txt").read()
    assert os.path.join("answer", "picture.jpg") in files and len(said.strip().splitlines()) == 1 and "\u2014" not in said
    if which == "A":
        assert code == 0 and "YES." in text, text[-3000:]
        ch = text.split("shapes that change:")[1].splitlines()[0]
        assert {q.strip() for q in ch.split(",")} == {"motor_cover", "motor_disc", "check_sheet"}, ch
        assert "STAY GOOD   23 files" in text or "STAY GOOD" in text
        for n in ("4_launcher_after_motor_photos_PLA", "6_motor_strong_parts_PPACF"):
            assert f"PRINT ANEW  {n}" in text and os.path.join("base", "print_sets", "ready", n + ".3mf") in files
        assert os.path.join("answer", "4_FIRST_check_sheet_PLA.3mf") in files and said.startswith("Print 4_FIRST_check_sheet_PLA")
    else:
        assert code == 2 and "NO. This motor does not fit" in text, text[-3000:]
        assert not [f for f in files if f.endswith((".3mf", "motor_measured.json"))], files
        assert "opening of the gearbox is 52 mm wide and our drive disc needs 56 mm" in said and said.startswith("Do not print file 4")


def test_the_guess_and_both_motors_against_the_limits(P):
    from cad.parts import motor as MO
    assert MO.checks(P) == []
    P.MOTOR = dict(P.MOTOR_GUESS, **pretend.motor_a())
    assert MO.checks(P) == []
    P.MOTOR = dict(P.MOTOR_GUESS, **pretend.motor_b())
    with pytest.raises(SystemExit, match="NOTHING PRINTED"):
        MO.must_fit(P)


@pytest.mark.parametrize("how, size", [(dict(rim_in_d=54.0), "rim_in_d"), (dict(wheel_d=44.0, crank=False), "wheel_d"), (dict(wheel_below_rim=0.2), "wheel_below_rim"),
                                       (dict(crank_r=22.0), "crank_r"), (dict(crank_r=7.0), "crank_d"), (dict(ears=[(-30.0, 0.0, 3.2), (23.1, -28.3, 3.2), (5.6, 34.8, 3.2)]), "ears[0]"),
                                       (dict(ears=[(-40.0, -3.1, 3.2), (-20.0, 34.0, 3.2)]), "ears")])
def test_one_size_makes_it_impossible_and_is_named(P, how, size):
    from tools import motor_day as D
    P.MOTOR = dict(P.MOTOR_GUESS, **how)
    with pytest.raises(D.No) as e:
        D.judge(P, log=lambda *a: None)
    assert e.value.size == size and "{" not in e.value.words
    assert len(D.sentence(no=e.value)) < 330


def test_a_screw_hole_under_a_plate_screw_turns_the_motor_not_the_plate(P):
    """the plate is printed already: the motor gives way"""
    from cad.parts import motor as MO
    x, z = MO.bolt_xz(P)[0]
    import numpy as np
    from cad.lib import tf
    p = tf.apply(tf.inv(MO.M_motor(P)), np.array([[x, 0.0, z]]))[0]
    f = 36.0 / math.hypot(p[0], p[1])
    P.MOTOR = dict(P.MOTOR_GUESS, ears=[(p[0] * f, p[1] * f, 3.2), (-p[1] * f, p[0] * f, 3.2), (-p[0] * f, -p[1] * f, 3.2)])
    assert MO.ears_free(P) < 0 and any("turn the motor" in q for q in MO.checks(P))
    plate = MO.plate_solid(P).volume()
    t = MO.turn(P)
    P.MOTOR = dict(P.MOTOR, turn_deg=t)
    assert 0 < abs(t) <= 60 and MO.checks(P) == [] and abs(MO.plate_solid(P).volume() - plate) < 1e-6


@pytest.mark.parametrize("change, words", [(dict(rim_in_d=None), "rim_in_d"), (dict(ears_fixed=None), "ears_fixed"), (dict(wheel_d=90.0), "can not be an open wiper motor"), (dict(pin_d="6"), "not a number"),
                                           (dict(ears_fixed="glue"), "ears_fixed must be")])
def test_half_or_silly_sizes_stop_before_anything_is_built(tmp_path, change, words):
    from tools import motor_day as D
    m = dict(pretend.motor_a(), ears_fixed="own")
    m.update(change)
    m = {k: v for k, v in m.items() if v is not None}
    fn = tmp_path / "m.json"
    fn.write_text(json.dumps(m))
    with pytest.raises(SystemExit, match=words):
        D.load(str(fn))


def test_no_pretended_motor_was_left_in_the_repository():
    fn = os.path.join(REPO, "base", "spec", "motor_measured.json")
    assert not os.path.exists(fn) or "pretend" not in open(fn).read()


def test_the_page_is_one_page():
    r = subprocess.run(["pdfinfo", os.path.join(HERE, "MOTOR_DAY.pdf")], capture_output=True, text=True)
    assert "Pages:           1" in r.stdout
