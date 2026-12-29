"""First program against second_program.py (written by a separate helper from the specification alone, other method, other random numbers).  python compare.py -> compare.txt"""
import csv, os; from sizes import *
def cell(need, flat, n, m, r, spread=.3, case=0., X=3000):
    v = []
    for _ in range(X):
        a, b = play(need, n, r, spread, flat=flat), play(need, m, r, spread, flat=flat); a["high", "turning"] = b["high", "turning"]
        if case: a = {k: (np.minimum(p*math.exp(case*r.standard_normal()), 99), t) for k, (p, t) in a.items()}
        v.append(judge(a, r))
    return {q: [100*np.mean([x[i] == w for x in v]) for w in ("holds", "WRONG", "open")] for i, q in enumerate(("height", "wheels"))}


def main():
    H = os.path.dirname(os.path.abspath(__file__)); S = {(q["plan"], q["world"], q["question"]): [float(q[c]) for c in ("holds", "wrong", "open")] for q in csv.DictReader(open(H+"/second_program.csv"))}; r = np.random.default_rng(99); W = {**{f"set{i+1}": (n, False) for i, n in enumerate(NEED.values())}, "paper_wrong": ((1., 1.), True)}
    N = {"A": (15, 10, .3), "B": (8, 10, .3), "B50": (8, 10, .5), **{f"n{k}": (k, k, .3) for k in (4, 5, 6, 8, 10, 12)}}; o = ["SIMULATED. holds / WRONG / open in %, first program | second program | largest difference", ""]; D = []
    for p, (n, m, s) in N.items():
        for w, (need, flat) in W.items():
            for q, a in cell(need, flat, n, m, r, s, X=1500 if p[0] == "n" else 3000).items(): b = S[p, w, q]; d = max(abs(x-y) for x, y in zip(a, b)); D.append(d); o.append(f"  {p:4s}{w:13s}{q:8s}"+" /".join(f"{x:6.1f}" for x in a)+"  | "+" /".join(f"{x:6.1f}" for x in b)+f"  | {d:4.1f}"+("  <-- over 5" if d > 5 else ""))
    for p in "AB": a = cell((1., 1.), True, *N[p][:2], r, case=.15)["wheels"]; b = S[p, "case_effect", "wheels"]; d = max(abs(x-y) for x, y in zip(a, b)); D.append(d); o.append(f"  {p:4s}{'case effect':13s}{'wheels':8s}"+" /".join(f"{x:6.1f}" for x in a)+"  | "+" /".join(f"{x:6.1f}" for x in b)+f"  | {d:4.1f}")
    o.append(f"\n{len(D)} cells, largest difference {max(D):.1f} points, over 5 points: {sum(d > 5 for d in D)}"); o = "\n".join(o); print(o); open(H+"/compare.txt", "w").write(o+"\n")


if __name__ == "__main__": main()
