"""Which slip on a short probe is still safe?   python3 -m smart_rover.sim.probe_sums [--json F]

Uses the project's own two sums: point_of_no_return/src/dig.py and own_wheels/src/out.py (calculated there, never tested).
A probe of L metres of rim with slip s: how much deeper than its own track does the wheel get, and can the rover still go straight back?
Sum 1 softens the sand by slip, sum 2 throws out sand for the way that was slipped."""
import argparse
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.normpath(os.path.join(HERE, "..", "..", "..", "docs", "next_version", "who_gets_stuck"))


def load():
    sys.dont_write_bytecode = True
    for p in ("point_of_no_return", "own_wheels"):
        p = os.path.join(BASE, p, "src")
        if not os.path.isdir(p):
            raise SystemExit("The folder docs/next_version/who_gets_stuck is missing. Type: cd ~/GrappStar && git sparse-checkout add docs/next_version")
        if p not in sys.path:
            sys.path.insert(0, p)
    import dig
    import out
    return dig, out


def limit(kind, kg, probe_m, need_sum, k=1, push=.26, wheels=4):
    """highest slip (0 to 1) after which straight back still works, all wheels on the same ground"""
    dig, out = load()
    dig.surf(kind)
    out.z0.cache_clear()
    W = kg * 9.81 / wheels
    z0 = out.z0(W, k)
    best = None
    for i in range(0, 100):
        s = i / 100
        N = s * probe_m / (2 * math.pi * out.R)
        tiny = 2 * math.pi * out.R * N * out.B * dig.LAYER[kind][k] < 1e-9          # too little sand for the search in dig2
        z = z0 if s == 0 or need_sum and tiny else dig.sink(W, out.R, out.B, s, dig.STIFF[k]) if need_sum == 0 else dig.dig2(W, out.R, out.B, N, dig.LAYER[kind][k], z0)
        if out.rover(kg, wheels, z, wheels, k=k)[need_sum] <= push:
            best = s
        else:
            break
    return best


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--json")
    a = p.parse_args()
    T = []
    for kind in ("smooth", "ribbed"):
        for kg in (2, 3.5):
            for L in (.10, .15, .20):
                T.append({"wheel": kind, "kg": kg, "probe cm": round(100 * L), "sum 1": limit(kind, kg, L, 0), "sum 2": limit(kind, kg, L, 1),
                          "sum 2 weak": limit(kind, kg, L, 1, k=2, push=.20), "sum 2 strong": limit(kind, kg, L, 1, k=0, push=.35)})
                print(*T[-1].values(), sep="\t")
    if a.json:
        json.dump(T, open(a.json, "w"), indent=1)


if __name__ == "__main__":
    main()
