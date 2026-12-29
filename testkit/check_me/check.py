"""CHECK ME: reads a filled-in table of one of our tests and says which rows to ask about. Standard library only.
    python check.py my_table.csv
It never says that anybody did something wrong: an odd row is a question, and most questions have a simple answer.
The same rules stand in check.html (the phone page); sim.py measures how often they speak for nothing and what they miss."""
import csv, math, re, sys

NAMES = {"drive_back": "Does the stuck car drive back out?", "tip": "Tow test (tip_test)", "hour": "One hour, ten pulls",
         "fair": "Science fair: anchors in salt", "classroom": "Classroom: which anchor holds most?", "t2": "T2 pull test"}


def kind_of(head):
    h = set(head)
    if {"wheel_mm", "track_mm", "out"} <= h: return "drive_back"
    if {"peak_kg", "anchor"} <= h: return "t2"
    if {"hole", "pull_g"} <= h: return "hour"
    if {"set", "pull_g"} <= h: return "tip"
    if {"evening", "anchor", "grams"} <= h: return "fair"
    if {"anchor", "grams"} <= h: return "classroom"
    return None


def read(text):
    text = text.lstrip("\ufeff")
    first = text.split("\n", 1)[0]
    rows = [r for r in csv.reader(text.splitlines(), delimiter=";" if first.count(";") > first.count(",") else ",") if any(c.strip() for c in r)]
    head = [c.strip().lower() for c in rows[0]] if rows else []
    return head, [{k: (r[i].strip() if i < len(r) else "") for i, k in enumerate(head)} for r in rows[1:]]


def num(s):
    s = (s or "").strip().replace(",", ".")
    return float(s) if re.fullmatch(r"-?(\d+\.?\d*|\.\d+)", s) else None


def median(a):
    s = sorted(a); n = len(s)
    return s[n // 2] if n % 2 else (s[n // 2 - 1] + s[n // 2]) / 2


def show(v):
    return "%g" % v


def check(text):
    """-> (kind, number of rows, [(row or 0 for the whole table, sentence)])"""
    head, R = read(text)
    k = kind_of(head)
    if k is None: return None, len(R), [(0, "I do not know this table. The first line must hold the column names of one of our six tests.")]
    out = []
    say = lambda row, t: out.append((row, t))
    if not R: return k, 0, [(0, "The table has no rows.")]
    column = {"t2": "peak_kg", "hour": "pull_g", "tip": "pull_g", "fair": "grams", "classroom": "grams", "drive_back": None}[k]
    group = {"t2": ("soil_no", "anchor", "leg"), "hour": ("hole",), "tip": ("set",), "fair": ("anchor",), "classroom": ("anchor",), "drive_back": ()}[k]
    G, left = {}, 0
    for i, r in enumerate(R, 1):
        if r.get("left_out", "").lower() == "yes": left += 1; continue
        if k == "drive_back":
            for c, ok in (("wheel_mm", (5, 10, 15, 20, 25)), ("track_mm", (0, 5, 10, 15, 20))):
                if num(r[c]) not in ok: say(i, f"{c} is '{r[c]}'; the sheet knows only {', '.join(map(str, ok))} mm.")
            if r["out"].lower() not in ("yes", "no", "1", "0"): say(i, f"'out' is '{r['out']}', not yes or no.")
            continue
        if k == "t2" and r.get("stopped_by") in ("arms_short", "not_in"): continue
        v = num(r[column])
        if v is None: say(i, f"there is no number in {column}."); continue
        if k == "t2":
            lim, v5 = num(r.get("limit_kg")), num(r.get("peak5_kg"))
            if v > 12 or v <= 0: say(i, f"{show(v)} kg is outside what this test can read (above 0, up to 12).")
            elif lim is not None and v > lim + 1: say(i, f"{show(v)} kg is well over the limit of {show(lim)} kg at which the pull should stop.")
            if v5 is not None and v5 > v + .001: say(i, f"the pull in the first 5 cm ({show(v5)} kg) is higher than the highest of the whole pull ({show(v)} kg).")
        elif v > 5000 or v < 5: say(i, f"{show(v)} g: a kitchen scale of this test reads 5 to 5000 g. Grams or kilos?")
        if v > 0: G.setdefault(tuple(r.get(c, "").lower() for c in group), []).append((i, v))
    if 4 * left > len(R): say(0, f"{left} of {len(R)} rows are marked left out. Ask why.")

    # one row far from the others of its kind
    for key, a in G.items():
        if len(a) < 3: continue
        for i, v in a:
            others = median([w for j, w in a if j != i])
            if max(v / others, others / v) > 2.5: say(i, f"{show(v)} is far from the other rows of the same kind (middle of the others: {show(others)}).")
    # the same number again and again; only round numbers
    for key, a in G.items():
        for v in sorted({v for _, v in a}):
            rows = [i for i, w in a if w == v]
            everywhere = len(rows) == len(a) >= (3 if k != "t2" and v >= 100 else 4)
            most_of_them = k != "t2" and v >= 100 and len(rows) >= 3 and 2 * len(rows) > len(a)      # small numbers repeat by themselves
            if everywhere or most_of_them: say(rows[0], f"the number {show(v)} stands {len(rows)} times in rows of one kind.")
    values = [v for a in G.values() for _, v in a]
    step = .5 if k == "t2" else 10
    if len(values) >= 5 and all(abs(v / step - round(v / step)) < 1e-9 for v in values):
        say(0, f"every number is a round one (steps of {show(step)}). Ask how the scale was read.")
    # climbing or falling all the way through (Mann and Kendall's count, inside each kind)
    s = sum((w > v) - (w < v) for a in G.values() for n, (_, v) in enumerate(a) for _, w in a[n + 1:])
    var = sum(len(a) * (len(a) - 1) * (2 * len(a) + 5) / 18 for a in G.values())
    if len(values) >= 8 and var and abs(s) / math.sqrt(var) > 2.8:
        say(0, f"the numbers {'climb' if s > 0 else 'fall'} as the test goes on. Ask whether something changed: practice, damp, a string that wore.")

    # the order
    col = {"hour": "try", "tip": "try", "fair": "pull", "classroom": "try", "drive_back": "try", "t2": "nr"}[k]
    seen = {}
    for i, r in enumerate(R, 1):
        n = num(r.get(col))
        if n is None: continue
        key = tuple(r.get(c, "").lower() for c in group) + ((r.get("date", ""),) if k == "t2" else ((r.get("evening", ""),) if k == "fair" and num(r.get("pull")) == 1 else ()))
        key = key if k == "t2" else "all"
        if key in seen and n <= seen[key] and not (k == "fair" and n == 1): say(i, f"{col} {show(n)} comes after {col} {show(seen[key])}. Were rows moved or typed twice?")
        seen[key] = n
    if k in ("hour", "drive_back") and len(R) != 10: say(0, f"the plan has 10 rows, the table has {len(R)}.")
    if k == "hour" and len(R) == 10:
        holes = [r["hole"].lower() for r in R]
        if holes.count("low") != 5: say(0, f"the plan has 5 low and 5 high pulls; here {holes.count('low')} are low.")
        elif len(set(holes[:5])) == 1: say(0, "all five pulls of one hole came first. Was the drawn order followed?")
    if k == "fair":
        block, evening = [], None
        for i, r in enumerate(R, 1):
            if r["evening"] != evening: block, evening = [], r["evening"]
            a = r["anchor"].upper()
            if a == "H": continue
            if a in block: say(i, f"anchor {a} comes twice in one round of four. Were the slips drawn?")
            block = [] if len(block) == 3 else block + [a]
    if k == "classroom":
        a = [r["anchor"].lower() for r in R]
        for i in range(2, len(a)):
            if a[i] == a[i - 1] == a[i - 2]: say(i + 1, "one anchor three times in a row; the sheet says take them in turn.")

    # times of day, if the table has them; the same film twice
    last, films = None, {}
    for i, r in enumerate(R, 1):
        m = re.fullmatch(r"(\d\d?):(\d\d)(?::(\d\d))?", r.get("time", ""))
        if m:
            t = 3600 * int(m[1]) + 60 * int(m[2]) + int(m[3] or 0)
            if last is not None and t - last[1] < 45: say(i, f"its time ({r['time']}) is less than 45 s after row {last[0]}, or before it. Can two tries overlap?")
            last = (i, t)
        f = r.get("film", "").lower()
        if f:
            if f in films: say(i, f"the same film name as row {films[f]}.")
            films[f] = i
    return k, len(R), out


def report(text):
    k, n, found = check(text)
    lines = [f"{NAMES[k]}: {n} rows." if k else "Unknown table."]
    for row, t in sorted(found, key=lambda x: x[0]):
        lines.append(f"Ask about row {row}: {t}" if row else f"Ask about the whole table: {t}")
    if not found: lines.append("Nothing to ask about. That does not prove the numbers are right; to know more, repeat some rows (REPEAT.md).")
    return "\n".join(lines)


if __name__ == "__main__":
    if len(sys.argv) != 2: raise SystemExit(__doc__)
    print(report(open(sys.argv[1], encoding="utf-8-sig").read()))
