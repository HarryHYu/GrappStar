"""Reads the log, makes two figures and the sentences.    python analyse.py log.csv --most C --counts depth
    --most    which anchor you guessed holds most (A, B, C or D)     --counts  what you guessed counts more: depth or width
Needs only Python. Writes figure1.svg, figure2.svg and result.txt next to the log. The same sums are in analyse.html."""
import sys, os, csv, argparse
NAMES = dict(A="A wide 60x20", B="B middle 40x30", C="C deep 30x40", D="D waist", H="H handle only")
CALCULATED = dict(A=19, B=37, C=56, D=85, H=5)                  # grams, design.py
DEPTH = dict(A=20, B=30, C=40)

def read(path):
    """the pulls in the order of the log: (pull number, evening, anchor, grams)"""
    rows = []
    for row in csv.reader(open(path, encoding="utf-8-sig"), delimiter=","):
        if len(row) < 4 or row[0].strip().startswith(("#", "pull")): continue
        a, g = row[2].strip().upper(), row[3].strip()
        if not g: continue
        if a not in NAMES: raise SystemExit(f"unknown anchor {a!r} in this line: {row}")
        rows.append((int(float(row[0])), row[1].strip(), a, float(g)))
    return rows

def by_anchor(rows):
    got = {k: [] for k in NAMES}
    for _, _, a, g in rows: got[a].append(g)
    return got

def median(v):
    s = sorted(v); n = len(s); return (s[(n - 1) // 2] + s[n // 2]) / 2
def pc(v): return int(100 * v + 0.5)                  # round halves up, as the page does
def share(x, y):
    """of all pairs (one pull of x, one of y): in how many is x larger; a tie counts half"""
    return sum((a > b) + 0.5 * (a == b) for a in x for b in y) / (len(x) * len(y))

def verdicts(got, most, counts):
    out = []
    few = [k for k in "ABCD" if len(got[k]) < 8]
    if few: return [f"OPEN: fewer than 8 pulls for {', '.join(few)}. Nothing can be said yet."]
    others = [k for k in "ABCD" if k != most]; s = {k: share(got[most], got[k]) for k in others}
    pairs = ", ".join(f"beats {k} in {pc(v)} % of pairs" for k, v in s.items())
    word = "HOLDS" if all(v >= 0.8 for v in s.values()) else "WRONG" if any(v <= 0.2 for v in s.values()) else "OPEN"
    out.append(f"My guess '{most} holds most' is {word}: {most} {pairs}.")
    c = share(got["C"], got["A"]); seen = "depth" if c >= 0.8 else "width" if c <= 0.2 else None
    word = "OPEN" if seen is None else "HOLDS" if seen == counts else "WRONG"
    out.append(f"My guess '{counts} counts more' is {word}: with the same area, the deep anchor (C) beat the wide one (A) in {pc(c)} % of pairs.")
    if got["H"] and any(median(got[k]) < 2 * median(got["H"]) for k in "ABCD"):
        out.append("Careful: at least one anchor holds less than twice the handle alone. The handle does much of its work.")
    return out

def checks(rows):
    """things that would make a verdict untrustworthy; each is one line"""
    out = []; no = [r[0] for r in rows]; top = max(no, default=0)
    missing = [n for n in range(1, top + 1) if n not in no]; twice = sorted({n for n in no if no.count(n) > 1})
    if missing or twice: out.append(f"Careful: pull numbers missing [{', '.join(map(str, missing))}] or used twice [{', '.join(map(str, twice))}]. Every pull you made stays in the log.")
    seq = [a for _, _, a, _ in rows if a != "H"]
    if any(seq[i] == seq[i + 1] == seq[i + 2] for i in range(len(seq) - 2)): out.append("Careful: one anchor was pulled three times in a row. The order was not drawn by lot: do not trust the verdicts.")
    r = []
    for k in "ABCD":
        a = [g for _, e, x, g in rows if x == k and e == "1"]; b = [g for _, e, x, g in rows if x == k and e == "2"]
        if len(a) >= 3 and len(b) >= 3 and median(a) > 0: r.append(median(b) / median(a))
    if r and not 0.7 <= median(r) <= 1.4: out.append(f"Careful: evening 2 reads {pc(median(r))} % of evening 1. The salt, the card or your way of pulling changed. Say so.")
    got = by_anchor(rows); late = {k: median(v[len(v) // 2:]) / median(v[:len(v) // 2]) for k, v in got.items() if k != "H" and len(v) >= 8 and median(v[:len(v) // 2]) > 0}
    for k, v in late.items():
        if v < 0.6 * median(list(late.values())): out.append(f"Careful: anchor {k} grew much weaker than the others. Look at its card: bent or wet?")
    return out

def svg(w, h, body): return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" font-family="sans-serif" font-size="14"><rect width="{w}" height="{h}" fill="white"/>{body}</svg>'
def text(x, y, t, a="middle", extra=""): return f'<text x="{x:.0f}" y="{y:.0f}" text-anchor="{a}" {extra}>{t}</text>'
def line(x0, y0, x1, y1, w=1, extra=""): return f'<line x1="{x0:.1f}" y1="{y0:.1f}" x2="{x1:.1f}" y2="{y1:.1f}" stroke="black" stroke-width="{w}" {extra}/>'
def axis(top, x0, x1):
    Y = lambda g: 340 - 290 * g / top; b = line(x0, 340, x1, 340) + line(x0, 340, x0, 40) + text(x0, 30, "grams held", "start")
    step = 10 if top <= 60 else 25 if top <= 150 else 50
    for g in range(0, int(top) + 1, step): b += line(x0 - 5, Y(g), x0, Y(g)) + text(x0 - 8, Y(g) + 5, g, "end")
    return Y, b

def figure1(got):
    top = max([1.1 * max(v) for v in got.values() if v] + [10]); Y, b = axis(top, 60, 690)
    for i, k in enumerate("ABCDH"):
        x = 125 + i * 130; b += text(x, 362, NAMES[k])
        for j, g in enumerate(got[k]): b += f'<circle cx="{x - 33 + (j * 13) % 67}" cy="{Y(g):.1f}" r="4" fill="none" stroke="black"/>'
        if got[k]: b += line(x - 45, Y(median(got[k])), x + 45, Y(median(got[k])), 3)
    return svg(720, 390, b + text(375, 384, "every pull is a ring; the thick line is the middle one"))

def figure2(got):
    top = max([1.1 * max(got[k]) for k in "ABC" if got[k]] + [70]); Y, b = axis(top, 60, 690); X = lambda d: 60 + 12 * d
    for d in (0, 10, 20, 30, 40, 50): b += line(X(d), 340, X(d), 345) + text(X(d), 360, d)
    b += text(375, 380, "depth in mm (same area: A, B, C)")
    for k in "ABC":
        x = X(DEPTH[k]); b += f'<path d="M{x - 6} {Y(CALCULATED[k]) - 6:.1f}l12 12m0 -12l-12 12" stroke="black" fill="none"/>'
        if got[k]:
            b += line(x, Y(min(got[k])), x, Y(max(got[k]))) + f'<circle cx="{x}" cy="{Y(median(got[k])):.1f}" r="6" fill="black"/>' + text(x + 10, Y(median(got[k])) + 4, k, "start")
    return svg(720, 390, b + text(690, 40, "dot: my middle one; line: lowest to highest; cross: calculated before", "end"))

def main():
    p = argparse.ArgumentParser(); p.add_argument("log"); p.add_argument("--most", required=True, choices=list("ABCD"), type=str.upper); p.add_argument("--counts", required=True, choices=["depth", "width"], type=str.lower)
    a = p.parse_args(); rows = read(a.log); got = by_anchor(rows); here = os.path.dirname(os.path.abspath(a.log))
    res = [f"{NAMES[k]:16s} pulls {len(v):2d}   middle " + (f"{median(v):.1f} g   lowest {min(v):.1f}   highest {max(v):.1f}" if v else "  -") for k, v in got.items()]
    res += [""] + verdicts(got, a.most, a.counts) + checks(rows)
    print("\n".join(res))
    for name, content in (("figure1.svg", figure1(got)), ("figure2.svg", figure2(got)), ("result.txt", "\n".join(res) + "\n")):
        open(os.path.join(here, name), "w", encoding="utf-8").write(content)

if __name__ == "__main__": main()
