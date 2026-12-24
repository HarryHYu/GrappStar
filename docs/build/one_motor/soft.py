"""Softer ground than in flip.py: loose sand is only imitated by a soft floor.  python soft.py -> soft.txt   CALCULATED"""
import flip
from multiprocessing import Pool
T = [(f"soft floor {s}, grip {m}, belly cover on, {'no drills' if not a else 'drills on'}", dict(mu=m, soft=s, belly=True, roll=q, arms=a)) for s in (.03, .06, .1) for m in (.4, .7) for a in (True,) for q in (0, 10)]
if __name__ == "__main__":
    with Pool(4) as p: R = p.map(flip.job, T, chunksize=1)
    t = "\n".join(f"{n}, rolled {k['roll']}: {'upright' if r['ok'] else 'NOT upright'}, {r['need']} N m, {r['t']} s, leg at {r['leg']}" for n, k, r in R)+"\n"; print(t); open("soft.txt", "w").write(t)
