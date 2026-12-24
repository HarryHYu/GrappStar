"""After the garden mornings: fills the gaps of garden_pulls.tex from the table that the phone page saved.
    python3 fill.py my_pulls.csv         folder "real" and garden_pulls_filled.pdf
    python3 fill.py PRETEND_table.csv    invented numbers: folder "pretend", PRETEND_do_not_keep.pdf, every number marked. Git ignores both
It works nothing out by itself. All sums, the figure and the answer come from docs/next_version/anchor_tests/first_numbers/from_phone.py, unchanged.
Then it is still not a paper: the red parts are yours, and every sentence has to be written new.  Needs numpy, scipy, matplotlib, Pillow, LaTeX."""
import csv, json, math, os, shutil, statistics as st, subprocess, sys
H = os.path.dirname(os.path.abspath(__file__)); FIRST = os.environ.get("FIRST_NUMBERS") or os.path.join(H, *[".."] * 3, "next_version", "anchor_tests", "first_numbers")
THREE = ("thick stick", "long screw", "middle stick"); GUESS = {"thick stick": "6.1 (1.5 to 11)", "long screw": "6.1 (1.1 to 11)", "middle stick": "5.0 (1.2 to 9.4)"}
def numbers(table):
    """(dictionary of LaTeX names, folder with the figure, pretend?)"""
    sys.path.insert(0, FIRST); import from_phone as F
    r = F.run(table); fake = r["fake"]; pre = "PRETEND_" if fake else ""; J = json.load(open(os.path.join(r["out"], pre + "result.json"), encoding="utf-8"))
    text = open(table, encoding="utf-8-sig").read(); good, P, _ = F.clean(F.split_paste(text)["level"]); good = [p for p in good if p["piece"] in THREE]; P = [p for p in P if p["piece"] in THREE]
    m = (lambda x: "\\pretend{%s}" % x) if fake else (lambda x: str(x)); o = {}
    full = sum(all(any(p["round"] == k and p["piece"] == n for p in good) for n in THREE) for k in {p["round"] for p in P})
    o.update(nUse=m(len(good)), nFull=m(full), nLim=m(sum(p["end"] == "limit" for p in good)), nOut=m(sum(not p["kg"] for p in P)), soil=m(" and ".join(sorted({p["soil"] for p in good}))))
    for q, k in zip(J["questions"], ("Thick", "Mid")):
        has = "ratio" in q; o["r" + k] = m(f"{q['ratio']:.2f}" if has else "no number"); o["c" + k] = m(f"{q['low']:.2f} to {q['high']:.2f}" if has else "no range"); o["n" + k] = m(q["rounds"]); o["s" + k] = m(F.SAYS[q["says"]])
    v = []
    for d in (1, 2): x = [math.log(p["kg"]) for p in good if p["piece"] == "thick stick" and F.day(p) == d and p["end"] == "out"]; v += [(st.variance(x), len(x) - 1)] if len(x) > 1 else []
    o["rScat"] = m(f"{100 * math.sqrt(sum(a * n for a, n in v) / sum(n for _, n in v)):.0f}\\,\\%" if v else "too few pulls"); o["kind"] = J["garden"]
    one = lambda n, d: (lambda k: m(f"{k:.1f}") if k else "none")(F.middle(good, n, d)); o["tabmiddle"] = " ".join(f"{n.capitalize()} & {GUESS[n]} & {one(n, 1)} & {one(n, 2)} \\\\" for n in THREE)
    def cell(k, n):
        p = [q for q in P if q["round"] == k and q["piece"] == n]
        return "" if not p else " ".join(f"{q['kg']:.2f}" + (" L" if q["end"] == "limit" else "") if q["kg"] else "x" for q in p)
    o["tabrounds"] = " ".join(f"{k} & " + " & ".join(cell(k, n) for n in THREE) + " \\\\" for k in sorted({p["round"] for p in P})); return o, os.path.join(r["out"], pre + "figure.png"), fake
def main(table):
    o, fig, fake = numbers(table); d = "pretend" if fake else "real"; os.makedirs(os.path.join(H, d), exist_ok=True); shutil.copy(fig, os.path.join(H, d, "figure.png"))
    open(os.path.join(H, d, "numbers.tex"), "w", encoding="utf-8").write("% made by fill.py" + (" from INVENTED numbers" if fake else "") + "\n" + "\n".join("\\renewcommand{\\%s}{%s}" % (k, v) for k, v in o.items()) + "\n")
    subprocess.run([os.path.join(H, "make_paper.sh"), d], check=True); print("answer of this garden:", o["kind"], "(INVENTED)" if fake else "")
if __name__ == "__main__":
    if len(sys.argv) != 2: sys.exit(__doc__)
    main(sys.argv[1])
