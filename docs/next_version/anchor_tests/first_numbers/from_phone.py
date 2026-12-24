"""From the table that the phone page saved to a finished table, figure and sentences. One command:

    python3 from_phone.py my_pulls.csv                     makes the folder my_pulls_ready with RESULT.html (open this one)
    python3 from_phone.py my_pulls.csv my_pulls_up.csv GrappStar_tests_2026-12-28.txt      several files at once, in any order, with the names the phone gave them
    python3 from_phone.py my_pulls.csv --into-report       puts table and figure into docs/report/GrappStar_Report.md, too (real numbers only)

It knows the files of both pages: the garden pulls (ENTER_PULLS.html) and the one text file of all other tests (testkit/enter.html, "Send all results").
For every small test it says ONE sentence, what it means and what you do next, by the rule on that test's own sheet (small_tests.py). Tests without a box on the phone: copy a table from paper/, fill it in, give it to me.
It never guesses a number. What it cannot read it leaves out, and it says so in plain words. Rules fixed before the first pull:
  * Two questions: long screw against thick stick (main), long screw against middle stick (control). Round by round, 97 % range, 12 rounds.
  * The answer comes after 12 rounds, not earlier. At least 8 of them whole. Same ground. Until then only how many rounds there are, no kilos, no comparison, no picture. The line "# ended: settled soil" above the table: nobody goes on there, no answer, the pulls are kept.
  * Two steps. After 12 rounds: yes, no or between = finished. "Not decided" and under half way = stop, no clear difference in this ground. Half way or more = 8 more rounds on another day, rounds 41 to 48, and the same range once more from all of them. That is the last answer. Rounds up to 40 are step 1. Whoever looks twice is fooled more often by luck, so the range is 97 %, not 95 %.
  * A stone, a jerk or something broken takes out that one pull. A round in which one of the two was stopped at its limit is not in the ratio, but it is counted aloud.
  * Two days are fine for the ratio, because every round was pulled in one go. The kilos are given for each day alone. Two grounds are not put together: the program asks if it was a slip of the finger (--ground).
  * Day two begins where the phone page says (it writes down when each round was typed), else at round 7. Other day: --day-two-from 8
  * A pull called stone, jerk, slipped or broke does not count. But if its kilos were written down and the answer changes with it, the answer is "not decided".
  * One number that looks like newtons or like a slip stays in, but if the answer changes without it, the answer is "not decided".
Made-up numbers (the word PRETEND, INVENTED or PRACTICE anywhere in the file, or the numbers of our own examples) give files and pictures marked PRETEND and never go into the report.
Needs numpy, scipy, matplotlib, Pillow."""
import argparse, base64, csv, glob, html, io, json, math, os, re, shutil, statistics as st, subprocess, sys
H = os.path.dirname(os.path.abspath(__file__)); K = os.path.dirname(H); REPO = os.path.abspath(os.path.join(H, *[".."] * 4)); sys.path.insert(0, K)
import garden_analyse as A
from garden_order import film
THREE = ("thick stick", "long screw", "middle stick"); QUESTIONS = (("long screw", "thick stick"), ("long screw", "middle stick")); STOP, PLAN, DAY_TWO, ODD, STEP1, LAST = 15.0, A.PLANNED, 7, 2.5, A.STEP1, 48
FAKE = re.compile(r"PRETEND|INVENTED|PRACTI[CS]E|MADE.?UP", re.I); KIT = re.compile(r'\{\s*"kit"\s*:\s*"grappstar_testkit"'); HEAD_114 = "**Results (table 11.4 of the test kit)**"; MARK = ("### Garden test: the first real numbers", "*The garden numbers end here. The program from_phone.py wrote them, do not change them by hand.*")
NAMES = {"thick": "thick stick", "thick peg": "thick stick", "long": "long screw", "screw": None, "stick": None, "mid": "middle stick", "middle": "middle stick", "mid stick": "middle stick", "middle peg": "middle stick", "thin": "thin stick", "wide": "wide screw", "drill": "dart's drill"}
ENDS = {"out": "out", "limit": "limit", "broke": "broke", "broken": "broke", "stone": "stone", "jerk": "stone", "slipped": "stone", "stopped": "limit"}
class Stop(Exception): pass
class Ask(Stop): pass                                             # not a fault: a question for the person who pulled
def spans(R):
    """1, 2, 3, 7 -> 1 to 3, 7"""
    o = []
    for r in sorted(R): o[-1].append(r) if o and r == o[-1][-1] + 1 else o.append([r])
    return ("round " if len(R) == 1 else "rounds ") + ", ".join(str(x[0]) if len(x) == 1 else f"{x[0]} to {x[-1]}" for x in o)
def answer_ground(text, say):
    """the answer to "another ground, or a slip of the finger?", written into the table. two: each ground counts alone. The name of a ground: it was a slip, all rounds were pulled there"""
    say = say.strip().lower(); text = re.sub(r"^# grounds: .*\n", "", text, flags=re.M)
    if say == "two": return "# grounds: two, asked and answered\n" + text
    if say not in A.SOILS: raise Stop(f'--ground "{say}": say two, or one of: {", ".join(A.SOILS)}.')
    return f"# grounds: one, {say}, asked and answered\n" + re.sub(r"^(?:%s)(?=\s*,\s*\d+\s*,\s*(?:%s)\b)" % ("|".join(A.SOILS), "|".join(map(re.escape, A.ALL))), say, text, flags=re.M | re.I)


def why(t):
    """the phone page has only the button "stone" for a pull that does not count; the note says what it really was"""
    for w, s in (("jerk", "it was called a jerk."), ("no film", "there is no film of it."), ("battery", "the phone stopped filming."), ("slipped", "the cord slipped off."), ("slip off", "the cord slipped off."), ("rain", "it was stopped by rain.")):
        if w in t.lower(): return s
    return "it was called a stone."
def rows_of(text):
    """the lines of a saved or pasted table as dictionaries, whatever a spreadsheet did to them"""
    L = [(i, l) for i, l in enumerate(text.replace("\ufeff", "").splitlines(), 1) if l.strip() and not l.lstrip().startswith("#")]
    k = next((j for j, (_, l) in enumerate(L) if "round" in l.lower() and "piece" in l.lower()), None)
    if k is None: raise Stop("I cannot find the line with the names of the columns (soil, round, piece, ...). Please save the table on the phone page again and do not open it in between.")
    d = max(",;\t", key=L[k][1].count); head = [x.strip().lower().strip('"') for x in next(csv.reader([L[k][1]], delimiter=d))]
    need = ("soil", "round", "piece", "kg_first_5cm", "end"); miss = [n for n in need if n not in head]
    if miss: raise Stop(f"The table has no column {', '.join(miss)}. Please save it on the phone page again.")
    out, said = [], []
    for i, l in L[k + 1:]:
        c = [x.strip() for x in next(csv.reader([l], delimiter=d))]
        if len(c) > len(head) and any(c[len(head):]):                # a comma as decimal point without quotes tears one number into two
            e, a, both = head.index("end"), head.index("kg_first_5cm"), []
            if head[-1] == "note" and c[e].lower() in ENDS: out.append((i, dict(zip(head, c[:len(head) - 1] + [", ".join(c[len(head) - 1:])])), l)); continue      # the comma stands in the note, no number is torn
            for j in range(a, len(c) - 1):
                if c[j].isdigit() and c[j + 1].isdigit():
                    t = c[:j] + [c[j] + "." + c[j + 1]] + c[j + 2:]
                    if len(t) == len(head) and t[e].lower() in ENDS: both.append(t)
            if len(both) != 1: said.append(f"Line {i}: a comma instead of a point has torn a number in two, and I cannot see which one it was ({l.strip()}). Left out. Write points, or type the number on the phone page."); out.append((i, None, l)); continue
            said.append(f"Line {i}: read {both[0][a]} kg. The comma was a decimal point."); c = both[0]
        r = dict(zip(head, c + [""] * len(head)))
        if any(r.get(x) for x in ("kg_first_5cm", "kg_60_to_120cm", "end")): out.append((i, r, l))
    return out, said


def kilos(t):
    """(kg or None, what to say). A unit that is written down is used, a missing one is never guessed"""
    m = re.fullmatch(r"\+?(\d*[.,]?\d+|\d+[.,])\s*(kg|kilo|kilos|n|newton|newtons|g|gram|grams)?\.?", t.strip().lower())
    if not m: return None, f'"{t}" is not a number'
    v = float(m[1].replace(",", ".")); u = m[2] or ""
    if u.startswith("n"): return v / A.G, f"{t} are newtons, I used {v / A.G:.2f} kg"
    if u.startswith("g"): return v / 1000, f"{t} are grams, I used {v / 1000:.2f} kg"
    if v > A.limits.L["garden_kg"]["max"]: return None, f"{t} kg cannot be: you stop at 15. If these are newtons, write \"{t} N\" in the table and start me again"
    return v, None


def clean(text, up=False):
    """(pulls that can be used, all pulls with their reason, sentences about everything that was changed or left out)"""
    R, said = rows_of(text); P, soils = [], [r["soil"].lower() for _, r, _ in R if r and r["soil"].lower() in A.SOILS]
    for i, r, l in R:
        if r is None: continue
        who = f"Line {i} (round {r['round'] or '?'}, {r['piece'] or '?'})"; piece = r["piece"].lower().replace("\u2019", "'"); soil = r["soil"].lower(); end = ENDS.get(r["end"].lower())
        if piece not in A.ALL:
            new = NAMES.get(piece)
            if not new: said.append(f'{who}: I do not know a piece called "{r["piece"]}". Left out. The names are: {", ".join(THREE)}.'); continue
            said.append(f'{who}: "{r["piece"]}" read as {new}.'); piece = new
        if A.limits.why("round", r["round"]): said.append(f'{who}: "{r["round"]}" is no round number. Left out.'); continue
        if soil not in A.SOILS:
            if len(set(soils)) != 1: said.append(f'{who}: "{r["soil"]}" is none of our soils. Left out. The names are: {", ".join(A.SOILS)}.'); continue
            said.append(f"{who}: no known soil written. I took {soils[0]}, as in all other lines."); soil = soils[0]
        if end is None: said.append(f'{who}: it does not say how the pull ended (out, limit, broke or stone). Left out.'); continue
        p = dict(line=i, soil=soil, round=int(r["round"]), piece=piece, end=end, note=r.get("note", ""), kg=None)
        if end == "stone" and "spot" in p["note"].lower(): end = p["end"] = "out"; said.append(f"{who}: the screw turned on the spot. That is a result, so it counts.")
        if end in ("broke", "stone"): p["typed"] = kilos(r["kg_first_5cm"])[0] if r["kg_first_5cm"] else None; said.append(f"{who}: left out, " + ("something broke." if end == "broke" else why(r["end"] + " " + p["note"]))); P.append(p); continue
        v, w = kilos(r["kg_first_5cm"]) if r["kg_first_5cm"] else (None, "the kilos are missing")
        if w: said.append(f"{who}: {w}." + ("" if v else " Left out."))
        if not v:
            if v == 0: said.append(f"{who}: 0 kg is no pull of a stick or screw. Left out.")
            continue
        if end == "limit" and v < .9 * STOP and piece in THREE: said.append(f"{who}: it says \"limit\", but only {v:.2f} kg, and the limit is 15. It stays \"at least {v:.2f} kg\" and is not in the ratios. Please look at the film{film(p['round'], piece, p['note'])}.")
        if end == "out" and v > 1.05 * STOP and piece in THREE: said.append(f"{who}: {v:.2f} kg is over the stop at 15{film(p['round'], piece, p['note'])}. Is that right? It stays in.")
        p["kg"] = v; P.append(p)
    # the same piece twice in one round: nobody can say which line is right
    for rnd in sorted({p["round"] for p in P}):
        here = [p for p in P if p["round"] == rnd]
        for n in sorted({p["piece"] for p in here if p["kg"]}):
            two = [p for p in here if p["piece"] == n and p["kg"]]
            if len(two) < 2: continue
            gone = [x for x in THREE if not any(p["piece"] == x for p in here)] if n in THREE and not up else []
            said.append(f"Round {rnd}: the {n} is there {len(two)} times ({', '.join('%.2f' % p['kg'] for p in two)} kg)" + (f" and the {gone[0]} is missing. One of the two names is probably wrong" if len(gone) == 1 else "") + ". I cannot know which line is right, so both are left out. Look at the slip in the film and correct the name.")
            for p in two: p["kg"] = None; p["end"] = "twice"
        good = [p for p in here if p["kg"]]
        if len({p["soil"] for p in good}) > 1: said.append(f"Round {rnd}: two different soils in one round ({', '.join(sorted({p['soil'] for p in good}))}). The whole round is left out."); [p.update(kg=None, end="two soils") for p in good]
    if not up:
        soilv = [p for p in P if "SOIL VALUES:" in p["note"]]; [said.append(f"Soil, noted with round {p['round']}: {p['note'].split('SOIL VALUES:')[1].strip()}") for p in soilv]
        if not soilv: said.append("No soil values are noted (closed jar, thin rod, weight of a litre). Without them nobody else can use these pulls. Do you have them on the form? Put them into the note of one pull.")
    good = [p for p in P if p["kg"]]
    if up: return good, P, said
    G = {}; [G.setdefault(p["soil"], set()).add(p["round"]) for p in good if p["piece"] in THREE]
    if len(G) > 1:                                                 # the plan: the same ground on both mornings. Each ground counts alone, rounds are only put together after a clear answer
        L = sorted(G, key=lambda s: (-len(G[s]), min(G[s]))); each = ", ".join(f"{spans(G[s])} in {s}" for s in sorted(G, key=lambda s: min(G[s])))
        if not re.search(r"^# grounds: two", text, re.M): raise Ask(f'There are two grounds in this table: {each}. Ask the person who pulled: was it really another ground, or a slip of the finger? Then start me again with one of these:\n    --ground two                 really another ground: each one counts alone\n' + "\n".join(f'    --ground "{s}"{" " * max(1, 18 - len(s))}a slip: every round was pulled in {s}' for s in L))
        said.append(f"Two grounds, asked and answered: {each}. Each ground counts alone. This answer is about {L[0]}, {len(G[L[0]])} rounds; the others are not in it." + "".join(f" In {s}: {w}" for s in L[1:] for w in [running([p for p in P if p["soil"] == s], ended_in(text), True)] if w)); P = [p for p in P if p["soil"] == L[0]]; good = [p for p in good if p["soil"] == L[0]]
    for q in odd(good): said.append(f"Look again: round {q['round']}, {q['piece']}, {q['kg']:.2f} kg is far from the other pulls of this piece (middle {q['other']:.2f} kg){film(q['round'], q['piece'], q['note'])}." + (f" In newtons it would fit: {q['kg']:.2f} N are {q['kg'] / A.G:.2f} kg." if q["newton"] else "") + " It stays in, I do not take out numbers because they look odd.")
    main = [p for p in P if p["piece"] in THREE]; redone = sorted({p["round"] for p in main if AGAIN <= p["round"] <= STEP1}); last = max([0 if A.early(main) else PLAN] + [p["round"] for p in main if p["round"] < AGAIN]); plan = [*range(1, last + 1), *redone, *range(STEP1 + 1, max([STEP1] + [p["round"] for p in main]) + 1)]
    for n in THREE:
        no = [r for r in plan if not any(p["round"] == r and p["piece"] == n for p in main)]
        if no and any(p["piece"] == n for p in main): said.append(f"The {n} has no line in round{'s' if len(no) > 1 else ''} {', '.join(map(str, no))}. {'These rounds do' if len(no) > 1 else 'This round does'} not count for the {n}.")
        if not any(p["piece"] == n for p in main): said.append(f"There is no pull of the {n} at all.")
    other = sorted({p["piece"] for p in good} - set(THREE))
    if other: said.append(f"Also in the table, but not part of this question: {', '.join(other)}. Use analyse.py for them.")
    wet = sorted({p["round"] for p in P if re.search(r"\b(rain\w*|wet|storm|shower)\b", p["note"], re.I)})
    if wet: said.append(f"Rain is noted in round{'s' if len(wet) > 1 else ''} {', '.join(map(str, wet))}. The ratios stay fair as long as each of these rounds was finished in the same rain. The kilos are another soil: do not mix the two days.")
    m = [middle(good, "thick stick", d) for d in (1, 2)]; S = [sorted({p["soil"] for p in good if day(p) == d}) for d in (1, 2)]
    if all(m) and not 1 / 1.5 < m[1] / m[0] < 1.5: said.append(f"The ground changed between the days: the thick stick held {m[0]:.2f} kg on day one and {m[1]:.2f} kg on day two. The ratios use both days, the kilos stand for each day alone.")
    return good, P, said
REDO = {}; AGAIN = 16                                              # rounds done again on the phone page are called 16, 17 and so on: {round: day}
TWO = [DAY_TWO]                                                    # the first round of day two in this table
def day(p): return REDO[p["round"]] if p["round"] in REDO else 3 if p["round"] > STEP1 else 1 if p["round"] < TWO[0] else 2
def day_two(text, told):
    """(first round of day two, sentence)"""
    REDO.clear()
    if told: return told, f"Day two begins at round {told}, as you told me."
    m = re.search(r"^#\s*typed on (.*)$", text, re.M); D = sorted((d, sorted(x for x in map(int, r.split()) if x <= STEP1)) for d, r in re.findall(r"(\d{4}-\d\d-\d\d) rounds ([\d ]+)", m[1])) if m else []; D = [x for x in D if x[1]]
    if len(D) == 2: REDO.update({r: i for i, (_, R) in enumerate(D, 1) for r in R if r >= AGAIN}); D = [(d, [r for r in R if r < AGAIN]) for d, R in D]; D = [x for x in D if x[1]]
    elif len(D) == 1 and not any(DAY_TWO <= r < AGAIN for r in D[0][1]): REDO.update({r: 1 for r in D[0][1] if r >= AGAIN})
    if len(D) == 2 and max(D[0][1]) < min(D[1][1]): return min(D[1][1]), f"Day two begins at round {min(D[1][1])}: that is when the page was first used on the second day."
    return DAY_TWO, f"I count from round {DAY_TWO} on as day two. Was it another round? Start me again with --day-two-from and its number."
def middle(good, n, d=None): v = [p["kg"] for p in good if p["piece"] == n and (d is None or day(p) == d)]; return st.median(v) if v else None
def odd(good):
    """numbers more than 2.5 times over or under the other pulls of the same piece on the same day (at least 3 others)"""
    o = []
    for p in good:
        v = [q["kg"] for q in good if q is not p and q["piece"] == p["piece"] and day(q) == day(p) and p["piece"] in THREE]
        if len(v) >= 3 and p["end"] == "out" and not 1 / ODD < p["kg"] / st.median(v) < ODD: m = st.median(v); o.append(dict(p, other=m, newton=1 / ODD < p["kg"] / A.G / m < ODD))
    return o


def one(good, a, b): return A.compare([dict(p) for p in good], a, b, steps=False)
def word(c): return "few" if "ratio" not in c else "more" if c["low"] > 1 else "less" if c["high"] < 1 else "open"
def answer(good, P=()):
    """both questions, once with everything and once without the odd numbers (they leave the ratio, their round stays counted); the garden is one of: yes, no, between, muddle"""
    O = {(p["round"], p["piece"]) for p in odd(good)}; rest = [dict(p, end="limit") if (p["round"], p["piece"]) in O else p for p in good]; Q = []
    for a, b in QUESTIONS:
        c = one(good, a, b); w = word(c); w2 = word(one(rest, a, b)); Q.append(dict(a=a, b=b, **c, says="shaky" if O and w != w2 and "few" not in (w,) else w))
    spoiled = [dict(p, kg=p["typed"], end="out") for p in P if p.get("typed") and p["piece"] in THREE]                # the pulls called stone, jerk, slipped or broke whose kilos were written down
    for q in Q if spoiled else ():
        w = word(one(good + spoiled, q["a"], q["b"]))
        if w != "few" and q["says"] in ("more", "less", "open") and w != q["says"]: q["says"] = "spoiled"
    t, m = Q[0]["says"], Q[1]["says"]
    return Q, "between" if (t, m) == ("less", "more") else "yes" if m == "more" else "no" if t == "less" else "muddle"
def ended_in(text):
    """the grounds where nobody goes on: the line "# ended: settled soil" above the table"""
    return {x.strip().lower() for x in re.findall(r"^#[ \t]*ended[ \t]*:[ \t]*(\S[^\n]*)$", text, re.M | re.I)} | (set(A.SOILS) if re.search(r"^#[ \t]*no more rounds", text, re.M | re.I) else set())
def running(P, ended=(), two=False):
    """the one sentence while a ground may not have an answer yet, else nothing. The words and the counting stand in garden_analyse.py, the phone page has the same"""
    return A.early(P, bool(P) and P[0]["soil"] in ended, on=two)      # two grounds, asked and answered: the numbers just go on
def decide(good, P, ended=(), two=False):
    """the two steps: (questions, garden, step, the pulls that were used, all lines that were used, what to say about it)"""
    up_to = lambda v: [p for p in v if p["round"] <= STEP1]; main = [p for p in P if p["piece"] in THREE]; more = sorted({p["round"] for p in main if p["round"] > STEP1}); w = running(main, ended, two)
    if w: return [dict(a=a, b=b, rounds=0, lost=0, says="early") for a, b in QUESTIONS], "early", 1, up_to(good), up_to(P), [w]          # nothing that shows a tendency
    Q, kind = answer(up_to(good), up_to(P)); said = []
    if kind == "muddle":
        on, w = A.goes_on(*Q); said.append(f"Not decided after round {PLAN}. {w[:1].upper() + w[1:] or 'Too few usable rounds'}. " + ("Half way or more: 8 more rounds are worth it." if on else "Under half way: stop.")); kind = kind if on else "stop"
    if kind != "muddle" or not more: 
        if more: said.append(f"The first {PLAN} rounds had ended the test. The rounds from {STEP1 + 1} on are not used: nobody pulls on until the answer looks better.")
        return Q, kind, 1, up_to(good), up_to(P), said
    n = len({p["round"] for p in good if p["round"] > STEP1 and p["piece"] in THREE})
    if n < 8: return Q, kind, 1, up_to(good), up_to(P), said + [f"Only {n} of the 8 more rounds are there: go on to round {LAST}. They count when all 8 are done, this answer is still the one of the first {PLAN}."]
    Q, kind = answer(good, P)
    return Q, kind, 2, good, P, said + [f"The first {PLAN} rounds did not decide, so the rounds from {STEP1 + 1} on count too."]
SAYS = dict(early=f"no answer before round {PLAN}", more="clearly more", less="clearly less", open="not decided", few="too few rounds with both pieces, no verdict", shaky="not decided, because the answer hangs on one odd number", spoiled="not decided, because the pulls that were left out would change the answer")


def sentences(good, P, Q):
    """five that the numbers may support"""
    n = {p["round"] for p in P if p["piece"] in THREE}; ok = [p for p in good if p["piece"] in THREE]; full = sum(all(any(p["round"] == r and p["piece"] == x for p in ok) for x in THREE) for r in n); q, m = Q
    def ask(c, what):
        if "ratio" not in c: return f"For the long screw against the {c['b']} we have {c['rounds']} usable rounds. That is too few for an answer."
        tail = {"more": "That is a clear difference.", "less": "That is a clear difference.", "open": "So we could not decide which one holds more.", "shaky": "This hangs on one odd number, so we call it not decided.", "spoiled": "With the pulls that we left out the answer would be another one, so we call it not decided."}[c["says"]]
        return f"The long screw, turned in, held {c['ratio']:.2f} times as much as {what}, hammered in (97 % range {c['low']:.2f} to {c['high']:.2f}, {c['rounds']} rounds). {tail}"
    pr = A.prediction()["pieces"]; k = []
    for d in (1, 2, 3):
        v = middle(good, "long screw", d); s = sorted({p["soil"] for p in good if day(p) == d and p["piece"] == "long screw"})
        if v and len(s) == 1 and sum(day(p) == d and p["piece"] == "long screw" for p in good) >= A.ENOUGH: b = pr["long_screw"][A.SOILS[s[0]]]; lo, hi = b["low"] / A.G, b["high"] / A.G; k.append(f"{v:.1f} kg on day {('one', 'two', 'three')[d - 1]} in {s[0]} (calculated before: {b['best'] / A.G:.1f}, range {lo:.1f} to {hi:.{1 if hi < 9.95 else 0}f}: {'inside' if lo <= v <= hi else 'our sums were wrong'})")
    left = sum(p["piece"] in THREE and not p["kg"] for p in P); lim = sum(p["end"] == "limit" for p in ok)
    return [f"In one garden we pulled three printed pieces level out of the ground, {len(ok)} usable pulls, {full} rounds with all three pieces.", ask(q, "a stick as wide as the whole screw"), ask(m, "a stick as thick as its core"),
            "The middle pull of the long screw was " + " and ".join(k) + "." if k else "For a middle pull of the long screw we have fewer than 5 pulls on each day.",
            f"We left out {left} pull{'' if left == 1 else 's'} (stone, jerk, broken or unreadable), and {lim} ended at the 15 kg stop. The list is in the logbook."]
NEVER = json.load(open(os.path.join(H, "never.json"), encoding="utf-8")); NEVER["stop"] = NEVER["muddle"]


def figure(good, P, Q, fn):
    import logging, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt; logging.getLogger("matplotlib.font_manager").setLevel(logging.ERROR)
    plt.rcParams["font.family"] = ["Liberation Sans", "Arial", "DejaVu Sans"]; C = {"thick stick": ("#2a78d6", "s"), "long screw": ("#d1601f", "o"), "middle stick": ("#5b5b5b", "D")}; SOFT = "#555555"; R3 = [p["round"] for p in P if p["round"] > STEP1 and p["piece"] in THREE]; last = max([PLAN] + [p["round"] for p in P if p["round"] <= STEP1 and p["piece"] in THREE]); end = last + (max(R3) - STEP1 if R3 else 0); at = lambda r: r if r <= STEP1 else last + r - STEP1
    f, (a, b) = plt.subplots(1, 2, figsize=(10, 4.1), gridspec_kw=dict(width_ratios=[1.75, 1])); top = max([p["kg"] for p in good if p["piece"] in THREE] or [1]) * 1.12
    a.axvspan(TWO[0] - .5, last + .5, color="#f3f2ee", zorder=0); a.text(TWO[0] - .6, top * .985, "day one", ha="right", va="top", color=SOFT, fontsize=9.5); a.text(TWO[0] - .4, top * .985, "day two", ha="left", va="top", color=SOFT, fontsize=9.5)
    if R3: a.axvspan(last + .5, end + .5, color="#e4e2db", zorder=0); a.text(last + .6, top * .985, "day three", ha="left", va="top", color=SOFT, fontsize=9.5)
    for j, n in enumerate(THREE):
        c, m = C[n]; X = lambda p: at(p["round"]) + .22 * (j - 1)
        for e in ("out", "limit"):
            v = [p for p in good if p["piece"] == n and p["end"] == e]; a.scatter([X(p) for p in v], [p["kg"] for p in v], s=42, marker=m if e == "out" else "^", facecolor=c if e == "out" else "white", edgecolor=c if e == "limit" else "white", linewidth=1.6 if e == "limit" else .7, zorder=3, label=n if e == "out" else None)
        v = [p for p in P if p["piece"] == n and not p["kg"]]; a.scatter([X(p) for p in v], [top * .018] * len(v), s=38, marker="x", color=c, linewidth=1.5, zorder=3, clip_on=False)
        for d, (x0, x1) in ((1, (.5, TWO[0] - .5)), (2, (TWO[0] - .5, last + .5)), *([(3, (last + .5, end + .5))] if R3 else [])):
            k = middle(good, n, d)
            if k: a.plot([x0, x1], [k, k], color=c, lw=1.2, alpha=.75, zorder=1)
    a.set_xlim(.5, end + .5); a.set_ylim(0, top); a.set_xticks(range(1, end + 1), [str(r if r <= last else STEP1 + r - last) for r in range(1, end + 1)], fontsize=8 if R3 else None); a.set_xlabel("round", color=SOFT); a.set_ylabel("highest pull in the first 5 cm, kg", color=SOFT); a.set_title("Every pull. Line = middle of the day", loc="left", fontsize=11, fontweight="bold")
    from matplotlib.lines import Line2D
    HA = [Line2D([], [], color=C[n][0], marker=C[n][1], lw=0, ms=6.5, label=n) for n in THREE]
    if any(p["end"] == "limit" for p in good): HA.append(Line2D([], [], color=SOFT, marker="^", mfc="white", lw=0, ms=7, label="stopped at 15 kg"))
    if any(not p["kg"] and p["piece"] in THREE for p in P): HA.append(Line2D([], [], color=SOFT, marker="x", lw=0, ms=6, label="left out"))
    a.legend(handles=HA, loc="upper center", bbox_to_anchor=(.5, -.16), ncol=len(HA), frameon=False, fontsize=9, handletextpad=.2, columnspacing=1.2); R = A.prediction()["ratios"]; soil = st.mode([p["soil"] for p in good]) if good else "settled soil"
    vals = [1.0]; WHITE = dict(fc="white", ec="none", pad=1.5)
    for y, q in enumerate(Q):
        r = R[f"{A.PIECES[q['a']]}/{A.PIECES[q['b']]}"][A.SOILS[soil]]; b.plot([r["low"], r["high"]], [y, y], color="#d8d6cf", lw=16, solid_capstyle="butt", zorder=1); vals += [r["low"], r["high"]]
        b.text(.5, y - .36, f"long screw / {q['b']}", transform=b.get_yaxis_transform(), ha="center", fontsize=10.5, fontweight="bold", bbox=WHITE, zorder=5)
        if "ratio" in q: b.plot([q["low"], q["high"]], [y, y], color="#111", lw=2.4, zorder=3); b.scatter([q["ratio"]], [y], s=60, color="#111", zorder=4); vals += [q["low"], q["high"]]
        b.text(.5, y + .33, (f"{q['ratio']:.2f} ({q['low']:.2f} to {q['high']:.2f}): " if "ratio" in q else "") + SAYS[q["says"]].split(",")[0], transform=b.get_yaxis_transform(), ha="center", va="center", fontsize=9.5, bbox=WHITE, zorder=5)
    b.axvline(1, color=SOFT, lw=1, zorder=0); b.set_xscale("log"); lo, hi = min(vals) / 1.12, max(vals) * 1.12; b.set_xlim(lo, hi); T = [t for t in (.2, .3, .5, .7, 1, 1.5, 2, 3, 5) if lo <= t <= hi]; b.set_xticks(T, [f"{t:g}" for t in T]); b.minorticks_off(); b.set_ylim(1.6, -.6); b.set_yticks([]); b.set_xlabel("times as much. Grey: calculated before the test", color=SOFT); b.set_title("How much the screw held", loc="left", fontsize=11, fontweight="bold")
    for x in (a, b): x.spines[["top", "right"]].set_visible(False); x.tick_params(colors=SOFT)
    b.spines["left"].set_visible(False); f.tight_layout(); f.savefig(fn, dpi=170, facecolor="white"); plt.close(f)
def stamp(fn):
    """PRETEND across a finished picture, so that it can not be cut off"""
    from PIL import Image, ImageDraw, ImageFont; import matplotlib.font_manager as fm
    m = Image.open(fn).convert("RGBA"); w, h = m.size; F = lambda s: ImageFont.truetype(fm.findfont("DejaVu Sans:bold"), max(8, int(s))); o = Image.new("RGBA", m.size, (0, 0, 0, 0)); d = ImageDraw.Draw(o)
    for i in range(3): d.text((w * (i + .5) / 3, h * (.3, .55, .8)[i]), "PRETEND", font=F(w / 13), fill=(193, 18, 31, 60), anchor="mm")
    m = Image.alpha_composite(m, o.rotate(12)); t = Image.new("RGB", (w, h + int(w / 24)), (193, 18, 31)); t.paste(m.convert("RGB"), (0, int(w / 24))); ImageDraw.Draw(t).text((w / 2, w / 48), "PRETEND: made-up numbers, nothing was measured", font=F(w / 52), fill="white", anchor="mm"); t.save(fn)


def table(good, P, Q):
    D = (1, 2, 3) if any(day(p) == 3 for p in good) else (1, 2); o = ["| Piece | Usable pulls | " + " | ".join("Middle, day " + ("one", "two", "three")[d - 1] for d in D) + " | Lowest to highest | Stopped at 15 kg | Left out |", "|---" * (5 + len(D)) + "|"]; k = lambda v: f"{v:.2f} kg" if v else "none"
    for n in THREE: g = [p for p in good if p["piece"] == n]; o.append(f"| {n} | {len(g)} | " + " | ".join(k(middle(good, n, d)) for d in D) + " | " + (f"{min(p['kg'] for p in g):.2f} to {max(p['kg'] for p in g):.2f} kg" if g else "none") + f" | {sum(p['end'] == 'limit' for p in g)} | {sum(p['piece'] == n and not p['kg'] for p in P)} |")
    o += ["", "| Comparison, round by round | Times as much | 97 % range | Rounds | Lost at the stop | Answer |", "|---|---|---|---|---|---|"]
    for q in Q: o.append(f"| {q['a']} / {q['b']} | " + (f"{q['ratio']:.2f} | {q['low']:.2f} to {q['high']:.2f}" if "ratio" in q else "no number | no range") + f" | {q['rounds']} | {q['lost']} | {SAYS[q['says']]} |")
    return "\n".join(o)


def is_fake(text, name):
    if FAKE.search(text) or FAKE.search(name): return True
    key = lambda t: [(m[1], m[2].lower(), float(m[3])) for m in re.finditer(r"^[^,;\t\n]*[,;\t]\s*(\d+)\s*[,;\t]\s*([a-z' ]+?)\s*[,;\t]\s*\"?(\d+\.?\d*)", t, re.M | re.I)]; mine = key(text)
    for f in glob.glob(os.path.join(H, "pretend", "*.csv")):                      # our own examples with the mark taken off are still made up
        k = set(key(open(f, encoding="utf-8").read()))
        if mine and k and sum(x in k for x in mine) > .5 * len(mine): return True
    return False
def split_paste(text):
    """the text of the button "Copy the table" holds up to three tables"""
    t = re.split(r"^(straight up:|sand test.*:)\s*$", text, flags=re.M | re.I); o = dict(level=t[0], up=None, sand=False)
    for h, b in zip(t[1::2], t[2::2]):
        if h.lower().startswith("straight"): o["up"] = b
        else: o["sand"] = True
    return o
def paper(level, up, out, fake):
    """the one morning program of the paper, unchanged, on the cleaned table"""
    d = os.path.join(out, "for_the_paper"); r = subprocess.run([sys.executable, os.path.join(REPO, "docs/report/paper/experiment/one_morning.py"), "sum", level, d] + ([up] if up else []), capture_output=True, text=True); t = (r.stdout + r.stderr).strip()
    if r.returncode or not os.path.exists(d + "/one_morning.png"): return "The paper's program gives no result: " + (t.splitlines()[-1] if t else "no reason given")
    if fake: stamp(d + "/one_morning.png"); os.replace(d + "/one_morning.png", d + "/PRETEND_one_morning.png"); t = t.replace("INVENTED DATA, not a result.", "PRETEND, not a result.")
    for f in glob.glob(d + "/*.txt"): os.remove(f)
    open(os.path.join(d, ("PRETEND_" if fake else "") + "one_morning.txt"), "w").write(t + "\n"); return t


def into_report(T, S, out, root):
    f = os.path.join(root, "docs/report/GrappStar_Report.md"); s = open(f, encoding="utf-8").read(); os.makedirs(os.path.join(root, "docs/report/garden"), exist_ok=True); shutil.copy(os.path.join(out, "figure.png"), os.path.join(root, "docs/report/garden/figure.png"))
    block = MARK[0] + "\n\n" + "\n".join(f"- {x}" for x in S) + "\n\n" + T + "\n\n![Garden test. Left: every pull, crosses were left out. Right: the long screw against the two sticks, with the range that was calculated before. One garden, one size.](garden/figure.png \"172 mm\")\n\n" + MARK[1] + "\n\n"
    if MARK[0] in s: a, b = s.index(MARK[0]), s.index(MARK[1]) + len(MARK[1]); s = s[:a] + block.rstrip("\n") + s[b:]
    else:
        if s.count("\n## Appendix D.") != 1: raise Stop("I cannot find the place in the report (before Appendix D). Nothing was changed there.")
        s = s.replace("\n## Appendix D.", "\n" + block + "## Appendix D.")
    open(f, "w", encoding="utf-8").write(s)


def run(fn, up=None, out=None, report=False, root=REPO, two=None, ground=None):
    text = open(fn, encoding="utf-8-sig", errors="replace").read(); text = answer_ground(text, ground) if ground else text; parts = split_paste(text); utext = open(up, encoding="utf-8-sig").read() if up else parts["up"]; fake = is_fake(text + (utext or ""), os.path.basename(fn) + os.path.basename(up or ""))
    TWO[0], about = day_two(text, two); good, P, said = clean(parts["level"]); said.append(about) if any(p["round"] >= TWO[0] for p in P) else None; three = [p for p in good if p["piece"] in THREE]
    if not three: raise Stop("There is no usable pull of the three pieces in this table.\n" + "\n".join("- " + x for x in said))
    if fake and report: raise Stop("These numbers are made up (PRETEND). They do not go into the report.")
    ug = []
    if utext: ug, _, us = clean(utext, True); said += ["Straight up. " + x for x in us]
    if parts["sand"]: said.append("The sand test in this text has its own program, sand_short.py. I did not use it here.")
    pre = "PRETEND_" if fake else ""; out = out or os.path.join(os.path.dirname(os.path.abspath(fn)), pre + os.path.splitext(os.path.basename(fn))[0].replace("PRETEND_", "") + "_ready"); os.makedirs(out, exist_ok=True)
    def save(rows, name):
        f = os.path.join(out, pre + ("INVENTED_" if fake else "") + name)
        with open(f, "w", newline="", encoding="utf-8") as h:
            if fake: h.write("# PRETEND, INVENTED DATA, NOT A MEASUREMENT\n")
            w = csv.writer(h); w.writerow("soil,round,piece,kg_first_5cm,kg_60_to_120cm,end,note".split(",")); [w.writerow([p["soil"], p["round"], p["piece"], f"{p['kg']:.3f}", 0 if p["end"] == "out" else "", p["end"], ("PRETEND " if fake else "") + p["note"]]) for p in rows]
        return f
    Q, kind, step, good, P, words = decide(good, P, ended_in(text), bool(re.search(r"^# grounds: two", text, re.M))); said += words
    if kind == "early":                                              # not all 12 rounds pulled, or fewer than 8 whole: how many pulls, and nothing else
        if report: raise Stop(words[0] + " Nothing goes into the report before that.")
        said = [re.sub(r" \(middle [\d.]+ kg\)", "", x) for x in said if x not in words and not x.startswith("The ground changed between")]; T = "| Piece | Pulls that count |\n|---|---|\n" + "\n".join(f"| {n} | {sum(p['piece'] == n for p in good)} |" for n in THREE); m = "**PRETEND: made-up numbers, nothing was measured**\n\n" if fake else ""; w = ("PRETEND: " if fake else "") + words[0]; E = html.escape; save(good, "clean_table.csv")
        for f in glob.glob(os.path.join(out, "*figure.png")) + glob.glob(os.path.join(out, "*table.md")): os.remove(f)
        open(os.path.join(out, pre + "table.md"), "w", encoding="utf-8").write(m + T + "\n"); t = "\n".join([w, "", "WHAT WAS LEFT OUT OR CHANGED", *[f"- {x}" for x in said], "", "Before that I show no kilos and no comparison: whoever looks early and stops when it looks good is fooled by luck.", "", T]); open(os.path.join(out, pre + "result.txt"), "w", encoding="utf-8").write(t + "\n"); S = [f"In one garden we pulled three printed pieces level out of the ground, {sum(p['piece'] in THREE for p in good)} usable pulls. {words[0]}"]
        json.dump(dict(pretend=fake, garden=kind, step=1, questions=Q, said=said, may=S), open(os.path.join(out, pre + "result.json"), "w"), indent=1)
        open(os.path.join(out, pre + "RESULT.html"), "w", encoding="utf-8").write(f"<!DOCTYPE html><meta charset=utf-8><meta name=viewport content=\"width=device-width\"><title>{pre}Garden test</title><style>body{{font:16px/1.4 Arial,sans-serif;max-width:60em;margin:1em auto;padding:0 1em;color:#111}}</style><h1>Garden test</h1><p><b>{E(w)}</b></p><ul>" + "".join(f"<li>{n}: {sum(p['piece'] == n for p in good)} pulls that count</li>" for n in THREE) + "</ul><h2>What was left out or changed</h2><ul>" + "".join(f"<li>{E(x)}</li>" for x in said) + "</ul>"); return dict(out=out, fake=fake, kind=kind, step=1, Q=Q, said=said, may=S, words=words[0], text=t)
    level = save(good, "clean_table.csv"); upf = save(ug, "clean_table_up.csv") if ug else None; A.read(level)
    S = sentences(good, P, Q); T = table(good, P, Q); u = {}
    for p in ug: u.setdefault(p["round"], {})[p["piece"]] = p["kg"]
    u = [v for v in u.values() if "long screw" in v and "thick stick" in v]; upline = f"Straight up the long screw held more than the thick stick in {sum(v['long screw'] > v['thick stick'] for v in u)} of {len(u)} rounds." if u else ""
    fig = os.path.join(out, pre + "figure.png"); figure(good, P, Q, fig); fake and stamp(fig); pt = paper(level, upf, out, fake)
    if not fake and report: into_report(T, S, out, root)
    head = dict(yes="The screw held clearly more than a stick as thick as its core.", no="The screw held clearly less than a stick of its full width, and not clearly more than one as thick as its core.", between="The screw held more than its core alone, but less than a stick of its full width.", stop="Not decided, and under half way after round 12. Stop here. The answer: no clear difference in this ground.", muddle="Not decided. " + ("That was the last look. It is a result too: these pulls cannot tell the pieces apart." if step == 2 else f"After round {PLAN} that means: 8 more rounds on another day, numbers {STEP1 + 1} to {LAST}, then once more. That is then the last answer."))[kind]
    tag = (lambda s: "PRETEND: " + s) if fake else (lambda s: s)
    t = [tag(head), "", "WHAT WAS LEFT OUT OR CHANGED", *(["- " + tag(x) for x in said] or ["- " + tag("Nothing. Every line was used as it is.")]), "", "YOU MAY WRITE (check that every word is true for your day)", *[f"{i}. {tag(x)}" for i, x in enumerate(S, 1)], *([tag(upline)] if upline else []), "", "NEVER WRITE", *[f"{i}. {x}" for i, x in enumerate(NEVER[kind], 1)], "", tag("Another plan of the paper, with only one look, is worked out in the folder for_the_paper.")]
    open(os.path.join(out, pre + "result.txt"), "w", encoding="utf-8").write("\n".join(t) + "\n"); open(os.path.join(out, pre + "table.md"), "w", encoding="utf-8").write(("**PRETEND: made-up numbers, nothing was measured**\n\n" if fake else "") + T + "\n")
    json.dump(dict(pretend=fake, garden=kind, step=step, questions=Q, said=said, may=S), open(os.path.join(out, pre + "result.json"), "w"), indent=1)
    E = html.escape; tb = "".join("<table>" + "".join("<tr>" + "".join(f"<{'th' if i == 0 else 'td'}>{E(c.strip())}</{'th' if i == 0 else 'td'}>" for c in l.strip("|").split("|")) + "</tr>" for i, l in enumerate(x for x in b.splitlines() if not x.startswith("|---"))) + "</table>" for b in T.split("\n\n")); im = base64.b64encode(open(fig, "rb").read()).decode(); L = lambda x, k="ul": f"<{k}>" + "".join(f"<li>{E(y)}</li>" for y in x) + f"</{k}>"
    open(os.path.join(out, pre + "RESULT.html"), "w", encoding="utf-8").write(f"""<!DOCTYPE html><meta charset=utf-8><meta name=viewport content="width=device-width"><title>{pre}Garden test</title><style>body{{font:16px/1.4 Arial,sans-serif;max-width:60em;margin:1em auto;padding:0 1em;color:#111}}table{{border-collapse:collapse;margin:.8em 0;font-size:.92em}}td,th{{border:1px solid #888;padding:.25em .5em;text-align:left}}img{{max-width:100%}}.p{{background:#c1121f;color:#fff;padding:.5em;font-weight:bold}}</style>{'<p class=p>PRETEND: made-up numbers, nothing was measured</p>' if fake else ''}
<h1>Garden test</h1><p><b>{E(tag(head))}</b></p><img alt="figure" src="data:image/png;base64,{im}"><h2>What was left out or changed</h2>{L([tag(x) for x in said] or [tag('Nothing. Every line was used as it is.')])}{tb}<h2>You may write</h2><p>Check that every word is true for your day.</p>{L([tag(x) for x in S + ([upline] if upline else [])], 'ol')}<h2>Never write</h2>{L(NEVER[kind], 'ol')}""")
    return dict(out=out, fake=fake, kind=kind, step=step, Q=Q, said=said, may=S, text="\n".join(t))
def table_114(text):
    """the lines of the results table, wherever it stands"""
    L = text.splitlines(); k = next((i for i, l in enumerate(L) if l.startswith("| No. | Mean or count |")), None)
    if k is None: raise Stop("I cannot find the results table (11.4). Nothing was changed.")
    e = k
    while e < len(L) and L[e].startswith("|"): e += 1
    return L, k, e
def run_kit(fn, out=None, report=False, root=REPO, drill=()):
    """the text file with all other tests, through testkit/analyse.py, unchanged"""
    import tempfile; text = open(fn, encoding="utf-8-sig", errors="replace").read(); T = kit_program()
    with tempfile.TemporaryDirectory() as d:
        shutil.copy(fn, os.path.join(d, os.path.splitext(os.path.basename(fn))[0] + ".txt")); ids = lambda t: set(re.findall(r'"row_id"\s*:\s*"([^"]+)"', t)); mine = ids(text); ours = set().union(*(ids(open(x, encoding="utf-8").read()) for x in glob.glob(os.path.join(H, "pretend", "*.txt")))); fake = bool(FAKE.search(text) or FAKE.search(os.path.basename(fn)) or len(mine & ours) > .5 * len(mine) > 0); pre = "PRETEND_" if fake else ""
        if fake and report: raise Stop("These numbers are made up (PRETEND). They do not go into the report.")
        out = out or os.path.join(os.path.dirname(os.path.abspath(fn)), pre + os.path.splitext(os.path.basename(fn))[0].replace("PRETEND_", "") + "_ready"); buf = io.StringIO()
        import contextlib
        with contextlib.redirect_stdout(buf): T.main(["--data", d, "--out", out])
    res = os.path.join(out, "RESULTS.md"); t = open(res, encoding="utf-8").read(); notes = json.load(open(os.path.join(out, "results.json"), encoding="utf-8"))["notes"]; used = int(re.match(r"(\d+) tries used", buf.getvalue())[1])
    if not used: raise Stop("This text file holds no usable try. " + " ".join(notes))
    if fake:
        for f in [f for f in os.listdir(out) if not f.startswith(pre)]:
            if f.endswith(".png"): stamp(os.path.join(out, f)); t = t.replace(f"({f})", f"({pre}{f})")
            os.replace(os.path.join(out, f), os.path.join(out, pre + f))
        open(os.path.join(out, pre + "RESULTS.md"), "w", encoding="utf-8").write("**PRETEND: made-up numbers, nothing was measured**\n\n" + t)
    elif report:
        f = os.path.join(root, "docs/report/GrappStar_Report.md"); L, a, b = table_114(open(f, encoding="utf-8").read()); N, c, d = table_114(t); old = {l.split("|")[1].strip(): l for l in L[a:b]}; new = {l.split("|")[1].strip(): l for l in N[c:d]}
        if list(old) != list(new): raise Stop("The results table of the report has other lines than the one of the test kit. Nothing was changed.")
        rows = [new[k] if new[k].replace("|", "").strip() != k else old[k] for k in old]; open(f, "w", encoding="utf-8").write("\n".join(L[:a] + rows + L[b:]) + "\n")      # a line without new numbers stays as it was
    M = small_tests(); R = json.load(open(os.path.join(out, pre + "results.json"), encoding="utf-8"))["results"]
    with tempfile.TemporaryDirectory() as d: shutil.copy(fn, os.path.join(d, "GrappStar.txt")); rows = T.read_all(d)[0]
    return dict(out=out, fake=fake, used=used, notes=notes, small=M.from_kit(R, rows, T, drill), has_drill=bool(rows.get("S2")), text="\n".join(["PRETEND: " * fake + buf.getvalue().splitlines()[0], *["- " + n for n in notes]]))
def small_tests():
    import small_tests as M; return M
def kit_program():
    import importlib.util
    if "kit_analyse" not in sys.modules: sp = importlib.util.spec_from_file_location("kit_analyse", os.path.join(REPO, "testkit/analyse.py")); m = importlib.util.module_from_spec(sp); sys.modules["kit_analyse"] = m; sp.loader.exec_module(m)
    return sys.modules["kit_analyse"]
def say_small(done, out):
    """done: [(answers, made up?)]. One page with one sentence for every test"""
    fake = any(f for _, f in done); A_ = [dict(a, fake=f) for q, f in done for a in q]; E = html.escape; pre = "PRETEND_" if fake else ""; tag = lambda a, s: ("PRETEND: " if a["fake"] else "") + s; os.makedirs(out, exist_ok=True)
    t = "\n\n".join(f"{a['test'].upper()}\n  {tag(a, a['sentence'])}" + "".join(f"\n  - {tag(a, x)}" for x in a["notes"]) + "".join(f"\n  Rule: {x}" for x in a["rules"]) for a in A_); f = os.path.join(out, pre + "SMALL_TESTS.html")
    open(f, "w", encoding="utf-8").write(f"""<!DOCTYPE html><meta charset=utf-8><meta name=viewport content="width=device-width"><title>{pre}Small tests</title><style>body{{font:16px/1.4 Arial,sans-serif;max-width:46em;margin:1em auto;padding:0 1em}}h2{{margin:1.2em 0 .1em;font-size:1.1em}}.s{{font-size:1.2em;font-weight:bold;margin:.2em 0}}.r{{color:#555;font-size:.85em}}.p{{background:#c1121f;color:#fff;padding:.5em;font-weight:bold}}</style>{'<p class=p>PRETEND: made-up numbers, nothing was measured</p>' if fake else ''}<h1>What the small tests mean</h1>""" + "".join(f"<h2>{E(a['test'])}</h2><p class=s>{E(tag(a, a['sentence']))}</p><ul>{''.join(f'<li>{E(tag(a, x))}</li>' for x in a['notes'])}</ul>{''.join(f'<p class=r>Rule on the sheet: {E(x)}</p>' for x in a['rules'])}" for a in A_))
    return t, f
def sort_files(files):
    """what each file is, seen by what stands in it, not by its name"""
    o = dict(level=None, up=None, kit=[], sand=[], small=[])
    for f in files:
        t = open(f, encoding="utf-8-sig", errors="replace").read()
        if KIT.search(t): o["kit"].append(f); continue
        if small_tests().kind(t): o["small"].append(f); continue
        if re.search(r"^[^\n]*,\s*cart (locked|free|turned|half speed)\s*,", t, re.M | re.I) and not re.search(r"^[^\n]*,\s*(thick stick|long screw)\s*,", t, re.M | re.I): o["sand"].append(f); continue
        k = "up" if re.search(r"_up\b", os.path.basename(f)) else "level"
        if o[k]: raise Stop(f"Two files with the same kind of garden pulls: {os.path.basename(o[k])} and {os.path.basename(f)}. Give me only the newest one, the page keeps all pulls in it.")
        o[k] = f
    return o
def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); a.add_argument("files", nargs="+"); a.add_argument("--up"); a.add_argument("--out"); a.add_argument("--day-two-from", type=int); a.add_argument("--ground"); a.add_argument("--into-report", action="store_true"); o = a.parse_args()
    try:
        F = sort_files(o.files); up = o.up or F["up"]
        done, M = [], small_tests(); made = lambda f: bool(FAKE.search(open(f, encoding="utf-8-sig", errors="replace").read()) or FAKE.search(os.path.basename(f)))
        if up and not F["level"]: raise Stop("These are only the pulls straight up. Please give me the table of the level pulls (my_pulls.csv) as well.")
        dr = [f for f in F["small"] if M.kind(open(f, encoding="utf-8-sig").read()) == "drill"]; more = [r for f in dr for r in M.table(open(f, encoding="utf-8-sig").read())[1]]      # drill tries on paper join the ones on the phone
        r_kit = ""
        for f in F["kit"]:
            r = run_kit(f, o.out and os.path.join(o.out, "other_tests"), o.into_report, drill=more); joined = more and r["has_drill"]; F["small"] = [x for x in F["small"] if not (joined and x in dr)]; r["fake"] = r["fake"] or bool(joined) and any(map(made, dr)); r_kit += r["text"]; print(r["text"]); print("\nAll numbers of this file: " + glob.glob(os.path.join(r["out"], "*RESULTS.md"))[0] + "\n"); done.append((r["small"], r["fake"]))
        for f in F["sand"] + F["small"]:
            try: done.append((M.sand(f) if f in F["sand"] else M.from_paper(open(f, encoding="utf-8-sig").read(), kit_program()), made(f)))
            except M.Bad as e: raise Stop(f"{os.path.basename(f)}: {e}")
        if any(q for q, _ in done):
            t, page = say_small(done, o.out or os.path.join(os.path.dirname(os.path.abspath(o.files[0])), "small_tests_ready")); print(t); print("\nOpen this: " + page + "\n")
        if F["kit"] and not F["level"]: print("The garden pulls with sticks and screws are not in this file. They are typed into the other page, ENTER_PULLS.html: save its table and give it to me too.")
        if F["level"]: r = run(F["level"], up, o.out, o.into_report, two=o.day_two_from, ground=o.ground); print(r["text"]); print("\nOpen this: " + glob.glob(os.path.join(r["out"], "*RESULT.html"))[0])
    except Stop as e: sys.exit(str(e))
    except FileNotFoundError as e: sys.exit(f"I cannot find the file {e.filename}.")
    if o.into_report and (F["sand"] or F["small"]): print("The small tests from paper and the sand day have no line in the report's tables. Their sentences stand only on the page above.")
    if o.into_report and F["kit"] and "Lines filled in table 11.4: none" in r_kit: print("Nothing was written into table 11.4 of the report: it has no line for these tests. python3 scripts/after_a_test.py FILE writes them into the report.")
    if o.into_report and (F["kit"] and "Lines filled in table 11.4: none" not in r_kit or F["level"]): print("The numbers stand in docs/report/GrappStar_Report.md now, before Appendix D. Make its PDF: python docs/report/make_report.py --pdf-only")
if __name__ == "__main__": main()
