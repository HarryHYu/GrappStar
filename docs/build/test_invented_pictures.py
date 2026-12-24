"""Every picture with made-up numbers in docs/ and testkit/ says so all over itself (testkit/stamp.py).
A new one turns this red until it is stamped and stands in LIST. Figures kept as PDF are not looked at here: their programs print the word across them."""
import glob
import os
import subprocess
import sys

sys.dont_write_bytecode = True
R = os.path.abspath(os.path.dirname(os.path.abspath(__file__)) + "/../..")
sys.path.insert(0, R + "/testkit")
from stamp import stamped  # noqa: E402

E, C = "docs/report/paper/experiment/invented_results/", "docs/report/paper/cart_paper/pretend/"
LIST = ["docs/next_version/anchor_tests/results/example_INVENTED_slide.png", "docs/next_version/anchor_tests/img/example_INVENTED.png",
        E + "fig_formulas.png", E + "fig_pulls.png", E + "fig_ratio.png", E + "fig_soil.png", E + "one_morning.png", C + "fig_end.png", C + "fig_pulls.png", C + "fig_ratio.png",
        "docs/report/predictions/pretend/result.png", "docs/report/predictions/pretend/first_ten/result.png", "testkit/sled/example_MADE_UP.png"] + [f"docs/build/photos/INVENTED_photo_{n}.jpg" for n in (102, 105, 108)] + [f"docs/build/photos/INVENTED_hands_page_{n}.jpg" for n in ("04", "08")]


def test_every_picture_with_made_up_numbers_is_in_the_list():
    files = subprocess.check_output(["git", "-C", R, "ls-files", "-co", "--exclude-standard", "docs", "testkit"], text=True).split()
    found = [f for f in files if f.lower().endswith((".png", ".jpg", ".jpeg", ".webp")) and any(w in f.lower() for w in ("invented", "pretend", "made_up", "made-up", "fake"))]
    new = sorted(set(found) - set(LIST)); assert not new, f"stamp it (testkit/stamp.py) and add it to LIST: {new}"
    gone = [f for f in LIST if not os.path.exists(os.path.join(R, f))]; assert not gone, f"not there any more, take it out of LIST: {gone}"


def test_each_one_is_stamped_all_over():
    bare = [f for f in LIST if not stamped(os.path.join(R, f))]; assert not bare, f"not stamped: {bare}"
