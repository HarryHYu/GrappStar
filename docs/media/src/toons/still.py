"""The ground stays sharp in blended pictures. A picture blended from many moments has few light samples per moment, and the noise filter wipes the fine grain away:
with a calm camera the ground goes soft for a few pictures and comes back. This takes the same pictures once sharp and uses them wherever nothing moves; what moves keeps its blur.
  python still.py SHOT FROM TO [blur=PIECE.mp4]     (same GS_FRAMES and same code as the blended pictures)
    blended pictures: GS_FRAMES/toons/SHOT, or blur= one or more finished pieces, a.mp4,b.mp4 (pieces have no writing in them yet)
    sharp ones:       rendered by itself -> GS_FRAMES/sharp (what is there already is left alone)
    result:           GS_FRAMES/still, and packed -> docs/media/film/parts/toons/SHOT_FROM_TO.mp4; GS_FRAMES/still/toons/SHOT/mask_*.jpg shows in white what kept its blur
Camera: the script builds the scene and asks it how fast every place of the picture moves because of the camera. What moves up to 4 pixels from one picture to the next (2 while the shutter is open) is made sharp,
from 8 pixels on (4) it keeps its blur, softly between.  python still.py SHOT FROM TO only=camera  prints that movement and does nothing else (one line a picture, about 1 s each).
WARNING: not for shots whose camera travels. There the front of the ground races while the hills stand still; the front keeps its blur, that is right, but it stays as soft as it was: blend those pictures finer (GS_MOMENTS=16).
If more than half of the picture moves too fast, the script says so and leaves that picture as it is."""
import glob, json, math, os, shutil, subprocess, sys
import numpy as np
from PIL import Image, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.dirname(HERE)]; FRAMES = os.environ.get("GS_FRAMES") or os.path.expanduser("~/gs_render/frames"); CALM, SWING = 4.0, 8.0; NX, NY = 48, 27


def film(frames, *a, **e): subprocess.run([sys.executable, "-B", os.path.join(HERE, "film.py"), *a], check=True, env=dict(os.environ, GS_FRAMES=frames, **e), stdout=subprocess.DEVNULL if a[0] == "render" else None)
def load(p): return np.asarray(Image.open(p).convert("RGB"), np.float32)
def smooth(u): u = np.clip(u, 0, 1); return u * u * (3 - 2 * u)
def soft(a, r):
    """round blur, r pixels, exact (Pillow's works on whole grey values only)"""
    n = int(3 * r); w = np.exp(-0.5 * (np.arange(-n, n + 1) / r) ** 2); w /= w.sum()
    for ax in (0, 1): p = np.pad(a, [(n, n) if k == ax else (0, 0) for k in range(3)], mode="edge"); a = sum(v * np.take(p, range(j, j + a.shape[ax]), ax) for j, v in enumerate(w))
    return a


def camera(name, todo, W, H):
    """the true movement of everything that stands still, in pixels from one picture to the next, asked from the scene itself: rays go out through NX x NY points of the picture; the place they hit is looked at from the camera
    at the opening and at the closing of the shutter. So the front may race while the hills stand (that cannot be seen by comparing pictures). -> {picture: field}"""
    import bpy, film as F
    from bpy_extras.object_utils import world_to_camera_view as see
    from mathutils import Vector
    import gs_render as Rr, toon as K
    F.load(); q = F.SHOTS[name]; Rr.clean(); K._m.clear(); sc = Rr.setup(W, H, 4, noise=0.1, exposure=0.0, persistent=False, blur=False); fr = q["f"](dict(w=W, h=H)); out = {}
    def at(t):
        if hasattr(fr(t), "save"): sys.exit(f"{name} is drawn, not rendered: still.py is not for it")
        sc.frame_set(math.floor(t) + 10, subframe=t - math.floor(t)); bpy.context.view_layer.update()
    def where(P): return np.array([(v.x * W, v.y * H) if v.z > 0 else (1e4, 1e4) for v in (see(sc, sc.camera, p) for p in P)])
    for i in todo:
        at(i)
        for o in bpy.data.objects:
            if o.hide_viewport != o.hide_render: o.hide_viewport = o.hide_render                             # rays must not stop at what is not in the picture
            for z in o.modifiers:
                if z.type in ("NODES", "PARTICLE_SYSTEM") and z.show_viewport: z.show_viewport = False              # grass and crumbs stand on the ground: the ground is enough, and much faster
        bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); c = sc.camera; M = c.matrix_world.copy(); f = [M @ v for v in c.data.view_frame(scene=sc)]; tr, br, bl, tl = f; e = M.translation.copy(); P = []
        for y in range(NY):
            for x in range(NX):
                u, v = (x + 0.5) / NX, (y + 0.5) / NY; g = tl.lerp(tr, u).lerp(bl.lerp(br, u), v); d = (g - e).normalized(); hit, h, *_ = sc.ray_cast(dg, e + d * c.data.clip_start, d); P.append(Vector(h) if hit else e + d * 1e4)
        at(i - 0.25); A = where(P); at(i + 0.25); B = where(P); m = 2 * np.hypot(*(B - A).T).reshape(NY, NX); out[i] = widest(m)
    return out


def widest(m):
    """every point takes the largest movement of its neighbours: a rock in front that races must not be cut"""
    p = np.pad(np.minimum(m, 999.0), 1, mode="edge"); return np.max([p[1 + j:p.shape[0] - 1 + j, 1 + k:p.shape[1] - 1 + k] for j in (-1, 0, 1) for k in (-1, 0, 1)], 0)


def join(blur, sharp, move):
    """-> picture, mask (1 = blurred one)"""
    H, W = blur.shape[:2]; d = np.abs(soft(blur, 3) - soft(sharp, 3)).max(2); m = smooth((d - 5) / 7); m = Image.fromarray(np.uint8(m * 255))
    for f in [ImageFilter.MaxFilter(13)] * 4 + [ImageFilter.MinFilter(13)] * 3: m = m.filter(f)                  # a little wider than what moves, and no holes inside somebody who moves
    m = np.asarray(m.filter(ImageFilter.GaussianBlur(5)), np.float32) / 255
    k = Image.fromarray(np.float32(smooth((move - CALM) / (SWING - CALM)))).resize((W, H), Image.BICUBIC); m = np.clip(np.maximum(m, np.asarray(k)), 0, 1)[..., None]; return np.uint8(np.clip(sharp * (1 - m) + blur * m + 0.5, 0, 255)), m[..., 0]


def main(a):
    o = dict(q.split("=", 1) for q in a if "=" in q); S, A, B = [q for q in a if "=" not in q][:3]; A, B = int(A), int(B); D = lambda f: os.path.join(f, "toons", S); sh, st = os.path.join(FRAMES, "sharp"), os.path.join(FRAMES, "still"); os.makedirs(D(st), exist_ok=True)
    cam = camera(S, range(A, B + 1), 1920, 1080)
    for i, m in cam.items(): print(f"{S} {i}: camera, pixels a picture: top {np.median(m[:NY // 3]):.1f}, middle {np.median(m[NY // 3:2 * NY // 3]):.1f}, bottom {np.median(m[2 * NY // 3:]):.1f}, fastest {m.max():.1f}", flush=True)
    if o.get("only") == "camera": return
    film(sh, "render", S, f"from={A}", f"to={B}", GS_MOMENTS="1"); src = {}
    for f in [q for q in o.get("blur", "").split(",") if q]:
        a0, b0 = (int(v) for v in os.path.basename(f)[:-4].split("_")[-2:]); T = os.path.join(FRAMES, "from_piece", S); os.makedirs(T, exist_ok=True); subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f, "-start_number", str(a0), os.path.join(T, "%04d.png")], check=True); src.update({i: os.path.join(T, "%04d.png" % i) for i in range(a0, b0 + 1)})
    for i in range(A, B + 1):
        n = "%04d.png" % i; q = os.path.join(D(sh), n); s = load(q); b = load(src.get(i, os.path.join(D(FRAMES), n))); fast = float((cam[i] > SWING).mean())
        if fast > 0.5: im, m = np.uint8(b), np.ones(b.shape[:2], np.float32); print(f"{S} {i}: LEFT AS IT IS, the camera moves too fast ({100 * fast:.0f} % of the picture)", flush=True)
        else: im, m = join(b, s, cam[i])
        Image.fromarray(im).save(os.path.join(D(st), n)); Image.fromarray(np.uint8(m * 255)).resize((640, 360)).save(os.path.join(D(st), "mask_%04d.jpg" % i)); shutil.copy(q[:-4] + ".json", os.path.join(D(st), n[:-4] + ".json"))
        g = lambda v: float(np.abs(np.diff(v[int(v.shape[0] * 0.86):, :, 1].astype(float), axis=1)).mean()); print(f"{S} {i}: blur kept on {100 * m.mean():.0f} % of the picture, grain at the bottom {g(b):.2f} -> {g(im):.2f} (sharp {g(s):.2f})", flush=True)
    film(st, "pack", S, f"from={A}", f"to={B}")


if __name__ == "__main__": main(sys.argv[1:])
