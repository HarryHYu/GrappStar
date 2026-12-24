"""How to USE the scoop when a person lays it before the crossing.  python use.py > use.txt   (about 2 minutes)
Everything is CALCULATED: two drag sums of two teams (../one_scoop, 104 g curves kept in ../light_launcher/round2/curves.npz), simulated loose dry sands.  G = guessed.  Nothing was laid or pulled."""
import os, sys, math, json; H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H+"/../one_scoop", H+"/../light_launcher/round2"]; sys.dont_write_bytecode = True; os.chdir(H+"/../one_scoop")
import numpy as np
from multiprocessing import Pool
G, TOP, SHARE = 9.81, .45, .5                      # kg of winch on the rover (G); wheel share the page is made for, not measured yet
SIZE = {"104 g": .70, "140 g": .8125}; ANGLES = (0, 4, 8.5, 12, 17, 22, 30, 90)
def J(x):
    """pull by hand until the scale shows 2.5 kg; then a line under a fixed angle: the most it holds on the next 35 cm; same pull again after a slack line"""
    from smallest import modC, soilC, design, simC
    from nose_cost import var
    s, i = x; p, e = var(s, "keel 1.5 x" if s < .8 else "as drawn"); a = modC(**{k: v for k, v in {**p, "edge": e}.items() if k != "k"}); S = soilC("dry sand", i); r = design.pull(a, S, 1.5, start=simC.on_ground(a), stop=150.); T = np.asarray(r["T"])
    if not (T >= 24.5).any(): return None
    k = int(np.argmax(T >= 24.5)); q = (-r["depth"][k], math.radians(r["shank"][k]), math.radians(r["fluke"][k])); again = simC.simulate(a, S, .3, start=q, dist=3., height=.05, step=.001); j = np.asarray(again["T"]) >= 24.5
    return [r["pull"][k]*100, design.tipdepth(a, dict(depth=r["depth"][k], fluke=r["fluke"][k])), r["shank"][k], r["fluke"][k], again["pull"][int(np.argmax(j))]*100 if j.any() else 99.]+[design.release(a, S, "eye", w, stop_at=24.5)[0] for w in ANGLES]
def need(kg, deg, share=SHARE): a = math.radians(deg); return (share*math.cos(a)+math.sin(a))*(kg+TOP)*G
if __name__ == "__main__":
    z = np.load(H+"/../light_launcher/round2/curves.npz"); print("1. THE PULL BY HAND: in how many of 100 sands does the scale show it, after at most so many cm?  first team's sum / second team's sum")
    for k in SIZE:
        for q in (1.8, 2.5, 3.0):
            m = {s: np.maximum.accumulate(z[k+"|"+s], 1) >= q*G for s in "CA"}; f = {s: v[v[:, 200]].argmax(1) for s, v in m.items()}
            print(f"  {k}, {q} kg: "+", ".join(f"{c} cm {100*m['C'][:, c].mean():.0f} / {100*m['A'][:, c].mean():.0f}" for c in (40, 60, 120, 200))+f" | when it comes: middle {np.median(f['C']):.0f} / {np.median(f['A']):.0f} cm, 9 of 10 by {np.percentile(f['C'], 90):.0f} / {np.percentile(f['A'], 90):.0f}")
    print("\n2. AFTER THAT PULL (first team's sum, sands in which 2.5 kg came): 10 / 50 / 90 of 100"); pose = {}
    with Pool(4) as P:
        for k, s in SIZE.items():
            R = np.array([r for r in P.map(J, [(s, i) for i in range(40)], chunksize=2) if r], float); p = np.percentile(R, (10, 50, 90), axis=0); t = lambda c, d=0: " / ".join(f"{v:.{d}f}" for v in p[:, c]); pose[k] = dict(tip=p[1, 1], arm=p[1, 2], blade=p[1, 3])
            print(f"  {k}: nose {t(1)} mm deep, arm slopes {t(2)} deg, blade {t(3)} deg.  Slack, then pulled again: 2.5 kg back after {t(4, 1)} cm")
            for w, c in zip(ANGLES, range(5, 13)): print(f"     line {w:4.1f} deg up from the sand: holds at most {t(c)} N, {100*np.mean(R[:, c] >= need(3, 0)):3.0f} of 100 hold what a 3 kg rover needs ({need(3, 0):.0f} N)")
    json.dump(pose, open(H+"/pose.json", "w"))
    print(f"\n3. WHAT THE ROVER NEEDS, by hand: (share x cos + sin) x (rover + {TOP} kg).  Wheel share {SHARE}, and x 1.5 as the number on the scale")
    for kg in (2, 3): print(f"  {kg} kg: "+", ".join(f"{d} deg uphill {need(kg, d):.0f} N, test {need(kg, d)*1.5/G:.1f} kg" for d in (0, 5, 10, 15))+f" | wheel share 0.3, level: {need(kg, 0, .3):.0f} N; locked wheels 0.9: {need(kg, 0, .9):.0f} N; the small winch gives 21 N")
    print("\n4. HOW NEAR MAY THE REAR COME?  distance at which the line gets 8.5 / 12 deg steep"); [print(f"  line leaves the rover {h} cm above the sand: {h/math.tan(math.radians(8.5)):.0f} / {h/math.tan(math.radians(12)):.0f} cm") for h in (5, 8, 12)]
    print(f"  hand pulling on 2 m of cord, 20 cm above the sand: {math.degrees(math.atan(.2/2)):.0f} deg, 40 cm: {math.degrees(math.atan(.4/2)):.0f} deg, 100 cm: {math.degrees(math.atan(.5)):.0f} deg")
    print(f"\n5. PLACES: rest 0.8 m + rover 0.35 m + 0.35 m of air = the dug-in scoop lies 1.5 m before the soft place; it moves up to 0.75 m while it digs in (9 of 10 by 0.45): lay it 2.2 m before.  Longest crossing = line - 1.5 m")
    print(f"   15 deg to the side: {100*math.tan(math.radians(15)):.0f} cm for each metre from the scoop")
