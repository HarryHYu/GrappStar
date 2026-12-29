"""How deep the lowest point of a head is under the first surface of the sand, and how much of the head is under it. python depth.py runs..."""
import sys, json, numpy as np, trimesh as tm, run as R, figures as F
def depth(n, zt=None):
    q = dict(l.split(" ", 1) for l in open(f"{R.H}/runs/{n}.txt").read().split("\n")); sh = q["b0_stl"].split("/")[1][:-4]; zt = R.top(f"{R.H}/{q['in']}") if zt is None else zt; m = tm.load(f"{R.H}/stl/{sh}.stl"); v = m.sample(4000, seed=1) * 1e-3; w = m.vertices * 1e-3; a, x, f, z = F.load(n); Z = a["z0"]; o = []; u = []
    for p, r, h in zip(a["pitch0"], a["roll0"], Z): M = R.R(r, p, 0)[2]; o.append(zt - (h + (w @ M).min())); u.append(np.mean(v @ M + h < zt))
    return x, f, np.array(o) * 1e3, np.array(u) * 100
if __name__ == "__main__":
    for n in sys.argv[1:]:
        x, f, d, u = depth(n); g = [.05, .1, .2, .3, .4, .5, .6, .7, .8, .9, 1.]; i = [int(np.argmax(x >= q)) for q in g if x[-1] >= q]; print(n); print("  cm            ", [round(float(x[k]) * 100) for k in i]); print("  point deep, mm", [round(float(d[k])) for k in i], "deepest", round(float(d[x > .02].max()))); print("  under sand, % ", [round(float(u[k])) for k in i])
