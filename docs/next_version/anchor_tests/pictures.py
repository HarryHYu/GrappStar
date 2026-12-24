"""Pictures of the finished pieces, from the files in stl/ (run pieces.py first)."""
import os, sys, math, numpy as np, trimesh
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt; from matplotlib.patches import Polygon, FancyArrowPatch, Rectangle, Circle
from matplotlib.collections import PolyCollection
HERE = os.path.dirname(os.path.abspath(__file__)); IMG = HERE + "/img/"; plt.rcParams["font.family"] = "Liberation Sans"
import pieces as Q
NAMES = dict(thick_stick="thick stick", long_screw="long screw", wide_screw="wide screw", middle_stick="middle stick", thin_stick="thin stick", dart_drill="dart's drill", plate="plate", flat_plough="flat plough", folded_plough="folded plough")
BLUE, GREEN, GOLD = np.array([95, 143, 196]) / 255, np.array([106, 168, 79]) / 255, np.array([215, 154, 43]) / 255
COL = dict(thick_stick=BLUE, long_screw=BLUE, wide_screw=BLUE, middle_stick=np.array([140, 140, 145]) / 255, thin_stick=GREEN, dart_drill=GREEN, plate=GOLD, flat_plough=GOLD, folded_plough=GOLD)
def cam(az, el):
    a, e = math.radians(az), math.radians(el); f = -np.array([math.cos(e) * math.cos(a), math.cos(e) * math.sin(a), math.sin(e)]); r = np.cross(f, [0, 0, 1]); r /= np.linalg.norm(r); return np.array([r, np.cross(r, f), -f])
def draw(ax, m, col, az=-60, el=18, at=(0, 0), T=None):
    """back to front, flat shading"""
    v = np.asarray(m.vertices); v = v if T is None else v @ np.asarray(T).T; C = cam(az, el); p = v @ C.T; F = np.asarray(m.faces); n = np.cross(p[F[:, 1]] - p[F[:, 0]], p[F[:, 2]] - p[F[:, 0]]); L = np.linalg.norm(n, axis=1); k = (n[:, 2] > 0) & (L > 1e-9)
    F, n = F[k], n[k] / L[k][:, None]; o = np.argsort(p[F][:, :, 2].mean(1)); F, n = F[o], n[o]; s = np.clip(.38 + .62 * (n @ (np.array([-.45, .6, .66]) / .9995)), .2, 1.08)
    c = np.clip(np.asarray(col)[None] * s[:, None], 0, 1); ax.add_collection(PolyCollection(p[F][:, :, :2] + np.array(at), facecolors=c, edgecolors=c, linewidths=.25)); q = p[:, :2] + np.array(at); return q.min(0), q.max(0)
def load(n): m = trimesh.load(f"{HERE}/stl/{n}.stl"); return trimesh.Trimesh(*trimesh.remesh.subdivide_to_size(m.vertices, m.faces, 2.5), process=False)      # small triangles: the drawing order is then right
DOWN = np.diag([1, -1, -1])                                    # point down, as in the ground
def ready(n):
    if n == "folded_plough":
        m = load(n); s = trimesh.intersections.slice_mesh_plane(m, [0, 0, 1], [0, 0, Q.FOOT[1] + .01], cap=True); return s
    return load(n)

def all_pieces():
    fig, ax = plt.subplots(figsize=(13.2, 5.2)); x = 0
    for n in NAMES:
        m = ready(n); T = DOWN if n in Q.UP else np.eye(3) if n != "folded_plough" else np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]]) @ np.eye(3)
        az, el = (-60, 14) if n in Q.UP else (-50, 32); lo, hi = draw(ax, m, COL[n], az, el, (0, 0), T); ax.collections[-1].remove()
        w = max(hi[0] - lo[0], 26); top = 118 if n in Q.UP else 100; lo, hi = draw(ax, m, COL[n], az, el, (x - lo[0] + (w - hi[0] + lo[0]) / 2, (118 - hi[1]) if n in Q.UP else 70 - hi[1] + 20), T); ax.text(x + w / 2, 124, NAMES[n], ha="center", va="bottom", fontsize=12); x += w + 22
        if n in Q.UP: y = 118 - (Q.GROUND) * math.cos(math.radians(14)) - 2; ax.plot([x - w - 25, x - 19], [y, y], color="#8a5a2b", lw=1.2, ls=(0, (4, 3)))
    ax.text(-4, 118 - Q.GROUND - 1, "ground", ha="right", va="center", color="#8a5a2b", fontsize=11); ax.plot([x - 22 - 50, x - 22], [2, 2], color="k", lw=2); ax.text(x - 47, -3, "5 cm", ha="center", va="top", fontsize=11)
    ax.set_xlim(-32, x - 8); ax.set_ylim(-10, 134); ax.set_aspect("equal"); ax.axis("off"); fig.savefig(IMG + "pieces.png", dpi=170, bbox_inches="tight", pad_inches=.05); plt.close(fig)

def plate_picture():
    fig, ax = plt.subplots(figsize=(6.6, 5)); C = cam(-90, 62); b = np.array([[40, 5, 0], [205, 5, 0], [205, 200, 0], [40, 200, 0]]) @ C.T; ax.add_patch(Polygon(b[:, :2], fc="#e9e9e9", ec="#888"))
    for n in sorted(NAMES, key=lambda n: -Q.PLACE[n][1]): m = load(n); m.apply_translation((*Q.PLACE[n], 0)); draw(ax, m, COL[n], -90, 62)
    for n in NAMES:
        m = load(n); m.apply_translation((*Q.PLACE[n], 0)); v0 = m.vertices[m.vertices[:, 2] < 1][:, 1].min(); lo = (np.array([0, v0, 0]) + m.bounds.mean(0) * [1, 0, 0]) @ C.T; ax.text(lo[0], lo[1] - 3, NAMES[n], ha="center", va="top", fontsize=9.5, zorder=9, bbox=dict(fc="white", ec="none", pad=1, alpha=.85))
    ax.autoscale_view(); ax.set_aspect("equal"); ax.axis("off"); fig.savefig(IMG + "plate.png", dpi=170, bbox_inches="tight", pad_inches=.05); plt.close(fig)
SOIL, WOOD, INK = "#dcc7a6", "#c89f66", "#222"
def ground(ax, x0, x1, deep): ax.add_patch(Rectangle((x0, -deep), x1 - x0, deep, fc=SOIL, ec="none", zorder=-5)); ax.plot([x0, x1], [0, 0], color="#8a5a2b", lw=1.6, zorder=-4)
def scale_and_board(ax, x, y=14, board=True):
    if board:
        ax.add_patch(Rectangle((x - 20, 0), 190, 7, fc=WOOD, ec=INK, lw=.8))
        for i in range(19): ax.plot([x - 15 + 10 * i] * 2, [7, 3.5 if i % 5 else 1.5], color=INK, lw=.7)
    ax.add_patch(Rectangle((x, y - 6.5), 62, 15, fc="#444", ec=INK)); ax.add_patch(Rectangle((x + 8, y - 3), 34, 9, fc="#d7ecd0", ec=INK, lw=.5)); ax.text(x + 25, y + 1.2, "3.42 kg", ha="center", va="center", fontsize=8); ax.plot([x + 62, x + 84], [y] * 2, color=INK, lw=1.6)
    ax.add_patch(FancyArrowPatch((x + 88, y), (x + 140, y), arrowstyle="-|>", mutation_scale=22, lw=3, color="#2a78d6")); return x
def note(ax, t, at, to=None, **k):
    kw = dict(ha="center", va="center", fontsize=11, color=INK); kw.update(k)
    if to is None: ax.text(*at, t, **kw)
    else: ax.annotate(t, to, at, arrowprops=dict(arrowstyle="-", lw=.8, color="#555"), **kw)
def piece(ax, n, at, T, col=None): m = ready(n); return draw(ax, m, COL[n] if col is None else col, -90, 0, at, T)
def finish(fig, ax, name, x, y): ax.set_xlim(*x); ax.set_ylim(*y); ax.set_aspect("equal"); ax.axis("off"); fig.savefig(IMG + name, dpi=170, bbox_inches="tight", pad_inches=.03); plt.close(fig)

def how_upright():
    fig, ax = plt.subplots(figsize=(9, 3.6)); ground(ax, -76, 420, 95); piece(ax, "long_screw", (0, Q.GROUND), DOWN); e = Q.GROUND - Q.CORD
    ax.plot([9, 190], [e, 13], color=INK, lw=1.8); ax.plot([-10, 9], [e, e], color=INK, lw=2.4); scale_and_board(ax, 190, 13)
    note(ax, "cord in the groove, just above the ground", (95, 62), (12, e + 1)); note(ax, "ground line", (-44, 16), (-10, 0)); note(ax, "8 cm deep\n(wide screw 5.5, small ones 6.5)", (92, -62), (5, -72), ha="center"); note(ax, "about 1 m of cord\n(drawn shorter)", (125, 32), (140, 11)); note(ax, "luggage scale", (205, 46), (221, 23))
    note(ax, "pull level:\n1 cm every 2 seconds", (300, 48)); note(ax, "board with centimetre marks", (270, -22), (290, 3)); finish(fig, ax, "how_upright.png", (-78, 385), (-95, 72))
def how_plate():
    fig, ax = plt.subplots(figsize=(9, 3.3)); ground(ax, -80, 420, 95); a = Q.PLATE["side"]
    ax.add_patch(Polygon([(0, 0), (-3, -84), (-9, -84), (-13, 0)], fc="#f6efe2", ec="#8a5a2b", lw=.8, zorder=-3)); m = ready("plate"); T = np.array([[0, 0, -1], [0, 1, 0], [1, 0, 0]]); draw(ax, m, COL["plate"], -90, 0, (-1, -Q.DEEP + a / 2), T)
    y = -Q.DEEP + a / 2; ax.plot([-1, 215], [y, 9], color=INK, lw=1.8); ax.plot([215, 240], [9, 13], color=INK, lw=1.8); scale_and_board(ax, 240, 13, False)
    note(ax, "cut with the spade.\nAfter the plate is in,\ntread it shut", (-46, 42), (-7, -4)); note(ax, "plate stands against\nthe side you pull to", (62, -76), (2, -68)); note(ax, "narrow slit for the cord, 30 cm long, cut with an old knife", (235, -52), (120, -24)); note(ax, "8 cm", (-37, -60)); ax.annotate("", (-20, -80), (-20, 0), arrowprops=dict(arrowstyle="<->", lw=1)); note(ax, "pull level: 1 cm every 2 seconds", (300, 42)); finish(fig, ax, "how_plate.png", (-88, 400), (-95, 64))
def how_plough():
    fig, ax = plt.subplots(figsize=(9, 2.7)); ground(ax, -90, 420, 60); m = ready("flat_plough"); L = 60.; t = math.radians(35)
    B = np.array([[0, 1, 0], [-1, 0, 0], [0, 0, 1]]); R = np.array([[math.cos(t), 0, math.sin(t)], [0, 1, 0], [-math.sin(t), 0, math.cos(t)]]); T = R @ B; tip = T @ np.array([0, L, 0]); at = (-tip[0], -20 - tip[2]); draw(ax, m, COL["flat_plough"], -90, 0, at, T)
    h = T @ np.array([0, Q.PL["tow"][0], Q.PL["t"] + Q.PL["tow"][1]]); hx, hy = h[0] + at[0], h[2] + at[1]; ax.plot([hx, 200], [hy, 13], color=INK, lw=1.8); scale_and_board(ax, 200, 13, False)
    note(ax, "press the point 2 cm in,\nrope hole toward you", (-46, 58), (-22, 12)); note(ax, "keep the cord level and low,\nfirst 60 cm: it digs in. Next 60 cm: that counts", (265, 48)); note(ax, "does it dig in, or skate along the top? Write it down.", (170, -32)); finish(fig, ax, "how_plough.png", (-95, 400), (-52, 74))
def long_screws():
    fig, ax = plt.subplots(figsize=(9, 2.5)); T = np.array([[0, 0, 1], [0, 1, 0], [-1, 0, 0]])
    for i, n in enumerate(("long_screw_right", "long_screw_left")): draw(ax, load(n), BLUE, -90, 0, (0, -34 * i), T); ax.text(-18, -34 * i, ("right", "left")[i], ha="right", va="center", fontsize=12)
    for d in (30, 60, 90, 120, 170): x = 23. + 170 - d; ax.plot([x, x], [-48, 12], color="#8a5a2b", lw=1, ls=(0, (4, 3))); ax.text(x, 14, f"{d} mm", ha="center", va="bottom", fontsize=8.5, color="#8a5a2b")
    finish(fig, ax, "long_screws.png", (-50, 205), (-50, 32))
if __name__ == "__main__": long_screws(); all_pieces(); plate_picture(); how_upright(); how_plate(); how_plough()
