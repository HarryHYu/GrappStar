"""picture and one page: wheels_first.png, WHEELS_FIRST.pdf.   python page.py   (after wheels_first.py)"""
import os, sys, math, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.dont_write_bytecode = True; sys.path.insert(0, H)
from wheels_first import *
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
plt.rcParams.update({"font.size": 10, "font.family": ["Liberation Sans", "DejaVu Sans"]}); c = fit(NEW, "log"); x = np.geomspace(.2, 6, 200); f, ax = plt.subplots(1, 2, figsize=(8.6, 3.5), sharey=True)
for a, rib, rows, t in ((ax[0], .04, [r for r in NEW if r[3] and r[3]/r[1] < .06], "Wheels with low ribs"), (ax[1], 0., [r for r in NEW if not r[3]], "Smooth wheels")):
    a.axhline(0, color="#999", lw=.8); a.plot(x, [np.dot(W.shape(rib), OLD[:3])-OLD[3]*math.sqrt(v) for v in x], "--", color="#b0531f", lw=1.6, label="old rule"); a.plot(x, [np.dot(W.shape(rib), c[:3])-c[3]*math.log(v) for v in x], color="#1f5fa8", lw=2.2, label="new rule")
    a.plot([W.load(*r[1:3], r[4]) for r in rows], [r[5] for r in rows], "o", ms=6, color="#222", label="measured by others", zorder=3); a.set_xscale("log"); a.set_xticks([.25, .5, 1, 2, 4], ["0.25", "0.5", "1", "2", "4"]); a.minorticks_off(); a.set_xlim(.2, 6); a.set_ylim(-.3, .45); a.set_title(t, loc="left", fontweight="bold", fontsize=10.5); a.set_xlabel("load: weight for the size of the wheel")
    for v, n in ((W.load(150, 50, 7.36), "15 x 5 cm"), (W.load(95, 50, 7.36), "9.5 x 5"), (W.load(95, 14, 7.36), "narrow")): a.axvline(v, color="#bbb", lw=.9, zorder=0); a.text(v*1.04, -.285, n, fontsize=8.5, color="#444", rotation=90, va="bottom")
    for s in ("top", "right"): a.spines[s].set_visible(False)
ax[0].set_ylabel("push / weight"); ax[1].legend(frameon=False, loc="upper right", fontsize=9); f.tight_layout(); f.savefig(H+"/wheels_first.png", dpi=200)
import markdown; T = open(H+"/WHEELS_FIRST.md", encoding="utf-8").read(); cut = lambda a, b: T[T.index(a):T.index(b)]
tab = cut("| 3 kg, dry sand", "Gentle and steeper"); import re; test = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", cut("1. Take the plain wheel P.", "**The part about ribs"))
M = f"""# Good wheels first: does it stand?

**On paper, yes. Nothing was tested by us.** 24 December 2026. The long page with all sources: WHEELS_FIRST.md

- **It stands:** a 3 kg robot on ribbed wheels of 15 x 5 cm needs help in about 0 to 1 of 100 crossings of dry sand. Leave out any measured wheel, or a whole laboratory: the same.
- **It does not stand:** "narrow wheels need help in 89 of 100". Better about half, 42 to 84. Eight more wheels, measured by others, showed it.
- **New:** ribs and 5 cm of width do most of the work. The limit is the slope: over 15 degrees no wheel here is safe. In sand twice as bad as we think it is 10 to 16 of 100.

![](wheels_first.png)

*Black: measured by others, read off their figures. The rules are drawn for ribs of 4 % of the diameter.*

{tab}
Help needed in 100 crossings, calculated. Gentle and steeper: slopes spread by 6 and 10 degrees.

## The smallest test that can prove it wrong: one small wheel, two weights

After WHEEL_CHECK, same tray, motor, guide and cup, about 25 minutes more (a guess). **An adult is there. Battery out before a hand goes to the wheel. Glasses on.**

{test}"""
h = "<!doctype html><meta charset=utf-8><style>@page{size:A4;margin:11mm 14mm}body{font:9pt/1.27 'Liberation Sans',Arial;color:#111}h1{font-size:16pt;margin:0 0 3pt}h2{font-size:11.5pt;margin:6pt 0 2pt}p,ul,ol{margin:3pt 0}ul,ol{padding-left:14pt}img{width:128mm;display:block;margin:2pt auto}table{border-collapse:collapse;width:100%;margin:3pt 0}td,th{border:.6pt solid #888;padding:1.6pt 5pt;text-align:left}th{background:#eee}</style>"+markdown.markdown(M, extensions=["tables", "sane_lists"])
open(H+"/_p.html", "w", encoding="utf-8").write(h)
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/opt/pw-browsers/chromium" if os.path.exists("/opt/pw-browsers/chromium") else None); g = b.new_page(); g.goto("file://"+H+"/_p.html"); g.pdf(path=H+"/WHEELS_FIRST.pdf", prefer_css_page_size=True, print_background=True); b.close()
os.remove(H+"/_p.html"); import pymupdf; d = pymupdf.open(H+"/WHEELS_FIRST.pdf"); print(len(d), "page(s)"); [q.get_pixmap(dpi=100).save(f"/tmp/claude-0/s/769611336018/scratchpad/wf{i}.png") for i, q in enumerate(d)] if os.path.isdir("/tmp/claude-0/s/769611336018/scratchpad") else 0
