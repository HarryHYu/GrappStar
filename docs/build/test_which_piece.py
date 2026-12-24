"""The sheet "Which piece is this?" is in true size, shows every piece of its print files, and nothing of the launcher.   python3 -m pytest -q docs/build/test_which_piece.py"""
import json
import os
import re
import shutil
import subprocess
import sys

import pytest

np = pytest.importorskip("numpy"); Image = pytest.importorskip("PIL.Image"); pytest.importorskip("numba"); pytest.importorskip("trimesh")
if not shutil.which("pdftoppm"): pytest.skip("needs poppler-utils", allow_module_level=True)
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); W = R + "/docs/next_version/faster_print/which_piece"; PDF = W + "/WHICH_PIECE.pdf"
S = json.load(open(W + "/sizes.json"))
# in a process of its own: many folders here have a make.py
ASK = f"import sys, json; sys.path.insert(0, {W!r}); import make as m; import numpy as np; print(json.dumps([{{n: [float(v) for v in np.ptp(q.vertices, axis=0)] for n, q in m.meshes().items()}}, sorted(m.SAME)]))"
M, SAME = json.loads(subprocess.run([sys.executable, "-B", "-W", "ignore", "-c", ASK], capture_output=True, text=True, check=True).stdout.splitlines()[-1])


@pytest.fixture(scope="module")
def pages(tmp_path_factory):
    d = str(tmp_path_factory.mktemp("w")); subprocess.run(["pdftoppm", "-r", "254", "-gray", "-png", PDF, d + "/p"], check=True)          # 254 dpi: 10 pixels for one mm
    return {i: np.asarray(Image.open(f"{d}/p-{i}.png").convert("L")) for i in range(1, 5)}


def test_the_line_is_50_mm(pages):
    for p in pages.values():
        L = [np.flatnonzero(r < 110) for r in p[60:140, 1400:2060]]; assert abs(max(x[-1] - x[0] + 1 for x in L if len(x)) - 503) <= 3


def test_every_drawing_is_as_big_as_its_piece_in_the_print_file(pages):
    for n, s in S.items():
        e = M[n]; assert abs(e[0] - s["mm"][0]) < .2 and abs(e[1] - s["mm"][1]) < .2, n
        b = pages[s["page"]][round(s["y"] * 10):round((s["y"] + s["mm"][1] + 2) * 10), round(s["x"] * 10):round((s["x"] + s["mm"][0] + 2) * 10)] < 225
        x, y = np.flatnonzero(b.any(0)), np.flatnonzero(b.any(1)); assert abs(x[-1] - x[0] + 1 - 10 * e[0]) <= 12 and abs(y[-1] - y[0] + 1 - 10 * e[1]) <= 12, (n, x[-1] - x[0], y[-1] - y[0], e)


def test_all_pieces_and_the_words():
    assert set(S) | set(SAME) == set(M) and len(M) == 49
    t = re.sub(r"\s+", " ", subprocess.run(["pdftotext", "-raw", PDF, "-"], capture_output=True, text=True, check=True).stdout)
    assert t.count("Keep it, it is no rubbish.") >= 10 and "This goes into the bin." in t and "100 %" in t
    assert not re.search(r"launcher|winch|spring|bearing|[\u2013\u2014]", t, re.I)
