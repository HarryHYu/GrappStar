"""Where the support plastic of one sliced file sits, piece by piece, on a grid of 0.2 mm: lumps, which way out, the thinnest wall beside them. All CALCULATED from the G-code and the shapes."""
import re, json, math, numpy as np, manifold3d as m3, trimesh
from scipy import ndimage as nd; from PIL import Image, ImageDraw
Q = .2; NUM = re.compile(r"([XYEIJ])(-?\d*\.?\d+)")
DIR = {"right": (1, 0, 0), "left": (-1, 0, 0), "back": (0, 1, 0), "front": (0, -1, 0), "up": (0, 0, 1), "down": (0, 0, -1)}
def lines(g, names):
    """support and rim lines per piece: x0 y0 x1 y1 z width kind(1 rim, 2 support, 3 support skin)"""
    out = {}; lab = None; feat = ""; on = False; x = y = z = 0.; w = .42
    for l in open(g, errors="replace"):
        if l.startswith("; FEATURE"): feat = l[11:].strip()
        elif l.startswith("; LINE_WIDTH"): w = float(l.split(":")[1])
        elif "start printing object, unique label id" in l: lab = int(l.rsplit(":", 1)[1])
        elif l.startswith("; Z_HEIGHT"): z = float(l.split(":")[1]); on = True
        elif l.startswith("; MACHINE_END"): on = False
        elif on and l[:3] in ("G1 ", "G2 ", "G3 "):
            q = {a: float(b) for a, b in NUM.findall(l.split(";")[0])}; nx, ny = q.get("X", x), q.get("Y", y)
            if q.get("E", 0) > 0 and (feat == "Brim" or feat.startswith("Support")):
                P = [(x, y), (nx, ny)]
                if l[1] != "1":          # an arc: the thin trees are full of them
                    cx, cy = x + q.get("I", 0), y + q.get("J", 0); r = math.hypot(x - cx, y - cy); a, b = math.atan2(y - cy, x - cx), math.atan2(ny - cy, nx - cx); s = 1 if l[1] == "3" else -1; d = (b - a) * s % (2 * math.pi) or 2 * math.pi; m = max(2, int(d * r / .3) + 1); P = [(cx + r * math.cos(a + s * d * i / m), cy + r * math.sin(a + s * d * i / m)) for i in range(m + 1)]
                out.setdefault(names[lab], []).extend((*p, *t, z, w, 1 if feat == "Brim" else 3 if "interface" in feat else 2) for p, t in zip(P, P[1:]) if p != t)
            x, y = nx, ny
    return {n: np.array(v) for n, v in out.items()}
def grid(v, t, L, pad=2.):
    """solid and support voxels of one piece"""
    T = trimesh.Trimesh(v, t, process=True); M = m3.Manifold(m3.Mesh(np.asarray(T.vertices, np.float32), np.asarray(T.faces, np.uint32))); L = L[L[:, 6] > 1]; o = np.minimum(v.min(0), [*np.minimum(L[:, :2].min(0), L[:, 2:4].min(0)), 0]) - [pad, pad, 0]; e = np.maximum(v.max(0), [*np.maximum(L[:, :2].max(0), L[:, 2:4].max(0)), 0]) + pad
    n = np.ceil((e - o) / Q).astype(int); S = np.zeros((n[2], n[1], n[0]), bool); U = np.zeros_like(S)
    for k in range(n[2]):
        im = Image.new("L", (n[0], n[1])); d = ImageDraw.Draw(im); P = M.slice(o[2] + (k + .5) * Q).to_polygons()
        for p in sorted(P, key=lambda p: -abs(np.sum(np.asarray(p)[:, 0] * np.roll(np.asarray(p)[:, 1], -1) - np.roll(np.asarray(p)[:, 0], -1) * np.asarray(p)[:, 1]))):
            p = np.asarray(p); a = np.sum(p[:, 0] * np.roll(p[:, 1], -1) - np.roll(p[:, 0], -1) * p[:, 1])
            if len(p) > 2: d.polygon([tuple(q) for q in (p - o[:2]) / Q - .5], fill=1 if a > 0 else 0)
        S[k] = np.asarray(im) > 0
    for z in np.unique(L[:, 4]):
        im = Image.new("L", (n[0], n[1])); d = ImageDraw.Draw(im)
        for x0, y0, x1, y1, _, w, _ in L[L[:, 4] == z]: d.line([(x0 - o[0]) / Q - .5, (y0 - o[1]) / Q - .5, (x1 - o[0]) / Q - .5, (y1 - o[1]) / Q - .5], fill=1, width=max(1, round(w / Q)))
        U[min(n[2] - 1, max(0, int(round((z - o[2]) / Q)) - 1))] |= np.asarray(im) > 0
    return S, U & ~S, o
def run(S, ax):
    """length of the solid along one axis through every voxel, mm"""
    A = np.moveaxis(S, ax, -1); c = np.cumsum(A, -1); z = np.where(A, 0, c); before = np.maximum.accumulate(z, -1); r = A[..., ::-1]; c2 = np.cumsum(r, -1); z2 = np.where(r, 0, c2); after = np.maximum.accumulate(z2, -1)[..., ::-1]
    return np.moveaxis((c - before + c2[..., ::-1] - after - 1) * A * Q, -1, ax)
def free(S, d):
    """voxels from which nothing solid lies ahead in this direction"""
    ax = {0: 2, 1: 1, 2: 0}[int(np.argmax(np.abs(d)))]; A = np.moveaxis(S, ax, -1)
    A = A[..., ::-1] if sum(d) > 0 else A; h = np.maximum.accumulate(A, -1); return np.moveaxis(~(h[..., ::-1] if sum(d) > 0 else h), -1, ax)
def piece(v, t, L, grow=5):
    S, U, o = grid(v, t, L); lab, n = nd.label(nd.binary_dilation(U, iterations=grow)); T = np.minimum(np.minimum(run(S, 0), run(S, 1)), run(S, 2)); F = {k: free(S, d) for k, d in DIR.items()}; out = []
    for i in range(1, n + 1):
        m = U & (lab == i); c = np.argwhere(m); c0, c1 = c.min(0), c.max(0) + 1; mm = lambda a: [round(float(q), 1) for q in (a[::-1] * Q + o)]
        near = nd.binary_dilation(m[tuple(slice(max(0, a - 12), b + 12) for a, b in zip(c0, c1))], iterations=6); sl = tuple(slice(max(0, a - 12), b + 12) for a, b in zip(c0, c1)); W = np.where(near & S[sl], T[sl], np.inf)
        W[W < .3] = np.inf; q = np.sort(W[np.isfinite(W)]); thin = float(q[len(q) // 50]) if len(q) else None; at = np.argwhere(W <= (thin or 0) + .05); at = at[len(at) // 2] + [s.start for s in sl] if len(at) else c0
        touch = nd.binary_dilation(S[sl], iterations=2) & m[sl]
        out.append(dict(mm3=round(float(m.sum() * Q**3), 1), lo=mm(c0), hi=mm(c1), out={k: round(float(f[m].mean()), 2) for k, f in F.items()}, thin_mm=round(thin, 1) if thin else None, thin_at=mm(at), touch=round(float(touch.sum() / m.sum()), 2)))
    return sorted(out, key=lambda q: -q["mm3"])
SIGMA = {0: 25., 1: 50., 2: 50.}          # MPa, PLA: pulled apart between two layers / along the lines. GUESSED (usual values), only to compare
def snap(S, U, f=1, every=.6):
    """For a cut across every axis: which small part, touched by support, comes off, and what push at the support breaks it there? Newton. Returns the weakest places"""
    q = Q * f; S, U = S[::f, ::f, ::f], nd.binary_dilation(U, iterations=2)[::f, ::f, ::f]; out = []; T = S & nd.binary_dilation(U, iterations=1)
    for ax in range(3):
        A, B = np.moveaxis(S, ax, 0), np.moveaxis(T, ax, 0); k = max(1, round(every / q))
        for c in range(1, A.shape[0] - 1, k):
            if not A[c].any(): continue
            C = A.copy(); C[c] = False; lab, n = nd.label(C)
            if n < 2: continue
            size = np.bincount(lab.ravel()); size[0] = 0; big = size.argmax()
            for i in np.unique(lab[B & C]):
                if i in (0, big) or size[i] * q**3 < 1.5: continue
                side = [s for s in (c - 1, c + 1) if (lab[s] == i).any()]
                if len(side) != 1: continue
                neck = A[c] & (lab[side[0]] == i)
                if neck.sum() * q * q < .3: continue
                y, x = np.nonzero(neck); w = np.inf
                for a, b in ((y, np.ptp(y) + 1), (x, np.ptp(x) + 1)): w = min(w, (((a - a.mean()) ** 2).sum() + len(a) / 12) * q**4 / (b * q / 2))
                t = np.argwhere(B & (lab == i)); L = abs(t[:, 0] - c).mean() * q + q / 2; e = [c, y.mean(), x.mean()]; p = [0, 0, 0]; p[ax] = e[0]; r = [a for a in range(3) if a != ax]; p[r[0]], p[r[1]] = e[1], e[2]
                out.append(dict(N=round(float(SIGMA[ax] * w / max(L, .6)), 1), neck_mm2=round(float(neck.sum() * q * q), 1), thick=round(float(min(np.ptp(y), np.ptp(x)) + 1) * q, 1), lever=round(float(L), 1), axis="zyx"[ax], at=[round(float(a) * q, 1) for a in p[::-1]]))
    return sorted(out, key=lambda a: a["N"])
def thin(S, U, reach=1.2, least=1.5):
    """real walls beside the support (within reach mm): twice the biggest ball that fits, looked at over 1.4 mm, so that a chamfer does not count. Smallest first, places at least 6 mm apart: (mm, x y z in mm)"""
    c = np.argwhere(U); a, b = np.maximum(c.min(0) - 15, 0), c.max(0) + 15; s = tuple(slice(i, j) for i, j in zip(a, b)); G = np.pad(S[s], 1); e = nd.distance_transform_edt(G)[1:-1, 1:-1, 1:-1]; m = nd.maximum_filter(e, size=7); near = nd.binary_dilation(U[s], iterations=round(reach / Q)) & S[s] & (e >= 1)
    t = np.where(near, (2 * m - 1) * Q, np.inf); out = []; n = nd.uniform_filter(((t < np.inf) & True).astype(np.float32), 9)
    for i in np.argsort(t, axis=None):
        p = np.unravel_index(i, t.shape)
        if not np.isfinite(t[p]) or len(out) >= least * 4: break
        q = (np.array(p) + a)[::-1] * Q
        if n[p] > .02 and all(np.abs(q - np.array(k[1])).sum() > 6 for k in out): out.append((round(float(t[p]), 1), [round(float(x), 1) for x in q]))
    return out
