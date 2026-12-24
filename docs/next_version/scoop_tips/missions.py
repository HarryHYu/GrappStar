"""Of 100 missions, how many free the rover?  Thrown and laid down by hand kept apart.   python missions.py > missions.txt, missions.json
Thrown: holds after the landing (holds.json, lowest and highest of three sands) x the rover still gets its 60 cm (../light_launcher/round2/how_far.txt, divided by the 88 of 100 sands in which that sum digs in at all) x line runs free 0.9 x nose stays whole 0.9 (both GUESSED).
Laid by hand before the crossing: digs in 0.85 (our planning number; this sum says more) x line 0.9. The hand has pulled it in, so no way is lost.  Heavier scoops fly less far from the same launcher: the 2.4 m column."""
import json, os, re, sys, math; H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H+"/../light_launcher/round2"); sys.dont_write_bytecode = True
import throw; J = json.load(open(H+"/holds.json")); T = open(H+"/../light_launcher/round2/how_far.txt").read().split("104 g: of 100")[1]; LINE, NOSE, HAND = .9, .9, .85
def on(share, kg, m): return int(re.search(rf"share {share}, {kg} kg:.*?\| {m} m +(\d+)", T)[1])/88
def lo_hi(nm, k="thrown"): v = [J[nm][s][k] for s in ("stirred", "skin x0.4", "skin x1.0")]; return min(v), max(v)
def thrown(nm, share, kg, m): return [round(v*min(1, on(share, kg, m))*LINE*NOSE) for v in lo_hi(nm)]
if __name__ == "__main__":
    o = {}
    for nm in ("104 g", "104 g + 75 g of coins on the blade", "104 g as a flat V + 75 g at the nose"):
        g = J[nm]["grams"]; v = throw.leave(212, g/1e3); x = throw.fly(v, g/1e3)[0]; m = "3.0" if nm == "104 g" else "2.4"; o[nm] = {f"{s} {kg} kg": thrown(nm, s, kg, m) for s in ("0.3", "0.5") for kg in (2, 3, 5)}
        print(f"THROWN {nm}: {g:.0f} g, the drawn launcher throws it {x:.1f} m | holds after landing {lo_hi(nm)[0]} to {lo_hi(nm)[1]} of 100 | of 100 missions: "+"; ".join(f"{k} {a} to {b}" for k, (a, b) in o[nm].items()))
    o["by hand"] = round(100*HAND*LINE); print(f"LAID BY HAND, 140 g: digs in {lo_hi('140 g', 'laid')[0]} to {lo_hi('140 g', 'laid')[1]} of 100 by this sum, before other inputs were tried (then 10 to 100), we plan with 85 | of 100 missions {o['by hand']}, if the wheels need less than half of the weight"); print("before: 0.85 x 0.78 x 0.9 x 0.9 = 54, 'about half'")
    json.dump(o, open(H+"/missions.json", "w"), indent=1)
