#!/usr/bin/env python3
"""SHORT_REPORT.md -> SHORT_REPORT.pdf, four pages. Called by docs/report/make_report.py; alone:  kedge/.venv/bin/python docs/report/short/make_short.py
Draws fig_short.png and cuts the three pictures. facts() reads every number of the text again out of its file; a difference stops the build."""
import csv, json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(H, "..", "..", "..")); G = 9.81
P = lambda *a: os.path.join(ROOT, *a)
T = lambda f: open(P(f), encoding="utf-8").read()
def g(f, pattern):
    m = re.search(pattern, T(f), re.S | re.M)
    if not m: sys.exit(f"make_short: {f} has no text like {pattern!r} any more")
    return m.group(1) if m.lastindex == 1 else m.groups()
SOIL, SUM2, GROUND, SYS, SAND = "kedge/soil/SOIL_CHECK.md", "docs/review/second_sums.md", "kedge/sim_righting/ground_check/REPORT.md", "docs/next_version/SYSTEM_SUM.md", "docs/next_version/which_ground/SAND_DAY.md"
def facts():
    A = {r["name"]: r for r in csv.DictReader(open(P("docs/report/paper/anchors_table.csv")))}; d = json.load(open(P("base/out/d51/physics/d51_physics.json"))); f = {}
    f["loam"], f["sand"] = (g(SOIL, rf"\| {k} \| \*\*(\d+) N\*\* \| (\d+) to (\d+) N") for k in ("Settled moist loam", "Dry sand"))
    f["stake"], f["stake_loam"], f["plough"] = A["Tent stake, sandy soil"], A["Tent stake, loam"], A["Thrown plough"]
    # what the cart needs, in kg on the scale, best, lowest, highest: the numbers of the sheet that is taken to the sand
    f["locked"], f["free"] = g(SAND, r"\*\*locked\*\*, printed cart [^|]*\| \*\*(\d) \((\d) to (\d+\.\d)\)"), g(SAND, r"Wheels \*\*free\*\* \| \*\*(\d\.\d) \((\d\.\d) to (\d\.\d)\)")
    f["turned"], f["scoop140"] = g(SAND, r"with the push added \*\*(\d\.\d) kg \((\d\.\d) to (\d\.\d)\)"), g(SAND, r"\| Scoop, 60 to 120 cm \| \*\*(\d\.\d) ")
    f["way"] = json.load(open(P("docs/next_version/which_way/one_rule.json")))
    f["scoop"] = g(SYS, r"I take \*\*about (\d+) N\. The whole range is (\d+) to (\d+):\*\*"); f["d"] = d; return f
def check(md):
    f = facts(); d = f["d"]; mm, N = g(SUM2, r"at most (\d+) mm and (\d+\.\d) N") if re.search(r"at most (\d+) mm and (\d+\.\d) N", T(SUM2)) else g("docs/learn/KNOW_YOUR_MACHINE.md", r"at most (\d+) mm and (\d+\.\d) N")
    old = g(GROUND, r"\| 10, 12 and 15 degrees \| (\d+) of (\d+)[^|]*\| (\d+) of (\d+)"); bump = g(GROUND, r"\| bumps 20 mm \(dug bed\) \| \d+ of \d+ \| (\d+) of (\d+)"); CASES = "docs/next_version/who_gets_stuck/CASES.md"
    share = lambda k: float(f[k][0]) / float(f["locked"][0]); w = f["way"]["rover 3"]; none = [f["way"][f"rover {k}"][3] for k in (3, 5, 10, 20)]
    PAGE = "docs/next_version/which_way/make_page.py"; shallow = g(PAGE, r"We guess (\d to \d) cm"); door_wheels = g(PAGE, r"turned by hand need under <b>half the weight</b>: (\d\.\d) kg"); door_scoop = g(PAGE, r"Scoop under <b>(\d\.\d) kg</b>"); push = g(PAGE, r"rover, (0\.9) for 3 kg")
    say = [f"about {f['loam'][0]} N in settled garden soil, and only about {f['sand'][0]} N in dry sand", f"no further than {mm} millimetres, and no harder than {N} N", f"gave {7 + .125 * float(mm):.1f} N at {mm} millimetres",
           f"store {d['at_34']['energy_j']:.1f} joules, not {g(SUM2, r'Energy, one / three springs .*? 6.0 / (.{4}) J')}", f"should fly {d['at_34']['range_m']:.1f} metres, not {g(SUM2, r'Distance, stated springs [^/]*/[^/]*/ (.{3}) m')}",
           f"only after {old[0]} of {old[1]} landings", f"Now it is {old[2]} or {old[3]} of {old[3]}", {.75: "one of four landings still fails"}[int(bump[0]) / int(bump[1])],
           f"it held **{float(f['plough']['force_N']):.0f} N** on average", f"tent stake of {1000 * float(f['stake']['own_mass_kg']):.0f} grams", f"held **{float(f['stake']['force_N']):.0f} N** in sandy soil and {float(f['stake_loam']['force_N']):.0f} N",
           "%s to %s of it" % g("docs/next_version/which_ground/WHICH_GROUND.md", r"needed (0\.84) to (0\.97) times|(?:cost\*? )(\d+) to (\d+) %")[:2] if re.search(r"needed 0\.84 to 0\.97 times", T("docs/next_version/which_ground/WHICH_GROUND.md")) else "%s to %s of it" % g("docs/next_version/which_ground/SAND_DAY.md", r"needed (0\.84) to (0\.97) times"),
           f"We read {g(CASES, r'^# Who has the problem. (.d+) robots'.replace('.d+', chr(92) + 'd+'))} public reports. Only {g(CASES, r'loose soil . (.d+) .'.replace('.d+', chr(92) + 'd+'))} of those", "Our anchor would have helped none of the 25" if "None of the 25 fits our anchor" in T(CASES) else "?",
           f"it should hold about {f['scoop'][0]} N", "a tenth of a turn of its wheels" if "between a tenth of a turn and several turns" in T("docs/next_version/who_gets_stuck/point_of_no_return/POINT_OF_NO_RETURN.md") else "?", f"locked wheels | {float(f["locked"][0]):.1f} kilograms ({G * float(f["locked"][0]):.0f} N) |", f"wheels free | {f['free'][0]} kilograms |", f"turns the wheels | {f['turned'][0]} kilograms |", f"in the same sand | {f['scoop140']} kilograms |",
           f"gets it only {shallow} centimetres deep", f"| {shallow} cm |", f"robot can, {push} kilograms", f"In {w[3]:.0f} of 100 imagined places no machine of ours is worth building, in {w[1] + w[2]:.0f} it is the scoop, in {w[0]:.0f} the screw",
           "For heavier robots it looks worse" if none == sorted(none) else "?", "need half the weight of the cart" if float(door_wheels) == 2.5 else "?", f"holds less than {door_scoop} kilograms",
           "it may need a bit more than half as much" if .5 < share("free") <= .6 else "?", "about a third" if .28 <= share("turned") <= .38 else "?", "0 to 3 of 3 tries" if re.search(r"Ordinary ground\*\* \| 150 g .*?\| 0 to 3 of 3 \|", T("docs/next_version/drill_bite/BITE_TEST.md")) else "?",
           "6 bring little and 24 a lot" if "A few ribs bring little, 24 bring a lot" in T("docs/next_version/wheels_first/RIBS.md") else "?", "came in time in %s cases at best" % g("jetson_smart/REAL_SLIP.md", r"Warned in time, wheel speed known \| [^|]*\| 1, \*\*(\d of \d)\*\*") if re.search(r"webcam alone \| [^|]*\| 0, \*\*0 of 8", T("jetson_smart/REAL_SLIP.md")) else "?",
           f"beside {sum(bool(r['scaled']) for r in csv.DictReader(open(P('docs/report/is_it_normal/pulls_of_others.csv'), encoding='utf-8')))} pulls that others measured", f"middle of 12 tries | {g('docs/next_version/anchor_tests/GARDEN_PULL_TEST.md', r'\*\*thick stick\*\* \| [^|]*\| [^|]*\| [^|]*\| \*\*(\d\.\d)\*\*')} kilograms |",
           "nine more mistakes" if len(re.findall(r"^\|", T("docs/report/GrappStar_Report.md").split("| We said |")[1].split("\n\n")[0], re.M)) - 1 == 12 else "?"]
    bad = [q for q in say if q not in md]; [print("ERROR: the files now say this, the short report does not:", q) for q in bad]; print(f"short report: {len(say) - len(bad)} of {len(say)} sentences agree with the files"); return not bad
def figure():
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt; from matplotlib import font_manager as fm
    for n in ("Regular", "Bold"): fm.fontManager.addfont(f"/usr/share/fonts/truetype/liberation/LiberationSans-{n}.ttf")
    plt.rcParams.update({"font.family": "Liberation Sans", "font.size": 10.5}); f = facts(); v = lambda t: [float(x) for x in t]
    rows = [("NEEDED", None, 0), ("wheels locked", [G * x for x in v(f["locked"])], 0), ("wheels free", [G * x for x in v(f["free"])], 0), ("wheels turned slowly", [G * x for x in v(f["turned"])], 0), ("HOLDS", None, 0), ("our dart, if its drills get in", v(f["sand"]), 0), ("our light scoop, if it digs in", v(f["scoop"]), 0),
            ("plough of others, dragged", [float(f["plough"][k]) for k in ("force_N", "low_N", "high_N")], 1), ("tent stake, by hand, 23 cm deep", [float(f["stake"]["force_N"])] * 3, 1)]
    fig, a = plt.subplots(figsize=(6.9, 3.0)); y = 0
    for n, q, m in rows:
        if q is None: a.text(-2, y, n, fontweight="bold", ha="right", va="center"); y -= .85; continue
        a.plot(q[1:], [y, y], color=".72", lw=8, solid_capstyle="butt", zorder=1); a.plot([q[0]], [y], "o", ms=9, color="black", mfc="black" if m else "white", mew=1.6, zorder=3); a.text(-2, y, n, ha="right", va="center"); a.text(max(q) + 3, y, f"{q[0]:.0f} N" + (f" ({min(q):.0f} to {max(q):.0f})" if max(q) > min(q) else ""), va="center"); y -= .85
    a.set_xlim(0, 165); a.set_ylim(y + .3, .55); a.set_yticks([]); a.set_xticks(range(0, 121, 20)); a.set_xlabel("newtons (10 newtons: about the weight of a litre of water)"); a.xaxis.grid(True, color=".88"); a.set_axisbelow(True)
    for s in ("top", "right", "left"): a.spines[s].set_visible(False)
    fig.subplots_adjust(left=.27, right=.985, top=.99, bottom=.16); fig.savefig(os.path.join(H, "fig_short.png"), dpi=220); plt.close(fig)
def pictures():
    from PIL import Image
    for src, name, box, width in (("docs/media/rover_shot.jpg", "pic_shot.jpg", (.0, .12, .86, .9), 1700), ("docs/media/dart_studio.jpg", "pic_dart.jpg", (.09, .1, .88, .84), 1000), ("docs/next_version/test_cart/img/cart.png", "pic_cart.jpg", (0, .1, .515, .98), 865)):
        im = Image.open(P(src)).convert("RGB"); im = im.crop([round(b * s) for b, s in zip(box, im.size * 2)]); im.resize((width, round(im.height * width / im.width)), Image.LANCZOS).save(os.path.join(H, name), quality=88)
def pdf(md):
    from reportlab import rl_config; rl_config.invariant = 1
    from reportlab.lib.pagesizes import A4; from reportlab.lib.styles import ParagraphStyle as S; from reportlab.lib.units import mm; from reportlab.lib import colors as C
    from reportlab.pdfbase import pdfmetrics as pm; from reportlab.pdfbase.ttfonts import TTFont; from reportlab.lib.utils import ImageReader
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Image, Table, KeepTogether, Spacer
    for n, k in (("Sans", "Regular"), ("Sans-Bold", "Bold"), ("Sans-Italic", "Italic"), ("Sans-BoldItalic", "BoldItalic")): pm.registerFont(TTFont(n, f"/usr/share/fonts/truetype/liberation/LiberationSans-{k}.ttf"))
    pm.registerFontFamily("Sans", normal="Sans", bold="Sans-Bold", italic="Sans-Italic", boldItalic="Sans-BoldItalic")
    B = S("b", fontName="Sans", fontSize=10.5, leading=14.4, spaceAfter=6, textColor=C.black); L = S("l", parent=B, leftIndent=14, spaceAfter=3); K = S("k", parent=B, fontSize=8.6, leading=11, spaceAfter=7); TT = S("t", parent=B, fontName="Sans-Bold", fontSize=21, leading=25, spaceAfter=8); HH = S("h", parent=B, fontName="Sans-Bold", fontSize=13.5, leading=17, spaceBefore=6, spaceAfter=4, keepWithNext=1); TB = S("tb", parent=B, fontSize=9.3, leading=12, spaceAfter=0)
    W = A4[0] - 40 * mm - 12; il = lambda t: re.sub(r"\*([^*]+)\*", r"<i>\1</i>", re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", t.replace("&", "&amp;")))
    def img(n, w): iw, ih = ImageReader(os.path.join(H, n)).getSize(); return Image(os.path.join(H, n), width=w, height=w * ih / iw)
    blocks = [b.strip() for b in md.split("\n\n") if b.strip()]; st = []; i = 0; box = [0, 1, 2]
    def flow(b):
        if b.startswith("# "): return [Paragraph(il(b[2:]), TT)]
        if b.startswith("## "): return [Paragraph(il(b[3:]), HH)]
        if b.startswith("@@STUDENT"): return [Table([[Paragraph("<b>THE STUDENT WRITES THIS PART.</b> " + il(b[10:]), TB)], [Spacer(1, (18, 24, 5)[box.pop(0)] * mm)]], colWidths=[W], style=[("BOX", (0, 0), (-1, -1), 1.1, C.black, None, (4, 3)), ("LEFTPADDING", (0, 0), (-1, -1), 6), ("TOPPADDING", (0, 0), (-1, -1), 5), ("NOSPLIT", (0, 0), (-1, -1))]), Spacer(1, 8)]
        if b.startswith("|"):
            R = [[c.strip() for c in l.strip("|").split("|")] for l in b.split("\n") if not re.match(r"^\|[-| ]+\|$", l)]
            return [Table([[Paragraph(("<b>%s</b>" if k == 0 else "%s") % il(c).replace("____", "<u>" + "&nbsp;" * 9 + "</u>"), TB) for c in r] for k, r in enumerate(R)], colWidths=[W * x for x in (.49, .19, .20, .12)], style=[("GRID", (0, 0), (-1, -1), .5, C.black), ("VALIGN", (0, 0), (-1, -1), "MIDDLE"), ("TOPPADDING", (0, 0), (-1, -1), 5), ("BOTTOMPADDING", (0, 0), (-1, -1), 5)]), Spacer(1, 8)]
        if re.match(r"(- |\d\. )", b): return [Paragraph(il(re.sub(r"^(- |\d\. )", "", l)), L, bulletText="\u2022" if l[0] == "-" else l[:2]) for l in b.split("\n")]
        return [Paragraph(il(b), B)]
    while i < len(blocks):
        m = re.match(r'!\[(.*?)\]\((\S+) "(full|right)"\)$', blocks[i])
        if m and m.group(3) == "full":
            before = [st.pop(-2), st.pop(-1)] if m.group(2) == "fig_short.png" else []          # its heading and first line stay with the figure
            st.append(KeepTogether(before + [img(m.group(2), W * (.80 if m.group(2) == "fig_short.png" else 1)), Spacer(1, 3), Paragraph(il(m.group(1)), K)]))
        elif m:                                       # picture on the right, the next block of text on its left
            w = (.25 if "cart" in m.group(2) else .40) * W; right = [img(m.group(2), w - 8), Spacer(1, 3), Paragraph(il(m.group(1)), K)]; i += 1
            if blocks[i].startswith("|"): st.pop() if False else None; intro = st.pop(); st.append(Table([[intro, right]], colWidths=[W - w, w], style=[("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (0, 0), 0), ("RIGHTPADDING", (1, 0), (1, 0), 0)])); st += flow(blocks[i])
            else: st.append(Table([[flow(blocks[i]) + flow(blocks[i + 1]), right]], colWidths=[W - w, w], style=[("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (0, 0), 0), ("RIGHTPADDING", (1, 0), (1, 0), 0), ("TOPPADDING", (0, 0), (-1, -1), 0)])); i += 1
        else: st += flow(blocks[i])
        i += 1
    foot = lambda c, d: (c.setFont("Sans", 8.5), c.drawCentredString(A4[0] / 2, 9 * mm, str(d.page)))
    out = os.path.join(H, "SHORT_REPORT.pdf"); SimpleDocTemplate(out, pagesize=A4, leftMargin=20 * mm, rightMargin=20 * mm, topMargin=17 * mm, bottomMargin=17 * mm, title="What gets a small stuck robot out of sand?", author="", creator="").build(st, onFirstPage=foot, onLaterPages=foot)
    from pypdf import PdfReader; n = len(PdfReader(out).pages); print(f"wrote {os.path.relpath(out, ROOT)}, {n} pages"); return n == 4
def build(draw=True):
    md = re.sub(r"(?m)^<!--.*?-->\n", "", open(os.path.join(H, "SHORT_REPORT.md"), encoding="utf-8").read()); plain = re.sub(r"^@@STUDENT.*$", "", md, flags=re.M)
    if "\u2014" in md or re.search(r"\b(I|my|me)\b", plain.replace('"I am crooked"', "")): print("ERROR: a long dash, or I and my outside the student's parts"); return False
    if draw: figure(); pictures()
    return check(md) & pdf(md)
if __name__ == "__main__": sys.exit(0 if build() else 1)
