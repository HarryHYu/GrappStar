"""The pictures of DEMO.md, rendered from the same drawings as the print files.  python pictures.py   (needs bpy, numpy, manifold3d, trimesh, pillow)"""
import math, os
import bpy, numpy as np
from mathutils import Vector
from manifold3d import Manifold
from PIL import Image, ImageDraw, ImageFont
import make as M

OUT = os.path.join(M.HERE, "img"); os.makedirs(OUT, exist_ok=True)
FONT = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"
ORANGE, BLUE, GREY, DARK, SAND, STEEL, RED, GREEN, WHITE = (0.85, 0.22, 0.02), (0.03, 0.16, 0.55), (0.45, 0.47, 0.5), (0.025, 0.025, 0.03), (0.55, 0.38, 0.19), (0.6, 0.62, 0.65), (0.6, 0.02, 0.02), (0.05, 0.4, 0.08), (0.8, 0.8, 0.8)


def mat(c, rough=0.6):
    k = f"m{c}{rough}"
    if k not in bpy.data.materials:
        m = bpy.data.materials.new(k); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (*c, 1); b.inputs["Roughness"].default_value = rough
    return bpy.data.materials[k]


def put(man, c, name="p", rough=0.6):
    g = man.to_mesh(); me = bpy.data.meshes.new(name); me.from_pydata(np.array(g.vert_properties)[:, :3].tolist(), [], np.array(g.tri_verts).tolist()); me.materials.append(mat(c, rough))
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); return o


def clean():
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; s.render.engine = "CYCLES"; s.cycles.samples = 24; s.cycles.use_denoising = True
    w = bpy.data.worlds.new("w"); s.world = w; w.use_nodes = True; bg = w.node_tree.nodes["Background"]; bg.inputs[0].default_value = (0.85, 0.88, 0.95, 1); bg.inputs[1].default_value = 0.75
    l = bpy.data.lights.new("sun", "SUN"); l.energy = 2.6; l.angle = 0.2; o = bpy.data.objects.new("sun", l); s.collection.objects.link(o); o.rotation_euler = (math.radians(42), math.radians(18), math.radians(-20))
    s.view_settings.view_transform = "Standard"


def shoot(name, look, frm, ortho=None, lens=60, w=1400, h=850, marks=()):
    """marks: (point in 3D, text) written onto the picture at that point"""
    s = bpy.context.scene; c = bpy.data.cameras.new("c"); o = bpy.data.objects.new("c", c); s.collection.objects.link(o); s.camera = o; o.location = frm; o.rotation_euler = (Vector(look) - Vector(frm)).to_track_quat("-Z", "Y").to_euler()
    c.clip_start, c.clip_end = 1, 100000; c.lens = lens
    if ortho: c.type = "ORTHO"; c.ortho_scale = ortho
    s.render.resolution_x, s.render.resolution_y = w, h; p = os.path.join(OUT, "_t.png"); s.render.filepath = p; bpy.ops.render.render(write_still=True)
    im = Image.open(p).convert("RGB"); d = ImageDraw.Draw(im); f = ImageFont.truetype(FONT, int(h * 0.042))
    from bpy_extras.object_utils import world_to_camera_view
    bpy.context.view_layer.update()
    for q, text in marks:
        v = world_to_camera_view(s, o, Vector(q)); x, y = v.x * w, (1 - v.y) * h; b = d.textbbox((0, 0), text, font=f); tw, th = b[2], b[3]
        x = min(max(x - tw / 2, 6), w - tw - 6); y = min(max(y - th / 2, 6), h - th - 10); d.rounded_rectangle((x - 8, y - 6, x + tw + 8, y + th + 8), 8, fill=(255, 255, 255), outline=(20, 20, 20), width=2); d.text((x, y), text, font=f, fill=(10, 10, 10))
    im.save(os.path.join(OUT, name + ".jpg"), quality=80, optimize=True); os.remove(p); print(name)


# ------------------------------------------------------------------ the cart put together (deck top at z = 0, ground for the wheels at z = -56)
def cart(level=9, lift=0.0):
    """level: how many building steps are done; the parts of step `level` are drawn `lift` mm away from their place"""
    off = lambda step, v: tuple(np.array(v, float) * (lift if step == level else 0))
    put(M.deck(), GREY, "deck")
    for x in (-M.AX, M.AX):
        if level >= 1: put(M.axle().rotate((0, 0, 90)).translate((x, 0, M.AXZ - 4)).translate(off(1, (0, 1.3, 0))), WHITE)
        for s in (1, -1):
            if level >= 2:
                put(M.wheel().rotate((-90 * s, 0, 0)).translate((x, 47 * s, M.AXZ)).translate(off(2, (0, s, 0))), DARK)
                put(screw().rotate((-90 * s, 0, 0)).translate((x, (47 + 4) * s, M.AXZ)).translate(off(2, (0, 2.2 * s, 0))), STEEL, rough=0.3)
    for s in (1, -1):
        if level >= 3:
            put(M.upright().translate((M.DRUM_X, M.UP_Y * s, 0)).translate(off(3, (0, 0, 1))), BLUE)
            put(M.washer().translate((M.DRUM_X, M.UP_Y * s, -7.4)).translate(off(3, (0, 0, -1))), BLUE)
            put(screw().rotate((180, 0, 0)).translate((M.DRUM_X, M.UP_Y * s, -7.4)).translate(off(3, (0, 0, -1.9))), STEEL, rough=0.3)
    if level >= 4:
        put(M.drum().rotate((-90, 0, 0)).translate((M.DRUM_X, -18.5, M.DRUM_Z)).translate(off(4, (0, 0, 1.2))), ORANGE)
        put(M.spindle().rotate((0, 0, 90)).translate((M.DRUM_X, 0, M.DRUM_Z - 4)).translate(off(4, (0, -1.7, 0))), WHITE)
    if level >= 5:
        put(M.crank().rotate((-90, 0, 0)).translate((M.DRUM_X, 25.4, M.DRUM_Z)).translate(off(5, (0, 1, 0))), ORANGE)
        put(M.washer().rotate((-90, 0, 0)).translate((M.DRUM_X, 31.4, M.DRUM_Z)).translate(off(5, (0, 2, 0))), ORANGE)
        put(screw().rotate((-90, 0, 0)).translate((M.DRUM_X, 33.8, M.DRUM_Z)).translate(off(5, (0, 2.6, 0))), STEEL, rough=0.3)


def screw(): return M.cyl(5.5, 2.5) + M.cyl(3, 10, (0, 0, -10))          # head sits on z = 0, shank below


def tube(pts, d, c):
    cu = bpy.data.curves.new("t", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = d / 2; sp = cu.splines.new("POLY"); sp.points.add(len(pts) - 1)
    for i, p in enumerate(pts): sp.points[i].co = (*p, 1)
    o = bpy.data.objects.new("t", cu); cu.materials.append(mat(c)); bpy.context.collection.objects.link(o)


def bag(at=(-56, 0, 14)): put(Manifold.sphere(1, 48).scale((27, 40, 15)).translate(at), (0.75, 0.65, 0.42), "bag", 0.35); [tube([(x, -45, 0), (x, -40, 24), (x, 0, 30), (x, 40, 24), (x, 45, 0)], 2.2, RED) for x in (-70, -42)]


def line(to): tube([(M.DRUM_X, 0, M.DRUM_Z - 9), (64, 0, 0), (69, 0, -18), (78, 0, -18), to], 1.6, RED)


ANCH = {"stick": (M.stick, WHITE), "dart": (M.dart, ORANGE), "plate": (M.plate, BLUE)}


def anchor(kind, at, turn=90):
    f, c = ANCH[kind]; put(f().rotate((0, 0, turn)).translate(at), c, kind)


def sand(z, x0=-260, x1=900, y0=-420, y1=420, dig=(), rough=0.8):
    n, m = 290, 210; X, Y = np.meshgrid(np.linspace(x0, x1, n), np.linspace(y0, y1, m)); r = np.random.default_rng(2)
    Z = z + 2.2 * np.sin(X / 37 + 2 * np.sin(Y / 61)) * np.sin(Y / 29) + r.normal(0, rough, X.shape)
    for cx, cy, rx, ry, dz in dig: Z += dz * np.exp(-(((X - cx) / rx) ** 2 + ((Y - cy) / ry) ** 2) ** 2)
    v = np.c_[X.ravel(), Y.ravel(), Z.ravel()]; i = np.arange(m - 1)[:, None] * n + np.arange(n - 1)[None]; f = np.stack([i, i + 1, i + n + 1, i + n], -1).reshape(-1, 4)
    me = bpy.data.meshes.new("s"); me.from_pydata(v.tolist(), [], f.tolist()); me.materials.append(mat(SAND, 0.95)); o = bpy.data.objects.new("sand", me); bpy.context.collection.objects.link(o)


def luggage_scale(x, y, z):
    put(M.box(95, 34, 20, (x, y, z + 10)), DARK, "scale", 0.35); put(M.box(34, 22, 1.5, (x - 8, y, z + 20.5)), (0.35, 0.6, 0.4), "lcd", 0.2)
    tube([(x + 47, y, z + 10), (x + 62, y, z + 10), (x + 66, y, z + 4)], 4, STEEL); tube([(x - 47, y, z + 10), (x - 60, y - 6, z + 8), (x - 62, y + 6, z + 8), (x - 47, y, z + 10)], 3, DARK)


def scene(name, kind="plate", marks=True, cam=((250, 0, 10), (640, -880, 500)), ortho=None, moved=0.0):
    clean(); sz = -24.0                                                  # sand surface: the wheels are sunk in almost to the axles
    cart(); bag(); AX = 560.0
    for o in list(bpy.context.collection.objects):
        if o.type in ("MESH", "CURVE"): o.location.x += moved
    sand(sz, dig=((moved - 55, 50, 40, 22, 9), (moved - 55, -50, 40, 22, 9), (moved + 55, 50, 40, 22, 9), (moved + 55, -50, 40, 22, 9)))
    if kind: anchor(kind, (AX, 0, sz - 80), -90)
    luggage_scale(440, 0, sz + 1)
    tube([(M.DRUM_X + moved, 0, M.DRUM_Z - 9), (64 + moved, 0, 0), (69 + moved, 0, -18), (78 + moved, 0, -18), (378, 0, sz + 11)], 1.6, RED); tube([(504, 0, sz + 5), (AX - 4, 0, sz + 1) if kind else (540, 60, sz + 2)], 1.6, RED)
    mk = [((0, 0, 100), "cart, wheels locked"), ((-60, -40, 50), "bag of sand"), ((440, -90, -10), "luggage scale: read this"), ((AX - 30, 0, 120), "anchor, 80 mm deep"), ((230, -40, -10), "line")] if marks else []
    shoot(name, cam[0], cam[1], ortho=ortho, lens=55, marks=mk)


if __name__ == "__main__":
    scene("setup")
    # ---- the three anchors side by side, cut free of the sand, with the mark
    clean()
    for i, k in enumerate(("stick", "dart", "plate")): anchor(k, (i * 110, 0, 0), 0)
    put(M.box(340, 1.5, 1.5, (110, -22, 80)), RED, "mark")
    shoot("anchors", (112, 0, 55), (112, -900, 190), ortho=350, w=1400, h=700, marks=[((0, 0, 140), "A  stick"), ((110, 0, 140), "B  dart shape"), ((220, 0, 140), "C  plate"), ((318, -22, 80), "80 mm")])
    # ---- the parts as they lie on the two plates
    for name, items in M.PLATES.items():
        clean(); P = M.parts(); put(M.box(256, 256, 1, (128, 128, -0.5)), (0.12, 0.12, 0.13), "bed", 0.8); marks = []
        nm = dict(deck="deck", wheel="wheel x4", axle="axle x2", upright="side x2", washer="washer x3", drum="drum", spindle="spindle", crank="crank", plate="C plate", dart="B dart shape", stick="A stick")
        for k, n, at in items:
            for x, y in at: put(P[k].translate((x + 2, y + 2, 0)), {"plate_1_cart": GREY, "plate_2_anchors": ORANGE}[name], k)
            b = P[k].bounding_box(); marks.append(((at[0][0] + 2 + b[3] / 2 - (-42 if k == "washer" else 0), at[0][1] + 2 + b[4] / 2, b[5] + 5), nm[k]))
        shoot(name, (128, 128, 0), (128, -60, 520), ortho=275, w=900, h=820, marks=marks)
    # ---- six building steps
    steps = [(1, 45), (2, 28), (3, 26), (4, 30), (5, 24), (6, 0)]
    for n, lift in steps:
        clean(); cart(min(n, 5), lift if n < 6 else 0)
        if n == 6: bag(); line((200, 0, -22))
        shoot(f"step{n}", (8, 0, 4), (270, -360, 245), lens=68, w=800, h=560, marks=[((-80, -40, 75), str(n))])
    # ---- what the film shows
    scene("shot_stuck", "plate", marks=False, cam=((0, 0, -5), (250, -360, 180)))
    scene("shot_loose", None, marks=False)
    scene("shot_out", "plate", marks=False, moved=200.0)
