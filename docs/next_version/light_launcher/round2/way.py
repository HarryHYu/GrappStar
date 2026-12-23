"""How much way is left to pull the rover out?  Runs both drag sums of ../../one_scoop with the thick keel in many simulated dry sands: after how many cm does the scoop hold what the rover needs?  python way.py"""
import os, sys, math
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H+"/../../one_scoop"); os.chdir(H+"/../../one_scoop")
from smallest import *; from nose_cost import var
def J(x):
    sim, p, i, e = x; q = {a: v for a, v in {**p, "edge": e}.items() if a != "k"}
    if sim == "C": a = modC(**q); w = design.pull(a, soilC("dry sand", i), 1.6, start=simC.on_ground(a), stop=150.); return np.asarray(w["pull"]), np.asarray(w["T"])
    r = simA.run(modA(**q), SOILA["dry sand"][i], 1.6, .002, line0=3.5, start=.002); return r[:, 0], r[:, 1]
if __name__ == "__main__":
    with Pool(4) as pool:
        for s, kg, need, name in ((.6, 3, 8.8, "69 g"), (.6, 3, 13.2, "69 g, 1.5 x"), (.7, 5, 14.7, "104 g"), (.7, 5, 22., "104 g, 1.5 x")):
            p, e = var(s, "keel 1.5 x")
            for sim, n in (("C", 60), ("A", 11)):
                R = pool.map(J, [(sim, dict(p), i, e) for i in range(n)], chunksize=3); d = np.array([w[np.argmax(T >= need)] if (T >= need).any() else np.inf for w, T in R])
                print(f"{kg} kg, {name}, needs {need:.0f} N, sum {sim}: holds it after cm: half of the sands {100*np.median(d):.0f}, 3 of 4 {100*np.percentile(d, 75, method='higher'):.0f}; share by 60 cm {100*np.mean(d <= .6):.0f} %, 90 cm {100*np.mean(d <= .9):.0f} %, 120 cm {100*np.mean(d <= 1.2):.0f} %", flush=True)
    # --- the way.  Winch mouth 7 cm in front of the deck, rail end 1 cm, line end of the scoop 12 cm nearer than its middle
    line = lambda throw: throw+.01-.07-.12
    print("\nline that lies out, minus digging, minus the last bit where the line gets too steep = way for the rover")
    for t, w in ((2.14, "expected"), (1.7, "short"), (2.5, "long")):
        print(f"  throw {t:.1f} m ({w}): line {line(t):.2f} m; dug in after 40 cm, stop 0.8 m before: {line(t)-1.2:.2f} m; after 60 cm: {line(t)-1.4:.2f} m; after 40 cm, stop 0.4 m before: {line(t)-.8:.2f} m")
    need = .5; print(f"needed: front wheels out and the rear wheels (30 cm behind, G) through the same holes (wheel 10 cm, hole about 15 cm, G): 0.45 to {need} m")
    for dig, stop in ((.4, .8), (.6, .8)): print(f"smallest throw, dug in after {dig} m: {need+dig+stop+.18:.1f} m; if it may fall 20 % short: {(need+dig+stop+.18)/.8:.1f} m")
