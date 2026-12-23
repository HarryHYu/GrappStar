"""The thin line in front of the bright sky: a yellow cord has almost the brightness of the sky there and seems to end at the tree tops. A real cord looks dark against a bright sky.
This step makes it a little darker there and nowhere else, in a film that is finished, without rendering the film again.
    python skyline.py masks NAME [frames=a,b,c]     with Blender: where is the line in every frame, and how much of what is behind it is sky -> src/data/line_NAME.npz (small)
    python skyline.py apply NAME IN OUT_FOLDER      the pictures of the film IN (or of a list for ffmpeg, *.txt) with the darker line, as PNG; first=N if IN begins later than frame 0
The masks come from the film's own scene: same camera, focus, zoom, movement and thickness of the line; launcher and dart hide the line where they stand in front of it."""
import os, sys, time, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np
DATA = os.path.join(HERE, "data"); W0, H0 = 1920, 1080
LOOK = dict(f_pull=((118, 84, 44), 3.4), b_shot=((136, 94, 40), 0.55))                  # colour of the line against the light, strength


def masks(name, opt):
    import bpy, films as F, gs_render as R
    from PIL import Image, ImageFilter
    f, n, blur, still = F.FILMS[name]; k = 1.0833 if still else 1.0; W, H = int(round(W0 * k / 2)) * 2, int(round(H0 * k / 2)) * 2; t0 = time.time(); tmp = opt.get("tmp") or os.path.join(os.path.expanduser("~"), "gs_render", "line"); os.makedirs(tmp, exist_ok=True)
    R.clean(); s = R.setup(W, H, int(opt.get("spp", 384)), threads=int(opt.get("threads", 1)), denoise=False, noise=0.0, transparent=True, bounces=(0, 0, 0, 0, 0)); s.render.use_motion_blur = blur; fr = f(); fr(0); print(f"scene {time.time() - t0:.0f} s", flush=True)
    m = bpy.data.materials.new("flat"); m.use_nodes = True; T = m.node_tree; T.nodes.clear(); e = T.nodes.new("ShaderNodeEmission"); o = T.nodes.new("ShaderNodeOutputMaterial"); T.links.new(e.outputs[0], o.inputs[0]); bpy.context.view_layer.material_override = m
    sol = [o for c in ("DART", "BASE") if c in bpy.data.collections for o in bpy.data.collections[c].objects if o.type != "EMPTY"]; own = {o.name for o in sol} | {o.name for o in bpy.data.collections["LINE"].objects if o.type != "EMPTY"}; env = [o for o in bpy.data.objects if o.type not in ("EMPTY", "LIGHT", "CAMERA") and o.name not in own and not o.hide_render]
    print(len(sol), "pieces,", len(env), "things in the field"); cam = s.camera
    def shot(box):
        F.region(W, H, box); p = os.path.join(tmp, name + ".png"); R.render(p); F.region(W, H, None); a = np.asarray(Image.open(p))[..., 3].astype(np.float32) / 255; os.remove(p); return a
    def show(line, solid, field):
        for q in [q for q in bpy.data.collections["LINE"].objects if q.type != "EMPTY"]: q.hide_render = not line
        for q in sol: q.hide_render = hid[q.name] or not solid or q.name not in close; q.is_holdout = line
        for q in env: q.hide_render = not field
    fl = [int(x) for x in opt["frames"].split(",")] if "frames" in opt else range(n); out = {}; back = None
    for i in fl:
        for q in sol: q.hide_render = False
        fr(i); hid = {q.name: q.hide_render for q in sol}; close = set(); bpy.context.view_layer.update(); L = [q for q in bpy.data.collections["LINE"].objects if q.name.startswith("rope")]
        if not L: continue
        v = np.empty(len(L[0].data.vertices) * 3, np.float32); L[0].data.vertices.foreach_get("co", v); v = v.reshape(-1, 3); M = np.array(L[0].matrix_world); v = v @ M[:3, :3].T + M[:3, 3]; C = np.array(cam.matrix_world.inverted()); v = v[(v @ C[2, :3] + C[2, 3]) < -0.03]; q = F.project(cam, v, W, H)
        if back is None or not still: 
            keep = os.path.join(tmp, f"back_{name}.npy")
            if still and os.path.exists(keep): back = np.load(keep)
            else: show(False, False, True); s.cycles.samples = 32; back = shot((0, 0, W, H)); s.cycles.samples = int(opt.get("spp", 384)); np.save(keep, back)
            near = np.asarray(Image.fromarray(((back < 0.97) * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(25))) > 0              # how much of every pixel is field and trees: once if the camera stands
        sky = np.where((back < 0.97).any(1))[0]; low = int(sky.max()) + 1 if len(sky) else 0; q = q[(q[:, 0] > -20) & (q[:, 0] < W + 20) & (q[:, 1] > -20) & (q[:, 1] < low + 20)]; j = q.round().astype(int); q = q[near[j[:, 1].clip(0, H - 1), j[:, 0].clip(0, W - 1)]]
        if len(q) < 2: continue
        a, b = np.floor(q.min(0) - 24), np.ceil(q.max(0) + 24); box = (int(max(0, a[0])), int(max(0, a[1])), int(min(W, b[0])), int(min(low, b[1])))
        if box[2] - box[0] < 8 or box[3] - box[1] < 8: continue
        for q in sol:                                                                                          # only the pieces that can be in this corner of the picture: much faster
            if hid[q.name]: continue
            c = np.array([list(p) + [1.0] for p in q.bound_box]) @ np.array(q.matrix_world).T; c = F.project(cam, c[:, :3], W, H)
            if len(c) < 8 or (c.max(0) + 24 >= box[:2]).all() and (c.min(0) - 24 <= box[2:]).all(): close.add(q.name)
        show(True, True, False); line = shot(box); g = back[box[1]:box[3], box[0]:box[2]]
        if float((line * (1 - g)).max()) < 0.02: continue
        show(False, True, False); s.cycles.samples = 64; body = shot(box); s.cycles.samples = int(opt.get("spp", 384)); A = line * (1 - g) * (1 - 0.5 * body)                    # half of it in front of the launcher's light parts, so that the line has no gap there
        if A.max() < 0.02: continue
        out[f"m{i}"] = np.clip(A * 255 + 0.5, 0, 255).astype(np.uint8); out[f"b{i}"] = np.array(box, np.int16); print(f"frame {i}: {box}, {len(close)} pieces, most {A.max():.2f}, {time.time() - t0:.0f} s", flush=True)
    p = opt.get("out") or os.path.join(DATA, f"line_{name}.npz"); np.savez_compressed(p, size=np.array([W, H]), frames=np.array(list(fl)), **out); print(p, len(out) // 2, "frames with the line against the sky,", os.path.getsize(p), "bytes")


def smooth(a):
    """a little softer: takes the grain out of the mask"""
    k = np.array([1, 4, 6, 4, 1], np.float32) / 16; a = np.pad(a, 2, mode="edge"); a = sum(w * a[:, i:a.shape[1] - 4 + i] for i, w in enumerate(k)); return sum(w * a[i:a.shape[0] - 4 + i] for i, w in enumerate(k))


def mask_in_film(z, i, n, still):
    """the mask of frame i where the film shows it (the slow push in is the one of films.compose)"""
    from PIL import Image
    if f"m{i}" not in z: return None
    W, H = [int(q) for q in z["size"]]; x0, y0, x1, y1 = [int(q) for q in z[f"b{i}"]]; A = np.zeros((H, W), np.float32); A[y0:y1, x0:x1] = smooth(z[f"m{i}"].astype(np.float32) / 255)
    if not still: return A
    z0, z1, cx, cy = still; u = i / (n - 1); e = u * u * (3 - 2 * u); zoom = z0 + (z1 - z0) * (0.35 * u + 0.65 * e); bw, bh = W / zoom, H / zoom; x, y = (W - bw) * cx, (H - bh) * cy; return np.asarray(Image.fromarray(A).resize((W0, H0), Image.LANCZOS, box=(x, y, x + bw, y + bh))).clip(0, 1)


def apply(name, src, out, opt):
    import re
    from PIL import Image
    t = open(os.path.join(HERE, "films.py")).read(); g = re.search(r"@film\(([\d.]+)[^\n]*\)\ndef " + name + r"\(", t); n = int(round(float(g[1]) * 24)); st = re.search(r"still=\(([^)]*)\)", g[0]); still = [float(q) for q in st[1].split(",")] if st else None
    z = dict(np.load(opt.get("masks") or os.path.join(DATA, f"line_{name}.npz"))); col, k = LOOK[name]; k = float(opt.get("k", k)); col = np.array([float(q) for q in opt["col"].split(",")] if "col" in opt else col, np.float32); first = int(opt.get("first", 0)); os.makedirs(out, exist_ok=True)
    a = ["-f", "concat", "-safe", "0", "-i", src] if src.endswith(".txt") else ["-i", src]; p = subprocess.Popen(["ffmpeg", "-v", "error", "-threads", "1", *a, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE); i, done = first, 0
    while True:
        b = p.stdout.read(W0 * H0 * 3)
        if len(b) < W0 * H0 * 3: break
        A = np.frombuffer(b, np.uint8).reshape(H0, W0, 3); m = mask_in_film(z, i, n, still)
        if m is not None: w = np.clip(k * m, 0, 0.9)[..., None]; A = np.clip(A * (1 - w) + col * w + 0.5, 0, 255).astype(np.uint8); done += 1
        Image.fromarray(A).save(f"{out}/{i:04d}.png", compress_level=1); i += 1
    p.wait(); print(f"{name}: {i - first} frames, line made darker in {done}")
    if first == 0 and "part" not in opt and i != n: sys.exit(f"{i} frames, {n} were expected")


if __name__ == "__main__":
    a = [q for q in sys.argv[1:] if "=" not in q]; opt = dict(q.split("=", 1) for q in sys.argv[1:] if "=" in q)
    if len(a) >= 2 and a[0] == "masks": masks(a[1], opt)
    elif len(a) >= 4 and a[0] == "apply": apply(a[1], a[2], a[3], opt)
    else: print(__doc__)
