"""Pictures of the guide, from the same solids as the print file: python guide_pic.py -> guide.png"""
from guide_cad import *
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
from matplotlib.colors import to_rgb
def faces(s, sz=6.):
    m = Q.tm(s); v, f = trimesh.remesh.subdivide_to_size(m.vertices, m.faces, sz); return np.asarray(v), np.asarray(f)
def scene(ax, parts, V, off=(0, 0)):
    T, C, D = [], [], []
    for (v, f), col, al, pre in parts:
        p = (np.array([pre(q) for q in v]) if pre else v) @ V.T; t = p[f]; n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); n /= np.linalg.norm(n, axis=1)[:, None] + 1e-12; k = n[:, 2] > 0
        b = np.clip(n[k] @ np.array([-.4, .6, .7]), 0, 1); T.append(t[k]); C.append(np.c_[np.clip(np.array(to_rgb(col)) * (.45 + .6 * b[:, None]), 0, 1), np.full(k.sum(), al)]); D.append(t[k][:, :, 2].mean(1))
    T, C, D = np.concatenate(T), np.concatenate(C), np.concatenate(D); o = np.argsort(D); ax.add_collection(PolyCollection(T[o][:, :, :2] + np.array(off), facecolors=C[o], edgecolors=np.c_[C[o][:, :3], C[o][:, 3] * .8], linewidths=.15))
def view(az, el):
    a, e = np.radians(az), np.radians(el); Rz = np.array([[np.cos(a), -np.sin(a), 0], [np.sin(a), np.cos(a), 0], [0, 0, 1]]); return np.array([[1, 0, 0], [0, np.sin(e), np.cos(e)], [0, -np.cos(e), np.sin(e)]]) @ Rz
B, G, S_, W = "#2a78d6", "#d9dde2", "#b23a48", "#8cc7e8"
def down(s, d, a=0): return s.rotate((0, 0, a)).translate((0, 0, -d))
if __name__ == "__main__":
    st, ro, dr = stand(), rod(), drill("R"); top = HUB_BACK + P["scale"]; ro = ro.rotate((0, 0, min(((ro.rotate((0, 0, a)) ^ dr).volume(), a) for a in range(0, 60, 2))[1]))
    cap = Q.cyl(15, top, top + 14); bot = bottle(0) - Q.cyl(16, 0, top + 14.2); wat = bot ^ Q.cyl(40, 0, top + 58)
    f, ax = plt.subplots(figsize=(13.5, 7.2), dpi=150)
    def lab(t, p, q, ha="left"): ax.annotate(t, p, q, ha=ha, va="center", fontsize=11.5, arrowprops=dict(arrowstyle="-", color="#52514e", lw=1))
    V = view(28, 14); d = 20; ground = lambda s: s ^ M.cube((400, 400, 400)).translate((-200, -200, 0))
    ax.fill([-120, 130, 105, -95], [-24, -24, 22, 22], color="#dcc9a6", lw=0)
    scene(ax, [(faces(st), G, 1, None), (faces(ground(down(dr, d))), S_, 1, None), (faces(down(ro, d)), B, 1, None), (faces(down(cap, d)), "#444a52", 1, None), (faces(down(bot, d), 15), W, .55, None)], V)
    ax.text(0, -44, "UPRIGHT: three feet", ha="center", fontsize=13)
    lab("half litre bottle, upside down:\nwater makes the weight", (30, 240), (52, 262)); lab("its own cap, screwed on\nwith one M3 x 8: turn here", (15, 152), (52, 170)); lab("blue rod: the number level with\nthe edge of the tube is the depth", (10, 92), (52, 118)); lab("your drill, not changed", (-6, 36), (-140, 60)); 
    X = 300; Vl = view(118, 10); d = 20; low = lambda s: s ^ M.cube((600, 600, 600)).translate((-300, 0, -300)).rotate((45, 0, 0)).translate((0, -P["pivot"], 0))
    ax.fill([X - 130, X + 200, X + 185, X - 115], [-20, -20, 14, 14], color="#dcc9a6", lw=0)
    dd = d + P["pivot"]
    scene(ax, [(faces(st), G, 1, tilt), (faces(low(down(dr, dd))), S_, 1, tilt), (faces(down(ro, dd)), B, 1, tilt), (faces(down(cap, dd)), "#444a52", 1, tilt), (faces(down(bot, dd), 15), W, .55, tilt), (faces(PEN()), "#f0b429", 1, tilt)], Vl, (X, 0))
    ax.text(X + 40, -44, "LEANING 45 degrees: two feet and a pencil", ha="center", fontsize=13); Lp = pencil_end(); 
    u = math.radians(P["pen_up"]); q = Vl @ tilt((P["pen_x"], -5.5 - .6 * Lp * math.cos(u), P["pen_z"] + .6 * Lp * math.sin(u))); lab("new pencil, sticks\nout 12.7 cm", (X + q[0], q[1]), (X + 150, 62))
    ax.set_xlim(-150, 540); ax.set_ylim(-55, 345); ax.set_aspect("equal"); ax.axis("off"); f.tight_layout(pad=.3); f.savefig(HERE + "/guide.png"); plt.close(f)
    f, ax = plt.subplots(figsize=(11, 3.6), dpi=150); side = np.array([[0, 0, 1], [1, 0, 0], [0, 1, 0.]]); front = np.array([[0, 0, 1.], [1, 0, 0], [0, -1, 0]]); front = np.array([[0, 0, 1.], [-1, 0, 0], [0, -1, 0]])
    half = lambda s: s ^ M.cube((100, 100, 400)).translate((-50, 0, -50))
    scene(ax, [(faces(half(dr), 3), S_, 1, None), (faces(ro, 2.), B, 1, None)], front, (0, 0)); scene(ax, [(faces(half(dr), 3), S_, 1, None), (faces(ro.translate((0, 0, 45)), 2.), B, 1, None)], front, (0, 45))
    def lab(t, p, q, ha="center"): ax.annotate(t, p, q, ha=ha, va="center", fontsize=11, arrowprops=dict(arrowstyle="-", color="#52514e", lw=1))
    lab("six-sided end goes into\nthe nut pocket of the drill", (105, 45), (80, 72)); lab("brass insert in this end", (203, 45), (212, 72)); lab("drill, cut open", (40, -7), (40, -20)); lab("pushed together, no glue", (110, -9), (125, -20))
    ax.set_xlim(-5, 240); ax.set_ylim(-26, 80); ax.set_aspect("equal"); ax.axis("off"); f.tight_layout(pad=.3); f.savefig(HERE + "/guide_fit.png")
