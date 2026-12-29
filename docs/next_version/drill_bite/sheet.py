"""BITE_TEST: one page, one printed drill, fingers only.   python sheet.py    -> img/bite.png, BITE_TEST.pdf from BITE_TEST.md
The drills in the picture are the real files of round 9 (kedge/out37), the ones that are printed."""
import math, os, re, subprocess, sys, tempfile
import numpy as np, trimesh
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "anchor_tests"))
from pictures import draw, plt, Polygon, FancyArrowPatch, BLUE, GREEN, SOIL
KEDGE = os.path.join(HERE, "..", "..", "..", "kedge", "out37"); INK = "#222"; RED = "#c0392b"
def drill(s):
    m = trimesh.load(f"{KEDGE}/drill_leg_{s}_auger.stl"); return trimesh.Trimesh(*trimesh.remesh.subdivide_to_size(m.vertices, m.faces, 2.5), process=False)      # axis x, the point at +x, 102.63
def turned(lean, roll=0.):
    """point down; lean = degrees from upright, the head leaning to the left"""
    r, a = math.radians(roll), math.radians(lean); X = np.array([[1, 0, 0], [0, math.cos(r), -math.sin(r)], [0, math.sin(r), math.cos(r)]]); D = np.array([[0, 1, 0], [0, 0, -1], [-1, 0, 0]], float)      # x axis -> down; a proper turn, so the thread stays left or right
    L = np.array([[math.cos(a), 0, math.sin(a)], [0, 1, 0], [-math.sin(a), 0, math.cos(a)]]).T; T = L @ D @ X; assert abs(np.linalg.det(T) - 1) < 1e-9; return T
def dimple_roll(s):
    """turn the drill so that its dimples look at us (toward -y)"""
    m = trimesh.load(f"{KEDGE}/drill_leg_{s}_auger.stl"); c, n = m.triangles_center, m.face_normals; r = np.hypot(c[:, 1], c[:, 2]); k = (r > 8.85) & (r < 9.3) & (c[:, 0] > 17) & (c[:, 0] < 29) & (n[:, 1] * c[:, 1] + n[:, 2] * c[:, 2] > 0)
    v = c[k, 1:].mean(0); best = min(range(0, 360, 2), key=lambda q: (turned(0, q) @ np.array([0, *v]))[1]); return best
def picture():
    fig, ax = plt.subplots(figsize=(10, 4.5))
    for i, (s, name, col, dots) in enumerate((("R", "TWO small dents:\nturn RIGHT, like a clock", BLUE, "/"), ("L", "ONE small dent:\nturn LEFT, against the clock", GREEN, "\\"))):
        x = 5 + 108 * i; draw(ax, drill(s), col, -90, 0, (x, 103), turned(0, dimple_roll(s))); ax.text(x, 137, name, ha="center", va="center", fontsize=11.5, color=INK)
        sg = 1 if s == "R" else -1; t = np.radians(np.linspace(200, 340, 40) if sg < 0 else np.linspace(340, 200, 40)); X, Y = x + 17 * np.cos(t), 103 + 6 * np.sin(t); ax.plot(X, Y, color=RED, lw=2.6)      # front half of the turn: clockwise from above = the front goes from right to left
        ax.annotate("", (X[-1] - sg * 1.0, Y[-1] + 2.2), (X[-3], Y[-3]), arrowprops=dict(arrowstyle="-|>", color=RED, lw=2.6, mutation_scale=18))
        ax.plot([x - 6.5 * sg, x + 6.5 * sg], [33.5, 40], color=RED, lw=3, zorder=9); ax.plot([x + 11, x + 17], [37, 37], color=RED, lw=.9); ax.text(x + 18, 37, "thread rises\nto the " + ("right" if sg > 0 else "left"), ha="left", va="center", fontsize=9.5, color=RED)
    ax.text(62, -17, "Hold the drill with its point DOWN,\nlook at it from the side", ha="center", fontsize=10.5, color=INK)
    gx = 285; ax.add_patch(Polygon([(185, 0), (375, 0), (375, 30), (185, 30)], fc=SOIL, ec="none", zorder=-5)); ax.plot([185, 375], [30, 30], color="#8a5a2b", lw=1.6)
    T = turned(45); tip = T @ np.array([102.63, 0, 0]); draw(ax, drill("R"), BLUE, -90, 0, (gx - tip[0], 28 - tip[2]), T); hx, hz = gx - tip[0] + 8.7 * T[0, 0], 28 - tip[2] + 8.7 * T[2, 0]; u = np.array([T[0, 0], T[2, 0]])
    ax.annotate("", (hx - 3 * u[0], hz - 3 * u[1]), (hx - 34 * u[0], hz - 34 * u[1]), arrowprops=dict(arrowstyle="-|>", color="#2a78d6", lw=5, mutation_scale=26)); ax.text(hx - 12 * u[0] + 10, hz - 28 * u[1] + 8, "push along the drill:\n150 g, then 300 g, then 1 kg", fontsize=10.5, va="center", ha="left", color=INK)
    w = np.degrees(math.atan2(-u[1], -u[0])); a = np.radians(np.linspace(w, 180 if u[0] > 0 else 0, 30)); ax.plot(gx + 40 * np.cos(a), 30 + 40 * np.sin(a), color=INK, lw=1); ax.text(gx + 58 * math.cos(a[15]), 30 + 47 * math.sin(a[15]), "45°\n(flat: 20°)", ha="center", va="center", fontsize=11)
    ax.add_patch(Polygon([(330, 30), (340, 30), (340, 110), (330, 110)], fc="#f2d16b", ec=INK, lw=.8))
    for k in range(17): ax.plot([330, 336 if k % 2 == 0 else 333.5], [30 + 5 * k] * 2, color=INK, lw=.7)
    ax.text(344, 70, "ruler,\nin the film", fontsize=10, va="center"); ax.text(280, 14, "ground", ha="center", va="center", fontsize=10.5); ax.text(280, -17, "One finger pushes on the back end,\nthe other hand turns", ha="center", fontsize=10.5, color=INK)
    ax.set_xlim(-45, 382); ax.set_ylim(-27, 150); ax.set_aspect("equal"); ax.axis("off"); fig.savefig(HERE + "/img/bite.png", dpi=190, bbox_inches="tight", pad_inches=.03); plt.close(fig)
CSS = """@page{size:A4;margin:12mm 15mm}body{font:9.8pt/1.28 "Liberation Sans",Arial,sans-serif;color:#000;margin:0}h1{font-size:19pt;margin:0 0 3pt}h2{font-size:13pt;margin:8pt 0 2pt}p{margin:3pt 0}ol,ul{margin:3pt 0;padding-left:17pt}li{margin:2pt 0}
table{border-collapse:collapse;width:100%;margin:5pt 0;font-size:9.4pt}td,th{border:.6pt solid #666;padding:2pt 5pt;text-align:left}th{background:#eee}td{white-space:nowrap;height:15pt}td:first-child{white-space:normal}.wi td{white-space:normal;height:auto}td small{color:#000;font-size:8.2pt}img{display:block;width:77%;margin:2pt auto}.pb{page-break-before:always}img[src*="bite.png"]{width:52%}img[src*="guide.png"]{width:100%}img[src*="guide_fit"]{width:92%}"""
def pdf(name="BITE_TEST"):      # also pdf("tricks/THREE_TRICKS"); pdf("TABLE_CHECK")
    h = subprocess.run(["pandoc", "-f", "markdown-implicit_figures", "-t", "html", f"{HERE}/{name}.md"], capture_output=True, text=True, check=True).stdout.replace('src="img/', f'src="file://{HERE}/img/').replace('src="poses.png', f'src="file://{HERE}/tricks/poses.png').replace('src="guide/', f'src="file://{HERE}/guide/').replace('src="pull_there/', f'src="file://{HERE}/pull_there/'); h = re.sub(r"<colgroup>.*?</colgroup>", "", h, flags=re.S)
    with tempfile.TemporaryDirectory() as d:
        open(d + "/a.html", "w").write(f"<!DOCTYPE html><meta charset=utf-8><title>Drill test</title><style>{CSS}</style>{h}"); subprocess.run(["google-chrome", "--headless", "--no-sandbox", "--disable-gpu", "--no-pdf-header-footer", f"--print-to-pdf={HERE}/{name}.pdf", d + "/a.html"], capture_output=True, check=True)
    print(name, subprocess.run(["pdfinfo", f"{HERE}/{name}.pdf"], capture_output=True, text=True).stdout.split("Pages:")[1].split()[0], "page")
if __name__ == "__main__": picture(); pdf(); pdf("tricks/THREE_TRICKS"); pdf("TABLE_CHECK")
