#!/usr/bin/env python3
"""The whole dart with its main sizes: one view from the side, drills down, and one from above, drills folded. Plain black on white.
    python3 docs/build/dart_drawing/make.py      writes dart_sizes.png (for the README) and DART_SIZES.pdf (one A4 page, scale 1 : 1)
Every line comes from the true shapes (kedge/out37, the plastic dart that is printed), every size is measured in them here. Nothing is typed in."""
import json, math, os, sys, numpy as np
from numba import njit
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
H = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(H + "/../../.."); O = ROOT + "/kedge/out37/"; J = json.load(open(O + "parts.json")); PP = {p["name"]: p for p in J["parts"]}; FLOOR = -J["ground"]
PIX = .05                                                                 # mm for one dot
LEAVE = ("tow_line", "drill_lead_L_span", "drill_lead_R_span", "drill_lead_L", "drill_lead_R", "drill_leg_L_lead", "drill_leg_R_lead", "jst_plug", "xiao_antenna", "antenna")          # rope, wires, the plug that is pulled out


def place(v, p, down):
    """a point of a part to its place in the dart; down = 1: drill arms on their stops"""
    while p:
        a = math.radians(p["deg"][1] * down * p.get("sgn", 1)) if p.get("joint") == "deploy" else 0.; c, s = math.cos(a), math.sin(a)
        v = v @ np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]]).T + p["pos"]; p = PP[p["parent"]] if p.get("parent") else None
    return v


def dart(down):
    out = []
    for i, p in enumerate(J["parts"]):
        if p["name"] in LEAVE: continue
        z = np.load(O + p["name"] + ".npz"); out.append((i + 1, p["name"], place(z["v"].astype(float), p, down) + (0, 0, FLOOR), z["f"]))
    return out


@njit(cache=True)
def paint(T, N, k, D, I, Q):
    for t in range(T.shape[0]):
        x0, y0, z0, x1, y1, z1, x2, y2, z2 = T[t]; d = (x1 - x0) * (y2 - y0) - (x2 - x0) * (y1 - y0)
        if abs(d) < 1e-9: continue
        for i in range(max(0, int(math.ceil(min(y0, y1, y2)))), min(D.shape[0] - 1, int(max(y0, y1, y2))) + 1):
            for j in range(max(0, int(math.ceil(min(x0, x1, x2)))), min(D.shape[1] - 1, int(max(x0, x1, x2))) + 1):
                u = ((j - x0) * (y2 - y0) - (x2 - x0) * (i - y0)) / d; w = ((x1 - x0) * (i - y0) - (j - x0) * (y1 - y0)) / d
                if u < -1e-6 or w < -1e-6 or u + w > 1 + 1e-6: continue
                z = z0 + u * (z1 - z0) + w * (z2 - z0)
                if z > D[i, j]: D[i, j] = z; I[i, j] = k; Q[i, j] = N[t]


def lines(parts, ax, box):
    """ax: which axes go right, up and to the eye, with sign. Gives a picture of the visible edges"""
    x0, x1, y0, y1 = box; w, h = int((x1 - x0) / PIX), int((y1 - y0) / PIX); D = np.full((h, w), -1e9); I = np.zeros((h, w), np.int64); Q = np.zeros((h, w, 3))
    for k, n, v, f in parts:
        q = np.stack([s * v[:, a] for a, s in ax], 1); t = q[f]; m = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); m /= np.maximum(np.linalg.norm(m, axis=1), 1e-12)[:, None]; m *= np.where(m[:, 2] < 0, -1, 1)[:, None]
        t = t.copy(); t[:, :, 0] = (t[:, :, 0] - x0) / PIX; t[:, :, 1] = (t[:, :, 1] - y0) / PIX; paint(t.reshape(-1, 9), m, k, D, I, Q)
    E = np.zeros((h, w), bool); soft = [k for k, n, _, _ in parts if n.endswith("auger")]          # the thread is made of many small faces
    for a in (0, 1):
        s = [slice(None)] * 2; r = [slice(None)] * 2; s[a] = slice(0, -1); r[a] = slice(1, None); s, r = tuple(s), tuple(r); jump = np.abs(D[s] - D[r]); steep = PIX * 1.5 * np.maximum(np.hypot(*Q[s][..., :2].transpose(2, 0, 1)) / np.maximum(Q[s][..., 2], .02), np.hypot(*Q[r][..., :2].transpose(2, 0, 1)) / np.maximum(Q[r][..., 2], .02))
        E[s] |= (I[s] == 0) != (I[r] == 0); E[s] |= (I[s] > 0) & (I[r] > 0) & ((jump > .25 + steep) | ((Q[s] * Q[r]).sum(-1) < np.where(np.isin(I[s], soft), math.cos(math.radians(34)), math.cos(math.radians(24)))) & (jump < 2))
    F = E.copy(); F[1:] |= E[:-1]; F[:, 1:] |= E[:, :-1]; S = (I > 0); O_ = np.zeros_like(S); O_[1:-1, 1:-1] = S[1:-1, 1:-1] & ~(S[:-2, 1:-1] & S[2:, 1:-1] & S[1:-1, :-2] & S[1:-1, 2:])
    for _ in range(3): O_[1:] |= O_[:-1].copy(); O_[:, 1:] |= O_[:, :-1].copy()          # the outline is thicker
    return F | O_


def sizes():
    up, dn = dart(0), dart(1); box = lambda P, only=None: (lambda v: (v.min(0), v.max(0)))(np.concatenate([q[2] for q in P if only is None or q[1] in only])); a, b = box(up); g = lambda P, n: next(q[2] for q in P if q[1] == n)
    drill = g(dn, "drill_leg_L_auger"); tip = drill[drill[:, 2].argmin()]; root = place(np.zeros((1, 3)), PP["drill_leg_L"], 1)[0] + (0, 0, FLOOR); z = np.load(O + "drill_leg_L_auger.npz")["v"]; thread = z[(z[:, 0] > 50) & (z[:, 0] < 80)]
    line = np.load(O + "tow_line.npz")["v"]; hull = box(up, ("frame", "cover_top", "cover_belly", "nose", "tail_plate"))
    return dict(length=b[0] - a[0], width=b[1] - a[1], height=b[2] - a[2], thread=2 * float(np.hypot(thread[:, 1], thread[:, 2]).max()), apart=2 * float(root[1]), deep=-float(tip[2]), angle=PP["drill_leg_L"]["deg"][1], arm=float(np.hypot(tip[0] - root[0], tip[2] - root[2])),
                axle=float(root[0] - a[0]), axle_up=float(root[2]), rope=float(line[line[:, 0] > 158][:, 2].mean() + FLOOR), tip=tip, root=root, a=a, b=b, mass=json.load(open(O + "mass_props.json"))["totals"]["folded"]["mass_g"], up=up, dn=dn)


def dim(ax, p, q, text, off, away=0, size=8.5, side=1):
    """a size line from p to q, moved by off (x, y); thin helper lines from the dart to it"""
    p, q, o = np.array(p, float), np.array(q, float), np.array(off, float); K = dict(color="black", lw=.45); a, b = p + o, q + o
    for r, s in ((p, a), (q, b)):
        d = s - r; L = np.hypot(*d)
        if L > 1.5: d /= L; ax.plot([r[0] + d[0], s[0] + d[0]], [r[1] + d[1], s[1] + d[1]], **K)
    ax.annotate("", a, b, arrowprops=dict(arrowstyle="<|-|>", lw=.6, color="black", mutation_scale=6, shrinkA=0, shrinkB=0)); m = (a + b) / 2; flat = abs(a[0] - b[0]) > abs(a[1] - b[1])
    ax.text(m[0] + (0 if flat else 1.6 * side), m[1] + (1.0 if flat else 0), text, ha="center" if flat else ("left" if side > 0 else "right"), va="bottom" if flat else "center", fontsize=size)


def draw(z):
    plt.rcParams["font.family"] = ["Liberation Sans"]; n = lambda v: f"{v:.0f} mm"; n1 = lambda v: f"{v:.1f} mm"; W, HH = 210, 297; f = plt.figure(figsize=(W / 25.4, HH / 25.4)); x = lambda b, y, h: f.add_axes([0, y / HH, 1, h / HH])
    X = (-24., 186.); A, B = x(0, 158, 108), x(0, 52, 92)
    for q, lim in ((A, (-58, 50)), (B, (-46, 46))): q.set_xlim(*X); q.set_ylim(*lim); q.set_aspect("equal"); q.axis("off")
    show = lambda q, im, b: q.imshow(np.where(im[..., None], [0, 0, 0, 255], [255, 255, 255, 0]).astype(np.uint8), extent=b, origin="lower", interpolation="antialiased", zorder=3)
    b = (-2., 164., -50., 46.); show(A, lines(z["dn"], ((0, 1), (2, 1), (1, -1)), b), b); b = (-2., 164., -36., 36.); show(B, lines(z["up"], ((0, 1), (1, 1), (2, 1)), b), b)
    t, r = z["tip"], z["root"]; A.plot(X[:1] + (172,), [0, 0], color="black", lw=.6, ls=(0, (6, 3))); A.text(-23, -1.2, "ground", fontsize=8, va="top")
    dim(A, (z["a"][0], 0), (z["a"][0], z["height"]), n(z["height"]), (-9, 0), side=-1)
    A.plot([r[0], r[0]], [r[2], 47.5], color="black", lw=.45, ls=(0, (8, 2, 2, 2))); A.plot([0, 0], [22, 47.5], color="black", lw=.45); A.annotate("", (0, 46.5), (r[0], 46.5), arrowprops=dict(arrowstyle="<|-|>", lw=.6, color="black", mutation_scale=6, shrinkA=0, shrinkB=0)); A.text(r[0] / 2, 47.5, f"{n(z['axle'])} to the arms' axle", ha="center", va="bottom", fontsize=8.5)
    A.annotate("", (152, 0), (152, t[2]), arrowprops=dict(arrowstyle="<|-|>", lw=.6, color="black", mutation_scale=6, shrinkA=0, shrinkB=0)); A.plot([t[0] + 1, 154], [t[2], t[2]], color="black", lw=.45); A.text(154, t[2] / 2, f"{n1(z['deep'])}\nunder the belly", fontsize=8.5, va="center")
    A.annotate("", (166, 0), (166, z["rope"]), arrowprops=dict(arrowstyle="<|-|>", lw=.6, color="black", mutation_scale=6, shrinkA=0, shrinkB=0)); A.plot([160, 184], [z["rope"], z["rope"] + 24 * math.tan(math.radians(6))], color="black", lw=1.4); A.text(168, 9, n(z["rope"]), fontsize=8.5, va="center"); A.text(172, z["rope"] + 4, "line to\nthe rover", fontsize=8.5, ha="center", va="bottom")
    u = np.array([t[0] - r[0], t[2] - r[2]]); u /= np.hypot(*u); s = np.array([u[1], -u[0]]) * 1.; e, g = np.array([r[0], r[2]]) + s * 20, np.array([t[0], t[2]]) + s * 20
    for q, w in ((np.array([r[0], r[2]]) + s * 11, e + s), (np.array([t[0], t[2]]) + s, g + s)): A.plot([q[0], w[0]], [q[1], w[1]], color="black", lw=.45)
    A.annotate("", e, g, arrowprops=dict(arrowstyle="<|-|>", lw=.6, color="black", mutation_scale=6, shrinkA=0, shrinkB=0)); m = e * .33 + g * .67 + s * 2; A.text(*m, f"{n(z['arm'])} from the axle to the point", fontsize=8.5, ha="right", va="top")
    c = np.array([r[0], r[2]]) + u * (r[2] / -u[1]); th = np.radians(np.linspace(-z["angle"], 0, 40)); A.plot(c[0] + 26 * np.cos(th), c[1] + 26 * np.sin(th), color="black", lw=.6); A.text(c[0] + 28, -11, f"{z['angle']:.0f}°", fontsize=8.5)
    dim(B, (z["a"][0], -10), (z["b"][0], -10), n(z["length"]), (0, -30)); dim(B, (z["a"][0] + 26, z["a"][1]), (z["a"][0] + 26, z["b"][1]), n(z["width"]), (-33, 0), side=-1)
    B.plot([152, 176], [z["apart"] / 2] * 2, color="black", lw=.45, ls=(0, (8, 2, 2, 2))); B.plot([152, 176], [-z["apart"] / 2] * 2, color="black", lw=.45, ls=(0, (8, 2, 2, 2))); B.annotate("", (166, -z["apart"] / 2), (166, z["apart"] / 2), arrowprops=dict(arrowstyle="<|-|>", lw=.6, color="black", mutation_scale=6, shrinkA=0, shrinkB=0)); B.text(168, 0, f"{n(z['apart'])}\ndrill to\ndrill", fontsize=8.5, va="center")
    y = z["apart"] / 2; h = z["thread"] / 2
    for k in (1, -1): B.plot([118, 118], [y + k * h, y + k * (h + 9)], color="black", lw=.45); B.annotate("", (118, y + k * h), (118, y + k * (h + 7)), arrowprops=dict(arrowstyle="-|>", lw=.6, color="black", mutation_scale=6, shrinkA=0, shrinkB=0))
    B.text(120, y + h + 6, f"drill {n(z['thread'])} thick", fontsize=8.5, va="center")
    f.text(24 / W, 281 / HH, "The dart with its sizes", fontsize=17, fontweight="bold"); f.text(24 / W, 274 / HH, "From the side, drill arms swung down to their stops", fontsize=10); f.text(24 / W, 148 / HH, "From above, arms folded, as it flies", fontsize=10)
    f.text(24 / W, 40 / HH, f"Weight {z['mass']:.0f} g with battery and electronics, added up in the drawing, not weighed yet.", fontsize=10, fontweight="bold")
    f.text(24 / W, 14 / HH, "Version 37, the plastic dart that is printed. Drawn from its true shapes; all sizes are from the drawing, none was measured on the print.\nThe rope, the wires and the plug at the tail are left out. The next dart, in black plastic, has thinner drills:\n13 mm thick, and they reach about 3 mm deeper.\nPrinted without \"fit to page\" this sheet is 1 : 1. Check it: the line of 160 mm must be 160 mm long.", fontsize=8.5, linespacing=1.5, va="bottom")
    return f


if __name__ == "__main__":
    z = sizes(); print({k: (round(float(v), 1)) for k, v in z.items() if not isinstance(v, (list, np.ndarray))}); f = draw(z); f.savefig(H + "/DART_SIZES.pdf", metadata={"CreationDate": None}, dpi=600)
    f.savefig(H + "/dart_sizes.png", dpi=200, bbox_inches=matplotlib.transforms.Bbox([[0, 34 / 25.4], [1 * 210 / 25.4, 290 / 25.4]]))
