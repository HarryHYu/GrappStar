"""How heavy are the black launcher prints when the parts that may stay ordinary plastic are left out?   python slice_black.py  -> grams.json
Same shapes, same places, same settings as base/print_sets/ready, only parts deleted (base/tools/print_only.py). Needs BAMBU_STUDIO and BAMBU_WORK. PLA: the same part alone in ordinary plastic."""
import json, os, sys, tempfile; H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.abspath(H + "/../../../../base"))
from concurrent.futures import ProcessPoolExecutor
from tools import print_only as O, ready_to_print as R
SPRING = "launch_carriage launch_gear_stub spring_pin_1 spring_pin_2 spring_pin_3 spring_pin_4 bearing_key_1 bearing_key_2".split()
SETS = {"sled and small parts": (SPRING, True), "yoke and sleeve": (["launch_carriage_yoke", "launch_sleeve"], True), "main shaft and small motor gear": (["drum_shaft", "motor_pinion"], True), "main shaft, small motor gear, winch gear": (["drum_shaft", "motor_pinion", "winch_gear"], True)}
SETS.update({n + ", black": ([n], True) for n in ("winch_shaft", "winch_collar", "winch_gear", "motor_shaft", "motor_cover", "motor_disc", "motor_puck", "drum_shaft", "motor_pinion", "launch_sleeve", "launch_carriage_yoke", "launch_carriage", "launch_gear_stub")})
def one(q):
    n, (w, black) = q
    with tempfile.TemporaryDirectory(dir=R.workdir()) as d: O.make(w, d + "/x.3mf", black); r = O.sliced(d + "/x.3mf")
    assert not r["warnings"] and not r["outside"], (n, r); return n, dict(grams=r["grams"], minutes=r["minutes"], parts=w)
if __name__ == "__main__":
    with ProcessPoolExecutor(3) as ex: G = dict(ex.map(one, SETS.items()))
    json.dump(G, open(H + "/grams.json", "w"), indent=1); [print(n, q["grams"], q["minutes"]) for n, q in G.items()]
