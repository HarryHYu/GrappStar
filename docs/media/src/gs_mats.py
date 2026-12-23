"""Materials for the pictures: everything is procedural (no picture files). Object space, metres."""
import bpy, math

MATS = {}
OPT = dict(bevel=True, layers=1.0, bevel_samples=4)      # set by the shot before anything is built


def srgb(h, a=1.0):
    h = h.lstrip("#"); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple([x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c] + [a])


class N:
    """short node builder"""
    def __init__(s, name):
        m = bpy.data.materials.new(name)
        try: m.use_nodes = True
        except Exception: pass
        s.m, s.nt = m, m.node_tree
        for n in list(s.nt.nodes): s.nt.nodes.remove(n)
        s.out = s.nt.nodes.new("ShaderNodeOutputMaterial"); s._c = {}
        MATS[name] = m

    def node(s, kind, **p):
        n = s.nt.nodes.new(kind)
        for k, v in p.items(): setattr(n, k, v)
        return n

    def put(s, sock, x):
        if isinstance(x, (int, float, tuple, list)): sock.default_value = x
        else: s.nt.links.new(x, sock)

    def math(s, op, a, b=None, c=None, clamp=False):
        n = s.node("ShaderNodeMath", operation=op, use_clamp=clamp)
        for i, x in enumerate((a, b, c)):
            if x is not None: s.put(n.inputs[i], x)
        return n.outputs[0]

    def add(s, a, b): return s.math("ADD", a, b)
    def sub(s, a, b): return s.math("SUBTRACT", a, b)
    def mul(s, a, b): return s.math("MULTIPLY", a, b)

    def mix(s, f, a, b, blend="MIX"):
        n = s.node("ShaderNodeMix", data_type="RGBA", blend_type=blend)
        I = {q.identifier: q for q in n.inputs}
        s.put(I["Factor_Float"], f); s.put(I["A_Color"], a); s.put(I["B_Color"], b)
        return [q for q in n.outputs if q.identifier == "Result_Color"][0]

    def mixf(s, f, a, b): return s.add(s.mul(a, s.sub(1.0, f)), s.mul(b, f))

    def vm(s, op, a, b=None, scale=None):
        n = s.node("ShaderNodeVectorMath", operation=op); s.put(n.inputs[0], a)
        if b is not None: s.put(n.inputs[1], b)
        if scale is not None: s.put(n.inputs["Scale"], scale)
        return n.outputs["Value"] if op in ("DOT_PRODUCT", "LENGTH", "DISTANCE") else n.outputs["Vector"]

    def obj(s):
        if "o" not in s._c: s._c["o"] = s.node("ShaderNodeTexCoord").outputs["Object"]
        return s._c["o"]

    def mm(s):
        if "mm" not in s._c: s._c["mm"] = s.vm("SCALE", s.obj(), scale=1000.0)
        return s._c["mm"]

    def geo(s):
        if "g" not in s._c: s._c["g"] = s.node("ShaderNodeNewGeometry")
        return s._c["g"]

    def noise(s, vec, scale=1.0, detail=2.0, rough=0.5, dim="3D", dist=0.0):
        n = s.node("ShaderNodeTexNoise", noise_dimensions=dim)
        n.inputs["Scale"].default_value = scale; n.inputs["Detail"].default_value = detail; n.inputs["Roughness"].default_value = rough; n.inputs["Distortion"].default_value = dist
        s.put(n.inputs["W" if dim == "1D" else "Vector"], vec)
        return n.outputs[0]

    def voro(s, vec, scale=1.0, feature="F1", out="Distance", rnd=1.0):
        n = s.node("ShaderNodeTexVoronoi", feature=feature); n.inputs["Scale"].default_value = scale; n.inputs["Randomness"].default_value = rnd
        s.put(n.inputs["Vector"], vec); return n.outputs[out]

    def remap(s, x, a, b, c=0.0, d=1.0, smooth=False):
        n = s.node("ShaderNodeMapRange", clamp=True)
        if smooth: n.interpolation_type = "SMOOTHSTEP"
        s.put(n.inputs["Value"], x)
        for k, v in (("From Min", a), ("From Max", b), ("To Min", c), ("To Max", d)): n.inputs[k].default_value = v
        return n.outputs["Result"]

    def ramp(s, f, stops):
        n = s.node("ShaderNodeValToRGB"); s.put(n.inputs["Fac"], f); cr = n.color_ramp
        while len(cr.elements) < len(stops): cr.elements.new(0.5)
        for e, (p, c) in zip(cr.elements, stops): e.position = p; e.color = c
        return n.outputs["Color"]

    def sep(s, v):
        n = s.node("ShaderNodeSeparateXYZ"); s.put(n.inputs[0], v); return n.outputs

    def comb(s, x, y, z):
        n = s.node("ShaderNodeCombineXYZ")
        for i, q in enumerate((x, y, z)): s.put(n.inputs[i], q)
        return n.outputs[0]

    def oattr(s, name, out="Fac"): return s.node("ShaderNodeAttribute", attribute_type="OBJECT", attribute_name=name).outputs[out]
    def attr(s, name, out="Fac"): return s.node("ShaderNodeAttribute", attribute_name=name).outputs[out]
    def rnd(s): return s.node("ShaderNodeObjectInfo").outputs["Random"]

    def bump(s, h, dist, strength=1.0, normal=None):
        n = s.node("ShaderNodeBump"); n.inputs["Strength"].default_value = strength; s.put(n.inputs["Distance"], dist); s.put(n.inputs["Height"], h)
        if normal is not None: s.put(n.inputs["Normal"], normal)
        return n.outputs["Normal"]

    def bevel(s, r):
        if not OPT["bevel"]: return None
        n = s.node("ShaderNodeBevel"); n.inputs["Radius"].default_value = r; n.samples = OPT["bevel_samples"]; return n.outputs["Normal"]

    def bsdf(s, **kw):
        b = s.node("ShaderNodeBsdfPrincipled")
        nm = dict(base="Base Color", metal="Metallic", rough="Roughness", ior="IOR", spec="Specular IOR Level", coat="Coat Weight", coat_rough="Coat Roughness", trans="Transmission Weight", aniso="Anisotropic",
                  aniso_rot="Anisotropic Rotation", sss="Subsurface Weight", sheen="Sheen Weight", sheen_rough="Sheen Roughness", alpha="Alpha", normal="Normal", emit="Emission Color", emit_s="Emission Strength", tint="Specular Tint", tangent="Tangent")
        for k, v in kw.items():
            if v is not None: s.put(b.inputs[nm[k]], v)
        return b

    def finish(s, shader):
        s.nt.links.new(shader.outputs[0] if hasattr(shader, "outputs") else shader, s.out.inputs["Surface"]); return s.m


def _print(n, layer=0.2):
    """relief of a 0.2 mm print in the part's own printing direction (object property print_up): height 0..1 on the walls, one value per layer, mask of the flat tops"""
    up = n.oattr("print_up", "Vector"); p = n.mm()
    z = n.vm("DOT_PRODUCT", p, up)
    k = n.math("DIVIDE", z, layer); fr = n.math("FRACT", k); cell = n.math("FLOOR", k)
    ridge = n.math("SQRT", n.math("MAXIMUM", 0.0, n.sub(1.0, n.math("POWER", n.sub(n.mul(fr, 2.0), 1.0), 2.0))))       # half round bead
    wn = n.node("ShaderNodeTexWhiteNoise", noise_dimensions="1D"); n.put(wn.inputs["W"], cell); per = wn.outputs["Value"]
    slow = n.noise(n.mul(z, 0.55), 1.0, 2.0, 0.6, dim="1D")
    vt = n.node("ShaderNodeVectorTransform", vector_type="NORMAL", convert_from="WORLD", convert_to="OBJECT"); n.put(vt.inputs[0], n.geo().outputs["True Normal"])
    face = n.math("ABSOLUTE", n.vm("DOT_PRODUCT", vt.outputs[0], up))
    top = n.remap(face, 0.93, 0.985); wall = n.sub(1.0, top)
    # flat tops: the last layer's lines, 45 degrees, 0.42 wide
    q = n.sep(p); s1 = n.add(n.add(q[0], q[1]), q[2])
    tl = n.math("FRACT", n.math("DIVIDE", s1, 0.42 * 1.4142)); tl = n.math("SQRT", n.math("MAXIMUM", 0.0, n.sub(1.0, n.math("POWER", n.sub(n.mul(tl, 2.0), 1.0), 2.0))))
    h = n.add(n.mul(wall, n.add(n.mul(ridge, 1.0), n.add(n.mul(per, 0.45), n.mul(slow, 0.8)))), n.mul(top, n.mul(tl, 0.55)))
    return h, per, slow, top, ridge


def _dirt(n, base, rough, amount=1.0):
    """dry soil on the part: object property dirt 0..1, more of it low down and in patches; with world height mask from property dirt_z (m)"""
    d = n.oattr("dirt"); obj = n.mm()
    pat = n.noise(obj, 0.16, 5.0, 0.68); fine = n.noise(obj, 1.9, 3.0, 0.7)
    wz = n.sep(n.geo().outputs["Position"])[2]; z0 = n.oattr("dirt_z")
    low = n.remap(n.sub(wz, z0), 0.0, 0.03, 1.0, 0.0, True)
    m = n.math("MULTIPLY", n.add(d, n.mul(low, n.mul(d, 1.3))), n.add(n.remap(pat, 0.42, 0.66), n.mul(n.remap(fine, 0.5, 0.75), 0.4)), clamp=True)
    m = n.mul(m, amount)
    soil = n.mix(fine, srgb("#4a3524"), srgb("#8a6b4a"))
    return n.mix(m, base, soil), n.mixf(m, rough, 0.95), m, fine


def ppacf():
    """black carbon fibre nylon: matt, layer lines, short fibres that catch the light"""
    if "ppacf" in MATS: return MATS["ppacf"]
    n = N("ppacf"); p = n.mm(); h, per, slow, top, ridge = _print(n)
    # short fibres: noise stretched along two directions
    q = n.sep(p)
    f1 = n.noise(n.comb(n.mul(q[0], 1.1), n.mul(q[1], 9.0), n.mul(q[2], 9.0)), 1.0, 1.0, 0.5)
    f2 = n.noise(n.comb(n.mul(q[0], 8.0), n.mul(q[1], 1.3), n.mul(q[2], 9.0)), 1.0, 1.0, 0.5)
    fib = n.math("MAXIMUM", n.remap(f1, 0.66, 0.76), n.remap(f2, 0.68, 0.78))
    grain = n.noise(p, 3.2, 3.0, 0.7)
    big = n.noise(p, 0.05, 3.0, 0.6)
    base = n.mix(grain, srgb("#141517"), srgb("#26282b"))
    base = n.mix(n.mul(per, 0.25), base, srgb("#303235"))
    base = n.mix(n.mul(fib, 0.55), base, srgb("#6b7076"))
    rough = n.add(0.41, n.add(n.mul(n.sub(grain, 0.5), 0.30), n.mul(n.sub(big, 0.5), 0.16)))
    rough = n.add(rough, n.mul(fib, -0.16))
    base, rough, dm, fine = _dirt(n, base, rough)
    hh = n.add(n.mul(h, 0.9 * OPT["layers"]), n.add(n.mul(grain, 0.55), n.mul(fib, 0.35)))
    hh = n.add(hh, n.mul(dm, n.mul(fine, 1.5)))
    nb = n.bevel(0.00035)
    b = n.bsdf(base=base, rough=rough, spec=0.55, normal=n.bump(hh, 0.000026, 1.0, nb))
    return n.finish(b)


def pla(name, col, rough=0.36, spec=0.5):
    key = "pla_" + name
    if key in MATS: return MATS[key]
    n = N(key); p = n.mm(); h, per, slow, top, ridge = _print(n)
    c = srgb(col) if isinstance(col, str) else col
    big = n.noise(p, 0.05, 3.0, 0.6); fine0 = n.noise(p, 2.5, 3.0, 0.6)
    hi = tuple(min(1, x * 1.22 + 0.006) for x in c[:3]) + (1,); lo = tuple(x * 0.8 for x in c[:3]) + (1,)
    base = n.mix(n.mul(per, 0.55), c, hi); base = n.mix(n.remap(slow, 0.35, 0.7, 0.0, 0.4), base, lo)
    r = n.add(rough, n.add(n.mul(n.sub(big, 0.5), 0.18), n.add(n.mul(n.sub(per, 0.5), 0.14), n.mul(top, 0.05))))
    base, r, dm, fine = _dirt(n, base, r)
    hh = n.add(n.mul(h, 1.0 * OPT["layers"]), n.add(n.mul(fine0, 0.18), n.mul(dm, n.mul(fine, 1.5))))
    b = n.bsdf(base=base, rough=r, spec=spec, normal=n.bump(hh, 0.000028, 1.0, n.bevel(0.00045)))
    return n.finish(b)


def petg():
    """clear PETG, printed: milky from the layers, light comes in"""
    if "petg" in MATS: return MATS["petg"]
    n = N("petg"); p = n.mm(); h, per, slow, top, ridge = _print(n)
    big = n.noise(p, 0.07, 3.0, 0.6)
    rough = n.add(0.035, n.add(n.mul(big, 0.04), n.mul(per, 0.03)))
    base = (0.93, 0.965, 0.98, 1.0)
    nb = n.bump(n.mul(h, OPT["layers"]), 0.000005, 1.0, n.bevel(0.0004))
    glass = n.bsdf(base=base, rough=rough, trans=1.0, ior=1.45, spec=0.5, normal=nb)
    white = n.bsdf(base=(0.80, 0.86, 0.90, 1), rough=0.35, normal=nb)
    m1 = n.node("ShaderNodeMixShader"); m1.inputs[0].default_value = 0.045; n.nt.links.new(glass.outputs[0], m1.inputs[1]); n.nt.links.new(white.outputs[0], m1.inputs[2])
    tr = n.node("ShaderNodeBsdfTransparent"); tr.inputs[0].default_value = (0.93, 0.95, 0.96, 1)
    lp = n.node("ShaderNodeLightPath"); m2 = n.node("ShaderNodeMixShader")
    n.put(m2.inputs[0], n.math("MAXIMUM", lp.outputs["Is Shadow Ray"], n.mul(lp.outputs["Is Diffuse Ray"], 1.0))); n.nt.links.new(m1.outputs[0], m2.inputs[1]); n.nt.links.new(tr.outputs[0], m2.inputs[2])
    return n.finish(m2)


def tpu(name="orange", col="#ff6a13"):
    key = "tpu_" + name
    if key in MATS: return MATS[key]
    n = N(key); p = n.mm(); h, per, slow, top, ridge = _print(n)
    c = srgb(col); base = n.mix(n.mul(per, 0.35), c, tuple(min(1, x * 1.2 + 0.01) for x in c[:3]) + (1,))
    g = n.noise(p, 2.0, 3.0, 0.6); r = n.add(0.46, n.mul(n.sub(g, 0.5), 0.2))
    base, r, dm, fine = _dirt(n, base, r)
    hh = n.add(n.mul(h, 1.0 * OPT["layers"]), n.add(n.mul(g, 0.3), n.mul(dm, n.mul(fine, 1.5))))
    return n.finish(n.bsdf(base=base, rough=r, spec=0.45, sheen=0.08, normal=n.bump(hh, 0.000028, 1.0, n.bevel(0.0006))))


def metal(name, col, rough=0.3, brush=0.5, axis=(1, 0, 0), bev=0.0003, scale=1.0, dirt=True):
    """metal with fine brushing along axis (object space)"""
    if name in MATS: return MATS[name]
    n = N(name); p = n.mm(); q = n.sep(p)
    st = [(0.05 if a else 6.0) * scale for a in axis]
    b1 = n.noise(n.comb(n.mul(q[0], st[0]), n.mul(q[1], st[1]), n.mul(q[2], st[2])), 1.0, 4.0, 0.65)
    big = n.noise(p, 0.12, 4.0, 0.6); sm = n.noise(p, 0.9, 3.0, 0.7)
    c = col if not isinstance(col, str) else srgb(col)
    base = n.mix(n.mul(b1, 0.35), c, tuple(min(1, x * 1.18) for x in c[:3]) + (1,)); base = n.mix(n.remap(big, 0.5, 0.75, 0, 0.35), base, tuple(x * 0.62 for x in c[:3]) + (1,))
    r = n.add(rough, n.add(n.mul(n.sub(b1, 0.5), 0.22 * brush), n.mul(n.remap(sm, 0.45, 0.7), 0.10)))
    met = 1.0
    if dirt: base, r, dm, fine = _dirt(n, base, r); met = n.sub(1.0, dm)
    return n.finish(n.bsdf(base=base, rough=r, metal=met, normal=n.bump(b1, 0.000006 * brush, 1.0, n.bevel(bev))))


def plain(name, col, rough=0.4, spec=0.5, coat=0.0, bev=0.0002, tex=0.3, metal_=0.0, emit=0.0, sheen=0.0):
    if name in MATS: return MATS[name]
    n = N(name); p = n.mm(); c = srgb(col) if isinstance(col, str) else col
    g = n.noise(p, 4.0, 3.0, 0.6); big = n.noise(p, 0.15, 3.0, 0.6)
    base = n.mix(n.mul(big, 0.25), c, tuple(x * 0.72 for x in c[:3]) + (1,)); r = n.add(rough, n.mul(n.sub(g, 0.5), 0.12))
    return n.finish(n.bsdf(base=base, rough=r, spec=spec, coat=coat, coat_rough=0.12, metal=metal_, sheen=sheen, normal=n.bump(n.mul(g, tex), 0.00002, 1.0, n.bevel(bev)), **(dict(emit=c, emit_s=emit) if emit else {})))


def pcb(name, col):
    key = "pcb_" + name
    if key in MATS: return MATS[key]
    n = N(key); p = n.mm(); c = srgb(col); q = n.sep(p)
    # tracks: two brick patterns let through by noise
    def tracks(vec, sc, w):
        b = n.node("ShaderNodeTexBrick"); n.put(b.inputs["Vector"], vec); b.inputs["Scale"].default_value = sc; b.inputs["Mortar Size"].default_value = w
        b.inputs["Color1"].default_value = (0, 0, 0, 1); b.inputs["Color2"].default_value = (0, 0, 0, 1); b.inputs["Mortar"].default_value = (1, 1, 1, 1); return b.outputs["Fac"]
    t1 = n.mul(tracks(p, 0.35, 0.03), n.math("GREATER_THAN", n.noise(p, 0.12, 2), 0.5))
    rot = n.node("ShaderNodeVectorRotate", rotation_type="Z_AXIS"); n.put(rot.inputs["Vector"], p); rot.inputs["Angle"].default_value = math.radians(45)
    t2 = n.mul(tracks(rot.outputs[0], 0.28, 0.026), n.math("GREATER_THAN", n.noise(p, 0.10, 2), 0.54)); cu = n.math("MAXIMUM", t1, t2)
    base = n.mix(cu, c, tuple(min(1, x * 1.7 + 0.015) for x in c[:3]) + (1,))
    return n.finish(n.bsdf(base=base, rough=0.33, spec=0.5, coat=0.3, coat_rough=0.15, normal=n.bump(cu, 0.00002, 1.0, n.bevel(0.0001))))


def rope(name="rope", col="#f5b400", dirt=0.0):
    """braided line: the strands are real geometry, this is only the fibre"""
    if name in MATS: return MATS[name]
    n = N(name); c = srgb(col); p = n.mm(); f = n.noise(p, 9.0, 3.0, 0.7); big = n.noise(p, 0.3, 3.0, 0.6)
    base = n.mix(n.mul(f, 0.5), c, tuple(min(1, x * 1.35 + 0.02) for x in c[:3]) + (1,)); base = n.mix(n.remap(big, 0.5, 0.75, 0.0, 0.25 + dirt), base, srgb("#8a6a34"))
    return n.finish(n.bsdf(base=base, rough=n.add(0.42, n.mul(f, 0.2)), spec=0.5, sheen=0.35, normal=n.bump(f, 0.00002, 1.0)))


def wound(name="wound", col="#f5b400", axis=1):
    """the line wound on the drum: turns 1 mm wide, side by side"""
    if name in MATS: return MATS[name]
    n = N(name); c = srgb(col); p = n.mm(); q = n.sep(p)
    w = n.noise(p, 0.12, 2.0, 0.5); t = n.math("FRACT", n.add(q[axis], n.mul(w, 1.4)))
    rd = n.math("SQRT", n.math("MAXIMUM", 0.0, n.sub(1.0, n.math("POWER", n.sub(n.mul(t, 2.0), 1.0), 2.0)))); f = n.noise(p, 5.0, 3.0, 0.7)
    base = n.mix(rd, tuple(x * 0.25 for x in c[:3]) + (1,), n.mix(f, c, tuple(min(1, x * 1.3) for x in c[:3]) + (1,)))
    return n.finish(n.bsdf(base=base, rough=0.5, sheen=0.3, normal=n.bump(n.add(rd, n.mul(f, 0.15)), 0.0004, 1.0)))


def glass_lens():
    if "lens" in MATS: return MATS["lens"]
    n = N("lens"); return n.finish(n.bsdf(base=(0.02, 0.02, 0.04, 1), rough=0.03, spec=0.9, coat=1.0, coat_rough=0.01))


def M(k):
    """stock materials by name"""
    t = dict(
        steel=lambda: metal("steel", (0.60, 0.60, 0.61, 1), 0.26, 0.8, (0, 0, 0), scale=0.35), steel_x=lambda: metal("steel_x", (0.62, 0.62, 0.63, 1), 0.24, 1.0, (1, 0, 0)), steel_y=lambda: metal("steel_y", (0.62, 0.62, 0.63, 1), 0.24, 1.0, (0, 1, 0)),
        steel_z=lambda: metal("steel_z", (0.62, 0.62, 0.63, 1), 0.24, 1.0, (0, 0, 1)), spring=lambda: metal("spring", (0.66, 0.66, 0.67, 1), 0.2, 0.5, (0, 0, 0), bev=0.0, scale=0.4),
        zinc=lambda: metal("zinc", (0.66, 0.67, 0.70, 1), 0.3, 0.6, (0, 0, 0), scale=0.4), brass=lambda: metal("brass", (0.83, 0.58, 0.24, 1), 0.25, 0.7, (0, 0, 0), scale=0.4), gold=lambda: metal("gold", (0.95, 0.70, 0.32, 1), 0.25, 0.3, (0, 0, 0), bev=0.0001, dirt=False),
        tin=lambda: metal("tin", (0.72, 0.72, 0.74, 1), 0.3, 0.5, (1, 0, 0), bev=0.0002, dirt=False), cast=lambda: metal("cast", (0.55, 0.56, 0.58, 1), 0.46, 2.2, (0, 0, 0), bev=0.0009, scale=0.12), can=lambda: metal("can", (0.50, 0.52, 0.54, 1), 0.33, 0.8, (0, 0, 1), bev=0.0008, scale=0.5),
        ic=lambda: plain("ic", (0.018, 0.018, 0.02, 1), 0.42), jst=lambda: plain("jst", (0.80, 0.78, 0.72, 1), 0.38), black=lambda: plain("black", (0.012, 0.012, 0.013, 1), 0.42), fuse=lambda: plain("fuse", "#e8b400", 0.2, coat=0.3), nylon=lambda: plain("nylon", (0.80, 0.80, 0.76, 1), 0.35),
        rubber=lambda: plain("rubber", (0.02, 0.02, 0.021, 1), 0.72, 0.35, tex=1.2, sheen=0.2), cap_blue=lambda: plain("cap_blue", "#1f2f6e", 0.3, coat=0.4), cell=lambda: plain("cell", (0.010, 0.010, 0.011, 1), 0.22, coat=0.5), cell_end=lambda: plain("cell_end", "#e0602c", 0.35),
        ceramic=lambda: plain("ceramic", "#8f7a55", 0.4), inductor=lambda: plain("inductor", (0.03, 0.03, 0.032, 1), 0.55, tex=1.0), putty=lambda: metal("putty", (0.30, 0.30, 0.32, 1), 0.55, 0.5, (0, 0, 0)), flex=lambda: plain("flex", "#c07a14", 0.3, coat=0.4), white=lambda: plain("white", (0.8, 0.8, 0.8, 1), 0.4),
        filament=lambda: plain("filament", "#e23b2e", 0.35), block=lambda: plain("block", (0.022, 0.023, 0.025, 1), 0.55, 0.4, bev=0.002, tex=0.6), alu=lambda: metal("alu", (0.75, 0.76, 0.78, 1), 0.33, 0.8, (1, 0, 0)), led=lambda: plain("led", "#36ff6a", 0.2, emit=3.0))
    w = dict(red="#c01212", black="#141414", yellow="#e6c012", white="#dedbd2", blue="#1846c8", green="#158a34", orange="#f06a0c", purple="#6c2aa0", grey="#7d8084")
    if k in MATS: return MATS[k]
    if k in t: return t[k]()
    if k.startswith("wire_"): return plain(k, w[k[5:]], 0.36, 0.5, bev=0.0)
    if k.startswith("pcb_"): return pcb(k[4:], dict(black="#0b0c0e", green="#0f4a24", red="#8e1414", blue="#123c86").get(k[4:], "#0f4a24"))
    raise KeyError(k)
