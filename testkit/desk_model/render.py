"""Pictures of the desk model.  First: python make.py --dump parts.npz     then (Python with bpy): python render.py parts.npz [hero|exploded|plates|views ...]"""
import sys, os, math
import numpy as np, bpy
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__))
Z = np.load(sys.argv[1]); WHAT = sys.argv[2:] or ["hero", "exploded", "plates"]
HEX = dict(black="#1c1d20", orange="#E8622C", blue="#2353c4", grey="#b9bdc2")
def lin(h): return tuple((int(h[i:i + 2], 16) / 255) ** 2.2 for i in (1, 3, 5)) + (1,)

def material(name, hexc, rough=0.45, layers=True):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = lin(hexc); b.inputs["Roughness"].default_value = rough
    return m

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene; sc.render.engine = "CYCLES"; sc.cycles.samples = 48; sc.cycles.use_denoising = True
    sc.view_settings.view_transform = "Standard"
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; bg = w.node_tree.nodes["Background"]; bg.inputs[0].default_value = (0.55, 0.57, 0.62, 1); bg.inputs[1].default_value = 0.35
    return sc

def add(name, v, f, mat, off=(0, 0, 0)):
    me = bpy.data.meshes.new(name); me.from_pydata((v + np.array(off)).tolist(), [], f.tolist()); me.update()
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob); me.materials.append(mat)
    me.shade_smooth(); me.set_sharp_from_angle(angle=math.radians(30))
    return ob

def light(loc, energy, size, color=(1, 1, 1)):
    l = bpy.data.lights.new("a", "AREA"); l.energy = energy; l.size = size; l.color = color; o = bpy.data.objects.new("a", l); bpy.context.scene.collection.objects.link(o)
    o.location = loc; o.rotation_euler = (-Vector(loc)).to_track_quat("-Z", "Y").to_euler()

def studio(sc, floor_z):
    me = bpy.data.meshes.new("floor"); s = 3000; me.from_pydata([(-s, -s, floor_z), (s, -s, floor_z), (s, s, floor_z), (-s, s, floor_z)], [], [(0, 1, 2, 3)])
    ob = bpy.data.objects.new("floor", me); sc.collection.objects.link(ob); me.materials.append(material("floor", "#b4b1ab", 0.8))
    light((-220, -300, 330), 1.9e6, 160); light((330, -90, 180), 0.7e6, 220, (0.85, 0.9, 1)); light((60, 260, 260), 1.6e6, 90, (1, 0.93, 0.85))

def camera(sc, target, az, el, dist, lens, w, h, out):
    cam = bpy.data.cameras.new("c"); cam.lens = lens; cam.clip_end = 10000; o = bpy.data.objects.new("c", cam); sc.collection.objects.link(o); sc.camera = o
    a, e = math.radians(az), math.radians(el); d = Vector((math.cos(e) * math.sin(a), -math.cos(e) * math.cos(a), math.sin(e)))
    o.location = Vector(target) + d * dist; o.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
    sc.render.resolution_x, sc.render.resolution_y = w, h; sc.render.filepath = out; bpy.ops.render.render(write_still=True)

def keys(prefix):
    return [(k.split("|")[0], k.split("|")[1]) for k in Z.files if k.endswith("|v") and k.startswith("print:") == (prefix == "print:")]

def assembled(offsets={}):
    mats = {c: material(c, h) for c, h in HEX.items()}
    for n, c in keys(""):
        add(n, Z[f"{n}|{c}|v"], Z[f"{n}|{c}|f"], mats[c], offsets.get(n, (0, 0, 0)))

OUT = os.path.join(HERE, "pictures"); os.makedirs(OUT, exist_ok=True)
if "hero" in WHAT:
    sc = reset(); assembled(); studio(sc, -7.05); camera(sc, (4, -4, 36), 30, 20, 520, 85, 1600, 1200, os.path.join(OUT, "hero.png"))
if "views" in WHAT:
    for n, az, el in (("front", 0, 6), ("back", 150, 25), ("top", 0, 80), ("muzzle", 80, 15)):
        sc = reset(); sc.cycles.samples = 16; assembled(); studio(sc, -7.05); camera(sc, (4, 0, 40), az, el, 560, 90, 800, 700, os.path.join(OUT, f"view_{n}.png"))
if "exploded" in WHAT:
    a = math.radians(38); up = np.array([-math.sin(a), 0, math.cos(a)]); fw = np.array([math.cos(a), 0, math.sin(a)])
    o = dict(deck=(0, 0, -30), letters=(0, -28, -44), aframe=(0, 0, 0), rail=up * 34, gears=(0, -48, 0), pivot_pin=(0, -96, 6), motor=(-18, -78, -4),
             dart_body=up * 78, nose=up * 78 + fw * 22, axle=up * 78 + np.array([0, -52, 0]), drill_left=up * 78 + np.array([0, -30, 0]), drill_right=up * 78 + np.array([0, 34, 0]) + up * 14, leg=up * 104)
    sc = reset(); assembled(o); studio(sc, -75); camera(sc, (-4, -14, 68), 34, 24, 860, 85, 1600, 1400, os.path.join(OUT, "exploded.png"))
if "plates" in WHAT:
    sc = reset(); mats = {c: material(c, h) for c, h in HEX.items()}; bedm = material("bed", "#6d6a5c", 0.6)
    spots = dict(black=(0, 0), grey=(280, 0), blue=(0, -280), orange=(280, -280))
    for col, (bx, by) in spots.items():
        v = np.array([(0, 0, -1.0), (256, 0, -1.0), (256, 256, -1.0), (0, 256, -1.0)], float); add("bed" + col, v, np.array([[0, 1, 2, 3]]), bedm, (bx, by, 0))
        x = y = row = 0.0
        for n, c in keys("print:"):
            if c != col or n == "print:keyring": continue
            v, f = Z[f"{n}|{c}|v"], Z[f"{n}|{c}|f"]; w, d = v[:, 0].max() - v[:, 0].min(), v[:, 1].max() - v[:, 1].min()
            if x + w > 236: x, y, row = 0.0, y + row + 8, 0.0
            add(n, v, f, mats[c], (bx + 10 + x + w / 2, by + 10 + y + d / 2, 0)); x += w + 8; row = max(row, d)
    light((-200, -600, 700), 0.8e7, 350); light((700, 100, 500), 0.4e7, 350); camera(sc, (268, -40, 0), 0, 62, 1250, 70, 1600, 1300, os.path.join(OUT, "plates.png"))
if "keyring" in WHAT:
    sc = reset(); k = [k for k in Z.files if k.startswith("print:keyring") and k.endswith("|v")][0]
    add("keyring", Z[k], Z[k[:-1] + "f"], material("orange", HEX["orange"])); studio(sc, -0.05); camera(sc, (0, 0, 5), 24, 38, 190, 85, 1200, 750, os.path.join(OUT, "keyring.png"))
