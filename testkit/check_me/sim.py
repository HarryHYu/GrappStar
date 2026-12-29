"""How often does check.py ask for nothing, and which typing slips does it find? All tables here are MADE UP.
    python sim.py          -> 100 clean and 4 x 100 slipped tables for each of six tests, written to sim.txt"""
import math, os, random, sys
import check as C


def table(head, rows):
    return "\n".join([head] + [",".join(str(c) for c in r) for r in rows]) + "\n"


def clock(r, n, gap):
    t, a = 17 * 3600, []
    for _ in range(n):
        t += int(gap * r.uniform(.8, 1.8)); a.append("%02d:%02d:%02d" % (t // 3600, t // 60 % 60, t % 60))
    return a


def make(kind, r, spread):
    """-> (head, rows, index of the measured column, order column index): one honest student, hands that scatter by `spread`"""
    g = lambda mid: round(mid * math.exp(r.gauss(0, spread)))
    if kind == "hour":
        holes = ["low"] * 5 + ["high"] * 5; r.shuffle(holes)
        while len(set(holes[:5])) == 1: r.shuffle(holes)
        car = r.uniform(150, 450); h = {"low": 3, "high": 12}
        return "try,hole,h_cm,car_g,balance_cm,pull_g,note", [[i + 1, k, h[k], round(car), "", g(car * 6 / h[k]), ""] for i, k in enumerate(holes)], 5
    if kind == "tip":
        car = r.uniform(150, 450); n, rows = 0, []
        for name, h, m, a in (("h3", 3, car, 6), ("h6", 6, car, 6), ("h12", 12, car, 6), ("front", 6, car + 100, 7.5), ("rear", 6, car + 100, 4.5)):
            for _ in range(3): n += 1; rows.append([n, name, h, g(m * a / h)])
        return "try,set,h_cm,pull_g", rows, 3
    if kind == "fair":
        mid = {a: v * math.exp(r.gauss(0, .2)) + 8 for a, v in zip("ABCD", (19, 36, 56, 85))}; rows = []
        for ev in (1, 2):
            n = 0
            for rnd in range(6):
                for a in r.sample("ABCD", 4):
                    n += 1; rows.append([n, ev, a, g(mid[a]), ""])
                    if n in (8, 17, 26): n += 1; rows.append([n, ev, "H", g(13), ""])
        return "pull,evening,anchor,grams,note", rows, 3
    if kind == "classroom":
        mid = {"plate": r.uniform(60, 120), "screw": r.uniform(35, 70), "peg": r.uniform(15, 35)}
        return "try,anchor,grams", [[i + 1, a, g(mid[a])] for i, a in enumerate(["plate", "screw", "peg"] * 3)], 2
    if kind == "drive_back":
        usual = (r.choice((10, 15, 20)), r.choice((0, 5, 10)))
        rows = []
        for i in range(10):
            w, t = usual if r.random() < .6 else (r.choice((5, 10, 15, 20, 25)), r.choice((0, 5, 10, 15, 20)))
            rows.append([i + 1, w, t, "yes" if r.random() < .5 else "no"])
        return "try,wheel_mm,track_mm,out", rows, 1
    rows, n = [], 0
    base = {"dart": r.uniform(1.2, 2.5), "plough": r.uniform(.6, 1.4), "plain": r.uniform(.3, .7)}
    for a in base:
        for nr in range(1, 6):
            v = min(4.0, base[a] * math.exp(r.gauss(0, spread))); n += 1
            v = round(v / .05) * .05
            rows.append(["2027-01-09", 1, a, "on" if a == "dart" else "none", 4, nr, "%.2f" % (round(v * r.uniform(.6, 1) / .05) * .05), "%.2f" % v, "slid", "IMG_%d" % (4100 + n)])
    return "date,soil_no,anchor,leg,limit_kg,nr,peak5_kg,peak_kg,stopped_by,film", rows, 7


KINDS = ("drive_back", "tip", "hour", "fair", "classroom", "t2")
SLIPS = (("ten times (12.0 for 1.20)", "ten"), ("kilos for grams", "unit"), ("the numbers of two rows swapped", "swapv"), ("two whole lines swapped", "swapl"))


def slip(kind, how, r, rows, col):
    rows = [list(x) for x in rows]
    if how == "swapl":
        i, j = r.sample(range(len(rows)), 2); rows[i], rows[j] = rows[j], rows[i]; return rows
    if how == "swapv":
        cols = (1, 2, 3) if kind == "drive_back" else (col,)
        pairs = [(i, j) for i in range(len(rows)) for j in range(i) if any(rows[i][c] != rows[j][c] for c in cols)]
        i, j = r.choice(pairs)
        for c in cols: rows[i][c], rows[j][c] = rows[j][c], rows[i][c]
        return rows
    i = r.choice([i for i, x in enumerate(rows) if float(x[col]) != 0]); v = float(rows[i][col])
    if kind == "drive_back": v = v * 10 if how == "ten" else v / 10          # cm and mm mixed up
    elif kind == "t2": v = v * 10 if how == "ten" else v * 1000              # grams typed where kilos belong
    else: v = v * 10 if how == "ten" else v / 1000
    rows[i][col] = "%g" % v
    return rows


def tables(kind, how, spread, n=100):
    out = []
    for s in range(n):
        r = random.Random(f"{kind} {s} {spread}")
        head, rows, col = make(kind, r, spread)
        if how is not None: rows = slip(kind, how, random.Random(f"{kind} {s} {how}"), rows, col)
        elif s % 2 and kind in ("hour", "classroom", "t2"):                   # half of the clean tables also carry the time of each try
            head += ",time"; rows = [x + [t] for x, t in zip(rows, clock(r, len(rows), 120))]
        out.append(table(head, rows))
    return out


def main():
    o = ["MADE-UP tables, 100 of each. 'Asks' = the program names at least one row or the table.", "",
         "Clean tables, one honest student: how often it asks for nothing (aim: under 5 of 100)",
         f"  {'test':14s}{'hands scatter 8 %':>20s}{'15 %':>8s}{'25 %':>8s}"]
    for k in KINDS:
        o.append(f"  {k:14s}" + "".join(f"{sum(bool(C.check(t)[2]) for t in tables(k, None, s)):>{w}d}" for s, w in ((.08, 20), (.15, 8), (.25, 8))))
    o += ["", "One slip in each table, hands scatter 15 %: how many of 100 it asks about", "  " + f"{'test':14s}" + "".join(f"{n:>33s}" for n, _ in SLIPS)]
    for k in KINDS:
        o.append(f"  {k:14s}" + "".join(f"{sum(bool(C.check(t)[2]) for t in tables(k, how, .15)):>33d}" for _, how in SLIPS))
    text = "\n".join(o) + "\n"
    print(text, end="")
    open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "sim.txt"), "w").write(text)


if __name__ == "__main__":
    main()
