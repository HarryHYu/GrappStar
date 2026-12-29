"""Draws test ground with Blender, where it is known what lies in every square, and counts right and wrong squares.
Needs Blender as a Python module (bpy). Not needed on the Jetson.

    python make_test_ground.py OUTFOLDER --seeds 1 2 3        pictures + what is really there
    python make_test_ground.py OUTFOLDER --seeds 201 --hard   stones with the colour of the earth
    python make_test_ground.py OUTFOLDER --count              the scanner judges them, table of right and wrong"""
import argparse
import json
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ground import CELL, COLS, ROWS, Camera                          # noqa: E402

W, H = 1280, 720


def camera_of(seed):
    r = random.Random(seed * 7919)
    return Camera(height=round(r.uniform(0.40, 0.80), 2), tilt=round(r.uniform(24, 36), 1), hfov=72.0)


def things(seed, cam):
    """stones (x, z, radius) and grass patches (x, z, radius), some squares left empty"""
    r = random.Random(seed)
    z0 = cam.start(W, H)
    place = lambda: (r.uniform(-1.1, 1.1), r.uniform(z0, z0 + 2.2))
    stones = [(*place(), r.uniform(0.035, 0.11)) for _ in range(r.randint(7, 13))]
    grass = [(*place(), r.uniform(0.12, 0.30)) for _ in range(r.randint(3, 6))]
    stones = [s for s in stones if all(math.hypot(s[0] - g[0], s[1] - g[1]) > s[2] + g[2] + 0.03 for g in grass)]
    return stones, grass


def truth(stones, grass, cam):
    """per square: 1 soft, 2 grass, 3 stone, -1 borderline (only a little of a thing lies in it: not counted)"""
    z0 = cam.start(W, H)
    out = []
    for row in range(ROWS):
        line = []
        for col in range(COLS):
            x0, y0 = (col - COLS / 2) * CELL, z0 + row * CELL
            pts = [(x0 + CELL * (i + 0.5) / 10, y0 + CELL * (j + 0.5) / 10) for i in range(10) for j in range(10)]
            part = lambda lst: sum(any(math.hypot(x - a, z - b) < rad for a, b, rad in lst) for x, z in pts) / len(pts)
            s, g = part(stones), part(grass)
            line.append(3 if s >= 0.12 else 2 if g >= 0.45 else 1 if s < 0.02 and g < 0.08 else -1)
        out.append(line)
    return out


def draw(seed, folder, hard=False):
    import bpy
    from mathutils import Vector, noise
    r = random.Random(seed + 1000)
    cam = camera_of(seed)
    stones, grass = things(seed, cam)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene

    def material(name, a, b, scale, rough=0.95):
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        nt = m.node_tree
        bsdf = nt.nodes["Principled BSDF"]
        tex, ramp, coord = nt.nodes.new("ShaderNodeTexNoise"), nt.nodes.new("ShaderNodeValToRGB"), nt.nodes.new("ShaderNodeNewGeometry")
        tex.inputs["Scale"].default_value = scale
        tex.inputs["Detail"].default_value = 6
        ramp.color_ramp.elements[0].color, ramp.color_ramp.elements[0].position = (*a, 1), 0.35
        ramp.color_ramp.elements[1].color, ramp.color_ramp.elements[1].position = (*b, 1), 0.65
        nt.links.new(coord.outputs["Position"], tex.inputs["Vector"])
        nt.links.new(tex.outputs["Fac"], ramp.inputs["Fac"])
        nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
        bsdf.inputs["Roughness"].default_value = rough
        return m

    k = r.uniform(0.7, 1.25)
    soil = material("soil", (0.11 * k, 0.055 * k, 0.025 * k), (0.24 * k, 0.13 * k, 0.06 * k), r.uniform(25, 60))
    rock = material("rock", (0.17, 0.16, 0.15), (0.42, 0.40, 0.37), 30, 0.8)
    if hard:                                                     # stones with nearly the colour of the earth
        rock = material("rock", (0.13 * k, 0.07 * k, 0.035 * k), (0.28 * k, 0.17 * k, 0.09 * k), 30, 0.85)
    leaf = material("leaf", (0.035, 0.12, 0.012), (0.12, 0.33, 0.035), 40, 0.7)

    def mesh(name, verts, faces, mat):
        me = bpy.data.meshes.new(name)
        me.from_pydata(verts, [], faces)
        me.materials.append(mat)
        ob = bpy.data.objects.new(name, me)
        sc.collection.objects.link(ob)
        return ob

    mesh("ground", [(-6, -1, 0), (6, -1, 0), (6, 12, 0), (-6, 12, 0)], [(0, 1, 2, 3)], soil)
    ico_v, ico_f = [], []
    import bmesh
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0)
    ico_v = [v.co.copy() for v in bm.verts]
    ico_f = [[v.index for v in f.verts] for f in bm.faces]
    bm.free()

    def lump(name, x, y, rx, ry, rz, mat, rough):
        off = Vector((r.random() * 9, r.random() * 9, r.random() * 9))
        vs = []
        for v in ico_v:
            d = 1 + rough * noise.noise(v * 1.7 + off)
            vs.append((x + v.x * rx * d, y + v.y * ry * d, rz * 0.35 + v.z * rz * d))
        mesh(name, vs, ico_f, mat)

    for i, (x, z, rad) in enumerate(stones):
        lump("stone%d" % i, x, z, rad, rad * r.uniform(0.75, 1.0), rad * r.uniform(0.45, 0.85), rock, 0.45)
    for i in range(350):                                                     # crumbs of earth: must not count as stones
        rad = r.uniform(0.004, 0.011)
        lump("crumb%d" % i, r.uniform(-1.4, 1.4), r.uniform(0.2, 3.2), rad, rad, rad, soil, 0.5)
    for i, (x, z, rad) in enumerate(grass):
        vs, fs = [], []
        for _ in range(int(2600 * rad * rad / 0.04)):
            a, d = r.uniform(0, 2 * math.pi), rad * math.sqrt(r.random())
            bx, by = x + d * math.cos(a), z + d * math.sin(a)
            high, lean, turn = r.uniform(0.02, 0.06), r.uniform(0, 0.035), r.uniform(0, 2 * math.pi)
            wx, wy = 0.004 * math.cos(turn + 1.57), 0.004 * math.sin(turn + 1.57)
            n = len(vs)
            vs += [(bx - wx, by - wy, 0), (bx + wx, by + wy, 0), (bx + lean * math.cos(turn), by + lean * math.sin(turn), high)]
            fs.append((n, n + 1, n + 2))
        mesh("grass%d" % i, vs, fs, leaf)

    c = bpy.data.cameras.new("c")
    c.sensor_width, c.lens = 36.0, 36.0 / 2 / math.tan(math.radians(cam.hfov) / 2)
    ob = bpy.data.objects.new("c", c)
    sc.collection.objects.link(ob)
    ob.location = (0, 0, cam.height)
    ob.rotation_euler = (math.radians(90 - cam.tilt), 0, 0)
    sc.camera = ob
    sun = bpy.data.lights.new("s", "SUN")
    sun.energy, sun.angle = r.uniform(2.0, 4.5), 0.02
    so = bpy.data.objects.new("s", sun)
    so.rotation_euler = (math.radians(r.uniform(20, 55)), 0, math.radians(r.uniform(-150, 150)))
    sc.collection.objects.link(so)
    sc.world = bpy.data.worlds.new("w")
    sc.world.use_nodes = True
    bg = sc.world.node_tree.nodes["Background"]
    bg.inputs["Color"].default_value, bg.inputs["Strength"].default_value = (0.55, 0.65, 0.8, 1), r.uniform(0.5, 0.9)
    sc.render.engine = "CYCLES"
    sc.cycles.samples, sc.cycles.use_denoising = 12, True
    sc.render.resolution_x, sc.render.resolution_y = W, H
    sc.view_settings.view_transform = "Standard"
    sc.render.filepath = os.path.join(folder, "ground%02d.png" % seed)
    bpy.ops.render.render(write_still=True)
    with open(os.path.join(folder, "ground%02d.json" % seed), "w") as f:
        json.dump({"height": cam.height, "tilt": cam.tilt, "hfov": cam.hfov, "truth": truth(stones, grass, cam)}, f)


def count(folder, seeds=None):
    """table[really][said] over all pictures of the folder"""
    import glob

    import cv2
    from judge import MIN_CELL_PIXELS, MIN_INSIDE, judge
    from ground import CELL_PX
    table = [[0] * 4 for _ in range(4)]
    for path in sorted(glob.glob(os.path.join(folder, "ground*.json"))):
        if seeds and int(os.path.basename(path)[6:-5]) not in seeds:
            continue
        with open(path) as f:
            d = json.load(f)
        cam = Camera(d["height"], d["tilt"], d["hfov"])
        pic = cv2.imread(path[:-5] + ".png")
        h, w = pic.shape[:2]
        view, inside = cam.top_view(pic)
        widths = [cam.pixels_per_cell(r, w, h) for r in range(ROWS)]
        said = judge(view, inside, widths)
        for r in range(ROWS):
            for c in range(COLS):
                seen = (inside[r * CELL_PX:(r + 1) * CELL_PX, c * CELL_PX:(c + 1) * CELL_PX] > 0).mean()
                if d["truth"][r][c] > 0 and seen >= MIN_INSIDE and widths[r] >= MIN_CELL_PIXELS:
                    table[d["truth"][r][c]][int(said[r, c])] += 1
    return table


def report(table):
    print("really \\ said     soft  grass  stone  do not know")
    for k, name in ((1, "soft soil"), (2, "grass"), (3, "stone")):
        print("%-16s %5d  %5d  %5d  %5d" % (name, table[k][1], table[k][2], table[k][3], table[k][0]))
    right = sum(table[k][k] for k in (1, 2, 3))
    unknown = sum(table[k][0] for k in (1, 2, 3))
    total = sum(sum(table[k]) for k in (1, 2, 3))
    print("right %d, wrong %d, do not know %d, of %d squares that are in the picture" % (right, total - right - unknown, unknown, total))


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("folder")
    p.add_argument("--seeds", type=int, nargs="*")
    p.add_argument("--count", action="store_true")
    p.add_argument("--hard", action="store_true", help="stones with the colour of the earth")
    a = p.parse_args()
    os.makedirs(a.folder, exist_ok=True)
    if a.count:
        report(count(a.folder, a.seeds))
    else:
        for s in a.seeds or [1]:
            draw(s, a.folder, a.hard)
