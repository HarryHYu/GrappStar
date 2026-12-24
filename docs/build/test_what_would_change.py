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


def test_my_three_numbers():
    pytest.importorskip("numpy")
    if not os.path.exists(os.path.join(R, "..", "next_version", "which_way", "places.npz")):
        pytest.skip("small checkout: the sum is not here")
    sys.path.insert(0, R)
    import what_would_change as W
    def sand(turned, scoop, n=6, m=5):
        return "# helper_push_kg=0.7\nsoil,round,piece,kg_first_5cm,kg_60_to_120cm,end,note\n" + "".join(f"dry sand,{r},cart turned,{turned},,out,INVENTED\n" for r in range(n)) + "".join(f"dry sand,{r},one scoop,0.5,{scoop},out,INVENTED\n" for r in range(m))
    last = lambda *a: W.mine(sand(*a[0]), a[1])[-1]
    assert "build none" in last((3.0, 6), "pass") and "small screw" in last((1.0, 6), "pass") and "the scoop" in last((1.0, 6), "fail") and "build none" in last((1.0, 3), "fail")
    assert "NO ANSWER" in last((1.6, 6), "pass") and "NO ANSWER" in last((1.0, 6), "open") and "NO ANSWER" in last((1.0, 6, 5), "pass") and "NO ANSWER" in last((1.0, 4.3), "fail")
