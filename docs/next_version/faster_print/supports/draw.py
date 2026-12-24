"""One piece (blue) and its support lines (red) seen from any side, or cut open. Points on the surfaces, the nearest wins."""
import math, numpy as np; from PIL import Image
def camera(az, el, turn=0):
    """az: from where you look, 0 front, 90 right, 180 back; el: from above, negative from below"""
    a, e = math.radians(az), math.radians(el); d = np.array([math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)]); r = np.array([math.cos(a), math.sin(a), 0]); u = np.cross(d, r); t = math.radians(turn); return np.array([r * math.cos(t) + u * math.sin(t), -r * math.sin(t) + u * math.cos(t), d])
def surface(v, t, step=.12, cut=None):
    tri = v[t]; n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]); a = np.linalg.norm(n, axis=1) / 2; ok = a > 1e-9; tri, n, a = tri[ok], n[ok] / (2 * a[ok])[:, None], a[ok]
    rng = np.random.default_rng(1); m = np.maximum(1, np.ceil(a / step**2 * 3)).astype(int); i = np.repeat(np.arange(len(a)), m); r = rng.random((len(i), 2)); f = r.sum(1) > 1; r[f] = 1 - r[f]
    return tri[i, 0] + (tri[i, 1] - tri[i, 0]) * r[:, :1] + (tri[i, 2] - tri[i, 0]) * r[:, 1:], n[i]
def strands(L, step=.12):
    l = np.hypot(L[:, 2] - L[:, 0], L[:, 3] - L[:, 1]); n = np.maximum(1, np.ceil(l / step)).astype(int); i = np.repeat(np.arange(len(L)), n); j = np.arange(n.sum()) - np.repeat(np.cumsum(n) - n, n); u = ((j + .5) / n[i])[:, None]
    p = np.c_[L[i, :2] * (1 - u) + L[i, 2:4] * u, L[i, 4] - .1]; d = (L[i, 2:4] - L[i, :2]) / np.maximum(l[i], 1e-6)[:, None]; return p, np.c_[-d[:, 1], d[:, 0]], L[i, 5]
def draw(v, t, L, cam, px=8, cut=None, pad=4, box=None):
    """cut: function(points) -> keep, for a look inside. Returns the picture and to_px(point)"""
    P, N = surface(v, t); S, SN, W = strands(L[L[:, 6] > 1]) if L is not None and (L[:, 6] > 1).any() else (np.zeros((0, 3)), np.zeros((0, 2)), np.zeros(0))
    rad = np.maximum(W / 2, .15); S2 = np.concatenate([S + np.c_[SN * (rad * s)[:, None], np.zeros(len(S))] for s in (-1, 0, 1)] + [S + [0, 0, z] for z in (-.09, .09)]) if len(S) else S
    if cut is not None: k = cut(P); P, N = P[k], N[k]; S2 = S2[cut(S2)]
    A = np.concatenate([P, S2]); q = A @ cam.T; b = box or (q[:, 0].min() - pad, q[:, 0].max() + pad, q[:, 1].min() - pad, q[:, 1].max() + pad); w, h = int((b[1] - b[0]) * px), int((b[3] - b[2]) * px)
    light = cam[2] + .55 * cam[1] - .5 * cam[0]; light /= np.linalg.norm(light); face = N @ cam[2]; s = np.where(face > 0, N @ light, np.abs(N @ light) * .8).clip(0, 1); col = np.concatenate([np.outer(.5 + .6 * s, (96, 146, 204)), np.tile((215., 40, 35), (len(S2), 1))]); col[:len(P)][face < 0] = np.outer(.5 + .5 * s[face < 0], (150, 176, 210))
    if len(S2): col[len(P):] *= (.72 + .28 * ((S2[:, 2] / .4) % 1 > .5))[:, None]
    o = np.argsort(q[:, 2], kind="stable"); q, col = q[o], col[o]; img = np.full((h * w, 3), 255, np.float32); near = np.full(h * w, -1e9, np.float32); r = max(1, round(px * .09))
    for dx in range(-r, r + 1):
        for dy in range(-r, r + 1):
            ix = ((q[:, 0] - b[0]) * px + dx).astype(int); iy = (h - (q[:, 1] - b[2]) * px + dy).astype(int); k = (ix >= 0) & (ix < w) & (iy >= 0) & (iy < h); f = iy[k] * w + ix[k]; best = np.full(h * w, -1e9, np.float32); best[f] = q[k, 2]; c = np.zeros((h * w, 3), np.float32); c[f] = col[k]; m = best > near; near[m] = best[m]; img[m] = c[m]
    n = near.reshape(h, w); e = np.zeros((h, w), bool); j = lambda a, b_: a - b_ > .9
    e[:, 1:] |= j(n[:, 1:], n[:, :-1]); e[:, :-1] |= j(n[:, :-1], n[:, 1:]); e[1:] |= j(n[1:], n[:-1]); e[:-1] |= j(n[:-1], n[1:]); img = img.reshape(h, w, 3); img[e] *= .45
    to = lambda p: (float((np.asarray(p) @ cam[0] - b[0]) * px), float(h - (np.asarray(p) @ cam[1] - b[2]) * px)); return Image.fromarray(img.clip(0, 255).astype(np.uint8)), to
