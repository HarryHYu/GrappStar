"""Reads the table of the sheet SLIP_EVENING and says what came out.   python3 -m smart_rover slip --read [FILE]

Needs only Python itself: check(rows), words(rows) = (the one sentence, more sentences), guesses(rows) = {id: (value, tries)}. The rules stood here on 24 December 2026, before the first run.
A column ruler_cm may be typed in from the paper: how far the cart came by the ruler."""
import csv
import glob
import os
import re
import statistics as st

NEED, STUCK = 3, 70
EARLY, SAW = 3.5, 80                                       # by hand: turns (of 4 clicks) before which the hand still pushes; percent of the time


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


def check(rows):
    if not rows or not {"round", "wheel_cm", "came_cm", "slip_percent", "counts"} <= set(rows[0]):
        raise Bad("This is not a table of the slip evening: the columns round, wheel_cm, came_cm, slip_percent and counts are missing.")
    out = []
    for i, r in enumerate(rows, 1):
        if (r["counts"] or "yes").strip().lower() == "no" or not (r["came_cm"] or "").strip():
            continue
        try:
            q = dict(round=r["round"].strip(), wheel=num(r["wheel_cm"], 0, 1000, "the way of the wheel"), cm=num(r["came_cm"], -100, 200, "the way of the cart"), slip=num(r["slip_percent"], -200, 300, "the slip"), stuck=bool((r.get("first_stuck_turn") or "").strip()), turn=num(r.get("first_stuck_turn") or 0, 0, 100, "the turn"), saw=num(r.get("saw_percent") or 100, 0, 100, "saw"), hand=(r.get("hand") or "") == "yes", ruler=num(r["ruler_cm"], 0, 200, "the ruler") if r.get("ruler_cm") else None)
        except Bad as e:
            raise Bad(str(e) % ("Run %d" % i))
        except ValueError:
            raise Bad("Run %d: a number is no number. Look at the paper again." % i)
        if q["round"] not in ("1", "2", "3", "4"):
            raise Bad("Run %d: round %s does not exist. There are 1 to 4." % (i, q["round"]))
        if q["wheel"] <= 0:
            raise Bad("Run %d: a wheel that turned 0 cm cannot be. Look at the paper again." % i)
        out.append(q)
    return out


def of(rows, k):
    return [q for q in rows if q["round"] == k]


def good(q):
    """by hand: STUCK came, not while the hand still pushed (14 clicks), and the camera saw the ground"""
    return q["stuck"] and q["turn"] >= EARLY and q["saw"] >= SAW


def by_hand(rows):
    """the 15 minutes with the books (slip --hand): the best sentence is the plain count, of ALL runs"""
    q = [x for x in rows if x["hand"]]
    n, k = len(q), sum(map(good, q))
    one = "By hand with the books: the program said STUCK in time in %d of %d runs." % (k, n) + ("" if n >= NEED else " Not finished: 3 runs are needed.")
    more = ["The camera saw the books come %s cm (about 30 were pushed)." % ", ".join("%.0f" % x["cm"] for x in q)]
    t = [4 * x["turn"] - 16 for x in q if good(x)]
    if t:
        more.append("STUCK came about %s clicks after line 2 (one click is one second)." % ", ".join("%.0f" % x for x in t))
    for w, m in ((sum(x["stuck"] and x["turn"] < EARLY for x in q), "came while the hand still pushed"), (sum(not x["stuck"] for x in q), "did not come"), (sum(x["saw"] < SAW for x in q), "is not sure: the camera did not see the ground (more light)")):
        if w:
            more.append("In %d of %d runs STUCK %s." % (w, n, m))
    more.append("The clicks pretended to be the wheel. This shows that the eye sees a stop, not that it saves a rover.")
    return one, more


def words(rows):
    if any(x["hand"] for x in rows) and not [x for x in rows if x["round"] in "123"]:
        return by_hand(rows)
    a, b, c = (of(rows, k) for k in "123")
    if len(a) < NEED or len(b) < NEED:
        one = "Not finished: %d of 3 free runs and %d of 3 against the stop." % (min(3, len(a)), min(3, len(b)))
    else:
        one = ("The wheel turned and the cart was held: the program said STUCK in %d of %d runs. With a free way it said STUCK in %d of %d, and saw %.0f %% slip in the middle."
               % (sum(q["stuck"] for q in b), len(b), sum(q["stuck"] for q in a), len(a), st.median([q["slip"] for q in a])))
    more = []
    if c:
        more.append("Stopped on the way: STUCK in %d of %d runs, the cart came %s cm by camera." % (sum(q["stuck"] for q in c), len(c), ", ".join("%.0f" % q["cm"] for q in c)))
    d = [abs(q["cm"] - q["ruler"]) for q in a + c if q["ruler"] is not None]
    more.append("Camera and ruler differ by at most %.1f cm in %d runs." % (max(d), len(d)) if d else "The numbers of the ruler stand only on the paper: send a photo.")
    more.append("Here the program was told how far the wheel turned, on a flat table in good light. This does not say that it saves a rover.")
    return one, more


def guesses(rows):
    o, (a, b, c) = {}, (of(rows, k) for k in "123")
    if len(a) >= NEED:
        o["SLIP-free"] = (round(st.median([q["slip"] for q in a]), 1), len(a))
    if len(b) >= NEED:
        o["SLIP-held"] = (sum(q["stuck"] for q in b[:3]), 3)
    d = [abs(q["cm"] - q["ruler"]) for q in a + c if q["ruler"] is not None]
    if len(d) >= 6:
        o["SLIP-ruler"] = (round(max(d), 1), len(d))
    return o


def newest(folder="~/eye_test"):
    f = sorted(glob.glob(os.path.join(os.path.expanduser(folder), "slip_????-??-??_*.csv")))
    return [x for x in f if os.path.basename(x)[:15] == os.path.basename(f[-1])[:15]]


def main(files):
    files, rows = files or newest(), []
    if not files:
        print("There is no table yet in the folder eye_test. First the runs.")
        return 2
    try:
        for fn in files:
            with open(fn, encoding="utf-8-sig", newline="") as f:
                rows += check(list(csv.DictReader(x for x in f if x.strip() and not x.startswith("#"))))
        one, more = words(rows)
    except (Bad, OSError, KeyError, UnicodeDecodeError) as e:
        print(e if isinstance(e, Bad) else "I can't read %s. Look at its name." % fn)
        return 2
    print(one)
    for s in more:
        print("- " + s)
    if guesses(rows):
        print("\nFor docs/report/predictions/measured.csv:")
        for k, (v, n) in guesses(rows).items():
            print("%s,%g,%d,SLIP_EVENING" % (k, v, n))
    return 0


if __name__ == "__main__":
    import sys
    sys.exit(main(sys.argv[1:]))
