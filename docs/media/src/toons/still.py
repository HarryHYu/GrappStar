"""The ground stays sharp in blended pictures. A picture blended from many moments has few light samples per moment, and the noise filter wipes the fine grain away:
with a calm camera the ground goes soft for a few pictures and comes back. This takes the same pictures once sharp and uses them wherever nothing moves; what moves keeps its blur.
  python still.py SHOT FROM TO [blur=PIECE.mp4]     (same GS_FRAMES and same code as the blended pictures)
    blended pictures: GS_FRAMES/toons/SHOT, or blur= one or more finished pieces, a.mp4,b.mp4 (pieces have no writing in them yet)
    sharp ones:       rendered by itself -> GS_FRAMES/sharp (what is there already is left alone)
    result:           GS_FRAMES/still, and packed -> docs/media/film/parts/toons/SHOT_FROM_TO.mp4; GS_FRAMES/still/toons/SHOT/mask_*.jpg shows in white what kept its blur
Camera: measured in tiles against the next picture. A tile that moves up to 4 pixels from one picture to the next (2 while the shutter is open) is made sharp, from 8 pixels on (4) it is left alone, softly between.
Not for shots whose camera swings: there the blur is right."""
import glob, json, math, os, shutil, subprocess, sys
import numpy as np
from PIL import Image, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); FRAMES = os.environ.get("GS_FRAMES") or os.path.expanduser("~/gs_render/frames"); CALM, SWING = 4.0, 8.0; TILE = 120


def film(frames, *a, **e): subprocess.run([sys.executable, "-B", os.path.join(HERE, "film.py"), *a], check=True, env=dict(os.environ, GS_FRAMES=frames, **e), stdout=subprocess.DEVNULL if a[0] == "render" else None)
def load(p): return np.asarray(Image.open(p).convert("RGB"), np.float32)
def smooth(u): u = np.clip(u, 0, 1); return u * u * (3 - 2 * u)
def soft(a, r):
    """round blur, r pixels, exact (Pillow's works on whole grey values only)"""
    n = int(3 * r); w = np.exp(-0.5 * (np.arange(-n, n + 1) / r) ** 2); w /= w.sum()
    for ax in (0, 1): p = np.pad(a, [(n, n) if k == ax else (0, 0) for k in range(3)], mode="edge"); a = sum(v * np.take(p, range(j, j + a.shape[ax]), ax) for j, v in enumerate(w))
    return a


def shift(a, b):
    """how the camera moves the picture from a to b, in pixels for every tile. Tiles are compared one by one, then one smooth movement (shift, turn, zoom, and the front faster than the back) is laid through them,
    so that somebody who runs through a few tiles does not count. Where most tiles do not fit together the camera swings too fast to be measured: 99"""
    a, b = a.mean(2), b.mean(2); H, W = a.shape; ny, nx = H // TILE, W // TILE; w = np.outer(np.hanning(TILE), np.hanning(TILE)); P = []; V = []; grid = lambda y, x: (1.0, (x + 0.5) / nx - 0.5, (y + 0.5) / ny - 0.5)
    for y in range(ny):
        for x in range(nx):
            s = np.s_[y * TILE:(y + 1) * TILE, x * TILE:(x + 1) * TILE]; p, q = a[s], b[s]
            if p.std() < 3: continue                                                      # empty sky
            f = np.fft.fft2((p - p.mean()) * w) * np.conj(np.fft.fft2((q - q.mean()) * w)); r = np.fft.ifft2(f / (abs(f) + 1e-6)).real; j = np.unravel_index(r.argmax(), r.shape); P.append(grid(y, x)); V.append([(v + TILE // 2) % TILE - TILE // 2 for v in j])
    if len(P) < 6: return np.full((ny, nx), 99.0), 99.0
    P, V = np.array(P), np.array(V, float); K = np.zeros((3, 2)); K[0] = np.median(V, 0)
    for _ in range(20): g = 1 / (1 + (np.hypot(*(V - P @ K).T) / 2) ** 2); K = np.linalg.solve((P * g[:, None]).T @ P + 1e-3 * np.eye(3), (P * g[:, None]).T @ V)
    if (np.hypot(*(V - P @ K).T) < 3).mean() < 0.4: return np.full((ny, nx), 99.0), 99.0
    out = np.array([[np.hypot(*(np.array(grid(y, x)) @ K)) for x in range(nx)] for y in range(ny)]); return out, float(np.median(out))


def join(blur, sharp, move):
    """-> picture, mask (1 = blurred one)"""
    H, W = blur.shape[:2]; d = np.abs(soft(blur, 3) - soft(sharp, 3)).max(2); m = smooth((d - 5) / 7); m = Image.fromarray(np.uint8(m * 255))
    for f in [ImageFilter.MaxFilter(13)] * 4 + [ImageFilter.MinFilter(13)] * 3: m = m.filter(f)                  # a little wider than what moves, and no holes inside somebody who moves
    m = np.asarray(m.filter(ImageFilter.GaussianBlur(5)), np.float32) / 255
    k = Image.fromarray(np.float32(smooth((move - CALM) / (SWING - CALM)))).resize((W, H), Image.BICUBIC); m = np.clip(np.maximum(m, np.asarray(k)), 0, 1)[..., None]; return np.uint8(np.clip(sharp * (1 - m) + blur * m + 0.5, 0, 255)), m[..., 0]


def main(a):
    o = dict(q.split("=", 1) for q in a if "=" in q); S, A, B = [q for q in a if "=" not in q][:3]; A, B = int(A), int(B); D = lambda f: os.path.join(f, "toons", S); sh, st = os.path.join(FRAMES, "sharp"), os.path.join(FRAMES, "still"); os.makedirs(D(st), exist_ok=True)
    film(sh, "render", S, f"from={A}", f"to={B + (A == B)}", GS_MOMENTS="1"); src = {}
    for f in [q for q in o.get("blur", "").split(",") if q]:
        a0, b0 = (int(v) for v in os.path.basename(f)[:-4].split("_")[-2:]); T = os.path.join(FRAMES, "from_piece", S); os.makedirs(T, exist_ok=True); subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f, "-start_number", str(a0), os.path.join(T, "%04d.png")], check=True); src.update({i: os.path.join(T, "%04d.png" % i) for i in range(a0, b0 + 1)})
    for i in range(A, B + 1):
        n = "%04d.png" % i; q = os.path.join(D(sh), n); s = load(q); b = load(src.get(i, os.path.join(D(FRAMES), n))); near = next(p for p in (os.path.join(D(sh), "%04d.png" % v) for v in (i + 1, i - 1)) if os.path.exists(p))
        mv, mid = shift(s, load(near)); im, m = join(b, s, mv); Image.fromarray(im).save(os.path.join(D(st), n)); Image.fromarray(np.uint8(m * 255)).resize((640, 360)).save(os.path.join(D(st), "mask_%04d.jpg" % i)); shutil.copy(q[:-4] + ".json", os.path.join(D(st), n[:-4] + ".json"))
        g = lambda v: float(np.abs(np.diff(v[int(v.shape[0] * 0.86):, :, 1].astype(float), axis=1)).mean()); print(f"{S} {i}: camera {mid:.1f} pixels a picture, blur kept on {100 * m.mean():.0f} % of the picture, grain at the bottom {g(b):.2f} -> {g(im):.2f} (sharp {g(s):.2f})", flush=True)
    film(st, "pack", S, f"from={A}", f"to={B}")


if __name__ == "__main__": main(sys.argv[1:])
