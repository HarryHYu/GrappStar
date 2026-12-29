"""One page: FORECAST_ONE_DRILL.md and .html (print_pdf.js makes the pdf) and one_drill.csv, out of one_b.json (method b), one_a_old.json (method a, old sum). All calculated."""
import json, csv, math
GS = ("dry sand", "damp sand", "dug bed", "settled garden soil"); LS = (30, 40, 50, 60); AO = json.load(open("one_a_old.json")); B = json.load(open("one_b.json"))
def three(g, L): k = f"{g}|{L}"; b = B[k]; return dict(B=[b[0], b[1], b[2] * 1.3], C=AO[k]["old"], A=AO[k]["a"])   # B high x 1.3: published leaning blades lie up to that much above B
N = lambda n: "%.1f" % (math.floor(n * 10 + 1e-9) / 10)                                       # newtons, cut
def gr(n): x = n / 9.81 * 1000; s = 10 if x < 1000 else 100; return int(x // s * s)          # grams, cut
cell = lambda v, b, e: f"{b}{N(v[1])} N, {gr(v[1])} g{e} ({gr(v[0])} to {gr(v[2])})"
md = h = ""
with open("one_drill.csv", "w") as o:
    w = csv.writer(o); w.writerow("ground,mm_along_drill,method,low_N,middle_N,high_N,low_g,middle_g,high_g,all_calculated".split(","))
    for g in GS:
        for i, L in enumerate(LS):
            t = three(g, L); md += f"| {'**' + g + '**' if not i else ''} | {L} mm | " + " | ".join(cell(t[m], "**", "**") for m in "BCA") + " |\n"; h += "<tr" + (" class=top" if not i else "") + ">" + (f"<td rowspan=4 class=g>{g.capitalize()}</td>" if not i else "") + f"<td>{L} mm</td>" + "".join(f"<td>{cell(t[m], '<b>', '</b>')}</td>" for m in "BCA") + "</tr>"
            for m, n in (("B", "soil program"), ("C", "old sum"), ("A", "force theory")): w.writerow([g, L, n, *[N(x) for x in t[m]], *[gr(x) for x in t[m]], "yes"])
for a, b, r in (("text_one.md", "FORECAST_ONE_DRILL.md", md.strip()), ("sheet.html", "FORECAST_ONE_DRILL.html", h)): open(b, "w").write(open(a).read().replace("@ROWS@", r))
print(md)
