"""Tries the reading program with INVENTED data in a folder that is deleted afterwards: once a world as in the paper, once a world in which the paper is wrong. Keeps nothing.  python try_it.py"""
import csv, os, subprocess, sys, tempfile; from common import *; from order import table, HEAD
H = os.path.dirname(os.path.abspath(__file__)); r = np.random.default_rng(7)
def fill(p, need, flat):
    rows = table(False, 1)
    for i, q in enumerate(rows):
        N = need[q["wheels"] == "taped"]*math.exp(.3*r.standard_normal()); T = 99 if flat else tips(q["line"])*math.exp(.3*r.standard_normal()); q.update(car_g=2000, balance_cm=11, axles_cm=22, wheel_radius_cm=4.6, hole_cm=4.6, pull_g=round(2000*min(N, T)), result="free" if N <= T else "tips", moved_cm=5 if N <= T else 1, note="INVENTED")
    rows[5].update(result="bad", note="string slipped off, INVENTED")
    with open(p, "w", newline="") as f: w = csv.DictWriter(f, HEAD); w.writeheader(); w.writerows(rows)


with tempfile.TemporaryDirectory() as d:
    for nm, need, flat, want in (("as in the paper", (.80, 1.60), False, ("low line frees more than a high one: HOLDS", "Turning wheels need less pull: HOLDS")), ("the paper is wrong", (1., 1.), True, ("low line frees more than a high one: speaks AGAINST",))):
        p = d+"/invented.csv"; fill(p, need, flat); s = subprocess.run([sys.executable, "-B", H+"/read.py", p], capture_output=True, text=True); print("=====", nm); print(s.stdout, s.stderr); assert all(x in s.stdout for x in want) and all(l.startswith("INVENTED") for l in s.stdout.splitlines()) and os.path.exists(d+"/INVENTED_figure.png"), nm
        if len(sys.argv) > 1 and not flat: import shutil; shutil.copy(d+"/INVENTED_figure.png", sys.argv[1])
    print("the reading program works on invented data; nothing kept")
