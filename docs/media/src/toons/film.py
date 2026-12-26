"""Renders the project film, shot by shot. Shots stand in the files film_*.py (one file for each helper), what is written on the picture in over_*.py.
  python film.py list                          all shots, seconds, pictures
  python film.py test ID [n=12] [w=480] [h=270] [spp=6] [from=0] [to=..]    n pictures spread over the shot, on one sheet: GS_FRAMES/toons/sheets/ID.jpg
  python film.py render ID [from=0] [to=..] [spp=16] [threads=4]            full HD pictures; what is there already is left alone, so it can be started again
  python film.py preview ID [step=2] [w=640] [h=360] [spp=6]   small film to look at, with the writing -> parts/toons/preview_ID.mp4
  test and preview with blur=1: quick movements blurred as in the real render (slower)
  python film.py over ID                       writes labels and lines onto the finished pictures (needs no Blender scene, quick, can be done again and again)
  python film.py pack ID [from=0] [to=..]      pictures -> docs/media/film/parts/toons/ID_FROM_TO.mp4 (very good quality), clean = without the writing
A shot:   @shot("mo3_yank")
          def mo3_yank(o): ...build the world once...; def fr(i): ...put everything where it belongs in picture i...; fr.marks = lambda i: dict(name=(x, y, z)); return fr"""
import os, sys, json, time, glob, subprocess, importlib, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.dirname(HERE), HERE]; import timeline as TL; os.environ.setdefault("GS_REPO", os.path.abspath(os.path.join(HERE, "../../../.."))); os.environ.setdefault("GS_ROVER", str(TL.rover(next((q for q in sys.argv[2:] if "=" not in q), "")))); os.environ.setdefault("GS_SOLAR", str(int(TL.solar(next((q for q in sys.argv[2:] if "=" not in q), "")))))
FR = os.path.join(os.environ.get("GS_FRAMES") or os.path.join(os.path.expanduser("~"), "gs_render", "frames"), "toons"); FPS = 24; SHOTS = {}; PARTS = os.path.join(os.environ["GS_REPO"], "docs/media/film/parts/toons")


def shot(name, sec=None, **k):
    """the length comes from timeline.py; sec only for try-outs that are not in it. ev = exposure, spp, noise, blur"""
    sec = TL.SEC.get(name, sec)
    def d(f): SHOTS[name] = dict(f=f, n=int(round(sec * FPS)), sec=sec, **k); return f
    return d


def load():
    sys.modules.setdefault("film", sys.modules[__name__])
    for p in sorted(glob.glob(os.path.join(HERE, "film_*.py"))): importlib.import_module(os.path.basename(p)[:-3])


def moments(name, i):
    """how many moments one picture is blended from: @shot(.., quick=[(first, last, how many), ..]) for quick movements, 1 = sharp. 4 for a throw, 8 for something that shoots through the picture"""
    if os.environ.get("GS_MOMENTS"): return int(os.environ["GS_MOMENTS"])                 # a few pictures again, blended finer: GS_MOMENTS=12 python film.py render ID from= to=
    return max([n for a, b, n in SHOTS[name].get("quick", ()) if a <= i <= b] or [1])


def blurred(sc, fr, i, n, p, spp):
    """real motion blur: n moments within half a picture's time, each rendered with a part of the light samples, blended as light (not as grey values). fr has to take pictures like 41.25"""
    import bpy, anim as A, numpy as np
    from PIL import Image
    S = 0; m = {}; had = sc.cycles.samples; own = sc.render.use_motion_blur; sc.render.use_motion_blur = False; sc.cycles.samples = max(3, math.ceil(spp * 1.6 / n)); q = p[:-4] + "_"
    for j in range(n):
        x = i + ((j + 0.5) / n - 0.5) * 0.5; fr(x); sc.frame_set(math.floor(x) + 10, subframe=x - math.floor(x)); sc.cycles.seed = j; bpy.context.view_layer.update()
        if j == n // 2 and hasattr(fr, "marks"): m = {k: A.seen(sc.camera, v) for k, v in fr.marks(i).items()}
        sc.render.filepath = q; sc.render.use_file_extension = True; bpy.ops.render.render(write_still=True); S = S + (np.asarray(Image.open(q + ".png").convert("RGB"), np.float32) / 255) ** 2.2
    os.remove(q + ".png"); sc.cycles.samples = had; sc.cycles.seed = 0; sc.render.use_motion_blur = own; json.dump(m, open(p[:-4] + ".json", "w")); Image.fromarray(np.uint8(np.clip((S / n) ** (1 / 2.2) * 255 + 0.5, 0, 255))).save(p)


def pictures(name, todo, w, h, spp, out, threads, again=False, quick=True):
    import gs_render as Rr, bpy, toon as K
    s = SHOTS[name]; Rr.clean(); K._m.clear(); sc = Rr.setup(w, h, spp, threads=threads, noise=s.get("noise", 0.04), exposure=s.get("ev", 0.0), look="AgX - Medium High Contrast", persistent=True, blur=s.get("blur", True)); t0 = time.time(); fr = s["f"](dict(w=w, h=h)); sc.view_settings.exposure = s.get("ev", 0.0); print(f"{name}: scene built in {time.time() - t0:.0f} s", flush=True); os.makedirs(out, exist_ok=True)
    import anim as A
    for i in todo:
        p = os.path.join(out, "%04d.png" % i)
        if os.path.exists(p) and not again: continue
        t0 = time.time(); n = moments(name, i) if quick else 1
        if n > 1: blurred(sc, fr, i, n, p, spp); print(f"{name} {i:4d}  {n} moments  {time.time() - t0:.1f} s", flush=True); continue
        im = fr(i)
        if hasattr(im, "save"): im.save(p); json.dump({}, open(p[:-4] + ".json", "w")); print(f"{name} {i:4d}  drawn {time.time() - t0:.1f} s", flush=True); continue          # fr gave a finished picture (PIL)
        sc.frame_set(i + 10); bpy.context.view_layer.update(); t1 = time.time(); m = {k: A.seen(sc.camera, q) for k, q in fr.marks(i).items()} if hasattr(fr, "marks") else {}; json.dump(m, open(p[:-4] + ".json", "w")); sc.render.filepath = p[:-4] + "_"; sc.render.use_file_extension = True; bpy.ops.render.render(write_still=True); os.replace(p[:-4] + "_.png", p); print(f"{name} {i:4d}  set {t1 - t0:.1f} s  render {time.time() - t1:.1f} s", flush=True)


def writing(name, i, p, q):
    """the picture p with its writing -> q. over_*.py: def ID(t, im, marks): ... return im   (PIL picture, full size; places as parts of the width and height)"""
    from PIL import Image
    f = OVER.get(name); im = Image.open(p).convert("RGB"); m = json.load(open(p[:-4] + ".json")) if os.path.exists(p[:-4] + ".json") else {}
    if f: im = f(i / FPS, im, m)
    im.save(q)


OVER = {}
def load_over():
    for p in sorted(glob.glob(os.path.join(HERE, "over_*.py"))):
        m = importlib.import_module(os.path.basename(p)[:-3])
        for k in getattr(m, "SHOTS", []): OVER[k] = getattr(m, k)


def main(a):
    load(); o = dict(q.split("=", 1) for q in a if "=" in q); a = [q for q in a if "=" not in q]; c = a[0] if a else "list"; load_over()
    if c == "list":
        for k, s in SHOTS.items(): print(f"{k:24s} {s['sec']:6.2f} s  {s['n']:5d} pictures")
        return
    n = SHOTS[a[1]]["n"]; A, B = int(o.get("from", 0)), min(int(o.get("to", n - 1)), n - 1); W, H = int(o.get("w", 480 if c == "test" else 1920)), int(o.get("h", 270 if c == "test" else 1080)); th = int(o.get("threads", os.cpu_count())); D = os.path.join(FR, a[1])
    if c == "test":
        from PIL import Image, ImageDraw
        m = B - A + 1 if o.get("n") == "all" else int(o.get("n", 12)); todo = sorted({int(round(A + (B - A) * k / max(m - 1, 1))) for k in range(m)}); T = os.path.join(FR, "test", a[1]); pictures(a[1], todo, W, H, int(o.get("spp", 6)), T, th, True, o.get("blur") == "1"); col = int(o.get("cols", 4 if m > 6 else 3)); rows = math.ceil(len(todo) / col); S = Image.new("RGB", (col * (W + 6), rows * (H + 6)), (30, 30, 30))
        for k, i in enumerate(todo):
            p = os.path.join(T, "%04d.png" % i); q = p[:-4] + "_o.jpg"; writing(a[1], i, p, q); im = Image.open(q); ImageDraw.Draw(im).text((6, 4), "%.2f s" % (i / FPS), fill=(255, 255, 255), stroke_width=1, stroke_fill=(0, 0, 0)); S.paste(im, ((k % col) * (W + 6) + 3, (k // col) * (H + 6) + 3))
        os.makedirs(os.path.join(FR, "sheets"), exist_ok=True); q = o.get("out") or os.path.join(FR, "sheets", a[1] + ".jpg"); S.save(q, quality=90); print(q, S.size)
    elif c == "preview":
        st = int(o.get("step", 2)); W, H = int(o.get("w", 640)), int(o.get("h", 360)); T = os.path.join(FR, "small", a[1]); todo = list(range(A, B + 1, st)); pictures(a[1], todo, W, H, int(o.get("spp", 6)), T, th, "new" in a, o.get("blur") == "1"); os.makedirs(T + "_o", exist_ok=True); os.makedirs(PARTS, exist_ok=True)
        for f in glob.glob(T + "_o/*"): os.remove(f)
        for k, i in enumerate(todo): writing(a[1], i, os.path.join(T, "%04d.png" % i), os.path.join(T + "_o", "%04d.png" % k))
        q = os.path.join(PARTS, f"preview_{a[1]}.mp4"); subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-framerate", str(FPS / st), "-i", T + "_o/%04d.png", "-r", str(FPS), "-c:v", "libx264", "-preset", "slow", "-crf", "24", "-pix_fmt", "yuv420p", q], check=True); print(q, os.path.getsize(q) // 1000, "kB")
    elif c == "render": pictures(a[1], range(A, B + 1), W, H, int(o.get("spp", SHOTS[a[1]].get("spp", 16))), D, th)
    elif c == "over":
        os.makedirs(D + "_over", exist_ok=True); from concurrent.futures import ProcessPoolExecutor as X
        with X(th) as x: list(x.map(writing, *zip(*[(a[1], i, os.path.join(D, "%04d.png" % i), os.path.join(D + "_over", "%04d.png" % i)) for i in range(A, B + 1)])))
        print("written:", B - A + 1)
    elif c == "pack":
        miss = [i for i in range(A, B + 1) if not os.path.exists(os.path.join(D, "%04d.png" % i))]
        if miss: sys.exit(f"missing pictures: {miss[:20]}")
        os.makedirs(PARTS, exist_ok=True); q = os.path.join(PARTS, f"{a[1]}_{A:04d}_{B:04d}.mp4"); subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-framerate", str(FPS), "-start_number", str(A), "-i", os.path.join(D, "%04d.png"), "-frames:v", str(B - A + 1), "-c:v", "libx265", "-preset", "slow", "-crf", "15", "-pix_fmt", "yuv420p10le", "-x265-params", "log-level=error", "-tag:v", "hvc1", q], check=True)
        json.dump({str(i): json.load(open(os.path.join(D, "%04d.json" % i))) for i in range(A, B + 1)}, open(q[:-4] + ".json", "w")); print(q, os.path.getsize(q) // 1000, "kB")


if __name__ == "__main__": main(sys.argv[1:])
