#!/usr/bin/env python3
"""Sketches, expected values and PDFs of the class pack. The Markdown files are the text, the PDFs are only prints of them.

    cd <repo>; nice -n 10 kedge/.venv/bin/python -B -W ignore docs/classpack/make_pdfs.py

1. draws img/*.png (bottle set-up, steps, garden plan, graph paper)
2. writes the table of expected values into the Markdown files, between "expected" marks, from sums/predict.json (kg = N / 9.81)
3. makes the PDFs with docs/safety/make_safety.py (the project's plain style) and checks: pages, fonts, no long dashes"""
import importlib.util, json, math, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); IMG = os.path.join(HERE, "img")
MM = 1 / 25.4
# file, landscape, text size, table size, pages it must have
PAPERS = [("TRIAL_WITH_FRIENDS", False, 10.4, 9.8, 2), ("TEACHER", False, 10.6, 9.9, 2), ("PUPIL", False, 11.2, 10.8, 2), ("BACKGROUND", False, 11.2, 10.4, 1),
          ("BOTTLE_METHOD", False, 10.4, 10.0, 1)]
NAMES = {"stick, 5 cm": "stick", "screw, 5 cm": "screw", "plough, 5 cm": "plough", "stick, 5 cm, leaning": "leaning stick", "short stick, 3 cm": "short stick, 3 cm"}


def sketches():
    import matplotlib; matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib import font_manager
    from matplotlib.patches import Circle, Polygon, Rectangle
    for d in ("/usr/share/fonts/truetype/liberation", "/System/Library/Fonts/Supplemental", "/Library/Fonts"):
        if os.path.isdir(d):
            for f in os.listdir(d):
                if f.startswith(("LiberationSans-", "Arial")) and f.endswith(".ttf"): font_manager.fontManager.addfont(os.path.join(d, f))
    have = {f.name for f in font_manager.fontManager.ttflist}
    plt.rcParams.update({"font.family": "Liberation Sans" if "Liberation Sans" in have else "Arial", "font.size": 9})
    SOIL = "#e4d6c0"

    def sheet(w, h):
        fig, a = plt.subplots(figsize=(w * MM, h * MM)); fig.subplots_adjust(0, 0, 1, 1); a.set_xlim(0, w); a.set_ylim(0, h); a.axis("off"); return fig, a
    def arrow(a, p, q, lw=1.4): a.annotate("", xy=q, xytext=p, arrowprops=dict(arrowstyle="-|>", lw=lw, color="k", mutation_scale=11, shrinkA=0, shrinkB=0))
    def note(a, t, p, q=None, ha="center", fs=9):
        a.text(*p, t, ha=ha, va="center", fontsize=fs, linespacing=1.15)
        if q: a.plot([q[0], q[2]], [q[1], q[3]], "k-", lw=.6)
    def stick(a, x, y, k=.5, deep=50, lean=0):
        """side view of the stick, ground at (x, y), k mm of paper for each mm"""
        c, s = math.cos(math.radians(lean)), math.sin(math.radians(lean))
        q = lambda P: [(x + k * (u * c - v * s), y + k * (u * s + v * c)) for u, v in P]
        for P in ([(-5, -deep + 2), (-3, -deep), (3, -deep), (5, -deep + 2), (5, 42), (-5, 42)], [(-18, 40), (18, 40), (18, 50), (-18, 50)]): a.add_patch(Polygon(q(P), fc="w", ec="k", lw=1))
        a.add_patch(Circle(q([(9.5, 7.5)])[0], 6 * k, fc="w", ec="k", lw=1)); a.add_patch(Circle(q([(9.5, 7.5)])[0], 3 * k, fc="w", ec="k", lw=.8))
        return q([(9.5, 7.5)])[0]
    def save(fig, n): fig.savefig(os.path.join(IMG, n), dpi=220, facecolor="w"); plt.close(fig)

    # ---- bottle over the edge
    fig, a = sheet(180, 78)
    a.add_patch(Rectangle((8, 30), 104, 4, fc="#f2f2f2", ec="k", lw=1)); a.add_patch(Rectangle((20, 0), 5, 30, fc="#f2f2f2", ec="k", lw=1)); a.add_patch(Rectangle((98, 0), 5, 30, fc="#f2f2f2", ec="k", lw=1))
    a.add_patch(Rectangle((16, 34), 96, 24, fc=SOIL, ec="k", lw=1.2))
    e = stick(a, 58, 58, .36)
    a.add_patch(Circle((112, 59), 1.9, fc="#777777", ec="k", lw=.8)); a.plot([e[0] + 1, 112, ], [e[1], 60.9], "k-", lw=1.1); a.plot([113.9, 113.9], [59, 30], "k-", lw=1.1)
    a.add_patch(Polygon([(109.6, 10), (118.2, 10), (118.2, 23), (115.6, 27), (115.6, 30), (112.2, 30), (112.2, 27), (109.6, 23)], fc="w", ec="k", lw=1.1)); a.add_patch(Rectangle((109.6, 10), 8.6, 8, fc="#cfe3f3", ec="k", lw=.6))
    a.add_patch(Polygon([(106.5, 7.5), (108, 0), (120, 0), (121.5, 7.5)], fc="none", ec="k", lw=1.1)); a.plot([0, 180], [0.3, .3], "k-", lw=1.2)
    note(a, "tray filled to the rim,\nsoil at least 8 cm deep", (36, 45)); note(a, "smooth round pen,\ntaped along the rim", (148, 66), (132, 65, 114, 60)); note(a, "string, level", (88, 68))
    note(a, "plastic bottle, 1.5 litres.\nPour water in slowly", (148, 24), (128, 24, 119, 22)); note(a, "bucket with a towel in it,\n10 cm under the bottle.\nNo feet, no faces here", (150, 8), (130, 7, 121, 5))
    note(a, "15 cm or more\nto every wall", (36, 67)); arrow(a, (55, 61.5), (17, 61.5), .7); arrow(a, (17, 61.5), (55, 61.5), .7)
    save(fig, "bottle.png")

    # ---- three steps
    fig, a = sheet(180, 52)
    for x0, t in ((0, "1  Push it in slowly, straight,\nto the wide line."), (60, "2  Lay the scale on the ground.\nCord straight and level."), (120, "3  Pull slowly along the ground.\nRemember the highest number.")):
        a.add_patch(Rectangle((x0 + 2, 14), 56, 17, fc=SOIL, ec="none")); a.plot([x0 + 2, x0 + 58], [31, 31], "k-", lw=1); a.text(x0 + 2, 6, t, va="center", fontsize=9.2, linespacing=1.2)
    stick(a, 30, 35, .3); arrow(a, (40, 48), (40, 38))
    for x0 in (60, 120):
        lean = 0 if x0 == 60 else -14; e = stick(a, x0 + 12, 31, .3, lean=lean); sx = x0 + 28 + (3 if lean else 0)
        a.plot([e[0] + .8, sx], [e[1], 33.4], "k-", lw=1); a.add_patch(Rectangle((sx, 31.7), 18, 3.6, fc="w", ec="k", lw=1))
        for i in range(9): a.plot([sx + 2 + i * 1.7] * 2, [33.6, 35.3], "k-", lw=.5)
        if lean: arrow(a, (sx + 18, 33.5), (sx + 26, 33.5))
        else: a.plot([sx + 18, sx + 21], [33.5, 33.5], "k-", lw=1)
    save(fig, "steps.png")

    # ---- plan of a patch
    fig, a = sheet(84, 56)
    a.add_patch(Rectangle((2, 4), 80, 46, fc=SOIL, ec="k", lw=1))
    for i in range(5):
        for j in range(2):
            x, y = 12 + j * 36, 45 - i * 9; a.add_patch(Circle((x, y), 1.3, fc="w" if j else "k", ec="k", lw=1)); arrow(a, (x + 2, y), (x + 12, y), 1)
    arrow(a, (29, 45), (29, 36), .7); arrow(a, (29, 36), (29, 45), .7); a.text(30.5, 40.5, "20 cm", fontsize=8, va="center"); arrow(a, (13, 6.2), (47, 6.2), .7); arrow(a, (47, 6.2), (13, 6.2), .7); a.text(30, 7, "40 cm", fontsize=8, ha="center", va="bottom")
    a.text(42, 53, "patch from above: 5 pulls each, all in the same direction", fontsize=7.6, ha="center", va="center")
    save(fig, "patch.png")

    # ---- graph paper
    fig, a = sheet(180, 100)
    X0, Y0, X1, Y1 = 14, 12, 174, 97
    for i in range(int((X1 - X0) / 5) + 1): a.plot([X0 + 5 * i] * 2, [Y0, Y1], "-", color="#8a8a8a" if i % 2 == 0 else "#c9c9c9", lw=.5 if i % 2 == 0 else .35)
    for i in range(int((Y1 - Y0) / 5) + 1): a.plot([X0, X1], [Y0 + 5 * i] * 2, "-", color="#8a8a8a" if i % 2 == 0 else "#c9c9c9", lw=.5 if i % 2 == 0 else .35)
    a.plot([X0, X0, X1], [Y1, Y0, Y0], "k-", lw=1.4); a.text(5, (Y0 + Y1) / 2, "highest pull in kg", rotation=90, va="center", ha="center", fontsize=9.5); a.text(X0 + 40, 6, "plain stick", ha="center", fontsize=9.5, va="center"); a.text(X0 + 120, 6, "our second anchor: ........................", ha="center", fontsize=9.5, va="center")
    save(fig, "graph.png")


def kg(n): x = n / 9.81; return f"{x:.2f}" if x < .095 else f"{x:.1f}"


def expected():
    p = json.load(open(os.path.join(HERE, "sums", "predict.json"))); o = ["<!-- widths 24 25 25 26 -->", "| Anchor | Dug bed | Damp sand | Dry sand |", "|---|---|---|---|"]
    for k, n in NAMES.items():
        c = [p[g][k] for g in ("dug bed", "damp sand", "dry sand")]
        o.append(f"| {n} | " + " | ".join(f"**{kg(r['best'])}** ({kg(r['low'])} to {kg(r['high'])})" for r in c) + " |")
    t = "<!-- expected start -->\n" + "\n".join(o) + "\n<!-- expected end -->"
    for f in ("TEACHER.md", "README.md"):
        f = os.path.join(HERE, f); s = open(f, encoding="utf-8").read(); s2 = re.sub(r"<!-- expected start -->.*?<!-- expected end -->", lambda m: t, s, flags=re.S)
        assert "expected start" in s2, f
        if s2 != s: open(f, "w", encoding="utf-8").write(s2)


if __name__ == "__main__":
    os.makedirs(IMG, exist_ok=True)
    if "text" not in sys.argv: sketches()
    expected()
    sp = importlib.util.spec_from_file_location("ms", os.path.join(HERE, "..", "safety", "make_safety.py")); ms = importlib.util.module_from_spec(sp); sp.loader.exec_module(ms)
    ms.HERE = HERE; ms.fonts(); plain = ms.inline; ms.inline = lambda t: plain(t).replace("&amp;nbsp;", "&nbsp;")          # an empty second line keeps the rows high enough to write in
    from pypdf import PdfReader
    bad = []
    for n, land, fs, ts, want in PAPERS:
        s = open(os.path.join(HERE, n + ".md"), encoding="utf-8").read()
        if "\u2014" in s or "\u2013" in s: bad.append(n + ": long dash")
        ms.make(n, land, fs, ts, want == 1)
        r = PdfReader(os.path.join(HERE, n + ".pdf")); f = {str(x["/BaseFont"]) for pg in r.pages for x in (y.get_object() for y in pg["/Resources"].get("/Font", {}).values())}
        if len(r.pages) != want: bad.append(f"{n}: {len(r.pages)} pages, wanted {want}")
        if any("LiberationSans" not in x and "Arial" not in x for x in f): bad.append(f"{n}: fonts {f}")
    sys.exit("; ".join(bad) if bad else 0)
