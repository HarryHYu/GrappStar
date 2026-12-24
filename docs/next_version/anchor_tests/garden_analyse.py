"""Your pulls against the prediction.   python3 analyse.py my_pulls.csv        needs matplotlib (pip install matplotlib)
Reads a table like empty_table.csv, prints the results in words, writes my_pulls_chart.png and my_pulls_result.txt beside it.
The prediction comes from prediction.json, made before any pull. Do not change that file afterwards."""
import csv, json, math, os, re, statistics as st, sys
sys.path.append(os.path.dirname(os.path.abspath(__file__))); import number_limits as limits          # what is possible at all: limits.json, the same for paper, phone and laptop
HERE = os.path.dirname(os.path.abspath(__file__)); G = 9.81
PIECES = {"thick stick": "thick_stick", "long screw": "long_screw", "wide screw": "wide_screw", "middle stick": "middle_stick", "thin stick": "thin_stick", "dart's drill": "dart_drill", "plate": "plate", "flat plough": "flat_plough", "folded plough": "folded_plough"}
SOILS = {"dry sand": "sand_dry", "damp sand": "sand_damp", "dug bed": "bed_dug", "settled soil": "loam_settled", "firm lawn": "lawn_hard"}
ENDS = ("out", "limit", "broke", "stone")
PLOUGH_AGAINST = ("long screw", "plate")
PAIRS = (("long screw", "wide screw"), ("long screw", "thick stick"), ("dart's drill", "thin stick"), ("thick stick", "thin stick"), ("long screw", "middle stick"), ("thick stick", "middle stick"))
# Two numbers for every pull: "first" = highest pull in the first 5 cm, "late" = highest pull between 60 and 120 cm of way (0 = it came out before that).
# A plough must dig in first: the makers of the 2025 plough dragged it 60 cm before they measured. So ploughs are judged by "late", all others by "first".
MAIN = {n: "late" if "plough" in n else "first" for n in PIECES}
# Two more pieces from another team (docs/next_version/anchor_c, own plates and sheets), judged like a plough. Their predictions stand in their own files, made before any pull.
SCOOPS = {"light scoop": "prediction_scoop.json", "one scoop": "prediction_one_scoop.json"}      # where to stop stands in the files ("stop_at_kg")
# Two extras that spoil nothing when they are missing: a steel tent peg or big nail from the house, and the thick stick in a hole that the long screw has made.
EXTRAS = {"tent peg": "tent_peg", "stick in screw hole": "stick_in_hole"}
MAIN.update({n: "first" for n in EXTRAS})
ALL = dict(PIECES, **EXTRAS, **{n: n.replace(" ", "_") for n in SCOOPS}); MAIN.update({n: "late" for n in SCOOPS})
def prediction():
    """all prediction files in one, in newtons"""
    P = json.load(open(HERE + "/prediction.json"))
    for n, f in SCOOPS.items(): P["pieces"][ALL[n]] = {SOILS[s]: dict(zip(("best", "low", "high"), (x * G for x in v))) for s, v in json.load(open(f"{HERE}/{f}"))["from_60_to_120cm"].items()}
    return P
T975 = [0, 12.71, 4.303, 3.182, 2.776, 2.571, 2.447, 2.365, 2.306, 2.262, 2.228, 2.201, 2.179, 2.160, 2.145, 2.131, 2.120, 2.110, 2.101, 2.093, 2.086, 2.080, 2.074, 2.069, 2.064, 2.060, 2.056, 2.052, 2.048, 2.045, 2.042]
T985 = [0, 21.205, 5.643, 3.896, 3.298, 3.003, 2.829, 2.715, 2.634, 2.574, 2.527, 2.491, 2.461, 2.436, 2.415, 2.397, 2.382, 2.368, 2.356, 2.346, 2.336, 2.328, 2.320, 2.313, 2.307, 2.301, 2.296, 2.291, 2.286, 2.282, 2.278]      # 97 % range
TWO_STEPS, STEP1 = (("long screw", "thick stick"), ("long screw", "middle stick")), 40      # these two are looked at twice: after 12 rounds, and once more with rounds 41 to 48 if the first look decided nothing. So 97 %, not 95 % (docs/report/paper/garden_pulls/two_steps.py)
level = lambda a, b: 97 if (a, b) in TWO_STEPS else 95
SAME_STOP = {("dart's drill", "thin stick"): 5.0}          # both stop here: with 8 and 5 kg the drill could only lose
ENOUGH = 5                                                  # fewer usable pulls than this: no verdict
PLANNED = 12                                                # no answer before so many rounds were pulled in the same ground, each ground alone. Not a middle, not a ratio, not a picture: who sees a tendency stops too early
NEED = 8                                                    # so many of them must be whole for each stick: a bad film is seen only in the evening. Fewer: a third morning. Few whole rounds make the range wider by themselves, a wrong answer does not come more often: docs/report/paper/garden_pulls/eight_whole.py. Fixed on 24 December 2026, before any pull
PLANNED_SCOOP = 5                                           # only scoops in this ground: the scoop morning has five rounds
MAIN3 = ("thick stick", "long screw", "middle stick")
HOUR, HOUR_LEAST = range(81, 96), 5                         # the one hour test, ONE_HOUR.md: only the thick stick, pulls 81 to 87. It never counts in the twelve rounds
HOUR_LIMIT = {"dug bed": (1.0, 2.2, .7), "settled soil": (2.7, 6.4, 1.6), "firm lawn": (6.4, 16, 3.5)}      # kg: the limit between our two sums, the middle of the high one, of the low one (one_hour.py). Fixed on 24 December 2026, before any pull
def hour(pulls): return [p for p in pulls if p["round"] in HOUR and p["piece"] == "thick stick"]
def hour_words(pulls):
    """the one sentence for the one hour test in one ground: all pulls on one side of the limit, or no answer"""
    k = sorted(p["kg"] for p in pulls if p["end"] in ("out", "limit")); n = len(k); s = pulls[0]["soil"]
    if n < HOUR_LEAST: return f"One hour test: {n} pull{'' if n == 1 else 's'} of the thick stick count{'s' if n == 1 else ''}, under {HOUR_LEAST} there is no answer."
    if s not in HOUR_LIMIT: return f"One hour test: {n} pulls of the thick stick count. We have no limit for {s}, so no answer."
    lim, hi, lo = HOUR_LIMIT[s]; up = sum(x > lim for x in k)
    return f"One hour test, {n} pulls of the thick stick: " + (f"all over {lim:g} kg. Nearer to our high sum ({hi:g} kg) than to our low sum ({lo:g} kg)." if up == n else f"none over {lim:g} kg. Nearer to our low sum ({lo:g} kg) than to our high sum ({hi:g} kg)." if not up else f"{up} over {lim:g} kg, {n - up} not. Not decided which of our two sums is nearer.")


def ended(fn):
    """the grounds in which the student ended the test early: lines like "# ended: settled soil" in the table"""
    return {s for s in re.findall(r"^#\s*ended:\s*(.+?)[\s,;]*$", open(fn, encoding="utf-8-sig").read().lower(), re.M) if s in SOILS}
def whole_rounds(pulls):
    """(whole, spoiled, gap) for the pulls of ONE ground, rounds 1 to 40. Rounds are counted, not read off the highest number: a spoiled one is done again, and a second phone has only its own.
    Whole: nothing in it broke or hit a stone, and the long screw and a stick were pulled (other pieces: two of them, or the only one there is). A stick that is still being pulled (seen in one of the last four rounds) may not be missing either: a film that nobody has is a missing pull, a stick that broke for good is not. A pull that stopped at the limit counts. gap: so many rounds are missing before the first"""
    P = [p for p in pulls if p["piece"] in MAIN3]; K = {p["piece"] for p in P}; main = "long screw" in K and len(K) > 1; P = [p for p in (P if main else pulls) if p["round"] <= STEP1]
    if not P: return 0, 0, 0
    R = {}; [R.setdefault(p["round"], {}).setdefault(p["piece"], []).append(p["end"] in ("out", "limit")) for p in P]; lost = [r for r, q in R.items() if not all(any(v) for v in q.values())]; need = min(2, len({p["piece"] for p in P})); going = {n for r in sorted(R)[-4:] for n in R[r] if main}
    return sum(r not in lost and len(q) >= need and (not main or "long screw" in q and going <= set(q)) for r, q in R.items()), len(lost), max(min(R) - 1, 0)
def begun(pulls):
    """(how many of the 12 planned rounds were pulled, whole or not; are all of them pulled; whole rounds for the stick that has the fewest). ONE ground, rounds 1 to 40.
    A round done again (16, 17) stands for a planned one that has no line at all, but only for one that is over: the twelfth must be there"""
    P = [p for p in pulls if p["piece"] in MAIN3 and p["round"] <= STEP1]; D = {n: {p["round"] for p in P if p["piece"] == n and p["end"] in ("out", "limit")} for n in MAIN3}; R = sorted({p["round"] for p in P})
    if not D["long screw"] or not (D["thick stick"] or D["middle stick"]): return 0, False, 0
    late = {p["piece"] for p in P if p["round"] in R[-4:]}; k = [len(D["long screw"] & D[n]) for n in ("thick stick", "middle stick") if D[n] and n in late]; N = [r for r in R if r < R[0] + PLANNED]; n = len(N) + min(N[-1] - N[0] + 1 - len(N), len(R) - len(N))
    return n, n >= PLANNED, min(k, default=0)
def rounds_words(whole, planned=PLANNED, ended=False, spoiled=0, gap=0):
    """the one sentence before the planned number of rounds, the same on every page and in every program. Empty when the number is reached"""
    if whole >= planned: return ""
    if ended: return f"Ended after {whole} of {planned}: no answer, {whole} round{'' if whole == 1 else 's'} kept."
    return f"{whole} of {planned} rounds, go on, the answer comes after round {planned}." + (f" {spoiled} spoiled." if spoiled else "") + (f" {'Round 1 is' if gap == 1 else f'Rounds 1 to {gap} are'} missing here: on another phone, or typed as another ground?" if gap else "")
def typing(pulls):
    """the first pull of round 12 is typed, the others are not: nobody looks yet. A spoiled round 12 is not typing: its other pulls were left out"""
    P = [p for p in pulls if p["piece"] in MAIN3 and p["round"] <= STEP1]; R = sorted({p["round"] for p in P}); last = [p for p in P if p["round"] == R[0] + PLANNED - 1] if R else []
    return bool(last) and all(p["end"] in ("out", "limit") for p in last) and not {p["piece"] for p in P if p["round"] in R[-4:]} <= {p["piece"] for p in last}
def early(pulls, stopped=False, on=False):
    """the sentence for the pulls of ONE ground, or "" when there may be an answer: all 12 rounds pulled, at least NEED of them whole for each stick. on: the numbers of this ground just go on from another one"""
    h = hour(pulls); pulls = [p for p in pulls if p not in h]
    if h and not pulls: return hour_words(h)
    w, s, g = whole_rounds(pulls); g = 0 if on else g; n, all12, k = begun(pulls)
    if all12 and w < PLANNED and typing(pulls): n, all12 = n - 1, False
    if w >= PLANNED or all12 and k >= NEED: return ""
    if all12 and not stopped: return f"All {PLANNED} rounds are pulled, but only {k} are whole. At least {NEED} are needed: {NEED - k} more on a third morning, then the answer comes."
    return rounds_words(w if stopped else min(n or w, PLANNED - 1), PLANNED_SCOOP if pulls and all(p["piece"] in SCOOPS for p in pulls) else PLANNED, stopped, s, g)


def read(fn):
    """(pulls, invented?). Stops with the line number when something in the table cannot be right"""
    text = open(fn, encoding="utf-8-sig").read(); lines = [l for l in text.splitlines() if l.strip() and not l.startswith("#")]; out = []
    invented = "INVENTED" in text.upper() or "invented" in os.path.basename(fn).lower()
    for i, r in enumerate(csv.DictReader(lines), 2):
        r = {(k or "").strip(): (v or "").strip() for k, v in r.items() if not isinstance(v, list)}
        if not any(r.get(k) for k in ("kg_first_5cm", "kg_60_to_120cm", "end")): continue    # a line not used
        def bad(why): raise ValueError(f"line {i}: {why}")
        soil, piece, end = r.get("soil", "").lower(), r.get("piece", "").lower().replace("\u2019", "'"), r.get("end", "").lower()
        if soil not in SOILS: bad(f"soil '{soil}' is not one of: {', '.join(SOILS)}")
        if piece not in ALL: bad(f"piece '{piece}' is not one of: {', '.join(PIECES)}")
        if end not in ENDS: bad(f"end '{end}' is not one of: {', '.join(ENDS)}")
        v = {}
        for k, c in (("first", "kg_first_5cm"), ("late", "kg_60_to_120cm")):
            v[k] = limits.number(r[c]) if r.get(c) else None
            if r.get(c) and (w := limits.why("garden_kg", r[c])): bad(w)
        if end in ("out", "limit"):
            if v["first"] is None: bad("the number for the first 5 cm is missing")
            if MAIN[piece] == "first" and v["first"] == 0: bad("kg must be over 0")
            if MAIN[piece] == "late" and v["late"] is None:
                if end == "limit": v["late"] = v["first"]          # held at the limit before it had gone 60 cm
                else: bad("a plough needs the number for 60 to 120 cm (0 if it came out before)")
        if w := limits.why("round", r.get("round", "")) if r.get("round", "").isdigit() else "the round must be a whole number": bad(w)
        rnd = int(r["round"])
        if any((rnd, soil, piece) == (p["round"], p["soil"], p["piece"]) and end in ("out", "limit") and p["end"] in ("out", "limit") for p in out): bad(f"{piece} is there twice in round {rnd}")
        out.append(dict(round=rnd, soil=soil, piece=piece, kg=v[MAIN[piece]], first=v["first"], late=v["late"], end=end, note=r.get("note", "")))
    return out, invented


def verdict(good, q):
    """median against the range of the prediction. A pull that ended at the limit is known only as 'at least'"""
    if len(good) < ENOUGH: return f"only {len(good)} pulls, too few to judge"
    v = sorted(good, key=lambda p: (p["kg"], p["end"] == "limit")); lo, hi = q["low"] / G, q["high"] / G
    n = len(v); mid = [v[(n - 1) // 2], v[n // 2]]; m = (mid[0]["kg"] + mid[1]["kg"]) / 2; least = any(p["end"] == "limit" for p in mid)
    if m > hi: return "SUMS WRONG: holds more than predicted"
    if least: return "at the limit, cannot be judged from above" if m >= lo else "at the limit, the limit was too low to judge"
    return "SUMS WRONG: holds less than predicted" if m < lo else "inside the predicted range"


def two_steps(pulls):
    """(the pulls that count for the two questions, was step 2 left out?). If rounds 1 to 40 alone say yes, no or between, the rounds from 41 on are not used"""
    first = [p for p in pulls if p["round"] <= STEP1]
    if len(first) == len(pulls): return pulls, False
    t, m = (compare(first, *q) for q in TWO_STEPS); done = m.get("low", 0) > 1 or t.get("high", 9) < 1 or not goes_on(t, m)[0]; return (first if done else pulls), done
def goes_on(t, m):
    """not decided after 12 rounds: is it half way or more to an answer? (long screw against thick stick, against middle stick) -> yes or no, the two products in words. The rule: docs/report/paper/garden_pulls"""
    a, b = m["ratio"] * m["low"] if "low" in m else None, t["ratio"] * t["high"] if "high" in t else None; w = [f"long screw / {n}: {c['ratio']:.2f} x {c[k]:.2f} = {p:.3f}, {'1 or more' if p >= 1 else 'under 1'}" if n[0] == "m" else f"long screw / {n}: {c['ratio']:.2f} x {c[k]:.2f} = {p:.3f}, {'1 or less' if p <= 1 else 'over 1'}" for n, c, k, p in (("middle stick", m, "low", a), ("thick stick", t, "high", b)) if p is not None]
    return a is not None and a >= 1 or b is not None and b <= 1, "; ".join(w)
def next_step(pulls, stopped=False):
    """the answer first, in plain words, then a second line with the sums ("Why: "). Go on, finished, stop, or eight more rounds. Nothing if the long screw was not pulled against a stick"""
    main = [p for p in pulls if p["piece"] in ("thick stick", "long screw", "middle stick")]; main = [p for p in main if p["round"] not in HOUR]; kinds = {p["piece"] for p in main if p["round"] <= 15}
    if "long screw" not in kinds or len(kinds) < 2: return None
    first = [p for p in main if p["round"] <= STEP1]; good = lambda P: ("between" if t.get("high", 9) < 1 < m.get("low", 0) else "yes" if m.get("low", 0) > 1 else "no" if t.get("high", 9) < 1 else "") if (t := compare(P, *TWO_STEPS[0], steps=False)) and (m := compare(P, *TWO_STEPS[1], steps=False)) else ""
    if early(pulls, stopped): return early(pulls, stopped)
    if k := good(first): return f"{answer(k, first)} Finished after 12 rounds, no more pulls needed.\nWhy: {sums(first)}."
    on, w = goes_on(*(compare(first, *q, steps=False) for q in TWO_STEPS)); more = {p["round"] for p in main if p["round"] > STEP1 and p["end"] in ("out", "limit")}
    if not on: return f"No clear winner in this ground. {answer('', first)}Stop here, more rounds would hardly change it.\nWhy: not decided and under half way. {w or 'Too few usable rounds'}."
    if len(more) < 8: return f"Not clear yet, but close: 8 more rounds on another day, numbers 41 to 48 ({len(more)} done).\nWhy: not decided, but half way or more. {w}."
    k = good(main); return f"{answer(k, main) if k else 'No clear winner in this ground, also after 20 rounds. That is an answer too. ' + answer('', main).strip()} Finished, this was the last look.\nWhy: {sums(main)}."
ANSWER = {"yes": "The screw thread helps.", "no": "Take the thick stick, not the screw.", "between": "The screw thread helps, but a thick stick holds more."}
def held(c, n):
    """how much more or less, and in how many rounds. floor(x + .5) rounds as the page does"""
    p = math.floor((c["ratio"] - 1) * 100 + .5); k = c["wins"] if p >= 0 else c["below"]
    return f"{f'about {p} % more than' if p > 0 else f'about {-p} % less than' if p < 0 else 'as much as'} the {n} ({'higher' if p >= 0 else 'lower'} in {k} of {c['rounds']} rounds)"
def answer(k, P):
    t, m = (compare(P, *q, steps=False) for q in TWO_STEPS)
    if k == "yes" and t.get("low", 0) > 1: return f"Use the long screw. It held {held(m, 'middle stick')} and {held(t, 'thick stick')}."
    L = [(c, n) for c, n, w in ((m, "middle stick", ("yes", "between", "")), (t, "thick stick", ("no", "between", ""))) if k in w and "ratio" in c]
    return (ANSWER[k] + " " if k else "") + (f"The long screw held {' and '.join(held(c, n) for c, n in L)}." if L else "") + ("" if k or not L else " ")
def sums(P): return "; ".join(f"long screw / {n}: {c['ratio']:.2f} times, true value between {c['low']:.2f} and {c['high']:.2f} (97 of 100)" for c, n in zip((compare(P, *q, steps=False) for q in TWO_STEPS[::-1]), ("middle stick", "thick stick")) if "ratio" in c) or "too few usable rounds"
def compare(pulls, a, b, steps=True):
    """A / B, round by round in the same soil: mean ratio and the range in which the true one lies with 97 % (the two questions) or 95 % (all other pairs), t test on the logs"""
    if steps and (a, b) in TWO_STEPS: pulls = two_steps(pulls)[0]
    A, B = ({p["round"]: p for p in pulls if p["piece"] == n and p["end"] in ("out", "limit")} for n in (a, b)); R = sorted(set(A) & set(B))
    top = SAME_STOP.get((a, b), 99); ok = [r for r in R if A[r]["end"] == B[r]["end"] == "out" and max(A[r]["kg"], B[r]["kg"]) < top and A[r]["kg"] > 0 and B[r]["kg"] > 0]; lost = len(R) - len(ok)
    if len(R) < PLANNED and not (len(R) >= NEED and {a, b} <= set(MAIN3) and begun(pulls)[1]) or len(ok) < ENOUGH: return dict(rounds=len(ok), lost=lost)
    d = [math.log(A[r]["kg"] / B[r]["kg"]) for r in ok]; n = len(d); m, s = st.mean(d), st.stdev(d); w = (T985 if (a, b) in TWO_STEPS else T975)[min(n - 1, 30)] * s / math.sqrt(n)
    return dict(rounds=n, lost=lost, wins=sum(x > 0 for x in d), below=sum(x < 0 for x in d), ratio=math.exp(m), low=math.exp(m - w), high=math.exp(m + w), scatter=s / math.sqrt(2))


def report(pulls, P, invented, stopped=()):
    o = ["INVENTED DATA, NOT A MEASUREMENT"] if invented else []
    for s in [s for s in SOILS if any(p["soil"] == s for p in pulls)]:
        o.append(f"\n{s.upper()}"); here = [p for p in pulls if p["soil"] == s]; h = hour(here)
        if h and len(h) < len(here): here = [p for p in here if p not in h]; o.append("  " + hour_words(h) + " These pulls are not in the numbers below.")
        if e := early(here, s in stopped):
            for n in ALL:
                k = [p["end"] in ("out", "limit") for p in here if p["piece"] == n]
                if k: o.append(f"  {n}: {sum(k)} pull{'' if sum(k) == 1 else 's'} kept{f', {len(k) - sum(k)} left out (broke or stone)' if sum(k) < len(k) else ''}.")
            o.append("  " + e); continue
        for n in ALL:
            mine = [p for p in here if p["piece"] == n]; good = [p for p in mine if p["end"] in ("out", "limit")]
            if not mine: continue
            q = P["pieces"][ALL[n]][SOILS[s]]; lim = sum(p["end"] == "limit" for p in good); left = len(mine) - len(good)
            k = [p["kg"] for p in good]; val = f"middle {st.median(k):.2f} kg ({min(k):.2f} to {max(k):.2f}), {len(k)} pulls{' after 60 cm of dragging' if MAIN[n] == 'late' else ''}" if k else "no good pull"
            o.append(f"  {n}: {val}{f', {lim} ended at the limit' if lim else ''}{f', {left} left out (broke or stone)' if left else ''}. Predicted {q['best'] / G:.2f} ({q['low'] / G:.2f} to {q['high'] / G:.2f}). {verdict(good, q)}.")
            if n in SCOOPS and good: o.append(f"    {n}, every pull in kg: {', '.join(f'{k:.2f}' for k in sorted(p['kg'] for p in good))}. It digs in or it skates: if these fall into two groups, the middle one says little.")
        for a in ("flat plough", "folded plough"):              # the fair table: both numbers for both
            for b in PLOUGH_AGAINST:
                X = [[p for p in here if p["piece"] == n and p["end"] in ("out", "limit")] for n in (a, b)]
                if min(map(len, X)) < ENOUGH: continue
                m = lambda x, k: f"{st.median(p[k] or 0 for p in x):.2f}"
                o.append(f"  {a} against {b}, both numbers: first 5 cm {m(X[0], 'first')} against {m(X[1], 'first')} kg, after 60 cm {m(X[0], 'late')} against {m(X[1], 'late')} kg (0 = it had come out). Say both, never only one.")
        if next_step(here): o.append("  " + next_step(here).replace("\n", "\n  "))
        if two_steps(here)[1]: o.append("  Rounds 1 to 12 had ended the test. The rounds from 41 on are not used for the long screw against the two sticks.")
        for a, b in PAIRS:
            c = compare(here, a, b)
            if "ratio" not in c: continue
            q = P["ratios"][f"{PIECES[a]}/{PIECES[b]}"][SOILS[s]]; clear = "a clear difference" if c["low"] > 1 or c["high"] < 1 else "no clear difference (not a proof that they are equal)"
            fits = "SUMS WRONG here" if c["low"] > q["high"] or c["high"] < q["low"] else "fits" if q["low"] <= c["ratio"] <= q["high"] else "our guess was wrong, but the two ranges still touch"
            o.append(f"  {a} / {b}: {c['ratio']:.2f} times (true value between {c['low']:.2f} and {c['high']:.2f}, {c['rounds']} rounds), {clear}. Predicted {q['best']:.2f} ({q['low']:.2f} to {q['high']:.2f}): {fits}." +
                     (f" {c['lost']} rounds ended at a limit and are missing here: look at them by hand." if c["lost"] else ""))
    return "\n".join(o).strip()


def chart(pulls, P, fn, invented):
    """draws only the grounds that may have an answer. None of them? Then no picture, and False"""
    pulls = [p for p in pulls if p["round"] not in HOUR]; pulls = [p for p in pulls if not early([q for q in pulls if q["soil"] == p["soil"]])]
    if not pulls: return False
    import logging, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt; logging.getLogger("matplotlib.font_manager").setLevel(logging.ERROR)      # a missing font is no reason to shout
    plt.rcParams["font.family"] = ["Liberation Sans", "Arial", "DejaVu Sans"]; S = [s for s in SOILS if any(p["soil"] == s for p in pulls)]; rows = {s: [n for n in ALL if any(p["soil"] == s and p["piece"] == n for p in pulls)] for s in S}
    fig, axs = plt.subplots(len(S), 1, figsize=(8, 1.5 + sum(.42 * len(rows[s]) + .75 for s in S)), squeeze=False, sharex=True, gridspec_kw=dict(height_ratios=[len(rows[s]) + .8 for s in S]))
    INK, SOFT, BAND, BLUE = "#0b0b0b", "#52514e", "#d5d3cc", "#2a78d6"; X0, X1 = .04, 60
    for ax, s in zip(axs[:, 0], S):
        for y, n in enumerate(rows[s]):
            q = P["pieces"][ALL[n]][SOILS[s]]; lo = max(q["low"] / G, X0); hi = min(q["high"] / G, X1); ax.plot([lo, hi], [y, y], color=BAND, lw=13, solid_capstyle="butt", zorder=1)
            b = q["best"] / G
            if b < X1: ax.plot([b, b], [y - .27, y + .27], color=SOFT, lw=2, zorder=2)
            good = sorted((p for p in pulls if p["soil"] == s and p["piece"] == n and p["end"] in ("out", "limit")), key=lambda p: p["round"])
            for end, mk in (("out", "o"), ("limit", ">")):                      # a 0 cannot stand on this axis: it sits at the left edge
                v = [(max(p["kg"], X0 * 1.05), y + .16 * ((i % 3) - 1)) for i, p in enumerate(good) if p["end"] == end]
                if v: ax.scatter(*zip(*v), s=34, marker=mk, color=BLUE, edgecolor="white", linewidth=.8, zorder=3)
        ax.set_xscale("log"); ax.set_xlim(X0, X1); ax.set_ylim(len(rows[s]) - .45, -.55); ax.set_yticks(range(len(rows[s])), rows[s], fontsize=10, color=INK); ax.set_title(s, loc="left", fontsize=11, fontweight="bold", color=INK)
        T = [.05, .1, .2, .5, 1, 2, 5, 10, 20, 50]; ax.set_xticks(T, [f"{t:g}" for t in T]); ax.minorticks_off(); ax.grid(axis="x", color="#ecebe6", lw=.8, zorder=0); ax.set_axisbelow(True); ax.tick_params(length=0, colors=SOFT, labelcolor=INK)
        for k in ax.spines.values(): k.set_visible(False)
    axs[-1, 0].set_xlabel("pull in kg: first 5 cm, ploughs after 60 cm of dragging", color=SOFT)
    from matplotlib.lines import Line2D
    H = [Line2D([], [], color=BAND, lw=10, label="predicted range"), Line2D([], [], color=SOFT, lw=0, marker="|", ms=12, mew=2, label="best guess"), Line2D([], [], color=BLUE, lw=0, marker="o", ms=6, label="your pull"), Line2D([], [], color=BLUE, lw=0, marker=">", ms=6, label="stopped at the limit")]
    fig.tight_layout(rect=(0, 0, 1, 1 - (.75 if invented else .4) / fig.get_figheight())); fig.legend(handles=H, loc="upper center", ncol=4, frameon=False, fontsize=9.5, bbox_to_anchor=(.5, 1 - (.32 if invented else 0) / fig.get_figheight()))
    if invented: fig.text(.5, 1 - .08 / fig.get_figheight(), "INVENTED DATA, NOT A MEASUREMENT", ha="center", va="top", fontsize=13, fontweight="bold", color="#b3261e")
    fig.savefig(fn, dpi=160, facecolor="white"); plt.close(fig)
    if invented and fn.lower().endswith(".png"): sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../testkit")); from stamp import stamp; stamp(fn)
    return True


def main(fn):
    P = prediction()
    try: pulls, inv = read(fn)
    except ValueError as e: sys.exit(f"Please look at the table, {e}")
    if not pulls: sys.exit("The table is empty.")
    t = report(pulls, P, inv, ended(fn)); print(t); b = os.path.splitext(fn)[0]; open(b + "_result.txt", "w").write(t + "\n"); print(f"\nChart: {b}_chart.png" if chart(pulls, P, b + "_chart.png", inv) else f"\nNo chart before {PLANNED} rounds in one ground, at least {NEED} of them whole.")
if __name__ == "__main__": main(sys.argv[1]) if len(sys.argv) == 2 else sys.exit(__doc__)
