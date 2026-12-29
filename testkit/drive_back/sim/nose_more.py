"""15 and 20 cm noses, and the low line with a nose.   python nose_more.py"""
import json, numpy as np, nose as N
from multiprocessing import Pool
def one(job):
    h, n, seed = job; N.H = h
    return dict(N.run((n, False, "as before", seed)), h=h)
if __name__ == "__main__":
    jobs = [(.40, n, s) for n in (.15, .20) for s in range(1, 41)] + [(.05, n, s) for n in (0.0, .10, .30) for s in range(1, 41)]
    with Pool(4) as p: R = p.map(one, jobs, chunksize=4)
    json.dump(R, open("nose2.json", "w"))
    for h, n in ((.40, .15), (.40, .20), (.05, 0.0), (.05, .10), (.05, .30)):
        g = [o for o in R if (o["h"], o["nose"]) == (h, n)]
        print("line %2d nose %2d first free %2d tips %2d | share %.2f highest %.2f | over %2d dragged out %2d other %2d" % (h * 100, n * 100, sum(o["end"] == "free" for o in g), sum(o["end"] == "tips" for o in g),
              np.median([o["share"] for o in g]), np.median([o["share_all"] for o in g]), sum(o["after"] == "over" for o in g), sum(o["after"] == "dragged out" for o in g), sum(o["after"] not in ("over", "dragged out") for o in g)), flush=True)
