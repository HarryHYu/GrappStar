"""Writes ANSWERS.md from rows.py.   python3 make.py      Stops when a paper no longer says a quoted sentence, a file is gone or a prediction line does not exist."""
import csv, os, sys
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.abspath(H + "/../../.."); sys.path[:0] = [H, os.path.join(H, "../fix_it")]
import rows
SOIL = ("dry_sand", "damp_sand", "dug_bed", "settled_soil", "firm_lawn")
def faults(L=None):
    import build
    P = {r["id"]: r for r in csv.DictReader(open(R + "/docs/report/predictions/predictions.csv", encoding="utf-8"))}; old = {r["replaces"] for r in P.values()}; bad = []
    for r in L or rows.ROWS:
        for q in r["src"]:
            Q = q[1] if q[0] == "ANY" else [q]
            for p, _ in Q: build.F[p] = p
            if not any(os.path.exists(f"{R}/{p}") and build.find(p, w) for p, w in Q): bad.append(f"{r['id']}: {Q[0][0]} does not say: {Q[0][1]}")
        bad += [f"{r['id']}: no file {f}" for f in r["files"] if not os.path.exists(f"{R}/{f}")]
        for i in r["fills"]:
            for x in ([i.replace("{g}", g) for g in SOIL] if "{g}" in i else [i]):
                if x not in P: bad.append(f"{r['id']}: no prediction {x}")
                elif x in old: bad.append(f"{r['id']}: prediction {x} was replaced by a newer line")
        if len(r["say"]) != 3 or not r["not_"]: bad.append(r["id"] + ": three ways to say it, and what it does not mean")
    return bad
def text():
    f = lambda s: (s or "").replace("|", "/").replace("\n", " "); o = ["# The student sends one sentence: what now?", "",
        "**For the assistant that reads it, not for the student.** Made by `make.py` from `rows.py`. Quick way: `python3 docs/build/answers/answers.py \"drill did not go in\"` shows the three lines that fit best.", "",
        "1. **Danger first.** Battery, smoke, blood: only that answer, nothing else.", "2. **One question back at most,** the one in the line. Then the next step, in the same message.", "3. **Write the number down as it was said.** Into the file `measured.csv` in `docs/report/predictions/`: `id,value,tries,note`. Garden pulls, sand and the test kit have their own files (`docs/report/predictions/README.md`). Never change a guess.",
        "4. **\"Not decided\" is not \"no\".** A bad result is a result. Say what was measured and what is only calculated.", "5. **No blame.** We expected many of the \"bad\" answers. Say so.", "",
        "`{g}` = the ground: dry_sand, damp_sand, dug_bed, settled_soil or firm_lawn. On 24 December 2026 none of these tests had been done."]
    g = None
    for r in rows.ROWS:
        if r["group"] != g: g = r["group"]; o += ["", f"## {g}", "", "| May say | Means | Ask back | Next, and what to send | Fills | Do NOT conclude |", "|---|---|---|---|---|---|"]
        o.append("| " + " | ".join([f"**{r['id']}**<br>" + "<br>".join(f"\"{f(s)}\"" for s in r["say"]), f(r["means"]), f(r["ask"]) or "nothing", f(r["nxt"]) + "<br>" + ", ".join(f"[{os.path.basename(x)}]({os.path.relpath(R + '/' + x, H)})" for x in r["files"]), "<br>".join(f"`{i}`" for i in r["fills"]) or "no line", f(r["not_"])]) + " |")
    return "\n".join(o) + "\n"
if __name__ == "__main__":
    b = faults()
    if b: raise SystemExit("\n".join(b))
    open(H + "/ANSWERS.md", "w", encoding="utf-8").write(text()); print(f"{len(rows.ROWS)} results, {sum(len(r['src']) for r in rows.ROWS)} quotes, {len({i for r in rows.ROWS for i in r['fills']})} prediction lines")
