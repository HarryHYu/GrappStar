"""How good were our guesses?  Run this after a test.

    python score.py                       your numbers: testkit/data, and in this folder my_pulls.csv, sand_short.csv, measured.csv
    python score.py --data FOLDER --out FOLDER        other places

measured.csv is for tests without a file of their own:  id,value,tries,note      (ids: predictions.csv)
Writes RESULT.md, result.csv, result.png.  It only reads the guesses, it never changes them."""
import csv, math, os, re, statistics as st, sys
H = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(H+"/../../.."); sys.path[:0] = [H, ROOT+"/testkit"]
sys.path.append(ROOT+"/docs/next_version/anchor_tests"); sys.path.append(ROOT+"/docs/next_version/which_ground"); import garden_analyse as garden, collect, sand_short, number_limits as limits
THREE, PLAN, CART = ("thick stick", "long screw", "middle stick"), 12, ("cart locked", "cart free", "cart turned")
def whole_cart(t, sel, what):
    """the cart in the sand: only its own whole rounds, not the locked cart beside the scoop and not what was left of a spoiled round"""
    if "one scoop" in sel.values() or "cart half speed" in sel.values() or what.startswith("half"): return t
    ok = lambda r: (r["end"] or "").strip().lower() in ("out", "limit"); by = {}; [by.setdefault(r["round"], {}).setdefault(r["piece"].strip().lower(), []).append(ok(r)) for r in t if (r["end"] or "").strip()]
    cart = {n: {k: any(v) for k, v in q.items() if k in CART} for n, q in by.items() if "one scoop" not in q and set(q) & {"cart free", "cart turned"}}; kinds = sand_short.plan({k: {n for n, q in cart.items() if k in q} for k in CART})          # three FREE pulls at the end are no part of a round
    return [r for r in t if r["piece"].strip().lower() not in CART or r["piece"].strip().lower() == "cart free" and "cart free" not in kinds or r["round"] in cart and all(cart[r["round"]].get(k) for k in kinds)]
def early(t, src, pieces, soil, over=False):
    """before the planned number of rounds nothing is compared: 12 pulled in the same garden ground, at least 8 of them whole, 6 with the cart in the sand (4 when the morning was over, line "# ended: dry sand"), 5 with the scoop"""
    ok = lambda r: (r["end"] or "").strip().lower() in ("out", "limit"); P = [dict(round=int(r["round"]), piece=r["piece"].strip().lower(), end=(r["end"] or "").strip().lower()) for r in t if (r["round"] or "").strip().isdigit() and (soil is None or r["soil"].strip().lower() == soil) and (r["end"] or "").strip()]
    if src == "garden": return bool(set(pieces) & set(THREE)) and bool(garden.early(P))
    if not set(pieces) <= {*CART, "one scoop"}: return False
    kinds = {"one scoop", "cart locked"} if "one scoop" in pieces else set(sand_short.plan({k: {p["round"] for p in P if p["piece"] == k} for k in CART})); there = [{p["round"] for p in P if p["piece"] == k and ok(p)} for k in kinds]; return not there or len(set.intersection(*there)) < (5 if "one scoop" in pieces else 4 if over else 6)
F = lambda s: float(s) if s not in ("", None) else None
n3 = lambda x: "-" if x is None else f"{x:.3g}" if abs(x) < 1000 else f"{x:.0f}"
def rows_of(p): return list(csv.DictReader(l for l in open(p, encoding="utf-8-sig") if l.strip() and not l.startswith("#")))
def num(s):
    try: return float((s or "").replace(",", "."))
    except ValueError: return None
UNIT = {g["id"]: (g["unit"], F(g["low"]), F(g["high"])) for g in csv.DictReader(open(H+"/predictions.csv", encoding="utf-8"))}
def cannot(id, t):
    """what is wrong with a number typed into measured.csv, or "". The table check has its own limits; all others: the unit of the guess"""
    if id in ("TABLE-bag-back", "TABLE-bag-out", "TABLE-back", "TABLE-out"): return limits.why("table_g", t)
    unit, lo, _ = UNIT.get(id, ("", None, None)); v = limits.number(t, signed=lo is None or lo < 0); n = re.fullmatch(r"of (\d+)", unit or "")
    if v is None: return f"'{t}' is not a number that can be here"
    if unit in ("g", "mm") and 0 < v < 1 and not (lo and lo < 1): return f"{t} {unit} cannot be, is it kg or cm?"
    if n and v > int(n[1]): return f"{t} {unit} cannot be"
    return f"{t} cannot be, 0 = no, 1 = yes" if unit == "yes or no" and v not in (0, 1) else ""
def pulls(rows, col, piece, soil=None):
    """[(round, kg, stopped at the limit)]"""
    return [(r["round"], num(r[col]), (r["end"] or "").strip().lower() == "limit") for r in rows if r["piece"].strip().lower() == piece and (soil is None or r["soil"].strip().lower() == soil) and num(r[col]) is not None and (r["end"] or "").strip().lower() not in ("broke", "stone")]
def middle(v):
    """v: [(value, at least)] -> middle one, does it only say 'at least'?, how many"""
    if not v: return None, False, 0
    v = sorted(v); k = len(v); mid = v[(k-1)//2:k//2+1]; m = sum(x for x, _ in mid)/len(mid); return m, sum(l for _, l in v) > 0 and any(l and x <= m for x, l in v), k
class Data:
    def __init__(s, kit, folder):
        s.kit, s.notes, s.pretend = {}, [], False; s.garden = s.sand = None; s.hand = {}
        if os.path.isdir(kit):
            import analyse; s.analyse = analyse; s.kit, s.notes, s.pretend = analyse.read_all(kit); s.t0 = analyse.do_t0(s.kit.get("T0", []))
        for nm, at in (("my_pulls.csv", "garden"), ("sand_short.csv", "sand")):
            p = folder+"/"+nm
            if os.path.exists(p): setattr(s, at, rows_of(p)); s.pretend |= "PRETEND" in open(p, encoding="utf-8-sig").read()
        p = folder+"/sand_short.csv"; m = re.search(r"helper_push_kg=\s*([\d.,]+)", open(p, encoding="utf-8-sig").read()) if os.path.exists(p) else None; s.over = os.path.exists(p) and bool(re.search(r"^#\s*ended:\s*dry sand", open(p, encoding="utf-8-sig").read(), re.M | re.I)); s.push = num(m[1].rstrip(",.")) if m else .7
        p = folder+"/measured.csv"
        if os.path.exists(p):
            s.hand = {}
            for r in rows_of(p):
                if not (r["value"] or "").strip(): continue
                if w := cannot(r["id"].strip(), r["value"]): s.notes.append(f"measured.csv, {r['id'].strip()}: {w}. Left out, look at the paper again.")
                else: s.hand[r["id"].strip()] = r
            s.pretend |= "PRETEND" in open(p, encoding="utf-8-sig").read()
    def morning(s, t, what):
        """sand morning 1 as the page has it: locked first and last, turned six times between"""
        if what == "push": return s.push, False, 1
        by = lambda p: pulls(t, "kg_first_5cm", p); T = by("cart turned"); rounds = {k for k, _, _ in T}; L = [(x, l) for k, x, l in by("cart locked") if k in rounds]
        if not T or early(t, "sand", ["cart turned"], None, s.over): return None, False, len(T)
        m = middle([(x+s.push, l) for _, x, l in T])[0]
        if what == "under": return float(m < 2.1), False, len(T)
        if len(L) != 2: return None, False, len(L)
        if what == "two": return (L[0][0]+L[1][0])/2, L[0][1] or L[1][1], 2
        if L[0][1] or L[1][1]: return None, False, 2
        return (L[1][0]/L[0][0] if what == "last by first" else (L[0][0]+L[1][0])/2/m) if L[0][0] > 0 and m > 0 else None, False, 2
    def get(s, r):
        """middle value, 'at least'?, number of tries for one guess"""
        if r["id"] in s.hand: q = s.hand[r["id"]]; return num(q["value"]), (q.get("note") or "").lower().startswith("at least"), int(num(q.get("tries")) or 1)
        if not r["read"]: return None, False, 0
        src, what, sel = r["read"].split("|"); sel = dict(x.split("=") for x in sel.split(";") if "=" in x)
        if src in ("garden", "sand"):
            t = s.garden if src == "garden" else s.sand; soil = sel.get("soil")
            if not t: return None, False, 0
            if src == "sand" and soil is None: t = whole_cart(t, sel, what)
            pieces = [sel[k] for k in ("piece", "a", "b") if k in sel] or ["cart turned"] + ["cart free"]*(what == "free by turned"); mine = [r for r in t if r["piece"].strip().lower() in pieces and (soil is None or r["soil"].strip().lower() == soil)]
            if mine and early(t, src, pieces, soil, s.over): return None, False, len({r["round"] for r in mine})
            by = lambda c, p: pulls(t, c, p, soil); A, B = "kg_first_5cm", "kg_60_to_120cm"
            if what in ("first", "second", "late"): return middle([(x, l) for _, x, l in by(A if what == "first" else B, sel["piece"])])
            if what in ("two", "last by first", "locked by turned", "under", "push"): return s.morning(t, what)
            if what == "turned": return middle([(x+s.push, l) for _, x, l in by(A, "cart turned")])
            if what == "ratio": c = lambda p: B if "scoop" in p or "plough" in p else A; a, b, off = by(c(sel["a"]), sel["a"]), by(c(sel["b"]), sel["b"]), (0, 0)
            elif what == "free by turned": a, b, off = by(A, "cart free"), by(A, "cart turned"), (0, s.push)
            else: a, b, off = by(A, "cart half speed"), by(A, "cart turned"), (-.5, s.push)
            b = {k: (x, l) for k, x, l in b}; v = [(x+off[0])/(b[k][0]+off[1]) for k, x, l in a if k in b and not l and not b[k][1] and b[k][0]+off[1] > 0]
            if src == "garden" and what == "ratio" and v and min(v) > 0: return math.exp(st.mean(map(math.log, v))), False, len(v)        # the same middle as the garden program: its 97 % range belongs to it. The sand sheet says "the middle one", so there it stays the middle round
            return middle([(x, False) for x in v])
        rows = [q for q in s.kit.get(src, []) if q["left_out"] != "yes"]
        for k, v in sel.items(): rows = [q for q in rows if str(q.get(k, "right" if k == "turned" else "")) in (v, v+".0")]
        if src == "S2" and "part" not in sel and any(q.get("part") == "first" for q in rows): rows = [q for q in rows if q["part"] == "first"]          # "middle of 3 tries" is the first visit, the ten more are another line
        if src == "S2" and " " in r["fixed"] and any((q.get("date") or "9") <= r["fixed"][:10] and not (q.get("date") or "").startswith("2000") for q in rows): return None, False, 0          # this guess was written on the evening of that day: the test may have been earlier
        if src == "T5": return next(((g["size"]["mean"], False, g["size"]["n"]) for g in s.analyse.do_t5(rows, s.t0)["groups"]), (None, False, 0)) if rows else (None, False, 0)
        if what.startswith("count "):
            m = re.match(r"count (\w+)([>=])(.+)", what); k = int(r["tries"]); rows = rows[:k]; ok = sum(str(q.get(m[1])) == m[3] if m[2] == "=" else (q.get(m[1]) or 0) > float(m[3]) for q in rows); return (ok, False, len(rows)) if rows else (None, False, 0)
        c, mul, add = re.match(r"(\w+)(?:\*([\d.]+))?(?:\+([\d.]+))?$", what).groups()
        return middle([(q[c]*float(mul or 1)+float(add or 0), any(q.get(k) == "limit" for k in ("ended", "stopped_by"))) for q in rows if c in q])
def stopped(r): return "stopped" in (r.get("question") or "")+(r.get("measured") or "")
def judge(r, x, least, k):
    """what we say about one guess: word, how many times over or under the edge"""
    lo, hi, e = F(r["low"]), F(r["high"]), F(r["reading"]) or 0
    if x is None: return ("too few rounds" if k else "not measured"), None
    if k < int(r["tries"]): return "too few tries", None
    if x > hi+e: return "outside, more", x/hi if hi > 0 else None
    if least and x >= hi-e and stopped(r): return "inside", 1.          # our range ends where the sheet says stop: more cannot be seen, and that is what we said
    if least: return "stopped too early to say", None
    if x < lo-e: return "outside, less", x/lo if lo > 0 else None
    return "inside", 1.
def tilt(r, x):
    """how many times better for us than the best guess: over 1 = we were too dark, under 1 = too kind"""
    b = F(r["best"]); e = max(F(r["reading"]) or 0, .02*F(r["high"]))
    if b is None or r["good_if"] == "neither": return None
    q = (x+e)/(b+e); return q if r["good_if"] == "more" else 1/q
def program_word(v):
    g = math.exp(st.median(map(math.log, v))); few = "" if len(v) >= 3 else f" (only {len(v)} line{'s' if len(v) > 1 else ''}, says little)"
    return (f"about right{few}" if 1/1.2 <= g <= 1.2 else f"**too kind:** things were {1/g:.1f} times worse than it said{few}" if g < 1 else f"**too dark:** things were {g:.1f} times better than it said{few}"), g
wide = lambda r: F(r["high"]) >= 10*max(F(r["low"]), F(r["high"])/50)
def score(data):
    rows = collect.lines(); old = {r["replaces"] for r in rows if r["replaces"]}; o = []
    for r in rows:
        if r["id"] in old: continue
        x, least, k = data.get(r); w, f = judge(dict(r, tries=min(int(r["tries"]), 4)) if data.over and r["id"].startswith("SAND-") and "scoop" not in r["id"] and "free" not in r["id"] else r, x, least, k); o.append(dict(r, value=x, n=k, word=w, times=f, ok=w == "inside", judged=w == "inside" or w.startswith("outside"), tilt=tilt(r, x) if x is not None and w != "too few tries" and not least else None))
    return o
def twins(o):
    """two sums, same question: which one was nearer?"""
    d = {}
    for q in o:
        m = re.match(r"(.+)-(A|B|sum1|sum2)$", q["id"])
        if m and q["value"] is not None and q["judged"] and q["unit"] != "yes or no": d.setdefault(m[1], {})[m[2][-1].replace("1", "A").replace("2", "B")] = q
    r = {}
    for k, v in d.items():
        if len(v) == 2 and v["A"]["best"] != v["B"]["best"]: a, b = (abs(math.log((q["value"]+.05*F(q["high"]))/(F(q["best"])+.05*F(q["high"])))) for q in (v["A"], v["B"])); kind = v["A"]["program"].replace("sum A", "sum").replace("sum 1", "sum"); r.setdefault(kind, [0, 0])[a > b] += 1
    return r
def question(q):
    """two guesses about the same pulls are one question"""
    return SAME.get(q["id"]) or q["read"] or re.sub(r"-(A|B|sum1|sum2)$", "", q["id"])
SAME = {"DIGIN-SCOOP-30cm-2": "scoop, line A", "DIGIN-3D-A": "scoop, line A"}
def once(j):
    """every question counted once. Two guesses that disagree share it: one of the two right = half a point, and as sure as the two on average.
    (Until the evening of 24 December, before any test: right only when both were right. Two sums whose ranges do not touch could never win that.)"""
    d = {}; [d.setdefault(question(q), []).append(q) for q in j]; return [dict(v[0], ok=st.mean(q["ok"] for q in v), chance=st.mean(F(q["chance"]) for q in v), several=len(v), all=v) for v in d.values()]
# ---------------------------------------------------------------- were the guesses good, or only wide?
TOP = (("FIRSTHOUR-turning", 200), ("FIRSTHOUR", 10), ("SAND-stick", 6), ("SAND-turned", 6.7), ("SAND-push", 1.4), ("SAND", 15), ("DRILLPULL", 3), ("GARDEN", 15), ("HOLE2", 15), ("SCREW", 10))
def scale(q):
    """all that this test can show, each as likely as the next: what somebody would say who knows the ruler and nothing else"""
    n = re.fullmatch(r"of (\d+)", q["unit"])
    if n: return [float(i) for i in range(int(n[1])+1)]
    if q["unit"] == "yes or no": return [0., 1.]
    if q["unit"] == "times": return [4**(i/100-1) for i in range(201)]          # from a quarter to four times
    top = 61 if q["unit"] == "mm" else next((t for k, t in TOP if q["id"].startswith(k)), 2*F(q["high"])); return [top*i/200 for i in range(201)]
def hit(q, x): e = F(q["reading"]) or 0; return F(q["low"])-e <= x <= F(q["high"])+e
def fair(j, n=20000):
    """j: the questions, each once. How many right, how many our percentages promised, how many a blind guess in ranges as wide as ours would get"""
    import random; R = random.Random(24); P = [[st.mean(hit(q, x) for q in v["all"]) for x in scale(v)] for v in j]; got = sum(v["ok"] for v in j)
    blind = [sum(R.choice(p) for p in P) for _ in range(n)]; own = sorted(sum(R.random() < v["chance"]/100 for v in j) for _ in range(n))
    return dict(n=len(j), got=got, said=sum(v["chance"] for v in j)/100, low=own[n//20], high=own[-n//20], blind=sum(map(st.mean, P)), luck=100*st.mean(b >= got-1e-9 for b in blind))
t1 = lambda x: f"{x:.1f}".removesuffix(".0")
def fair_words(j):
    a = fair(j); T = [f"## Good guesses, or only wide ones?\n\n| Of {a['n']} questions | Right |\n|---|---|\n| **We** | **{t1(a['got'])}** |\n| What our own percentages promised | {t1(a['said'])}, with normal luck {a['low']} to {a['high']} |\n| A blind guess: ranges as wide as ours, somebody who only knows how far the ruler or the scale goes | {t1(a['blind'])} |\n"]
    if a["n"] < 10: return T[0]+f"\n**Too early to say.** {a['n']} questions are fewer than 10. We look again when there are 10."
    T.append("**Better than blind.** " if a["luck"] <= 5 else "**Not shown to be better than blind.** "); T.append(f"Pure luck gets that many or more in {'under 1' if a['luck'] < 1 else round(a['luck'])} of 100 such rows of tests. ")
    T.append("**And we were as sure as we should have been.**" if a["low"] <= a["got"] <= a["high"] else "**We were too sure:** fewer were right than our percentages promised." if a["got"] < a["low"] else "**We were not sure enough:** more were right than our percentages promised.")
    return T[0]+"\n"+"".join(T[1:])+" Many of these questions come from one garden or one morning, so the luck is really bigger than this sum says."
def report(o, data, bad):
    j = [q for q in o if q["judged"]]; T = []; say = T.append
    say("# How good were our guesses?\n")
    if data.pretend: say("> **PRETEND. These numbers are invented to try the program. Nobody has measured them.**\n")
    if bad: say("> **Careful: the list of guesses is not as it was fixed.** "+" ".join(b+"." for b in bad[:5])+"\n")
    if not j: say(f"No guess can be judged yet. {sum(q['word'] in ('too few tries', 'too few rounds') for q in o)} have too few tries or rounds."); return "\n".join(T)
    lines, j = j, once(j)
    got, said = 100*st.mean(q["ok"] for q in j), st.mean(F(q["chance"]) for q in j); sh = {}; [sh.setdefault(q["sheet"], []).append(q) for q in j]; vote = (100*st.mean(st.mean(q["ok"] for q in v) for v in sh.values()), st.mean(st.mean(F(q["chance"]) for q in v) for v in sh.values())); nar = [q for q in j if not wide(q)]
    say(f"**{t1(sum(q['ok'] for q in j))} of {len(j)} questions: our guess was right. That is {got:.0f} of 100. Before the tests we said {said:.0f} of 100.** \"Right\" means that the measured middle lies in the range we wrote down."+(f" We had {len(lines)} guesses for these {len(j)} questions. Two guesses about the same pulls count as one question. When only one of the two was right, that is half a point." if len(lines) > len(j) else "")+"\n")
    d = vote[0]-vote[1]; say(f"- **Every sheet counted once** (many lines of one sheet come from one garden, so they are right or wrong together): {vote[0]:.0f} of 100, we said {vote[1]:.0f}. "+("That is about as sure as we should have been." if abs(d) < 12 else "**We were too sure.** Our ranges should have been wider." if d < 0 else "**We were not sure enough.** Our ranges could have been narrower.")+(f" With only {len(sh)} sheets this can still be luck." if len(sh) < 8 else ""))
    if len(nar) < len(j) and nar: say(f"- {len(j)-len(nar)} of these ranges were so wide (10 times or more from end to end) that being right there is easy. Without them: {100*st.mean(q['ok'] for q in nar):.0f} of 100, we said {st.mean(F(q['chance']) for q in nar):.0f}.")
    c = {w: sum(q["word"] == w for q in o) for w in ("not measured", "too few tries", "too few rounds", "stopped too early to say")}; say(f"- Not judged: {c['not measured']} not measured, {c['too few tries']} with too few tries, " + (f"{c['too few rounds']} where the planned rounds are not all done, so nobody looks yet, " if c["too few rounds"] else "") + f"{c['stopped too early to say']} where you stopped at the limit before the pull could show who is right.\n")
    say(fair_words(j)+"\n"); say("![Picture](result.png)\n\n## Which sum was too kind, which too dark?\n\n*Too kind = the real thing was worse for us than the sum said.*\n\n| Sum | Lines | Right | |\n|---|---|---|---|"); pr = {}; [pr.setdefault(q["program"], []).append(q) for q in lines]
    for k, v in sorted(pr.items(), key=lambda t: st.mean(q["ok"] for q in t[1])): t = [q["tilt"] for q in v if q["tilt"]]; say(f"| {k} | {len(v)} | {sum(q['ok'] for q in v)} | {program_word(t)[0] if t else 'can only be right or wrong'} |")
    tw = twins(o)
    if tw: say("\n**Where two sums disagreed:** "+" ".join(f"{k}: the first was nearer {a} times, the second {b} times." for k, (a, b) in tw.items()))
    say("\n## The guesses that were wrong, worst first\n"); w = sorted([q for q in lines if not q["ok"]], key=lambda q: -abs(math.log(q["times"])) if q["times"] and q["times"] > 0 else -9)
    say("| | We said | Measured | How far out |\n|---|---|---|---|" if w else "None.")
    for q in w: t = q["times"]; say(f"| {q['question']} ({q['sheet']}) | {n3(F(q['low']))} to {n3(F(q['high']))} {q['unit']} | **{n3(q['value'])}** | "+("over the top" if t is None and "more" in q["word"] else "under the bottom" if not t else f"{t:.1f} times the top end" if t > 1 else f"{1/t:.1f} times under the low end")+" |")
    say("\n## All that were judged\n\n| Guess | Range | Measured | Tries | |\n|---|---|---|---|---|"); [say(f"| {q['id']} | {n3(F(q['low']))} to {n3(F(q['high']))} {q['unit']} | {n3(q['value'])} | {q['n']} | {'right' if q['ok'] else '**wrong**'} |") for q in lines]
    say("\n**What this cannot say:** one garden, one sand, one pair of hands. A wrong guess is a result, not a failure. Write down what we should change in the sum, and why."); return "\n".join(T)+"\n"
def picture(o, fn, pretend):
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt; plt.rcParams.update({"font.family": ["Liberation Sans", "DejaVu Sans"], "font.size": 12})
    sh = {}; [sh.setdefault(q["sheet"], []).append(q) for q in o if q["judged"]]
    if not sh: return
    names = sorted(sh, key=lambda k: -st.mean(q["ok"] for q in sh[k])); fig, ax = plt.subplots(figsize=(10, 1.9+.52*len(names)), dpi=150)
    def pos(q):
        lo, hi, x = F(q["low"]), F(q["high"]), q["value"]; e = F(q["reading"]) or 0
        if hi-lo < 1e-9 or hi <= 0: p = .5 if q["ok"] else (1.25 if x > hi else -.25)
        elif lo > 0 and x > 0: p = math.log(x/lo)/math.log(hi/lo)
        else: p = (x-lo)/(hi-lo)
        return min(max(p, 0), 1) if q["ok"] else min(max(p, -.55), 1.55)
    ax.axvspan(0, 1, color="#e6eefa", lw=0)
    for y, k in enumerate(names):
        v = sorted(sh[k], key=pos)
        for i, q in enumerate(v): ax.plot(pos(q), y+((i % 5)-2)*.12, "o" if q["ok"] else "X", color="#2370cd" if q["ok"] else "#b5480f", ms=8 if q["ok"] else 9, mec="white", mew=.8, clip_on=False)
        ax.text(-.62, y, k, ha="right", va="center"); ax.text(1.66, y, f"{sum(q['ok'] for q in v)} of {len(v)} right, we said {st.mean(F(q['chance']) for q in v):.0f} %", va="center", fontsize=11)
    ax.set_xlim(-.58, 1.58); ax.set_ylim(len(names)-.4, -.6); ax.set_yticks([]); ax.set_xticks([0, 1], ["low end of\nour range", "high end of\nour range"]); ax.tick_params(length=0)
    for s in ax.spines.values(): s.set_visible(False)
    ax.set_title(("PRETEND numbers. " if pretend else "")+"Blue dot: right. Brown cross: wrong, too low on the left, too high on the right", fontsize=12, loc="left", x=-.25); fig.savefig(fn, bbox_inches="tight", facecolor="white"); plt.close(fig)
    if pretend and fn.lower().endswith(".png"): __import__("sys").path.insert(0, __import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)), "../../../testkit")); from stamp import stamp; stamp(fn, "PRETEND")
def main(a):
    opt = lambda k, d: a[a.index(k)+1] if k in a else d
    fo = opt("--data", None); out = opt("--out", H); os.makedirs(out, exist_ok=True); data = Data((fo+"/testkit" if fo else ROOT+"/testkit/data"), fo or H); o = score(data); bad = collect.wrong(); t = report(o, data, bad)
    unknown = [i for i in data.hand if i not in {q["id"] for q in o}]
    if unknown: t += "\n**Not read, no such guess:** "+", ".join(unknown)+"\n"
    if not any(q["value"] is not None for q in o): print("Nothing measured yet, so nothing to judge. That is right before the first test."); return o
    open(out+"/RESULT.md", "w", encoding="utf-8").write(t); picture(o, out+"/result.png", data.pretend)
    with open(out+"/result.csv", "w", encoding="utf-8", newline="") as f: w = csv.writer(f, lineterminator="\n"); w.writerow("id,low,high,chance,measured,tries,word,times".split(",")+["PRETEND"]*data.pretend); w.writerows([q["id"], q["low"], q["high"], q["chance"], q["value"], q["n"], q["word"], q["times"]]+["PRETEND"]*data.pretend for q in o if q["value"] is not None)
    print(t.split("\n\n")[2 if data.pretend else 1]); [print("  "+x) for x in data.notes[:5]]; return o
if __name__ == "__main__": main(sys.argv[1:])
