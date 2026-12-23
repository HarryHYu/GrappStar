"""python test_predict.py   (or pytest). Under a minute."""
import math, os, sys, tempfile
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from predict import *
def near(a, b, t=.01): assert abs(a - b) <= t * abs(b), (a, b)
def tmp(t): f = tempfile.NamedTemporaryFile("w", suffix=".csv", delete=False); f.write(t); f.close(); return f.name
HEAD = "date,place,soil,spot,rod_mm,depth_mm,kg,own_g,friction_kg,note\n"
def test_pressure(): near(pressure(1, 0, 0, 4), 9.81 / 12.566); near(pressure(1, 500, .5, 4), .7807); near(pressure(1, 0, 0, 8), .1952)
def test_drop(): near(drop_pressure(700, 50, 50, 8), .7 * 9.81 * .55 / .05 / 50.27)
def test_friction_shared():
    d, say = read_nail(tmp(HEAD + "d,p,dug bed,1,4,30,1,0,0.2,\nd,p,dug bed,2,4,30,2,0,,\n")); near(d["dug bed"][0][30], .8 * .7807); near(d["dug bed"][1][30], 1.6 * .7807); assert not say
def test_no_friction_is_said(): assert read_nail(tmp(HEAD + "d,p,dug bed,1,4,30,1,0,,\n"))[1]
def test_bad_lines():
    for t in ("d,p,mud,1,4,30,1,0,,\n", "d,p,dug bed,1,4,30,1,48000,,\n", "d,p,dug bed,1,4,30,0.1,0,5,\n"):
        try: read_nail(tmp(HEAD + t)); assert False, t
        except ValueError: pass
def test_t7():
    """with the real head line and the real soil names of the test kit"""
    kit = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../testkit/templates"); head = open(os.path.join(kit, "T7_soil.csv"), encoding="utf-8-sig").readline().strip().split(","); col = open(os.path.join(kit, "COLUMNS.md"), encoding="utf-8").read()
    assert all(f"`{k}`" in col for k in T7_KIND)
    v = dict(soil_kind="bed_dug", rod_mm="8", rod_g="700", drop_cm="50", rod1_mm="50", rod2_mm="60"); d, _ = read_t7(tmp(",".join(head) + "\n" + ",".join(v.get(h, "") for h in head) + "\n"))
    assert len(d["dug bed"]) == 2; near(d["dug bed"][0][50], 1.503)
def test_soft_and_hard():
    s, h = [predict([{30: q, 100: q}] * 5, "settled loam", N=16) for q in (.05, 2.5)]
    assert s["dart"]["300 g"][0] > 80 and h["dart"]["300 g"][1] < 5 and s["fork"][0] > 60 and h["fork"][1] < 10 and h["push"][0] > s["push"][1] and s["dart"]["slack"][0] <= s["dart"]["300 g"][0]
def test_sand_grows():
    from model import soils, q_at; so = soils("dry sand", spots=[{100: .2}], N=1)[0][0]; near(q_at(so, .05) / 1e6, .1); near(q_at(so, .15) / 1e6, .3); assert q_at(so, 0) == 0
def test_drill_push_by_hand():
    """10 mm in, q 0.16 MPa: core 4.3 mm wide, thread 11.6 mm: worked out on paper 1.4 + 0.7 - 0.25 = 1.85 N"""
    import numpy as np; from model import state, DRILL
    so = dict(c=2000., phi=28., g=12.5e3, rem=.75, turn=.6, sand=False, zs=np.array([0., .1]), qs=np.array([.16e6, .16e6])); n, g, _ = state(so, DRILL, .010, .5, 0); near(n - g, 1.85, .1)
def test_same_as_anchor_b():
    """old guesses: the new sum must give about the published share for the fork with hammer: dug bed 100, settled loam 70 %"""
    from model import job, share, GUESS
    for nm, p in (("dug bed", 100), ("settled loam", 70)): r = job((nm, dict(rng_q=GUESS[nm], top=1.), 40, False))[1]; assert abs(share(r["fork"][0]) - p) <= 12, (nm, share(r["fork"][0]))
if __name__ == "__main__":
    n = 0
    for k, f in list(globals().items()):
        if k.startswith("test_"): f(); n += 1; print("ok", k)
    print(n, "of", n, "passed")
