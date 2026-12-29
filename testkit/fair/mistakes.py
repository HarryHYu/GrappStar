"""Try to break the experiment: the mistakes real hands make. Does the verdict lie, and does a check notice?
    python mistakes.py       -> mistakes.txt        (needs numpy)
Simulated only. Two worlds: 'equal' (all four anchors truly hold 40 g: every HOLDS or WRONG is a false one) and 'sum' (our calculated grams)."""
import os
import numpy as np
import analyse, design
HERE = os.path.dirname(os.path.abspath(__file__)); K = "ABCD"
WIDTH = dict(A=60, B=40, C=30, D=60)

def experiment(world, mistake, rng, guess):
    true = dict(A=40, B=40, C=40, D=40, H=5) if world == "equal" else {n[0]: design.grams(r) for n, r in design.ANCHORS.items()}
    depth = {n[0]: 5 * len(r) for n, r in design.ANCHORS.items()}
    wide = K[rng.integers(4)]                                                    # the one cut too wide
    order = []
    for evening in (1, 2):
        if mistake == "drift, no lots":                                          # all of A, then all of B ...
            seq = [k for k in K for _ in range(6)]; seq[8:8] = ["H"]; seq[17:17] = ["H"]; seq.append("H")
        else:
            seq = []
            for r in range(6): seq += [str(k) for k in rng.permutation(list(K))] + (["H"] if r % 2 else [])
        order += [(evening, i, k) for i, k in enumerate(seq)]
    rows, uses, seen = [], {k: 0 for k in "ABCDH"}, {k: [] for k in "ABCDH"}
    for n, (evening, i, k) in enumerate(order, 1):
        if mistake == "out of time after 38" and n > 38: break
        if mistake.endswith("new cards on evening 2") and evening == 2 and n == 28: uses = {x: 0 for x in uses}
        uses[k] += 1
        def pull():
            F = true[k]
            if mistake in ("drift", "drift, no lots"): F *= 1 + 0.6 * i / 26           # salt settling through the evening
            if mistake == "other salt on evening 2" and evening == 2: F *= 0.7
            if mistake.startswith("card goes soft") and k != "H": F *= 1 - (0.5 if k == "D" else 0.1) * min(1, max(0, uses[k] - 4) / 6)
            if mistake == "thread 5 degrees up, evening 2" and evening == 2: F *= 1 - 0.8 * np.tan(np.radians(5))
            if mistake == "one anchor 2 mm too wide" and k == wide: F *= 1 + 2 / WIDTH[k]
            g = float(design.pulls(F, depth[k], 1, rng)[0])
            if mistake == "scale read early, always": g = round(g * rng.uniform(0.75, 1.0))
            if mistake == "scale read early, only the others" and k != guess: g = round(g * rng.uniform(0.75, 1.0))
            return g
        g = pull()
        if mistake == "quietly repeats 'bad' pulls" and k == guess and seen[k] and g < np.median(seen[k]): g = max(g, pull())
        seen[k].append(g); rows.append((n, str(evening), k, g))
    return rows

def judge(rows, guess):
    got = analyse.by_anchor(rows)
    if any(len(got[k]) < 8 for k in K): return "OPEN", "OPEN", None
    s = [analyse.share(got[guess], got[k]) for k in K if k != guess]
    most = "HOLDS" if all(v >= 0.8 for v in s) else "WRONG" if any(v <= 0.2 for v in s) else "OPEN"
    c = analyse.share(got["C"], got["A"])
    return most, ("depth" if c >= 0.8 else "width" if c <= 0.2 else "OPEN"), c

CHECKS = dict(numbers="pull numbers", order="three times in a row", evenings="evening 2 reads", weak="grew much weaker")
MISTAKES = ["none", "drift", "drift, no lots", "other salt on evening 2", "card goes soft", "card goes soft, new cards on evening 2", "thread 5 degrees up, evening 2", "quietly repeats 'bad' pulls",
            "scale read early, always", "scale read early, only the others", "out of time after 38", "one anchor 2 mm too wide"]

def main(N=3000):
    out = ["mistake | equal world: false HOLDS of my guess | equal world: false WRONG of my guess | equal world: false depth/width | sum world: depth still found | sum world: width claimed | checks that fire (equal world)"]
    print(out[0])
    for m in MISTAKES:
        rng = np.random.default_rng(11); holds = wrong = dw = found = lie = 0; fired = {k: 0 for k in CHECKS}
        for _ in range(N):
            G = K[rng.integers(4)]
            rows = experiment("equal", m, rng, G); most, seen, _c = judge(rows, G); holds += most == "HOLDS"; wrong += most == "WRONG"; dw += seen != "OPEN"
            text = " ".join(analyse.checks(rows))
            for k, t in CHECKS.items(): fired[k] += t in text
            _m, seen, _c = judge(experiment("sum", m, rng, G), G); found += seen == "depth"; lie += seen == "width"
        line = f"{m} | {100 * holds / N:.1f} % | {100 * wrong / N:.1f} % | {100 * dw / N:.1f} % | {100 * found / N:.0f} % | {100 * lie / N:.1f} % | " + (", ".join(f"{k} {100 * v / N:.0f} %" for k, v in fired.items() if v / N >= 0.005) or "none")
        out.append(line); print(line, flush=True)
    open(os.path.join(HERE, "mistakes.txt"), "w").write("\n".join(out) + "\n")

if __name__ == "__main__": main()
