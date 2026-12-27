"""Low poly people and their things. Metres, z up, a figure looks along +x and stands on z = 0, about 1.6 high. Everything is built from numbers, nothing downloaded."""
import math, bpy, numpy as np
from mathutils import Matrix, Vector
import gs_env as E
from gs_mats import srgb

T = lambda x, y=0.0, z=0.0: Matrix.Translation((x, y, z))
def R(ax, deg): return Matrix.Rotation(math.radians(deg), 4, ax)
def S(x, y=None, z=None): y = x if y is None else y; z = x if z is None else z; return Matrix.Diagonal((x, y, z, 1))
V = lambda *a: Vector(a if len(a) == 3 else a[0])
_m, _n = {}, [0]

def mat(name, col, rough=0.72, metal=0.0, vary=0.16, spec=0.35, bevel=0.007, emit=0.0):
    """one colour, each face a touch lighter or darker, edges softly rounded by the light"""
    if name in _m: return _m[name]
    m = bpy.data.materials.new("toon_" + name); m.use_nodes = True; nt = m.node_tree; b = [n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"][0]; c = srgb(col) if isinstance(col, str) else (*col, 1)
    b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal; b.inputs["Specular IOR Level"].default_value = spec
    if vary:
        a = nt.nodes.new("ShaderNodeAttribute"); a.attribute_name = "fv"; h = nt.nodes.new("ShaderNodeHueSaturation"); h.inputs["Color"].default_value = c; r = nt.nodes.new("ShaderNodeMapRange"); r.inputs["To Min"].default_value = 1 - vary; r.inputs["To Max"].default_value = 1 + vary
        nt.links.new(a.outputs["Fac"], r.inputs["Value"]); nt.links.new(r.outputs[0], h.inputs["Value"]); nt.links.new(h.outputs[0], b.inputs["Base Color"])
    else: b.inputs["Base Color"].default_value = c
    if bevel: v = nt.nodes.new("ShaderNodeBevel"); v.samples = 3; v.inputs["Radius"].default_value = bevel; nt.links.new(v.outputs[0], b.inputs["Normal"])
    if emit: b.inputs["Emission Color"].default_value = c; b.inputs["Emission Strength"].default_value = emit
    _m[name] = m; return m

def glass(name="visor", tint=(1.0, 0.86, 0.56), film=0.06, refl=0.10):
    """gold visor you can still see his face through: tinted glass, a thin gold film that catches the light (more at the rim), a gold mirror on top"""
    if name in _m: return _m[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N = nt.nodes.new; L = nt.links.new; o = N("ShaderNodeOutputMaterial"); t = N("ShaderNodeBsdfTransparent"); lp = N("ShaderNodeLightPath"); c = N("ShaderNodeMix"); c.data_type = "RGBA"; c.inputs[6].default_value = (*tint, 1); c.inputs[7].default_value = (1.0, 0.95, 0.86, 1); L(lp.outputs["Is Shadow Ray"], c.inputs[0]); L(c.outputs[2], t.inputs[0])
    f = N("ShaderNodeLayerWeight"); f.inputs[0].default_value = 0.35
    def amount(lo, hi): k = N("ShaderNodeMath"); k.operation = "MULTIPLY_ADD"; k.inputs[1].default_value = hi - lo; k.inputs[2].default_value = lo; L(f.outputs["Facing"], k.inputs[0]); q = N("ShaderNodeMath"); q.operation = "MULTIPLY"; L(k.outputs[0], q.inputs[0]); u = N("ShaderNodeMath"); u.operation = "SUBTRACT"; u.inputs[0].default_value = 1; L(lp.outputs["Is Shadow Ray"], u.inputs[1]); L(u.outputs[0], q.inputs[1]); return q.outputs[0]
    d = N("ShaderNodeBsdfDiffuse"); d.inputs[0].default_value = (1.0, 0.52, 0.10, 1); x = N("ShaderNodeMixShader"); L(amount(film, 0.80), x.inputs[0]); L(t.outputs[0], x.inputs[1]); L(d.outputs[0], x.inputs[2]); g = N("ShaderNodeBsdfGlossy"); g.inputs[0].default_value = (1.0, 0.74, 0.34, 1); g.inputs["Roughness"].default_value = 0.06; y = N("ShaderNodeMixShader"); L(amount(refl, 0.70), y.inputs[0]); L(x.outputs[0], y.inputs[1]); L(g.outputs[0], y.inputs[2]); L(y.outputs[0], o.inputs[0]); _m[name] = m; return m

class Kit:
    """collects parts; every part has its own place, all hang on one empty"""
    def __init__(s, name, root=None, seed=1):
        s.name = name; s.root = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(s.root); s.root.matrix_basis = root or Matrix(); s.r = np.random.default_rng(seed); s.parts = []
    def add(s, v, f, m, M=None, mi=None, smooth=False):
        _n[0] += 1; me = bpy.data.meshes.new(f"{s.name}_{_n[0]}"); me.from_pydata([tuple(map(float, q)) for q in v], [], [tuple(int(i) for i in q) for q in f]); ms = m if isinstance(m, (list, tuple)) else [m]
        for q in ms: me.materials.append(q)
        if mi is not None: me.polygons.foreach_set("material_index", np.asarray(mi, np.int32))
        me.attributes.new("fv", "FLOAT", "FACE").data.foreach_set("value", s.r.random(len(me.polygons)).astype(np.float32)); (me.shade_smooth if smooth else me.shade_flat)(); me.update()
        o = bpy.data.objects.new(me.name, me); bpy.context.scene.collection.objects.link(o); o.parent = s.root; o.matrix_basis = M or Matrix(); s.parts.append(o); return o
    def quiet(s, n, *a, **k):
        """add, but the light and dark of all later parts stays as if this one had n faces"""
        q = s.r; s.r = np.random.default_rng(len(a[1])); o = s.add(*a, **k); s.r = q; q.random(n) if n else None; return o
    # ---- shapes
    def ball(s, r, m, M=None, sub=2, jit=0.05, seed=None):
        import bmesh
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1.0); v = np.array([q.co[:] for q in bm.verts]); f = [[q.index for q in g.verts] for g in bm.faces]; bm.free(); g = np.random.default_rng(seed if seed is not None else 5); v = v * (1 + jit * g.normal(size=len(v)))[:, None] * np.array(r if np.ndim(r) else (r, r, r)); return s.add(v, f, m, M)
    def eyeball(s, r, m, M=None): 
        n, k = 32, 20; v = [(0, 0, r)] + [(r * math.sin(a) * math.cos(b), r * math.sin(a) * math.sin(b), r * math.cos(a)) for a in np.linspace(0, math.pi, k + 1)[1:-1] for b in np.linspace(0, 2 * math.pi, n, endpoint=False)] + [(0, 0, -r)]; q = k - 1; f = [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)] + [(1 + j * n + i, 1 + (j + 1) * n + i, 1 + (j + 1) * n + (i + 1) % n, 1 + j * n + (i + 1) % n) for j in range(q - 1) for i in range(n)] + [(1 + (q - 1) * n + i, len(v) - 1, 1 + (q - 1) * n + (i + 1) % n) for i in range(n)]; return s.add(v, f, m, M, smooth=True)
    def cap(s, r, ang, m, c, d, n=28, k=7, smooth=True, inner=0.0):
        """piece of a ball round the direction d"""
        q = Vector(d).normalized().to_track_quat("Z", "Y").to_matrix().to_4x4(); a = np.radians(np.linspace(inner, ang, k)); v = [(r * math.sin(t) * math.cos(b), r * math.sin(t) * math.sin(b), r * math.cos(t)) for t in a for b in np.linspace(0, 2 * math.pi, n, endpoint=False)]; f = [(j * n + i, (j + 1) * n + i, (j + 1) * n + (i + 1) % n, j * n + (i + 1) % n) for j in range(k - 1) for i in range(n)]
        if not inner: f = f + [tuple(range(n))]
        return s.add(v, f, m, T(*c) @ q, smooth=smooth)
    def lathe(s, prof, m, M=None, n=10, sq=(1, 1), mi=None, a0=0.0, a1=360.0, turn=0.0, wob=None, caps=True, jit=0.0):
        """turned shape: prof = [(radius, z)], from below. a0..a1 for an open one"""
        full = a1 - a0 >= 359.9; A = np.radians(np.linspace(a0, a1, n, endpoint=not full) + turn); g = np.random.default_rng(3); v = []
        for j, (r, z) in enumerate(prof):
            for i, a in enumerate(A): w = (wob(a, j) if wob else (1, 0)); q = r * w[0] * (1 + jit * g.normal()); v.append((q * math.cos(a) * sq[0], q * math.sin(a) * sq[1], z + w[1]))
        k = len(prof); w = n if full else n - 1; f = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(k - 1) for i in range(w)]; q = None if mi is None else [mi[j] for j in range(k - 1) for i in range(w)]
        if caps and full: f += [tuple(range(n))[::-1], tuple((k - 1) * n + i for i in range(n))]; q = None if q is None else q + [mi[0], mi[-1]]
        return s.add(v, f, m, M, q)
    def limb(s, a, b, r0, r1, m, n=7, bulge=0.0):
        a, b = Vector(a), Vector(b); d = b - a; L = max(d.length, 1e-6); q = T(*a) @ d.to_track_quat("Z", "Y").to_matrix().to_4x4(); return s.lathe([(r0 * 0.7, 0), (r0, L * 0.06), ((r0 + r1) / 2 * (1 + bulge), L * 0.5), (r1, L * 0.94), (r1 * 0.7, L)], m, q, n)
    def box(s, a, b, c, m, M=None, taper=1.0, ch=0.12):
        """box with cut corners, middle at 0"""
        x, y, z = a / 2, b / 2, c / 2; k = min(a, b) * ch; ring = lambda t: [(x * t - k, -y * t), (x * t, -y * t + k), (x * t, y * t - k), (x * t - k, y * t), (-x * t + k, y * t), (-x * t, y * t - k), (-x * t, -y * t + k), (-x * t + k, -y * t)]; v = [(p, q, -z) for p, q in ring(1)] + [(p, q, z) for p, q in ring(taper)]; f = [tuple(range(8))[::-1], tuple(range(8, 16))] + [(i, (i + 1) % 8, 8 + (i + 1) % 8, 8 + i) for i in range(8)]; return s.add(v, f, m, M)
    def tube(s, pts, r, m, n=6, closed=False, M=None):
        p = [Vector(q) for q in pts]; k = len(p); v, f = [], []; up = None
        for i in range(k):
            d = (p[(i + 1) % k] - p[i - 1] if closed else p[min(i + 1, k - 1)] - p[max(i - 1, 0)]).normalized(); up = (Vector((0, 0, 1)) if abs(d.z) < 0.9 else Vector((1, 0, 0))) if up is None else up; a = d.cross(up).normalized(); up = a.cross(d).normalized(); rr = r[i] if np.ndim(r) else r
            for j in range(n): t = 2 * math.pi * j / n; v.append(p[i] + rr * (math.cos(t) * a + math.sin(t) * up))
        w = k if closed else k - 1; f = [(i * n + j, ((i + 1) % k) * n + j, ((i + 1) % k) * n + (j + 1) % n, i * n + (j + 1) % n) for i in range(w) for j in range(n)]
        if not closed: f += [tuple(range(n)), tuple((k - 1) * n + j for j in range(n))[::-1]]
        return s.add(v, f, m, M)
    def prism(s, poly, h, m, M=None):
        """flat outline (x, y) with thickness h round z = 0"""
        n = len(poly); v = [(x, y, -h / 2) for x, y in poly] + [(x, y, h / 2) for x, y in poly]; return s.add(v, [tuple(range(n))[::-1], tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], m, M)

def bend(a, b, l1, l2, hint):
    """elbow or knee between a and b; too far away = stretched"""
    a, b = Vector(a), Vector(b); d = b - a; L = d.length; u = d / L
    if L > (l1 + l2) * 0.999: return a + u * L * l1 / (l1 + l2)
    x = (l1 * l1 - l2 * l2 + L * L) / (2 * L); h = math.sqrt(max(l1 * l1 - x * x, 0)); n = Vector(hint); n = n - n.dot(u) * u; return a + x * u + h * n.normalized()

SKIN, HAIR = "#e8a987", "#b9501f"
def colours(): 
    return dict(skin=mat("skin", SKIN, 0.6), nose=mat("nose", "#e27f63", 0.55), hair=mat("hair", HAIR, 0.8), white=mat("eye", "#fbfaf5", 0.25, vary=0, bevel=0), iris=mat("iris", "#2f7fa8", 0.3, vary=0, bevel=0), black=mat("pupil", "#050505", 0.15, vary=0, bevel=0), glint=mat("glint", "#ffffff", 0.2, vary=0, bevel=0, emit=1.2), mouth=mat("mouth", "#4a1214", 0.7), tongue=mat("tongue", "#d9606a", 0.6), teeth=mat("teeth", "#f7f3e6", 0.4, vary=0.03))

REST = dict(hip=(0, 0, 0.50), lean=(0, 0, 0), head=(0, 0, 0), gaze=(1, 0, 0), lid=0.18, low=0.0, brow=0.0, browz=0.0, mouth=0.0, puff=0.0, blue=0.0, L=(0.10, 0.42, 0.62), R=(0.10, -0.42, 0.62), fL=(0.0, 0.13, 0.0), fR=(0.0, -0.13, 0.0), eL=(-0.6, 0.6, -0.5), eR=(-0.6, -0.6, -0.5), kL=(1, 0.15, 0), kR=(1, -0.15, 0), toe=(0, 0), hat=True, helmet=False, wide=0.0, cross=0.0, fit=False, sockets=0.0)

def ankle(b, up, W):
    """place of a boot at the ankle b: W is how it is asked to stand; like a real ankle it bends at most 25 degrees one way (shin over the toes) and 55 the other (toes stretched). up = ankle to knee"""
    z = (W.to_3x3() @ Vector((0, 0, 1))).normalized(); a = math.degrees(z.angle(up)); most = 25.0 if (W.to_3x3() @ Vector((1, 0, 0))).dot(up) > 0 else 55.0
    if a > most: W = Matrix.Rotation(math.radians(a - most), 4, z.cross(up).normalized()) @ W
    return T(*b) @ W

def swell(az): return math.exp(-((abs(az) - 50) / 25) ** 2)                 # how much of a puffed cheek there is at this angle from the nose
def ring(r, w, n, m): return [((r + w * math.cos(b)) * math.cos(a), (r + w * math.cos(b)) * math.sin(a), w * math.sin(b)) for a in np.linspace(0, 2 * math.pi, n, endpoint=False) for b in np.linspace(0, 2 * math.pi, m, endpoint=False)], [(i * m + j, (i + 1) % n * m + j, (i + 1) % n * m + (j + 1) % m, i * m + (j + 1) % m) for i in range(n) for j in range(m)]


def no_shadow(m, u):
    """the same material, whose shadow goes away with u = 0..1"""
    n = m.name + "_noshadow"
    if n not in _m:
        q = _m[n] = m.copy(); q.name = n; nt = q.node_tree; o = [x for x in nt.nodes if x.type == "OUTPUT_MATERIAL"][0]; f = o.inputs[0].links[0].from_socket; N = nt.nodes.new; L = nt.links.new; lp = N("ShaderNodeLightPath"); a = N("ShaderNodeMath"); a.operation = "MULTIPLY"; a.name = "gone"; t = N("ShaderNodeBsdfTransparent"); x = N("ShaderNodeMixShader"); L(lp.outputs["Is Shadow Ray"], a.inputs[0]); L(a.outputs[0], x.inputs[0]); L(f, x.inputs[1]); L(t.outputs[0], x.inputs[2]); L(x.outputs[0], o.inputs[0])
    _m[n].node_tree.nodes["gone"].inputs[1].default_value = u; return _m[n]


def sockets(k, H, re, u):
    """wide open eyes grow into the angular forehead and hair, which then cut jagged notches out of them. This hollows both out round the eyeballs (radius re), u = 0..1 how far: the eyes stay whole and round.
    Brows and fringe throw no shadow then (from u = 0.5 on none at all): in hard light it lies on the white of the eyes and looks like a torn piece"""
    import bmesh
    C = [Vector((0.186, sg * 0.088, 0.332)) for sg in (1, -1)]; I = H.inverted()
    for o in k.parts:
        if o.data.materials[0].name not in ("toon_skin", "toon_skin_blue", "toon_hair"): continue
        if o.data.materials[0].name == "toon_hair" and min((I @ o.matrix_basis @ v.co).z for v in o.data.vertices) > 0.36: o.material_slots[0].link = "OBJECT"; o.material_slots[0].material = no_shadow(o.data.materials[0], min(2 * u, 1))
        M = I @ o.matrix_basis; q = [M @ v.co for v in o.data.vertices]
        if len(q) < 40 or max(v.x for v in q) < 0.15 or max(v.z for v in q) < 0.36: continue      # only the head and the fringe, not brows, ears, moustache, beard
        deep = 0.010 if "skin" in o.data.materials[0].name else 0.0          # the skin a little deeper than the hair, or the two would lie in each other between the eyes and look frayed
        b = bmesh.new(); b.from_mesh(o.data); bmesh.ops.delete(b, geom=[f for f in b.faces if len(f.verts) > 4 and sum((M @ v.co).z for v in f.verts) / len(f.verts) < 0.45], context="FACES_ONLY"); near = [e for e in b.edges if min((M @ v.co).z for v in e.verts) > 0.20 and max((M @ v.co).x for v in e.verts) > 0.05]; bmesh.ops.subdivide_edges(b, edges=near, cuts=11, use_grid_fill=True); Mi = M.inverted()
        for v in b.verts:
            p = M @ v.co
            if p.x < 0.05: continue
            for c in C:
                h = math.hypot(p.y - c.y, p.z - c.z) / re; lim = c.x - 0.030 - deep + 0.60 * max(h - 1.10, 0) ** 1.5      # behind the middle of the eyeball as far as it reaches, then back to the old shape
                if p.x > lim: p.x += (lim - p.x) * u
            v.co = Mi @ p
        b.to_mesh(o.data); b.free(); o.data.update()


def cheek(blue):
    """his skin, rosier where the attribute `rosy` says so"""
    n = "cheek_blue" if blue else "cheek"
    if n in _m: return _m[n]
    m = mat(n, "#a9a3bd" if blue else SKIN, 0.6); nt = m.node_tree; b = [q for q in nt.nodes if q.type == "BSDF_PRINCIPLED"][0].inputs["Base Color"]; a = nt.nodes.new("ShaderNodeAttribute"); a.attribute_name = "rosy"; x = nt.nodes.new("ShaderNodeMix"); x.data_type = "RGBA"; i = [q for q in x.inputs if q.type == "RGBA"]
    nt.links.new(a.outputs["Fac"], x.inputs[0]); nt.links.new(b.links[0].from_socket, i[0]); i[1].default_value = srgb("#b583a8" if blue else "#e2705c"); nt.links.new([q for q in x.outputs if q.type == "RGBA"][0], b); return m


def brow(k, H, sg, p, w, m, hat):
    """eyebrow that lies on the forehead (or on the eyelid below it) and is bent like it. w: 0 = the straight one of the other scenes, 1 = lies on. bl, br (0..1) = this one raised. Stays below the brim of a hat; brim = (its tilt in degrees, its lift)"""
    up_ = p.get("bl" if sg > 0 else "br", 0.0); tl, li = p.get("brim", (0.0, 0.0)); O = T(0.252, sg * 0.092, 0.428 + p["browz"]) @ R("X", sg * -p["brow"]) @ R("Z", sg * 12); v = []; re = 0.092 * (1 + 0.16 * p["wide"]); n = 7
    def skin(y, z):
        q = 1 - ((z - 0.265) / 0.262) ** 2 - (y / 0.225) ** 2; x = 0.232 * math.sqrt(max(q, 0.02)); q = re * re - (abs(y) - 0.088) ** 2 - (z - 0.332) ** 2; e = 0.186 + math.sqrt(q) if q > 0 else 0.0
        if not hat: rr = float(np.interp(z, (0.40, 0.475, 0.535, 0.55), (0.246, 0.200, 0.10, 0.02))) * 0.985; e = max(e, math.sqrt(max(rr * rr - y * y, 0)) if z > 0.395 else 0)
        return max(x, e)
    sl = -math.tan(math.radians(p["brow"] + 9 * up_)); mid = 0.418 + 0.8 * p["browz"] + 0.050 * up_; st = [(0.030 + 0.125 * i / (n - 1), -1 + 2 * i / (n - 1)) for i in range(n)]
    if hat: mid = min(mid, min(0.415 + li + 0.24 * math.tan(math.radians(5 - tl)) - 0.020 - 0.72 * abs(sl) * 0.0625, 0.50))
    for y, u in st:
        z = mid + sl * 0.72 * 0.0625 * u - 0.016 * u * u + 0.006; h = 0.019 * (1 - 0.35 * max(u, 0) ** 2); c = [skin(y, z + dz) for dz in (-h, h)]; c = [0.35 * max(c) + 0.65 * q for q in c]; a = Vector((c[1] - c[0], 0, 2 * h)).normalized(); nn = Vector((a.z, 0, -a.x))
        for dn, dz, ox, oz in ((-0.012, -1, -0.021, -0.018), (0.024, -0.80, 0.021, -0.018), (0.024, 0.80, 0.017, 0.018), (-0.012, 1, -0.017, 0.018)):
            new = Vector((sum(c) / 2, sg * y, z)) + nn * dn + a * h * dz; old = O @ Vector((ox, sg * 0.0625 * u * (1 if oz < 0 else 0.8), oz)); v.append(old.lerp(new, w))
    f = [(4 * i + j, 4 * i + (j + 1) % 4, 4 * i + 4 + (j + 1) % 4, 4 * i + 4 + j) for i in range(n - 1) for j in range(4)] + [(3, 2, 1, 0), tuple(4 * n - 4 + j for j in range(4))]; k.quiet(10, v, f if sg > 0 else [q[::-1] for q in f], m, H)


def guy(outfit, pose=None, root=None, name="guy"):
    """the one man. outfit: pirate, farmer or astronaut. pose: see REST; hands and feet in the figure's own space"""
    p = dict(REST); p.update(pose or {}); k = Kit(name, root, 7); C = colours(); fat = 1.18 if outfit == "astronaut" else 1.0
    skin = C["skin"] if not p["blue"] else mat("skin_blue", "#a9a3bd", 0.6)
    B = T(*p["hip"]) @ R("Z", p["lean"][2]) @ R("Y", p["lean"][1]) @ R("X", p["lean"][0]); H = B @ T(0, 0, 0.52 if fat == 1 else 0.54) @ R("Z", p["head"][2]) @ R("Y", p["head"][1]) @ R("X", p["head"][0]); at = lambda *q: B @ Vector(q)
    # ---- clothes on the body
    if outfit == "pirate":
        red, wh, navy, gold, blk = mat("red", "#b8322c"), mat("cream", "#efe6cf"), mat("navy", "#1f2a44"), mat("gold", "#e0a526", 0.35, 0.9), mat("leather", "#2a1c14", 0.6); prof = [(0.17, -0.10), (0.235, -0.02), (0.262, 0.05), (0.276, 0.12), (0.278, 0.19), (0.268, 0.26), (0.25, 0.33), (0.225, 0.40), (0.18, 0.47), (0.10, 0.53)]; k.lathe(prof, [red, wh], B, 11, (0.88, 1), [i % 2 for i in range(9)])
        k.lathe([(0.285, -0.20), (0.30, -0.02), (0.31, 0.12), (0.305, 0.26), (0.262, 0.40), (0.20, 0.49), (0.11, 0.535)], navy, B, 11, (0.90, 1.0), a0=42, a1=318, caps=False); k.lathe([(0.262, 0.40), (0.20, 0.49), (0.11, 0.535)], navy, B @ S(0.96), 9, (0.90, 1), a0=42, a1=318, caps=False)
        for sg in (1, -1): k.tube([B @ Vector((q * 1.012 * 0.90 * math.cos(math.radians(42)), sg * q * 1.012 * math.sin(math.radians(42)), z)) for q, z in ((0.285, -0.20), (0.30, -0.02), (0.31, 0.12), (0.305, 0.26), (0.262, 0.40), (0.20, 0.49))], 0.011, gold, 5)
        k.lathe([(0.268, 0.0), (0.281, 0.015), (0.285, 0.055), (0.272, 0.07)], blk, B, 11, (0.9, 1)); k.box(0.025, 0.105, 0.085, gold, B @ T(0.258, 0, 0.036)); k.box(0.03, 0.062, 0.045, blk, B @ T(0.260, 0, 0.036)); sleeve, cuff, leg, boot, hand = navy, gold, mat("breeches", "#6b4a2f"), blk, skin
    elif outfit == "farmer":
        red, blue, gold, straw = mat("check", "#a63a2e"), mat("denim", "#33608f"), mat("gold", "#e0a526", 0.35, 0.9), mat("straw", "#dcb45a", 0.8); k.lathe([(0.17, -0.10), (0.24, 0.0), (0.272, 0.12), (0.27, 0.24), (0.25, 0.34), (0.20, 0.45), (0.10, 0.53)], red, B, 11, (0.88, 1)); k.lathe([(0.19, -0.12), (0.255, -0.01), (0.287, 0.11), (0.287, 0.20)], blue, B, 11, (0.89, 1)); k.lathe([(0.288, 0.19), (0.284, 0.28), (0.262, 0.37)], blue, B, 6, (0.92, 1), a0=-46, a1=46, caps=False)
        for sg in (1, -1): k.tube([at(0.225, sg * 0.145, 0.345), at(0.19, sg * 0.155, 0.43), at(0.07, sg * 0.15, 0.505), at(-0.09, sg * 0.13, 0.485), at(-0.21, sg * 0.10, 0.35), at(-0.255, sg * 0.07, 0.20)], 0.019, blue, 5); k.ball(0.022, gold, T(*at(0.240, sg * 0.145, 0.345)), 1, 0)
        k.box(0.02, 0.13, 0.09, mat("denim2", "#28507a"), B @ T(0.268, 0, 0.285) @ R("Y", -8)); sleeve, cuff, leg, boot, hand = red, mat("check2", "#8c2d24"), blue, mat("mudboot", "#4b3525", 0.8), skin
    else:
        suit, grey, org, dark = mat("suit", "#eceae4", 0.65), mat("suitgrey", "#9aa0a6", 0.6), mat("suitorange", "#ff6a13", 0.55), mat("suitdark", "#3a3f46", 0.5); k.lathe([(0.20, -0.12), (0.275, -0.02), (0.315, 0.12), (0.315, 0.27), (0.285, 0.40), (0.225, 0.50), (0.17, 0.53)], suit, B, 12, (0.9, 1)); k.lathe([(0.285, -0.015), (0.302, 0.0), (0.306, 0.03), (0.298, 0.045)], grey, B, 12, (0.9, 1)); k.box(0.17, 0.40, 0.46, suit, B @ T(-0.33, 0, 0.25)); k.box(0.10, 0.30, 0.10, grey, B @ T(-0.33, 0, 0.51)); k.box(0.075, 0.23, 0.15, grey, B @ T(0.295, 0, 0.27) @ R("Y", -6))
        for i, c in enumerate(("#ff3b30", "#ffd23f", "#3ddc84")): k.box(0.02, 0.036, 0.036, mat("btn" + str(i), c, 0.4, emit=0.5), B @ T(0.338, -0.065 + 0.065 * i, 0.295))
        k.box(0.02, 0.15, 0.022, dark, B @ T(0.336, 0, 0.235)); k.lathe([(0.205, 0.50), (0.225, 0.515), (0.225, 0.555), (0.205, 0.57)], grey, B, 14); sleeve, cuff, leg, boot, hand = suit, org, suit, grey, grey
        for sg in (1, -1): k.tube([at(-0.25, sg * 0.10, 0.14), at(-0.05, sg * 0.33, 0.06), at(0.20, sg * 0.24, 0.14), at(0.29, sg * 0.09, 0.22)], 0.017, dark, 6)
    # ---- legs, arms
    for sg, f, kn, toe in ((1, p["fL"], p["kL"], p["toe"][0]), (-1, p["fR"], p["kR"], p["toe"][1])):
        a, b = B @ Vector((0, sg * 0.125, -0.05)), Vector(f) + Vector((0, 0, 0.13)); m = bend(a, b, 0.23, 0.22, kn); bi = B.inverted() @ b; k.hidden = getattr(k, "hidden", 0) + int(-0.12 < bi.z < 0.45 and math.hypot(bi.x / 0.9, bi.y) < 0.27 * fat); k.limb(a, m, 0.108 * fat, 0.088 * fat, leg, 8, 0.03); k.limb(m, b, 0.090 * fat, 0.085 * fat, leg, 8, 0.03); F = ankle(b, (m - b).normalized(), R("Z", sg * 9) @ R("Y", toe)); U = T(*b) @ (m - b).normalized().to_track_quat("Z", "Y").to_matrix().to_4x4()
        k.lathe([(0.080 * fat, -0.13), (0.086 * fat, -0.06), (0.080 * fat, 0.0)], boot, F, 9); k.ball(0.093 * fat, boot, T(*b), 2, 0.02); k.lathe([(0.088 * fat, 0.0), (0.095 * fat, 0.05), (0.110 * fat, 0.075), (0.110 * fat, 0.10)], boot, U, 9); k.ball((0.135 * fat, 0.082 * fat, 0.075 * fat), boot, F @ T(0.075, 0, -0.068), 2, 0.03)
        if outfit == "astronaut": k.lathe([(0.105, -0.02), (0.112, 0.0), (0.105, 0.02)], mat("suitgrey", "#9aa0a6"), T(*m), 9)
    for sg, h, e in ((1, p["L"], p["eL"]), (-1, p["R"], p["eR"])):
        a = at(0.0, sg * 0.225 * (1.12 if fat > 1 else 1), 0.415); h = Vector(h); m = bend(a, h, 0.24, 0.23, B.to_3x3() @ Vector(e)); k.ball(0.092 * fat, sleeve, T(*a), 2, 0.03); k.limb(a, m, 0.086 * fat, 0.072 * fat, sleeve, 7, 0.04); w = m.lerp(h, 0.80); k.limb(m, w, 0.074 * fat, 0.066 * fat, sleeve, 7, 0.04); d = (h - m).normalized(); Q = d.to_track_quat("X", "Z").to_matrix().to_4x4()
        k.limb(w - d * 0.018, w + d * 0.022, 0.078 * fat, 0.078 * fat, cuff, 8); k.ball((0.074 * fat, 0.056 * fat, 0.062 * fat), hand, T(*h) @ Q, 2, 0.03); k.ball((0.038, 0.024, 0.026), hand, T(*h) @ Q @ T(0.012, -sg * 0.05 * fat, 0.030) @ R("Z", -sg * 25), 1, 0.02)
    # ---- the head
    k.lathe([(0.10, -0.06), (0.10, 0.06)], skin, H, 8); k.ball((0.232, 0.225, 0.262), skin, H @ T(0, 0, 0.265), 2, 0.018); k.ball((0.070, 0.074, 0.064), C["nose"], H @ T(0.262, 0, 0.232), 2, 0.03)
    for sg in (1, -1): k.ball((0.035, 0.03, 0.055), skin, H @ T(0.0, sg * 0.235, 0.27), 1, 0.02)
    G = Vector(p["gaze"]).normalized(); re = 0.083 * (1 + 0.16 * p["wide"])
    pf = max(p["puff"], 0.0); w = min(pf / 0.5, 1.0); w = w * w * (3 - 2 * w); fit = max(float(p["fit"]), w); lids = ((p["lid"] - w * max(p["lid"] - 0.50, 0), 1), (p["low"] - w * max(p["low"] - 0.20, 0), -1))      # puffed cheeks: everything comes and goes with pf, nothing is switched
    for sg in (1, -1):
        c = Vector((0.186, sg * 0.088, 0.332)); g = (G + Vector((0, -sg * (0.05 + p["cross"]), 0))).normalized(); k.eyeball(re, C["white"], H @ T(*c)); q = 1 - 0.30 * p["wide"]
        for r_, a_, m_ in ((1.010, 35 * q, "iris"), (1.022, 20 * q, "black")): k.cap(re * r_, a_, C[m_], (0, 0, 0), g).matrix_basis = H @ T(*c) @ g.to_track_quat("Z", "Y").to_matrix().to_4x4()
        z = (g + Vector((0, 0.20, 0.24))).normalized(); k.cap(re * 1.034, 6.5, C["glint"], (0, 0, 0), z).matrix_basis = H @ T(*c) @ z.to_track_quat("Z", "Y").to_matrix().to_4x4()
        for lid, u in lids:                       # 0 = open, 1 = shut
            if lid > 0: q_ = Vector((math.sin(math.radians(90 * lid)) - 0.25, 0, u * math.cos(math.radians(90 * lid)))).normalized(); k.cap(re * 1.075, 62, skin, (0, 0, 0), q_, 14, 5, False).matrix_basis = H @ T(*c) @ q_.to_track_quat("Z", "Y").to_matrix().to_4x4()
        if fit: brow(k, H, sg, p, fit, C["hair"], p["hat"] and outfit != "astronaut")
        else: k.box(0.042, 0.125, 0.036, C["hair"], H @ T(0.252, sg * 0.092, 0.428 + p["browz"]) @ R("X", sg * -p["brow"]) @ R("Z", sg * 12), 0.8)
    # beard: a grid wrapped round the lower half of the face, zigzag below
    n = 13; rows = [(0.238, 0.262, 0.0), (0.262, 0.175, 0.01), (0.268, 0.085, 0.02), (0.225, 0.000, 0.03), (0.125, -0.075, 0.035)]; v = []; edge = []; gr = np.random.default_rng(9); drop = 0.05 * p["mouth"]
    for j, (r, z, f_) in enumerate(rows):
        for i in range(n): a = math.radians(-112 + 224 * i / (n - 1)); fr = math.cos(a); zz = z + (0.030 if i % 2 else -0.012) * (j == 4) - (0.055 * max(0, fr) if j == 0 else 0) + gr.normal(0, 0.004) - drop * (j > 1); rr = r * (1 + gr.normal(0, 0.02)); g = pf * swell(math.degrees(a)); rr += (0.080, 0.098, 0.066, 0.012, 0)[j] * g; zz -= (0.088, 0.062, 0.018, 0, 0)[j] * g; v.append((rr * fr + f_, rr * math.sin(a), zz)); edge += [(math.degrees(a), rr, zz)] * (j == 0)
    f = [(j * n + i, (j + 1) * n + i, (j + 1) * n + i + 1, j * n + i + 1) for j in range(4) for i in range(n - 1)] + [tuple(4 * n + i for i in range(n))]; k.add(v, f, C["hair"], H)
    def out(x, y, z, dz=0.0):                                               # a point of the moustache, carried along by the cheek under it
        if not pf: return H @ Vector((x, y, z))
        g = pf * swell(math.degrees(math.atan2(y, x))); q = 1 + (0.112 * g + 0.012 * pf) / math.hypot(x, y); return H @ Vector((x * q, y * q, z + (0.018 + dz) * pf))
    for sg in (1, -1): k.limb(out(0.285, sg * 0.015, 0.178), out(0.245, sg * 0.125, 0.150, 0.006), 0.040, 0.034, C["hair"], 6); k.limb(out(0.247, sg * 0.120, 0.150, 0.006), out(0.205, sg * 0.190, 0.195 + 0.02 * p["mouth"], 0.004), 0.033, 0.010, C["hair"], 6)
    if p["mouth"] > 0:
        q = p["mouth"] * (1 - w); e = 1 - fit * (1 - min(q / 0.30, 1.0)); back = (1 - e) ** (2 if p.get("clear") else 1); X = H @ T(-0.075 * back, 0, 0.02 * (1 - e)); e = max(e, 0.05)      # e: with fit the mouth opens and shuts softly instead of being there at once
        k.ball((0.055, (0.075 + 0.02 * q) * e, (0.022 + 0.055 * q) * e), C["mouth"], X @ T(0.262, 0, 0.098 - 0.03 * q), 2, 0); k.ball((0.035, 0.05 * e, (0.02 + 0.016 * q) * e), C["tongue"], X @ T(0.288 - 0.05 * back, 0, 0.070 - 0.055 * q), 2, 0); k.box(0.02, 0.085 * e, 0.020 * e, C["teeth"], X @ T(0.302 - 0.05 * back, 0, 0.110 - 0.004 * q))
    if pf:
        az = [q[0] for q in edge]
        for sg in (1, -1):                                                 # the cheek: skin from the edge of the beard up to below the eye, blown out
            A = np.linspace(10, 100, 19); U = np.linspace(0, 1, 9); v, ro = [], []
            for a in A:
                b, zb = (float(np.interp(sg * a, az, [q[i] for q in edge])) for i in (1, 2)); g = pf * swell(a); zt = 0.292 + 0.014 * g; rt = 0.230 * math.sqrt(1 - ((zt - 0.265) / 0.262) ** 2) - 0.014
                for u in U: z = zb - 0.012 + (zt - zb + 0.012) * u; rr = (b - 0.010) * (1 - u) + rt * u + (0.082 * g - 0.014 * (1 - w)) * math.sin(math.pi * u ** 0.85); v.append((rr * math.cos(math.radians(a)), sg * rr * math.sin(math.radians(a)), z)); ro.append(min(1.0 * g * math.sin(math.pi * u ** 0.8) ** 2, 1))
            m_ = len(U); f = [(i * m_ + j, (i + 1) * m_ + j, (i + 1) * m_ + j + 1, i * m_ + j + 1)[::sg] for i in range(len(A) - 1) for j in range(m_ - 1)]; o = k.quiet(0, v, f, cheek(p["blue"]), H, smooth=True); o.data.attributes.new("rosy", "FLOAT", "POINT").data.foreach_set("value", np.array(ro, np.float32))
        X = H @ T(0.232 + 0.072 * w + 0.012 * pf, 0, 0.126) @ R("Y", 90); q = 0.35 + 0.65 * w; k.quiet(0, *ring(0.025 * q, 0.0145 * q, 16, 8), C["nose"], X, smooth=True); k.quiet(0, *ring(0.0100 * q, 0.0120 * q, 12, 6), C["mouth"], X, smooth=True)      # lips: a small round o
    k.lathe([(0.247, 0.225), (0.252, 0.32), (0.236, 0.42), (0.165, 0.505), (0.05, 0.545)], C["hair"], H, 10, (1.0, 0.97), a0=78, a1=282, caps=False)
    if outfit == "astronaut":                                              # the hair is an open shell: close it towards the face (the farmer's: film_pirate.py)
        v, f = [], []
        for sg in (1, -1):
            o = len(v)
            for r, z in ((0.247, 0.150), (0.252, 0.32), (0.236, 0.42), (0.165, 0.505), (0.05, 0.545)): y = 0.225 * math.sqrt(max(1 - (0.050 / 0.232) ** 2 - ((z - 0.265) / 0.262) ** 2, 0)); v += [(r * math.cos(math.radians(78)), sg * r * math.sin(math.radians(78)) * 0.97, z), (0.050, sg * y * 0.88, min(z, 0.52))]
            f += [(o + 2 * j, o + 2 * j + 1, o + 2 * j + 3, o + 2 * j + 2) for j in range(4)]
        k.add(v, f, C["hair"], H)
    if not p["hat"] or outfit == "astronaut": k.lathe([(0.246, 0.40), (0.200, 0.475), (0.10, 0.535), (0.02, 0.55)], C["hair"], H, 10, jit=0.02); [k.limb(H @ Vector((0.05 - 0.05 * i, 0.03 * (i - 1), 0.52)), H @ Vector((0.13 - 0.07 * i, 0.06 * (i - 1), 0.64 - 0.02 * i)), 0.045, 0.008, C["hair"], 5) for i in range(3)]
    if outfit == "pirate" and p["hat"]: tricorn(k, H @ T(-0.01, 0, 0.415) @ R("Y", -5)); k.tube([H @ (Vector((0.01, 0.245, 0.20)) + 0.032 * Vector((math.cos(a), 0, math.sin(a)))) for a in np.linspace(0, 2 * math.pi, 10, endpoint=False)], 0.008, mat("gold", "#e0a526", 0.35, 0.9), 5, True)
    if outfit == "farmer" and p["hat"]: strawhat(k, H @ T(-0.01, 0, 0.415) @ R("Y", -7)); k.tube([H @ Vector((0.292, -0.045, 0.125)), H @ Vector((0.37, -0.10, 0.112)), H @ Vector((0.45, -0.145, 0.085))], 0.0065, mat("straw", "#dcb45a", 0.8), 5)
    if p["helmet"]: helmet(k, H @ T(0, 0, 0.265))
    if p["sockets"] > 0: sockets(k, H, re, p["sockets"])
    if k.hidden: print("WARNING", name, outfit, "a foot is inside the body")
    k.B, k.H = B, H; return k

def tricorn(k, M):
    felt, gold = mat("felt", "#1b1a20", 0.85), mat("gold", "#e0a526", 0.35, 0.9); k.lathe([(0.232, -0.01), (0.228, 0.06), (0.205, 0.13), (0.13, 0.165)], felt, M, 12); n = 24; e = []
    def at(a, t): c = 0.5 + 0.5 * math.cos(3 * a); r = 0.225 + t * (0.075 + 0.150 * c); z = 0.005 + t * (0.175 - 0.150 * c); return (r * math.cos(a), r * math.sin(a), z)
    A = np.linspace(0, 2 * math.pi, n, endpoint=False); v = [at(a, t) for t in (0, 0.5, 1) for a in A]; f = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(2) for i in range(n)]; v2 = [(x * 0.985, y * 0.985, z + 0.013) for x, y, z in v]; k.add(v + v2, f + [tuple(q + len(v) for q in g)[::-1] for g in f], felt, M); k.tube([at(a, 1.0) for a in A], 0.013, gold, 5, True, M)

def strawhat(k, M):
    st, band = mat("straw", "#dcb45a", 0.8), mat("band", "#9c2f28"); w = lambda a, j: (1, 0.022 * math.sin(2 * a + 0.6) * (j in (1, 2)) + 0.016 * math.sin(5 * a) * (j in (1, 2))); k.lathe([(0.232, 0.008), (0.43, 0.012), (0.42, 0.028), (0.235, 0.018), (0.225, 0.10), (0.20, 0.17), (0.12, 0.195), (0.003, 0.200)], st, M, 16, caps=False, wob=w); k.lathe([(0.243, 0.022), (0.241, 0.030), (0.234, 0.072), (0.230, 0.076)], band, M, 16, caps=False)

def shine():
    """soft white streak on glass"""
    if "shine" in _m: return _m["shine"]
    m = bpy.data.materials.new("shine"); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); o = nt.nodes.new("ShaderNodeOutputMaterial"); t = nt.nodes.new("ShaderNodeBsdfTransparent"); e = nt.nodes.new("ShaderNodeEmission"); e.inputs[0].default_value = (1, 0.93, 0.78, 1); e.inputs[1].default_value = 0.9; x = nt.nodes.new("ShaderNodeMixShader"); x.inputs[0].default_value = 0.55; nt.links.new(t.outputs[0], x.inputs[1]); nt.links.new(e.outputs[0], x.inputs[2]); nt.links.new(x.outputs[0], o.inputs[0]); _m["shine"] = m; return m

def helmet(k, M):
    """round glass in a white shell, open at the front; middle at 0"""
    sh, gr, org = mat("suit", "#eceae4", 0.65), mat("suitgrey", "#9aa0a6", 0.6), mat("suitorange", "#ff6a13", 0.55); n, q, r = 16, 9, 0.385; v = [(-r * math.cos(t), r * math.sin(t) * math.cos(b), r * math.sin(t) * math.sin(b)) for t in np.radians(np.linspace(4, 118, q)) for b in np.linspace(0, 2 * math.pi, n, endpoint=False)]; f = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(q - 1) for i in range(n)] + [tuple(range(n))[::-1]]; o = k.add(v, f, sh, M); md = o.modifiers.new("t", "SOLIDIFY"); md.thickness = 0.022; md.offset = -1
    t = math.radians(118); k.tube([(-r * math.cos(t) * 0.99, r * math.sin(t) * 0.99 * math.cos(b), r * math.sin(t) * 0.99 * math.sin(b)) for b in np.linspace(0, 2 * math.pi, 20, endpoint=False)], 0.024, gr, 6, True, M); k.eyeball(r * 0.955, glass(), M); [k.tube([M @ (r * 0.972 * Vector((math.cos(math.radians(e_)) * math.cos(math.radians(z_)), math.cos(math.radians(e_)) * math.sin(math.radians(z_)), math.sin(math.radians(e_))))) for e_ in np.linspace(e0, e1, 9)], [w_ * math.sin(math.pi * (0.10 + 0.80 * q / 8)) for q in range(9)], shine(), 6) for z_, e0, e1, w_ in ((-41, 4, 40, 0.017), (-31, 24, 43, 0.010))]; k.lathe([(0.20, -0.385), (0.232, -0.37), (0.232, -0.315), (0.215, -0.30)], gr, M, 14, caps=False)
    for sg in (1, -1): k.lathe([(0.085, 0), (0.085, 0.035), (0.06, 0.05)], gr, M @ T(-0.03, sg * 0.365, 0) @ R("X", -sg * 90), 10); k.lathe([(0.045, 0.04), (0.045, 0.062)], org, M @ T(-0.03, sg * 0.365, 0) @ R("X", -sg * 90), 8)
    k.box(0.13, 0.05, 0.035, org, M @ T(-0.03, 0, 0.388)); k.limb(M @ Vector((-0.14, 0.17, 0.30)), M @ Vector((-0.17, 0.22, 0.47)), 0.012, 0.007, gr, 5); k.ball(0.022, org, M @ T(-0.17, 0.22, 0.48), 1, 0)

def anchor(M=None, name="anchor", root=None, size=1.0):
    """old ship's anchor, ring at the top, 0.8 high; the arms lie in the y-z plane, the bar goes along x"""
    k = Kit(name, root, 11); M = (M or Matrix()) @ S(size); fe, wd, rs = mat("iron", "#3b4148", 0.45, 0.75), mat("stock", "#8a5a34"), mat("iron2", "#59616a", 0.4, 0.8); k.limb(M @ Vector((0, 0, 0.02)), M @ Vector((0, 0, 0.72)), 0.040 * size, 0.028 * size, fe, 6); k.tube([(0, 0.075 * math.cos(a), 0.775 + 0.075 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 12, endpoint=False)], 0.017, rs, 6, True, M); k.box(0.56, 0.055, 0.055, wd, M @ T(0, 0, 0.62)); [k.box(0.035, 0.066, 0.066, rs, M @ T(x, 0, 0.62)) for x in (-0.20, 0.20)]
    A = np.radians(np.linspace(-68, 68, 13)); k.tube([(0, 0.34 * math.sin(a), 0.34 - 0.34 * math.cos(a)) for a in A], [0.022 + 0.022 * math.cos(a * 1.25) for a in A], fe, 6, False, M)
    for sg in (1, -1): a = math.radians(66) * sg; X = M @ T(0, 0.34 * math.sin(a), 0.34 - 0.34 * math.cos(a)) @ R("X", math.degrees(a)); k.prism([(-0.085, -0.10), (0.085, -0.10), (0.065, 0.02), (0, 0.125), (-0.065, 0.02)], 0.026, rs, X @ (R("Z", 0) if sg > 0 else R("Z", 180)) @ T(0, 0.0, 0.030))
    k.ring = M @ Vector((0, 0, 0.85)); return k

def rope(pts, r=0.013, col="#f5b400", n=6, name="rope", smooth_=8):
    """a cord through the points"""
    from gs_models import smooth_path
    k = Kit(name); p = np.array([tuple(q) for q in pts], float)
    if len(p) > 2 and smooth_: q = []; m = len(p); [q.append(0.5 * ((2 * p[i]) + (-p[max(i - 1, 0)] + p[i + 1]) * t + (2 * p[max(i - 1, 0)] - 5 * p[i] + 4 * p[i + 1] - p[min(i + 2, m - 1)]) * t * t + (-p[max(i - 1, 0)] + 3 * p[i] - 3 * p[i + 1] + p[min(i + 2, m - 1)]) * t ** 3)) for i in range(m - 1) for t in np.linspace(0, 1, smooth_, endpoint=False)]; q.append(p[-1]); p = np.array(q)
    k.tube(p, r, mat("cord" + col, col, 0.75, vary=0.22), n); return k

def boat(root=None):
    """little rowing boat, bow along +x, 2.1 long, water line at z = 0"""
    k = Kit("boat", root, 21); W = [mat("plank%d" % i, c, 0.75) for i, c in enumerate(("#9a6338", "#8a5530", "#a8703f", "#7d4b2a"))]; trim, dark = mat("trim", "#e9dfc6"), mat("plankin", "#6d4327"); L, nx = 2.1, 11; X = np.linspace(-0.5, 0.5, nx)
    hw = lambda t: 0.50 * max(0.0, (1 - max(0, (t + 0.08) / 0.58) ** 2.3)) * (0.80 + 0.20 * min(1, (t + 0.5) / 0.3)); top = lambda t: 0.30 + 0.10 * (2 * t) ** 2 + (0.06 if t > 0.3 else 0) * (t - 0.3) / 0.2; bot = lambda t: -0.17 + 0.13 * max(0, (t - 0.2) / 0.3) ** 2 + 0.05 * max(0, (-t - 0.3) / 0.2); sec = [(0.16, 0.0), (0.62, 0.16), (0.88, 0.42), (0.98, 0.70), (1.03, 1.0)]
    P = lambda t, j, g=1.0: (t * L, (max(hw(t), 0.012) * sec[j][0]) * g, bot(t) + (top(t) - bot(t)) * sec[j][1])
    for sg in (1, -1):
        for j in range(4):                                             # each plank lies a little over the one below
            a = [P(t, j) for t in X]; b = [P(t, j + 1) for t in X]; o = 0.016; v = [(x, sg * (y + o * 1.4), z - 0.016) for x, y, z in a] + [(x, sg * (y + 0.004), z) for x, y, z in b] + [(x, sg * max(y - 0.018, 0), z) for x, y, z in a] + [(x, sg * max(y - 0.018, 0), z) for x, y, z in b]; n = nx; f = []
            for i in range(n - 1): f += [(i, i + 1, n + i + 1, n + i), (2 * n + i, 3 * n + i, 3 * n + i + 1, 2 * n + i + 1), (i, 2 * n + i, 2 * n + i + 1, i + 1), (n + i, n + i + 1, 3 * n + i + 1, 3 * n + i)]
            k.add(v, f if sg > 0 else [q[::-1] for q in f], W[(j + (sg > 0)) % 4])
        k.tube([(x, sg * (y + 0.004), z + 0.012) for x, y, z in (P(t, 4) for t in X)], 0.026, trim, 6)
    v = [(x, sg * y, z + 0.01) for sg in (1, -1) for x, y, z in (P(t, 0) for t in X)]; k.add(v, [(i, i + 1, nx + i + 1, nx + i) for i in range(nx - 1)], dark); t = -0.5; q = [P(t, j) for j in range(5)]; k.prism([(y, z) for x, y, z in q] + [(-y, z) for x, y, z in q[::-1]], 0.04, W[1], T(-L / 2, 0, 0) @ Matrix(((0, 0, 1, 0), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1)))); k.tube([P(0.5, j) for j in range(5)], 0.03, trim, 6)
    fl_ = [(t * L, hw(t) * 0.90, 0.105) for t in X[:-1]]; m_ = len(fl_); k.add([(x, sg * y, z) for sg in (1, -1) for x, y, z in fl_], [(i, i + 1, m_ + i + 1, m_ + i) for i in range(m_ - 1)][::1], dark)
    for x, w in ((-0.56, 0.78), (0.12, 0.92)): k.box(0.20, w, 0.035, W[2], T(x, 0, 0.17))
    k.limb((0.52, 0, -0.1), (0.52, 0, 1.75), 0.036, 0.022, W[1], 7); k.limb((0.52, -0.42, 1.42), (0.52, 0.42, 1.42), 0.020, 0.016, W[0], 6); sail = mat("sail", "#efe3c4", 0.9); n, m = 7, 6; v = [(0.52 + 0.045 + 0.10 * math.sin(math.pi * j / (m - 1)) * (0.6 + 0.4 * math.cos(i)), (-0.40 + 0.80 * i / (n - 1)) * (0.93 + 0.12 * j / (m - 1)), 1.40 - 0.72 * j / (m - 1) + (0.045 if (i % 2 and j == m - 1) else 0)) for j in range(m) for i in range(n)]; o = k.add(v, [(j * n + i, (j + 1) * n + i, (j + 1) * n + i + 1, j * n + i + 1) for j in range(m - 1) for i in range(n - 1)], sail); md = o.modifiers.new("t", "SOLIDIFY"); md.thickness = 0.008
    k.box(0.012, 0.17, 0.15, mat("patch", "#b8322c"), T(0.645, 0.14, 1.02) @ R("X", 12)); fl = mat("felt", "#1b1a20", 0.85); v = [(0.52 - 0.02 - 0.34 * i / 5, 0.03 * math.sin(i * 1.3), z + 0.012 * math.sin(i * 1.1)) for z in (1.72, 1.53) for i in range(6)]; o = k.add(v, [(i, i + 1, 7 + i, 6 + i) for i in range(5)], fl); md = o.modifiers.new("t", "SOLIDIFY"); md.thickness = 0.008; bone = mat("bone", "#f2eee2", 0.6)
    for sg in (1, -1):                                          # skull on both sides of the flag
        X = T(0.340, 0.003, 1.640) @ R("Z", 29) @ T(0, sg * 0.010, 0); k.ball((0.066, 0.012, 0.056), bone, X, 2, 0); k.box(0.066, 0.018, 0.036, bone, X @ T(0, 0, -0.058)); [k.ball((0.018, 0.006, 0.019), fl, X @ T(e, sg * 0.011, 0.0), 1, 0) for e in (-0.026, 0.026)]; k.ball((0.007, 0.006, 0.011), fl, X @ T(0, sg * 0.011, -0.026), 1, 0)
    return k

def cart(root=None):
    """wooden cart, forward = +x, deck at 0.50, wheels on the ground"""
    k = Kit("cart", root, 31); W = [mat("plank%d" % i, c, 0.75) for i, c in enumerate(("#9a6338", "#8a5530", "#a8703f", "#7d4b2a"))]; fe = mat("iron", "#3b4148", 0.45, 0.75)
    for i in range(6): k.box(1.36 + 0.03 * ((i * 7) % 3 - 1), 0.135, 0.045, W[i % 4], T(0, -0.36 + 0.144 * i, 0.50) @ R("Z", 0.5 * ((i * 5) % 3 - 1)))
    for x in (-0.45, 0.45): k.box(0.09, 0.84, 0.07, W[3], T(x, 0, 0.445)); k.limb((x, -0.53, 0.30), (x, 0.53, 0.30), 0.028, 0.028, fe, 6); [k.box(0.07, 0.07, 0.16, W[1], T(x, y, 0.36)) for y in (-0.32, 0.32)]
    for x in (-0.62, 0.62):
        for y in (-0.40, 0.40): k.box(0.055, 0.055, 0.26, W[1], T(x, y, 0.64))
    for y in (-0.40, 0.40): k.box(1.34, 0.035, 0.075, W[2], T(0, y * 1.06, 0.70) @ R("Y", 1.5 * np.sign(y)))
    k.limb((0.66, 0, 0.44), (1.30, 0, 0.16), 0.032, 0.026, W[0], 6); k.box(0.05, 0.34, 0.05, W[1], T(1.28, 0, 0.17)); k.wheels = []
    for x in (-0.45, 0.45):
        for sg in (1, -1):
            M = T(x, sg * 0.49, 0.30) @ R("Y", 13 * (x > 0) + 7 * sg); n = 12; a = np.linspace(0, 2 * math.pi, n, endpoint=False); v = [(r * math.cos(q), y, r * math.sin(q)) for r, y in ((0.30, -0.03), (0.30, 0.03), (0.235, 0.03), (0.235, -0.03)) for q in a]; f = [(j * n + i, ((j + 1) % 4) * n + i, ((j + 1) % 4) * n + (i + 1) % n, j * n + (i + 1) % n) for j in range(4) for i in range(n)]; k.add(v, f, W[1], M); [k.limb(M @ Vector((0, 0, 0)), M @ Vector((0.25 * math.cos(q), 0, 0.25 * math.sin(q))), 0.019, 0.016, W[2], 5) for q in np.linspace(0, 2 * math.pi, 8, endpoint=False)]; k.lathe([(0.055, -0.05), (0.06, -0.02), (0.06, 0.03), (0.035, 0.055)], W[3], M @ R("X", -90 * sg), 8)
    return k

def alien(pose=None, root=None):
    """little green Martian: big round head, pointed chin, black almond eyes, three fingers. pose: gaze, L, R, lean, mouth, wide"""
    p = dict(gaze=(1, 0, 0), L=(0.12, 0.24, 0.22), R=(0.12, -0.24, 0.22), lean=(0, 0, 0), mouth=0.0, wide=0.0, lid=0.1, head=(0, 0, 0)); p.update(pose or {}); k = Kit("alien", root, 41); gn, gd, gl = mat("alien", "#5fc23f", 0.5, vary=0.10), mat("alien2", "#3f8f35", 0.55), mat("alien3", "#c9f27b", 0.45, emit=0.25); C = colours(); B = T(0, 0, 0.20) @ R("Z", p["lean"][2]) @ R("Y", p["lean"][1]) @ R("X", p["lean"][0]); H = B @ T(0, 0, 0.29) @ R("Z", p["head"][2]) @ R("Y", p["head"][1]) @ R("X", p["head"][0])
    k.lathe([(0.075, -0.06), (0.125, 0.03), (0.13, 0.11), (0.095, 0.21), (0.05, 0.28)], gn, B, 9, (0.9, 1)); k.ball((0.095, 0.10, 0.12), mat("alienbelly", "#a5dd7d", 0.5), B @ T(0.040, 0, 0.085), 2, 0.02)
    for sg in (1, -1): k.limb(B @ Vector((0, sg * 0.06, -0.02)), (0.0, sg * 0.075, 0.05), 0.042, 0.036, gn, 6); k.ball((0.075, 0.05, 0.035), gd, T(0.03, sg * 0.08, 0.035), 1, 0.02); a = B @ Vector((0, sg * 0.10, 0.20)); h = Vector(p["L"] if sg > 0 else p["R"]); m = bend(a, h, 0.14, 0.14, (-0.4, sg, -0.4)); k.limb(a, m, 0.034, 0.028, gn, 6); k.limb(m, h, 0.028, 0.024, gn, 6); d = (h - m).normalized(); Q = T(*h) @ d.to_track_quat("X", "Z").to_matrix().to_4x4(); k.ball(0.036, gn, Q, 1, 0.02); [k.limb(Q @ Vector((0.01, 0.02 * i, 0)), Q @ Vector((0.075, 0.042 * i, 0.01)), 0.016, 0.013, gd, 5) for i in (-1, 0, 1)]
    # head: big round skull, pointed chin; two slanted black almond eyes, one tiny mouth
    P = [(0.012, -0.055), (0.042, -0.040), (0.082, 0.005), (0.128, 0.065), (0.176, 0.135), (0.214, 0.215), (0.233, 0.300), (0.226, 0.385), (0.190, 0.460), (0.120, 0.515), (0.035, 0.538)]; X = H @ T(0.030, 0, 0); k.lathe(P, gn, X, 14, (0.90, 1.0), jit=0.012); rz = lambda z: float(np.interp(z, [q[1] for q in P], [q[0] for q in P])); G = Vector(p["gaze"]).normalized(); w = 1 + 0.13 * p["wide"]
    def on(az, z, out=0.0): q = rz(z) + out; return Vector((0.90 * q * math.cos(math.radians(az)), q * math.sin(math.radians(az)), z))
    for sg in (1, -1):
        c = on(sg * 38, 0.215, -0.012); n_ = Vector((math.cos(math.radians(sg * 33)), math.sin(math.radians(sg * 33)), -0.10)).normalized(); E_ = X @ T(*c) @ n_.to_track_quat("X", "Z").to_matrix().to_4x4() @ R("X", sg * 33); nn, mm = 30, 15; v = []        # own axes: x out of the face, y along the eye
        for i in range(mm + 1):
            u = -1 + 2 * i / mm; th = (1 - u * u) ** 0.5 * (1 - 0.30 * (u * -sg) - 0.10 * u * u); v += [(0.040 * w * th * math.cos(b), 0.118 * w * u, 0.070 * w * (1 - 0.0 * p["lid"]) * th * math.sin(b)) for b in np.linspace(0, 2 * math.pi, nn, endpoint=False)]
        k.add(v, [(i * nn + j_, (i + 1) * nn + j_, (i + 1) * nn + (j_ + 1) % nn, i * nn + (j_ + 1) % nn) for i in range(mm) for j_ in range(nn)][::1 if sg else 1], C["black"], E_, smooth=True); gl_ = (E_.to_3x3().inverted() @ (H.to_3x3() @ G)); a_, b_ = max(-0.5, min(0.5, 0.62 * gl_.y)), max(-0.45, min(0.45, 0.25 + 0.5 * gl_.z))
        for da, db, rr in ((a_, b_, 0.021), (a_ - 0.20 * sg, b_ - 0.42, 0.010)): h_ = math.sqrt(max(0.05, 1 - da * da - db * db)); k.ball((0.004, rr * w, rr * w), C["glint"], E_ @ T(0.040 * w * h_ * (1 - 0.30 * (da * -sg)), 0.118 * w * da, 0.070 * w * db), 2, 0)
        k.ball((0.004, 0.007, 0.009), gd, X @ T(*on(sg * 9, 0.095, 0.002)), 1, 0)
    q = p["mouth"]; k.ball((0.014, 0.026 + 0.010 * q, 0.006 + 0.030 * q), C["mouth"], X @ T(*on(0, 0.030, 0.000)), 2, 0)
    k.H = H; return k
