"""Where a piece has a ceiling that is printed into the air: no plastic and no support below. There the first lines sag, and inside a deep hole nobody sees it.
   python ceilings.py            writes ceilings.json. Grid of 0.2 mm as in measure.py. A slope up to 45 degrees counts as carried. span: the width of the free place (twice the farthest way to an edge)"""
import json, os, sys; H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, os.path.join(H, "../attack")]
import numpy as np, measure as M; from scipy import ndimage as nd; from attack import R, ROOT
MAIN, SOFT = "kedge/pack_v37/3_dart_test_build_PLA.3mf", "base/print_sets/ready/3_dart_soft_parts_TPU.3mf"; G = os.path.join(R.workdir(), "supports", MAIN.replace("/", "_"))
def rows(v, t, L):
    lo, hi = v.min(0), v.max(0); far = np.array([[lo[0] - 1, lo[1] - 1, lo[0] - 1, lo[1] - .9, lo[2] + .2, .2, 2]]); S, U, o = M.grid(v, t, far if L is None else L); U = U if L is not None else U & False
    base = int(round((lo[2] - o[2]) / M.Q)); out = np.zeros(S.shape, np.float32); eight = np.ones((3, 3), bool)
    for k in range(base + 2, S.shape[0]):
        new = S[k] & ~nd.binary_dilation(S[k - 1], eight) & ~nd.binary_dilation(U[max(0, k - 3):k].any(0), eight, iterations=3)          # the slicer leaves 0.2 to 0.4 of air over a support
        if new.any(): d = nd.distance_transform_edt(~(S[k - 1] | nd.binary_dilation(U[max(0, k - 3):k].any(0), eight))); out[k] = np.where(new, d, 0)
    lab, n = nd.label(nd.binary_dilation(out > 0, iterations=1)); r = []
    for i, s in enumerate(nd.find_objects(lab), 1):
        m = (lab[s] == i) & (out[s] > 0); a = float(m.sum()) * M.Q ** 2; span = 2 * M.Q * float((out[s] * m).max())
        if span < 1.6 or a < 2: continue
        c = np.argwhere(m) + [q.start for q in s]; mid = c.mean(0).astype(int); below = S[base:mid[0], :, :][:, c[:, 1], c[:, 2]].any(0).mean(); mm = lambda p: [round(float(q), 1) for q in (p[::-1] * M.Q + o - lo)]
        side = [bool(S[mid[0] - 3, mid[1], :mid[2]].any() and S[mid[0] - 3, mid[1], mid[2]:].any()), bool(S[mid[0] - 3, :mid[1], mid[2]].any() and S[mid[0] - 3, mid[1]:, mid[2]].any())]
        r.append(dict(span=round(span, 1), mm2=round(a, 1), lo=mm(c.min(0)), hi=mm(c.max(0) + 1), inside=all(side), over_plastic=round(float(below), 2)))
    return sorted(r, key=lambda q: -q["span"])
def job(a): n, v, t, L = a; return n, rows(v, t, L)
if __name__ == "__main__":
    from multiprocessing import Pool
    L = M.lines(G + "/plate_1.gcode", {int(k): v for k, v in json.load(open(G + "/names.json")).items()}); J = [(n, v, t, L[n] if n in L and (L[n][:, 6] > 1).any() else None) for n, v, t in R.read(os.path.join(ROOT, MAIN))] + [("soft " + n, v, t, None) for n, v, t in R.read(os.path.join(ROOT, SOFT))]
    with Pool(3) as p: O = dict(p.map(job, J, 1))
    json.dump(O, open(H + "/ceilings.json", "w"), indent=1)
    for n, r in O.items(): print(n, "none wider than 1.6 mm" if not r else ""); [print("   ", q) for q in r[:7]]
