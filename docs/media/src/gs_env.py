"""Surroundings: a dark studio, and a field with loam, stones, grass and a low sun. All made here, no picture files."""
import bpy, math
import numpy as np
from mathutils import Matrix, Vector
import gs_mats as G
from gs_mats import N, srgb, M
from gs_models import mesh, obj, coll, MM


def look_at(o, target, roll=0.0):
    d = Vector(target) - o.location; o.rotation_mode = "QUATERNION"; o.rotation_quaternion = d.to_track_quat("-Z", "Y") @ Matrix.Rotation(math.radians(roll), 4, "Z").to_quaternion()


def camera(loc, target, lens=70, fstop=None, focus=None, roll=0.0, shift=(0, 0)):
    c = bpy.data.cameras.new("cam"); o = bpy.data.objects.new("cam", c); bpy.context.scene.collection.objects.link(o); o.location = loc; look_at(o, target, roll); c.lens = lens; c.sensor_width = 36.0; c.clip_start = 0.005; c.clip_end = 5000; c.shift_x, c.shift_y = shift
    if fstop: c.dof.use_dof = True; c.dof.aperture_fstop = fstop; c.dof.focus_distance = (Vector(focus if focus is not None else target) - o.location).length; c.dof.aperture_blades = 9
    bpy.context.scene.camera = o; return o


def area(name, loc, target, size, power, col=(1, 1, 1), spread=180, cam=False):
    l = bpy.data.lights.new(name, "AREA"); l.shape = "RECTANGLE"; l.size, l.size_y = size if isinstance(size, tuple) else (size, size); l.energy = power; l.color = col; l.spread = math.radians(spread); o = bpy.data.objects.new(name, l); bpy.context.scene.collection.objects.link(o); o.location = loc; look_at(o, target); o.visible_camera = cam; return o


def world(col=(0.01, 0.011, 0.013), strength=1.0):
    w = bpy.data.worlds.new("w"); bpy.context.scene.world = w
    try: w.use_nodes = True
    except Exception: pass
    nt = w.node_tree; bg = [n for n in nt.nodes if n.type == "BACKGROUND"]; bg = bg[0] if bg else nt.nodes.new("ShaderNodeBackground"); out = [n for n in nt.nodes if n.type == "OUTPUT_WORLD"]; out = out[0] if out else nt.nodes.new("ShaderNodeOutputWorld"); nt.links.new(bg.outputs[0], out.inputs[0])
    bg.inputs[0].default_value = (*col, 1); bg.inputs[1].default_value = strength; return w, nt, bg


# ---------------------------------------------------------------------------------------------- studio
def studio(floor_z=0.0, scale=1.0, dark=True, floor=True, centre=(0, 0, 0), key=1.0, rim=1.0, glow=1.0, warm=(1.0, 0.93, 0.84), cool=(0.72, 0.85, 1.0)):
    """dark table that mirrors a little, a big soft light above, two strips behind for the edge light. scale: size of the thing in metres / 0.16"""
    k = scale; c = Vector(centre); world((0.006, 0.0066, 0.008) if dark else (0.6, 0.62, 0.65), 1.0)
    if floor:
        n = N("floor"); p = n.obj(); g = n.noise(p, 60.0 / k, 4.0, 0.6); b = n.noise(p, 3.0 / k, 3.0, 0.6)
        r = n.add(0.36, n.add(n.mul(n.sub(g, 0.5), 0.20), n.mul(n.sub(b, 0.5), 0.10))); m = n.finish(n.bsdf(base=((0.012, 0.0125, 0.014, 1) if glow else (0.045, 0.047, 0.052, 1)) if dark else (0.7, 0.7, 0.7, 1), rough=r, spec=0.32 if glow else 0.2, normal=n.bump(g, 0.00002 * k, 1.0)))
        # a round table top that sweeps up into a wall far behind, so that there is no edge
        r = [0.0, 0.4, 0.9, 1.6, 2.4] + [2.4 + 1.6 * math.sin(a) for a in np.linspace(0.1, math.pi / 2, 14)] + [4.0, 4.0]; z = [0.0] * 5 + [1.6 - 1.6 * math.cos(a) for a in np.linspace(0.1, math.pi / 2, 14)] + [3.0, 6.0]; m_ = 96; a_ = np.linspace(0, 2 * math.pi, m_, endpoint=False)
        V = [(q * k * math.cos(t), q * k * math.sin(t), h * k) for q, h in zip(r[1:], z[1:]) for t in a_] + [(0, 0, 0)]; F = [[j * m_ + i, j * m_ + (i + 1) % m_, (j + 1) * m_ + (i + 1) % m_, (j + 1) * m_ + i] for j in range(len(r) - 2) for i in range(m_)] + [[len(V) - 1, i, (i + 1) % m_] for i in range(m_)]
        me = mesh("floor", V, F, m, smooth=60); obj("floor", me, "ENV").location = (c.x, c.y, floor_z)
    A = lambda nm, l, sz, pw, cl, sp=180: area(nm, c + Vector(l) * k, c, (sz[0] * k, sz[1] * k), pw * k * k, cl, sp)
    A("key", (0.16, -0.34, 0.52), (0.42, 0.30), 6.0 * key, warm); A("rim_l", (0.42, 0.52, 0.22), (0.09, 0.75), 6.5 * rim, cool); A("rim_r", (-0.55, 0.38, 0.30), (0.10, 0.70), 6.0 * rim, cool); A("top", (0.0, 0.12, 0.75), (0.95, 0.10), 3.4 * rim, (1, 1, 1)); A("fill", (-0.7, -0.5, 0.18), (0.5, 0.4), 0.9 * key, cool)
    if floor:                                                                                          # the edge lights shine on the thing, only a little of them on the table
        for nm, keep in (("rim_l", 0.16), ("rim_r", 0.30)):
            a = bpy.data.objects[nm]; ln = bpy.data.collections.new(nm + "_not"); ln.objects.link(bpy.data.objects["floor"]); a.light_linking.receiver_collection = ln; ln.collection_objects[0].light_linking.link_state = "EXCLUDE"
            
            if not glow: continue
            b = a.copy(); b.data = a.data.copy(); b.data.energy *= 2.4 * keep * glow; b.data.size_y *= 4; b.name = nm + "_table"; b.location = a.location + Vector((0, 0, a.data.size_y * 1.5)); bpy.context.scene.collection.objects.link(b); l2 = bpy.data.collections.new(nm + "_only"); l2.objects.link(bpy.data.objects["floor"]); b.light_linking.receiver_collection = l2


# ---------------------------------------------------------------------------------------------- field
def fft_noise(nx, ny, dx, beta, lo, hi, seed):
    """height field with a power law between two wavelengths (m), standard deviation 1"""
    r = np.random.default_rng(seed); f = np.sqrt(np.fft.fftfreq(ny, dx)[:, None] ** 2 + np.fft.rfftfreq(nx, dx)[None] ** 2); a = np.where(f > 0, np.maximum(f, 1e-9) ** (-beta / 2), 0) * np.exp(-(f * lo) ** 2) * (1 - np.exp(-(f * hi) ** 2))
    z = np.fft.irfft2(a * np.exp(2j * np.pi * r.random(f.shape)), (ny, nx)); return z / (z.std() + 1e-12)


def soil_mat(name="soil", crumb=False):
    n = N(name); p = n.geo().outputs["Position"]; mmv = n.vm("SCALE", p, scale=1000.0) if not crumb else n.mm()
    a = n.noise(mmv, 0.012, 5.0, 0.62); b = n.noise(mmv, 0.35, 4.0, 0.65); f = n.noise(mmv, 2.6, 4.0, 0.72)
    dk, md, lt = srgb("#3a2a1d"), srgb("#6d5039"), srgb("#a08161"); c = n.ramp(n.add(n.mul(a, 0.55), n.mul(b, 0.5)), [(0.32, dk), (0.52, md), (0.72, lt)]); c = n.mix(n.mul(n.remap(f, 0.4, 0.75), 0.5), c, srgb("#b9976f"))
    if crumb: c = n.mix(n.mul(n.rnd(), 0.6), c, srgb("#84634a")); c = n.mix(n.math("GREATER_THAN", n.rnd(), 0.93), c, srgb("#bda07c"))
    d = n.attr("moist"); c = n.mix(n.mul(d, 0.75), c, srgb("#24170e")) if not crumb else c
    grain = n.voro(mmv, 1.6, "SMOOTH_F1"); h = n.add(n.mul(f, 1.0), n.mul(grain, -0.8))
    b_ = n.bsdf(base=c, rough=n.add(0.88, n.mul(f, 0.1)), spec=0.22, normal=n.bump(h, 0.00055 if not crumb else 0.0003, 0.9)); return n.finish(b_)


def stone_mat():
    n = N("stone"); p = n.mm(); a = n.noise(p, 0.12, 4.0, 0.6); f = n.noise(p, 1.3, 4.0, 0.7); r = n.rnd()
    c = n.ramp(r, [(0.0, srgb("#8b7e6e")), (0.35, srgb("#6f665d")), (0.6, srgb("#a08a6c")), (0.85, srgb("#b9b0a2")), (1.0, srgb("#70503a"))]); c = n.mix(n.mul(a, 0.6), c, srgb("#4d4239")); c = n.mix(n.remap(f, 0.6, 0.75, 0, 0.45), c, srgb("#d3c8b6"))
    return n.finish(n.bsdf(base=c, rough=n.add(0.55, n.mul(f, 0.3)), spec=0.45, normal=n.bump(f, 0.0003, 0.8)))


def grass_mat(dry=False):
    n = N("grass_dry" if dry else "grass"); h = n.attr("h"); r = n.rnd(); a = n.attr("bl")
    if dry: c = n.mix(a, srgb("#9c8a62"), srgb("#75633f")); c = n.mix(n.mul(r, 0.5), c, srgb("#a99a74"))
    else:
        c = n.mix(h, srgb("#33521a"), srgb("#7f9f35")); c = n.mix(n.mul(a, 0.55), c, srgb("#a6a848")); c = n.mix(n.math("GREATER_THAN", a, 0.86), c, srgb("#b39a5c")); c = n.mix(n.mul(r, 0.3), c, srgb("#4a7024"))
    d = n.bsdf(base=c, rough=0.42, spec=0.4); t = n.node("ShaderNodeBsdfTranslucent"); n.put(t.inputs[0], n.mix(0.5, c, srgb("#b9c63c") if not dry else srgb("#cdb272"))); m = n.node("ShaderNodeMixShader"); m.inputs[0].default_value = 0.38; n.nt.links.new(d.outputs[0], m.inputs[1]); n.nt.links.new(t.outputs[0], m.inputs[2]); return n.finish(m)


def ico(sub, seed, rough, flat, smooth_=1.0):
    import bmesh
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1.0); v = np.array([q.co[:] for q in bm.verts]); f = np.array([[q.index for q in g.verts] for g in bm.faces]); bm.free(); r = np.random.default_rng(seed); d = np.zeros(len(v))
    for k, a in ((1.3, 1.0), (2.6, 0.6), (5.2, 0.38), (10.0, 0.22 / smooth_), (19.0, 0.12 / smooth_ ** 2)):
        for _ in range(5): w = r.normal(size=3); w *= k / np.linalg.norm(w); d += a * np.sin(v @ w * 2.2 + r.uniform(0, 6.28)) / 2.2
    cut = np.ones(len(v))
    if smooth_ < 2:                                                                                  # broken faces
        for _ in range(7): w = r.normal(size=3); w /= np.linalg.norm(w); cut = np.minimum(cut, r.uniform(0.62, 0.95) / np.maximum(v @ w, 1e-3))
    v = v * (cut * (1 + rough * d))[:, None] * np.array([1, r.uniform(0.7, 1.0), flat * r.uniform(0.8, 1.15)]); return v, f


def tuft(seed, blades, hgt, spread, lean=0.5, w=0.0016):
    """one tuft of grass: curved blades, metres"""
    r = np.random.default_rng(seed); V, F, H, B, n = [], [], [], [], 0; sg = 6
    for _ in range(blades):
        az, L = r.uniform(0, 6.283), hgt * r.uniform(0.45, 1.1); rad = spread * math.sqrt(r.random()); p0 = np.array([rad * math.cos(az + r.normal(0, 0.8)), rad * math.sin(az + r.normal(0, 0.8)), -0.004]); d = np.array([math.cos(az), math.sin(az), 0]); s = np.array([-d[1], d[0], 0]); le, be = r.uniform(0.05, lean), r.uniform(0.2, 1.5); wd = w * r.uniform(0.7, 1.4); br = r.random(); a = le; q = p0.copy(); tw = r.uniform(-0.8, 0.8); pts = []
        for i in range(sg + 1): pts.append(q.copy()); a = min(le + be * ((i + 1) / sg) ** 1.6, 2.3); q = q + L / sg * (d * math.sin(a) + np.array([0, 0, math.cos(a)]))
        for i, c in enumerate(pts):
            u = i / sg; x = wd * (1 - u ** 1.8) * 0.5 + 0.00006; k = s * math.cos(tw * u) + np.array([0, 0, math.sin(tw * u) * 0.5]); V += [c - k * x, c + d * x * 0.25, c + k * x]; H += [u] * 3; B += [br] * 3
        for i in range(sg): a_ = n + 3 * i; F += [[a_, a_ + 1, a_ + 4, a_ + 3], [a_ + 1, a_ + 2, a_ + 5, a_ + 4]]
        n += 3 * (sg + 1)
    return np.array(V), np.array(F), np.array(H), np.array(B)


def straw(seed):
    r = np.random.default_rng(seed); L = r.uniform(0.008, 0.026); t = np.linspace(-0.5, 0.5, 9); b = r.uniform(-0.25, 0.25); p = np.c_[t * L, b * L * t ** 2, 0.02 * L * np.sin(t * 5)]; from gs_models import tube
    v, f = tube(p, r.uniform(0.0003, 0.0006), 5); v[:, 2] *= 0.6; return v, f


def scatter(name, src, pts, rot, scl, idx, col="ENV"):
    """src: list of objects; one instance per point (geometry nodes)"""
    c = bpy.data.collections.new(name + "_src")                       # not linked to the scene: only used as source
    for i, o in enumerate(src):
        for q in list(o.users_collection): q.objects.unlink(o)
        o.name = f"{name}_{i:03d}"; c.objects.link(o)
    me = bpy.data.meshes.new(name); me.vertices.add(len(pts)); me.vertices.foreach_set("co", np.asarray(pts, np.float32).ravel())
    for nm, ty, key, a in (("rot", "FLOAT_VECTOR", "vector", rot), ("scl", "FLOAT", "value", scl), ("idx", "INT", "value", idx)): me.attributes.new(nm, ty, "POINT").data.foreach_set(key, np.asarray(a, np.int32 if ty == "INT" else np.float32).ravel())
    o = obj(name, me, col); ng = bpy.data.node_groups.new(name, "GeometryNodeTree"); ng.interface.new_socket("G", in_out="INPUT", socket_type="NodeSocketGeometry"); ng.interface.new_socket("G", in_out="OUTPUT", socket_type="NodeSocketGeometry"); nn = ng.nodes; a, z = nn.new("NodeGroupInput"), nn.new("NodeGroupOutput")
    ci = nn.new("GeometryNodeCollectionInfo"); ci.inputs["Collection"].default_value = c; ci.inputs["Separate Children"].default_value = True; ci.inputs["Reset Children"].default_value = True; ins = nn.new("GeometryNodeInstanceOnPoints"); ins.inputs["Pick Instance"].default_value = True; L = ng.links.new
    def at(nm, dt): q = nn.new("GeometryNodeInputNamedAttribute"); q.data_type = dt; q.inputs["Name"].default_value = nm; return [s for s in q.outputs if s.enabled and s.name == "Attribute"][0]
    mp = nn.new("GeometryNodeMeshToPoints"); L(a.outputs[0], mp.inputs[0]); L(mp.outputs[0], ins.inputs["Points"]); L(ci.outputs[0], ins.inputs["Instance"]); L(at("idx", "INT"), ins.inputs["Instance Index"]); L(at("scl", "FLOAT"), ins.inputs["Scale"]); e = nn.new("FunctionNodeEulerToRotation"); L(at("rot", "FLOAT_VECTOR"), e.inputs[0]); L(e.outputs[0], ins.inputs["Rotation"]); L(ins.outputs[0], z.inputs[0])
    md = o.modifiers.new("scatter", "NODES"); md.node_group = ng; return o


def graded(c, fine, half, far, g=1.10):
    """1D grid: step fine within half of c, growing outside up to far"""
    a = list(np.arange(0, half, fine)); s = fine
    while a[-1] < far: s *= g; a.append(a[-1] + s)
    a = np.array(a); return np.r_[-a[:0:-1], a] + c


class Field:
    """Loam round (0, 0), metres. dents: (x, y, radius, depth), heaps: (x, y, radius, height), flat: list of (x0, x1, y0, y1, z) pressed flat"""
    def __init__(s, seed=3, near=(0.62, 0.52), step=0.0016, heaps=(), dents=(), flat=(), rough=1.0, slope=0.0):
        s.seed = seed; nx, ny = 1024, 1024; s.dx = step; s.nx, s.ny = nx, ny; s.heaps, s.dents, s.flat, s.rough, s.near = heaps, dents, flat, rough, near
        s.a = fft_noise(nx, ny, step, 2.6, 0.012, 0.45, seed); s.b = fft_noise(nx, ny, step, 2.2, 0.0035, 0.06, seed + 1); s.c = fft_noise(nx, ny, step, 1.6, 0.0012, 0.012, seed + 2)
        s.a2 = fft_noise(nx, ny, 0.02, 3.0, 0.25, 6.0, seed + 5)

    def _s(s, g, x, y, dx):
        u, v = (np.asarray(x) / dx) % s.nx, (np.asarray(y) / dx) % s.ny; i, j = np.floor(u).astype(int), np.floor(v).astype(int); fu, fv = u - i, v - j; i, j = i % s.nx, j % s.ny; i1, j1 = (i + 1) % s.nx, (j + 1) % s.ny
        return (g[j, i] * (1 - fu) + g[j, i1] * fu) * (1 - fv) + (g[j1, i] * (1 - fu) + g[j1, i1] * fu) * fv

    def z(s, x, y, micro=True):
        x, y = np.asarray(x, float), np.asarray(y, float); r = np.hypot(x, y); lump = s._s(s.b, x, y, s.dx); far = np.clip((r - 0.9) / 3.0, 0, 1)
        h = s.rough * (0.0042 * s._s(s.a, x, y, s.dx) + 0.0022 * np.where(lump > 0, lump, 0.45 * lump)) + far * 0.02 * s._s(s.a2, x, y, 0.02)
        if micro: h = h + 0.00055 * s.rough * s._s(s.c, x, y, s.dx)
        for a, b, R, H in s.heaps: d = np.hypot(x - a, y - b) / R; h = h + H * np.exp(-(d * 1.35) ** 2) * (1 + 0.35 * lump * 0.5)
        for a, b, R, H in s.dents: d = np.hypot(x - a, y - b) / R; h = h - H / (1 + (d * 1.1) ** 6)
        for x0, x1, y0, y1, z0, soft in s.flat:
            d = np.maximum(np.maximum(x0 - x, x - x1), np.maximum(y0 - y, y - y1)); w = np.clip(1 - d / soft, 0, 1); w = w * w * (3 - 2 * w); h = np.where(d < soft, np.minimum(h, z0) * w + h * (1 - w), h)
        return h

    def build(s, far=60.0):
        X, Y = graded(0, s.dx, s.near[0], far), graded(0, s.dx, s.near[1], far); gx, gy = np.meshgrid(X, Y); Z = s.z(gx, gy); n, m = len(X), len(Y); v = np.c_[gx.ravel(), gy.ravel(), Z.ravel()]; i = np.arange(m - 1)[:, None] * n + np.arange(n - 1)[None]; f = np.stack([i, i + 1, i + n + 1, i + n], -1).reshape(-1, 4)
        me = mesh("ground", v, f, soil_mat(), smooth=0); me.shade_smooth(); w = np.zeros(len(v))
        for a, b, R, H in s.heaps: w += np.exp(-(np.hypot(v[:, 0] - a, v[:, 1] - b) / R) ** 2)
        for a, b, R, H in s.dents: w += 0.8 * np.exp(-(np.hypot(v[:, 0] - a, v[:, 1] - b) / R / 0.9) ** 2)
        me.attributes.new("moist", "FLOAT", "POINT").data.foreach_set("value", np.clip(w, 0, 1).astype(np.float32)); return obj("ground", me, "ENV")

    def crumbs(s, n=80000, R=0.75, smin=0.0008, smax=0.0056, p=2.8, clear=(), seed=11, stones=700, straws=420, extra=True, track=None):
        """loose crumbs, stones and bits of straw. clear: boxes (x0, x1, y0, y1) with nothing bigger than 2 mm"""
        r = np.random.default_rng(seed); sm = soil_mat("crumb", True); src = []
        for i in range(12): v, f = ico(3, 100 + i, 0.24, 0.72); src.append(obj("c", mesh("c", v, f, sm, smooth=0), "ENV")); src[-1].data.shade_smooth()
        th = r.uniform(0, 6.283, n); rad = R * np.sqrt(r.random(n)) ** 1.25; x, y = rad * np.cos(th), rad * np.sin(th) ; u = r.random(n); q = 1 - p; sz = (smin ** q + u * (smax ** q - smin ** q)) ** (1 / q)
        if extra and s.heaps:                                                                      # more loose crumbs on the heaps
            for a, b, Rr, H in s.heaps: k = int(n * 0.05); t = r.uniform(0, 6.283, k); d = Rr * 1.25 * np.abs(r.normal(0, 0.62, k)); x = np.r_[x, a + d * np.cos(t)]; y = np.r_[y, b + d * np.sin(t)]; u = r.random(k); sz = np.r_[sz, (0.0010 ** q + u * (0.0065 ** q - 0.0010 ** q)) ** (1 / q)]
        keep = np.ones(len(x), bool)
        for x0, x1, y0, y1 in clear: keep &= ~((x > x0) & (x < x1) & (y > y0) & (y < y1) & (sz > 0.0016))
        s.extra_n = int(keep[n:].sum()); x, y, sz = x[keep], y[keep], sz[keep]; z = s.z(x, y, False) + sz * r.uniform(-0.25, 0.45, len(x)); n_ = len(x); scatter("crumbs", src, np.c_[x, y, z], r.uniform(0, 6.283, (n_, 3)) * [0.12, 0.12, 1], sz, r.integers(0, 12, n_))
        if track:
            k = track[2]; x = -r.uniform(0.45, 7.2, k); y = track[0] + r.normal(0, track[1], k); u = r.random(k); a, b = 0.003, 0.016; sz = (a ** q + u * (b ** q - a ** q)) ** (1 / q); src2 = []
            for i in range(6): v, f = ico(2, 150 + i, 0.24, 0.72); src2.append(obj('d', mesh('d', v, f, sm, smooth=0), 'ENV')); src2[-1].data.shade_smooth()
            scatter('clods', src2, np.c_[x, y, s.z(x, y, False)], r.uniform(0, 6.283, (k, 3)) * [0.12, 0.12, 1], sz, r.integers(0, 6, k))
        if stones:
            st, src = stone_mat(), []
            for i in range(9): v, f = ico(4, 300 + i, 0.13, 0.62, 2.6); src.append(obj("s", mesh("s", v, f, st, smooth=0), "ENV")); src[-1].data.shade_smooth()
            x, y = r.uniform(-R, R, stones) * 1.3, r.uniform(-R, R, stones) * 1.3; u = r.random(stones); q = 1 - 2.9; sz = (0.0014 ** q + u * (0.015 ** q - 0.0014 ** q)) ** (1 / q); keep = np.ones(stones, bool)
            for x0, x1, y0, y1 in clear: keep &= ~((x > x0) & (x < x1) & (y > y0) & (y < y1))
            x, y, sz = x[keep], y[keep], sz[keep]; scatter("stones", src, np.c_[x, y, s.z(x, y, False) + sz * r.uniform(-0.2, 0.25, len(x))], r.uniform(0, 6.283, (len(x), 3)) * [0.15, 0.15, 1], sz, r.integers(0, 9, len(x)))
        if straws:
            gm, src = grass_mat(True), []
            for i in range(10): v, f = straw(500 + i); src.append(obj("h", mesh("h", v, f, gm, smooth=80), "ENV"))
            x, y = r.uniform(-R, R, straws) * 1.2, r.uniform(-R, R, straws) * 1.2; keep = np.ones(straws, bool)
            for x0, x1, y0, y1 in clear: keep &= ~((x > x0 - 0.01) & (x < x1 + 0.01) & (y > y0 - 0.01) & (y < y1 + 0.01))
            x, y = x[keep], y[keep]; k = len(x); scatter("straw", src, np.c_[x, y, s.z(x, y, False) + 0.0022], np.c_[r.normal(0, 0.12, k), r.normal(0, 0.12, k), r.uniform(0, 6.283, k)], r.uniform(0.7, 1.2, k), r.integers(0, 10, k))

    def grass(s, n, area_, where, hgt=0.055, blades=34, seed=21, name="grass", smin=0.55, smax=1.25, spread=0.016, w=0.0016):
        """n tries of a tuft in area_ (x0, x1, y0, y1); where(x, y) = chance 0..1"""
        r = np.random.default_rng(seed); gm, src = grass_mat(), []
        for i in range(8):
            v, f, h, b = tuft(700 + seed * 10 + i, blades, hgt, spread, w=w); me = mesh("g", v, f, gm, smooth=0); me.shade_smooth(); me.attributes.new("h", "FLOAT", "POINT").data.foreach_set("value", h.astype(np.float32)); me.attributes.new("bl", "FLOAT", "POINT").data.foreach_set("value", b.astype(np.float32)); src.append(obj("g", me, "ENV"))
        x, y = r.uniform(area_[0], area_[1], n), r.uniform(area_[2], area_[3], n); keep = r.random(n) < np.clip(where(x, y), 0, 1); x, y = x[keep], y[keep]; k = len(x)
        return scatter(name, src, np.c_[x, y, s.z(x, y, False)], np.c_[r.normal(0, 0.1, k), r.normal(0, 0.1, k), r.uniform(0, 6.283, k)], r.uniform(smin, smax, k), r.integers(0, 8, k))


def sun_sky(az=200.0, el=14.0, strength=3.2, sky=1.0, warm=None, turb=None):
    """physical sky and a sun lamp in the same place. az: where the sun stands, degrees from +x anticlockwise; el: height"""
    w, nt, bg = world(); t = nt.nodes.new("ShaderNodeTexSky"); ty = [i.identifier for i in t.bl_rna.properties["sky_type"].enum_items]; t.sky_type = "MULTIPLE_SCATTERING" if "MULTIPLE_SCATTERING" in ty else ("NISHITA" if "NISHITA" in ty else ty[0])
    t.sun_disc = False; t.sun_elevation = math.radians(el); t.sun_rotation = math.radians(90.0 - az)                 # Blender: rotation 0 = +y, clockwise
    for k, v in (("altitude", 60.0), ("air_density", 1.0), ("aerosol_density", 1.4), ("dust_density", 1.4), ("ozone_density", 1.0)):
        if hasattr(t, k): setattr(t, k, v)
    nt.links.new(t.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = 0.10 * sky
    l = bpy.data.lights.new("sun", "SUN"); l.energy = strength; l.angle = math.radians(0.6); e = math.radians(el); l.color = warm or (1.0, 0.80 - 0.10 * max(0, (14 - el) / 14), 0.58 - 0.16 * max(0, (14 - el) / 14)); o = bpy.data.objects.new("sun", l); bpy.context.scene.collection.objects.link(o)
    d = Vector((math.cos(math.radians(az)) * math.cos(e), math.sin(math.radians(az)) * math.cos(e), math.sin(e))); o.rotation_mode = "QUATERNION"; o.rotation_quaternion = (-d).to_track_quat("-Z", "Y"); o.location = d * 10; return o, w


def horizon(dist=165.0, h=8.5, seed=4):
    """a row of trees far off, only ever seen out of focus: crowns standing side by side, two rows"""
    r = np.random.default_rng(seed); n = N("trees"); p = n.geo().outputs["Position"]; g = n.noise(p, 0.55, 6.0, 0.72); big = n.noise(p, 0.05, 2.0, 0.5); c = n.mix(g, srgb("#222d14"), srgb("#5d6f33")); c = n.mix(n.remap(big, 0.35, 0.65, 0.0, 0.5), c, srgb("#5a5529")); c = n.mix(0.18, c, srgb("#8d9aa3")); m = n.finish(n.bsdf(base=c, rough=1.0, spec=0.0, normal=n.bump(g, 1.2, 1.0)))
    for k, (d, H, q) in enumerate(((dist, h, 5200), (dist + 14, h * 1.35, 5200))):
        a = np.linspace(0, 2 * math.pi, q); top = np.full(q, 0.30 * H); x = 0.0
        while x < 2 * math.pi:
            w = r.uniform(2.6, 7.5) / d; t = H * r.uniform(0.55, 1.0) * (0.6 if r.random() < 0.25 else 1.0); u = (a - x) / w; top = np.maximum(top, np.where(np.abs(u) < 1, t * (0.35 + 0.65 * np.sqrt(np.maximum(0, 1 - np.abs(u) ** 2.4))), 0)); x += w * r.uniform(0.75, 1.5)
        top = top * (1 + 0.05 * np.sin(a * 900) * np.sin(a * 371)); V = np.r_[np.c_[d * np.cos(a), d * np.sin(a), np.full(q, -1.5)], np.c_[(d - 1.5) * np.cos(a), (d - 1.5) * np.sin(a), top * 0.55], np.c_[(d + 1.5) * np.cos(a), (d + 1.5) * np.sin(a), top]]; i = np.arange(q - 1)
        F = np.vstack([np.c_[j * q + i, j * q + i + 1, (j + 1) * q + i + 1, (j + 1) * q + i] for j in range(2)]); obj(f"horizon{k}", mesh("horizon", V, F, m, smooth=0), "ENV")


def far_grass(r0=3.0, r1=170.0):
    """flat green beyond the real grass"""
    n = N("farfield"); p = n.geo().outputs["Position"]; a = n.noise(p, 0.5, 5.0, 0.7); b = n.noise(p, 9.0, 3.0, 0.7); c = n.ramp(n.add(n.mul(a, 0.6), n.mul(b, 0.4)), [(0.3, srgb("#33441a")), (0.5, srgb("#4f6126")), (0.7, srgb("#7a7c3c"))]); m = n.finish(n.bsdf(base=c, rough=1.0, spec=0.0)); k = 160; a_ = np.linspace(0, 2 * math.pi, k, endpoint=False)
    V = np.r_[np.c_[r0 * np.cos(a_), r0 * np.sin(a_), np.full(k, 0.004)], np.c_[(r0 + 0.8) * np.cos(a_), (r0 + 0.8) * np.sin(a_), np.full(k, 0.035)], np.c_[r1 * np.cos(a_), r1 * np.sin(a_), np.full(k, 0.05)]]; F = np.array([[j * k + i, j * k + (i + 1) % k, (j + 1) * k + (i + 1) % k, (j + 1) * k + i] for j in range(2) for i in range(k)]); return obj("farfield", mesh("farfield", V, F[:, ::-1], m, smooth=0), "ENV")
