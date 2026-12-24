"""The six pictures of the page, scoop from its real drawing (../one_scoop/scoop_cad.py, middle size).  python pictures.py"""
import os, sys, math, json; H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H+"/../one_scoop"); sys.dont_write_bytecode = True
import numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt; from matplotlib.collections import PolyCollection; from matplotlib.patches import Polygon, Circle, Rectangle, FancyArrowPatch
import scoop_cad as SC
P = SC.par(); M = SC.solid(P); E = SC.eye(P)/10; V = M.vertices/10; F = M.faces; NOSE = np.array([P["L"]/10, 0, -.05]); SAND, DARK, RED, INK = "#ead7a8", "#d5bb7d", "#c23b2e", "#222"; plt.rcParams.update({"font.family": "Liberation Sans", "font.size": 10})
def pose(deg, nose=(0, 0)):
    """cm; blade dips deg toward +x, the nose tip at (x, z)"""
    a = math.radians(-deg); R = np.array([[math.cos(a), 0, -math.sin(a)], [0, 1, 0], [math.sin(a), 0, math.cos(a)]]); t = np.array([nose[0], 0, nose[1]])-R@NOSE; return V@R.T+t, R@E+t
def draw(ax, v, top=False, z=5, alpha=1.):
    i, j, k = (0, 1, 2) if top else (0, 2, 1); T = v[F]; n = np.cross(T[:, 1]-T[:, 0], T[:, 2]-T[:, 0]); n /= np.linalg.norm(n, axis=1)[:, None]+1e-12; s = 1 if top else -1; keep = n[:, k]*s > 0; o = np.argsort(T[keep][:, :, k].mean(1)*s)
    L = np.clip(.45+.55*np.abs(n[keep]@np.array([.35, .45, .8])), 0, 1)[o]; c = np.array([.91, .45, .13]); ax.add_collection(PolyCollection(T[keep][o][:, :, [i, j]], facecolors=np.c_[L[:, None]*c, np.full(len(L), alpha)], edgecolors="none", antialiased=False, zorder=z))
def new(w, h, x, y): f, ax = plt.subplots(figsize=(w, h)); ax.set_xlim(*x); ax.set_ylim(*y); ax.set_aspect("equal"); ax.axis("off"); f.subplots_adjust(0, 0, 1, 1); return f, ax
def arr(ax, a, b, c=INK, s="-|>", w=1.6, z=9): ax.add_patch(FancyArrowPatch(a, b, arrowstyle=s, mutation_scale=13, color=c, lw=w, zorder=z, shrinkA=0, shrinkB=0))
def txt(ax, x, y, s, c=INK, ha="center", **k): ax.text(x, y, s, color=c, ha=ha, va="center", zorder=12, **k)
def dim(ax, a, b, y, s, dy=2.4): arr(ax, (a, y), (b, y), s="<|-|>", w=1.1); txt(ax, (a+b)/2, y+dy, s)
def rover(ax, x, z=0, up=True):
    """seen from the side, rear at x, drives to +x, wheels 9.5 cm"""
    ax.add_patch(Rectangle((x+1, z+5.5), 32, 6, fc="#8fa3b5", ec=INK, lw=1, zorder=6))
    for c in (x+5, x+29): ax.add_patch(Circle((c, z+4.75), 4.75, fc="#444", ec=INK, zorder=7)); ax.add_patch(Circle((c, z+4.75), 1.2, fc="#ddd", ec="none", zorder=8))
    ax.add_patch(Circle((x-.5, z+5), 1., fc=RED, ec=INK, lw=.6, zorder=8))
def save(f, n): f.savefig(f"{H}/img/{n}.png", dpi=220); plt.close(f)
q = json.load(open(H+"/pose.json"))["140 g"]; W = (3.45, 1.9)
flat = math.degrees(math.atan2(E[2]-NOSE[2], NOSE[0]-E[0])) if NOSE[0] > E[0] else 180-math.degrees(math.atan2(E[2]-NOSE[2], E[0]-NOSE[0]))
def onground():                                     # nose and line end both on the sand
    from scipy.optimize import brentq
    d = brentq(lambda d: pose(d)[1][2]-.9, 20, 89); return d
D0 = onground()
# 1 lay it
f, ax = new(*W, (-16, 38), (-8, 21.7)); ax.add_patch(Rectangle((-20, -9), 70, 9, fc=SAND, ec="none")); v, e = pose(D0, (0, -.2)); draw(ax, v)
arr(ax, (14, 14), (35, 14)); txt(ax, 24.5, 17, "to the soft place"); ax.annotate("nose", (0, 0), (-9, -4.5), arrowprops=dict(arrowstyle="-", lw=.8), ha="center", va="center", zorder=12); ax.annotate("line end", (e[0], e[2]), (e[0]+10, -4.5), arrowprops=dict(arrowstyle="-", lw=.8), ha="center", va="center", zorder=12); save(f, "1")
# 2 pull it in by hand
f, ax = new(*W, (-30, 226), (-46, 95)); ax.add_patch(Rectangle((-40, -50), 300, 50, fc=SAND, ec="none")); v, e = pose(q["blade"]*-1, (0, -q["tip"]/10)); draw(ax, v); ax.plot([e[0], 200], [e[2], 18], color=RED, lw=1.8, zorder=6); ax.add_patch(Rectangle((196, 12), 20, 11, fc="#fff", ec=INK, zorder=8)); txt(ax, 206, 17.5, "2.5", fontsize=8.5); arr(ax, (180, 48), (218, 48)); txt(ax, 218, 62, "1 cm a second", ha="right")
arr(ax, (175, 0), (175, 15), s="<|-|>", w=1); txt(ax, 172, 30, "hand under 20 cm", ha="right"); dim(ax, e[0], 196, -16, "2 m of cord", dy=-13); save(f, "2")
# 3 how it sits, and the line must stay flat
f, ax = new(*W, (-20, 46), (-13, 23.3)); v, e = pose(q["blade"]*-1, (0, -q["tip"]/10)); ax.add_patch(Rectangle((-25, -14), 80, 14, fc=SAND, ec="none", zorder=1)); draw(ax, v, z=3); ax.add_patch(Rectangle((-25, -14), 80, 14, fc=SAND, ec="none", alpha=.45, zorder=4)); ax.plot([-25, 55], [0, 0], color=DARK, lw=1.5, zorder=5)
for d, c, s in ((4, "#2b7a3d", "flat: holds"), (12, "#b07a00", "12°: just"), (30, RED, "30°: comes out at 1 kg")):
    a = math.radians(d); L = 24 if d < 30 else 21; b = (e[0]+L*math.cos(a), e[2]+L*math.sin(a)); ax.plot([e[0], b[0]], [e[2], b[1]], color=c, lw=2, zorder=7, ls="-" if d < 30 else "--"); txt(ax, *((b[0]-1, b[1]-3.0) if d == 4 else (b[0]+.6, b[1]+1.6) if d == 12 else (b[0]-3, b[1]+2)), s, c=c)
arr(ax, (-12, 0), (-12, -q["tip"]/10), s="<|-|>", w=1); txt(ax, -13, -9.6, "7 cm"); save(f, "3")
# 4 the places, from the side
f, ax = new(*W, (-24, 256), (-42, 112)); ax.add_patch(Polygon([(-40, -50), (-40, 0), (150, 0), (165, -4), (270, -4), (270, -50)], fc=SAND, ec="none")); ax.add_patch(Polygon([(150, 0), (165, -4), (270, -4), (270, -22), (160, -22)], fc=DARK, ec="none")); txt(ax, 210, -13, "soft place"); draw(ax, v, z=3); ax.plot([e[0], 95], [e[2], 5], color=RED, lw=1.6, zorder=6); rover(ax, 96); arr(ax, (134, 10), (156, 10)); dim(ax, e[0], 96, 38, "0.8 m or more", dy=11); dim(ax, 0, 150, 72, "1.5 m", dy=11)
save(f, "4")
# 5 from above: stay in the wedge
f, ax = new(*W, (-30, 420), (-124, 124)); ax.add_patch(Rectangle((-40, -130), 480, 260, fc=SAND, ec="none")); ax.add_patch(Rectangle((150, -130), 300, 260, fc=DARK, ec="none")); t = math.tan(math.radians(15)); ax.add_patch(Polygon([(20, 0), (440, 420*t), (440, -420*t)], fc="#cfe5c4", ec="none", zorder=2)); vt, et = pose(q["blade"]*-1, (0, 0)); draw(ax, vt, top=True, z=5)
def top(x, y, d, c="#8fa3b5"):
    R = matplotlib.transforms.Affine2D().rotate_deg(d).translate(x, y)+ax.transData
    ax.add_patch(Rectangle((0, -8), 33, 16, fc=c, ec=INK, zorder=6, transform=R)); [ax.add_patch(Rectangle((u, w), 9.5, 4, fc="#444", ec="none", zorder=7, transform=R)) for u in (0, 24) for w in (-13, 9)]
top(300, 25, 6); ax.plot([et[0], 300], [0, 25], color=RED, lw=1.6, zorder=6); txt(ax, 212, -28, "15° to each side = 27 cm for each metre", fontsize=9); top(300, -100, 0, "#e3b0aa"); txt(ax, 285, -100, "too far to the side", c=RED, ha="right"); txt(ax, 285, 96, "soft place"); save(f, "5")
# 6 out again
f, ax = new(*W, (-20, 46), (-13, 23.3)); ax.add_patch(Rectangle((-25, -14), 80, 14, fc=SAND, ec="none", zorder=1)); v2, e2 = pose(2, (4, -4.5)); draw(ax, v, z=3, alpha=.25); draw(ax, v2, z=4); ax.add_patch(Rectangle((-25, -14), 80, 14, fc=SAND, ec="none", alpha=.4, zorder=5)); arr(ax, (e2[0]+4, e2[2]-2), (e2[0]+4, e2[2]+10), c="#2b7a3d", w=2.4); txt(ax, e2[0]+6, e2[2]+6, "lift the line end\nstraight up", ha="left"); txt(ax, 30, -7, "under 1 kg", ha="center"); save(f, "6")
f, axs = plt.subplots(3, 2, figsize=(10, 8.4)); [(a.imshow(plt.imread(f"{H}/img/{i}.png")), a.set_title(i), a.axis("off")) for i, a in enumerate(axs.flat, 1)]; f.tight_layout(); f.savefig(sys.argv[1] if len(sys.argv) > 1 else "/dev/null", format="png", dpi=110)
