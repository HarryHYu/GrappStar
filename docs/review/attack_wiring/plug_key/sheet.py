"""FIX_SHEET.pdf: page 1 the tape template for the two cells (1:1), page 2 the key.   python sheet.py   (after key.py)"""
import os, numpy as np, key as k, trimesh, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt; from mpl_toolkits.mplot3d.art3d import Poly3DCollection
from matplotlib.patches import Polygon as MP
from reportlab import rl_config as _rl
_rl.invariant = 1    # no build time in the PDF: the same text makes the same file, so two branches do not clash
from reportlab.pdfgen import canvas; from reportlab.lib.units import mm; from reportlab.lib.utils import simpleSplit; from reportlab.pdfbase import pdfmetrics; from reportlab.pdfbase.ttfonts import TTFont
H = os.path.dirname(os.path.abspath(__file__)); plt.rcParams.update({"font.family": "Liberation Sans", "font.size": 11})
F = next(p for p in ("/usr/share/fonts/truetype/liberation", "/usr/share/fonts/truetype/liberation2", "/Library/Fonts") if os.path.exists(p))
pdfmetrics.registerFont(TTFont("A", F + "/LiberationSans-Regular.ttf")); pdfmetrics.registerFont(TTFont("B", F + "/LiberationSans-Bold.ttf"))
def tri(M):                                              # small triangles: the painter's order is then right
    m = M.to_mesh(); v, f = trimesh.remesh.subdivide_to_size(np.asarray(m.vert_properties)[:, :3], np.asarray(m.tri_verts), 1.0, max_iter=12); return v[f]
def show(ax, items, view):
    T, C = [], []; L = np.array([-.35, -.55, .75]); L /= np.linalg.norm(L)
    for M, col in items:
        t = tri(M); n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); n /= np.linalg.norm(n, axis=1)[:, None] + 1e-9
        s = .5 + .5 * np.clip(n @ L, 0, 1); T += list(t); C += [(*(np.array(matplotlib.colors.to_rgb(col)) * q), 1) for q in s]
    ax.add_collection3d(Poly3DCollection(T, facecolors=C, edgecolors=C, linewidths=.3)); a = np.concatenate(T); c = (a.min(0) + a.max(0)) / 2; r = (a.max(0) - a.min(0)).max() / 2 * .62
    for f, q in zip((ax.set_xlim, ax.set_ylim, ax.set_zlim), c): f(q - r, q + r)
    ax.view_init(*view); ax.set_axis_off(); ax.set_box_aspect((1, 1, 1))
def cut(ax, M, axis, at, col, lab=None, **kw):       # section polygons, drawn flat
    lo, hi = [-99] * 3, [99] * 3; m = M.rotate((0, -90, 0)) if axis == 0 else M.rotate((90, 0, 0))   # x -> z  |  y -> z
    for p in m.slice(at).to_polygons(): q = np.asarray(p); q = np.c_[q[:, 1], -q[:, 0]] if axis == 0 else np.c_[q[:, 0], -q[:, 1]]; polys.setdefault(id(ax), []).append((q, col, kw))
polys = {}
def flush(ax):
    from matplotlib.path import Path; from matplotlib.patches import PathPatch
    by = {}
    for q, c, kw in polys.pop(id(ax)): by.setdefault((c, tuple(kw.items())), []).append(q)
    for (c, kw), Q in by.items():
        v = np.concatenate([np.r_[q, q[:1]] for q in Q]); co = np.concatenate([[1] + [2] * (len(q) - 1) + [79] for q in Q]); ax.add_patch(PathPatch(Path(v, co), fc=c, ec="black", lw=.6, **dict(kw)))
K, P2, S2, S3, C = k.key(), k.plug(), k.socket(2), k.socket(3), k.mesh("tail_plate"); Y, W, G, R = "#f2a900", "#f4f4ee", "#7d8894", "#c0392b"
fig = plt.figure(figsize=(11, 7.6)); ax = fig.add_subplot(2, 2, 1, projection="3d"); show(ax, [(K, Y)], (28, 215)); ax.set_title("The key alone, from the front")
ax = fig.add_subplot(2, 2, 2, projection="3d"); show(ax, [(C, G), (S2, W), (S3, W), (K, Y), (P2, R)], (16, 28)); ax.set_title("In place, seen from behind. Red: ON plug and its wire loop")
ax = fig.add_subplot(2, 2, 3); y0 = -2.9
for M, c in ((C, G), (S3, W), (K, Y)): cut(ax, M, 1, y0, c)
flush(ax); ax.set_xlim(149, 168); ax.set_ylim(-20.5, -4.6); ax.set_aspect("equal"); ax.set_title("Cut through the charge socket"); ax.annotate("tongue, beside\nthe live pins", (153.6, -12), (149.3, -6.3), arrowprops=dict(arrowstyle="-")); ax.annotate("hold here", (164, -15.5), (162.4, -11), arrowprops=dict(arrowstyle="-")); ax.set_xticks([]); ax.set_yticks([])
ax = fig.add_subplot(2, 2, 4); rot = K.translate((-k.RIM, -4.45, 13.5)).rotate((180, 0, 0)).translate((k.RIM, -4.45, -13.5))
rot = rot.translate((4.75, 0, 0))
for M, c in ((C, G), (S2, W), (rot, Y)): cut(ax, M, 1, 2.9, c)
flush(ax); ax.set_xlim(149, 172); ax.set_ylim(-22.5, -5); ax.set_aspect("equal"); ax.set_title("Turned over: the tongue is too tall for the ON socket"); ax.set_xticks([]); ax.set_yticks([])
ax.annotate("ON socket", (152, -10.1), (150, -7), arrowprops=dict(arrowstyle="-")); ax.annotate("stops here", (157, -17), (152, -21.6), arrowprops=dict(arrowstyle="-"))
fig.tight_layout(); fig.savefig(H + "/key.png", dpi=170); plt.close(fig)
c = canvas.Canvas(H + "/FIX_SHEET.pdf", pagesize=(210 * mm, 297 * mm)); c.setTitle("Fix sheet: tape for the cells, key for the ON plug")
def txt(x, y, lines, size=10, lead=4.7):
    for l in lines:
        fo = "B" if l.startswith("*") else "A"; c.setFont(fo, size); ind = 4 if l[1:3] == ". " else 0
        for i, q in enumerate(simpleSplit(l.lstrip("*").strip(), fo, size, (195 - x - ind) * mm) or [""]): c.drawString((x + (ind if i else 0)) * mm, y * mm, q); y -= lead
    return y
txt(15, 283, ["*1. Tape for the two battery cells (print at 100 %, not \"fit to page\")"], 14)
txt(15, 276, ["Why: the button is plus. The rim round it is minus, and only a thin skin covers it. The metal strip and the rear plate sit 0.7 mm away from that rim. If they touch it, the cell is shorted and can burn. No fuse is in that path.", "Do this before any cell goes into the dart. Work on one cell at a time, the other one lies away from all metal."])
c.setLineWidth(.6); c.line(15 * mm, 256 * mm, 65 * mm, 256 * mm); [c.line((15 + i) * mm, 256 * mm, (15 + i) * mm, (259 if i % 10 == 0 else 257.5) * mm) for i in range(0, 51, 5)]; txt(68, 255, ["This line must be 50 mm long on your paper. If not, print again."])
def ring(x, y): c.setLineWidth(.5); c.circle(x * mm, y * mm, 9 * mm); c.circle(x * mm, y * mm, 4 * mm); c.setDash(1, 1); c.line((x + 4) * mm, y * mm, (x + 9) * mm, y * mm); c.setDash()
[ring(27 + 22 * i, 236) for i in range(4)]
txt(118, 243, ["*Rings: 18 mm outside, 8 mm hole. Cut 4.", "Two layers on the BUTTON end of each cell.", "The button is free, the rim is covered.", "Put the cuts (dotted) on opposite sides."])
c.rect(15 * mm, 211 * mm, 62 * mm, 5 * mm); c.rect(15 * mm, 204 * mm, 62 * mm, 5 * mm)
txt(118, 215, ["*Bands: 62 x 5 mm. Cut 2.", "Once round each cell, level with the button end.", "One layer. Only brown heat proof tape here."])
c.rect(15 * mm, 189 * mm, 9 * mm, 9 * mm); c.setDash(1, 1); c.line(18 * mm, 189 * mm, 18 * mm, 198 * mm); c.line(21 * mm, 189 * mm, 21 * mm, 198 * mm); c.setDash()
txt(118, 198, ["*Sleeve: 9 x 9 mm. Cut 1.", "Fold it round the tab of the strip AFTER wire 2 is on.", "The round middle of the strip stays bare on both sides."])
# the strip and cells, 3:1
x0, y0, s = 30, 142, 3.0
c.setFillGray(.93); c.rect(x0 * mm, (y0 - 28) * mm, 26 * mm, 56 * mm, fill=1); X = x0 + 26; c.rect(X * mm, (y0 - 9) * mm, .72 * s * mm, 18 * mm, fill=1); X2 = X + 1.02 * s; c.rect(X2 * mm, (y0 - 28) * mm, 26 * mm, 56 * mm, fill=1)
c.setFillColorRGB(.85, .55, .1); [c.rect(X * mm, (y0 + q) * mm, .4 * mm, 15 * mm, stroke=0, fill=1) for q in (12, -27)]; c.rect((X2 - 1.5) * mm, (y0 + 14.5) * mm, 1.5 * mm, 11.7 * mm, stroke=0, fill=1)
c.setFillGray(.25); c.rect((X + .72 * s) * mm, (y0 - 13.5) * mm, .3 * s * mm, 39.7 * mm, stroke=0, fill=1); c.setFillGray(0)
txt(33, y0 + 1, ["cell 1"]); txt(X2 + 9, y0 + 1, ["cell 2"]); txt(33, y0 - 33, ["Side view, 3 times bigger. Brown = tape. Black = metal strip."], 9)
def lead(px, py, tx, ty, l): c.setLineWidth(.4); c.line(px * mm, py * mm, (tx - 1) * mm, (ty + 1) * mm); txt(tx, ty, l, 9, 4)
lead(X + 1, y0 + 6, 100, y0 + 5, ["button of cell 1 (plus), only 0.7 mm tall"]); lead(X2 - .4, y0 + 22, 100, y0 + 22, ["tab of the strip, in its tape sleeve; the solder joint sits on", "the side that looks at cell 2 (same voltage there: harmless)"]); lead(X + .2, y0 - 20, 100, y0 - 16, ["rim of cell 1 (minus), under the ring"])
txt(15, 101, ["*Good enough: brown heat proof (Kapton) tape. No Kapton: black electrical PVC tape, ONE layer, for the rings and the sleeve only.",
  "No bands then: PVC tape is too thick beside the cell. Only if the skin round the button end has no mark at all.",
  "*Not good enough: clear sticky tape, paper or masking tape, cloth tape, silver tape (metal!), glue, nail varnish, a printed ring.",
  "Clear and paper tape creep and tear under pressure, paper takes up water. A printed ring gets soft at about 60 degrees.",
  "", "*Can the strip be bent so that it stays 2 mm away?  No.", "Cell 1 and cell 2 are only 1.0 mm apart there (0.7 mm button + 0.3 mm strip). The strip must leave between them, so it always crosses the rim. What does help: round the strip's corners with a file, no sharp edge, and press the tab flat toward cell 2, never toward cell 1. The round middle is 9 mm wide and stays as it is.",
  "", "*Check", "1. The button still stands above the tape: lay a ruler over it, you see light at the rim. No light: take one layer off.", "2. Volts, red on the button, black on the flat end: 3.7 to 4.2. Then black on the tape over the rim, gently: 0.00. If you read volts there, the tape has a hole: new tape.", "3. Fit the cells. After 5 minutes both are still cold. The same after the first three shots: take the lid off and look at the tape.",
  "", "The rear plate at cell 2's button: the ring and the band of cell 2 do that job. Wire 3's joint sits on the plate's top edge: no solder spike may point at the cell."], 9.5, 4.6)
c.showPage(); txt(15, 283, ["*2. A key for the ON plug"], 14)
txt(15, 276, ["The ON plug alone can go into the charge socket and short a cell. With this printed key it cannot, in any direction. While the key is in, the charge socket is filled and covered: ON and charging shut each other out. The pusher of the launcher has room for it."], 10)
c.drawImage(H + "/key.png", 25 * mm, 154 * mm, 160 * mm, 160 * mm * 7.6 / 11)
txt(15, 149, ["*Print", "File on_key_x3_PLA.3mf (three pieces) or on_key.stl, PLA in a bright colour, 0.12 mm layers, 100 % filled, lying as it is in the file, support on, brim on. 0.5 g each.", "It is 13.6 x 13.3 x 9.2 mm. The tongue is 1.4 mm thick: break the support off with tweezers, not with force.", "",
  "*Put it together (dart not needed)", "1. The ON plug's wire: one piece of 22 AWG, both ends in the plug, a loop about 6 mm long. Bend the loop open so that it slips over the key's peg.", "2. Slip the loop over the peg. The plug lies against the key: its two small ribs look at the tongue, its back lies flat on the bar.", "3. A small drop of glue between plug and key (hot glue or superglue). No glue on the plug's front. The loop holds it if the glue breaks.", "",
  "*Try it: NO CELL in the dart", "1. Key into both sockets: it goes in straight by hand, until the plug clicks. Too tight: scrape the tongue, never the socket.", "2. Beep: narrow socket pin to pin beeps. Wide socket: no pin beeps to any other pin.", "3. Try every wrong way: turned over, shifted to the wide socket. It must stop before the plug enters. If it enters: do not use it, tell us.", "4. Pull the key ten times. Plug and key stay together.", "5. Put the empty dart in the launcher: the tail still lies flat on the pusher.", "",
  "*From then on", "Key in = ON. Key out: tape or the charge lead on the wide socket. Never use an ON plug without a key; throw a spare one away.", "",
  "*What is calculated and what is not", "Checked on the 3D models of dart round 10 and of the launcher in all 767 positions: nothing touches, also when printed 0.3 mm a side too fat or too thin. Turned or tilted up to 12 degrees the plug stays 4.7 mm back; it needs 4.95 mm to go in fully. Pins cannot reach it. The inside of the sockets is read off the maker's drawing, copies may differ. That is why the try without cells comes first. Nothing is printed yet."], 9.5, 4.7)
c.save()
