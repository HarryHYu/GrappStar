#!/usr/bin/env python3
"""Reads the numbers of the sled tests and gives one picture and one sentence.

    python3 testkit/sled/sled.py my_day.csv                 writes my_day.png beside it and prints the sentence
    python3 testkit/sled/sled.py my_day.csv --ground sand   only this ground (needed when the file holds more than one)

Start from template.csv. One line is one try. Point or comma, comma or semicolon: all work. The file is never changed.

test      what the line is                              what must be filled in
needs     sled pulled by hand with the scale            kg_total, scale_kg (while it moves slowly)
winch     the winch pulls the box                       scale_kg, and metres and seconds if timed
anchor    the dart is pulled until it moves             scale_kg (highest), result: slipped, or held (stopped before it moved)
tips      the rear end just lifts                       scale_kg
free      the whole thing                               kg_total, result: free, slipped, tipped or stuck; scale_kg if a scale was in the rope
left_out  yes = do not count this line (write why in the note)"""
import argparse
import csv
import os
import statistics as st
import sys

G = 9.81
TESTS = ("needs", "winch", "anchor", "tips", "free")
RESULTS = dict(anchor=("slipped", "held"), free=("free", "slipped", "tipped", "stuck"))
NAMES = dict(needs="the sled needs", winch="the winch pulled", anchor="the anchor held", tips="it tips at", free="whole thing, highest pull")
LIMIT_N = 40.0


def num(s, line, col):
    s = (s or "").strip()
    if not s:
        return None
    try:
        v = float(s.replace(",", "."))
    except ValueError:
        raise ValueError(f"line {line}: '{s}' in {col} is not a number")
    if not 0 <= v < 1000:
        raise ValueError(f"line {line}: {v} in {col} cannot be right")
    return v


def read(fn):
    with open(fn, encoding="utf-8-sig", newline="") as fh:
        text = fh.read()
    head = text.splitlines()[0] if text.strip() else ""
    rows = []
    rd = csv.DictReader(text.splitlines(), delimiter=";" if head.count(";") > head.count(",") else ",")
    for i, r in enumerate(rd, 2):
        if None in r:
            raise ValueError(f"line {i}: too many columns (a comma in a number? then use ; between the columns)")
        r = {(k or "").strip().lower(): (v or "").strip() for k, v in r.items()}
        if not any(r.values()):
            continue
        t = r.get("test", "").lower()
        if t not in TESTS:
            raise ValueError(f"line {i}: test must be one of {', '.join(TESTS)}, not '{t}'")
        if r.get("left_out", "").lower() in ("yes", "y", "1"):
            if not r.get("note"):
                raise ValueError(f"line {i}: left out, but no reason in the note")
            continue
        q = dict(test=t, ground=r.get("ground", "").lower(), result=r.get("result", "").lower(), line=i, made_up="made up" in " ".join(r.values()).lower())
        for c in ("kg_total", "slope_deg", "scale_kg", "metres", "seconds"):
            q[c] = num(r.get(c), i, c)
        if t in RESULTS and q["result"] not in RESULTS[t]:
            raise ValueError(f"line {i}: result must be one of {', '.join(RESULTS[t])}")
        if t != "free" and q["scale_kg"] is None:
            raise ValueError(f"line {i}: scale_kg is empty")
        if t in ("needs", "free") and not q["kg_total"]:
            raise ValueError(f"line {i}: kg_total is empty")
        if q["seconds"] == 0:
            raise ValueError(f"line {i}: 0 seconds cannot be right")
        q["n"] = None if q["scale_kg"] is None else q["scale_kg"] * G
        q["cm_s"] = 100 * q["metres"] / q["seconds"] if q["metres"] and q["seconds"] else None
        rows.append(q)
    if not rows:
        raise ValueError("no line with numbers in the file")
    return rows


def results(rows):
    """middle values. The heaviest load that was pulled by hand counts for 'needs'."""
    R = dict(made_up=any(q["made_up"] for q in rows), count={t: sum(q["test"] == t for q in rows) for t in TESTS})
    nd = [q for q in rows if q["test"] == "needs"]
    R["needs"] = R["kg"] = R["slope"] = R["part"] = None
    if nd:
        key = max((q["slope_deg"] or 0, q["kg_total"]) for q in nd)           # the hardest case: steepest, then heaviest
        s = [q for q in nd if (q["slope_deg"] or 0, q["kg_total"]) == key]
        R["slope"], R["kg"] = key; R["needs"] = st.median(q["n"] for q in s)
        flat = [q["n"] / (q["kg_total"] * G) for q in nd if not q["slope_deg"]]
        R["part"] = st.median(flat) if flat else None                          # pull on the level as a part of the weight
    an = [q for q in rows if q["test"] == "anchor"]
    R["anchor"] = st.median(q["n"] for q in an) if an else None
    R["anchor_low"] = min(q["n"] for q in an) if an else None
    R["anchor_at_least"] = bool(an) and sum(q["result"] == "held" for q in an) * 2 >= len(an)        # the middle try did not slip: "at least"
    tp = [q["n"] for q in rows if q["test"] == "tips"]
    R["tips"] = min(tp) if tp else None
    wi = [q for q in rows if q["test"] == "winch"]
    R["winch"] = max(q["n"] for q in wi) if wi else None
    v = [q["cm_s"] for q in wi if q["cm_s"]]
    R["cm_s"] = st.median(v) if v else None
    R["free"] = {k: sum(q["test"] == "free" and q["result"] == k for q in rows) for k in RESULTS["free"]}
    return R


def sentence(R, ground=""):
    n = lambda v: f"{v:.0f} N ({v / G:.1f} kg)"
    where = f"On {ground} " if ground else "Here "
    tail, runs = "", sum(R["free"].values())
    if runs:
        tail = f"; tried for real, it came free {R['free']['free']} of {runs} times"
    if R["needs"] is None or R["anchor"] is None:
        have = [f"{NAMES[t]} {n(R[t])}" for t in ("needs", "anchor", "winch", "tips") if R.get(t) is not None]
        lack = [w for t, w in (("needs", "the pull the sled needs"), ("anchor", "what the anchor holds")) if R[t] is None]
        s = where + (", ".join(have) if have else "only whole runs were tried") + f"; still missing: {' and '.join(lack)}"
    else:
        can = {"the anchor lets go": R["anchor_low"]}
        if R["tips"] is not None:
            can["it gets close to tipping (two thirds of the tipping pull)"] = R["tips"] * 2 / 3
        can[f"the program's limit of {LIMIT_N:.0f} N stops it"] = LIMIT_N
        if R["winch"] is not None and R["winch"] < LIMIT_N:
            can["the winch has only been tried up to there"] = R["winch"]
        why = min(can, key=can.get)
        slope = f" on a slope of {R['slope']:.0f} degrees" if R["slope"] else ""
        s = (f"{where}the sled of {R['kg']:g} kg needs {n(R['needs'])}{slope} and the anchor held {'at least ' if R['anchor_at_least'] else ''}{n(R['anchor'])} "
             f"(worst try {n(R['anchor_low'])}), so ")
        if R["needs"] <= 0.8 * can[why]:
            s += f"it should come free: the first thing in the way is that {why} at {n(can[why])}"
        elif R["needs"] <= can[why]:
            s += f"it is too close to call: {why} at {n(can[why])}"
        else:
            s += f"it should NOT come free: {why} at {n(can[why])}"
        if R["tips"] is None:
            s += " (tipping was not tested)"
    s += tail + "."
    return ("MADE UP DATA, NOT A RESULT. " if R["made_up"] else "") + s


def chart(rows, R, fn, title):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib import font_manager as fm
    has = {f.name for f in fm.fontManager.ttflist}
    plt.rcParams["font.family"] = next((f for f in ("Arial", "Liberation Sans") if f in has), "DejaVu Sans")
    have = [t for t in TESTS if any(q["test"] == t and q["n"] is not None for q in rows)]
    if not have:
        raise ValueError("no pull in the file, nothing to draw")
    fig, ax = plt.subplots(figsize=(8, 1.5 + 0.72 * len(have)), dpi=160)
    top = max([LIMIT_N] + [q["n"] for q in rows if q["n"] is not None]) * 1.22
    mid = dict(needs=R["needs"], anchor=R["anchor"], winch=R["winch"], tips=R["tips"], free=None)
    word = dict(needs="middle", anchor="middle", winch="highest", tips="lowest")
    for i, t in enumerate(have):
        y = len(have) - 1 - i
        s = [q for q in rows if q["test"] == t and q["n"] is not None]
        if t == "needs":
            s = [q for q in s if (q["slope_deg"] or 0, q["kg_total"]) == (R["slope"], R["kg"])]
        for k, q in enumerate(s):
            dy = (k - (len(s) - 1) / 2) * min(0.1, 0.42 / max(1, len(s)))
            open_ = t == "anchor" and q["result"] == "held" or t == "free" and q["result"] != "free"
            ax.plot(q["n"], y + dy, "o", ms=8, mfc="white" if open_ else "#2a78d6", mec="#2a78d6", mew=1.6, clip_on=False, zorder=3)
        if mid[t] is not None:
            ax.plot([mid[t]] * 2, [y - 0.33, y + 0.33], color="black", lw=2, zorder=4)
            ax.text(top, y, f"{word[t]} {mid[t]:.0f} N", va="center", ha="right", fontsize=10, color="black")
    ax.axvline(LIMIT_N, color="#777777", lw=1.2, ls=(0, (4, 3)), zorder=1)
    ax.text(LIMIT_N, len(have) - 0.42, "limit in the program, 40 N", ha="center", va="bottom", fontsize=9, color="black")
    lab = {t: NAMES[t] for t in have}
    if "needs" in lab: lab["needs"] += f"\n({R['kg']:g} kg" + (f", {R['slope']:.0f} degrees)" if R["slope"] else ", level)")
    if "anchor" in lab: lab["anchor"] += "\n(open dot: at least)"
    if "free" in lab: lab["free"] += "\n(open dot: did not come free)"
    ax.set_yticks([len(have) - 1 - i for i in range(len(have))], [lab[t] for t in have], fontsize=10)
    ax.set_ylim(-0.55, len(have) - 0.45); ax.set_xlim(0, top)
    ax.set_xlabel("pull in newton (10 N is about 1 kg on the scale)", fontsize=10)
    ax.grid(axis="x", color="#e4e4e4", lw=0.8); ax.set_axisbelow(True)
    for k in ("top", "right", "left"): ax.spines[k].set_visible(False)
    ax.tick_params(axis="y", length=0)
    fig.suptitle(title, x=0.02, ha="left", fontsize=12, fontweight="bold")
    if R["made_up"]:
        ax.text(0.5, 0.5, "MADE UP DATA", transform=ax.transAxes, fontsize=34, color="#c8c8c8", ha="center", va="center", rotation=12, zorder=0, fontweight="bold")
    fig.tight_layout(); fig.savefig(fn); plt.close(fig)
    if R["made_up"] and str(fn).lower().endswith(".png"): __import__("sys").path.insert(0, __import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)), "..")); from stamp import stamp; stamp(str(fn), "MADE UP")


def main(argv=None):
    a = argparse.ArgumentParser(description="One picture and one sentence out of the sled tests.")
    a.add_argument("csv"); a.add_argument("--ground"); a.add_argument("--out")
    a = a.parse_args(argv)
    try:
        rows = read(a.csv)
        grounds = sorted({q["ground"] for q in rows if q["ground"] and q["test"] != "winch"})
        if a.ground:
            g = a.ground.lower()
            if g not in grounds: raise ValueError(f"no such ground in the file: {g}. There is: {', '.join(grounds)}")
        elif len(grounds) > 1:
            raise ValueError("more than one ground in the file, choose one with --ground: " + ", ".join(grounds))
        else:
            g = grounds[0] if grounds else ""
        rows = [q for q in rows if q["test"] == "winch" or q["ground"] in (g, "")]      # the winch is the same on every ground
        R = results(rows); s = sentence(R, g)
        out = a.out or os.path.splitext(a.csv)[0] + ".png"
        chart(rows, R, out, "Sled test" + (f" on {g}" if g else ""))
    except (OSError, ValueError) as e:
        print("Stop:", e, file=sys.stderr); return 1
    print(s); print("Picture:", out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
