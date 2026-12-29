"""Everything that the webcam evening gave, on one screen: one photo of it, or this text, is what the chat needs.   python3 -m smart_rover result

It reads the tables of the last evening in ~/eye_test and changes nothing in them. A file NOTE.txt beside them (what went wrong, one line each) is shown too. The same text goes into ~/eye_test/RESULT_day.txt. No name and no folder of a person stands in it."""
import csv
import os

from . import eye_read, slip_read

FOLDER = "~/eye_test"


def tables(files):
    for f in files:
        try:
            with open(f, encoding="utf-8-sig", newline="") as h:
                yield [r for r in csv.DictReader(x for x in h if x.strip() and not x.startswith("#"))]
        except (OSError, UnicodeDecodeError) as e:
            print("I cannot read %s, it is left out (%s)." % (f, type(e).__name__), flush=True)
            continue


def text(folder=FOLDER):
    """(lines, day) or ([], "")"""
    out, day = [], ""
    for name, mod, unit in (("RULER, start.py ruler: how far did the webcam see 30 cm?", eye_read, "round"), ("SLIP, start.py slip: did it notice that nothing comes any more?", slip_read, "round")):
        files = mod.newest(folder)
        if not files:
            out += [name, "  nothing yet", ""]
            continue
        rows = [r for t in tables(files) for r in t]
        day = max([day] + [r.get("day") or "" for r in rows])
        out.append(name + "   " + (rows[0].get("day") or "" if rows else ""))
        try:
            one, more = mod.words(mod.check(rows))
            out += ["  " + s for s in [one] + more[:-1]]                         # the last sentence says what must not be claimed: it stands once, below
        except (mod.Bad, KeyError) as e:
            out.append("  " + (str(e) if isinstance(e, mod.Bad) else "a table is not whole"))
        by = {}
        for r in rows:                                                          # every number, also those that do not count
            n = "%s%s" % (r.get("came_cm") or "?", "" if (r.get("counts") or "yes") != "no" else " (does not count)")
            if mod is slip_read:
                n += " cm, STUCK " + ("never" if not r.get("first_stuck_turn") else "at click %.0f" % (4 * float(r["first_stuck_turn"])) if r.get("hand") == "yes" else "at turn " + r["first_stuck_turn"]) + ", saw %s %%" % (r.get("saw_percent") or "?")
            elif float(r.get("saw_percent") or 100) < 100:
                n += " (saw %s %%)" % r["saw_percent"]
            by.setdefault("practice" if r.get("round") == "0" else "by hand" if r.get("hand") == "yes" else "round " + (r.get("round") or "?"), []).append(n)
        for k in sorted(by):
            out.append("  all of %s: %s" % (k, ("; " if mod is slip_read else "  ").join(by[k])))
        out += ["  files: " + " ".join(os.path.basename(f) for f in files), ""]
    if not day:
        return [], ""
    try:
        with open(os.path.join(os.path.expanduser(folder), "NOTE.txt"), encoding="utf-8") as f:
            n = [x.strip()[:200] for x in f if x.strip()][:12]
        if n:
            out += ["NOTES"] + ["  " + x for x in n] + [""]
    except FileNotFoundError:
        pass                                             # no notes is normal
    except (OSError, UnicodeDecodeError) as e:
        print("I cannot read NOTE.txt, the notes are left out (%s)." % type(e).__name__, flush=True)
    return out + ["Measured on a table with one webcam. It does not say that it saves a rover."], day


def main(argv=()):
    lines, day = text()
    if not lines:
        print("There is no table yet in the folder eye_test. First: start.py ruler, then start.py slip --hand.")
        return 2
    t = "\n".join(["WEBCAM EVENING " + day, ""] + lines)
    print(t)
    try:
        f = os.path.join(FOLDER, "RESULT_%s.txt" % day)
        with open(os.path.expanduser(f), "w", encoding="utf-8") as o:
            o.write(t + "\n")
        print("\nFor the chat: take one photo of this window, all of it, and send it. The same text is in " + f)
    except OSError:
        print("\nFor the chat: take one photo of this window, all of it, and send it.")
    return 0
