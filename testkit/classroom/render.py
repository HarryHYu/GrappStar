"""Pictures. First: python make.py --dump parts.npz   then, with a Python that has Blender (bpy): python render.py parts.npz [hero|anchors|parts|views]"""
import sys, os, math
import numpy as np, bpy
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "pictures"); os.makedirs(OUT, exist_ok=True)
Z = np.load(sys.argv[1]); WHAT = sys.argv[2:] or ["hero", "anchors", "parts"]
COL = dict(side_wheel_side="#2353c4", side_pawl_side="#2353c4", wheels_rear="#1c1d20", wheels_front="#1c1d20", winch="#E8622C", pawl="#e8c21c", anchor_peg="#b9bdc2", anchor_screw="#E8622C", anchor_plate="#2353c4")
def lin(h): return tuple((int(h[i:i + 2], 16) / 255) ** 2.2 for i in (1, 3, 5)) + (1,)
def mat(h, rough=0.45):
    m = bpy.data.materials.new(h); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = lin(h); b.inputs["Roughness"].default_value = rough; return m
def reset(samples=40):
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.engine = "CYCLES"; sc.cycles.samples = samples; sc.cycles.use_denoising = True; sc.view_settings.view_transform = "Standard"
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; bg = w.node_tree.nodes["Background"]; bg.inputs[0].default_value = (0.55, 0.57, 0.62, 1); bg.inputs[1].default_value = 0.35; return sc
def obj(name, v, f, m):
    me = bpy.data.meshes.new(name); me.from_pydata(np.asarray(v).tolist(), [], np.asarray(f).tolist()); me.update(); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); me.materials.append(m)
    me.shade_smooth(); me.set_sharp_from_angle(angle=math.radians(30)); return o
def light(loc, e, size, c=(1, 1, 1)):
    l = bpy.data.lights.new("a", "AREA"); l.energy = e; l.size = size; l.color = c; o = bpy.data.objects.new("a", l); bpy.context.scene.collection.objects.link(o); o.location = loc; o.rotation_euler = (-Vector(loc)).to_track_quat("-Z", "Y").to_euler()
def studio(floor_z):
    s = 3000; obj("floor", [(-s, -s, floor_z), (s, -s, floor_z), (s, s, floor_z), (-s, s, floor_z)], [(0, 1, 2, 3)], mat("#b4b1ab", 0.8))
    light((-220, -300, 330), 1.9e6, 160); light((330, -90, 180), 0.7e6, 220, (0.85, 0.9, 1)); light((60, 260, 260), 1.6e6, 90, (1, 0.93, 0.85))
def camera(target, az, el, dist, lens, w, h, out):
    sc = bpy.context.scene; cam = bpy.data.cameras.new("c"); cam.lens = lens; cam.clip_end = 10000; o = bpy.data.objects.new("c", cam); sc.collection.objects.link(o); sc.camera = o
    a, e = math.radians(az), math.radians(el); d = Vector((math.cos(e) * math.sin(a), -math.cos(e) * math.cos(a), math.sin(e))); o.location = Vector(target) + d * dist; o.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
    sc.render.resolution_x, sc.render.resolution_y = w, h; sc.render.filepath = out; bpy.ops.render.render(write_still=True)
def line(pts, h="#f2f2f2", r=0.7):
    c = bpy.data.curves.new("l", "CURVE"); c.dimensions = "3D"; c.bevel_depth = r; s = c.splines.new("POLY"); s.points.add(len(pts) - 1)
    for i, p in enumerate(pts): s.points[i].co = (*p, 1)
    o = bpy.data.objects.new("l", c); bpy.context.scene.collection.objects.link(o); c.materials.append(mat(h))
def add_rover():
    for n in ("side_wheel_side", "side_pawl_side", "wheels_rear", "wheels_front", "winch", "pawl"): obj(n, Z[f"{n}|v"], Z[f"{n}|f"], mat(COL[n]))
if "hero" in WHAT:
    reset(); add_rover(); studio(-0.05)
    line([(0, 2, 37), (48, 2, 93.5), (52, 2, 93), (190, 2, 1)], "#d01c1c")
    camera((28, 0, 40), 28, 17, 480, 85, 1600, 1100, os.path.join(OUT, "rover_high.png"))
    reset(); add_rover(); studio(-0.05)
    line([(0, 2, 37), (53, 2, 23.5), (57, 2, 22.5), (190, 2, 1)], "#d01c1c")
    camera((28, 0, 34), 8, 10, 500, 85, 1600, 900, os.path.join(OUT, "rover_low.png"))
if "anchors" in WHAT:
    reset(); studio(-0.05)
    for i, n in enumerate(("anchor_peg", "anchor_screw", "anchor_plate")):
        v = Z[f"print:{n}|v"].copy()
        if n != "anchor_plate": v = v[:, [0, 2, 1]] * np.array([1, 1, 1]); v[:, 1] -= v[:, 1].mean(); v[:, 2] -= v[:, 2].min(); f = Z[f"print:{n}|f"][:, ::-1]
        else: f = Z[f"print:{n}|f"]; v[:, 2] -= v[:, 2].min()
        v[:, 0] += (i - 1) * 45
        obj(n, v, f, mat(COL[n]))
    camera((0, 0, 8), 0, 55, 320, 85, 1600, 1000, os.path.join(OUT, "anchors.png"))
if "parts" in WHAT:
    for n in [k.split("|")[0][6:] for k in Z.files if k.startswith("print:") and k.endswith("|v")]:
        reset(24); v = Z[f"print:{n}|v"]; obj(n, v, Z[f"print:{n}|f"], mat(COL[n])); studio(-0.05)
        size = float(max(v.max(0) - v.min(0))); camera((0, 0, v[:, 2].max() * 0.4), 30, 35, size * 3.2 + 40, 85, 520, 420, os.path.join(OUT, f"_part_{n}.png"))
