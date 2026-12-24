"""docs/report/what_would_change.txt is what its program says today (a few seconds, needs numpy)."""
import os, subprocess, sys
import pytest
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "report")


def test_the_saved_output_is_the_programs_output():
    pytest.importorskip("numpy")
    if not os.path.exists(os.path.join(R, "..", "next_version", "which_way", "places.npz")):
        pytest.skip("small checkout: the sum is not here")
    out = subprocess.run([sys.executable, "-B", os.path.join(R, "what_would_change.py")], capture_output=True, text=True, check=True).stdout
    assert out == open(os.path.join(R, "what_would_change.txt"), encoding="utf-8").read()
