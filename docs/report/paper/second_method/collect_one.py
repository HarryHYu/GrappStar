import json, glob, re, numpy as np
from runs_one import G
R, A = {}, {}
for g in G:
    for L in (30, 40, 50, 60):
        v = []
        for k in range(3):
            try: q = json.loads(open(f"one/{g.replace(' ', '_')}_{k}_{L}.json").read().strip().splitlines()[-1])
            except Exception: v.append(None); continue
            p = np.array(q["per_mm"][1:]); v.append(round(float(max(p[i:i + 3].mean() for i in range(len(p) - 2))), 3)); A[f"{g}|{k}|{L}"] = dict(c=q["c"], phi=q["phi"], gam=q["gam"], per_mm=q["per_mm"], turn_mm=q["turn_mm"])
        R[f"{g}|{L}"] = v
json.dump(R, open("one_b.json", "w"), indent=0); open("runs_one.json", "w").write("{\n" + ",\n".join(json.dumps(k) + ": " + json.dumps(v) for k, v in A.items()) + "\n}\n")
if __name__ == "__main__": [print(k, v) for k, v in R.items()]
