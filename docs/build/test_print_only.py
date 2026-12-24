"""tools/print_only.py: every piece of the launcher can be printed alone, as the very shape on its plate, and the page LAUNCHER_PIECES knows today's plates.
Red page: run docs/next_version/faster_print/launcher_pieces/make.py"""
import json, os, subprocess, sys
import numpy as np, pytest
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")); D = ROOT + "/docs/next_version/faster_print/launcher_pieces/"
sys.path[:0] = [ROOT + "/docs/next_version/faster_print/supports", ROOT + "/base"]
from sign import sign  # noqa: E402
from tools import print_only as O, ready_to_print as R  # noqa: E402
J = json.load(open(D + "pieces.json"))


def same(a, b): return a.shape == b.shape and np.abs((a - a.min(0)) - (b - b.min(0))).max() < .002


@pytest.mark.parametrize("nr", range(len(O.plates())))
def test_every_piece_can_be_made_and_is_the_shape_on_the_plate(nr, tmp_path):
    j, names = O.plates()[nr]; src = {n: (v, t) for n, v, t in R.read(R.outer(j))}
    for n in names:
        assert O.PLAIN[O.kind(n)]          # it has a name for people
        (_, v, t), = O.arrange([(n, *src[n])], rim=j.brim_mm if R.brimmed(j, n) else 0); assert same(v, src[n][0]) and v.min() > -.002 and v[:, :2].max() < R.BED, n
    n = min(names, key=lambda n: len(src[n][0])); fn = str(tmp_path / "x.3mf"); job, _ = O.make([(j, n)], fn)          # the smallest one through the whole program, file and all
    (m, v, t), = R.read(fn); assert m == n and same(v, src[n][0]) and np.array_equal(t, src[n][1])
    a, b = R.settings(job)[0], R.settings(j)[0]; assert {k for k in a if a[k] != b.get(k)} == set(), "other settings than its plate"


def test_plain_names_find_the_piece():
    assert {n for _, n in O.find("winch shaft")} == {"winch_shaft"} and O.find("sled", black=True)[0][0].plastic == "PPA-CF" and len({n for _, n in O.find("spring pin")}) == 4
    with pytest.raises(AssertionError): O.find("wheel")
    with pytest.raises(AssertionError): O.make(["sled", "soft finger"], "/dev/null")          # two plastics


def test_the_page_is_not_older_than_the_plates():
    assert sorted(q["plate"] for q in J["plates"]) == sorted(os.path.basename(R.outer(j)) for j, _ in O.plates())
    for j, ps in O.plates(): q = next(q for q in J["plates"] if q["plate"] == os.path.basename(R.outer(j))); assert q["sign"] == sign(R.outer(j)) and sorted(q["whole"]) == sorted(ps), q["plate"] + " has changed, run launcher_pieces/make.py"
    for q in J["ready"]:
        assert sign(D + "ready/" + q["file"]) == q["sign"]; got = {n: v for n, v, _ in R.read(D + "ready/" + q["file"])}; assert sorted(got) == sorted(q["pieces"])
        for n, v in got.items(): assert any(same(v, w) for j, ps in O.plates() if n in ps and j.plastic != "PPA-CF" for m, w, _ in O._read(R.outer(j)) if m == n), n


def test_the_page_names_every_piece():
    t = " ".join(subprocess.run(["pdftotext", "-raw", D + "LAUNCHER_PIECES.pdf", "-"], capture_output=True, text=True, check=True).stdout.split()).lower()
    for j, ps in O.plates():
        for n in ps: assert O.PLAIN[O.kind(n)][0] in t, n
