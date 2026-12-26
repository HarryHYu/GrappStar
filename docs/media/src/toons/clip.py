"""frames of the flight into or out of his eye: clip.py PART in|out N W H SPP"""
import sys, os, math, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.dirname(HERE), HERE]; os.environ.setdefault("GS_REPO", os.path.abspath(os.path.join(HERE, "../../../..")))
import numpy as np, bpy, gs_render as Rr, gs_env as E, toon as K
from mathutils import Vector
import scenes
part, way, n, w, h, spp = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5]), int(sys.argv[6]); test = "test" in sys.argv; Rr.clean(); K._m.clear(); s = Rr.setup(w, h, spp, threads=4, noise=0.05, persistent=True); scenes.eye_clip(dict(part=part)); c = bpy.context.scene.camera; c.data.dof.use_dof = False; bpy.context.view_layer.update()
e, g, k = K.LOG["eye"], K.LOG["dir"], K.LOG["scale"]; far = c.location.copy(); q1 = c.rotation_quaternion.copy(); L1 = c.data.lens; c.data.clip_start = 0.0005; d0 = 0.104 * k; d1 = (far - e).length; os.makedirs("out/clip", exist_ok=True); print("eye", e[:], "looks", g[:], "camera", (far - e).normalized()[:])
import mathutils
for i in ([0, n // 3, 2 * n // 3, n - 1] if test else range(n)):
    f = f"out/clip/{part}_{way}_{i:03d}.png"
    if os.path.exists(f) and not test: continue
    t = i / (n - 1); u = t * t * (3 - 2 * t); u = u if way == "out" else 1 - u                    # 0 = in the eye, 1 = the whole scene
    d = d0 * (d1 / d0) ** u; v = min(1, max(0, (u - 0.35) / 0.65)); v = v * v * (3 - 2 * v); p = (e + g * d) * (1 - v) + (e + (far - e).normalized() * d) * v; q0 = (-g).to_track_quat("-Z", "Y"); qe = (e - p).to_track_quat("-Z", "Y"); c.location = p; c.rotation_quaternion = qe.slerp(q1, v); c.data.lens = 38 * (1 - v) + L1 * v; Rr.render(f)
