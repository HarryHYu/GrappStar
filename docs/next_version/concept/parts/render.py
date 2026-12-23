"""The pictures, with Blender as a Python module (Cycles, on the processor).
python render.py cache_folder out_folder name [name ...] [--quick]      names: see SHOTS at the end"""
import sys, os, json, math, bpy, mathutils, numpy as np
from bpy_extras.object_utils import world_to_camera_view
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, here)
from params import *; from poses import *
from PIL import Image, ImageDraw, ImageFont
V = mathutils.Vector
COL = dict(steel=((.62, .63, .65), .28, 1), metal=((.42, .43, .45), .4, 1), red=((.62, .035, .05), .38, 0), orange=((.95, .27, .02), .42, 0), blue=((.02, .16, .62), .4, 0), blue2=((.1, .42, .9), .4, 0),
           grey=((.30, .33, .38), .5, 0), green=((.42, .60, .38), .5, 0), yellow=((1, .62, .03), .5, 0), carbon=((.018, .018, .02), .3, 0), dark=((.12, .12, .13), .4, .6), black=((.02, .02, .02), .45, 0),
           line=((1, .45, .0), .6, 0), rubber=((.025, .025, .028), .8, 0), body=((.62, .65, .69), .45, 0), body2=((.33, .36, .41), .5, 0))
class Scene:
    def __init__(s, cache):
        s.C = cache; s.I = json.load(open(os.path.join(cache, "info.json")))
        bpy.ops.wm.read_factory_settings(use_empty=True); s.sc = bpy.context.scene; s.sc.unit_settings.scale_length = .001; s.mats = {}; s.labels = []
    def mat(s, n):
        if n not in s.mats:
            m = bpy.data.materials.new(n); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]; c, r, me = COL[n]
            b.inputs["Base Color"].default_value = (*c, 1); b.inputs["Roughness"].default_value = r; b.inputs["Metallic"].default_value = me; s.mats[n] = m
        return s.mats[n]
    def earth(s, n, c1, c2, scale, bump):
        m = bpy.data.materials.new(n); m.use_nodes = True; t = m.node_tree; b = t.nodes["Principled BSDF"]; b.inputs["Roughness"].default_value = .95
        g = t.nodes.new("ShaderNodeNewGeometry"); no = t.nodes.new("ShaderNodeTexNoise"); no.inputs["Scale"].default_value = scale; no.inputs["Detail"].default_value = 8
        r = t.nodes.new("ShaderNodeValToRGB"); r.color_ramp.elements[0].position = .35; r.color_ramp.elements[1].position = .68; r.color_ramp.elements[0].color = (*c1, 1); r.color_ramp.elements[1].color = (*c2, 1)
        bu = t.nodes.new("ShaderNodeBump"); bu.inputs["Strength"].default_value = bump; bu.inputs["Distance"].default_value = 4
        t.links.new(g.outputs["Position"], no.inputs["Vector"]); t.links.new(no.outputs["Fac"], r.inputs["Fac"]); t.links.new(r.outputs["Color"], b.inputs["Base Color"]); t.links.new(no.outputs["Fac"], bu.inputs["Height"]); t.links.new(bu.outputs["Normal"], b.inputs["Normal"])
        return m
    def stl(s, k, M, colour=None):
        bpy.ops.wm.stl_import(filepath=os.path.join(s.C, k + ".stl")); o = bpy.context.object; o.name = k.split("__")[1]
        with bpy.context.temp_override(object=o, active_object=o, selected_objects=[o], selected_editable_objects=[o]): bpy.ops.object.shade_auto_smooth(angle=math.radians(28)) if False else None
        me = o.data; import bmesh; bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-3)
        for f in bm.faces: f.smooth = True
        for e in bm.edges:
            if len(e.link_faces) != 2 or e.calc_face_angle(3) > math.radians(28): e.smooth = False
        bm.to_mesh(me); bm.free()
        o.matrix_world = mathutils.Matrix(M.tolist()); o.data.materials.clear(); o.data.materials.append(s.mat(colour or s.I[k]["colour"])); return o
    def group(s, gs, move=None, skip=(), **kw):
        for k, v in s.I.items():
            if v["group"] in gs and v["name"] not in skip:
                M = pose(v["name"], v["group"], **kw)
                if move and v["name"] in move: M = T(*move[v["name"]]) @ M
                s.stl(k, M)
    def tube(s, pts, r=1.1, colour="line"):
        c = bpy.data.curves.new("line", "CURVE"); c.dimensions = "3D"; c.bevel_depth = r; c.bevel_resolution = 4; sp = c.splines.new("POLY"); sp.points.add(len(pts) - 1)
        for p, q in zip(sp.points, pts): p.co = (*q, 1)
        o = bpy.data.objects.new("line", c); s.sc.collection.objects.link(o); c.materials.append(s.mat(colour)); return o
    def box(s, x0, x1, y0, y1, z0, z1, m, bevel=0, M=None, name="box"):
        bpy.ops.mesh.primitive_cube_add(size=1); o = bpy.context.object; o.name = name; L = T((x0+x1)/2, (y0+y1)/2, (z0+z1)/2) @ np.diag([x1-x0, y1-y0, z1-z0, 1.]); o.data.transform(mathutils.Matrix(L.tolist()))
        if M is not None: o.matrix_world = mathutils.Matrix(M.tolist())
        if bevel: b = o.modifiers.new("b", "BEVEL"); b.width = bevel; b.segments = 4
        o.data.materials.append(s.mat(m) if isinstance(m, str) else m); return o
    def cyl(s, r, h, at, m, bevel=0):
        bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=h, vertices=64, location=at, rotation=(math.pi/2, 0, 0)); o = bpy.context.object; o.name = "wheel"
        if bevel: b = o.modifiers.new("b", "BEVEL"); b.width = bevel; b.segments = 3; b.limit_method = "ANGLE"
        o.data.materials.append(s.mat(m)); return o
    def robot(s, d=0.):
        s.box(ROB_X0 + d, ROB_X0 + ROB_LEN + d, -ROB_W/2, ROB_W/2, ROB_Z0, ROB_Z1 - 8, "body", 8, name="robot_body"); s.box(ROB_X0 + 6 + d, ROB_X0 + ROB_LEN - 6 + d, -ROB_W/2 + 6, ROB_W/2 - 6, ROB_Z1 - 8, ROB_Z1, "body2", 2, name="robot_deck")
        s.box(200 + d, 290 + d, -40, 40, ROB_Z1, ROB_Z1 + 28, "black", 3, name="electronics_box")
        for ax in (AXLE, AXLE + WB):
            for q in (1, -1): s.cyl(R_WHEEL, W_WHEEL, (ax + d, q*WHEEL_Y, R_WHEEL), "rubber", 7); s.cyl(R_WHEEL*.55, W_WHEEL + 3, (ax + d, q*WHEEL_Y, R_WHEEL), "body", 2); s.cyl(12, W_WHEEL + 9, (ax + d, q*WHEEL_Y, R_WHEEL), "dark", 2)
    def ribbons(s, seat, M):
        for q in (1, -1): s.box(51.7, 52.1, q*20 - 4.5, q*20 + 4.5, seat + 60, 625, "steel", 0, M, "flat_spring")
    def rope(s, seat, screw_M, M, far=None):
        """drum, foot roller, top pulley, down through the hollow drive, screw"""
        Q = [(DR_X - 12*math.cos(a), DR_Z + 12*math.sin(a)) for a in np.linspace(.9, -.09, 8)]
        Q += [(F_X + R_F*math.cos(a), F_Z + R_F*math.sin(a)) for a in np.linspace(-.09, -math.pi, 14)] + [(P_X + R_P*math.cos(a), seat + P_Z + R_P*math.sin(a)) for a in np.linspace(0, math.pi, 20)]
        w = lambda p, M: tuple((M @ np.array([p[0], p[1] if len(p) > 2 else 0, p[-1], 1]))[:3])
        P = [w(q, M) for q in Q]
        eye = w((0, 0, EYE_Z + 3), screw_M)
        if far:
            P += [w((0, 0, seat + 10), M)] + [w((-(R_MOUTH + 2) + 2.5 + 1.1 - 0*0 if False else -31 - 2.2*math.sin(a) - 0, 0, seat + FUN_Z + 2.6 - 4*math.sin(a)*0 - 4*(1 - math.cos(a))), M) for a in np.linspace(0, 1.3, 5)]
        s.tube(P + [eye]); d = V(P[-1]) - V(eye); d.normalize(); s.tube([tuple(V(eye) + d*8), tuple(V(eye) + d*26)], 3, "steel")
    def ground(s, notch, x0=-1500, x1=2500, y0=-700, y1=1800, depth=360):
        top = s.earth("top", (.10, .085, .045), (.17, .20, .075), .035, .5); side = s.earth("side", (.13, .070, .035), (.25, .145, .075), .02, .6)
        a, b, yy = notch; bl = [(x0, a, y0, y1), (b, x1, y0, y1), (a, b, yy, y1)]
        for q in bl:
            o = s.box(*q, -depth, 0, side, 0, name="ground"); o.data.materials.append(top)
            for f in o.data.polygons:
                if f.normal.z > .9: f.material_index = 1
    def light(s, tgt, size=1.0, bg=(.80, .85, .90), strength=.75):
        w = bpy.data.worlds.new("w"); s.sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (*bg, 1); w.node_tree.nodes["Background"].inputs[1].default_value = strength
        for loc, e, sz in (((-700, -1100, 1300), 9.0, 700), ((900, -900, 700), 3.0, 900), ((-300, 1100, 900), 4.0, 700)):
            l = bpy.data.lights.new("a", "AREA"); l.energy = e*1e6*size**2; l.size = sz*size; o = bpy.data.objects.new("a", l); s.sc.collection.objects.link(o); o.location = V(tgt) + V(loc)*size; o.rotation_euler = (V(tgt) - o.location).to_track_quat("-Z", "Y").to_euler()
    def cam(s, frm, tgt, lens=50, ortho=None):
        c = bpy.data.cameras.new("c"); o = bpy.data.objects.new("c", c); s.sc.collection.objects.link(o); s.sc.camera = o; c.lens = lens; c.clip_end = 20000; c.clip_start = 5; o.location = frm; o.rotation_euler = (V(tgt) - V(frm)).to_track_quat("-Z", "Y").to_euler()
        if ortho: c.type = "ORTHO"; c.ortho_scale = ortho
    def label(s, txt, p, at): s.labels.append((txt, p, at))
    def shoot(s, out, W=1600, H=1200, title="", quick=False, samples=96):
        sc = s.sc; sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = 16 if quick else samples; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 5; sc.render.threads_mode = "AUTO"
        k = .5 if quick else 1; sc.render.resolution_x, sc.render.resolution_y = int(W*k), int(H*k); sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"; sc.view_settings.exposure = .3; sc.render.filepath = out + ".png"
        bpy.context.view_layer.update(); bpy.ops.render.render(write_still=True)
        im = Image.open(out + ".png").convert("RGB"); os.remove(out + ".png"); d = ImageDraw.Draw(im); F = lambda z, b="": ImageFont.truetype(f"/usr/share/fonts/truetype/dejavu/DejaVuSans{b}.ttf", int(z*k))
        for txt, p, (ax, ay) in s.labels:
            q = world_to_camera_view(sc, sc.camera, V(p)); px, py = q.x*W*k, (1 - q.y)*H*k; f = F(25); x, y = ax*W*k, ay*H*k; bb = d.multiline_textbbox((x, y), txt, font=f, anchor="mm", align="center", spacing=4); m = 8*k
            d.line([(x, y), (px, py)], fill=(20, 20, 20), width=max(1, int(2*k))); d.ellipse([px - 5*k, py - 5*k, px + 5*k, py + 5*k], fill=(20, 20, 20)); d.rounded_rectangle([bb[0] - m, bb[1] - m, bb[2] + m, bb[3] + m], 6*k, fill="white", outline=(20, 20, 20), width=max(1, int(2*k))); d.multiline_text((x, y), txt, font=f, fill=(10, 10, 10), anchor="mm", align="center", spacing=4)
        if title: d.text((24*k, 20*k), title, font=F(34, "-Bold"), fill=(15, 15, 15), stroke_width=int(4*k), stroke_fill=(235, 238, 242))
        d.text(((W - 20)*k, (H - 16)*k), "Computer picture of a concept. Nothing is built.", font=F(20), fill=(20, 20, 20), anchor="rs", stroke_width=int(3*k), stroke_fill=(235, 238, 242))
        im.save(out + ".jpg", quality=88)
def mp(p, seat=0, drive=0., slide=0.):
    """point in the mast frame, to world"""
    return tuple((T(drive, slide) @ MAST @ np.array([p[0], p[1], p[2] + seat, 1]))[:3])
def full(s, seat, drive=0., screw="cup", turn=0., slide=0., far=False, pawl=0.):
    s.group(("carriage", "slide", "winch", "fixed", "screw"), seat=seat, drive=drive, screw=screw, turn=turn, slide=slide, pawl=pawl); s.robot(drive); M = T(drive, slide) @ MAST; s.ribbons(seat, M)
    s.rope(seat, pose("rod", "screw", seat=seat, drive=drive, screw=screw, turn=turn, slide=slide), M, far)
# ---------------------------------------------------------------- pictures
def whole(s, q, o):
    full(s, SEAT_HIGH); s.ground((-400, -399, 1700), y0=-1500); s.light((50, 0, 250), 1.2); s.cam((-1050, -1050, 640), (95, 0, 255), 50)
    L = s.label; L("screw motor", mp((0, 45, 90), SEAT_HIGH), (.17, .12)); L("carriage slides\non two rails", mp((50, -47, 50), SEAT_HIGH), (.66, .16)); L("orange neck,\nthe line leaves by its slot", mp((0, -13, -60), SEAT_HIGH), (.15, .33)); L("screw, 30 cm", mp((-14, 0, -250), SEAT_HIGH), (.13, .56)); L("fork finds the screw again", mp((-58, 50, 80)), (.17, .86)); L("winch", mp((95, -80, 262)), (.70, .30)); L("side slide\n+-3.5 cm", mp((84, -60, 104)), (.47, .93)); L("plain robot, 17 kg", (300, -120, 150), (.83, .47))
    s.shoot(o, title="The whole set, ready to drive", quick=q)
SHOTS = dict(whole=whole)
if __name__ == "__main__":
    a = [x for x in sys.argv[1:] if not x.startswith("--")]
    for n in a[2:]: SHOTS[n](Scene(a[0]), "--quick" in sys.argv, os.path.join(a[1], n))
