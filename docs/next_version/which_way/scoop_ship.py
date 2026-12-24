"""Two anchors that others MEASURED in dry sand, scaled to our scoops.   python scoop_ship.py > scoop_ship.txt   (about 1 minute)
hold = K x weight of a cubic metre of sand x (blade area, outline) ** 1.5.  For the same shape at another size this is the paper's own rule (length cubed). For another shape it is a guess."""
import os, sys; import numpy as np
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from one_rule import rule, line
G = 9.81; N = 24
# model ship's anchor AC-14, 1:24, dry fine sand (Bird and others 2025, accepted text): blade outline 71.46 x 90.25 mm; read off figure 5 in tonnes for the BIG anchor, after 5.6 blade lengths (as far as our scoop goes) and at the end
SHIP = {"very loose": (.25, 34, 37), "loose": (.38, 36, 38), "medium": (.55, 34, 38), "dense": (.82, 31, 31.5)}; GMAX, GMIN = 17580., 14590.
gam = lambda Dr: 1 / (Dr / GMAX + (1 - Dr) / GMIN)                   # weight of the sand from its relative density, N/m3
def ship(t, water): return t * 1000 * G / N**3 / ((16.4 / N) if water else 1.)     # water: the big anchor stands for sand under water, 16.4 / 24 as heavy as dry
def area(L, w, tip): return w * .18 * L + (w + tip) / 2 * .82 * L                   # our blades: full width over 18 % of the length, then straight to the tip
A = {"ship": .07146 * .09025, "plough": .075 * .10 + .5 * .075 * .10, "104 g": area(.118, .129, .004), "140 g": area(.137, .150, .004)}; M = {"ship": 350, "plough": 250, "104 g": 104, "140 g": 141}
if __name__ == "__main__":
    print("blade outline cm2 | own mass g | g for each cm2 (ship: 350 g with its instruments, newer paper)"); [print(f"  {k:7s}{1e4*A[k]:6.0f} |{M[k]:6.0f} |{M[k]/1e4/A[k]:5.1f}") for k in A]
    K = []; print("\nSHIP'S ANCHOR at model size, N: water counted / not counted; and K")
    for nm, (Dr, a, b) in SHIP.items():
        q = [ship(t, w) for t in (a, b) for w in (True, False)]; k = [x / gam(Dr) / A["ship"]**1.5 for x in q]; K.append(k); print(f"  {nm:11s} sand {gam(Dr)/1000:.1f} kN/m3 | after 5.6 lengths {q[0]:.0f} / {q[1]:.0f} | at the end {q[2]:.0f} / {q[3]:.0f} | K {k[0]:.1f} / {k[1]:.1f} , {k[2]:.1f} / {k[3]:.1f}")
    pl = [f / 15750 / A["plough"]**1.5 for f in (58, 70, 77, 79, 90)]; print("\nTHROWN PLOUGH, five pulls, 58 to 90 N, sand 15.75 kN/m3 (guess), head 15 x 10 cm, pointed over the front half (read off a photo): K", np.round(pl, 1), "mean", round(float(np.mean(pl)), 1))
    rng = np.random.default_rng(3); n = 200000; ks = np.array(K)[:, :2]; pick = rng.random(n) < .5
    k = np.where(pick, ks[rng.integers(0, 4, n), rng.integers(0, 2, n)], np.array(pl)[rng.integers(0, 5, n)]) * np.exp(.25 * rng.standard_normal(n)); g = rng.uniform(14500, 17000, n)    # .25: another shape, a guess
    print("\nOUR SCOOPS BY THEIR NUMBERS, IF THEY DIG IN: N, middle (8 of 10)     our sums after 66 cm: 36 / 25 / 43 and 55 / 48 / 83"); R = {}
    for nm in ("104 g", "140 g"): f = k * g * A[nm]**1.5; R[nm] = np.percentile(f, (50, 10, 90)); print(f"  {nm}: {R[nm][0]:.0f} ({R[nm][1]:.0f} to {R[nm][2]:.0f}) | by the ship alone {np.median(f[pick]):.0f}, by the plough alone {np.median(f[~pick]):.0f} | under 30 N: {100*np.mean(f < 30):.0f} of 100, under 43 N: {100*np.mean(f < 43):.0f}")
    print("\n3 kg ROVER, of 100 places: screw / thrown / laid out / none")
    for nm, kw in (("as it is: 30 N, slides in 15", {}), ("hold by their number", dict(scoop=R["104 g"][0], scoop_sd=.33)), ("halfway between", dict(scoop=(30 * R["104 g"][0])**.5)), ("their number, slides in 30", dict(scoop=R["104 g"][0], scoop_sd=.33, skate=.3)), ("their number, slides in 50", dict(scoop=R["104 g"][0], scoop_sd=.33, skate=.5)), ("30 N, slides in 50", dict(skate=.5)), ("their lowest, 8 of 10", dict(scoop=R["104 g"][1]))): y = rule(3, **kw)[0]; print(f"  {nm:32s}{line(y)}  scoop together {y[1]+y[2]:.0f}")
