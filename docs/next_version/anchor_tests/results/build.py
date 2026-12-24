"""Puts core.js, app.js, the pieces and the predictions into one file: python3 build.py -> ENTER_PULLS.html (and pieces.json for the test).
Pieces, their stop numbers and all predictions come from ../analyse.py and its files. A new scoop there? Only run this again."""
import json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(H)); import analyse as A
R = lambda f: open(os.path.join(H, f), encoding="utf-8").read()
def sand():
    """the plan of the two sand mornings, read out of its paper ../../which_ground/SAND_DAY.md, so that it stands in one place only"""
    s = R("../../which_ground/SAND_DAY.md"); find = lambda p: re.search(p, s).groups()
    kinds, n, each, all_ = find(r"\| \*\*Morning 1\*\* \| only the cart: ([a-z, ]+) \| (\d+) rounds of (\d+) = (\d+) \|"); a, b, scoop = find(r"\| morning 2 \(rounds (\d+) to (\d+)\): scoop \|[ |/-]*\| ([^|]+?) \|"); kinds = kinds.split(", "); assert len(kinds) == int(each) and int(n) * int(each) == int(all_) and int(a) == int(n) + 1
    return dict(one=kinds, rounds=int(n), two=[int(a), int(b)], guess=dict({k: find(rf"\| {k}, highest[^|]*\|[ |/-]*\| ([^|]+?) \|")[0].split(" / ")[0] for k in kinds}, scoop=scoop))
def settings(): return dict(sand=sand(), all=A.ALL, late=[n for n in A.ALL if A.MAIN[n] == "late"], scoops={n: json.load(open(os.path.join(H, "..", f)))["stop_at_kg"] for n, f in A.SCOOPS.items()})
def page():
    P = A.prediction(); cut = lambda q: {k: q[k] for k in ("best", "low", "high")}; P = {k: {a: {s: cut(v) for s, v in b.items()} for a, b in P[k].items()} for k in ("pieces", "ratios")}; J = lambda x: json.dumps(x, separators=(",", ":"))
    return R("page.html").replace("<!--COPY NOTE-->", R("../../../../scripts/copy_note.html").strip()).replace("/*KEEP*/", R("../../../../testkit/tools/keep_twice.js").strip()).replace("/*CORE*/", "const PAGE_SET = " + J(settings()) + ";\n" + R("core.js")).replace("/*PREDICTION*/", J(P)).replace("/*APP*/", R("app.js"))
if __name__ == "__main__":
    json.dump(settings(), open(os.path.join(H, "pieces.json"), "w"), indent=1); t = page(); open(os.path.join(H, "ENTER_PULLS.html"), "w", encoding="utf-8").write(t); print("ENTER_PULLS.html", round(len(t) / 1024), "kB,", len(A.ALL), "pieces")
