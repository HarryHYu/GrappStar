"""Six small rovers' outlines, lines at 55, 30, 18, 8 cm; and the same nose pulled from behind.   python real.py"""
import json, numpy as np
from multiprocessing import Pool
from gen import run, rule_over
# name: axle distance b, nose ahead of front axle, nose height above ground, wheel diameter (cm)
ROVERS = {"Husky A200": (51.2, 23.9, 13, 33), "TRX-4 toy car": (32.4, 13.1, 8, 11.5), "Sojourner": (55, 6.5, 17, 13), "JPL Open Source Rover": (45, 8, 12, 15),
          "Farm robot Amiga": (122, 25, 61, 40), "Student rover, arm folded": (80, 5, 30, 25), "Student rover, arm down in front": (80, 45, 1, 25)}
HEIGHTS = (55, 30, 18, 8)

if __name__ == "__main__":
    jobs = []
    for name, (b, n, c, w) in ROVERS.items():
        for h in HEIGHTS:
            for s in range(1, 6):
                jobs.append(dict(name=name, cm=h, h=h / b, n=n / b, c=c / b, rw=w / 2 / b, a=.5, dep=1.0, seed=s))
    back = [dict(name="back", h=40 / 22, n=n / 22, c=5.3 / 22, rw=4.6 / 22, a=.5, dep=1.0, seed=s, back=bk, hh=h) for n in (0, 30) for bk in (False, True) for s in range(1, 41) for h in (40,)]
    for q in back: q["c"] = 5.3 / 22
    with Pool(4) as p: R = p.map(run, jobs + back, chunksize=2)
    json.dump(R, open("real.json", "w"))
    for name in ROVERS:
        out = []
        for h in HEIGHTS:
            g = [o for o in R if o["name"] == name and o["cm"] == h]
            out.append("%d: over %d/5 share %.2f rule %s" % (h, sum(o["over"] for o in g), np.median([o["share"] for o in g]), "over" if rule_over(g[0]) else "safe"))
        print(name, " | ".join(out))
    for n in (0, 30):
        for bk in (False, True):
            g = [o for o in R if o["name"] == "back" and o["back"] == bk and abs(o["n"] - n / 22) < 1e-6]
            print("nose", n, "from behind" if bk else "from front", "over", sum(o["over"] for o in g), "of", len(g), "share %.2f" % np.median([o["share"] for o in g]))
