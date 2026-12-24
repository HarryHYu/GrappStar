"""Does the analysis give back what was put in? 200 invented experiments for each true ratio, plus the guards. About 1 minute: python3 test_analyse.py   (or pytest, from anywhere)"""
import csv, json, os, shutil, subprocess, sys, tempfile
import numpy as np
from multiprocessing import Pool
HERE = os.path.dirname(os.path.abspath(__file__))
if "pytest" in sys.modules:       # other folders have an analyse.py and a draw.py too, and pytest would mix them up: run this file by itself
    if HERE in sys.path: sys.path.remove(HERE)
    def test_the_analysis_gives_back_what_was_put_in():
        r = subprocess.run([sys.executable, os.path.join(HERE, "test_analyse.py")], cwd=HERE, capture_output=True, text=True); assert r.returncode == 0, r.stdout + r.stderr
else:
    import analyse, simulate
    from draw import plan
    CO = json.load(open(os.path.join(analyse.HERE, "predictions.json")))["core_over_out"]
def one(a):
    ratio, seed = a
    with tempfile.TemporaryDirectory() as d: simulate.make(ratio, seed, d); l = analyse.run(d, None); v, k, _ = analyse.spread(d)
    f, t = l["full"], l["thin"]; return f["ratio"], f["low"] <= ratio <= f["high"], f["p"] < .05, t["p"] < .05, "fits ``the outside" in l["verdict"], "fits ``only" in l["verdict"], np.exp(l["side"]["up screw / peg"]["mean"]), l["scale_slope"], v, t["ratio"] * l["pegs"]["ratio"] / f["ratio"]
if __name__ == "__main__":
    with Pool() as p:
        for ratio in (1.0, CO, 1.25):
            r = np.array(p.map(one, [(ratio, 1000 + i) for i in range(200)]), float); m = np.exp(np.log(r[:, 0]).mean())
            print(f"put in {ratio:.2f}: got back {m:.3f}; the 95 % range holds the truth in {r[:,1].mean():.0%}; differs from full peg {r[:,2].mean():.0%}, from thin peg {r[:,3].mean():.0%}; says 'outside width' {r[:,4].mean():.0%}, 'only the core' {r[:,5].mean():.0%}; upward {np.exp(np.log(r[:,6]).mean()):.2f} (put in 3.00); scale {r[:,7].mean():.3f} (1.020); spread {r[:,8].mean():.2f}")
            assert abs(np.log(m / ratio)) < .04 and .90 <= r[:, 1].mean() <= .99 and abs(np.log(r[:, 9])).max() < .15     # the three ratios fit together (apart from pairs left out)
            assert r[:, 2].mean() < .10 if ratio == 1 else r[:, 2].mean() > .5
            assert ratio != 1 or r[:, 5].mean() < .06; assert ratio != CO or r[:, 4].mean() < .06                       # the wrong name is rare
    P = plan([3, 5, 1, 6, 2, 2]); assert P == plan([3, 5, 1, 6, 2, 2]) != plan([3, 5, 1, 6, 2, 3]) and len(P) == 168 and len({p["film"] for p in P}) == 168 and sum(p["strip"] <= 10 for p in P) == 120
    for s in range(1, 15):
        for k, n in (("dug", 5), ("left", 7)): h = [p for p in P if p["strip"] == s and p["state"] == k]; assert len(h) == n == len({p["spot"] for p in h}) == len({(p["direction"], p["shape"], p["width_mm"]) for p in h})
    with tempfile.TemporaryDirectory() as d:
        simulate.make(out=d); go = lambda: subprocess.run([sys.executable, "analyse.py", d, os.path.join(d, "o")], capture_output=True, text=True, cwd=analyse.HERE)
        shutil.copy(d + "/INVENTED_plan.csv", d + "/plan.csv"); assert "Stop" in go().stderr                       # real beside invented
        for n in ("plan", "reader", "soil", "scale"): os.replace(f"{d}/INVENTED_{n}.csv", f"{d}/{n}.csv")
        assert "INVENTED stands inside" in go().stderr                                                              # renamed files
        r = list(csv.DictReader(open(d + "/plan.csv"))); r[3].update(left_out="yes", why_left_out="looked wrong"); s = open(d + "/plan.csv", "w", newline=""); w = csv.DictWriter(s, list(r[0])); w.writeheader(); w.writerows(r); s.close()
        for n in ("plan", "soil"): t = open(f"{d}/{n}.csv").read().replace("INVENTED", "x"); open(f"{d}/{n}.csv", "w").write(t)
        assert "not one of the four reasons" in go().stderr
    print("lot, guards against mixing and against a made up reason: fine")
