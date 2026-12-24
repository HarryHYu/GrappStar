"""Which weight tells "bitten" from "only sliding" after a 10 cm pull?  Sum C and sum A of the table test (table_sums.py), small scoop 0.25, sharp edge 0.36 mm.   python hold10.py > hold10.txt
Grams on the thread itself; in the cup over the guide about 1.3 times as much (GUESSED there)."""
import os, sys; H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H+"/../table_test"); sys.dont_write_bytecode = True
from table_sums import *
if __name__ == "__main__":
    with Pool(4) as p:
        for n in ("salt", "dry sand"):
            rho = np.mean(MAT[n][0]); c = np.array(p.map(curve, [("scoop", .25, .00036, n, k, .001, .2) for k in range(100)], chunksize=3)); f = c[:, 1]
            print(f"{n}: after 5 / 10 cm, middle {np.median(c[:,0]):.0f} / {np.median(f):.0f} g, 10 to 90 of 100: {np.percentile(f,10):.0f} to {np.percentile(f,90):.0f}; holds at least " + ", ".join(f"{t} g: {100*np.mean(f>=t):.0f}" for t in (15, 20, 30, 40, 50, 80, 200)) + " of 100", flush=True)
            a = [x[0] for x in p.map(sumA, [("scoop", .25, .00036, k, rho, 0) for k in range(11)])]; print("   sum A, at 20 cm, 11 kinds:", " ".join(f"{x:.0f}" for x in sorted(a)))
    g = SC.masses(SC.par(.25, edge=.3))[1]; print(f"only sliding: scoop {g:.1f} g x friction 0.4 to 0.7 = {.4*g:.0f} to {.7*g:.0f} g, and the heap it pushes, 45 mm wide, 5 to 10 mm high, sand 1.5: about {.6*.0015*45*5*10:.0f} to {.6*.0015*45*10*20:.0f} g")
