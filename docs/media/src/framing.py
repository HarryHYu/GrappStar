"""Is everything inside the picture? By numbers, for every frame of a film, nothing is rendered.
framing.py NAME [step=1] [only=part,part] [each=1] [settled=1: only parts that have reached their last place, for the building films]
    the smallest distance to the four edges in percent of the picture (below 0: cut off), and in which frame"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, numpy as np, films as F, gs_render as R, gs_mats as G

PTS = {}


def pts(o):
    live = o.name.startswith(("rope", "base_coil", "dart_span", "base_launch_bumper")); v = None if live else PTS.get(o.name)
    if v is None:
        v = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get("co", v); v = v.reshape(-1, 3); v = v[np.unique(np.concatenate([np.argmax(v @ D, 0), np.argmin(v @ D, 0)]))]
        if not live: PTS[o.name] = v
    m = np.array(o.matrix_world); return v @ m[:3, :3].T + m[:3, 3]


D = np.random.default_rng(1).normal(size=(3, 160)); D /= np.linalg.norm(D, axis=0)                      # the outermost points in 320 directions are enough


def seen(o):
    while o:
        if o.hide_render: return False
        o = o.parent
    return True


def main():
    a = sys.argv[1:]; opt = dict(q.split("=", 1) for q in a[1:] if "=" in q); name = a[0]; W, H = 1920, 1080; f, n, blur, still = F.FILMS[name]; F.OPT.update({k: v for k, v in opt.items() if k not in ("step", "only", "each", "settled")}); R.clean(); R.setup(W, H, 4); fr = f(); only = opt.get("only", "").split(",") if "only" in opt else None; rows = {}; last = {}
    if "settled" in opt: fr(n - 1); bpy.context.view_layer.update(); last = {o.name: np.array(o.matrix_basis) for o in bpy.data.objects}
    for i in sorted(set(list(range(0, n, int(opt.get("step", 1)))) + [n - 1])):
        fr(i); bpy.context.view_layer.update(); cam = bpy.context.scene.camera
        for c in ("DART", "BASE", "LINE"):
            if c not in bpy.data.collections: continue
            for o in bpy.data.collections[c].objects:
                if o.type != "MESH" or o.name == "block" or o.hide_render or not len(o.data.vertices) or min(abs(s) for s in o.matrix_world.to_scale()) < 0.02: continue
                if last and np.abs(np.array(o.matrix_basis) - last[o.name]).max() > 0.001: continue
                k = o.name if only or "each" in opt else c
                if only and not any(q in o.name for q in only): continue
                p = pts(o); q = F.project(cam, p, W, H) / [W, H]
                if len(q) < len(p): q = np.vstack([q, [[-9, -9]]])                                           # something is behind the camera
                if still == "shots": x, y, z = fr.shots.window(i); q = (q - [x, y]) / z
                elif still: z0, z1, cx, cy = still; u = i / (n - 1); z = z0 + (z1 - z0) * (0.35 * u + 0.65 * F.ease(u)); q = (q - (1 - 1 / z) * np.array([cx, cy])) * z
                m = np.r_[q.min(0), 1 - q.max(0)] * 100; rows.setdefault(k, {}); r = rows[k]; r[i] = np.minimum(r[i], m) if i in r else m
    for k, r in rows.items():
        A = np.array(list(r.values())); I = np.array(list(r)); j = A.argmin(0); bad = I[(A < 0).any(1)]; run = []
        for b in bad:
            if run and b <= run[-1][1] + int(opt.get("step", 1)): run[-1][1] = b
            else: run.append([b, b])
        print(f"{k:28s} " + "  ".join(f"{e} {A[j[q], q]:6.1f} (frame {I[j[q]]})" for q, e in enumerate(("left", "top", "right", "bottom"))) + ("   cut off in " + ", ".join(f"{x}-{y}" for x, y in run) if run else "   always inside"), flush=True)


if __name__ == "__main__": main()
