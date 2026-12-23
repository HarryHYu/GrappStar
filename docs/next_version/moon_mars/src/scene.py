"""Two Blender pictures of the idea (pip bpy, CPU). Run: python scene.py slope   and   python scene.py cut
Rover and anchor are simple shapes made here, not a real design."""
import bpy, math, random, sys, os
from mathutils import Vector, noise
which = sys.argv[1]; OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "img", f"render_{which}.png")
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
def mat(n, col, rough=.6, metal=0., bump=0.):
    m = bpy.data.materials.new(n); m.use_nodes = True; t = m.node_tree; b = t.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal
    if bump:
        x = t.nodes.new("ShaderNodeTexNoise"); x.inputs["Scale"].default_value = 90; x.inputs["Detail"].default_value = 8; u = t.nodes.new("ShaderNodeBump"); u.inputs["Strength"].default_value = bump; u.inputs["Distance"].default_value = .01
        g = t.nodes.new("ShaderNodeTexCoord"); t.links.new(g.outputs["Object"], x.inputs["Vector"]); t.links.new(x.outputs["Fac"], u.inputs["Height"]); t.links.new(u.outputs["Normal"], b.inputs["Normal"])
    return m
SOIL, DEEP = mat("soil", (.23, .22, .205), .95, 0, .55), mat("deep", (.13, .125, .118), .97, 0, .6)
GOLD, GREY, DARK, TI, LINE, PAN = mat("gold", (.8, .5, .13), .32, .9), mat("alu", (.62, .63, .65), .35, .9), mat("dark", (.03, .03, .035), .5), mat("ti", (.5, .49, .47), .3, 1), mat("line", (.9, .62, .12), .6), mat("panel", (.02, .035, .11), .2, .3)
S = math.radians(20)
TAGS = dict(slope=[(1010, 90, "plough, wings in the ground", (1390, 235)), (560, 560, "line leaves low", (560, 548)), (330, 395, "light thrower", (385, 490))],
            cut=[(60, 300, "to the rover", (200, 392)), (60, 480, "loose top soil, about 15 cm"), (60, 760, "firmer soil below"), (1010, 760, "pulling drives the wings down", (960, 660))])
def z0(x, y): return x * math.tan(S) + .035 * noise.noise(Vector((x * .9, y * .9, 3))) + .012 * noise.noise(Vector((x * 5, y * 5, 7)))
def cyl(a, b, r, m, v=32):
    a, b = Vector(a), Vector(b); bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=(b - a).length, location=(a + b) / 2, vertices=v); o = bpy.context.object; o.rotation_mode = "QUATERNION"; o.rotation_quaternion = (b - a).to_track_quat("Z", "Y"); o.data.materials.append(m); bpy.ops.object.shade_smooth_by_angle(); return o
def box(parent, loc, size, m, rot=(0, 0, 0), bev=.008):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot); o = bpy.context.object; o.scale = size; bpy.ops.object.transform_apply(location=False, rotation=False); q = o.modifiers.new("b", "BEVEL"); q.width = bev; q.segments = 3; o.data.materials.append(m); o.parent = parent; return o
def mesh(n, v, f, m, solid=0):
    d = bpy.data.meshes.new(n); d.from_pydata(v, [], f); o = bpy.data.objects.new(n, d); sc.collection.objects.link(o); d.materials.append(m)
    if solid: q = o.modifiers.new("s", "SOLIDIFY"); q.thickness = solid; q.offset = 0
    return o
def plough(k):
    """pulled toward -x (the rover): the shank runs to the rover, the wings point toward the rover and down, so pulling drives them in"""
    e = bpy.data.objects.new("plough", None); sc.collection.objects.link(e)
    v = [(-.15, 0, -.15), (.03, .075, -.02), (.06, 0, -.045), (.03, -.075, -.02), (.0, 0, -.05)]
    w = mesh("wings", [(x * k, y * k, z * k) for x, y, z in v], [(0, 4, 1), (1, 4, 2), (0, 3, 4), (4, 3, 2)], TI, .006 * k); w.parent = e
    for a, b, r in (((.03, 0, -.045), (.02, 0, .03), .008), ((.02, 0, .03), (-.3, 0, .03), .0075)): cyl([c * k for c in a], [c * k for c in b], r * k, TI).parent = e
    bpy.ops.mesh.primitive_uv_sphere_add(radius=.014 * k, location=(-.135 * k, 0, -.138 * k)); bpy.context.object.data.materials.append(TI); bpy.context.object.parent = e; bpy.ops.object.shade_smooth(); return e
def rover(x, y, sink):
    e = bpy.data.objects.new("rover", None); sc.collection.objects.link(e)
    box(e, (0, 0, .27), (.62, .34, .15), GOLD); box(e, (-.05, 0, .365), (.5, .44, .015), PAN)
    for s in (-1, 1):
        cyl((-.27, s * .2, .2), (.27, s * .2, .2), .012, GREY).parent = e
        for u in (-.27, 0, .27):
            for p in (cyl((u, s * .21, .1), (u, s * .31, .1), .1, GREY, 48), cyl((u, s * .205, .1), (u, s * .315, .1), .045, DARK), cyl((u, s * .2, .1), (u, s * .2, .2), .01, GREY)): p.parent = e
            for i in range(16):
                a = i * math.pi / 8; box(e, (u + .103 * math.cos(a), s * .26, .1 + .103 * math.sin(a)), (.014, .1, .006), GREY, (0, -a, 0), .001)
    cyl((.12, .1, .36), (.12, .1, .62), .011, GREY).parent = e; box(e, (.13, .1, .64), (.06, .16, .05), DARK)
    for yy in (.06, .14): cyl((.155, yy, .64), (.17, yy, .64), .016, PAN).parent = e
    for s in (-1, 1): cyl((.02, -.06 + s * .035, .4), (.4, -.06 + s * .035, .5), .006, GREY).parent = e       # thrower rails
    box(e, (.38, -.06, .495), (.03, .1, .05), GREY, (0, -.26, 0)); box(e, (.3, 0, .17), (.1, .12, .07), DARK)          # muzzle, low winch
    e.rotation_euler = (0, -S, 0); e.location = (x, y, z0(x, y) - sink); return e
sc.world = bpy.data.worlds.new("w"); sc.world.use_nodes = True; bg = sc.world.node_tree.nodes["Background"]; bg.inputs[0].default_value = (1, 1, 1, 1); bg.inputs[1].default_value = .03 if which == "slope" else .35
if which == "slope":        # the sky the camera sees is black, a little light still fills the shadows
    t = sc.world.node_tree; lp = t.nodes.new("ShaderNodeLightPath"); mx = t.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.inputs[6].default_value = (1, 1, 1, 1); mx.inputs[7].default_value = (0, 0, 0, 1)
    t.links.new(lp.outputs["Is Camera Ray"], mx.inputs[0]); t.links.new(mx.outputs[2], bg.inputs[0])
L = bpy.data.lights.new("sun", "SUN"); L.energy = 5.5; L.angle = .009; lo = bpy.data.objects.new("sun", L); sc.collection.objects.link(lo); random.seed(4)
def look(loc, at, lens): c = bpy.data.cameras.new("c"); c.lens = lens; o = bpy.data.objects.new("c", c); o.location = loc; o.rotation_euler = (Vector(at) - Vector(loc)).to_track_quat("-Z", "Y").to_euler(); sc.collection.objects.link(o); sc.camera = o
if which == "slope":
    N = 420; X0, X1, Y0, Y1 = -5, 9, -4, 10; hx = lambda i: X0 + (X1 - X0) * i / N; hy = lambda j: Y0 + (Y1 - Y0) * j / N
    dents = [(random.uniform(-4, 8), random.uniform(-3, 9), random.uniform(.12, .5)) for _ in range(26)]; dents = [d for d in dents if d[1] > 1.3]
    RX = -.1
    def zz(x, y):
        z = z0(x, y)
        for a, b, r in dents:
            q = math.hypot(x - a, y - b) / r
            if q < 1.6: z += r * .22 * ((q * q - 1) if q < 1 else .9 * (q - 1) * (1.6 - q))
        for s in (-1, 1):
            t = abs(y - s * .26)
            if t < .1 and x < RX + .3: z -= .045 * (1 - (t / .1) ** 4) * (.75 + .25 * math.sin(x * 60))
        t = math.hypot((x - 2.95) * 1.0, y * 1.6)                                    # mound pushed up behind the plough
        z += .05 * math.exp(-(t / .16) ** 2)
        if abs(y) < .05 and 2.95 < x < 3.8: z -= .03 * (1 - (abs(y) / .05) ** 2)
        return z
    v = [(hx(i), hy(j), zz(hx(i), hy(j))) for i in range(N + 1) for j in range(N + 1)]; f = [(i * (N + 1) + j, (i + 1) * (N + 1) + j, (i + 1) * (N + 1) + j + 1, i * (N + 1) + j + 1) for i in range(N) for j in range(N)]
    g = mesh("ground", v, f, SOIL); [setattr(p, "use_smooth", True) for p in g.data.polygons]
    for _ in range(170):
        x, y, r = random.uniform(-4, 8), random.uniform(-3, 9), random.choice((.015, .02, .03, .05, .1))
        if -1.6 < x < 4.4 and y < .7: continue
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=r, location=(x, y, zz(x, y) + r * .2)); o = bpy.context.object
        for p in o.data.vertices: p.co *= 1 + .5 * noise.noise(p.co / r * 1.3 + Vector((x, y, 0)))
        o.data.materials.append(SOIL)
    rover(RX, 0, .035); p = plough(1.15); p.rotation_euler = (0, -S, 0); p.location = (3.0, 0, z0(3.0, 0) + .035)
    a = (RX + .36 * math.cos(S) - .15 * math.sin(S), 0, z0(RX, 0) + .36 * math.sin(S) + .13); cyl(a, (3.0 - .345 * math.cos(S) - .035 * math.sin(S), 0, z0(3, 0) + .035 - .345 * math.sin(S) + .033), .005, LINE)
    lo.rotation_euler = (math.radians(62), 0, math.radians(38)); look((.75, -3.5, 1.7), (1.22, 0, .6), 30)
else:
    # cut through the soil: plane y = 0 is the cut face, soil lies behind it
    N = 160; surf = lambda x: .03 * math.exp(-((x + .02) / .1) ** 2) + .003 * noise.noise(Vector((x * 14, 0, 0)))
    v = [(-1 + 2 * i / N, 0 + 1.4 * j / 60, surf(-1 + 2 * i / N) + .006 * noise.noise(Vector((i * .2, j * .2, 1)))) for i in range(N + 1) for j in range(61)]; f = [(i * 61 + j, (i + 1) * 61 + j, (i + 1) * 61 + j + 1, i * 61 + j + 1) for i in range(N) for j in range(60)]
    g = mesh("top", v, f, SOIL); [setattr(p, "use_smooth", True) for p in g.data.polygons]
    top = [v[i * 61] for i in range(N + 1)]
    def band(za, zb, m): vv = [(x, 0, min(z, z if za is None else za)) for x, _, z in top] + [(x, 0, zb) for x, _, z in top]; mesh("cut", vv, [(i, i + 1, i + N + 2, i + N + 1) for i in range(N)], m)
    band(None, -.15, mat("c1", (.27, .255, .235), .95, 0, .5)); band(-.15, -.6, DEEP)
    p = plough(1.0); p.location = (.12, -.03, -.06); cyl((-.18, -.03, -.03), (-1.2, -.03, .07), .0035, LINE)
    lo.rotation_euler = (math.radians(48), math.radians(-14), math.radians(8)); L.energy = 3.2; look((-.12, -1.25, .22), (-.07, 0, -.045), 45)
r = sc.render; r.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = 40; sc.cycles.adaptive_threshold = .03; sc.cycles.use_denoising = True; sc.cycles.use_adaptive_sampling = True; r.threads_mode = "FIXED"; r.threads = 2; r.resolution_x, r.resolution_y = 1600, 900; sc.view_settings.view_transform = "AgX"; sc.view_settings.exposure = .3; r.image_settings.file_format = "PNG"; r.filepath = OUT; bpy.ops.render.render(write_still=True)

from PIL import Image, ImageDraw, ImageFont
im = Image.open(OUT).convert("RGB"); d = ImageDraw.Draw(im); import matplotlib   # labels; F = os.path.join(matplotlib.get_data_path(), "fonts", "ttf", "DejaVuSans.ttf"); f = ImageFont.truetype(F, 24)
def tag(x, y, t, to=None):
    b = d.textbbox((x, y), t, font=f); d.rectangle((b[0] - 9, b[1] - 7, b[2] + 9, b[3] + 7), fill=(20, 20, 20)); d.text((x, y), t, font=f, fill=(255, 255, 255))
    if to: d.line(((b[0] + b[2]) / 2, b[1] - 7 if to[1] < b[1] else b[3] + 7, *to), fill=(255, 255, 255), width=2)
tag(24, 20, "Idea, computer picture. Nothing like this was built or tested.")
for t in TAGS[which]: tag(*t)
im.save(OUT.replace(".png", ".jpg"), quality=88); os.remove(OUT)
