"""Does the analysis give back what was put in? 200 invented experiments for each true ratio, plus the guards. About 1 minute: python3 test_analyse.py"""
import csv, os, shutil, subprocess, sys, tempfile
import numpy as np
from multiprocessing import Pool
import analyse, simulate
from draw import plan
def one(a):
    ratio, seed = a
    with tempfile.TemporaryDirectory() as d: simulate.make(ratio, seed, d); l = analyse.run(d, None)
    m = l["main"]; return m["ratio"], m["low"] <= ratio <= m["high"], m["p"] < .05, "practically the same" in l["verdict"], np.exp(l["side"]["up screw / peg"]["mean"]), l["scale_slope"]
if __name__ == "__main__":
    with Pool() as p:
        for ratio in (1.0, .80, 1.25):
            r = np.array(p.map(one, [(ratio, 1000 + i) for i in range(200)]), float); m = np.exp(np.log(r[:, 0]).mean())
            print(f"put in {ratio:.2f}: got back {m:.3f} on average; the 95 % range holds the truth in {r[:,1].mean():.0%}; 'clear difference' in {r[:,2].mean():.0%}; 'practically the same' in {r[:,3].mean():.0%}; upward {np.exp(np.log(r[:,4]).mean()):.2f} (put in 3.00); scale {r[:,5].mean():.3f} (put in 1.020)")
            assert abs(np.log(m / ratio)) < .04 and .90 <= r[:, 1].mean() <= .99
            assert r[:, 2].mean() < .10 if ratio == 1 else r[:, 2].mean() > .6
    P = plan([3, 5, 1, 6, 2, 2]); assert P == plan([3, 5, 1, 6, 2, 2]) != plan([3, 5, 1, 6, 2, 3]) and len(P) == 120 and len({p["film"] for p in P}) == 120
    for s in range(1, 7):
        for k in ("dug", "left"): h = [p for p in P if p["strip"] == s and p["state"] == k]; assert len(h) == 10 == len({p["spot"] for p in h}) == len({(p["direction"], p["shape"], p["width_mm"], p["depth_mm"]) for p in h})
    with tempfile.TemporaryDirectory() as d:
        simulate.make(out=d); go = lambda: subprocess.run([sys.executable, "analyse.py", d, os.path.join(d, "o")], capture_output=True, text=True)
        shutil.copy(d + "/INVENTED_plan.csv", d + "/plan.csv"); assert "Stop" in go().stderr                       # real beside invented
        for n in ("plan", "reader", "soil", "scale"): os.replace(f"{d}/INVENTED_{n}.csv", f"{d}/{n}.csv")
        assert "INVENTED stands inside" in go().stderr                                                              # renamed files
        r = list(csv.DictReader(open(d + "/plan.csv"))); r[3].update(left_out="yes", why_left_out="looked wrong"); s = open(d + "/plan.csv", "w", newline=""); w = csv.DictWriter(s, list(r[0])); w.writeheader(); w.writerows(r); s.close()
        for n in ("plan", "soil"): t = open(f"{d}/{n}.csv").read().replace("INVENTED", "x"); open(f"{d}/{n}.csv", "w").write(t)
        assert "not one of the four reasons" in go().stderr
    print("lot, guards against mixing and against a made up reason: fine")
