"""Pictures. First: python make.py --dump parts.npz ; then, with a Python that has Blender (bpy): python render.py parts.npz TMPDIR [hero|anchors|steps|parts]
then: python pictures.py TMPDIR   (makes the small .webp files in pictures/)"""
import sys, os, math
import numpy as np, bpy
from mathutils import Vector
Z = np.load(sys.argv[1]); OUT = os.path.abspath(sys.argv[2]); WHAT = sys.argv[3:] or ["hero", "anchors", "steps", "parts"]; os.makedirs(OUT, exist_ok=True)
COL = dict(side_wheel_side="#2353c4", side_pawl_side="#2353c4", wheels_rear="#1c1d20", wheels_front="#1c1d20", winch="#E8622C", pawl="#e8c21c",
           anchor_peg="#b9bdc2", anchor_screw="#E8622C", anchor_plate="#2353c4", anchor_yours_example="#e8c21c")
ROVER = ["side_wheel_side", "side_pawl_side", "wheels_rear", "wheels_front", "winch", "pawl"]
def lin(h): return tuple((int(h[i:i + 2], 16) / 255) ** 2.2 for i in (1, 3, 5)) + (1,)
def mat(h, rough=0.45):
    m = bpy.data.materials.new(h); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = lin(h); b.inputs["Roughness"].default_value = rough; return m
def reset(samples=40):
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.engine = "CYCLES"; sc.cycles.samples = samples; sc.cycles.use_denoising = True; sc.view_settings.view_transform = "Standard"
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; bg = w.node_tree.nodes["Background"]; bg.inputs[0].default_value = (0.55, 0.57, 0.62, 1); bg.inputs[1].default_value = 0.35; return sc
def obj(name, v, f, m):
    me = bpy.data.meshes.new(name); me.from_pydata(np.asarray(v).tolist(), [], f if isinstance(f, list) else np.asarray(f).tolist()); me.update(); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); me.materials.append(m)
    me.shade_smooth(); me.set_sharp_from_angle(angle=math.radians(30)); return o
def light(loc, e, size, c=(1, 1, 1)):
    l = bpy.data.lights.new("a", "AREA"); l.energy = e; l.size = size; l.color = c; o = bpy.data.objects.new("a", l); bpy.context.scene.collection.objects.link(o); o.location = loc; o.rotation_euler = (-Vector(loc)).to_track_quat("-Z", "Y").to_euler()
def studio(floor_z, colour="#b4b1ab"):
    s = 3000; obj("floor", [(-s, -s, floor_z), (s, -s, floor_z), (s, s, floor_z), (-s, s, floor_z)], [(0, 1, 2, 3)], mat(colour, 0.8))
    light((-220, -300, 330), 1.9e6, 160); light((330, -90, 180), 0.7e6, 220, (0.85, 0.9, 1)); light((60, 260, 260), 1.6e6, 90, (1, 0.93, 0.85))
def camera(target, az, el, dist, lens, w, h, out):
    sc = bpy.context.scene; cam = bpy.data.cameras.new("c"); cam.lens = lens; cam.clip_end = 10000; o = bpy.data.objects.new("c", cam); sc.collection.objects.link(o); sc.camera = o
    a, e = math.radians(az), math.radians(el); d = Vector((math.cos(e) * math.sin(a), -math.cos(e) * math.cos(a), math.sin(e))); o.location = Vector(target) + d * dist; o.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
    sc.render.resolution_x, sc.render.resolution_y = w, h; sc.render.filepath = os.path.join(OUT, out); bpy.ops.render.render(write_still=True)
def line(pts, h="#d01c1c", r=0.7):
    c = bpy.data.curves.new("l", "CURVE"); c.dimensions = "3D"; c.bevel_depth = r; s = c.splines.new("POLY"); s.points.add(len(pts) - 1)
    for i, p in enumerate(pts): s.points[i].co = (*p, 1)
    o = bpy.data.objects.new("l", c); bpy.context.scene.collection.objects.link(o); c.materials.append(mat(h))
def arrow(a, b, r=2.0):
    """a fat red arrow from a to b"""
    a, b = Vector(a), Vector(b); d = (b - a).normalized(); u = d.orthogonal().normalized(); w = d.cross(u); n = 20; neck = b - d * r * 4.5
    ring = lambda c, q: [c + (u * math.cos(2 * math.pi * i / n) + w * math.sin(2 * math.pi * i / n)) * q for i in range(n)]
    v = ring(a, r) + ring(neck, r) + ring(neck, r * 2.6) + [b, a]
    f = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)] + [(n + i, n + (i + 1) % n, 2 * n + (i + 1) % n, 2 * n + i) for i in range(n)]
    f += [(2 * n + i, 2 * n + (i + 1) % n, 3 * n) for i in range(n)] + [((i + 1) % n, i, 3 * n + 1) for i in range(n)]
    obj("arrow", [tuple(p) for p in v], f, mat("#d01c1c"))
def add(n, move=(0, 0, 0)): obj(n, Z[f"{n}|v"] + np.array(move, float), Z[f"{n}|f"], mat(COL[n]))
HIGH_LINE = [(0, 5, 41), (48, 5, 97.5), (52, 5, 97), (200, 5, 1)]
LOW_LINE = [(0, 5, 41), (53, 5, 27.5), (57, 5, 26), (200, 5, 1)]
if "hero" in WHAT:
    reset(); [add(n) for n in ROVER]; studio(-0.05); line(HIGH_LINE); camera((30, 0, 42), 28, 17, 500, 85, 1600, 1100, "rover_high.png")
    reset(); [add(n) for n in ROVER]; studio(-0.05); line(LOW_LINE); camera((30, 0, 50), 8, 10, 570, 85, 1600, 900, "rover_low.png")
if "steps" in WHAT:
    W, H = 1000, 760
    def scene(floor=-0.05): reset(32); studio(floor, "#e9e6df")
    scene(); add("side_wheel_side"); add("pawl", (0, 62, 0)); arrow((34, 46, 67), (34, 14, 58)); camera((8, 8, 44), 62, 22, 520, 85, W, H, "step_1.png")
    scene(); add("side_wheel_side"); add("pawl"); add("side_pawl_side", (0, 55, 0))
    for x, z in ((-55, 25.5), (48, 93.5)): arrow((x, 62, z + 13), (x, 24, z + 13))
    camera((4, 14, 46), 58, 20, 540, 85, W, H, "step_2.png")
    scene(); add("side_wheel_side"); add("side_pawl_side"); obj("pawl_swung", Z["pawl_swung|v"], Z["pawl_swung|f"], mat(COL["pawl"])); add("winch", (0, 0, 82)); arrow((-27, -26, 140), (-27, -26, 72)); camera((6, 0, 76), 32, 17, 660, 85, W, H, "step_3.png")
    scene(-48); add("side_wheel_side"); add("side_pawl_side"); add("pawl"); add("winch"); add("wheels_rear", (0, 0, -44)); add("wheels_front", (0, 0, -44))
    for x in (-40, 44): arrow((x, -52, -34), (x, -52, 8))
    camera((4, 0, 26), 30, 14, 640, 85, W, H, "step_4.png")
    scene(); [add(n) for n in ROVER]; line(HIGH_LINE); camera((28, 0, 44), 30, 18, 540, 85, W, H, "step_5.png")
if "anchors" in WHAT:
    reset(); studio(-0.05)
    for i, n in enumerate(("anchor_peg", "anchor_screw", "anchor_plate", "anchor_yours_example")):
        v = Z[f"print:{n}|v"].copy()
        if n != "anchor_plate": v = np.stack([v[:, 0], v[:, 2], -v[:, 1]], 1)
        v[:, 0] -= v[:, 0].mean() if n == "anchor_plate" else 0; v[:, 1] -= (v[:, 1].max() + v[:, 1].min()) / 2; v[:, 2] -= v[:, 2].min(); v[:, 0] += (i - 1.5) * 50
        obj(n, v, Z[f"print:{n}|f"], mat(COL[n]))
    camera((0, 0, 8), 0, 55, 480, 85, 1600, 1000, "anchors.png")
if "parts" in WHAT:
    for n in ROVER[:3] + ["winch", "pawl", "anchor_peg", "anchor_screw", "anchor_plate", "anchor_yours_example"]:
        reset(24); v = Z[f"print:{n}|v"]; obj(n, v, Z[f"print:{n}|f"], mat(COL[n])); studio(-0.05)
        size = float(max(v.max(0) - v.min(0))); camera((0, 0, v[:, 2].max() * 0.4), 30, 35, size * 3.2 + 40, 85, 520, 420, f"_part_{n}.png")
