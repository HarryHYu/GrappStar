"""How often is the reader right on made-up films? NOTHING HERE IS A MEASUREMENT.
   python3 trial.py [displays] [first number]     every display is another scale with another font: one learning film and one film of every kind. Writes trial.csv, prints the table for RESULTS.md
   The final run uses the numbers from 1000 on. The program was tuned only on numbers under 1000."""
import csv, os, shutil, sys, tempfile
from concurrent.futures import ProcessPoolExecutor
import cv2
import numpy as np
import made_films as M, read_film as R


def display(seed):
    cv2.setNumThreads(1)
    d, out = tempfile.mkdtemp(prefix="films_"), []
    try:
        rows = M.make(d, len(M.KINDS), seed)
        try:
            L, _ = R.learn(os.path.join(d, "learn.mp4"), "0.00", os.path.join(d, "scale.json"))
        except SystemExit as e:
            return [[seed, k, t, "", "not learned", str(e)] for _, _, k, t in rows]
        L = R.load_scale(os.path.join(d, "scale.json"))
        for f, slip, kind, true in rows:
            r = R.read(os.path.join(d, f), L)
            if not r["sure"]:
                what = "unsure"
            elif not true:
                what = "WRONG, NOT SAID"                               # a person would have refused this film
            else:
                what = "right" if abs(r["kg"] - float(true)) <= R.SAME + 1e-6 and r["slip"] == slip else "WRONG, NOT SAID"
            out.append([seed, kind, true, "" if r["kg"] is None else f"{r['kg']:.2f}", what, "; ".join(r["why"])])
            if what.startswith("WRONG") and os.environ.get("KEEP"):
                shutil.copy(os.path.join(d, f), os.path.join(os.environ["KEEP"], f"{seed}_{f}")), shutil.copy(os.path.join(d, "scale.json"), os.path.join(os.environ["KEEP"], f"{seed}_scale.json"))
        return out
    finally:
        shutil.rmtree(d, ignore_errors=True)


def most(k, n):
    """k of n were wrong: how often it may really be, 95 of 100 (exact, one side)"""
    lo, hi = 0.0, 1.0
    from math import comb
    for _ in range(50):
        p = (lo + hi) / 2
        lo, hi = (p, hi) if sum(comb(n, i) * p ** i * (1 - p) ** (n - i) for i in range(k + 1)) > .05 else (lo, p)
    return hi


def main():
    many, first = int(sys.argv[1]) if len(sys.argv) > 1 else 4, int(sys.argv[2]) if len(sys.argv) > 2 else 1
    out = []
    with ProcessPoolExecutor() as ex:
        for q in ex.map(display, range(first, first + many)):
            out += q
            print(q[0][0], {w: sum(x[4] == w for x in q) for w in {x[4] for x in q}}, flush=True)
    with open("trial.csv", "w", newline="") as f:
        f.write("# MADE UP FILMS, drawn by a computer. NOT A MEASUREMENT\n")
        w = csv.writer(f)
        w.writerow(["display", "kind", "true_kg", "program_kg", "result", "why"]), w.writerows(out)
    print("\n| Kind of film | Films | Right | \"Read it yourself\" | Wrong and not said |\n|---|---|---|---|---|")
    for k in M.KINDS + ["all together"]:
        q = [x for x in out if x[1] == k or k == "all together"]
        c = lambda w: sum(x[4] == w for x in q)
        print(f"| {k} | {len(q)} | {c('right')} | {c('unsure') + c('not learned')} | {c('WRONG, NOT SAID')} |")
    said = [x for x in out if x[4] in ("right", "WRONG, NOT SAID")]
    k = sum(x[4].startswith("WRONG") for x in said)
    print(f"\nA number was given {len(said)} times, {k} of these wrong. With so many films it could still be up to {100 * most(k, max(1, len(said))):.1f} % (95 of 100). Learned: {len({x[0] for x in out if x[4] != 'not learned'})} of {many} displays.")


if __name__ == "__main__":
    main()
