"""Mars and the Moon: the ground changes, the Martian, the three throws drawn to one scale, the bonk (ma1_mars, mo5_far).

The sum behind the bows: a free throw at 34 degrees from the end of the rail (0.56 m above the ground as the launcher stands on the rover in our drawing), no air.
Only the speed is fitted, so that each bow comes down at the distance that is written beside it (see BOW below): Earth 4.8 m needs 6.7 m/s, Mars 14 m 7.3 m/s, the Moon 32 m 7.4 m/s; the calculated springs give 7.2 to 7.3 m/s."""
import math, os
from anim import *
import anim as A_
from film import shot
from film_launch import Watch                    # the small camera on its post, as in the shots on Earth
import scenes as Q, shots as SH, outside2 as O2, gs_models as D, gs_mats as G
from gs_mats import N, srgb
from toon import Kit, mat, bend, colours

HERE_ = os.path.dirname(os.path.abspath(__file__))
X0, Z0 = 0.286, 0.558                                               # where the middle of the dart is when it leaves the rail (m); the metres on the ground are counted from here
RAIL = math.radians(34.0); GRAV = dict(earth=9.81, mars=3.71, moon=1.62); FAR = dict(earth=4.8, mars=14.0, moon=32.0)


class Bow:
    """free throw that ends at the distance `far`; at(s) = place after s seconds, x(s), tangent"""
    def __init__(s, g, far):
        s.g, s.far = g, far; s.v = math.sqrt(g * far * far / (2 * math.cos(RAIL) ** 2 * (Z0 + far * math.tan(RAIL)))); s.u, s.w = s.v * math.cos(RAIL), s.v * math.sin(RAIL); s.T = far / s.u; s.top = Z0 + s.w ** 2 / 2 / g
    def at(s, t): return np.array([X0 + s.u * t, 0.0, Z0 + s.w * t - s.g * t * t / 2])
    def angle(s, t): return math.degrees(math.atan2(s.w - s.g * t, s.u))
    def line(s, n=80, t1=None): return [tuple(s.at(q)) for q in np.linspace(0, s.T if t1 is None else t1, n)]
BOW = {k: Bow(GRAV[k], FAR[k]) for k in GRAV}


def dart_pose(p, a, roll=0.0):
    """the dart's middle at p, nose up by a degrees, flying along +x (its own x points to the tail; the middle is 80 mm behind the tip)"""
    return T(*p) @ R("Y", 180 - a) @ R("X", 180 + roll) @ T(-0.080, 0, 0)


# ------------------------------------------------------------------ one ground for all three worlds, and the wave that changes it
EARTH, MARS, MOON = 0, 1, 2
CRATERS = [(2.3, 2.9, 0.75, 0.14), (0.5, 2.3, 0.4, 0.07), (-1.5, 2.0, 0.5, 0.09), (0.95, -0.72, 0.13, 0.025), (5.5, 4.2, 1.2, 0.22), (10.0, 6.5, 1.9, 0.33), (16.5, 5.0, 1.4, 0.26), (21.0, 9.0, 2.6, 0.45), (27.0, 5.5, 1.5, 0.26), (34.0, 8.0, 2.2, 0.4), (3.0, 14.0, 3.0, 0.5), (13.0, 19.0, 4.0, 0.6), (30.0, 22.0, 4.5, 0.7)]


class Land(Q.Moon):
    """height of the ground: kind 0 paddock (flat), 1 Mars (hills far off), 2 Moon (hills and craters). Never a hill or hole where the camera or the throw goes"""
    def __init__(s, kind, seed=14, tracks=((0.104, 0.030, 0.009, 0.24), (-0.104, 0.030, 0.009, 0.24)), near=(1.3, 1.1), step=0.004, craters=CRATERS): Q.Moon.__init__(s, seed, step=step, near=near, red=kind == MARS, tracks=tracks, hills=0.0); s.cr = list(craters) if kind == MOON else []; s.kind = kind
    def z(s, x, y, micro=True):
        # as Moon.z, but the fine relief ends where the mesh gets coarse (else it draws streaks); from there on longer waves
        x, y = np.asarray(x, float), np.asarray(y, float); r = np.hypot(x, y); far = np.clip((r - 1.0) / 6.0, 0, 1); q = np.maximum(np.abs(x) / s.near[0], np.abs(y) / s.near[1]); e = np.clip((1.75 - q) / 0.75, 0, 1); e = e * e * (3 - 2 * e); w = (1 - e) * np.clip((14.0 - q) / 10.0, 0, 1)
        h = e * (0.0042 * s._s(s.a, x, y, s.dx) + 0.0009 * s._s(s.b, x, y, s.dx)) + w * 0.010 * s._s(s.a2, x, y, 0.02) + far * 0.045 * np.sin(x * 0.9 + 1.3 * np.sin(y * 0.5)) * np.sin(y * 0.7 + 0.8)
        if micro: h = h + np.clip(1.5 - q, 0, 1) * 0.0004 * s._s(s.c, x, y, s.dx)
        for a, b, R_, H in s.cr: d = np.hypot(x - a, y - b) / R_; h = h - H * np.maximum(1 - d ** 2, 0) ** 0.9 + 0.30 * H * np.exp(-((d - 1.05) / 0.22) ** 2)
        for y0, w_, D_, x1 in s.tracks: k = np.clip(1 - np.abs(y - y0) / w_, 0, 1); m = np.clip((x1 - x) / 0.03, 0, 1) * np.clip((x + 1.7) / 0.6, 0, 1); h = h - D_ * np.minimum(k * 3, 1) * m * (0.82 + 0.18 * np.sin(x * 2 * math.pi / 0.021)) + 0.35 * D_ * m * np.exp(-((np.abs(y - y0) - w_ * 1.25) / (w_ * 0.4)) ** 2)
        if s.kind == EARTH: return h
        b = np.clip((y - 34) / 95, 0, 1) ** 1.5; a = np.arctan2(y, x - 8)
        return h + b * ((11 + 6 * np.sin(a * 3 + 1.0) + 4 * np.sin(a * 7 + 0.4) + 1.3 * np.sin(a * 17)) if s.kind == MARS else (13 + 8 * np.sin(a * 4 + 2.2) + 4 * np.sin(a * 9 + 1.0) + 1.0 * np.sin(a * 23)))


class Wave:
    """r(t): how far the change has come (m). Everything that changes looks at one number in its own node tree"""
    def __init__(s): s.nodes, s.r = [], 0.0
    def value(s, nt):
        v = nt.nodes.new("ShaderNodeValue"); v.label = "wave"; s.nodes.append(v); return v.outputs[0]
    def set(s, r):
        s.r = r
        for v in s.nodes: v.outputs[0].default_value = r


def look(n, p, kind, rock=False):
    """colour of a world (nodes)"""
    a = n.noise(p, 1.6, 5.0, 0.62); b = n.noise(p, 22.0, 4.0, 0.68); c = n.noise(p, 260.0, 4.0, 0.72)
    if not rock: near = n.remap(n.node("ShaderNodeCameraData").outputs["View Distance"], 5.0, 32.0, 1.0, 0.0); b, c = (n.add(0.5, n.mul(n.sub(q, 0.5), near)) for q in (b, c)); a = n.mixf(near, n.noise(p, 0.22, 1.5, 0.5), a)      # far away the fine structure is smaller than a pixel: it fades out
    w = n.add(n.mul(a, 0.55), n.mul(b, 0.45))
    if kind == EARTH and not rock:
        far = n.remap(n.vm("LENGTH", p), 1.2, 9.0); g = n.ramp(w, [(0.32, srgb("#33441a")), (0.5, srgb("#54652a")), (0.7, srgb("#7f8140"))]); s = n.ramp(w, [(0.32, srgb("#3a2a1d")), (0.52, srgb("#6d5039")), (0.72, srgb("#a08161"))]); return n.mix(far, s, g), c, b
    cs = {EARTH: ("#5c5249", "#857a6c", "#aca192"), MARS: ("#5a382a", "#8d5a3e", "#b98663") if not rock else ("#43291e", "#6d4632", "#94674b"), MOON: ("#4b4a49", "#6f6e6c", "#8f8d8a") if not rock else ("#4a4948", "#7a7977", "#a3a19d")}[kind]
    col = n.ramp(w, [(0.30, srgb(cs[0])), (0.52, srgb(cs[1])), (0.74, srgb(cs[2]))]); return n.mix(n.mul(n.remap(c, 0.4, 0.75), 0.30), col, srgb(cs[2])), c, b


def skin(name, wave, a, b, rock=False):
    """ground that is world a outside and world b inside the wave; a thin glowing, dusty line runs along the front"""
    n = N(name); p = n.geo().outputs["Position"]; A, c, d = look(n, p, a, rock); B, _, _ = look(n, p, b, rock); r = wave.value(n.nt); q = n.sep(p); L = n.vm("LENGTH", n.comb(q[0], q[1], 0.0)); L = n.mul(L, n.add(0.80, n.mul(n.noise(p, 1.3, 3.0, 0.6), 0.4))); x = n.math("DIVIDE", n.sub(r, L), n.add(n.mul(r, 0.10), 0.02)); f = n.remap(x, -1.0, 1.0, smooth=True); g = n.math("EXPONENT", n.mul(n.mul(x, x), -2.2))
    return n.finish(n.bsdf(base=n.mix(f, A, B), rough=0.97, spec=0.08, normal=n.bump(n.add(c, n.mul(d, 1.4)), 0.0016, 0.9), emit=srgb("#ffb066" if b == MARS else "#dfe6f0"), emit_s=n.mul(g, 0.55 if b == MARS else 0.16)))


def waved(ob, wave, grow, wide=0.35):
    """scattered things (geometry nodes): grow: they pop out of the ground when the wave comes, else they shrink away. wide: how long that takes, as a part of the way"""
    ng = ob.modifiers["scatter"].node_group; ins = [q for q in ng.nodes if q.bl_idname == "GeometryNodeInstanceOnPoints"][0]; L = ng.links; old = ins.inputs["Scale"].links[0].from_socket; new = ng.nodes.new
    r = wave.value(ng); po = new("GeometryNodeInputPosition"); le = new("ShaderNodeVectorMath"); le.operation = "LENGTH"; L.new(po.outputs[0], le.inputs[0]); rn = new("FunctionNodeRandomValue"); rn.data_type = "FLOAT"; rs = [q for q in rn.outputs if q.enabled][0]
    def m(op, a, b, c=None):
        k = new("ShaderNodeMath"); k.operation = op
        for i, q in enumerate((a, b, c)):
            if q is None: continue
            if isinstance(q, (int, float)): k.inputs[i].default_value = q
            else: L.new(q, k.inputs[i])
        return k.outputs[0]
    x = m("DIVIDE", m("SUBTRACT", r, m("MULTIPLY", le.outputs["Value"], m("MULTIPLY_ADD", rs, 0.25, 0.9))), m("MULTIPLY_ADD", le.outputs["Value"], wide, 0.02)); mp = new("ShaderNodeMapRange"); mp.interpolation_type = "SMOOTHSTEP"; L.new(x, mp.inputs["Value"])
    if not grow: mp.inputs["To Min"].default_value, mp.inputs["To Max"].default_value = 1.0, 0.0
    s = m("MULTIPLY", old, mp.outputs[0]); L.new(s, ins.inputs["Scale"]); return ob


def dry(wave, name="grass"):
    """the grass goes yellow just before the wave takes it"""
    m = bpy.data.materials.get(name)
    if m is None: return
    nt = m.node_tree; n = N.__new__(N); n.__dict__.update(dict(nt=nt, m=m, out=[q for q in nt.nodes if q.type == "OUTPUT_MATERIAL"][0], _c={})); p = n.geo().outputs["Position"]; r = wave.value(nt); f = n.remap(n.math("DIVIDE", n.mul(r, 2.6), n.add(n.vm("LENGTH", p), 0.01)), 0.55, 1.4)
    for q in list(nt.nodes):
        if q.type in ("BSDF_PRINCIPLED", "BSDF_TRANSLUCENT"): s = q.inputs[0]; o = s.links[0].from_socket; n.put(s, n.mix(f, o, srgb("#b28d4e")))


class Ground:
    """the ground's mesh with two heights: outside the wave world a, inside world b"""
    def __init__(s, a, b, wave, far=190.0, **kw):
        s.a, s.b = Land(a, **kw), Land(b, **kw); X, Y = E.graded(0, s.a.dx, s.a.near[0], far, 1.05), E.graded(0, s.a.dx, s.a.near[1], far, 1.05); gx, gy = np.meshgrid(X, Y); s.A, s.B = s.a.z(gx, gy), s.b.z(gx, gy); s.gx, s.gy = gx, gy; n, m = len(X), len(Y); i = np.arange(m - 1)[:, None] * n + np.arange(n - 1)[None]; f = np.stack([i, i + 1, i + n + 1, i + n], -1).reshape(-1, 4); s.L = np.hypot(gx, gy)
        s.me = E.mesh("land", np.c_[gx.ravel(), gy.ravel(), s.A.ravel()], f, skin("land", wave, a, b), smooth=0); s.me.shade_smooth(); s.ob = E.obj("land", s.me, "ENV"); s.last = None; print("ground", len(s.A.ravel()), "points")
    def set(s, r):
        if r == s.last: return
        s.last = r; x = np.clip((r - s.L) / (0.12 * r + 0.02), -1, 1) * 0.5 + 0.5; x = x * x * (3 - 2 * x); z = s.A + (s.B - s.A) * x; h = np.minimum(0.030 * r, 0.9) * np.exp(-((s.L - r) / (0.10 * r + 0.02)) ** 2) * np.clip((r - 0.5) / 0.8, 0, 1) * np.clip((s.gy + 6) / 6, 0.10, 1); s.me.vertices.foreach_set("co", np.c_[s.gx.ravel(), s.gy.ravel(), (z + h).ravel()].astype(np.float32).ravel()); s.me.update()


def stones(name, land, mt, n, area, smin, smax, seed, clear=0.62, lane=0.0, p=-1.6):
    """stones lying on the land; area (x0, x1, y0, y1); lane: nothing big nearer than this to the line of the throw"""
    g = np.random.default_rng(seed); src = []
    for i in range(8): v, f = E.ico(3, 60 + i, 0.16, 0.7); q = E.obj("rk", E.mesh("rk", v, f, mt, smooth=0), "ENV"); q.data.shade_smooth(); src.append(q)
    x, y = g.uniform(area[0], area[1], n), g.uniform(area[2], area[3], n); sz = (smin ** p + g.random(n) * (smax ** p - smin ** p)) ** (1 / p); d = np.maximum(np.abs(x - np.clip(x, -0.35, 0.25)), np.abs(y)); k = ((d > clear * 0.55) | (sz < 0.006)) & ((np.abs(y) > lane) | (sz < 0.012)); x, y, sz = x[k], y[k], sz[k]
    return E.scatter(name, src, np.c_[x, y, land.z(x, y, False) + sz * 0.15], g.uniform(0, 6.283, (len(x), 3)) * [0.2, 0.2, 1], sz, g.integers(0, 8, len(x)))


# ------------------------------------------------------------------ sky and sun
class Sky:
    """a: sky outside, b: the sky that comes. set(p): 0 = a, 1 = b; the new sky climbs up from the horizon"""
    SUN = {EARTH: (300.0, 17.0, 4.4, (1.0, 0.82, 0.62)), MARS: (302.0, 24.0, 3.9, (1.0, 0.86, 0.70)), MOON: (300.0, 26.0, 5.4, (1.0, 0.97, 0.92))}
    def __init__(s, a, b):
        s.a, s.b = a, b; w, nt, bg = E.world((0, 0, 0), 1.0); s.nt = nt; new, L = nt.nodes.new, nt.links.new; tc = new("ShaderNodeTexCoord"); sp = new("ShaderNodeSeparateXYZ"); L(tc.outputs["Generated"], sp.inputs[0]); lp = new("ShaderNodeLightPath")
        def scaled(col, k): m = new("ShaderNodeVectorMath"); m.operation = "SCALE"; L(col, m.inputs[0]); (setattr(m.inputs["Scale"], "default_value", k) if isinstance(k, float) else L(k, m.inputs["Scale"])); return m.outputs[0]
        def one(k):
            if k == EARTH:
                t = new("ShaderNodeTexSky"); ty = [i.identifier for i in t.bl_rna.properties["sky_type"].enum_items]; t.sky_type = "MULTIPLE_SCATTERING" if "MULTIPLE_SCATTERING" in ty else "NISHITA"; t.sun_disc = False; t.sun_elevation = math.radians(17); t.sun_rotation = math.radians(90 - 292)
                for q, v in (("altitude", 60.0), ("air_density", 1.0), ("aerosol_density", 1.4), ("dust_density", 1.4), ("ozone_density", 1.0)):
                    if hasattr(t, q): setattr(t, q, v)
                return scaled(t.outputs[0], 0.10)
            if k == MARS: r = new("ShaderNodeValToRGB"); L(sp.outputs["Z"], r.inputs[0]); e = r.color_ramp.elements; e[0].position, e[0].color = 0.0, (0.86, 0.58, 0.37, 1); e[1].position, e[1].color = 0.55, (0.46, 0.27, 0.17, 1); return scaled(r.outputs[0], 0.52)
            c = new("ShaderNodeRGB"); c.outputs[0].default_value = (0.75, 0.85, 1.0, 1); m = new("ShaderNodeMath"); m.operation = "MULTIPLY_ADD"; m.inputs[1].default_value = -0.035; m.inputs[2].default_value = 0.035; L(lp.outputs["Is Camera Ray"], m.inputs[0]); return scaled(c.outputs[0], m.outputs[0])
        A, B = one(a), one(b); s.p = new("ShaderNodeValue"); m = new("ShaderNodeMapRange"); m.interpolation_type = "SMOOTHSTEP"; u = new("ShaderNodeMath"); u.operation = "SUBTRACT"; L(s.p.outputs[0], u.inputs[0]); L(sp.outputs["Z"], u.inputs[1]); L(u.outputs[0], m.inputs["Value"]); m.inputs["From Min"].default_value = -0.12; m.inputs["From Max"].default_value = 0.12
        x = new("ShaderNodeMix"); x.data_type = "RGBA"; I = {q.identifier: q for q in x.inputs}; L(m.outputs[0], I["Factor_Float"]); L(A, I["A_Color"]); L(B, I["B_Color"]); L([q for q in x.outputs if q.identifier == "Result_Color"][0], bg.inputs[0]); bg.inputs[1].default_value = 1.0
        l = bpy.data.lights.new("sun", "SUN"); l.angle = math.radians(0.7); s.sun = bpy.data.objects.new("sun", l); bpy.context.scene.collection.objects.link(s.sun); s.sun.rotation_mode = "QUATERNION"; s.earth = None
        if b == MOON or a == MOON:
            h = set(bpy.data.objects); Q.space(0, 0, 0.0, (78.0, 9.0, 1.9)); s.earth = bpy.data.objects["earth"]
            for q in set(bpy.data.objects) - h:
                if q.name != "earth": bpy.data.objects.remove(q)
            bpy.context.scene.world = w; s.at = s.earth.location.copy()
    def set(s, p, turn=0.0):
        """turn: degrees by which the sun is turned for a camera that looks another way"""
        s.p.outputs[0].default_value = -0.13 + 1.26 * p; q = mix(s.SUN[s.a], s.SUN[s.b], soft(p)); a, e = math.radians(q[0] + turn), math.radians(q[1]); d = Vector((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e))); s.sun.rotation_quaternion = (-d).to_track_quat("-Z", "Y"); s.sun.data.energy = q[2]; s.sun.data.color = q[3]
        if s.earth: s.earth.hide_render = p < 0.35; s.earth.location = s.at - Vector((0, 0, 420 * (1 - brake((p - 0.35) / 0.65))))


# ------------------------------------------------------------------ the machine, the shot, the rope
class Machine:
    """rover, launcher and dart with today's springs. at(m): m = second of the mission data; free(M): the dart anywhere (metres)"""
    def __init__(s):
        old = os.environ.get("GS_MISSION"); os.environ["GS_MISSION"] = os.path.join(HERE_, "..", "data", "springs"); G.rope(col=SH.CORD); s.w = SH.World(-66.0, 144.5, SH.GZ - O2.LIFT)
        if old is None: os.environ.pop("GS_MISSION")
        else: os.environ["GS_MISSION"] = old
        s.e = s.w.m.ev; s.L = D.Launcher(SH.DATA); Watch(s.L.root); s.d = D.Dart(inside=True, wires=True); s.rv = O2.Rover(); s.rv.set(np.array([66.0, -144.5, 4.0]), 0.0); Q.clean_wheels(s.rv); s.y = (s.w.m.dart(s.e["sep"])[1, 3] - 144.5) / 1000
    def at(s, m): J = s.w.m.joints(m); J.pop("rover"); s.L.set(J, off=s.w.p((0, 0, 0)))
    def dart(s, m): X = s.w.M(s.w.m.dart(m)); X = Matrix([[float(v) for v in r] for r in X]); X.translation *= 0.001; return X
    def rope(s, m): return SH.D.np.asarray(s.w.p(s.w.m.rope(m))) / 1000.0


def thin(name, pts, cam, px=1.6, col=SH.CORD, least=0.0009):
    """a rope that is never thinner in the picture than px pixels of a full HD picture"""
    drop(name); p = np.array([q for i, q in enumerate(pts) if i == 0 or np.linalg.norm(np.subtract(q, pts[i - 1])) > 1e-4], float)
    if len(p) < 3: return
    d = np.linalg.norm(p - np.array(cam.location), axis=1); r = np.maximum(least, 0.5 * px * d / (cam.data.lens / 36.0 * 1920)); k = Kit(name); k.tube(p, [float(q) for q in r], mat("cord" + col, col, 0.75, vary=0.0, bevel=0), 6); return k


class Lens:
    """a round window that shows the far, tiny dart large, near the camera, with the light it really has"""
    def __init__(s):
        s.d = D.Dart(inside=False, wires=False); s.car = bpy.data.objects.new("lens", None); bpy.context.scene.collection.objects.link(s.car); s.d.root.parent = s.car; k = Kit("lensring"); s.k = k; n = N("lensglass"); s.em = n.node("ShaderNodeEmission"); m = n.finish(s.em); w = N("lensrim"); e = w.node("ShaderNodeEmission"); e.inputs[1].default_value = 1.0; w.finish(e); a = np.linspace(0, 2 * math.pi, 64, endpoint=False)
        k.add([(math.cos(q), 0.30, math.sin(q)) for q in a], [tuple(range(64))], m); k.tube([(math.cos(q), 0.0, math.sin(q)) for q in a], 0.022, w.m, 6, True); k.root.parent = s.car; s.all = [q for q in list(s.d.root.children_recursive) + list(k.root.children_recursive) if q.type == "MESH"]
        for q in s.all: q.visible_shadow = False; q.visible_diffuse = False; q.visible_glossy = False
        s.show(False)
    def show(s, on):
        for q in s.all: q.hide_render = not on
    def set(s, cam, c, a, size, col, near=1.6):
        """c: place in the picture (0..1 from the left and from the top), a: how the nose points, size: radius as a part of the picture's width; the camera looks along +y"""
        w = 36.0 / cam.data.lens * near; h = w * 9 / 16; p = cam.location + Vector(((c[0] - 0.5 + cam.data.shift_x) * w, near, (0.5 - c[1] + cam.data.shift_y * 16 / 9) * h)); r = size * w; s.car.matrix_basis = T(*p) @ S(r); s.d.root.matrix_basis = S(0.0098 * 1000) @ dart_pose((0, 0, 0), a, 0); s.em.inputs[0].default_value = (*col, 1); s.em.inputs[1].default_value = 1.0; s.show(size > 0.002)


# ------------------------------------------------------------------ the camera from the side
class Side:
    """starts at a free place near the machine and pulls back so that it stands square to the throw; W = metres of ground across the picture in the plane of the throw"""
    LENS = 35.0
    def __init__(s, low=0.24, left=0.075): s.low, s.left = low, left
    def set(s, cam, W, u, near):
        """u: 0 = near (place, looks at, lens), 1 = square to the throw"""
        d = W * s.LENS / 36.0; h = 0.36 + 0.055 * W; H = W * 9 / 16; x = -s.left * W + W / 2; p1, q1 = Vector((x, -d, h)), Vector((x, 0, h)); v = soft(u); (p0, q0, l0) = near; p = Vector(p0).lerp(p1, v) if v < 1 else p1; q = Vector(q0).lerp(q1, v) if v < 1 else q1; put(cam, p, q, l0 + (s.LENS - l0) * v); cam.data.shift_y = v * ((0.5 - s.low) * H - h) / W if v else 0.0
        cam.data.dof.use_dof = W < 3.0 and v < 0.6; cam.data.dof.aperture_fstop = 9.0


def follow(times, xs, zs, W0, W1, left=0.075, room=0.16, low=0.30, sm=0.20, ahead=0.24):
    """how wide the picture has to be at every moment so that the dart stays in it (smoothed): W(t)"""
    t = np.arange(times[0] - 2, times[-1] + 2, 1 / 96); x, z = np.interp(t + ahead, times, xs), np.interp(t + ahead, times, zs); w = np.clip(np.maximum((x + 0.35) / (1 - left - room), z / ((1 - low - 0.19) * 9 / 16)), W0, W1); w = np.maximum.accumulate(w); g = np.exp(-(np.arange(-3, 3, 1 / 96) / sm) ** 2 / 2); g /= g.sum(); y = np.convolve(np.pad(np.log(w), len(g) // 2, mode="edge"), g, "same")[len(g) // 2:-(len(g) // 2)][:len(t)]; return lambda q: float(np.exp(np.interp(q, t, y)))


# ------------------------------------------------------------------ the Martian: toon.alien with legs that walk, lids that shut, one finger that can point
FOOT = dict(fL=(0.03, 0.08, 0.0), fR=(0.03, -0.08, 0.0), point=0.0, up=0.0, blush=0.0)
def martian(pose=None, root=None, name="martian"):
    """copy of toon.alien; new: fL, fR = feet, up = the body higher, lid = shuts the eyes, point = right hand with one long finger"""
    p = dict(gaze=(1, 0, 0), L=(0.12, 0.24, 0.22), R=(0.12, -0.24, 0.22), lean=(0, 0, 0), mouth=0.0, wide=0.0, lid=0.0, head=(0, 0, 0)); p.update(FOOT); p.update(pose or {}); k = Kit(name, root, 41); gn, gd, gl = mat("alien", "#5fc23f", 0.5, vary=0.10), mat("alien2", "#3f8f35", 0.55), mat("alien3", "#c9f27b", 0.45, emit=0.25); C = colours(); B = T(0, 0, 0.20 + p["up"]) @ R("Z", p["lean"][2]) @ R("Y", p["lean"][1]) @ R("X", p["lean"][0]); H = B @ T(0, 0, 0.29) @ R("Z", p["head"][2]) @ R("Y", p["head"][1]) @ R("X", p["head"][0])
    k.lathe([(0.075, -0.06), (0.125, 0.03), (0.13, 0.11), (0.095, 0.21), (0.05, 0.28)], gn, B, 9, (0.9, 1)); k.ball((0.095, 0.10, 0.12), mat("alienbelly", "#a5dd7d", 0.5), B @ T(0.040, 0, 0.085), 2, 0.02)
    for sg in (1, -1):
        f = Vector(p["fL"] if sg > 0 else p["fR"]); hp = B @ Vector((0, sg * 0.06, -0.02)); an = f + Vector((-0.03, -sg * 0.005, 0.05)); kn = bend(hp, an, 0.085, 0.085, (1, sg * 0.2, 0.2)); k.limb(hp, kn, 0.042, 0.038, gn, 6); k.limb(kn, an, 0.038, 0.034, gn, 6); k.ball((0.075, 0.05, 0.035), gd, T(f.x, f.y, f.z + 0.035), 1, 0.02)
        a = B @ Vector((0, sg * 0.10, 0.20)); h = Vector(p["L"] if sg > 0 else p["R"]); m = bend(a, h, 0.14, 0.14, (-0.4, sg, -0.4)); k.limb(a, m, 0.034, 0.028, gn, 6); k.limb(m, h, 0.028, 0.024, gn, 6); d = (h - m).normalized(); Q_ = T(*h) @ d.to_track_quat("X", "Z").to_matrix().to_4x4(); k.ball(0.036, gn, Q_, 1, 0.02); pt = p["point"] if sg < 0 else 0.0
        for i in (-1, 0, 1): L_ = 0.075 + 0.045 * pt if i == 0 else 0.075 * (1 - 0.65 * pt); k.limb(Q_ @ Vector((0.01, 0.02 * i, 0)), Q_ @ Vector((L_, 0.042 * i, 0.01 * (1 - pt) - (0.02 * pt if i else 0))), 0.016, 0.013, gd, 5)
        if sg < 0: k.tip = Q_ @ Vector((0.120, 0, 0.0))
    P = [(0.012, -0.055), (0.042, -0.040), (0.082, 0.005), (0.128, 0.065), (0.176, 0.135), (0.214, 0.215), (0.233, 0.300), (0.226, 0.385), (0.190, 0.460), (0.120, 0.515), (0.035, 0.538)]; X = H @ T(0.030, 0, 0); k.lathe(P, gn, X, 14, (0.90, 1.0), jit=0.012); rz = lambda z: float(np.interp(z, [q[1] for q in P], [q[0] for q in P])); G_ = Vector(p["gaze"]).normalized(); w = 1 + 0.15 * p["wide"]; op = 1 - 0.93 * p["lid"]
    def on(az, z, out=0.0): q = rz(z) + out; return Vector((0.90 * q * math.cos(math.radians(az)), q * math.sin(math.radians(az)), z))
    for sg in (1, -1):
        c = on(sg * 38, 0.215, -0.012); n_ = Vector((math.cos(math.radians(sg * 33)), math.sin(math.radians(sg * 33)), -0.10)).normalized(); E_ = X @ T(*c) @ n_.to_track_quat("X", "Z").to_matrix().to_4x4() @ R("X", sg * 33); nn, mm = 30, 15; v = []
        for i in range(mm + 1):
            u = -1 + 2 * i / mm; th = (1 - u * u) ** 0.5 * (1 - 0.30 * (u * -sg) - 0.10 * u * u); v += [(0.040 * w * th * math.cos(b), 0.118 * w * u, 0.070 * w * op * th * math.sin(b)) for b in np.linspace(0, 2 * math.pi, nn, endpoint=False)]
        k.add(v, [(i * nn + j_, (i + 1) * nn + j_, (i + 1) * nn + (j_ + 1) % nn, i * nn + (j_ + 1) % nn) for i in range(mm) for j_ in range(nn)], C["black"], E_, smooth=True); gl_ = (E_.to_3x3().inverted() @ (H.to_3x3() @ G_)); a_, b_ = max(-0.5, min(0.5, 0.62 * gl_.y)), max(-0.45, min(0.45, 0.25 + 0.5 * gl_.z))
        if p["lid"] < 0.6:
            for da, db, rr in ((a_, b_, 0.021), (a_ - 0.20 * sg, b_ - 0.42, 0.010)): h_ = math.sqrt(max(0.05, 1 - da * da - db * db)); k.ball((0.004, rr * w, rr * w * op), C["glint"], E_ @ T(0.040 * w * h_ * (1 - 0.30 * (da * -sg)), 0.118 * w * da, 0.070 * w * op * db), 2, 0)
        k.ball((0.004, 0.007, 0.009), gd, X @ T(*on(sg * 9, 0.095, 0.002)), 1, 0)
    q = p["mouth"]; k.ball((0.014, 0.026 + 0.010 * q, 0.006 + 0.030 * q), C["mouth"], X @ T(*on(0, 0.030, 0.000)), 2, 0); k.H = H; return k


G3_ = Q.G3
GA = 0.42                                                           # size of the Martian: about 0.35 m high
MBASE = dict(gaze=(1, 0, 0), lean=(0, 0, 0), mouth=0.0, wide=0.0, lid=0.0, head=(0, 0, 0), L=(0.06, 0.17, 0.12), R=(0.06, -0.17, 0.12), **FOOT)
def stride(p, s, step=0.10, lift=0.05, swing=0.09):
    """legs and arms of somebody who has walked s metres (in his own size). Feet stay where they stand, then swing on"""
    out = dict(p)
    for sg, f, h in ((1, "fL", "L"), (-1, "fR", "R")):
        c = (s / (4 * step) + (0.0 if sg > 0 else 0.5)) % 1.0
        if c < 0.5: x, z = step - 4 * step * c, 0.0
        else: u = (c - 0.5) * 2; x, z = -step + 2 * step * soft(u), lift * math.sin(math.pi * u)
        out[f] = (0.03 + x, sg * 0.08, z); q = p[h]; out[h] = (q[0] - x / step * swing, q[1], q[2] + abs(x) / step * 0.02)
    out["up"] = p["up"] - 0.008 + 0.012 * math.cos(s / (2 * step) * 2 * math.pi + math.pi); return out


class Stage:
    """everything that is built inside `with` belongs together; show(True / False)"""
    def __enter__(s): s.old = set(bpy.data.objects); return s
    def __exit__(s, *a): s.ob = [q.name for q in set(bpy.data.objects) - s.old]
    def show(s, on):
        for n in s.ob:
            q = bpy.data.objects.get(n)
            if q is not None and q.type in ("MESH", "LIGHT"): q.hide_render = not on


# ------------------------------------------------------------------ what both shots share
NEAR_CAM = ((0.70, -1.48, 0.37), (0.20, -0.04, 0.35), 31.0)              # the angle of ea3_shot
SKYCOL = {MARS: (0.60, 0.36, 0.22), MOON: (0.012, 0.013, 0.016)}


def quick():
    """open air needs few bounces; places that are calm already get no more samples"""
    c = bpy.context.scene.cycles; c.max_bounces, c.diffuse_bounces, c.glossy_bounces, c.transmission_bounces = 4, 1, 2, 4; c.adaptive_min_samples = 5; c.denoising_prefilter = "FAST"


def tmap(*pts): a = np.array(pts, float); return lambda t: float(np.interp(t, a[:, 0], a[:, 1]))


def spread(t, a, b): u = lin((t - a) / (b - a)); return 0.05 * (math.exp(8.6 * u) - 1) if u < 1 else 1e4


class Throw:
    """the machine fires at the second t0; the way of the dart in the film's time: at(t) -> matrix; rope(t) -> points; path = pairs (second of the film, second of the flight)"""
    def __init__(s, mc, bow, t0, path):
        s.mc, s.b, e = mc, bow, mc.e; s.t0, s.t1 = t0, path[0][0]; s.m = tmap((t0 - 0.9, e["fire0"] - 0.05), (t0 - 0.10, e["release"] - 0.004), (t0, e["release"]), (s.t1, e["sep"]), (s.t1 + 0.4, e["sep"] + 0.05)); s.f = tmap(*path); s.end = path[-1][0]; s.last = path[-1][1]
        s.c0 = (mc.dart(e["sep"]) @ Vector((0.080, 0, 0))); s.a0 = -math.degrees(math.asin(max(-1, min(1, -(mc.dart(e["sep"]).to_3x3() @ Vector((-1, 0, 0))).z)))); print("leaves the rail at", s.c0[:], "angle", s.a0)
    def pos(s, t): p = s.b.at(s.f(t)); u = lin(s.f(t) / 0.06); return p + (np.array(s.c0) - s.b.at(0)) * (1 - u)
    def at(s, t):
        if t < s.t1: return s.mc.dart(s.m(t))
        q = s.f(t); M = dart_pose(s.pos(t), s.b.angle(q)); return s.mc.dart(s.mc.e["sep"]).lerp(M, soft(lin(q / 0.06))) if q < 0.06 else M
    def rope(s, t):
        r = s.mc.rope(s.m(t))
        if t < s.t1: return r
        q = s.f(t); lip = np.array(s.mc.rope(s.mc.e["sep"])[33]); tail = np.array(s.at(t) @ Vector((0.160, 0, 0))); n = 150; a = np.linspace(0, q, n); p = np.array([s.b.at(v) for v in a]); u = np.linspace(0, 1, n)[:, None]; p = p + (lip - p[0]) * (1 - u) ** 3 + (tail - p[-1]) * u ** 6; w = np.sin(np.pi * u[:, 0]) * min(q, 0.6) * 0.05
        p[:, 2] += w * np.sin(9 * u[:, 0] * 3.1 - 7 * q); p[:, 1] += w * np.cos(7 * u[:, 0] * 3.1 - 5 * q); return np.vstack([r[:33], p])
    def fallen(s, t, since, floor, g):
        """the rope after the landing: it sinks to the ground; g = where the dart is now (its tail holds the end)"""
        p = s.rope(s.end - 1e-4).copy(); k = lin((t - since) / 0.55) ** 2; q = p[33:]; lip = q[0, 2]; sway = 0.10 * np.sin(q[:, 0] * 1.7) * np.clip(q[:, 0] - 0.6, 0, 1)
        low = np.maximum(lip * np.clip(1 - (q[:, 0] - q[0, 0]) / 0.7, 0, 1) ** 2, 0.006 if floor is None else floor.z(q[:, 0], q[:, 1] + sway) + 0.012); q[:, 2] = q[:, 2] * (1 - k) + low * k; q[:, 1] += k * sway; q += (np.array(g @ Vector((0.160, 0, 0))) - q[-1]) * np.linspace(0, 1, len(q))[:, None] ** 6; return p


def bows(mk, which, n=64):
    for k in which:
        for j, q in enumerate(BOW[k].line(n)): mk["%s%02d" % (k, j)] = q


def metres(mk, m):
    for j in range(m + 1): mk["m%02d" % j] = (X0 + j, 0.0, 0.0)


class Exposure:
    def __init__(s, a, b): s.a, s.b = a, b
    def set(s, p): bpy.context.scene.view_settings.exposure = s.a + (s.b - s.a) * soft(p)


# ------------------------------------------------------------------ Mars
ROCK = (0.14, 0.37)                                                 # middle of the rock, seen from the place where the dart lands
def rock(x, y, name="bigrock"):
    v, f = E.ico(5, 21, 0.10, 0.92); q = E.obj(name, E.mesh(name, v * 0.215, f, Q.dust(True, True), smooth=0), "ENV"); q.data.shade_smooth(); q.location = (x, y, 0.085); return q


@shot("ma1_mars", ev=0.5, noise=0.05, spp=14)
def ma1_mars(o):
    full = bpy.context.scene.cycles.samples                          # the grass is slow: fewer samples while it is there
    CUT1, CUT2, FIRE, LAND_, CUT3 = 7.75, 10.0, 10.75, 14.1, 15.7; quick(); wv = Wave(); sky = Sky(EARTH, MARS); cam = E.camera(*NEAR_CAM, 9.0); cam.data.clip_start = 0.02; ex = Exposure(0.5, 0.45)
    with Stage() as s1:
        gr = Ground(EARTH, MARS, wv); f = gr.a; mars = gr.b; f.crumbs(30000, R=1.0, smax=0.011, stones=700, straws=500)
        keep = E.horizon, E.far_grass; E.horizon, E.far_grass = (lambda **k: None), (lambda *a: None)
        try: SH.meadow(f, clear=0.60, dense=1.7, film=True)
        finally: E.horizon, E.far_grass = keep
        O2.woods(h=11.0, haze=430.0, arc=(90, 60))
        for q in list(bpy.data.objects):
            if q.modifiers.get("scatter"): waved(q, wv, False, 0.9 if q.name.startswith("woods") else 0.45)
        dry(wv); dry(wv, "grass_dry"); mt = skin("marsrock", wv, MARS, MARS, True); mt = Q.dust(True, True); waved(stones("rocks_near", mars, mt, 1500, (-2.5, 3.5, -1.6, 4.0), 0.004, 0.06, 12), wv, True); waved(stones("rocks_far", mars, mt, 1500, (-6, 34, -14, 30), 0.03, 0.42, 13, 1.2, 0.9, -1.9), wv, True); rk = rock(X0 + 14 + ROCK[0], ROCK[1], "rockfar"); mc = Machine()
    with Stage() as s2:
        m2 = Land(MARS, seed=23, tracks=(), near=(0.9, 0.9)); b = Q.Moon.build(m2); b.name = "land2"; stones("rocks2", m2, Q.dust(True, True), 1100, (-3, 3, -1.2, 5), 0.003, 0.05, 31, 0.5); stones("rocks2far", m2, Q.dust(True, True), 260, (-14, 16, 3, 30), 0.03, 0.4, 32); rock(*ROCK); d2 = Q.dart_free(Matrix())
    ln = Lens(); fl2 = ground(m2, -1.2, 1.2, -0.7, 0.9, 0.006); fl1 = ground(mars, 0.3, 3.2, -1.0, -0.1, 0.008); th = Throw(mc, BOW["mars"], FIRE, [(FIRE + 0.22, 0.0), (FIRE + 0.75, 0.13), (FIRE + 1.35, 0.60), (LAND_ - 0.5, 1.97), (LAND_, BOW["mars"].T - 0.035)]); side = Side(low=0.30); ts = np.linspace(th.t1, LAND_, 200); wide = follow(ts, [th.pos(q)[0] for q in ts], [th.pos(q)[2] for q in ts], 1.75, 17.6)
    lx = X0 + 14; lz = float(mars.z(lx, 0.0)) + 0.0175; air = th.at(LAND_ - 1e-4)
    def far_at(t):
        """the dart in the wide view: flies, drops the last bit, one small hop, lies still"""
        if t < LAND_: return th.at(t)
        a = t - LAND_; hop = 0.030 * math.sin(math.pi * lin((a - 0.05) / 0.25)); return air.lerp(T(lx, 0, lz + hop) @ dart_pose((0, 0, 0), -3), lin(a / 0.05))
    tm = tmap((0, mc.e["fire0"] - 0.05), (1, mc.e["fire0"] - 0.05))
    view = path([(0.0, *NEAR_CAM[0], *NEAR_CAM[1], 31), (0.6, *NEAR_CAM[0], *NEAR_CAM[1], 31), (2.4, 0.90, -2.35, 0.86, 0.30, 0.2, 0.36, 30), (3.9, 1.02, -2.12, 0.46, 0.56, -0.05, 0.285, 32), (7.75, 0.98, -1.98, 0.40, 0.58, -0.05, 0.275, 33)])
    # ---- the Martian, first visit: his place, the way he looks (yaw, 180 = towards the machine), his pose
    him = Actor("alien", "martian"); K0 = MBASE; STOP = 0.98
    walk = path([(3.75, 1.92), (4.1, 1.78), (5.25, STOP + 0.03), (5.45, STOP), (6.9, STOP), (7.05, STOP - 0.05), (7.22, STOP + 0.10), (7.75, STOP + 1.7)]); yaw = path([(0, 200), (5.05, 200), (5.35, 208), (5.7, 208), (5.95, 216), (6.55, 216), (6.75, 202), (6.95, 200), (7.18, 372), (8, 372)])
    act = Keys([(3.75, dict(head=(0, 4, 6), gaze=(1, 0.2, -0.1), lean=(0, 5, 0))), (4.6, dict(head=(0, -6, -14), gaze=(1, -0.2, 0.2))), (5.05, dict(head=(0, 4, 0), gaze=(1, 0, 0), lean=(0, 6, 0))), (5.30, dict(lean=(0, -13, 0), head=(0, -5, 0), wide=1.0, mouth=0.75, up=0.02, L=(0.06, 0.31, 0.50), R=(0.06, -0.31, 0.50)), pop), (5.78, dict(gaze=(1, 0.9, 0.0))), (6.02, dict(head=(0, 2, 56), lean=(0, -6, 6), gaze=(1, 0.1, 0.0), mouth=0.45), pop), (6.55, dict(head=(0, 2, 56), lean=(0, -5, 6), mouth=0.30, L=(0.02, 0.27, 0.30), R=(0.02, -0.27, 0.30))), (6.75, dict(head=(0, 0, 0), gaze=(1, 0, 0), mouth=0.6), pop), (6.95, dict(up=-0.06, lean=(0, 16, 0), L=(0.14, 0.20, 0.22), R=(0.14, -0.20, 0.22), mouth=1.0), brake), (7.2, dict(up=0.03, lean=(0, 24, 0), head=(0, -14, 0), L=(0.05, 0.36, 0.52), R=(0.05, -0.36, 0.52)))], MBASE)
    way = np.array([walk(q)[0] for q in np.arange(0, 8, 1 / 96)]); gone = np.r_[0, np.cumsum(np.abs(np.diff(way)))] / GA; step = lambda t: float(np.interp(t, np.arange(0, 8, 1 / 96), gone)); SY = -0.42
    run = [Grit("run%d" % j, (STOP + 0.02 + 0.02 * j + x, SY, 0.012), (-0.7, 0, 0.7), 1.0, 0.45, 260, 3.71, t_, 0.05, "#a9704c", (0.0018, 0.007), 40 + j, fl1, 0.03, 0.8) for j, (t_, x) in enumerate(((7.10, 0.0), (7.22, 0.10), (7.32, 0.25), (7.42, 0.52), (7.52, 0.85)))]
    # ---- behind the rock (stage 2)
    BX, BY = ROCK[0] + 0.02, ROCK[1] + 0.27; rise = Keys([(7.7, dict(gaze=(1, 0, 0))), (8.95, dict(head=(0, 0, -30), gaze=(1, -0.2, 0.1), wide=0.6)), (9.4, dict(head=(0, 2, -32), gaze=(1, -0.6, 0.05))), (9.62, dict(head=(0, 2, 18), gaze=(1, 0.3, 0.0)), pop), (15.6, dict(head=(0, 6, -10), gaze=(1, -0.1, -0.5), wide=0.8, mouth=0.4)), (16.4, dict(head=(0, 12, -4), wide=1.0)), (16.7, dict(head=(0, 12, 16), wide=0.6))], MBASE)
    low = path([(7.7, -0.34), (8.70, -0.34), (9.05, -0.055), (9.40, -0.002), (9.98, -0.010), (10.0, -0.02), (15.7, -0.02), (16.05, 0.022), (16.75, 0.022), (17.0, 0.0), (30, 0)])
    slide = [Grit("skid%d" % j, (BX - 0.20 + 0.08 * j, BY - 0.02, 0.02), (0.6, -0.2, 0.8), 1.0, 0.45, 260, 3.71, 8.02 + 0.06 * j, 0.10, "#a9704c", (0.0015, 0.0055), 60 + j, fl2, 0.05, 0.7) for j in range(3)]
    dash = path([(7.75, -1.25, 0.30), (8.08, BX - 0.12, BY + 0.02), (8.16, BX, BY), (20, BX, BY)])
    # ---- he comes out, one finger, gone
    TX, TY = 0.200, 0.072; out = path([(16.85, BX, BY), (17.25, 0.42, 0.52), (17.70, 0.43, 0.32), (18.25, TX + 0.06, TY + 0.05), (18.45, TX, TY), (19.42, TX, TY), (19.62, TX + 0.10, TY - 0.02), (19.80, TX + 0.45, -0.03), (20.1, 2.3, -0.12)]); oyaw = path([(16.85, -20), (17.1, -55), (17.5, -95), (17.95, -125), (18.35, -147), (19.40, -147), (19.62, 4), (21, 4)])
    och = Keys([(16.85, dict(head=(0, 10, 10), wide=0.6, mouth=0.2, L=(0.10, 0.12, 0.24), R=(0.10, -0.12, 0.24))), (17.6, dict(head=(0, 12, -36), gaze=(1, -0.3, -0.4), lean=(0, 6, 0))), (18.45, dict(head=(0, 16, 0), gaze=(1, 0, -0.4), lean=(0, 14, 0))), (18.62, dict(head=(0, 0, 40), gaze=(1, 0.3, 0), mouth=0.0, wide=0.3)), (18.86, dict(head=(0, 10, 0), gaze=(1, 0, -0.4), lean=(0, 24, 0), wide=0.7, point=1.0, R=(0.27, -0.04, 0.24), L=(0.17, 0.07, 0.32))), (19.06, dict(lean=(0, 34, 0), head=(0, 0, 0), R=(0.205, -0.02, 0.135))), (19.24, dict(wide=0.8, mouth=0.1)), (19.32, dict(lean=(0, -16, 0), head=(0, -8, 0), wide=1.0, mouth=1.0, up=0.0, point=0.0, L=(-0.02, 0.33, 0.55), R=(-0.02, -0.33, 0.55)), brake), (19.60, dict(lean=(0, 26, 0), head=(0, -14, 0)))], MBASE)
    TW = 19.22; hop = lambda t: 0.055 * math.sin(math.pi * lin((t - TW - 0.03) / 0.34))              # he jumps
    oway = np.array([out(q) for q in np.arange(16.8, 21, 1 / 96)]); ogone = np.r_[0, np.cumsum(np.linalg.norm(np.diff(oway, axis=0), axis=1))] / GA; ostep = lambda t: float(np.interp(t, np.arange(16.8, 21, 1 / 96), ogone))
    flee = [Grit("flee%d" % j, (TX + x, TY - 0.03, 0.012), (-0.7, -0.1, 0.7), 1.0, 0.45, 420, 3.71, t_, 0.06, "#a9704c", (0.0014, 0.0060), 80 + j, fl2, 0.03, 0.8) for j, (t_, x) in enumerate(((19.60, 0.06), (19.70, 0.18), (19.80, 0.42)))]
    puff = [Grit("puff", (0.05, 0.0, 0.02), (0.35, 0, 0.9), 1.15, 0.55, 700, 3.71, LAND_ + 1.05, 0.08, "#a9704c", (0.0012, 0.005), 90, fl2, 0.03, 0.25)]; zg = lambda x, y: float(fl2(x, y)); zd = zg(0, 0) + 0.0165
    tail2 = lambda t: d2at(t) @ Vector((0.160, 0, 0)); lay = [(-0.10 - 0.16 * j, 0.05 * math.sin(j * 0.9) * min(1, j / 3) + 0.012 * j) for j in range(1, 20)]
    def d2at(t): a = t - TW; k = math.exp(-7 * a) * math.sin(38 * a) if 0 < a < 0.7 else 0; return T(0, 0, zd + (0.020 * math.sin(math.pi * lin(a / 0.16)) if 0 < a < 0.16 else 0)) @ R("Z", -7 + 7 * k) @ R("X", 13 * k) @ dart_pose((0, 0, 0), -3)
    cam2 = path([(7.7, 0.02, -1.62, 0.40, 0.06, 0.30, 0.175, 40), (10.0, 0.05, -1.42, 0.37, 0.09, 0.30, 0.19, 42), (10.1, -0.06, -1.30, 0.34, 0.10, 0.12, 0.185, 38), (15.6, -0.06, -1.30, 0.34, 0.10, 0.12, 0.185, 38), (17.7, 0.0, -1.24, 0.31, 0.13, 0.08, 0.182, 38), (18.75, 0.07, -0.98, 0.24, 0.125, 0.04, 0.170, 38), (19.25, 0.07, -0.96, 0.24, 0.125, 0.04, 0.190, 37), (19.75, 0.06, -1.06, 0.25, 0.15, 0.05, 0.195, 37), (21.0, 0.03, -1.10, 0.25, 0.12, 0.05, 0.165, 38)])
    def fr(i):
        t = i / FPS; bpy.context.scene.cycles.samples = min(full, 9) if t < 3.4 else full; two = CUT1 <= t < CUT2 or t >= CUT3; r = spread(t, 0.7, 3.6); wv.set(r if not two else 1e4); p = up(t, 2.45, 3.75, lin); sky.set(p); ex.set(up(t, 0.8, 3.5)); s1.show(not two); s2.show(two); ln.show(False); cam.data.dof.use_dof = True; cam.data.shift_y = 0.0
        for q in run + slide + flee + puff: drop(q.name)
        if not two:
            gr.set(r); mc.at(th.m(t)); moving(mc.d.root, i, far_at)
            if t < CUT1:
                a = view(t); put(cam, a[:3], a[3:6], a[6], 9.0, (0.35, -0.2, 0.3)); him.hide()
                if t >= 3.75:
                    q = blink(act(t), t, (4.35, 6.38)) if False else act(t); q["lid"] = max([0.0] + [1 - abs(t - w) / 0.08 for w in (4.42, 6.32) if abs(t - w) < 0.08]); q = stride(q, step(t)) if t < 5.4 or t > 7.05 else q; x = walk(t)[0]; mart(him, q, T(x, SY, float(fl1(x, SY)) + 0.001) @ R("Z", yaw(t)[0]) @ S(GA))
                for q in run: q.set(t)
            else:
                W = wide(t); side.set(cam, W, up(t, FIRE - 0.10, FIRE + 0.65), NEAR_CAM); peek = dict(MBASE, head=(0, 0, -30), wide=0.7); mart(him, peek, T(X0 + 14 + BX, BY, -0.01) @ R("Z", -140) @ S(GA)); g = up(t, th.t1 + 1.20, th.t1 + 1.5, pop) * (1 - up(t, LAND_ - 0.95, LAND_ - 0.65))
                if g > 0.02: x, y, _ = seen_now(cam, th.pos(t)); ln.set(cam, (min(x, 0.90) - 0.02, min(y + 0.20, 0.57)), BOW["mars"].angle(th.f(t)), 0.066 * g, SKYCOL[MARS])
            thin("rope", th.rope(t) if t < LAND_ else th.fallen(t, LAND_, mars, far_at(t)), cam)
        else:
            a = cam2(t); put(cam, a[:3], a[3:6], a[6], 8.0, (0.12, 0.10 if t > 17.4 else 0.35, 0.2)); drop("rope"); vis = t >= CUT3
            for q in d2.root.children_recursive: q.hide_render = not vis
            if vis:
                a = t - TW; k = math.exp(-5 * a) * abs(math.sin(24 * a)) if 0 < a < 0.8 else 0; d2.pose(leg=26 * k, augL=-220 * soft(a / 0.5), augR=220 * soft(a / 0.5)); d2.root.parent.matrix_basis = d2at(t); tl = tail2(t); thin("rope", [tl, tl + Vector((-0.02, 0.0, -0.004))] + [(x, y, zg(x, y) + 0.0012) for x, y in smooth(lay)], cam, 2.2)
                for q in puff + flee: q.set(t)
            else:
                for q in slide: q.set(t)
            if t < 16.85:
                x, y = dash(t) if t < 9 else (BX, BY); q = rise(t); q["lid"] = max([0.0] + [1 - abs(t - w) / 0.08 for w in (9.80, 16.12, 16.55) if abs(t - w) < 0.08])
                if t < 8.18: q = stride(dict(q, lean=(0, 26, 0), head=(0, -14, 0), wide=1, mouth=1, L=(0.05, 0.36, 0.5), R=(0.05, -0.36, 0.5)), (t - 7) * 3.8 / GA); mart(him, q, T(x, y, zg(x, y)) @ R("Z", 12) @ S(GA))
                else: mart(him, q, T(x, y, (zg(BX, BY) + low(t)[0]) if t > 8.7 else -0.34 * brake((t - 8.16) / 0.12)) @ R("Z", -90 if t > 8.6 else 0) @ S(GA))
            elif t < 20.1:
                x, y = out(t); q = och(t); q = stride(q, ostep(t), 0.09 if t < 19 else 0.12) if t < 18.4 or t > 19.62 else q; k = up(t, 18.86, 19.10) * (1 - up(t, 19.24, 19.30))
                if k:                                                       # the finger really meets the soft nose
                    Rm = T(x, y, zg(x, y)) @ R("Z", oyaw(t)[0]) @ S(GA); tp = Rm.inverted() @ (d2at(t) @ Vector((0.001, 0.0, -0.002))); sh = T(0, 0, 0.20 + q["up"]) @ R("Y", q["lean"][1]) @ Vector((0, -0.10, 0.20)); h = tp - (tp - sh).normalized() * 0.135; q["R"] = tuple(u + (v - u) * k for u, v in zip(q["R"], h))
                q["lid"] = max([0.0] + [1 - abs(t - w) / 0.08 for w in (18.14, 18.72) if abs(t - w) < 0.08]); mart(him, q, T(x, y, zg(min(x, 1.1), y) + hop(t)) @ R("Z", oyaw(t)[0]) @ S(GA))
            else: him.hide()
    def marks(i):
        t = i / FPS; m = dict(rover=(0.0, -0.1, 0.0), rovertop=(0.15, 0, 0.75), dart=(0, 0, 0.0))
        if FIRE <= t < CUT3: bows(m, ("earth", "mars")); metres(m, 14); m["dart"] = tuple(th.pos(t))
        return m
    fr.marks = marks; return fr


def mart(a, pose, root):
    drop(a.name); a.root, a.pose = root, pose; a.k = martian(pose, root, a.name)


def smooth(p, k=6):
    p = np.array(p, float); u = np.arange(len(p)); v = np.linspace(0, len(p) - 1, (len(p) - 1) * k + 1); w = path([(q, *c) for q, c in zip(u, p)]); return [tuple(w(q)) for q in v]


def seen_now(cam, p): bpy.context.view_layer.update(); return seen(cam, p)


# ------------------------------------------------------------------ the Moon
def stars(c, t, n=5, r=0.13, s=1.0, sp=1.5):
    """little stars that go round the point c"""
    st = mat("star", "#ffd23f", 0.5, emit=0.8, vary=0, bevel=0)
    for i in range(6): drop("star%d" % i)
    for i in range(n):
        a = 2 * math.pi * (i / n) + sp * t * 2; z = s * (0.030 if i % 2 else 0.024); p = (c[0] + r * math.cos(a), c[1] + r * 0.8 * math.sin(a), c[2] + 0.022 * math.sin(a * 2 + i)); k = Kit("star%d" % i, T(*p) @ R("Z", 25 * math.sin(t * 3 + i)) @ R("X", 90) @ R("Z", 60 * t + 30 * i)); k.prism([((z if j % 2 == 0 else z * 0.45) * math.cos(math.pi * j / 5 + math.pi / 2), (z if j % 2 == 0 else z * 0.45) * math.sin(math.pi * j / 5 + math.pi / 2)) for j in range(10)], 0.008, st)


@shot("mo5_far", ev=0.3, noise=0.05, spp=14)
def mo5_far(o):
    FIRE, CUT, HIT, DOWN = 4.25, 9.4, 17.2, 19.55; quick(); wv = Wave(); sky = Sky(MARS, MOON); cam = E.camera(*NEAR_CAM, 9.0); cam.data.clip_start = 0.02; ex = Exposure(0.45, 0.15); bm = BOW["moon"]
    with Stage() as s1:
        gr = Ground(MARS, MOON, wv); red, grey = gr.a, gr.b; mr, mg = Q.dust(True, True), Q.dust(False, True); waved(stones("rocks_near", red, mr, 1500, (-2.5, 3.5, -1.6, 4.0), 0.004, 0.06, 12), wv, False); waved(stones("rocks_far", red, mr, 1500, (-6, 34, -14, 30), 0.03, 0.42, 13, 1.2, 0.9, -1.9), wv, False)
        waved(stones("rocks_near2", grey, mg, 1300, (-2.5, 3.5, -1.6, 4.0), 0.003, 0.055, 22), wv, True); waved(stones("rocks_far2", grey, mg, 1500, (-6, 40, -20, 34), 0.03, 0.45, 25, 1.2, 0.9, -1.9), wv, True); mc = Machine()
    with Stage() as s2:
        m2 = Land(MOON, seed=9, tracks=(), near=(1.0, 0.9), craters=[(1.5, 2.2, 0.6, 0.12), (-0.8, 1.6, 0.35, 0.07), (-0.35, -0.85, 0.17, 0.03), (-3.5, 5.0, 1.4, 0.26), (4.5, 7.0, 2.0, 0.35), (0.0, 13.0, 3.0, 0.5)]); b = Q.Moon.build(m2); b.name = "land2"; stones("rocks2", m2, mg, 1000, (-3, 3, -1.2, 5), 0.003, 0.05, 8, 0.8); stones("rocks2far", m2, mg, 260, (-14, 16, 3, 30), 0.03, 0.4, 32); d2 = Q.dart_free(Matrix())
    ln = Lens(); fl = ground(m2, -1.4, 1.4, -0.8, 0.8, 0.006); zf = lambda x, y: float(fl(x, y)); th = Throw(mc, bm, FIRE, [(FIRE + 0.22, 0.0), (FIRE + 0.75, 0.13), (FIRE + 1.35, 0.62), (CUT, bm.T * 0.76)]); side = Side(low=0.27); ts = np.linspace(th.t1, CUT, 200); wide = follow(ts, [th.pos(q)[0] * (1 + 0.42 * soft((q - FIRE - 1.2) / 2.2)) for q in ts], [th.pos(q)[2] for q in ts], 1.75, 38.5, room=0.115, low=0.27)
    # ---- the man
    him = Actor("astronaut", "him"); YAW = 215; A0 = (0.10, 0.0); root = lambda t: T(A0[0], A0[1], zf(*A0) - 0.003) @ R("Z", YAW) @ S(G3_)
    LIE = dict(hip=(-0.40, 0, 0.40), lean=(0, -86, 0), head=(0, -2, 38), gaze=(1, 0, 0), fL=(0, 0.17, 0), fR=(0, -0.17, 0), kL=(0.3, 0.2, 1), kR=(0.3, -0.2, 1), L=(-0.74, 0.52, 0.12), R=(-0.74, -0.52, 0.12), eL=(0, 1, 0), eR=(0, -1, 0), helmet=True, lid=0.55, brow=0, mouth=0.0)
    SIT = dict(hip=(-0.40, 0, 0.17), lean=(0, -4, 0), L=(-0.44, 0.46, 0.20), R=(-0.44, -0.46, 0.20)); STAND = dict(hip=(0, 0, 0.47), lean=(0, 0, 0), head=(0, 0, 18), kL=(1, 0.15, 0), kR=(1, -0.15, 0)); HIPS = dict(L=(0.03, 0.40, 0.45), R=(0.03, -0.40, 0.45), eL=(-0.5, 1, 0.1), eR=(-0.5, -1, 0.1))
    ky = [(9.4, LIE), (9.95, dict(lid=0.95)), (10.2, dict(lid=0.10, gaze=(1, 0.25, 0.1), brow=8), pop), (10.55, dict(gaze=(1, -0.3, 0.0))), (10.75, dict(head=(0, 14, 24), gaze=(1, 0, -0.1), lean=(0, -80, 0))), (11.45, dict(SIT, lean=(0, 10, 0), head=(0, 6, 18), hip=(-0.40, 0, 0.17), brow=2)), (11.75, dict(lean=(0, -4, 0), head=(0, -2, 20))), (12.0, dict(R=(-0.30, -0.43, 0.94), eR=(0, -1, -0.4), head=(0, 4, 30), gaze=(1, 0.5, 0.25), brow=-6)), (13.05, dict(R=(-0.30, -0.43, 0.94), head=(0, 4, 4), gaze=(1, -0.5, 0.25))),
          (13.35, dict(R=(-0.05, -0.30, 0.36), L=(-0.05, 0.30, 0.36), head=(0, 0, 14), gaze=(1, 0, 0), lean=(0, 24, 0), hip=(-0.36, 0, 0.19))), (13.75, dict(hip=(-0.13, 0, 0.27), lean=(0, 42, 0), head=(0, -20, 0), L=(0.20, 0.20, 0.42), R=(0.20, -0.20, 0.42))), (14.35, dict(STAND, L=(0.10, 0.44, 0.60), R=(0.10, -0.44, 0.60), hip=(0, 0, 0.485)), pop), (14.6, dict(lean=(0, 12, 0), head=(0, 18, 16), gaze=(1, 0, -0.35), hip=(-0.02, 0, 0.46), L=(0.16, 0.34, 0.45), R=(0.16, -0.34, 0.45))), (15.75, dict(lean=(0, 12, 0))),
          (16.1, dict(HIPS, lean=(0, -6, 0), head=(0, -8, 26), gaze=(1, 0, 0.05), hip=(0, 0, 0.475), brow=-12, mouth=0.25, lid=0.30)), (16.55, dict(lean=(0, -8, 0), head=(0, -11, 28), gaze=(1, -0.1, 0.05))), (16.86, dict(lean=(0, -7, 0), head=(0, -10, 24), gaze=(1, -0.7, 0.28))), (16.98, dict(head=(0, -9, -14), gaze=(1, -0.1, 0.12), wide=1.0, lid=0.0, brow=26, browz=0.03, mouth=0.9, L=(0.10, 0.52, 0.72), R=(0.10, -0.52, 0.72), eL=(0, 1, -0.6), eR=(0, -1, -0.6)), pop), (HIT, dict(lean=(0, -8, 0))),
          (HIT + 0.09, dict(lean=(0, -20, 0), head=(0, -24, -14), gaze=(1, 0.02, 0.05), cross=0.17, hip=(-0.03, 0, 0.47), L=(0.22, 0.54, 0.90), R=(0.22, -0.54, 0.96), mouth=0.6), brake), (HIT + 0.55, dict(lean=(0, -11, 4), head=(0, 6, 22), L=(0.05, 0.60, 0.62), R=(0.08, -0.60, 0.72), lid=0.35, mouth=0.25, brow=6)), (HIT + 0.95, dict(lean=(0, -17, -4), head=(0, -8, 30), lid=0.5, L=(0.10, 0.60, 0.80), R=(0.05, -0.60, 0.62))),
          (DOWN, dict(LIE, head=(0, -6, 38), lid=0.5, mouth=0.3, brow=4, wide=0.0, cross=0.17, fL=(0.0, 0.17, 0.16), fR=(0.0, -0.17, 0.22), L=(-0.70, 0.60, 0.28), R=(-0.70, -0.60, 0.28)), rush), (DOWN + 0.22, dict(hip=(-0.40, 0, 0.425), lean=(0, -83, 0), head=(0, 4, 40), fL=(0.0, 0.17, 0.08), fR=(0.0, -0.17, 0.12)), brake), (DOWN + 0.62, dict(LIE, cross=0.17, lid=0.38, mouth=0.2)), (21.3, dict()), (21.75, dict(R=(-0.72, -0.34, 0.80), eR=(0, -1, 0.3))), (22.25, dict(R=(-0.70, -0.36, 0.82))), (22.6, dict(R=(-0.74, -0.52, 0.12), lid=0.95), rush)]
    keys = Keys(ky, dict(helmet=True))
    def pose(t):
        p = dict(keys(t)); b = math.sin(t * 2.6); q = max(0.0, 1 - abs(t - HIT - 0.4) / 0.9)
        if t < HIT: p["hip"] = (p["hip"][0], p["hip"][1], p["hip"][2] + 0.004 * b); p["lean"] = (p["lean"][0] + 0.6 * math.sin(t * 1.7), p["lean"][1] + 0.7 * b, p["lean"][2])
        s = up(t, 11.95, 12.1) * (1 - up(t, 12.95, 13.1)); w = math.sin((t - 12.0) * 2 * math.pi * 3.1); p["R"] = (p["R"][0] + 0.06 * s * w, p["R"][1], p["R"][2] + 0.05 * s * w)
        for sg, n, t0 in ((1, "L", 14.62), (-1, "R", 14.76)):                      # pats his legs and his front clean
            for j in range(4):
                a = (t - t0 - 0.28 * j) / 0.26
                if 0 < a < 1: k = math.sin(math.pi * a); tg = ((0.17, sg * 0.24, 0.30), (0.33, sg * 0.14, 0.66))[j % 2]; p[n] = tuple(u + (v - u) * k for u, v in zip(p[n], tg))
        return blink(p, t, (11.0, 12.45, 13.6, 14.45, 16.32))
    q = pose(HIT); him.set(q, root(HIT)); C_ = root(HIT) @ him.k.H @ Vector((0, 0, 0.265)); IN = -31.0; di = Vector((math.cos(math.radians(IN)), 0, math.sin(math.radians(IN)))); aim = (-di + Vector((0, -0.22, 0))).normalized(); NOSE = C_ + aim * 0.374 * G3_; him.hide(); print("nose meets the visor at", NOSE[:])
    MID = NOSE - di * 0.080; VIN = 3.3; GM = 1.62; v1 = Vector((-0.235, -0.13, 0.42)); zr = 0.0165; land = lambda: 0
    ta = (v1.z + math.sqrt(v1.z ** 2 + 2 * GM * (MID.z - zf(MID.x - 0.4, -0.1) - zr))) / GM; P1 = MID + v1 * ta; P1.z = zf(P1.x, P1.y) + zr; print("dart falls for", ta, "to", P1[:])
    def dart2(t):
        a = t - HIT
        if a < 0: return dart_pose(MID + di * VIN * a - Vector((0, 0, GM * a * a / 2)), IN)
        if a < 0.06: return dart_pose(MID + di * 0.012 * math.sin(math.pi * a / 0.06), IN)
        b = a - 0.06
        if b < ta: p = MID + v1 * b - Vector((0, 0, GM * b * b / 2)); return T(*p) @ R("Z", 25 * b / ta) @ R("Y", 180 - (IN + (360 + 28) * b / ta)) @ R("X", 180) @ T(-0.080, 0, 0)
        c = min((b - ta) / 0.45, 1); h = 0.028 * math.sin(math.pi * c) * (1 - 0.2 * c); return T(P1.x - 0.05 * brake(c), P1.y - 0.01 * c, P1.z + h) @ R("Z", 25 + 8 * soft(c)) @ R("Y", 180 - (-3 + 5 * math.sin(math.pi * c))) @ R("X", 180) @ T(-0.080, 0, 0)
    TR0 = HIT - 0.6; tail = lambda t: np.array(dart2(t) @ Vector((0.160, 0, 0))); t0 = tail(TR0); back = np.array(-di); st = [t0 + back * 2.2 * u for u in np.linspace(0, 1, 60)]; far0 = tail(HIT) + back * 2.2
    def ends(t):
        q = t + TR0; a = max(q - HIT, 0)
        if q < HIT: return tail(q), tail(q) + back * 2.2
        z = max(far0[2] + 0.1 * a - GM * a * a / 2, 0.01); return tail(q), np.array([far0[0], far0[1], z])
    rp = A_.Rope(st, 2.25, ends, 23 - TR0, GM, fl, 0.0, r=0.0014, n=60, stiff=0.10)
    grit = [Grit("pat%d" % j, tuple(root(0) @ Vector(q)), (-0.75, -0.55, 0.35), 0.34, 0.6, 90, GM, t_, 0.04, "#a19d97", (0.0010, 0.0030), 20 + j, fl, 0.012) for j, (t_, q) in enumerate(((14.75, (0.17, 0.24, 0.36)), (14.89, (0.17, -0.24, 0.36)), (15.03, (0.34, 0.14, 0.68)), (15.17, (0.34, -0.14, 0.68)), (15.31, (0.17, 0.24, 0.36)), (15.45, (0.17, -0.24, 0.36))))]
    w0 = root(0) @ Vector((-0.75, 0, 0.0)); w1 = root(0) @ Vector((-1.15, 0, 0.0)); grit += [Grit("fall%d" % j, (q.x, q.y, zf(q.x, q.y) + 0.004), (dx, dy, 0.55), 0.62, 0.50, 420, GM, DOWN - 0.03 + 0.02 * j, 0.06, "#8f8b85", (0.0012, 0.0048), 50 + j, fl, 0.05) for j, (q, dx, dy) in enumerate(((w0, 0.2, -0.9), (w1, 0.8, -0.3), (w0, -0.5, -0.7), (w1, 0.3, 0.8)))]; grit += [Grit("dartdust", (P1.x, P1.y, zf(P1.x, P1.y)), (0, 0, 1), 0.33, 0.7, 160, GM, HIT + 0.06 + ta, 0.03, "#8f8b85", (0.001, 0.003), 70, fl, 0.05), Grit("rise", tuple(root(0) @ Vector((-0.45, -0.2, 0.05))), (0, -0.5, 0.5), 0.3, 0.6, 140, GM, 13.45, 0.1, "#8f8b85", (0.001, 0.003), 71, fl, 0.05)]
    cam2 = path([(9.4, -0.05, -1.72, 0.44, 0.20, 0.0, 0.165, 48), (11.0, -0.06, -1.72, 0.40, 0.18, 0.0, 0.185, 48), (13.9, -0.10, -1.78, 0.36, 0.04, 0.0, 0.250, 48), (17.0, -0.12, -1.66, 0.36, -0.03, 0, 0.275, 47), (18.3, -0.10, -1.70, 0.37, 0.02, 0, 0.255, 46), (19.8, -0.06, -1.66, 0.42, 0.12, 0, 0.185, 46), (23.0, -0.04, -1.55, 0.44, 0.12, 0, 0.185, 46)])
    lying = Actor("astronaut", "afar")
    view = path([(0.0, *NEAR_CAM[0], *NEAR_CAM[1], 31), (0.4, *NEAR_CAM[0], *NEAR_CAM[1], 31), (2.0, 0.90, -2.35, 0.80, 0.28, 0.2, 0.37, 30), (3.6, *NEAR_CAM[0], *NEAR_CAM[1], 31), (5.0, *NEAR_CAM[0], *NEAR_CAM[1], 31)])
    def fr(i):
        t = i / FPS; two = t >= CUT; r = spread(t, 0.45, 3.0); wv.set(r if not two else 1e4); p = up(t, 1.95, 3.1, lin); sky.set(p, -58.0 if two else 0.0); ex.set(up(t, 0.6, 3.0)); s1.show(not two); s2.show(two); ln.show(False); cam.data.dof.use_dof = True; cam.data.shift_y = 0.0
        for q in grit: drop(q.name)
        for j in range(6): drop("star%d" % j)
        if not two:
            gr.set(r); mc.at(th.m(t)); moving(mc.d.root, i, th.at); him.hide(); a = view(t); W = wide(t); side.set(cam, W, up(t, FIRE - 0.10, FIRE + 0.65), (tuple(a[:3]), tuple(a[3:6]), a[6])); g = up(t, th.t1 + 0.55, th.t1 + 0.9, pop)
            if t < FIRE - 0.1: cam.data.dof.focus_distance = (Vector((0.1, -0.1, 0.35)) - cam.location).length
            if t > FIRE + 1: him.set(dict(LIE), T(X0 + 31.4 + A0[0], 0, float(grey.z(X0 + 31.5, 0.0))) @ R("Z", YAW) @ S(G3_))
            if g > 0.02: x, y, _ = seen_now(cam, th.pos(t)); ln.set(cam, (x - 0.075 - 0.055 * up(t, 7.6, 9.2), max(y - 0.20, 0.135)), bm.angle(th.f(t)), 0.066 * g, SKYCOL[MOON])
            thin("rope", th.rope(t), cam)
        else:
            a = cam2(t); put(cam, a[:3], a[3:6], a[6], 9.0, (0.05, -0.05, 0.3)); him.set(pose(t), root(t)); moving(d2.root.parent, i, dart2); vis = t > HIT - 0.55
            for q in d2.root.children_recursive: q.hide_render = not vis
            drop("rope")
            if vis: thin("rope", rp.at(max(t - TR0, 0)), cam, 2.4)
            for q in grit:
                if t >= q.t.min(): q.set(t)
            if t >= HIT: H = him.root @ him.k.H @ Vector((0, 0, 0.265)); a = t - HIT; u = up(t, HIT + 0.4, HIT + 1.0); stars((H.x, H.y - 0.02, H.z + 0.10 + 0.06 * u), a, 5, 0.06 + 0.075 * brake(a / 0.3), pop(a / 0.25) if a < 0.25 else 1.0, 0.75)
    def marks(i):
        t = i / FPS; m = dict(rover=(0.0, -0.1, 0.0), rovertop=(0.15, 0, 0.75))
        if FIRE <= t < CUT: bows(m, ("earth", "mars", "moon")); metres(m, 32); m["dart"] = tuple(th.pos(t))
        return m
    fr.marks = marks; return fr
