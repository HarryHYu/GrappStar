"""python3 -m pytest -q docs/next_version/feel_the_slide     (about 40 s; needs g++ and patch)"""
import os, shutil, subprocess, sys, tempfile
import pytest
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
pytest.importorskip("scipy")
import real_program
pytestmark = pytest.mark.skipif(not shutil.which("g++") or not shutil.which("patch"), reason="needs g++ and patch")


def test_the_switch_is_off_and_then_every_old_test_passes():
    with tempfile.TemporaryDirectory() as d:
        real_program.build(d); t = os.path.join(d, "firmware/dart/test")
        assert "#define KEDGE_FEEL_TURN 0" in open(os.path.join(d, "firmware/dart/kedge_dart/kedge_logic.h"), encoding="utf-8").read()
        for flag in ("0", "1"):
            subprocess.run(["g++", "-std=c++17", "-O1", "-w", "-DKEDGE_FEEL_TURN=" + flag, "-I../kedge_dart", "-o", "test_logic", "test_logic.cpp"], cwd=t, check=True)
            out = subprocess.run(["./test_logic"], cwd=t, capture_output=True, text=True).stdout; bad = [l for l in out.splitlines() if "FAIL" in l and "ALL PASS" not in l]
            assert "ALL PASS" in out and not bad, bad           # with 1 too: there the chip's direction never moves, so the old rule steps in


def test_the_new_rule_does_what_the_page_says():
    r = real_program.run(400); off, on = r["off"], r["on"]
    assert on["false"] < 1.5 < off["false"] and on["tips"][0] > 70 and on["turns"][0] > 75 > 25 > off["turns"][0] and on["creeps"][0] < 3 and on["jerks"][0] < 3
