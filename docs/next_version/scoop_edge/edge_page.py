"""edge.png and EDGE.pdf.   python edge_page.py"""
import os, re, json, markdown; import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt; from matplotlib.patches import Polygon, Rectangle
from playwright.sync_api import sync_playwright
H = os.path.dirname(os.path.abspath(__file__)); plt.rcParams.update({"font.size": 10, "font.family": ["Liberation Sans", "DejaVu Sans"]}); J = json.load(open(H+"/slice_edge.json")); F = json.load(open(H+"/files.json"))
o = [t[1] for t in J[".8125:.5:classic"]["thick"]]; n = [t[1] for t in F["middle_scoop_sharp"]["edge"]["thick"]]; O, N = "#b0531f", "#1f5fa8"
fig, ax = plt.subplots(1, 3, figsize=(9.6, 3.1), gridspec_kw=dict(width_ratios=[1.15, 1, 1]))
a = ax[0]
for k, (t, c, l) in enumerate(((o, O, "old file"), (n, N, "new file"))):
    y = 1.9 - 1.75*k; x = [0, .1, .5, 1, 2]; th = [t[0]*.96, *t]; a.add_patch(Polygon([(v, y) for v in x]+[(v, y-h) for v, h in zip(x[::-1], th[::-1])], fc=c, alpha=.85)); a.text(2.08, y-.3, f"{l}:\n{t[0]:.2f} mm", color=c, fontweight="bold", va="center"); a.annotate("", (-.12, y+.02), (-.12, y-t[0]-.02), arrowprops=dict(arrowstyle="<->", color="#333", lw=1))
a.set_xlim(-.35, 3.0); a.set_ylim(-1.05, 2.15); a.set_aspect("equal"); a.axis("off"); a.set_title("The rim, cut through, 2 mm of it", loc="left", fontsize=10.5, fontweight="bold")
a = ax[1]; a.add_patch(Polygon([(0, 2), (5, 2), (5, .9), (1.2, 1.55), (0, 1.75)], fc="#999")); a.text(3.1, 1.62, "blade", color="white", ha="center", va="center", fontweight="bold"); a.add_patch(Polygon([(-1.2, 1.78), (2.6, 1.13), (2.55, .83), (-1.25, 1.48)], fc="#d9b36c", ec="#6b4a12")); a.plot([-1.2, 2.6], [1.8, 1.15], color=O, lw=3); a.text(.1, .55, "stick with sandpaper,\nfrom below, nearly flat", ha="center", va="top"); a.annotate("strokes along the edge", (-.1, 1.95), (-.9, 2.75), arrowprops=dict(arrowstyle="->", color="#333")); a.set_xlim(-2, 5.3); a.set_ylim(-.6, 3.2); a.axis("off"); a.set_title("Only the OLD scoop: file it", loc="left", fontsize=10.5, fontweight="bold")
a = ax[2]
for i in range(3): a.add_patch(Rectangle((0, .1*i), 1.6, .094, fc="#fbfbf5", ec="#777", lw=.7))
a.add_patch(Rectangle((1.75, 0), 1.6, .32, fc=N)); a.add_patch(Rectangle((3.5, 0), 1.6, .5, fc=O)); [a.text(x, -.06, t, ha="center", va="top", fontsize=9.5) for x, t in ((.8, "3 sheets\nof paper"), (2.55, "good"), (4.3, "too thick"))]; a.set_xlim(-.1, 5.2); a.set_ylim(-.45, .75); a.axis("off"); a.set_title("The check: a close photo, end on", loc="left", fontsize=10.5, fontweight="bold")
fig.tight_layout(); fig.savefig(H+"/edge.png", dpi=190)
T = open(H+"/EDGE.md", encoding="utf-8").read(); cut = lambda a, b: T[T.index(a):T.index(b)]; links = lambda s: re.sub(r"(?<!!)\[([^\]]+)\]\([^)]+\)", r"\1", s)
M = links("# The scoop's edge: thin enough without a file\n\n**Nothing was printed or pulled yet.** 24 December 2026. All reasons: EDGE.md\n\n"+cut("1. **You do not", "## What else")+cut("## You have the old", "## What does a real printer")+"**With 120 g of coins on the blade the edge matters much less** (sum, COINS.md). So do not sharpen a new scoop, take the coins.\n\n"+cut("## Careful", "- The print path")+"- **After every pull look at the edge.** A dent from a stone: do not file it. Photo, and a new scoop for the next test.\n")
h = "<!doctype html><meta charset=utf-8><style>@page{size:A4;margin:9mm 14mm}body{font:9.1pt/1.29 'Liberation Sans',Arial;color:#111}h1{font-size:16pt;margin:0 0 3pt}h2{font-size:12pt;margin:8pt 0 2pt}p,ul,ol{margin:4pt 0}ul,ol{padding-left:14pt}img{width:166mm;display:block;margin:3pt auto}table{border-collapse:collapse;width:100%;margin:4pt 0}td,th{border:.6pt solid #888;padding:2.6pt 5pt;text-align:left;vertical-align:top}th{background:#eee}</style>"+markdown.markdown(M, extensions=["tables", "sane_lists"])
open(H+"/_e.html", "w", encoding="utf-8").write(h)
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/opt/pw-browsers/chromium" if os.path.exists("/opt/pw-browsers/chromium") else None); g = b.new_page(); g.goto("file://"+H+"/_e.html"); g.pdf(path=H+"/EDGE.pdf", prefer_css_page_size=True, print_background=True); b.close()
os.remove(H+"/_e.html"); import pymupdf; d = pymupdf.open(H+"/EDGE.pdf"); print(len(d), "page(s)"); s = "/tmp/claude-0/s/769611336018/scratchpad"; os.path.isdir(s) and d[0].get_pixmap(dpi=100).save(s+"/ed.png")
