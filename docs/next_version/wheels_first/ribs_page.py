"""RIBS.pdf from RIBS.md, one A4.   python ribs_page.py"""
import os, markdown; from playwright.sync_api import sync_playwright
H = os.path.dirname(os.path.abspath(__file__)); T = open(H+"/RIBS.md", encoding="utf-8").read(); cut = lambda a, b: T[T.index(a):T.index(b)]
tb = cut("| Wheel | Rib height", "- **As wide as"); rule = cut("| Wheel | 1.5 cm wide", "- **Trust the right"); test = cut("**The luggage scale is too", "**What it can see**").replace("[WHEEL_CHECK.md](../../../jetson_smart/WHEEL_CHECK.md)", "WHEEL_CHECK").replace("[DIG_IN.md](../../../jetson_smart/DIG_IN.md)", "DIG_IN")
M = f"""# Ribs for the wheels you already have

**On paper the cheapest help in dry sand. Nothing was printed or tested by us.** 24 December 2026. Sources and the long text: RIBS.md

- **Print a ring with 24 ribs, 5 % of the wheel's height,** as wide as the wheel or wider. Glue it on. No printer: glue on 24 match sticks.
- **A few ribs bring little** (measured by others, slope of 12 degrees: smooth 84 % slip, 6 ribs 75, 24 ribs 34).
- The rover needs 1 cm more room at every wheel, and motors that can turn harder. **Not for sand steeper than 10 to 15 degrees.** Once a ribbed wheel slips, it digs in faster: stop early.

<div class=two><div>

{tb}
</div><div>

{rule}
<p class=s>3 kg rover, dry sand, calculated: help needed in 100 crossings, smooth → with ribs. In brackets: how far off it may be. The upper left corner is nearly a guess.</p>
</div></div>

## 30 minutes at the table: do ribs help a narrow, heavily loaded wheel?

{test}
**The honest line:** ribs make our own anchor even less needed. By our rough sums one of our machines would be the answer in about 18 of 100 crossings with narrow smooth wheels, in 4 with 3 mm ribs, in under 1 with 5 cm wide ribbed ones."""
h = "<!doctype html><meta charset=utf-8><style>@page{size:A4;margin:11mm 14mm}body{font:9.4pt/1.32 'Liberation Sans',Arial;color:#111}h1{font-size:16pt;margin:0 0 3pt}h2{font-size:12pt;margin:8pt 0 2pt}p,ul,ol{margin:4pt 0}ul,ol{padding-left:14pt}table{border-collapse:collapse;width:100%;margin:4pt 0}td,th{border:.6pt solid #888;padding:2.4pt 5pt;text-align:left}th{background:#eee}.two{display:grid;grid-template-columns:.72fr 1fr;gap:5mm;font-size:8.6pt}.s{font-size:8pt;color:#444}</style>"+markdown.markdown(M.replace("<div>", "<div markdown=1>").replace("<div class=two>", '<div class="two" markdown=1>'), extensions=["tables", "sane_lists", "md_in_html"])
open(H+"/_r.html", "w", encoding="utf-8").write(h)
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/opt/pw-browsers/chromium" if os.path.exists("/opt/pw-browsers/chromium") else None); g = b.new_page(); g.goto("file://"+H+"/_r.html"); g.pdf(path=H+"/RIBS.pdf", prefer_css_page_size=True, print_background=True); b.close()
os.remove(H+"/_r.html"); import pymupdf; d = pymupdf.open(H+"/RIBS.pdf"); print(len(d), "page(s)"); s = "/tmp/claude-0/s/769611336018/scratchpad"; os.path.isdir(s) and d[0].get_pixmap(dpi=100).save(s+"/ri.png")
