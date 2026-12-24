"""winch_bench: the small hand winch of stage 3 (base/stages/3_winch_by_hand) on a workbench at a window, warm evening light.
The cord runs from the top of the drum level to a luggage scale whose strap goes round a wooden post. The display is blank,
there are no words and no numbers. shots.py takes it in by register(). Winch parts from data/last; sizes in mm unless said."""
import os, json, math
import numpy as np, bpy
from mathutils import Vector
import gs_mats as G, gs_models as D, gs_env as E
from gs_mats import N, srgb, M
from shot_mornings import wood_mat, scale_thing, pencil

DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "last")
BOARD = 18.0                                                   # the board's thickness; its underside lies on the bench (z = 0)
AX, AZ, RAIL = -228.0, -85.0, math.radians(34.0)               # the winch's shaft in the machine (mm) and the rail's climb, which is taken out here


def winch(cord, turn):
    """the winch and its hand crank, as built in stage 3. turn: the crank's arm, degrees from straight up towards -x"""
    info = json.load(open(os.path.join(DATA, "base.json")))["parts"]; Z = np.load(os.path.join(DATA, "base_mesh.npz"))
    mats = dict(PLA=G.pla("grey", "#a3a7ab", 0.38), TPU=G.tpu("soft", "#ff6a13")); cf = G.ppacf()
    def verts(k):
        m = np.array(info[k]["M0"], float); v = Z[k + "|v"].astype(float); return v @ m[:3, :3].T + m[:3, 3]
    got = {}
    for k in ("winch_frame", "winch_drum", "winch_collar", "winch_shaft", "winch_bushing", "winch_finger_drum", "winch_finger_collar", "winch_line_pack",
              "s:soft finger drum", "s:soft finger collar", "s:bushing", "crank"):
        v, f = verts(k), Z[k + "|f"].astype(np.int64); m = info[k].get("material")
        if k == "winch_line_pack": mat = G.wound("pack", cord, axis=1)
        elif k.startswith("s:"): mat = M("zinc")
        else: mat = None if k == "crank" else cf if m == "PPA-CF" else mats[m]
        if k == "crank":                                                              # the same crank that drives the launcher, turned round onto the winch's six sided end
            mat = G.pla("orange", "#ff6a13"); x, y, z = -v[:, 0], 40.0 - (v[:, 1] - v[:, 1].min()), v[:, 2]; a = math.radians(turn)
            v = np.c_[AX + x * math.cos(a) - z * math.sin(a), y, AZ + x * math.sin(a) + z * math.cos(a)]
        else:                                                                         # level: in the machine it sits on the climbing rail
            x, z = v[:, 0] - AX, v[:, 2] - AZ; v = np.c_[AX + x * math.cos(RAIL) + z * math.sin(RAIL), v[:, 1], AZ - x * math.sin(RAIL) + z * math.cos(RAIL)]
        got[k] = (v, f, mat)
    off = np.array([48.0, -110.0, -got["winch_frame"][0][:, 2].min()])                # the frame stands on the bench
    for k, (v, f, mat) in got.items():
        v, f = D.weld(v + off, f); D.obj("winch_" + k, D.mesh(k, v * D.MM, f, mat), "BASE")
    return {k: v + off for k, (v, f, mat) in got.items()}


def outside_mat():
    """the garden behind the window, far out of focus: dark hedge, lighter leaves, the evening sky above"""
    n = N("outside"); p = n.geo().outputs["Position"]; h = n.add(n.sep(p)[2], n.mul(n.sub(n.noise(p, 3.2, 4.0, 0.65), 0.5), 0.55))
    leaf = n.mix(n.remap(n.noise(p, 9.0, 4.0, 0.7), 0.35, 0.68, 0.0, 1.0), srgb("#18210f"), srgb("#8f8a3a"))
    leaf = n.mix(n.remap(n.noise(p, 21.0, 2.0, 0.5), 0.55, 0.72, 0.0, 0.8), leaf, srgb("#e0a94a"))
    sky = n.mix(n.remap(h, 0.16, 0.55, 0.0, 1.0), srgb("#ffc98a"), srgb("#c9c3c8"))
    col = n.mix(n.remap(h, 0.03, 0.17, 0.0, 1.0), leaf, sky)
    em = n.nt.nodes.new("ShaderNodeEmission"); n.nt.links.new(col, em.inputs[0]); em.inputs[1].default_value = 1.15
    out = [x for x in n.nt.nodes if x.type == "OUTPUT_MATERIAL"]; out = out[0] if out else n.nt.nodes.new("ShaderNodeOutputMaterial"); n.nt.links.new(em.outputs[0], out.inputs[0]); return n.m


def room():
    b = D.Build(); w = wood_mat("workbench", 0.62)
    for k in range(5): b.box((-800, -460 + k * 168, -45), (800, -460 + k * 168 + 165, 0), w, 2.5, 3)
    b.make("bench", "BASE")
    b = D.Build(); wall = G.plain("wall", "#b9a58c", 0.9, 0.15, tex=6.0, bev=0.0); paint = G.plain("frame_paint", "#d8d0c0", 0.45, 0.4, tex=2.0, bev=0.001)
    Y, x0, x1, z0, z1 = 390.0, -390.0, 390.0, 30.0, 640.0
    for lo, hi in (((-1500, Y, -900), (x0, Y + 90, 1500)), ((x1, Y, -900), (1500, Y + 90, 1500)), ((x0, Y, -900), (x1, Y + 90, z0)), ((x0, Y, z1), (x1, Y + 90, 1500))): b.box(lo, hi, wall, 2.0, 2)
    b.box((x0 - 30, Y - 45, z0 - 4), (x1 + 30, Y + 60, z0 + 22), paint, 4.0, 3)                                     # the sill
    for x in (x0, 45.0, x1 - 34): b.box((x, Y + 30, z0 + 22), (x + 34, Y + 66, z1), paint, 3.0, 2)
    for z in (z0 + 22, z1 - 34): b.box((x0, Y + 32, z), (x1, Y + 64, z + 34), paint, 3.0, 2)
    b.make("wall", "ENV")
    V = np.array([(-2.6, 1.7, -1.2), (2.6, 1.7, -1.2), (2.6, 1.7, 2.2), (-2.6, 1.7, 2.2)]); o = D.obj("outside", D.mesh("outside", V, [[0, 1, 2, 3]], outside_mat()), "ENV"); o.visible_shadow = False


def light(az, el, sun, fill):
    w, nt, bg = E.world((0.16, 0.12, 0.095), 1.0)
    l = bpy.data.lights.new("sun", "SUN"); l.energy = sun; l.angle = math.radians(1.2); l.color = (1.0, 0.62, 0.32); s = bpy.data.objects.new("sun", l); bpy.context.scene.collection.objects.link(s)
    a, e = math.radians(az), math.radians(el); d = Vector((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e))); s.rotation_mode = "QUATERNION"; s.rotation_quaternion = (-d).to_track_quat("-Z", "Y")
    E.area("window", (0.0, 0.36, 0.34), (-0.05, 0.0, 0.0), (0.70, 0.46), 2.6 * fill, (1.0, 0.80, 0.60))
    E.area("room", (-0.75, -0.80, 0.62), (0.0, 0.0, 0.05), (0.7, 0.55), 5.0 * fill, (1.0, 0.88, 0.76))
    E.area("side", (0.90, -0.35, 0.30), (0.0, 0.0, 0.07), (0.3, 0.4), 1.4 * fill, (0.86, 0.90, 1.0))


def scene(o):
    cord = o("cord", "#e25d08"); room(); W = winch(cord, o("turn", 12.0)); P, F = W["winch_line_pack"], W["winch_frame"]
    zl = float(P[:, 2].max()) - 0.5; y = float((P[:, 1].min() + P[:, 1].max()) / 2); x0 = float((P[:, 0].min() + P[:, 0].max()) / 2)   # the cord: off the top of the drum, level
    xs = x0 + o("gap", 215.0) + 103.0; xw = float(F[:, 0].max())                               # the scale's middle; the frame's front wall
    b = D.Build(); b.box((xw, -70, 0), (xw + min(118.0, o("gap", 215.0) - 40.0), 92, BOARD), wood_mat("board", 1.05), 1.5, 2); b.make("board", "BASE")     # screwed to the front wall
    for q in scale_thing(): q.location = (xs * D.MM, y * D.MM, (zl - 2.0) * D.MM)
    a = np.linspace(x0, xs - 103.0, 200); D.line_obj("cord", np.c_[a, np.full(200, y), np.full(200, zl)], "LINE", 1.25, m=G.rope("cord", cord))
    t = np.linspace(0, 6 * math.pi, 120); v, f = D.tube(np.c_[xs - 102.4 + 2.3 * np.sin(t), y + t * 0.16 - 1.5, zl + 2.4 * np.cos(t) - 0.6], 0.55, 8); D.obj("knot", D.mesh("knot", v * D.MM, f, G.rope("cord", cord), smooth=80), "LINE")
    b = D.Build(); post = wood_mat("post", 0.8); b.box((xs + 47, y - 34, 0), (xs + 115, y + 34, 22), post, 3.0, 3); b.cyl((xs + 76, y, 20), (xs + 76, y, zl + 34), 9.0, post, seg=64); b.make("post", "BASE")
    for q in pencil(): q.location = Vector((0.02, -0.105, 0.0046)); q.rotation_euler = (0, 0, 0.34)


def register(g):
    o = g["o"]

    def winch_bench():
        """the small hand winch on a workbench at a window"""
        scene(o); light(o("az", 58.0), o("el", 19.0), o("sun", 4.2), o("fill", 1.0))
        E.camera(o("cam", (0.070, -0.730, 0.335)), o("tgt", (-0.010, 0.030, 0.092)), o("lens", 52.0), o("f", 5.6), focus=o("focus", (-0.155, -0.04, 0.09)))

    def winch_bench_tall():
        """the same upright, seen from behind the crank: the post a little closer, the same light"""
        g["OPT"].setdefault("gap", "150"); g["OPT"].setdefault("turn", "65"); scene(o); light(o("az", 58.0), o("el", 19.0), o("sun", 4.2), o("fill", 1.0))
        E.camera(o("cam", (-0.640, -0.790, 0.520)), o("tgt", (-0.045, 0.020, 0.110)), o("lens", 62.0), o("f", 6.3), focus=o("focus", (-0.155, -0.04, 0.09)))

    g["SHOTS"]["winch_bench_tall"] = winch_bench_tall; g["EV"]["winch_bench_tall"] = o("ev", 0.2)
    g["SHOTS"]["winch_bench"] = winch_bench; g["EV"]["winch_bench"] = o("ev", 0.2)
