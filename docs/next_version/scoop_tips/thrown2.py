"""Beside thrown.py: a plough like the published one, more coins, and how little two blades hold.   python thrown2.py > thrown2.txt   Tumbling landing, stirred sand and hard skin (strictest)"""
import thrown; from thrown import *
S.update({"plough like the published one": dict(L=150., W=100., ang=22., Ls=270., vee=K(20), nose_g=135.), "240 g of coins on the blade": dict(extra=((240., (75., 0, 6.)),)), "flat V + 100 g at the nose": dict(vee=K(20), nose_g=110.)})
if __name__ == "__main__":
    with Pool(4) as p:
        for nm in ("plough like the published one", "240 g of coins on the blade", "flat V + 100 g at the nose", "two blades, no wrong side"):
            print(f"{nm}: {make(nm)['M']*1e3:.0f} g", flush=True)
            for kind in ("stirred", "skin x1.0"):
                r = np.array(p.map(thrown.job, [(nm, k, kind, "tumbling") for k in range(N)], chunksize=5)); print(f"   {kind:10s} holds {100*np.mean(r[:,0] >= .5):.0f}, nose under {100*np.mean(r[:,2] > .045):.0f} of 100; hold, middle of all throws {np.median(r[:,0]):.2f} (10 to 90 of 100: {np.percentile(r[:,0],10):.2f} to {np.percentile(r[:,0],90):.2f}) of today's scoop set down straight; holds, when it landed on its back (over 120 degrees): {100*np.mean(r[r[:,1]>=120,0]>=.5) if (r[:,1]>=120).any() else np.nan:.0f}, else {100*np.mean(r[r[:,1]<120,0]>=.5):.0f}", flush=True)
