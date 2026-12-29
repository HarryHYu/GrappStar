"""What dances with the song in the build, in Blender (the numbers: dance.py): every part that is at home jumps and rattles, two coloured lamps hit in turn, rings of light run out on the drop and on every fourth beat, sparks fly where a part clicks in, glowing dust round the machine is pushed out by every beat.
The eye stands still. Lengths are parts of the width of the picture (wide). Used by film_build.take()."""
from anim import *
import dance as DN, films as FI, gs_env as E
V3 = lambda *a: np.array(a, float)
BLUE, WARM = (0.16, 0.50, 1.0), (1.0, 0.40, 0.10)
GEARS = {"base_launch_big_gear": 1, "base_launch_drive_gear": -1, "base_drum_coupler": 1, "base_winch_idler_1": -1, "base_winch_idler_2": 1, "base_winch_idler_3": -1, "base_winch_gear": 1}
STILL = ("frame", "plate")                                             # the first one of each: the others jump away from it


def wide(a): return float(np.linalg.norm(a[3:6] - a[:3])) * 36 / a[6]         # how much the picture is wide where the eye looks (m, own metres)


def ways(plan, most, r_of):
    """how each part jumps: out from the middle of the whole thing (the top goes up, the belly down, the nose forward: it bursts open a little and snaps together again) and back the way it came in; the later it came the further, so that nothing jumps through a part that sits outside of it"""
    g = np.random.default_rng(4); C = np.array([q.c for q in plan]); m = (C.min(0) + C.max(0)) / 2; H = np.maximum((C.max(0) - C.min(0)) / 2, 0.012)
    for k, q in enumerate(plan):
        same = [p for p in plan if p.dir @ q.dir > 0.8]; early = sum(p.click < q.click - 0.01 for p in same); e = np.clip((np.array(q.c) - m) / H, -1, 1) * (0.75, 0.55, 0.85) - 0.45 * q.dir; q.beat = dict(k=k, out=Vector(e * min(1.0, 1.1 / max(np.linalg.norm(e), 1e-6))), amp=0.0 if q.name in STILL else 0.55 + 0.45 * early / max(len(same) - 1, 1), most=most, r=max(r_of(q), 0.004), ax=Vector(g.normal(size=3)).normalized(), s=1 if k % 2 else -1)


def part(q, s, wd):
    """-> out of its place (m, in the frame of dart or launcher), turn (4x4) at the second s"""
    b = q.beat; w = min(wd, b["most"]); on = 1.0 if s < 0 else min(max((s - q.click) / 0.05, 0.0), 1.0)
    if not on or s > DN.QUIET: return Vector((0, 0, 0)), None
    sw = DN.swing(round(s, 5), q.click, b["k"]); x = Vector(DN.tremble(s, b["k"])) * (DN.SHIVER * w * on * (0.5 if b["amp"] == 0 and s > 0 else 1.0)); d = b["out"] * (sw * b["amp"] * DN.POP * w)
    return d + x, Matrix.Rotation(b["s"] * sw * b["amp"] * min(DN.TILT * w / b["r"], 0.13), 4, b["ax"]) if b["amp"] else None


def gear(name, s, home, r, wd):
    """a toothed wheel is thrown to and fro on its axle"""
    return Matrix.Rotation(GEARS[name] * DN.jerk(s, 0) * min(0.018 * min(wd, 1.3) / r, 0.42) * min(max((s - home) / 0.1, 0), 1), 4, "Y") if s < DN.QUIET else None


def nod(s, wd, up=0.020, deg=3.4):
    """the whole thing takes the blow: down and up again, tilts to the left on one beat, to the right on the next -> 4x4 round its own middle"""
    u, v = DN.nod(s); return Vector((0, 0, u * up * wd)), Matrix.Rotation(math.radians(deg * v), 4, "Y") @ Matrix.Rotation(math.radians(0.6 * deg * v), 4, "X")


# ------------------------------------------------------------------ light that flies: little bodies that are drawn out as long as they move in half a picture
_o = np.array([(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)], float); _f = np.array([(0, 2, 4), (2, 1, 4), (1, 3, 4), (3, 0, 4), (2, 0, 5), (1, 2, 5), (3, 1, 5), (0, 3, 5)])
def shine_mat(name, col, k):
    """light of its own, as strong as the object's colour alpha says; seen only by the eye"""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N = nt.nodes.new; e = N("ShaderNodeEmission"); e.inputs[0].default_value = (*col, 1); oi = N("ShaderNodeObjectInfo"); mu = N("ShaderNodeMath"); mu.operation = "MULTIPLY"; mu.inputs[1].default_value = k; nt.links.new(oi.outputs["Alpha"], mu.inputs[0]); nt.links.new(mu.outputs[0], e.inputs[1]); o = N("ShaderNodeOutputMaterial"); nt.links.new(e.outputs[0], o.inputs[0]); return m
def only_seen(o): o.visible_diffuse = o.visible_glossy = o.visible_shadow = o.visible_transmission = False; return o


class Streaks:
    def __init__(s, name, n, mat, parent):
        s.n = n; me = bpy.data.meshes.new(name); me.from_pydata(np.zeros((n * 6, 3)).tolist(), [], (_f[None] + 6 * np.arange(n)[:, None, None]).reshape(-1, 3).tolist()); me.materials.append(mat); s.o = only_seen(bpy.data.objects.new(name, me)); bpy.context.scene.collection.objects.link(s.o); s.o.parent = parent; s.o.hide_render = True
    def set(s, x0, x1, z, light):
        """from x0 to x1 (n x 3), thick z (n), light: strength"""
        s.o.hide_render = light < 0.01 or not len(x0) or float(z.max()) <= 0
        if s.o.hide_render: return
        d = x1 - x0; l = np.linalg.norm(d, axis=1, keepdims=True); a = np.where(l > 1e-9, d / np.maximum(l, 1e-9), (0, 0, 1.0)); h = np.where(np.abs(a[:, 2:]) < 0.9, (0, 0, 1.0), (1.0, 0, 0)); u = np.cross(a, h); u /= np.linalg.norm(u, axis=1, keepdims=True); v = np.cross(a, u); c = (x0 + x1) / 2; z = z[:, None]
        V = np.stack([c + a * (l / 2 + z), c - a * (l / 2 + z), c + u * z, c - u * z, c + v * z, c - v * z], 1); W_ = np.zeros((s.n, 6, 3)); W_[:len(V)] = V; W_[len(V):] = V[0, 0]; s.o.data.vertices.foreach_set("co", W_.astype(np.float32).ravel()); s.o.data.update(); s.o.color = (1, 1, 1, light)


class Motes:
    """glowing dust round the machine: floats, and every beat pushes it out; before the drop it is drawn in to the place where the body will stand"""
    def __init__(s, name, c, half, wd, n, a, b, parent, seed):
        g = np.random.default_rng(seed); s.p = g.uniform(-1, 1, (n, 3)) * half; r = np.linalg.norm(s.p / half, axis=1); s.p[r < 0.45] *= 0.45 / np.maximum(r[r < 0.45], 0.05)[:, None]; s.c = np.array(c, float); s.d = s.p / np.linalg.norm(s.p, axis=1, keepdims=True); s.z = wd * np.exp(g.uniform(math.log(0.00045), math.log(0.0014), n)); s.f = g.uniform(0.3, 1.0, (n, 3)); s.w = g.uniform(0, 6.283, (n, 3)); s.k = g.uniform(0.45, 1.3, n)[:, None]; s.wd, s.a, s.b = wd, a, b
        s.two = [(j, Streaks(f"{name}{j}", len(q), shine_mat(f"{name}{j}", col, 1.0), parent), q) for j, (col, q) in enumerate(((BLUE, np.arange(0, n, 2)), (WARM, np.arange(1, n, 2))))]
    def at(s, t):
        push = sum(w * (1 - math.exp(-(t - h) / 0.05)) * math.exp(-(t - h) / 0.45) for h, w, _ in DN.PRE + DN.PREH + DN.HITS if 0 <= t - h < 2.2 and h < s.b); a = max(-t, 0.0) if s.a < 0 else 0.0; g = 1 + 2.4 * (a / 1.7) ** 1.25; return s.c + s.p * g + 0.02 * s.wd * np.sin(s.f * t + s.w) + s.d * s.k * push * 0.045 * s.wd
    def set(s, t, eye=None, most=0.0011):
        """eye: place of the camera; then no grain looks bigger than a dot of light, however near it is"""
        e = soft((t - s.a) / 1.2) * (1 - soft((t - s.b) / 0.6)); h = 0.25 / FPS
        if e <= 0:
            for _, q, _ in s.two: q.o.hide_render = True
            return
        x0, x1 = s.at(t - h), s.at(t + h); z = s.z if eye is None else np.minimum(s.z, most * np.linalg.norm((x0 + x1) / 2 - np.array(eye), axis=1))
        for j, q, i in s.two: q.set(x0[i], x1[i], z[i] * e, (0.8 + 9.0 * DN.side(t, j) + 2.5 * DN.loud(t) + (5.0 * max(0.0, 1 + t / 1.5) ** 1.5 if t < 0 else 0.0)))


class Sparks:
    """where a part clicks in: a few hot sparks, over after a third of a second"""
    LIFE = 0.42
    def __init__(s, parent): s.q = Streaks("sparks", 110, shine_mat("sparks", (1.0, 0.55, 0.16), 1.0), parent); s.seen = {}
    def set(s, t, clicks, at, eye, wd):
        """clicks: [(second, weight, number)]; at(number, second) -> place there"""
        X0, X1, Z = [], [], []; light = 0.0; h = 0.25 / FPS
        for c, w, k in clicks:
            a = t - c
            if not 0 <= a + h < s.LIFE: continue
            if k not in s.seen: p = Vector(at(k, c)); v = Vector(eye) - p; s.seen[k] = np.array(p + v.normalized() * min(0.055, v.length * 0.1)), np.array(v.normalized())
            p, e = s.seen[k]; n = 60 if w > 0.9 else 16; g = np.random.default_rng(900 + k); d = g.normal(size=(n, 3)); d -= (d @ e)[:, None] * e * 0.75; d /= np.linalg.norm(d, axis=1, keepdims=True); v = d * (wd * (2.3 if w > 0.9 else 1.3) * g.uniform(0.18, 1.0, n) ** 2.0)[:, None]; life = s.LIFE * g.uniform(0.35, 1.0, n); late = g.uniform(0.0, 0.03, (n, 1))
            way = lambda x: p + v * (1 - np.exp(-(max(x, 0) + late) / 0.13)) * 0.13 + V3(0, 0, -0.9 * wd) * max(x, 0) ** 2 / 2; on = np.clip(1 - a / life, 0, 1); X0.append(way(a - h * 0.9)); X1.append(way(a + h * 0.9)); Z.append(wd * 0.00058 * g.uniform(0.6, 1.25, n) * on ** 0.6); light = max(light, 16 * (1 - a / s.LIFE) + 5)
        if X0: s.q.set(np.vstack(X0)[:110], np.vstack(X1)[:110], np.concatenate(Z)[:110], light)
        else: s.q.o.hide_render = True


class Wave:
    """a ring of light that runs out flat: on the drop, on every fourth beat, on the landing"""
    M, ROW = 200, ((0.0, 0.0), (0.55, 0.012), (0.80, 0.045), (0.93, 0.14), (0.965, 0.9), (0.99, 1.0), (1.0, 0.0))
    def __init__(s, name, col, parent):
        m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N = nt.nodes.new; L = nt.links.new; e = N("ShaderNodeEmission"); e.inputs[0].default_value = (*col, 1); at = N("ShaderNodeAttribute"); at.attribute_name = "a"; oi = N("ShaderNodeObjectInfo"); mu = N("ShaderNodeMath"); mu.operation = "MULTIPLY"; L(at.outputs["Fac"], mu.inputs[0]); L(oi.outputs["Alpha"], mu.inputs[1]); L(mu.outputs[0], e.inputs[1]); tr = N("ShaderNodeBsdfTransparent"); ad = N("ShaderNodeAddShader"); L(tr.outputs[0], ad.inputs[0]); L(e.outputs[0], ad.inputs[1]); o = N("ShaderNodeOutputMaterial"); L(ad.outputs[0], o.inputs[0])
        K_, M = len(s.ROW), s.M; a = np.linspace(0, 2 * math.pi, M, endpoint=False); s.e = np.c_[np.cos(a), np.sin(a), 0 * a]; F = [(i * M + j, i * M + (j + 1) % M, (i + 1) * M + (j + 1) % M, (i + 1) * M + j) for i in range(K_ - 1) for j in range(M)]
        me = bpy.data.meshes.new(name); me.from_pydata(np.zeros((K_ * M, 3)).tolist(), [], F); q = me.attributes.new("a", "FLOAT", "POINT"); q.data.foreach_set("value", np.repeat([w for _, w in s.ROW], M).astype(np.float32)); me.materials.append(m); s.o = only_seen(bpy.data.objects.new(name, me)); bpy.context.scene.collection.objects.link(s.o); s.o.parent = parent; s.o.hide_render = True
    def set(s, c, r, thick, light):
        s.o.hide_render = light < 0.01
        if s.o.hide_render: return
        q = np.array([r - thick * (1 - u) for u, _ in s.ROW]).clip(0); s.o.data.vertices.foreach_set("co", (np.array(c)[None, None] + q[:, None, None] * s.e[None]).astype(np.float32).ravel()); s.o.data.update(); s.o.color = (1, 1, 1, light)


class Lamps:
    """two coloured lamps, behind the machine to the left and to the right of the eye's view, that hit in turn; the same two colours on the ground behind it"""
    def __init__(s, objs, ground, size):
        s.on = [E.area(f"beat{j}", (0, 0, 0), (0, 0, 1), 1.0, 1.0, c) for j, c in enumerate((BLUE, WARM))]; s.gr = [E.area(f"beatg{j}", (0, 0, 0), (0, 0, 1), 1.0, 1.0, c) for j, c in enumerate((BLUE, WARM))]
        for l in s.on: FI.only(l, objs); l.parent = size
        for l in s.gr: FI.only(l, ground)
        for l in s.on + s.gr: l.data.use_shadow = False
    def set(s, t, a, world, k=1.0):
        """a: the eye (own metres); world: own metres -> among ground and rover"""
        p, c = V3(*a[:3]), V3(*a[3:6]); wd = wide(a); f = (c - p) / np.linalg.norm(c - p); r = np.cross(f, (0, 0, 1)); r /= np.linalg.norm(r); u = np.cross(r, f); SZ_ = np.linalg.norm(world(V3(1, 0, 0)) - world(V3(0, 0, 0)))
        for j, l in enumerate(s.on):
            e = DN.side(t, j) * k; q = c + r * wd * (0.62 if j else -0.62) + u * wd * 0.34 + f * wd * 0.36; l.location = q; E.look_at(l, Vector(c)); l.data.size = l.data.size_y = wd * 0.35; l.data.energy = 26.0 * e * (wd * SZ_) ** 2 + 1e-5
        P, C = world(p), world(c); f = C - P; f /= np.linalg.norm(f); far = min(P[2] / max(-f[2], 0.08), 5.0); H = P + f * far; W_ = far * 36 / a[6]
        for j, l in enumerate(s.gr):
            e = 0.62 * DN.side(t, j) * k; h = V3(f[0], f[1], 0); h /= np.linalg.norm(h); q = H + r * W_ * (0.42 if j else -0.42) + V3(0, 0, W_ * 0.30) + h * W_ * 0.15; l.location = q; E.look_at(l, Vector((q[0], q[1], 0)) - Vector(r) * W_ * (0.12 if j else -0.12)); l.data.size = l.data.size_y = W_ * 0.12; l.data.energy = 5.0 * e * W_ ** 2 + 1e-5
        for l in s.on + s.gr: l.hide_render = l.data.energy < 2e-4
