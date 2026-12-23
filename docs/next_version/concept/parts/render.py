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
        from linepath import mast_points, over_ring
        w = lambda p, M: tuple((M @ np.array([p[0], 0, p[-1], 1]))[:3])
        P = [w(q, M) for q in mast_points(seat, True)]
        eye = w((0, 0, EYE_Z + 3), screw_M)
        if far: P += [w(q, M) for q in over_ring(seat)]
        s.tube(P + [eye]); d = V(P[-1]) - V(eye); d.normalize(); s.tube([tuple(V(eye) + d*8), tuple(V(eye) + d*26)], 3, "steel")
    def ground(s, notch, x0=-1500, x1=2500, y0=-700, y1=1800, depth=360):
        top = s.earth("top", (.10, .085, .045), (.17, .20, .075), .035, .5); side = s.earth("side", (.13, .070, .035), (.25, .145, .075), .02, .6)
        a, b, yy = notch; bl = [(x0, a, y0, y1), (b, x1, y0, y1), (a, b, yy, y1)]
        s.box(a - 5, b + 5, y0, yy + 5, -depth - 5, -depth + 12, side, 0, name="ground")
        for q in bl:
            o = s.box(*q, -depth, 0, side, 0, name="ground"); o.data.materials.append(top)
            for f in o.data.polygons:
                if f.normal.z > .9: f.material_index = 1
    def light(s, tgt, size=1.0, bg=(.86, .90, .94), strength=.9):
        w = bpy.data.worlds.new("w"); s.sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (*bg, 1); w.node_tree.nodes["Background"].inputs[1].default_value = strength
        for loc, e, sz in (((-700, -1100, 1300), 9.0, 700), ((900, -900, 700), 3.0, 900), ((-300, 1100, 900), 4.0, 700)):
            l = bpy.data.lights.new("a", "AREA"); l.energy = e*1e6*size**2; l.size = sz*size; o = bpy.data.objects.new("a", l); s.sc.collection.objects.link(o); o.location = V(tgt) + V(loc)*size; o.rotation_euler = (V(tgt) - o.location).to_track_quat("-Z", "Y").to_euler()
    def cam(s, frm, tgt, lens=50, ortho=None):
        c = bpy.data.cameras.new("c"); o = bpy.data.objects.new("c", c); s.sc.collection.objects.link(o); s.sc.camera = o; c.lens = lens; c.clip_end = 20000; c.clip_start = 5; o.location = frm; o.rotation_euler = (V(tgt) - V(frm)).to_track_quat("-Z", "Y").to_euler()
        if ortho: c.type = "ORTHO"; c.ortho_scale = ortho
    def label(s, txt, p, at): s.labels.append((txt, p, at))
    def shoot(s, out, W=1600, H=1200, title="", quick=False, samples=28):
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
    full(s, SEAT_HIGH); s.ground((-2900, -2899, 0), x0=-3000, x1=9000, y0=-3000, y1=9000); s.light((50, 0, 250), 1.2); s.cam((-1050, -1050, 640), (95, 0, 255), 50)
    L = s.label; L("screw motor", mp((0, 45, 90), SEAT_HIGH), (.17, .12)); L("carriage slides\non two rails", mp((50, -47, 50), SEAT_HIGH), (.66, .16)); L("orange neck,\nthe line leaves by its slot", mp((0, -13, -60), SEAT_HIGH), (.15, .33)); L("screw, 30 cm", mp((-14, 0, -250), SEAT_HIGH), (.13, .56)); L("fork finds the screw again", mp((-58, 50, 80)), (.17, .86)); L("winch", mp((95, -80, 262)), (.70, .30)); L("side slide,\n4 cm each way", mp((84, -60, 104)), (.47, .93)); L("plain robot, 17 kg", (300, -120, 150), (.83, .47))
    s.shoot(o, title="The whole set, ready to drive", quick=q)
NOTCH = (-150, 96, 0)
def setting(s, q, o):
    st = 316; full(s, st, turn=0); s.ground(NOTCH, y0=-900); s.light((0, 0, 200), 1.1); s.cam((-560, -1250, 420), (75, 0, 90), 50)
    L = s.label; L("1  winch pulls the line:\nthe carriage goes down", mp((95, -60, 262)), (.74, .13)); L("2  motor turns the screw\nthrough one pair of gears", mp((0, 45, 80), st), (.17, .17)); L("line goes over the top pulley and\ndown through the hollow drive", mp((P_X, -4, P_Z + R_P), st), (.62, .05)); L("fork guides the thread", mp((-60, -58, 76)), (.13, .48)); L("the robot's weight\ngives the push: up to 76 N", (300, -120, 150), (.84, .40)); L("leans 15 degrees,\n30 cm deep at the end", mp((-13, 0, -110)), (.17, .80))
    s.shoot(o, title="Setting the screw", quick=q)
def pull(s, q, o):
    d = 620; full(s, SEAT_LOW, drive=d, screw="ground", far=True); s.ground((-190, 130, 0), y0=-900); s.light((350, 0, 200), 1.3); s.cam((200, -1900, 470), (440, 0, 75), 45)
    L = s.label; L("the line leaves\n7 cm above the ground", mp((-35, 0, 80), drive=d), (.40, .22)); L("the pull itself holds\nthe carriage down", mp((0, -37, 40), SEAT_LOW, d), (.52, .10)); L("line pulls at 2 cm height,\nnot at the top of the neck", (6, -2, 24), (.13, .30)); L("ratchet holds,\nmotor rests", mp((95, -40, 262), drive=d), (.76, .13)); L("steel core, printed thread", mp((-13, 0, -150)), (.42, .88))
    s.shoot(o, title="The pull: test first, rescue later", quick=q)
def section(s, q, o):
    M = MAST @ T(0, 0, SEAT_DOCK)
    for k, v in s.I.items():
        f = os.path.join(s.C, "cut_" + k + ".stl")
        if os.path.exists(f): s.stl("cut_" + k, M if v["group"] != "slide" else MAST) if False else None
    def add(k, v, MM): ob = s.stl("cut_" + k, MM, v["colour"])
    for k, v in s.I.items():
        if os.path.exists(os.path.join(s.C, "cut_" + k + ".stl")): add(k, v, MAST if v["group"] == "slide" else M)
    s.rope(SEAT_DOCK, MAST, MAST); s.box(-900, 900, 0, 900, -200, 0, s.earth("top", (.10, .085, .045), (.17, .20, .075), .035, .5)); s.box(-900, 900, -.5, 0, -200, 0, s.earth("side", (.13, .070, .035), (.25, .145, .075), .02, .6)); s.box(-1500, 1500, 420, 430, -300, 900, "body")
    s.light((0, 0, 130), .5, strength=1.1); s.cam((-60, -900, 200), (12, 0, 128), 85)
    p = lambda x, z: mp((x, 0, z), SEAT_DOCK); L = s.label
    L("top pulley", p(P_X + 14, P_Z + 10), (.80, .12)); L("screw motor", mp((0, CD, 85), SEAT_DOCK), (.14, .22)); L("blue cup turns,\nhollow for the line", p(-9.5, 20), (.13, .40)); L("ball head of the screw,\ntwo steel pins", p(-11, -9), (.13, .53)); L("orange funnel does not turn", p(-34, -36), (.15, .66)); L("steel ring, the line\nruns over it in a pull", p(R_MOUTH + 2, FUN_Z), (.83, .57)); L("line in the open slot", mp((3, 0, 62)), (.83, .73)); L("eye at the ground line", (0, 0, EYE_Z), (.83, .87)); L("fork", mp((-50, 30, 76)), (.12, .80))
    s.shoot(o, title="Cut open: the line runs through the drive", quick=q)
def exploded(s, q, o):
    seat = 330; c = -110; up = dict(steel_ring=-190, funnel=-140, cup=-70, bearing_1=-8, gear_big=22, gear_small=22, housing=75, bearing_2=140, pulley_top=175, pulley_top_axle=175, screwmotor_gearbox=190, screwmotor_can=190, screwmotor_encoder=190)
    mv = {k: (c - (60 if "motor" in k else 0), 0, seat + z) for k, z in up.items()}
    mv.update(rod=(-430, 0, 330), pins=(-335, 0, 490), neck=(-335, 0, 465), thread_top=(-335, 0, 420), thread_low=(-335, 0, 375))
    mv.update(foot=(90, 0, -60), pulley_foot=(90, -70, -75), pulley_foot_axle=(90, -110, -75), fingers=(50, 0, -60), switch=(90, 0, -95), plate=(165, 0, 0), yoke=(90, 0, 30), spring_spools=(90, 0, 75), spool_axle=(90, -70, 75), rail_L=(90, 0, 0), rail_R=(90, 0, 0))
    mv.update({k: (330, 0, 0) for k in ("slide_rod_low", "slide_rod_high", "end_block_L")}, end_block_R=(330, -45, 0), drum=(320, 0, 150), line_on_drum=(320, 0, 150), pawl=(320, -20, 215), pawl_servo=(320, 0, 250), drum_bearing=(320, 60, 150), drum_axle=(320, 60, 150), winchmotor_gearbox=(320, -70, 150), winchmotor_can=(320, -70, 150), winchmotor_encoder=(320, -70, 150))
    for k, v in s.I.items(): s.stl(k, T(*mv[v["name"]]))
    s.light((0, 0, 330), .9, bg=(.80, .86, .93), strength=.45); s.cam((-900, -2300, 1000), (15, 0, 335), 76); L = s.label; m = lambda n, x, y, z: tuple(np.array(mv[n]) + (x, y, z))
    L("steel core\nwith eye", m("rod", 0, -5, -120), (.055, .60)); L("neck with slot", m("neck", 0, -12, 60), (.09, .12)); L("two steel pins", m("pins", 0, -20, 126), (.25, .05)); L("thread,\ntwo printed pieces", m("thread_low", 5, -14, -250), (.215, .89))
    L("screw motor", m("screwmotor_can", -5, 28, 75), (.36, .12)); L("top pulley", m("pulley_top", 40, 0, 66), (.52, .16)); L("carriage", m("housing", 0, -30, 8), (.30, .37)); L("gears", m("gear_big", -20, -8, 21), (.29, .48)); L("cup, turns\nthe screw", m("cup", -20, -15, -10), (.29, .60)); L("funnel", m("funnel", -25, -25, -36), (.30, .73)); L("steel ring", m("steel_ring", -10, -35, -44), (.31, .83))
    L("springs lift\nthe carriage", m("spring_spools", 62, -20, 630), (.71, .07)); L("two carbon rails", m("rail_R", 50, -44, 430), (.67, .27)); L("fork, with\nfoot roller", m("foot", -50, -58, 76), (.44, .94)); L("back plate", m("plate", 66, -45, 130), (.68, .88)); L("side slide", m("slide_rod_low", 84, -40, 104), (.90, .86)); L("winch motor", m("winchmotor_can", 95, -90, 262), (.93, .49)); L("drum, 10 m line,\nratchet", m("drum", 95, 0, 272), (.91, .36)); L("pawl and\nsmall servo", m("pawl_servo", 78, 40, 290), (.90, .17))
    s.shoot(o, title="All parts", quick=q)
def panel(s, q, o, cam, title, W=800, H=700, sm=32): s.cam(*cam); s.shoot(o, W, H, title, q, sm)
CLOSE = ((-560, -520, 470), (-5, 0, 110), 62)
def back1(s, q, o): full(s, SEAT_HIGH, drive=95, screw="ground", slide=30); s.ground((-900, -899, 0), y0=-1500); s.light((0, 0, 150), .7); panel(s, q, o, CLOSE, "A  back up: the V finds the neck")
def back2(s, q, o): full(s, 235, drive=-2, screw="ground"); s.ground((-900, -899, 0), y0=-1500); s.light((0, 0, 150), .7); panel(s, q, o, CLOSE, "B  the line pulls the cup down")
def back3(s, q, o): full(s, SEAT_DOCK, screw="ground"); s.ground((-900, -899, 0), y0=-1500); s.light((0, 0, 150), .7); panel(s, q, o, CLOSE, "C  one slow turn: the pins drop in")
def back4(s, q, o): full(s, SEAT_DOCK + 120, turn=0); s.ground((-900, -899, 0), y0=-1500); s.light((0, 0, 150), .7); panel(s, q, o, CLOSE, "D  turn left: the screw climbs out")
SIDE = ((320, -2100, 440), (320, 0, 275), 52)
def st(n, title, notch=NOTCH, **k):
    def f(s, q, o): full(s, **k); s.ground(notch, y0=-900); s.light((300, 0, 200), 1.4); panel(s, q, o, SIDE, title, 800, 560, 32)
    return f
SHOTS = dict(exploded=exploded, whole=whole, setting=setting, pull=pull, section=section, back1=back1, back2=back2, back3=back3, back4=back4,
    step1=st(1, "1  ready", seat=SEAT_HIGH), step2=st(2, "2  turn in", seat=300), step3=st(3, "3  let go", seat=SEAT_HIGH, screw="ground"), step4=st(4, "4  test pull", seat=SEAT_LOW, drive=330, screw="ground", far=True), step5=st(5, "5  drive, line runs out", seat=SEAT_HIGH, drive=560, screw="ground", far=True), step6=st(6, "6  back, turn out", seat=270))
if __name__ == "__main__":
    a = [x for x in sys.argv[1:] if not x.startswith("--")]
    for n in a[2:]: SHOTS[n](Scene(a[0]), "--quick" in sys.argv, os.path.join(a[1], n))
