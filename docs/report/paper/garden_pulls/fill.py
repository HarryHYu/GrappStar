"""After the garden mornings: fills the gaps of garden_pulls.tex from the table that the phone page saved.
    python3 fill.py my_pulls.csv         folder "real" and garden_pulls_filled.pdf
    python3 fill.py PRETEND_table.csv    invented numbers: folder "pretend", PRETEND_do_not_keep.pdf, every number marked. Git ignores both
Reading and cleaning of the table and the figure come from docs/next_version/anchor_tests/first_numbers/from_phone.py. The ranges (97 %) and the two steps come from two_steps.py here.
Rounds 41 and higher are step 2. If step 1 decided, or came less than half way, they are not used, and the program says so.
Then it is still not a paper: the red parts are yours, and every sentence has to be written new.  Needs numpy, scipy, matplotlib, Pillow, LaTeX."""
import json, math, os, shutil, statistics as st, subprocess, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); import two_steps as TS; FIRST = os.environ.get("FIRST_NUMBERS") or os.path.join(H, *[".."] * 3, "next_version", "anchor_tests", "first_numbers")
STEP2 = 40; THREE = ("thick stick", "long screw", "middle stick"); GUESS = {"thick stick": "6.1 (1.5 to 11)", "long screw": "6.1 (1.1 to 11)", "middle stick": "5.0 (1.2 to 9.4)"}
def both(F, good):
    """the two comparisons with the 97 % range, once more without odd numbers: if the answer hangs on one of them it is not decided"""
    odd = {(p["round"], p["piece"]) for p in F.odd(good)}; out = []
    def one(b, G):
        v = [({p["piece"]: p for p in G if p["round"] == k}) for k in sorted({p["round"] for p in G})]; v = [r for r in v if "long screw" in r and b in r]; use = [(r["long screw"]["kg"], r[b]["kg"]) for r in v if "limit" not in (r["long screw"]["end"], r[b]["end"])]
        d = dict(a="long screw", b=b, rounds=len(use), lost=len(v) - len(use), says="few")
        if len(use) >= 5: d["ratio"], d["low"], d["high"] = TS.ratio_range(use); d["says"] = "more" if d["low"] > 1 else "less" if d["high"] < 1 else "open"
        return d
    for b in ("thick stick", "middle stick"):
        q = one(b, good); w = one(b, [p for p in good if (p["round"], p["piece"]) not in odd])["says"]; q["says"] = "shaky" if odd and q["says"] not in ("few", w) else q["says"]; out.append(q)
    t, m = (q["says"] for q in out); return out, "between" if (t, m) == ("less", "more") else "yes" if m == "more" else "no" if t == "less" else "muddle"
def steps(F, good):
    """(comparisons, answer, step, pulls that were used)"""
    first = [p for p in good if p["round"] <= STEP2]; Q, kind = both(F, first)
    if kind == "muddle":
        t, m = ((q["ratio"], q["low"], q["high"]) if "ratio" in q else None for q in Q); on = TS.goes_on(t, m)
        print("Not decided after step 1. " + "; ".join(([f"Middle stick: {m[0]:.2f} x {m[1]:.2f} = {m[0] * m[1]:.2f} (1 or more = half way)"] if m else []) + ([f"thick stick: {t[0]:.2f} x {t[2]:.2f} = {t[0] * t[2]:.2f} (1 or less = half way)"] if t else [])) + (". At least half way: pull rounds 41 to 48." if on else ". Under half way: stop. No clear difference in this ground."))
        if not on: kind = "stop"
    if kind != "muddle" or len(first) == len(good):
        if len(first) < len(good): print("Step 1 had ended the test. The rounds from 41 on are not used.")
        return Q, kind, 1, first
    Q, kind = both(F, good); return Q, kind, 2, good
def numbers(table):
    """(dictionary of LaTeX names, folder with the figure, pretend?)"""
    sys.path.insert(0, FIRST)
    if "from_phone" not in sys.modules: sys.modules.pop("analyse", None)                       # the big plan has a program with the same name
    import from_phone as F
    r = F.run(table)
    if r["kind"] == "early":                                                  # the rule of the sheet: no answer before 12 whole rounds, here too
        raise SystemExit("No answer yet, so the paper keeps its gaps. " + r["text"].split("\n\nWHAT WAS")[0].strip())
    fake = r["fake"]; pre = "PRETEND_" if fake else ""
    text = open(table, encoding="utf-8-sig").read(); good, P, _ = F.clean(F.split_paste(text)["level"]); good = [p for p in good if p["piece"] in THREE]; P = [p for p in P if p["piece"] in THREE]; Q, kind, step, good = steps(F, good); P = [p for p in P if step == 2 or p["round"] <= STEP2]; fig = os.path.join(r["out"], pre + "figure_two_steps.png"); F.figure(good, P, Q, fig); fake and F.stamp(fig)
    m = (lambda x: "\\pretend{%s}" % x) if fake else (lambda x: str(x)); o = {}
    full = sum(all(any(p["round"] == k and p["piece"] == n for p in good) for n in THREE) for k in {p["round"] for p in P})
    o.update(nUse=m(len(good)), nFull=m(full), nLim=m(sum(p["end"] == "limit" for p in good)), nOut=m(sum(not p["kg"] for p in P)), soil=m(" and ".join(sorted({p["soil"] for p in good}))))
    for q, k in zip(Q, ("Thick", "Mid")):
        has = "ratio" in q; o["r" + k] = m(f"{q['ratio']:.2f}" if has else "no number"); o["c" + k] = m(f"{q['low']:.2f} to {q['high']:.2f}" if has else "no range"); o["n" + k] = m(q["rounds"]); o["s" + k] = m(F.SAYS[q["says"]])
    when = lambda p: 3 if p["round"] > STEP2 else F.day(p); v = []
    for d in (1, 2, 3): x = [math.log(p["kg"]) for p in good if p["piece"] == "thick stick" and when(p) == d and p["end"] == "out"]; v += [(st.variance(x), len(x) - 1)] if len(x) > 1 else []
    o["rScat"] = m(f"{100 * math.sqrt(sum(a * n for a, n in v) / sum(n for _, n in v)):.0f}\\,\\%" if v else "too few pulls"); o["kind"] = kind; o["step"] = m(step)
    one = lambda n, d: (lambda k: m(f"{st.median(k):.1f}") if k else "none")([p["kg"] for p in good if p["piece"] == n and when(p) == d]); o["tabmiddle"] = " ".join(f"{n.capitalize()} & {GUESS[n]} & {one(n, 1)} & {one(n, 2)} & {one(n, 3)} \\\\" for n in THREE)
    def cell(k, n):
        p = [q for q in P if q["round"] == k and q["piece"] == n]
        return "" if not p else " ".join(f"{q['kg']:.2f}" + (" L" if q["end"] == "limit" else "") if q["kg"] else "x" for q in p)
    o["tabrounds"] = " ".join(f"{k} & " + " & ".join(cell(k, n) for n in THREE) + " \\\\" for k in sorted({p["round"] for p in P})); return o, fig, fake
def main(table):
    o, fig, fake = numbers(table); d = "pretend" if fake else "real"; os.makedirs(os.path.join(H, d), exist_ok=True); shutil.copy(fig, os.path.join(H, d, "figure.png"))
    open(os.path.join(H, d, "numbers.tex"), "w", encoding="utf-8").write("% made by fill.py" + (" from INVENTED numbers" if fake else "") + "\n" + "\n".join("\\renewcommand{\\%s}{%s}" % (k, v) for k, v in o.items()) + "\n")
    subprocess.run([os.path.join(H, "make_paper.sh"), d], check=True); print("answer of this garden:", o["kind"], "(INVENTED)" if fake else "")
if __name__ == "__main__":
    if len(sys.argv) != 2: sys.exit(__doc__)
    main(sys.argv[1])
