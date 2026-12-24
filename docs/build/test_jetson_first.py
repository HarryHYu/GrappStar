"""JETSON_FIRST.pdf: the messages it names are the ones the programs print, its lines are real, and it is as new as its text."""
import pathlib
import re
import shutil
import subprocess
import sys

import pytest

H = pathlib.Path(__file__).resolve().parent
ROOT = H.parents[1]
sys.path.insert(0, str(H))
import make_jetson_first as J  # noqa: E402


def flat(s):
    return re.sub(r"\s+", "", s)


def test_messages_are_real():
    src = {f: (ROOT / f).read_text(encoding="utf-8") for f in ("jetson_smart/smart_rover/__main__.py", "jetson_smart/smart_rover/demo.py", "jetson_smart/smart_rover/check.py", "scripts/get.sh")}
    for word, f in (("numpy is too new", "jetson_smart/smart_rover/__main__.py"), ("does not let you use the camera", "jetson_smart/smart_rover/demo.py"), ("I see no camera", "jetson_smart/smart_rover/demo.py"),
                    ("none gives a picture", "jetson_smart/smart_rover/demo.py"), ("CAMERA BUSY", "jetson_smart/smart_rover/demo.py"), ("CANNOT TELL", "jetson_smart/smart_rover/demo.py"), ("STUCK", "jetson_smart/smart_rover/demo.py"),
                    ("READY", "jetson_smart/smart_rover/check.py"), ("this folder is on another branch", "scripts/get.sh"), ("DONE", "scripts/get.sh")):
        assert word in J.PAGE and word in src[f], word
    assert (ROOT / "jetson_smart/start.py").is_file() and "sudo adduser $USER video" in J.PAGE and "sudo adduser $USER video" in src["jetson_smart/smart_rover/demo.py"]


def test_same_long_line_everywhere():
    for f in ("jetson_smart/HOW_TO.md", "jetson/README.md", "docs/build/START_HERE.md"):
        assert J.GET in (ROOT / f).read_text(encoding="utf-8"), f


@pytest.mark.skipif(not shutil.which("pdftotext"), reason="no pdftotext")
def test_the_page_is_new():
    t = subprocess.run(["pdftotext", "-raw", str(J.OUT), "-"], capture_output=True, text=True).stdout
    assert t.count("\f") == 1 and J.GET in t                    # one page, the long line in one row
    for cell in re.findall(r"<td>(.*?)</td>", J.PAGE):
        assert flat(re.sub(r"<[^>]+>", "", cell)) in flat(t), cell
