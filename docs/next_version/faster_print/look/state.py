"""The true state of a print at a given minute, drawn from the sliced G-code. Nothing is guessed: only lines laid down until that minute, the minute read from the printer's own countdown (M73 ... R).
S = load("plate_1.gcode"); picture(S, minute, "x.png", box)"""
import re, math, numpy as np
from PIL import Image
C, N = math.cos(math.radians(30)), math.sin(math.radians(30))          # seen from the front door, 30 degrees from above
NUM = re.compile(r"([XYZEIJ])(-?\d*\.?\d+)")
def load(f, step=.2):
    """points every 0.2 mm along every laid line: x y z minute half_width height kind(0 piece, 1 rim, 2 support) wall normal"""
    out = []; first = rem = None; x = y = z = 0.; w, h, feat, on = .45, .2, "", False; tops = []
    for l in open(f, errors="replace"):
        if l.startswith("M73 P") and " R" in l: rem = int(re.search(r"R(\d+)", l)[1]); first = first if first is not None else rem
        elif l.startswith("; Z_HEIGHT"): z = float(l.split(":")[1]); on = True; tops.append((first - rem, z))
        elif l.startswith("; LAYER_HEIGHT"): h = float(l.split(":")[1])
        elif l.startswith("; LINE_WIDTH"): w = float(l.split(":")[1])
        elif l.startswith("; FEATURE"): feat = l[11:].strip()
        elif l.startswith("; MACHINE_END"): on = False
        elif on and l[:3] in ("G1 ", "G2 ", "G3 "):
            q = {a: float(b) for a, b in NUM.findall(l.split(";")[0])}; nx, ny = q.get("X", x), q.get("Y", y)
            if q.get("E", 0) > 0 and (nx, ny) != (x, y):
                k = 1 if feat == "Brim" else 2 if feat.startswith("Support") else 0; wall = "wall" in feat.lower()
                if l[1] == "1": P = [(x, y), (nx, ny)]
                else:
                    cx, cy = x + q.get("I", 0), y + q.get("J", 0); r = math.hypot(x - cx, y - cy); a, b = math.atan2(y - cy, x - cx), math.atan2(ny - cy, nx - cx); s = 1 if l[1] == "3" else -1
                    d = (b - a) * s % (2 * math.pi); m = max(2, int(d * r / .5) + 1); P = [(cx + r * math.cos(a + s * d * i / m), cy + r * math.sin(a + s * d * i / m)) for i in range(m + 1)]
                out += [(p[0], p[1], t[0], t[1], z, first - rem, w / 2, h, k, wall) for p, t in zip(P, P[1:])]
            x, y = nx, ny
    A = np.array(out, float); L = np.hypot(A[:, 2] - A[:, 0], A[:, 3] - A[:, 1]); n = np.maximum(1, np.ceil(L / step)).astype(int); i = np.repeat(np.arange(len(A)), n); j = np.arange(n.sum()) - np.repeat(np.cumsum(n) - n, n); u = ((j + .5) / n[i])[:, None]
    xy = A[i, :2] * (1 - u) + A[i, 2:4] * u
    return dict(p=np.c_[xy, A[i, 4:]].astype(np.float32), total=first, tops=tops, first_line=tops[0][0])
def height(S, t): return max([z for m, z in S["tops"] if m <= t] or [0])
def box(S, pad=6):
    p = S["p"]; return p[:, 0].min() - pad, p[:, 0].max() + pad, p[:, 1].min() - pad, p[:, 1].max() + pad, p[:, 2].max()
def picture(S, t, b, px=6, colour=(70, 110, 160)):
    """px: dots per mm"""
    x0, x1, y0, y1, top = b; p = S["p"]; p = p[p[:, 3] <= t]; W = int((x1 - x0) * px); up = lambda y, z: z * C + y * N; u0, u1 = up(y0, 0), max(up(y1, 0), (p if t > 1e8 else S["p"])[:, 2].max() * C + y1 * N) + 2; H = int((u1 - u0) * px)
    Y, X = np.mgrid[0:H, 0:W]; yb = ((H - Y) / px + u0) / N; img = np.full((H, W, 3), 255, np.float32); bed = (yb <= y1) & (yb >= y0); img[bed] = (236, 236, 232)
    near = np.full((H, W), -1e9, np.float32); near[bed] = (-yb[bed] * C) - .05; kind = np.full((H, W), -1, np.int8)
    d = -p[:, 1] * C + p[:, 2] * N; o = np.argsort(d, kind="stable"); p, d = p[o], d[o]; cx, cy = (p[:, 0] - x0) * px, H - (up(p[:, 1], p[:, 2] - p[:, 5] / 2) - u0) * px
    rx = float(np.median(p[:, 4])) * px; ry = (float(np.median(p[:, 4])) * N + float(np.median(p[:, 5])) / 2 * C) * px; kx, ky = int(math.ceil(rx)), int(math.ceil(ry))
    for dx in range(-kx, kx + 1):
        for dy in range(-ky, ky + 1):
            if (dx / (rx + .3)) ** 2 + (dy / (ry + .3)) ** 2 > 1: continue
            ix, iy = (cx + dx).astype(int), (cy + dy).astype(int); q = (ix >= 0) & (ix < W) & (iy >= 0) & (iy < H); f = iy[q] * W + ix[q]; dd = d[q]
            best = np.full(H * W, -1e9, np.float32); best[f] = dd; kk = np.zeros(H * W, np.int8); kk[f] = p[q, 6]; best, kk = best.reshape(H, W), kk.reshape(H, W); m = best > near; near[m] = best[m]; kind[m] = kk[m]          # sorted: the nearest is written last
    # light: the slope of the visible surface, read out of the depth
    P = kind >= 0; D = np.where(near > -1e8, near, np.nan)
    def smooth(a, n=3):
        for _ in range(n): q = np.pad(a, 1, mode="edge"); s = np.stack([q[1:-1, 1:-1], q[:-2, 1:-1], q[2:, 1:-1], q[1:-1, :-2], q[1:-1, 2:]]); s = np.where(np.abs(s - a) < 1.2, s, a); a = np.nanmean(s, 0)
        return a
    D = smooth(np.nan_to_num(D, nan=-999.)); gy, gx = np.gradient(D * px); n = np.dstack([-gx, gy, np.ones_like(gx)]); n /= np.linalg.norm(n, axis=2, keepdims=True); L = np.array([-.45, .62, .64]); s = np.clip(n @ (L / np.linalg.norm(L)), 0, 1)
    base = np.array([colour, (150, 150, 150), (110, 110, 110)], np.float32)
    img[P] = np.clip(base[kind[P]] * (.6 + .65 * s[P])[:, None], 0, 255)
    e = np.zeros_like(P); q = near; j = lambda a, b: (a - b) > 1.6
    e[:, 1:] |= j(q[:, 1:], q[:, :-1]) & P[:, 1:]; e[:, :-1] |= j(q[:, :-1], q[:, 1:]) & P[:, :-1]; e[1:] |= j(q[1:], q[:-1]) & P[1:]; e[:-1] |= j(q[:-1], q[1:]) & P[:-1]; img[e] *= .45
    return Image.fromarray(img.astype(np.uint8)), P
