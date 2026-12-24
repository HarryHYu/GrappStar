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
import check_reel as R
WANT = {34: dict(L=1, R=-1), 35: dict(L=-1, R=1), 36: dict(L=-1, R=1), 37: dict(L=-1, R=1), 38: dict(L=-1, R=1), 39: dict(L=-1, R=1)}
read = lambda f: open(os.path.join(ROOT, f), encoding="utf-8").read()


def hand(v):
    """the hand of a thread along x, out of its points: +1 right, -1 left"""
    x, r, a = v[:, 0], np.hypot(v[:, 1], v[:, 2]), np.arctan2(v[:, 2], v[:, 1]); best = (0, 0)
    for lo in np.linspace(x.min() + 30, x.max() - 40, 4):
        q = (x > lo) & (x < lo + 26); k = q & (r > .95 * np.percentile(r[q], 98))
        best = max([best] + [(abs(np.exp(1j * (a[k] - h * 2 * np.pi * x[k] / C.PITCH)).mean()), h) for h in (1, -1)])
    assert best[0] > .9; return best[1]


def thread(n, s): return hand(C.points(os.path.join(ROOT, f"kedge/out{n}/drill_leg_{s}_auger.stl")))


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


def test_the_scene_of_the_website():
    """the program sets the sign itself; in the first picture one drill after the other turns once, also the way it goes in"""
    for f in ("site_sources/scene/src/rig.js", "site/app/scene.js"): assert re.search(r"\[\['dart_auger_L', -1\], \['dart_auger_R', 1\]\]", read(f).replace('"', "'")), f
    for f in ("site_sources/scene/src/film.js", "site/app/scene.js"): assert re.search(r"dart_auger_R: 360 \*.{0,60}dart_auger_L: -360 \*", read(f)), f


def test_build_it_in_3d():
    """nothing turns there, but each drill must have its own thread, and no part may be mirrored"""
    s = read("base/print_sets/BUILD_IN_3D.html"); get = json.JSONDecoder().raw_decode; items = get(s, s.index("window.B3D=") + 11)[0]["items"]
    for side, want in WANT[39].items():
        it = items[f"d:drill_leg_{side}_auger"]; m = get(s, re.search(r"B3D\.mesh\[%d\]=" % it["g"], s).end())[0]
        v = np.array(m["o"]) + (np.frombuffer(base64.b64decode(m["v"]), "<i2").reshape(-1, 3) + 32500.) * m["s"]; v = v - [0, (v[:, 1].min() + v[:, 1].max()) / 2, (v[:, 2].min() + v[:, 2].max()) / 2]
        assert np.linalg.det(np.array(it["m"]).reshape(3, 4)[:, :3]) > 0 and hand(v) == want, side


@pytest.mark.parametrize("page", R.MOVING + R.STUBS)
def test_the_line_goes_onto_the_drum_on_the_right_side(page): assert R.good(R.reel(page)), page
