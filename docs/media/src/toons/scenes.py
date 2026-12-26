import math, numpy as np, bpy
import gs_env as E, toon as K
from toon import T, R, S, V, Matrix, Vector

def backdrop(col="#e9e2d6", z=0.0, back=3.0):
    """paper that runs up at the back"""
    m = K.mat("paper" + col, col, 0.95, vary=0, bevel=0, spec=0.1); a = np.radians(np.linspace(0, 90, 14)); r = 1.6; p = [(-9.0, 0.0)] + [(back + r * math.sin(t), r - r * math.cos(t)) for t in a] + [(back + r, 14.0)]; v = [(-x, y, q + z) for x, q in p for y in (-22, 22)]; k = K.Kit("paper"); k.add(v, [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(len(p) - 1)], m, smooth=True)

def soft(k=1.0, world=0.55):
    E.world((0.80, 0.86, 1.0), world); E.area("key", (3.2, -3.4, 4.6), (0, 0, 0.8), 2.2, 420 * k, (1, 0.93, 0.84)); E.area("fill", (3.6, 4.2, 2.4), (0, 0, 0.8), 3.0, 110 * k, (0.80, 0.88, 1)); E.area("rim", (-3.0, 2.6, 4.2), (0, 0, 0.9), 1.6, 260 * k, (1, 0.96, 0.9))

def three(o):
    """the same man three times"""
    backdrop(); soft()
    K.guy("pirate", dict(L=(-0.02, 0.36, 0.60), eL=(-0.3, 1, 0.1), R=(0.30, -0.40, 0.90), gaze=(1, 0.05, 0.02), brow=-10, mouth=0.25, lean=(0, -3, 0)), T(0, -1.25, 0) @ R("Z", 8)); K.anchor(T(0.34, -0.50, 0), root=T(0, -1.18, 0) @ R("Z", 25) @ R("Y", 0))
    K.guy("farmer", dict(L=(0.03, 0.36, 0.58), R=(0.20, -0.42, 1.36), eR=(0, -1, -0.3), gaze=(1, 0, 0.03), mouth=0.0, brow=6), T(0, 0.0, 0)); k = K.guy("astronaut", dict(L=(0.36, 0.30, 0.66), R=(0.36, -0.30, 0.66), gaze=(1, -0.12, 0.05), brow=8, browz=0.015, wide=0.3), T(0, 1.25, 0) @ R("Z", -8)); K.helmet(K.Kit("hel", T(0.44, 1.18, 0.80) @ R("Z", -30) @ R("Y", 12)), S(0.86))
    E.camera((7.2, 0, 1.45), (0, 0, 0.80), 66)

def props(o):
    """the things on their own"""
    backdrop("#dfe6ea"); soft()
    K.boat(T(-1.4, -1.95, 0.18) @ R("Z", 38)); K.cart(T(-1.3, 1.95, 0) @ R("Z", -35)); K.anchor(root=T(0.55, -0.15, 0.0) @ R("Z", 62)); K.helmet(K.Kit("hel", T(1.1, 1.05, 0.385) @ R("Z", -18)), Matrix()); K.alien(dict(gaze=(1, 0.15, 0.1), L=(0.10, 0.30, 0.52), wide=0.4, mouth=0.6), T(1.1, -1.35, 0) @ R("Z", 10) @ S(1.15))
    K.boat; c = [(0.75 + (0.17 - 0.004 * i) * math.cos(i * 0.7), 0.42 + (0.17 - 0.004 * i) * math.sin(i * 0.7), 0.02 + 0.0045 * i) for i in range(28)]; K.rope(c, 0.016)
    E.camera((8.6, 0, 2.3), (0, 0, 0.78), 60)

def sea(w=0.16, seed=3, calm=1.0):
    me = bpy.data.meshes.new("sea"); me.from_pydata([(-1, -1, 0), (1, -1, 0), (1, 1, 0), (-1, 1, 0)], [], [(0, 1, 2, 3)]); ob = bpy.data.objects.new("sea", me); bpy.context.scene.collection.objects.link(ob); m = ob.modifiers.new("o", "OCEAN"); m.geometry_mode = "GENERATE"; m.repeat_x = m.repeat_y = 5; m.resolution = 16; m.spatial_size = 26; m.wave_scale = w; m.choppiness = 1.15; m.wind_velocity = 5.0; m.wave_scale_min = 0.01; m.random_seed = seed; m.time = 2.0; m.use_normals = False
    mt = bpy.data.materials.new("water"); mt.use_nodes = True; nt = mt.node_tree; b = [n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"][0]; g = nt.nodes.new("ShaderNodeNewGeometry"); sp = nt.nodes.new("ShaderNodeSeparateXYZ"); mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = -0.16; mr.inputs["From Max"].default_value = 0.24; mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; L = nt.links.new; L(g.outputs["Position"], sp.inputs[0]); L(sp.outputs["Z"], mr.inputs["Value"]); L(mr.outputs[0], mx.inputs[0]); c = [i for i in mx.inputs if i.type == "RGBA"]; c[0].default_value = (0.004, 0.045, 0.075, 1); c[1].default_value = (0.03, 0.26, 0.30, 1); L([q for q in mx.outputs if q.type == "RGBA"][0], b.inputs["Base Color"])
    n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 9; n.inputs["Detail"].default_value = 5; bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.22; bp.inputs["Distance"].default_value = 0.05; tc = nt.nodes.new("ShaderNodeNewGeometry"); L(tc.outputs["Position"], n.inputs["Vector"]); L(n.outputs[0], bp.inputs["Height"]); L(bp.outputs[0], b.inputs["Normal"]); b.inputs["Roughness"].default_value = 0.06; b.inputs["IOR"].default_value = 1.33
    ob.data.materials.append(mt); ob.location = (-65, -65, 0) if False else (0, 0, 0); return ob

def pirate_sea(o):
    """he pulls his boat along on the anchor's rope"""
    ob = sea(float(o.get("w", 0.16))); bpy.context.view_layer.update(); d = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).data; print("sea", len(d.vertices), [tuple(round(q, 2) for q in c) for c in (ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).bound_box[0], ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).bound_box[6])])
    bx = np.array(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).bound_box); mid = (bx.min(0) + bx.max(0)) / 2; ob.location = (-mid[0], -mid[1], 0)
    B = T(0, 0, 0.09) @ R("Y", -5) @ R("X", 3); K.boat(B); r = B @ T(-0.50, 0, 0.105); hands = [(0.40, -0.06, 0.47), (0.56, -0.11, 0.52)]
    K.guy("pirate", dict(hip=(0, 0, 0.21), lean=(0, -17, -6), head=(0, 12, 0), gaze=(1, -0.1, 0.02), L=hands[1], R=hands[0], eL=(0, 1, -0.4), eR=(0, -1, -0.4), fL=(0.50, 0.17, 0), fR=(0.46, -0.17, 0), kL=(0.2, 0.3, 1), kR=(0.2, -0.3, 1), toe=(-18, -18), brow=-14, mouth=0.75, lid=0.12), r)
    p = [r @ Vector(q) for q in hands]; bow = B @ Vector((1.02, -0.05, 0.50)); K.rope([p[0] + Vector((-0.10, 0.02, -0.12)), p[0], p[1], bow, Vector((5.6, -0.9, -0.05))], 0.015, smooth_=0); K.rope([p[0], p[0] + Vector((-0.10, 0.02, -0.14)), r @ Vector((0.22, -0.20, 0.10)), r @ Vector((0.10, -0.30, 0.03)), r @ Vector((-0.05, -0.27, 0.03))], 0.015)
    blue_sky(-52, 40, 4.6, 0.95); E.camera((3.5, -4.35, 1.05), (0.30, -0.05, 0.80), 46, 5.6, (-0.3, 0, 0.8))

def blue_sky(az, el, sun=4.4, sky=1.0):
    E.sun_sky(az, el, sun, sky); nt = bpy.context.scene.world.node_tree
    for n in nt.nodes:
        if n.type == "TEX_SKY":
            for k, v in (("aerosol_density", 0.35), ("dust_density", 0.35), ("ozone_density", 2.2)):
                if hasattr(n, k): setattr(n, k, v)

def cart_field(o):
    """the anchor has caught in the paddock: the cart jerks forward, he nearly falls off"""
    import shots as S, outside2 as O2
    f = E.Field(5, near=(0.55, 0.55), step=0.002); f.build(); f.crumbs(30000, R=1.0, smax=0.010, stones=500, straws=500); S.meadow2(f, float(o.get("clear", 0.36)), 1.5); z = float(f.z(0.0, 0.0)); g = 0.36; B = T(0, 0, z - 0.006) @ S_(g); K.cart(B @ R("Y", -7) @ T(0, 0, 0.05)); r = B @ R("Y", -7) @ T(-0.16, 0, 0.525)
    p = dict(hip=(0, 0, 0.48), lean=(0, 34, 0), head=(0, -24, 0), gaze=(1, 0, -0.05), wide=0.9, lid=0.0, mouth=1.0, brow=22, browz=0.03, L=(0.76, 0.09, 0.72), R=(0.82, -0.07, 0.70), eL=(0, 1, 0.2), eR=(0, -1, 0.2), fL=(0.34, 0.17, 0.0), fR=(-0.42, -0.22, 0.36), kL=(1, 0.1, 0.4), kR=(1, -0.1, -0.6), toe=(-6, 62), hat=False); K.guy("farmer", p, r)
    k = K.Kit("hat", r @ T(-0.30, 0.03, 1.50) @ R("Y", -38) @ R("X", 14)); K.strawhat(k, Matrix()); a = Vector((1.05, -0.10, float(f.z(1.05, -0.10)))); K.anchor(root=T(*a) @ R("Z", 184) @ R("Y", 76) @ R("Z", 90) @ S_(g) @ T(0, 0, -0.05) if False else T(a.x, a.y, a.z + 0.035) @ R("Z", 5) @ R("Y", -74) @ R("Z", 90) @ S_(g)); ring = T(a.x, a.y, a.z + 0.035) @ R("Z", 5) @ R("Y", -74) @ R("Z", 90) @ S_(g) @ Vector((0, 0, 0.85)); h = [r @ Vector(q) for q in (p["L"], p["R"])]; K.rope([ring, h[1], h[0], h[0] + Vector((-0.05, 0.03, -0.05)), h[0] + Vector((-0.10, 0.05, -0.16))], 0.0052, smooth_=0)
    blue_sky(-70, 30, 4.6, 1.1); E.camera((1.42, -2.02, 0.62), (0.42, 0, 0.415), 41, 7.0, (0.0, -0.1, 0.50))

S_ = S

class Moon(E.Field):
    """grey ground with craters, metres"""
    def __init__(s, seed=5, craters=(), step=0.004, near=(1.3, 1.1), red=False, tracks=(), hills=1.0):
        E.Field.__init__(s, seed, near=near, step=step); s.red, s.tracks, s.hills = red, tracks, hills; g = np.random.default_rng(seed); c = list(craters)
        for _ in range(150): a, d = g.uniform(0, 6.283), 1.2 * (45 / 1.2) ** g.random(); R_ = d * g.uniform(0.04, 0.13); c.append((d * math.cos(a), d * math.sin(a), R_, R_ * g.uniform(0.16, 0.26)))
        s.cr = [q for q in c if math.hypot(q[0], q[1]) > q[2] * 1.4 + 0.62 or q in list(craters)]
    def z(s, x, y, micro=True):
        x, y = np.asarray(x, float), np.asarray(y, float); r = np.hypot(x, y); far = np.clip((r - 1.0) / 6.0, 0, 1); q = np.maximum(np.abs(x) / s.near[0], np.abs(y) / s.near[1]); f1, f2, f3 = np.clip(4.0 - q, 0, 1), np.clip(2.2 - q, 0, 1), np.clip(1.5 - q, 0, 1); h = f1 * 0.0042 * s._s(s.a, x, y, s.dx) + f2 * 0.0009 * s._s(s.b, x, y, s.dx) + far * 0.045 * np.sin(x * 0.9 + 1.3 * np.sin(y * 0.5)) * np.sin(y * 0.7 + 0.8)
        if micro: h = h + f3 * 0.0004 * s._s(s.c, x, y, s.dx)
        for a, b, R_, H in s.cr:
            if s.red and R_ < 0.5 and False: continue
            d = np.hypot(x - a, y - b) / R_; h = h - np.where(d < 1, H * (1 - d ** 2) ** 0.9, 0) + 0.30 * H * np.exp(-((d - 1.05) / 0.22) ** 2)
        for y0, w, D_, x1 in s.tracks: e = np.clip(1 - np.abs(y - y0) / w, 0, 1); m = np.clip((x1 - x) / 0.03, 0, 1); h = h - D_ * np.minimum(e * 3, 1) * m * (0.82 + 0.18 * np.sin(x * 2 * math.pi / 0.021)) + 0.35 * D_ * m * np.exp(-((np.abs(y - y0) - w * 1.25) / (w * 0.4)) ** 2)
        big = np.clip((r - 25) / 90, 0, 1) ** 1.6; an = np.arctan2(y, x); return h + s.hills * big * (9 + 5 * np.sin(an * 3 + 1.0) + 3 * np.sin(an * 7 + 0.4) + 1.2 * np.sin(an * 17))
    def build(s, far=170.0):
        X, Y = E.graded(0, s.dx, s.near[0], far, 1.06), E.graded(0, s.dx, s.near[1], far, 1.06); gx, gy = np.meshgrid(X, Y); Z = s.z(gx, gy); n, m = len(X), len(Y); i = np.arange(m - 1)[:, None] * n + np.arange(n - 1)[None]; f = np.stack([i, i + 1, i + n + 1, i + n], -1).reshape(-1, 4); me = E.mesh("moon", np.c_[gx.ravel(), gy.ravel(), Z.ravel()], f, dust(s.red), smooth=0); me.shade_smooth(); return E.obj("moon", me, "ENV")
    def rocks(s, n=900, R_=6.0, smin=0.003, smax=0.10, clear=0.55, seed=4):
        g = np.random.default_rng(seed); src = []; m = dust(s.red, True)
        for i in range(8): v, f = E.ico(4, 60 + i, 0.16, 0.7); q = E.obj("rk", E.mesh("rk", v, f, m, smooth=0), "ENV"); q.data.shade_smooth(); src.append(q)
        a, d = g.uniform(0, 6.283, n), R_ * np.sqrt(g.random(n)); x, y = d * np.cos(a), d * np.sin(a); q = -1.6; sz = (smin ** q + g.random(n) * (smax ** q - smin ** q)) ** (1 / q); k = (d > clear) | (sz < 0.007); x, y, sz = x[k], y[k], sz[k]; E.scatter("rocks", src, np.c_[x, y, s.z(x, y, False) + sz * 0.15], g.uniform(0, 6.283, (len(x), 3)) * [0.2, 0.2, 1], sz, g.integers(0, 8, len(x)))

def dust(red=False, rock=False):
    from gs_mats import N, srgb
    n = N(("mars" if red else "moon") + ("rock" if rock else "")); p = n.geo().outputs["Position"]; a = n.noise(p, 1.6, 5.0, 0.62); b = n.noise(p, 22.0, 4.0, 0.68); c = n.noise(p, 260.0, 4.0, 0.72); w = n.add(n.mul(a, 0.55), n.mul(b, 0.45)); cs = (("#5a382a", "#8d5a3e", "#b98663") if red else ("#4b4a49", "#6f6e6c", "#8f8d8a")) if not rock else (("#43291e", "#6d4632", "#94674b") if red else ("#4a4948", "#7a7977", "#a3a19d"))
    col = n.ramp(w, [(0.30, srgb(cs[0])), (0.52, srgb(cs[1])), (0.74, srgb(cs[2]))]); col = n.mix(n.mul(n.remap(c, 0.4, 0.75), 0.30), col, srgb(cs[2])); return n.finish(n.bsdf(base=col, rough=0.97, spec=0.08, normal=n.bump(n.add(c, n.mul(b, 1.4)), 0.0016, 0.9)))

def space(az=150, el=20, sun=5.2, earth=None, amb=0.030):
    E.world((0.75, 0.85, 1.0), amb); w = bpy.context.scene.world; nt = w.node_tree; bg = [q for q in nt.nodes if q.type == "BACKGROUND"][0]; lp = nt.nodes.new("ShaderNodeLightPath"); m = nt.nodes.new("ShaderNodeMath"); m.operation = "MULTIPLY_ADD"; m.inputs[1].default_value = -amb; m.inputs[2].default_value = amb; nt.links.new(lp.outputs["Is Camera Ray"], m.inputs[0]); nt.links.new(m.outputs[0], bg.inputs[1])
    l = bpy.data.lights.new("sun", "SUN"); l.energy = sun; l.angle = math.radians(0.55); l.color = (1, 0.97, 0.92); q = bpy.data.objects.new("sun", l); bpy.context.scene.collection.objects.link(q); a, e = math.radians(az), math.radians(el); d = Vector((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e))); q.rotation_mode = "QUATERNION"; q.rotation_quaternion = (-d).to_track_quat("-Z", "Y")
    if earth:                                              # (azimuth, height, half width in degrees)
        from gs_mats import N, srgb
        az2, el2, r = [math.radians(v) for v in earth]; D_ = 1500.0; c = Vector((math.cos(az2) * math.cos(el2), math.sin(az2) * math.cos(el2), math.sin(el2))) * D_; me = bpy.data.meshes.new("earth"); import bmesh; bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=96, v_segments=48, radius=D_ * math.tan(r)); bm.to_mesh(me); bm.free(); me.shade_smooth(); ob = bpy.data.objects.new("earth", me); bpy.context.scene.collection.objects.link(ob); ob.location = c; ob.rotation_euler = (0.4, 0.3, 1.0)
        n = N("earth"); tc = n.node("ShaderNodeTexCoord"); p = n.vm("SCALE", tc.outputs["Object"], scale=1.0 / (D_ * math.tan(r))); a = n.noise(p, 1.5, 6.0, 0.58); land = n.remap(a, 0.515, 0.545); col = n.mix(land, srgb("#0d3d78"), n.mix(n.noise(p, 3.0, 4.0, 0.6), srgb("#3f6a35"), srgb("#a88a55"))); cl = n.noise(n.vm("MULTIPLY", p, (0.8, 0.8, 2.4)), 1.7, 7.0, 0.60); col = n.mix(n.mul(n.remap(cl, 0.50, 0.68), 0.92), col, srgb("#ffffff")); me.materials.append(n.finish(n.bsdf(base=col, rough=0.8, spec=0.1)))

def rover0(x=0.09, z=0.0, tilt=0):
    import outside2 as O2; rv = O2.Rover(); rv.set(np.array([x * 1000, -O2.MIDY, z * 1000]), 0.0); return rv

G3 = 0.30
def rover0(x=0.09, z=0.0, tilt=0):
    import outside2 as O2; rv = O2.Rover(); rv.set(np.array([x * 1000, -O2.MIDY, z * 1000]), 0.0); clean_wheels(rv); return rv

def clean_wheels(rv, col=(0.030, 0.032, 0.036)):
    """no brown soil on the tyres up there"""
    import gs_mats as G
    names = set()
    for q in rv.root.children_recursive:
        if q.type == "MESH":
            for i, m in enumerate(q.data.materials):
                if m: names.add(m.name)
                if m and any(w in m.name.lower() for w in ("tyre", "tread", "soil")): q.data.materials[i] = K.mat("rubber", col, 0.75, vary=0, bevel=0)
    print("rover materials", names)

def machine(M=None, dart=True):
    """the real launcher with its springs drawn and the real dart, on the stand-in rover; M moves everything (metres)"""
    import shots as S, outside2 as O2, gs_models as D, gs_mats as G
    G.rope(col=S.CORD); w = S.World(-66.0, 144.5, S.GZ - O2.LIFT); t = w.m.ev["fire0"] - 0.05; L = D.Launcher(S.DATA); J = w.m.joints(t); J.pop("rover"); L.set(J, off=w.p((0, 0, 0))); d = D.Dart(inside=True, wires=True); j = w.m.joints(t); d.pose(augL=j["dart_auger_L"], augR=j["dart_auger_R"], root=w.M(w.m.dart(t))); rv = O2.Rover(); rv.set(np.array([66.0, -144.5, 0.0]), 0.0); clean_wheels(rv)
    if not dart:
        for q in d.root.children_recursive: q.hide_render = True
    car = bpy.data.objects.new("carrier", None); bpy.context.scene.collection.objects.link(car); car.matrix_basis = M or Matrix()
    for q in (L.root, d.root, rv.root): q.parent = car
    return L, d, rv, car

TR = ((0.104, 0.030, 0.009, 0.30), (-0.104, 0.030, 0.009, 0.30))
def moon_gasp(o):
    """on the rover on the Moon, no air: the helmet drifts past, he reaches for it"""
    m = Moon(5, tracks=TR, craters=((1.5, 1.7, 0.55, 0.11), (-1.6, 1.9, 0.8, 0.16), (0.75, -0.62, 0.16, 0.03))); m.build(); m.rocks(); rover0(0.09, -0.003)
    r = T(-0.10, 0.02, 0.139) @ R("Z", -52) @ S_(G3); p = dict(hip=(0, 0, 0.17), lean=(0, -12, 6), head=(0, -6, 10), gaze=(1, 0.30, 0.12), wide=1.0, lid=0, puff=1.0, blue=0.7, brow=26, browz=0.035, L=(0.42, 0.62, 0.66), eL=(-0.2, 0.6, -0.8), R=(0.22, -0.07, 0.61), eR=(0.1, -1, -0.5), fL=(0.47, 0.25, 0.0), fR=(0.47, -0.25, 0.0), kL=(0.1, 0.7, 1), kR=(0.1, -0.7, 1), toe=(-24, -24), hat=False); K.guy("astronaut", p, r)
    K.helmet(K.Kit("hel", T(0.265, -0.06, 0.42) @ R("Z", -58) @ R("Y", -14) @ R("X", 24) @ S_(G3)), Matrix()); space(-128, 26, 5.6, (99.0, 8.6, 2.3)); E.camera((0.62, -1.58, 0.36), (0.085, -0.03, 0.318), 43, 9.0, (-0.1, 0, 0.42))

def newton(o):
    """he pulled too hard: he and the anchor fly at each other"""
    m = Moon(5, tracks=((0.104, 0.030, 0.009, -0.45), (-0.104, 0.030, 0.009, -0.45)), craters=((2.2, 2.7, 0.75, 0.14), (0.3, 2.1, 0.4, 0.08), (0.95, -0.55, 0.14, 0.03))); m.build(); m.rocks(); rover0(-0.66, -0.003)
    r = T(-0.20, 0.03, 0.40) @ R("Z", -48) @ R("Y", 52) @ S_(G3); p = dict(hip=(0, 0, 0.45), lean=(0, 0, 0), head=(0, -44, 14), gaze=(1, -0.12, -0.10), wide=1.0, lid=0, mouth=1.0, brow=26, browz=0.03, L=(0.42, 0.62, 0.92), R=(0.30, -0.52, 1.12), eL=(0, 1, -0.2), eR=(0, -1, -0.2), fL=(-0.22, 0.24, 0.02), fR=(0.12, -0.20, 0.16), kL=(1, 0.4, 0), kR=(1, -0.4, 0), toe=(35, 20), helmet=True); K.guy("astronaut", p, r)
    A = T(0.66, -0.10, 0.31) @ R("Z", 24) @ R("Y", -68) @ R("Z", 62) @ S_(G3 * 1.05); K.anchor(root=A); h = r @ Vector(p["L"]); ring = A @ Vector((0, 0, 0.85)); K.rope([h + Vector((-0.02, 0, -0.10)), h, h + Vector((0.09, -0.03, 0.05)), h + Vector((0.17, 0.0, -0.03)), ring + Vector((-0.07, 0.0, -0.045)), ring], 0.0045)
    space(-66, 27, 5.6, (113, 9.0, 2.3)); E.camera((0.42, -1.90, 0.32), (0.17, 0, 0.385), 38, 9.0, (0.0, 0, 0.42))

def dart_free(M, leg=0.0, pod=0.0):
    """the real dart anywhere: M in metres, nose along its own x"""
    import gs_models as D, shots as S
    d = D.Dart(inside=False, wires=False); d.pose(leg=leg, podL=pod, podR=pod); car = bpy.data.objects.new("dartcar", None); bpy.context.scene.collection.objects.link(car); car.matrix_basis = M; d.root.parent = car; return d

def bonk(o):
    """32 m further on he has just stood up, and here comes the dart"""
    m = Moon(9, craters=((1.4, 2.0, 0.6, 0.12), (-0.5, 1.5, 0.35, 0.07), (0.05, -0.75, 0.2, 0.035))); m.build(); m.rocks(seed=8); z = float(m.z(0.0, 0.0))
    r = T(-0.13, 0, z - 0.004) @ R("Z", -26) @ R("Y", -15) @ S_(0.34); p = dict(hip=(0, 0, 0.47), lean=(0, -8, 0), head=(0, -10, -4), gaze=(1, 0.02, 0.02), cross=0.16, wide=1.0, lid=0, mouth=0.8, brow=24, browz=0.03, L=(0.18, 0.58, 0.80), R=(0.10, -0.60, 0.92), eL=(0, 1, -0.6), eR=(0, -1, -0.6), fL=(0.10, 0.17, 0.0), fR=(0.42, -0.15, 0.20), kL=(1, 0.3, 0), kR=(1, -0.3, 0.3), toe=(0, -28), helmet=True); k = K.guy("astronaut", p, r); v = r @ k.H @ Vector((0.385, 0.03, 0.275)); f = (r @ k.H).to_3x3() @ Vector((1, 0, 0.0)); f.normalize(); print("visor", v[:], f[:])
    DX = float(o.get("dx", 0.0)); q = T(*v) @ R("Z", 13) @ R("Y", -5) @ T(DX, 0, 0); d = dart_free(q); bpy.context.view_layer.update(); bb = np.array([x.matrix_world @ Vector(c) for x in d.root.children_recursive if x.type == "MESH" for c in x.bound_box]); print("dart box", bb.min(0).round(3), bb.max(0).round(3))
    tail = q @ Vector((0.160, 0, 0)); K.rope([tail, tail + Vector((0.10, 0.012, 0.004)), tail + Vector((0.30, 0.05, 0.035)), tail + Vector((0.7, 0.13, 0.06)), tail + Vector((1.6, 0.3, 0.10))], 0.0016, "#f5b400")
    st = K.mat("star", "#ffd23f", 0.5, emit=0.8)
    for i, (a, e, s_) in enumerate(((35, 0.085, 0.026), (80, 0.115, 0.034), (125, 0.10, 0.028), (-20, 0.10, 0.022), (165, 0.085, 0.022))):
        c = v + Vector((0.01 + 0.02 * math.cos(math.radians(a)) + e * 0.8 * math.cos(math.radians(a)), -0.03, e * math.sin(math.radians(a)) + 0.02)); kk = K.Kit("star%d" % i, T(*c) @ R("Z", -20) @ R("X", 90) @ R("Z", 17 * i)); kk.prism([((s_ if j % 2 == 0 else s_ * 0.45) * math.cos(math.pi * j / 5 + math.pi / 2), (s_ if j % 2 == 0 else s_ * 0.45) * math.sin(math.pi * j / 5 + math.pi / 2)) for j in range(10)], 0.008, st)
    space(-122, 26, 5.6, (101, 8.3, 2.0)); E.camera((0.46, -1.52, 0.40), (0.075, 0, 0.335), 44, 9.0, (-0.05, 0, 0.48))

def mars_air(az=-120, el=16, sun=3.4, col=(0.78, 0.50, 0.31), k=0.42, haze=60.0):
    w, nt, bg = E.world(col, k); g = nt.nodes.new("ShaderNodeTexCoord"); sp = nt.nodes.new("ShaderNodeSeparateXYZ"); rp = nt.nodes.new("ShaderNodeValToRGB"); nt.links.new(g.outputs["Generated"], sp.inputs[0]); nt.links.new(sp.outputs["Z"], rp.inputs[0]); e = rp.color_ramp.elements; e[0].position, e[0].color = 0.0, (0.86, 0.58, 0.37, 1); e[1].position, e[1].color = 0.55, (0.46, 0.27, 0.17, 1); nt.links.new(rp.outputs[0], bg.inputs[0])
    l = bpy.data.lights.new("sun", "SUN"); l.energy = sun; l.angle = math.radians(1.2); l.color = (1, 0.86, 0.70); q = bpy.data.objects.new("sun", l); bpy.context.scene.collection.objects.link(q); a, b = math.radians(az), math.radians(el); d = Vector((math.cos(a) * math.cos(b), math.sin(a) * math.cos(b), math.sin(b))); q.rotation_mode = "QUATERNION"; q.rotation_quaternion = (-d).to_track_quat("-Z", "Y")

def mars_alien(o):
    """he has seen us and hides behind a rock"""
    m = Moon(14, red=True, hills=0.8, tracks=((0.104, 0.030, 0.009, 0.24), (-0.104, 0.030, 0.009, 0.24))); m.cr = []; m.build(); m.rocks(1500, 7.0, seed=12, clear=0.62); machine(T(0, 0, -0.003)); c = (0.40, -0.92)
    v, f = E.ico(5, 21, 0.10, 0.92); rk = E.obj("bigrock", E.mesh("bigrock", v * 0.215, f, dust(True, True), smooth=0), "ENV"); rk.data.shade_smooth(); rk.location = (c[0], c[1], 0.085)
    a = (c[0] + 0.165, c[1] - 0.175); r = T(a[0], a[1], float(m.z(*a)) - 0.002) @ R("Z", -50) @ S_(0.42); K.alien(dict(gaze=(1, 0.95, 0.10), wide=1.0, lid=0.0, mouth=0.9, lean=(0, -9, 0), head=(0, 2, 16), L=(0.02, 0.36, 0.32), R=(0.02, -0.36, 0.34)), r)
    mars_air(-20, 26, 3.4); E.camera((1.50, -1.98, 0.30), (0.40, -0.55, 0.205), 45, 10.0, (a[0], a[1], 0.2))

def build_moon(o):
    """the real dart comes together over the real launcher, still on the Moon; writes where the labels have to point"""
    import shots as S, json
    from bpy_extras.object_utils import world_to_camera_view as W2
    m = Moon(5, tracks=TR, craters=((1.5, 1.7, 0.55, 0.11), (-1.6, 1.9, 0.8, 0.16))); m.build(); m.rocks(); machine(T(-0.50, 0.62, -0.003), dart=False); import gs_models as D
    d = D.Dart(inside=True, wires=False); d.pose(); car = bpy.data.objects.new("dartcar", None); bpy.context.scene.collection.objects.link(car); car.matrix_basis = T(0.02, -0.30, 0.255) @ R("Z", 14) @ R("X", 10) @ R("Y", 6); d.root.parent = car
    for n, q in S.EXPL.items():
        if n in d.O: d.O[n].matrix_basis = Matrix.Translation(Vector([x * 0.001 for x in q])) @ d.O[n].matrix_basis
    S.split_small(d); space(-112, 34, 5.0, (118, 12.0, 2.3), amb=0.06); E.area("k", (-0.2, -1.6, 1.0), (0.1, -0.3, 0.3), 0.6, 7, (1, 0.97, 0.93)); E.camera((0.33, -0.98, 0.42), (0.060, -0.28, 0.285), 50, 7.0, (0.06, -0.33, 0.28)); bpy.context.view_layer.update(); cam = bpy.context.scene.camera; P = {}
    for k in ("nose", "camera", "righting_leg", "xiao", "drill_leg_L", "drill_leg_R", "frame", "hatch", "cover_top", "deck", "drill_leg_R_auger", "drill_leg_L_auger", "tow_line", "tail_plate"):
        if k in d.O: b = np.array([d.O[k].matrix_world @ Vector(c) for c in d.O[k].bound_box]); q = [W2(bpy.context.scene, cam, Vector(x)) for x in b]; c = W2(bpy.context.scene, cam, Vector(b.mean(0))); P[k] = [round(c.x, 4), round(1 - c.y, 4), round(min(x.x for x in q), 3), round(1 - max(x.y for x in q), 3), round(max(x.x for x in q), 3), round(1 - min(x.y for x in q), 3)]
    print("parts", sorted(d.O)[:80]); json.dump(P, open("out/labels.json", "w"))

def eye_clip(o):
    """camera flight out of or into his eye. part = sea, cart or moon; frames are rendered by clip.py"""
    part = o["part"]; K.LOG = {}; g0 = K.guy
    face = dict(sea=dict(head=(0, 6, -50), gaze=(1, -0.02, 0.02), mouth=0.35, lid=0.36, brow=-16), cart=dict(lean=(0, 20, 0), head=(0, -14, -48), gaze=(1, -0.02, 0.0)), moon=dict(head=(0, -5, 2), gaze=(1, -0.02, 0.02)))[part]
    def guy(outfit, pose=None, root=None, name="guy"):
        p = dict(pose or {}); p.update(face); k = g0(outfit, p, root, name); G = Vector(p["gaze"]).normalized(); W = (root or Matrix()) @ k.H; K.LOG.update(eye=W @ Vector((0.186, 0.088, 0.332)), dir=(W.to_3x3() @ (G + Vector((0, -0.05, 0))).normalized()).normalized(), scale=(root or Matrix()).to_scale()[0]); return k
    K.guy = guy
    try: dict(sea=pirate_sea, cart=cart_field, moon=moon_gasp)[part](o)
    finally: K.guy = g0
