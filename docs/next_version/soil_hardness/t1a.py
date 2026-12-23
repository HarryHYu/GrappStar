"""What test T1 part A should show if this sum is right: share of tries in which ONE drill, leaned 45 degrees, goes on by itself at 20 g to 3 kg of push. Run: python t1a.py (seconds)"""
from model import *
if __name__ == "__main__":
    print("push one drill needs, share of soils where the push is enough, %: lowest and highest of the four sums (strict / kind, sticky / as before)")
    for nm in SOILS:
        v = [[push_needed(so, k) for so, _ in soils(nm, rng_q=BOOKS[nm], tie=t)] for k in (0, 1) for t in (True, False)]
        print(f"{nm:13s}" + "  ".join(f"{g} g: {min(p):.0f} to {max(p):.0f}" for g in (20, 150, 300, 500, 1000, 3000) for p in [[100 * np.mean(np.array(x) <= g * .00981) for x in v]]))
