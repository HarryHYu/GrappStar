"""Three pictures. Run after cad.py and fork.py"""
import json, os, math, numpy as np, trimesh
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
from cad import *
IMG = os.path.join(HERE, "../img"); INK, SUB, GRID = "#0b0b0b", "#52514e", "#e1e0d9"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 11, "text.color": INK, "axes.edgecolor": SUB})
COL = dict(steel="#8d99a6", ppa="#3a3f46", petg="#e8a33d", bought="#4d8f5b"); parts, h = build()
def shade(ax, ms, M, light=(.3, -.5, .81), off=(0, 0), sc=1.):
    """own flat renderer: M turns the model to the picture (x right, y up, z to the eye); painter's order"""
    tr, c = [], []
    for m, col, al in ms:
        v = m.vertices @ M.T; f = m.faces; n = m.face_normals @ M.T; k = n[:, 2] > 0; q = v[f[k]]; s = np.clip(n[k] @ np.array(light) / np.linalg.norm(light), 0, 1); base = np.array(matplotlib.colors.to_rgb(col))
        for t, b in zip(q, s): tr.append(t); c.append((*np.clip(base * (.5 + .55 * b) + .12 * b, 0, 1), al))
    tr = np.array(tr); o = np.argsort(tr[:, :, 2].max(1) + tr[:, :, 2].mean(1)); from matplotlib.collections import PolyCollection
    c = np.array(c)[o]; ax.add_collection(PolyCollection(tr[o][:, :, :2] * sc + np.array(off), facecolors=c, edgecolors=c, linewidths=.25))
def pic1():
    fig, ax = plt.subplots(figsize=(13, 7.2), dpi=150); top = np.array([[1, 0, 0], [0, 1, 0], [0, 0, 1.]])
    inner = [(m.slice_plane([0, 0, 3.8], [0, 0, -1], cap=False) if n == "body" else m, COL[mat], 1) for n, (m, mat, _) in parts.items() if n != "tail_ring"]
    inner = [(m, "#2f6fb0" if n == "battery" else c, a) for (m, c, a), n in zip(inner, [k for k in parts if k != "tail_ring"])]
    shade(ax, inner, top); ax.add_patch(plt.Rectangle((P["body_x"] + P["body_len"] + 10 - P["ring_c"], -44), P["ring_c"], 88, fill=False, ec=COL["petg"], lw=2, ls="--"))
    def lab(t, p, q, ha="center"): ax.annotate(t, p, q, ha=ha, va="center", arrowprops=dict(arrowstyle="-", color=SUB, lw=1), fontsize=11)
    lab("two steel rods, 4 mm,\nsharp at the end", (4, 15), (12, 47)); lab("printed threads, 16 mm wide,\none left, one right", (60, 21), (75, 52)); lab("cross plate: the line\nis tied here", (173, -20), (171, -47)); ax.plot([174, 150, 128], [0, 2, -38], color="#c0392b", lw=0)
    lab("two gears keep both\nscrews in step", (180.5, 29), (165, 62)); lab("ramps lift the body 8 mm,\nthen it drops: hammer", (188, -21), (206, -64)); lab("two motors\n10 g each", (242, 19), (232, 64)); lab("battery and\nboards between", (240, -2), (261, -62)); lab("tail ring\n(cut line)", (272, -44), (300, -58))
    ax.plot([0, 170], [-31, -31], color=INK, lw=1); [ax.plot([a, a], [-33, -29], color=INK, lw=1) for a in (0, 170)]; ax.text(72, -36, "170 mm go into the ground", ha="center", fontsize=11)
    ax.set_xlim(-12, 322); ax.set_ylim(-76, 76); ax.set_aspect("equal"); ax.axis("off"); ax.set_title("The fork dart seen from above, body opened. 133 g, calculated from the drawing", loc="left", fontsize=14); fig.tight_layout(); fig.savefig(IMG + "/1_fork_dart.png"); plt.close(fig)
def pic2():
    fig, axs = plt.subplots(1, 3, figsize=(14, 5.6), dpi=150); lean = math.radians(20)
    for ax, (d, title, txt) in zip(axs, ((32, "1  It lands on its points", "The throw drives the points in,\nabout 30 mm in garden soil.\nLine loose: under 0.6 N."), (95, "2  It turns and hammers", "The screws turn against each other.\nThe body drops on them 3 times a turn.\nAbout 20 to 40 seconds."), (170, "3  The rover pulls", "The line pulls at the ground,\non the cross plate, not on a motor.\nTo let go: turn backwards."))):
        ax.add_patch(plt.Rectangle((-170, -190), 340, 190, color="#d9c4a3", lw=0)); ax.plot([-170, 170], [0, 0], color="#7a5c33", lw=2)
        a = np.array([math.sin(lean), -math.cos(lean)]); ex = -a; ez = np.array([math.cos(lean), math.sin(lean)])          # dart axis; the prongs stand one behind the other here
        M = np.array([[ex[0], 0, 0], [ex[1], 0, 0], [0, 0, 0.]]); M[:2, 1] = ez * .82; M[:2, 2] = ez * .57; w = np.cross(M[:, 0], np.array([*ez, 0])); M[2, 1] = -.57 * np.sign(w[2]); M[2, 2] = .82 * np.sign(w[2])
        if np.linalg.det(M) < 0: M[2] *= -1
        shade(ax, [(m, COL[mat], 1) for n, (m, mat, _) in parts.items()], M, off=a * d)
        t = a * d + ex * 174
        if d == 170: ax.annotate("", (-165, t[1] + 8), t, arrowprops=dict(arrowstyle="-|>", color="#c0392b", lw=2.5)); ax.text(-160, t[1] + 14, "to the rover", color=INK, fontsize=10)
        else: xs = np.linspace(-168, t[0], 60); ax.plot(xs, 3 + (t[1] - 3) * ((xs + 168) / (t[0] + 168)) ** 5, color="#c0392b", lw=1.6)
        ax.set_xlim(-170, 170); ax.set_ylim(-190, 262); ax.set_aspect("equal"); ax.axis("off"); ax.set_title(title, loc="left", fontsize=13); ax.text(-170, -203, txt, va="top", fontsize=11)
    fig.subplots_adjust(.02, .16, .99, .92, .06); fig.savefig(IMG + "/2_how_it_goes_in.png"); plt.close(fig)
def pic3():
    f = json.load(open(os.path.join(HERE, "fork.json"))); now = {"dry sand": (3, 6, 14), "damp sand": (8, 14, 25), "dug bed": (10, 17, 28), "settled loam": (20, 38, 60)}
    fig, ax = plt.subplots(figsize=(11, 5.6), dpi=150); S = list(f)[:5]
    for i, s in enumerate(S):
        y = -i * 1.0; rows = [("#2a78d6", f[s]["hammer"]["hold"][:3], .27), ("#eb6834", f[s]["plain"]["hold"][:3], 0)] + ([("#8a8983", now[s], -.27)] if s in now else [])
        for c, (lo, b, hi), dy in rows: ax.plot([lo, hi], [y + dy] * 2, color=c, lw=2, solid_capstyle="round"); ax.plot(b, y + dy, "o", color=c, ms=9, mec="white", mew=1.5); ax.text(hi + 1.5, y + dy, f"{b:.0f} N", va="center", color=SUB, fontsize=10)
        if s not in now: ax.text(3, y - .27, "today: no value, drills stop part way", va="center", color=SUB, fontsize=10)
    for c, l in (("#2a78d6", "fork with hammer, 133 g"), ("#eb6834", "same fork without hammer"), ("#8a8983", "today's dart, 253 g")): ax.plot([], [], "o-", color=c, label=l, lw=2, ms=8)
    ax.legend(frameon=False, loc="upper right"); ax.set_yticks([-i for i in range(5)], S); ax.set_xlim(0, 128); ax.set_ylim(-4.6, .6); ax.grid(axis="x", color=GRID, lw=.8); ax.set_axisbelow(True); [ax.spines[k].set_visible(False) for k in ("top", "right", "left")]; ax.tick_params(length=0)
    ax.set_xlabel("holding force in N (dot = best estimate, line = likely range). Calculated, never tested"); ax.set_title("Without the hammer it stays shallow in firm soil and holds little", loc="left", fontsize=14); fig.tight_layout(); fig.savefig(IMG + "/3_hold.png"); plt.close(fig)
if __name__ == "__main__":
    from multiprocessing import Process
    q = [Process(target=t) for t in (pic1, pic2, pic3)]; [p.start() for p in q]; [p.join() for p in q]
