"""Reads the table of the sheet EYE_TEST and says what came out, in plain sentences.   python3 -m smart_rover ruler --read [FILE]

Needs only Python itself, so that other programs can use it (scripts/after_a_test.py): words(rows), guesses(rows), the rules stand here and on the sheet.
The rules were written down on 24 December 2026, before the first push."""
import csv
import glob
import os
import re
import statistics as st

NAMES = {"1": "pattern, 5 s", "2": "pattern, 10 s", "3": "pattern, 20 s", "4": "only the monitor's light", "5": "not touched", "6": "plain cloth", "7": "bare table", "8": "carpet"}
NEED = {"1": 5, "2": 3, "3": 3, "4": 3, "5": 2, "6": 3, "7": 3, "8": 3}
GOOD = 3.0                                               # cm. Round 1: right is 27 to 33 cm. All others: as good as round 1 is not more than 3 cm from its middle push
SAW = 80                                                 # percent of the time


class Bad(Exception):
    """one sentence that says what is wrong with the table"""


def num(t, lo, hi, what="that number"):
    """the number as it was typed, a comma is a point. The limits stand in docs/next_version/anchor_tests/limits.json too, a test there holds both together"""
    t = str(t).strip().replace(",", ".")
    if not re.fullmatch(r"[+-]?(\d*\.?\d+|\d+\.)", t):
        raise ValueError
    if not lo <= float(t) <= hi:
        raise Bad("%%s: %s cannot be, %s lies between %g and %g. Look at the paper again." % (t, what, lo, hi))
    return float(t)


def read(fn):
    with open(fn, encoding="utf-8-sig", newline="") as f:
        t = f.read()
    rows = list(csv.DictReader(line for line in t.splitlines() if line.strip() and not line.startswith("#")))
    return check(rows)


def check(rows):
    if not rows or not {"round", "came_cm", "counts"} <= set(rows[0]):
        raise Bad("This is not a table of the camera ruler: the columns round, came_cm and counts are missing.")
    out = []
    for i, r in enumerate(rows, 1):
        if (r["counts"] or "yes").strip().lower() == "no" or not (r["came_cm"] or "").strip():
            continue
        try:
            q = dict(round=r["round"].strip(), cm=num(r["came_cm"], -100, 200, "the centimetres"), saw=num(r.get("saw_percent") or 100, 0, 100, "the share it saw"), word=(r.get("word") or "").strip().upper(), light=num(r["light"], 0, 255, "the light") if r.get("light") else None,
                     s=num(r["seconds"], .5, 120, "the seconds") if r.get("seconds") else None)
        except Bad as e:
            raise Bad(str(e) % ("Push %d" % i))
        except ValueError:
            raise Bad("Push %d: a number is no number. Look at the paper again." % i)
        if q["round"] not in NAMES:
            raise Bad("Push %d: round %s does not exist. There are 1 to 8." % (i, q["round"]))
        if (r.get("true_cm") or "30").strip() not in ("30", "0"):
            raise Bad("These are pushes of %s cm. This rule is only for the page with 30 cm." % r["true_cm"].strip())
        out.append(q)
    return out


def right(q, ref=30.0):
    return abs(q["cm"] - ref) <= GOOD and q["saw"] >= SAW


def of(rows, k):
    return [q for q in rows if q["round"] == k]


def words(rows):
    """(the one sentence, more sentences)"""
    a = of(rows, "1")
    if len(a) < NEED["1"]:
        return "Round 1 is not finished: %d of 5 pushes. Without it the other rounds say nothing." % len(a), []
    c = [q["cm"] for q in a]
    n = sum(map(right, a))
    one = "The ruler said 30 cm, the webcam said %.1f cm (middle of %d pushes, %.1f to %.1f); %d of %d were right to 3 cm." % (st.median(c), len(c), min(c), max(c), n, len(c))
    more, ref = [], st.median([q["cm"] for q in a])
    for k in "234678":
        q = of(rows, k)
        if q:
            t = "Round %s, %s: %d of %d as good as round 1 (to 3 cm), middle %.1f cm" % (k, NAMES[k], sum(right(x, ref) for x in q), len(q), st.median([x["cm"] for x in q]))
            if k in "23":
                t += ", said STUCK in %d of %d although the camera moved" % (sum(x["word"] == "STUCK" for x in q), len(q))
            if k == "4" and all(x["light"] is not None for x in q):
                t += ", light %.0f of 255" % st.median([x["light"] for x in q])
            more.append(t + (". Not finished." if len(q) < NEED[k] else "."))
    q = of(rows, "5")
    if q:
        more.append("Not touched for 10 s: it said %s cm." % " and ".join("%.1f" % (x["cm"] + 0) for x in q))
    low = sum(q["saw"] < SAW for q in a)
    more.append("Round 1: it saw the ground at least 80 % of the time in " + ("every push." if not low else "%d of %d pushes." % (len(a) - low, len(a))))
    more.append("This says what the camera sees on a table. It does not say that it notices a stuck rover: on 8 real recordings of a big robot the webcam alone noticed none in time.")
    return one, more


def guesses(rows):
    """{id in predictions.csv: (value, tries)}, only for rounds that are finished"""
    o, a = {}, of(rows, "1")
    if len(a) < NEED["1"]:
        return o                                         # open boxes: nothing goes into the list of guesses yet
    ref = st.median([q["cm"] for q in a])

    def put(id, k, f):
        q = of(rows, k)
        if len(q) >= NEED[k]:
            o["EYE-" + id] = (round(f(q), 1), len(q))
    put("30cm", "1", lambda q: st.median([x["cm"] for x in q]))
    put("spread", "1", lambda q: max(x["cm"] for x in q) - min(x["cm"] for x in q))
    put("10s", "2", lambda q: st.median([x["cm"] for x in q]))
    put("10s-stuck", "2", lambda q: sum(x["word"] == "STUCK" for x in q[:3]))
    put("20s", "3", lambda q: st.median([x["cm"] for x in q]))
    put("20s-stuck", "3", lambda q: sum(x["word"] == "STUCK" for x in q[:3]))
    for id, k in (("cloth", "6"), ("table", "7"), ("carpet", "8"), ("dark", "4")):
        put(id, k, lambda q: sum(right(x, ref) for x in q[:3]))
    put("still", "5", lambda q: max(abs(x["cm"]) for x in q))
    return o


def newest(folder="~/eye_test"):
    """all tables of the last day"""
    f = sorted(glob.glob(os.path.join(os.path.expanduser(folder), "eye_????-??-??_*.csv")))
    return [x for x in f if os.path.basename(x)[:14] == os.path.basename(f[-1])[:14]]


EMPTY = ("# Typed from a photo of the page EYE_TEST. day like 2026-12-26. word: STUCK where an S stands behind the number, else empty. light: only round 4. A box nobody can read stays empty\n"
         "day,clock,push,round,true_cm,came_cm,seconds,saw_percent,word,light,counts\n" + "".join("%s,,%d,%s,%s,,,,,,yes\n" % ("", i, k, "0" if k == "5" else "30") for i, k in enumerate([k for k in NAMES for _ in range(NEED[k])], 1)))


def main(files):
    rows = []
    if files == ["--empty"]:
        print(EMPTY, end="")
        return 0
    files = files or newest()
    if not files:
        print("There is no table yet in the folder eye_test. First the pushes.")
        return 2
    try:
        for fn in files:
            rows += read(fn)
        one, more = words(rows)
    except (Bad, OSError, KeyError, UnicodeDecodeError) as e:
        print(e if isinstance(e, Bad) else "I can't read %s. Look at its name." % fn)
        return 2
    print(one)
    for s in more:
        print("- " + s)
    g = guesses(rows)
    if g:
        print("\nFor docs/report/predictions/measured.csv:")
        for k, (v, n) in g.items():
            print("%s,%g,%d,EYE_TEST" % (k, v, n))
    return 0


if __name__ == "__main__":                                # without a camera, without OpenCV: python3 eye_read.py --empty > typed.csv, fill in, python3 eye_read.py typed.csv
    import sys
    sys.exit(main(sys.argv[1:]))
