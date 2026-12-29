"""The helpers' machines do not have NVIDIA's own model of the main computer (it must not be in this repository), so they draw our stand-in of the same size. Here only the spot with the computer is drawn again with the real one and put into their finished pictures.
  python patch_computer.py ID from= to= [threads=2]      takes the newest pieces of parts/toons that hold the pictures, writes ID_FROM_TO.mp4 + .json (new, so join.py takes it)"""
import os, sys, json, subprocess
import numpy as np
from PIL import Image, ImageFilter
import film
from film import *


def main(name, a, b, th):
    import bpy, gs_render as Rr, toon as K, anim as A, join as J; from mathutils import Vector; import film_base as FB
    assert os.path.exists(FB.JETSON), "the real model is not on this machine"
    film.load(); s = film.SHOTS[name]; D = os.path.join(film.FR, name); os.makedirs(D, exist_ok=True); own = {i: max((q for q in J.parts(name) if q[0] <= i <= q[1]), key=lambda q: os.path.getmtime(q[2])) for i in range(a, b + 1)}; W, H = 1920, 1080
    for p in sorted({q[2] for q in own.values()}):
        A0 = next(q[0] for q in own.values() if q[2] == p); m = json.load(open(p[:-4] + ".json"))
        for j, x in enumerate(J.read(p)):
            i = A0 + j
            if own.get(i, (0, 0, ""))[2] == p and not os.path.exists(os.path.join(D, "%04d.png" % i)): Image.fromarray(x).save(os.path.join(D, "%04d.new.png" % i)); json.dump(m.get(str(i), {}), open(os.path.join(D, "%04d.json" % i), "w"))
    Rr.clean(); K._m.clear(); sc = Rr.setup(W, H, s["spp"], threads=th, noise=s.get("noise", 0.04), exposure=s.get("ev", 0.0), look="AgX - Medium High Contrast", persistent=True, blur=True); fr = s["f"](dict(w=W, h=H)); sc.view_settings.exposure = s.get("ev", 0.0); o = bpy.data.objects["el_computer"]; r = sc.render; r.use_border = r.use_crop_to_border = True; import time
    for i in range(a, b + 1):
        p = os.path.join(D, "%04d.png" % i); raw = p[:-4] + ".new.png"
        if os.path.exists(p): continue
        t0 = time.time(); fr(i); q = []
        for u in (-0.3, 0.0, 0.3): sc.frame_set(i + 10 + (-1 if u < 0 else 0), subframe=u % 1.0); bpy.context.view_layer.update(); q += [A.seen(sc.camera, o.matrix_world @ Vector(c)) for c in o.bound_box]
        sc.frame_set(i + 10); q = np.array(q); im = Image.open(raw).convert("RGB")
        if not o.hide_render and (q[:, 2] > 0).all():
            x0, x1 = [int(np.clip(v, 0, W)) for v in (q[:, 0].min() * W - 26, q[:, 0].max() * W + 26)]; y0, y1 = [int(np.clip(v, 0, H)) for v in (q[:, 1].min() * H - 26, q[:, 1].max() * H + 26)]
            if x1 - x0 > 8 and y1 - y0 > 8:
                r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = x0 / W, x1 / W, 1 - y1 / H, 1 - y0 / H; r.filepath = p[:-4] + "_"; r.use_file_extension = True; bpy.ops.render.render(write_still=True); c = Image.open(p[:-4] + "_.png").convert("RGB"); w, h = c.size; assert abs(w - (x1 - x0)) < 3 and abs(h - (y1 - y0)) < 3, (c.size, x0, x1, y0, y1)
                e = [x0 > 0, y0 > 0, x1 < W, y1 < H]; M = np.ones((h, w), np.float32); f = lambda n: np.clip((np.arange(n) - 2) / 16.0, 0, 1)      # soft edge, but not at the edge of the picture
                if e[0]: M *= f(w)[None]
                if e[2]: M *= f(w)[::-1][None]
                if e[1]: M *= f(h)[:, None]
                if e[3]: M *= f(h)[::-1][:, None]
                was = np.asarray(im.crop((x0, y0, x0 + w, y0 + h)), np.float32); new = np.asarray(c, np.float32); rim = (M > 0) & (M < 1); print(f"{name} {i} spot {w}x{h}, its edge differs by {np.abs(was - new)[rim].mean():.1f} of 255, {time.time() - t0:.1f} s", flush=True)
                im.paste(Image.fromarray(np.uint8(np.clip(was * (1 - M[..., None]) + new * M[..., None] + 0.5, 0, 255))), (x0, y0)); os.remove(p[:-4] + "_.png")
        im.save(p); os.remove(raw)
    film.main(["pack", name, f"from={a}", f"to={b}"])


if __name__ == "__main__": o = dict(q.split("=", 1) for q in sys.argv if "=" in q); main(sys.argv[1], int(o["from"]), int(o["to"]), int(o.get("threads", 2)))
