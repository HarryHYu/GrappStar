"""Do the drills turn INTO the ground on every 3D page and film? A right-hand thread goes in clockwise, seen towards its tip, a left-hand one the other way round.
    python3 -m pytest -q docs/media/src/test_drill_hand.py          needs numpy
On 24 December 2026 two places were wrong: the finished mission page and the dart viewer of versions 35 to 39 (the threads changed sides with version 35)."""
import base64, json, os, re, sys
import numpy as np
import pytest
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, "../../.."))
sys.path[:0] = [HERE, os.path.join(ROOT, "render", "motion")]
import check_drill_hand as C
WANT = {34: dict(L=1, R=-1), 35: dict(L=-1, R=1), 36: dict(L=-1, R=1), 37: dict(L=-1, R=1), 38: dict(L=-1, R=1), 39: dict(L=-1, R=1)}
read = lambda f: open(os.path.join(ROOT, f), encoding="utf-8").read()


def thread(n, s):
    """the hand of the thread in the drawing itself: +1 right, -1 left"""
    v = C.points(os.path.join(ROOT, f"kedge/out{n}/drill_leg_{s}_auger.stl")); x, r, a = v[:, 0], np.hypot(v[:, 1], v[:, 2]), np.arctan2(v[:, 2], v[:, 1]); best = (0, 0)
    for lo in np.linspace(x.min() + 30, x.max() - 40, 4):
        q = (x > lo) & (x < lo + 26); k = q & (r > .95 * np.percentile(r[q], 98))
        best = max([best] + [(abs(np.exp(1j * (a[k] - h * 2 * np.pi * x[k] / C.PITCH)).mean()), h) for h in (1, -1)])
    assert best[0] > .9; return best[1]


@pytest.mark.parametrize("n", WANT)
def test_thread_note_and_program_agree(n):
    import dart_motion
    notes = {p["name"][10]: 1 if "right-hand" in p["note"] else -1 for p in json.loads(read(f"kedge/pub{n}/parts.json"))["parts"] if re.fullmatch("drill_leg_[LR]_auger", p["name"])}
    assert {s: thread(n, s) for s in "LR"} == WANT[n] == notes
    assert {s: v["drill_in_sign"] for s, v in dart_motion.joint_map(os.path.join(ROOT, f"kedge/out{n}"))["augers"].items()} == WANT[n]


def test_the_films():
    with pytest.raises(SystemExit) as e: C.main()
    assert e.value.code == 0


def test_the_finished_mission_page():
    t = read("base/out/system/sim.html")
    for s, want in WANT[37].items():
        i = t.index('{"name":"dart_auger_%s","parent"' % s); a = t.index('"v":"', i) + 5; v = np.frombuffer(base64.b64decode(t[a:t.index('"', a)]), "<f4")
        assert (v[np.abs(v).argmax()] - v[0]) * want > 0, s


@pytest.mark.parametrize("f", ["kedge/viewer.html"] + [f"kedge/pub{n}/index.html" for n in ("", 31, 32, 33, 34, 35, 36, 37, 38, 39)])
def test_the_dart_viewer(f):
    assert "(/left-hand/.test(q.p.note)?-1:1)*(isFoot?-1:1)" in read(f)
