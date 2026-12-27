"""Act 9, the end: en6_wall. He finishes his wall against the dart, steps back, wipes his "forehead" on the outside of the helmet, feels safe, and his own anchor, once round the Moon, gets him from behind and takes him through the wall.
How the wall falls is worked out once by Blender's rigid bodies and lies in wall_fall.npz:   python film_wall.py bake
Lengths of the stage are his own (G metres each): x = to the right in the picture, y = away from the camera, z = up."""
import math, os, sys
import bpy
import visor
from mathutils import Quaternion
from anim import *
from film import shot
import scenes as Q
from film_end import Prints, flag_kit

G = 0.34
HIT = 182 / FPS                                                      # the anchor is in his back
V = 0.072 * FPS / G                                                   # its speed on the stage, a second
CUT = 10.4                                                          # black
A0, B0 = (-0.25, 0.0), (0.38, 0.0)                                      # where he stands at the wall, and three steps back
YA, YB, YC = 172.0, 214.0, 208.0                                       # which way he faces: at the wall, for us, over his wall
WA = math.radians(38); WD = Vector((math.sin(WA), math.cos(WA), 0)); WN = Vector((math.cos(WA), -math.sin(WA), 0))      # along the wall (away from us), out of it towards him
FAR = 0.90                                                           # from him on the ground to the middle of the wall; the wall is higher than he is, so he has to jump
W0 = Vector((A0[0], A0[1], 0)) - WN * FAR                               # the middle of the last block
GU = 1.62 / G; OFF, UP = 0.50, 0.85; LAND = OFF + 2 * UP                  # the Moon's pull on the stage; when he takes off, how long he rises, when he lands
BL, BW, BH = 0.45, 0.22, 0.215; ROWS = 13
TIP = 8.08                                                          # the last block that still stands begins to rock
SEE = 96                                                             # pictures a second in wall_fall.npz
FALL = os.path.join(HERE, "wall_fall.npz")


def stones():
    """[(place, (length, width, height))], the last one is the one he puts on"""
    r = np.random.default_rng(12); out = []
    for c in range(ROWS):
        row = [(0.45 * i, BL) for i in range(-4, 11)] if (ROWS - 1 - c) % 2 == 0 else [(-1.9125, BL / 2)] + [(0.45 * i - 1.575, BL) for i in range(14)] + [(4.6125, BL / 2)]
        for s, l in row:
            top = c == ROWS - 1 and abs(s) < 0.5; a, b, w = r.uniform(-0.006, 0.006) * (0.2 if top else 1), r.uniform(-0.008, 0.008) * (0.4 if top else 1), r.uniform(-1.7, 1.7) * (0.2 if top else 1)
            p = W0 + WD * (s + a) + WN * b; out.append((T(p.x, p.y, BH * (c + 0.5)) @ R("Z", 90 - math.degrees(WA) + w), (l - 0.012, BW - 0.006 + r.uniform(-0.007, 0.005), BH - 0.003)))
    k = [i for i, (m, _) in enumerate(out) if m.translation.z > (ROWS - 1) * BH and (m.translation.xy - W0.xy).length < 0.1][0]; out.append(out.pop(k)); return out


def gone(t):
    """how far (stage) the anchor and he have come since the hit: one speed, then a little faster"""
    n = max(0.0, (t - HIT) * FPS); return V / FPS * n + 0.030 * n * n


CROSS = W0 - WD * (W0.y / WD.y)                                         # where the anchor's line goes through the wall
WALL = min((k / 480 for k in range(int(HIT * 480), int(HIT * 480) + 400) if gone(k / 480) > B0[0] - 0.36 - CROSS.x - 0.14), default=9)      # he is at the wall


def jump(t):
    """how high he floats, how far he has drifted to the wall"""
    a = t - OFF; z = GU * UP * a - GU * a * a / 2 if 0 < a < 2 * UP else 0.0; return z, float(path([(-1, 0), (OFF, 0), (1.12, 0.08), (1.32, 0.27), (1.62, 0.27), (LAND, 0), (12, 0)])(t)[0])


def loose():
    """numbers of the blocks he tears out and of those above them, which come down. What is left stands on both sides"""
    left = [-1.3 if (ROWS - 1 - c) % 2 == 0 else -1.1 for c in range(ROWS - 2)] + [-1.5, -1.7]; Z = stones()      # up to here each row stands on the near side; on the far side all from 0.1 on, and on top of that the block he put on, half over the hole
    return [j for j, (m, _) in enumerate(Z[:-1]) if left[int(m.translation.z / BH)] < (m.translation - W0).dot(WD) < 0.1]


BAKE = dict(trim=0.167, rub=0.203, bounce=0.087, short=0.852, rad=0.366, high=2.297, rows=9.6, speed=0.534, dx=-0.609, dy=0.77)      # found by trying (see bake)


def bake(out_=None, **o):
    """rub, bounce: of the loose blocks; short: they are this much shorter than one sees, so that they do not jam; rad, high: he and the anchor; trim: of the teeth; rows: up to here he pushes; speed, dx, dy: of the push"""
    o = {**BAKE, **o}
    sc = bpy.context.scene; [bpy.data.objects.remove(o) for o in list(sc.objects)]; sc.render.fps = SEE; sc.gravity = (0, 0, -1.62 / G); bpy.ops.rigidbody.world_remove() if sc.rigidbody_world else None; bpy.ops.rigidbody.world_add(); w = sc.rigidbody_world; w.substeps_per_frame = 12; w.solver_iterations = 40
    t0 = HIT; N = int((CUT + 0.1 - t0) * SEE); w.point_cache.frame_start = 1; w.point_cache.frame_end = N + 2; sc.frame_end = N + 2
    def body(o, kind, shape, mass=1.0):
        bpy.context.view_layer.objects.active = o; o.select_set(True); bpy.ops.rigidbody.object_add(type=kind); q = o.rigid_body; q.collision_shape = shape; q.mass = mass; q.friction = 0.75; q.restitution = 0.12; q.use_margin = True; q.collision_margin = 0.002; o.select_set(False); return q
    def cube(m, s):
        bpy.ops.mesh.primitive_cube_add(size=1); o = bpy.context.object; o.scale = s; bpy.ops.object.transform_apply(location=False, rotation=False, scale=True); o.select_set(False); o.rotation_mode = "QUATERNION"; o.location, o.rotation_quaternion = m.translation, m.to_quaternion(); return o
    fl = cube(T(0, 0, -0.5), (60, 60, 1)); body(fl, "PASSIVE", "BOX").friction = 0.9; B = []
    LO = loose()
    for j, (m, s) in enumerate(stones()):
        a = (m.translation - W0).dot(WD)
        if j not in LO and -1.95 < a < 0.3 and j < len(stones()) - 1: m, s = T(*(WD * (0.5 * o["trim"] * (1 if a > -0.5 else -1)))) @ m, (s[0] - o["trim"], s[1], s[2])      # the teeth at the edge of the hole catch less than one sees
        c = cube(m, (s[0] * (o["short"] if j in LO else 1), s[1] * (0.94 if j in LO else 1), s[2]))
        if (m.translation - W0).dot(WD) > 1.3: B.append(c); continue                 # far from the hole: stands, needs no sums
        q = body(c, "ACTIVE", "BOX", s[0] * s[1] * s[2] * 40); q.linear_damping = 0.0; q.angular_damping = 0.05; q.use_deactivation = False; B.append(c); q.friction, q.restitution = (o["rub"], o["bounce"]) if j in LO else (0.6, 0.05)
    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=o["rad"], depth=o["high"]); man = bpy.context.object; body(man, "PASSIVE", "CONVEX_HULL").kinematic = True; man.rigid_body.friction = 0; man.rigid_body.restitution = 0      # he and the anchor: push out what stands in the way; what is above that only comes down
    for q in [q for q in B if q.rigid_body] + [fl, man]: low = q in (man, fl) or q.location.z < o["rows"] * BH; q.rigid_body.collision_collections = [q is not man, q is man or (low and q is not fl)] + [False] * 18
    for f in range(1, N + 3):
        t = t0 + (f - 1) / SEE; p = CROSS + Vector((o["dx"], o["dy"], 0)) * (o["speed"] * (gone(t) - gone(WALL)) - 0.12 - o["rad"]); man.location = (p.x, p.y, 0.05 + o["high"] / 2 if gone(t) < 9 else 60); man.keyframe_insert("location", frame=f)
    dg = bpy.context.evaluated_depsgraph_get(); frame = lambda t: int(round((t - t0) * SEE)) + 1
    LO_ = loose()
    for j, q in enumerate(B):
        if q.rigid_body: q.rigid_body.kinematic = j not in LO_                 # the two sides stand firm
    def run(n):
        out = np.zeros((n, len(B), 7))
        for f in range(1, n + 1):
            sc.frame_set(f)
            for j, q in enumerate(B): m = q.evaluated_get(dg).matrix_world; out[f - 1, j] = (*m.translation, *m.to_quaternion())
        return out
    # the topmost block of the ruin: it is the one he put on: half of it hangs over the hole; rocks twice, then over; from there on it falls by itself
    f0, f1 = frame(TIP), frame(TIP + 0.92); one = run(f0)[-1]; np.save(FALL[:-4] + '_one.npy', one) if 'keep' in sys.argv else None; LO = loose(); top = len(B) - 1; print("topmost:", top, one[top, :3].round(2)); M0 = T(*one[top, :3]) @ Quaternion(one[top, 3:]).to_matrix().to_4x4(); q = B[top]; q.rotation_mode = "QUATERNION"
    s = stones()[top][1]; cs = [M0 @ Vector((a * s[0] / 2, b * s[1] / 2, c * s[2] / 2)) for a in (-1, 1) for b in (-1, 1) for c in (-1, 1)]; low_ = sorted(cs, key=lambda v: v.z)[:4]; mid = M0.translation - Vector((0, 0, s[2] / 2)) + WD * 0.012; ax = WN.copy(); ax = ax if ax.cross(Vector((0, 0, 1))).dot(-WD) > 0 else -ax; print("rocks round", mid)
    tilt = path([(TIP, 0), (TIP + 0.14, 7), (TIP + 0.28, 0), (TIP + 0.44, 14), (TIP + 0.60, 2), (TIP + 0.93, 50)])
    for f in [1] + list(range(f0, f1 + 1)): m = T(*mid) @ Matrix.Rotation(math.radians(float(tilt(t0 + (f - 1) / SEE)[0])), 4, ax) @ T(*(-mid)) @ M0; q.location, q.rotation_quaternion = m.translation, m.to_quaternion(); q.keyframe_insert("location", frame=f); q.keyframe_insert("rotation_quaternion", frame=f)
    for f, v in ((1, True), (f1, True), (f1 + 1, False)): q.rigid_body.kinematic = v; q.rigid_body.keyframe_insert("kinematic", frame=f)
    sc.frame_set(1); bpy.ops.ptcache.free_bake_all(); out = run(N)
    for j, (m, _) in enumerate(stones()[:-1]):
        if j not in LO: out[:, j] = (*m.translation, *m.to_quaternion())
    if out_ is not None: return out
    print("still up at the end:", [(j, [round(float(v), 2) for v in out[-1, j, :3]]) for j in range(len(B)) if out[-1, j, 2] > 0.2 and abs(out[-1, j, 0]) < 3]); np.savez_compressed(FALL, p=out.astype(np.float32)); print(FALL, out.shape, os.path.getsize(FALL) // 1000, "kB"); print("the topmost:", [(round(t0 + f / SEE, 2), *out[f, top, :3].round(2)) for f in range(f0 - 4, N, 9)])


class Fall:
    def __init__(s): s.p = np.load(FALL)["p"].astype(float)
    def at(s, j, t):
        x = min(max((t - HIT) * SEE, 0), len(s.p) - 1.001); i = int(x); u = x - i; a, b = s.p[i, j], s.p[i + 1, j]; q = a[3:] * (1 - u) + b[3:] * u * (1 if a[3:] @ b[3:] > 0 else -1); q = q / np.linalg.norm(q)
        return T(*(a[:3] * (1 - u) + b[:3] * u)) @ Quaternion(q).to_matrix().to_4x4()


def block_mat(name="moonblock", k=("#66645f", "#8f8c86", "#b1aea7")):
    """grey Moon stone, cut by hand. The grain sticks to the block"""
    from gs_mats import N, srgb
    n = N(name); tc = n.node("ShaderNodeTexCoord").outputs["Object"]; o = n.node("ShaderNodeObjectInfo").outputs["Random"]; p = n.vm("ADD", tc, n.node("ShaderNodeObjectInfo").outputs["Location"]) if False else tc
    a, b, c = n.noise(p, 9.0, 4.0, 0.62), n.noise(p, 30.0, 4.0, 0.68), n.noise(p, 110.0, 3.0, 0.7); w = n.add(n.mul(a, 0.55), n.mul(b, 0.45)); col = n.ramp(w, [(0.30, srgb(k[0])), (0.52, srgb(k[1])), (0.74, srgb(k[2]))]); col = n.mix(n.mul(o, 0.30), col, srgb("#6d6b67")); return n.finish(n.bsdf(base=col, rough=0.95, spec=0.08, normal=n.bump(n.add(c, n.mul(b, 2.0)), 0.004, 0.8)))


def block(j, s, m, st):
    import bmesh
    r = np.random.default_rng(100 + j); b = bmesh.new(); bmesh.ops.create_cube(b, size=1.0)
    for v in b.verts: v.co = Vector([v.co[i] * s[i] + r.uniform(-0.007, 0.007) * (i < 2) for i in range(3)])
    bmesh.ops.bevel(b, geom=list(b.edges), offset=0.016, segments=2, affect="EDGES", profile=0.6); bmesh.ops.subdivide_edges(b, edges=[e for e in b.edges if e.calc_length() > 0.09], cuts=3, use_grid_fill=True); b.verts.ensure_lookup_table()
    for v in b.verts: v.co += v.co.normalized() * float(r.normal(0, 0.0022))
    me = bpy.data.meshes.new("block%d" % j); b.to_mesh(me); b.free(); me.materials.append(m); me.shade_flat(); o = bpy.data.objects.new("block%d" % j, me); bpy.context.scene.collection.objects.link(o); return o


def lips(k, u, size):
    """a small round mouth, pushed forward, that stands still. u: 0..1 there or not, size: 1 = the note before"""
    if u < 0.02: return
    C = K.colours(); X = k.H @ T(0.268 + 0.062 * u, 0, 0.112) @ R("Y", 84); a, w = 0.0340 * u * size, 0.0185 * u; k.quiet(0, *K.ring(a, w, 20, 10), C["nose"], X, smooth=True); k.quiet(0, *K.ring(a * 1.05, w * 1.15, 20, 10), C["nose"], X @ T(0, 0, -0.022 * u), smooth=True); k.ball((a, a, 0.004), C["mouth"], X @ T(0, 0, 0.002), 2, 0)


ELBOW = [None]                                                       # (hand, elbow, how much): his left elbow goes round the helmet instead of through it
_bend = K.bend


def bend_round(a, b, l1, l2, hint):
    m = _bend(a, b, l1, l2, hint)
    if ELBOW[0] and (Vector(b) - ELBOW[0][0]).length < 1e-5: m = m.lerp(ELBOW[0][1], ELBOW[0][2])
    return m


BEAT = 0.62
WHISTLE = [(0.0, 3.64), (6.30, HIT)]


@shot("en6_wall", spp=12, noise=0.06, quick=[(168, 182, 16), (183, 192, 26), (193, 206, 14)])
def en6_wall(o):
    m = Prints(9, near=(1.5, 1.4), craters=((1.4, 2.0, 0.6, 0.12), (-0.9, 1.7, 0.35, 0.07), (0.05, -0.75, 0.2, 0.035))); g0 = float(np.mean([m.z(x, 0.0, False) for x in np.linspace(-0.3, 0.3, 13)])); z0 = g0 - 0.005; m.sole = z0 - 0.0045; ST = T(0, 0, z0) @ S(G); unit = lambda p: ST @ Vector(p)
    # the steps: (which foot, leaves the ground, stands again, from, to), places on the stage
    def spot(c, yaw, sg): a = math.radians(yaw); return Vector((c[0] + 0.03 * math.cos(a) - sg * 0.155 * math.sin(a), c[1] + 0.03 * math.sin(a) + sg * 0.155 * math.cos(a), 0))
    mid = ((A0[0] + B0[0]) / 2 + 0.05, 0.0); steps = {1: [(2.76, 3.06, spot(A0, YA, 1), spot(B0, YB, 1))], -1: [(2.50, 2.72, spot(A0, YA, -1), spot(mid, YA + 8, -1)), (3.10, 3.38, spot(mid, YA + 8, -1), spot(B0, YB, -1))]}
    def foot(sg, t):
        p, z = steps[sg][0][2], 0.0
        for a, b, p0, p1 in steps[sg]:
            u = lin((t - a) / (b - a))
            if u > 0: p = p0.lerp(p1, soft(u)); z = 0.10 * math.sin(math.pi * u)
        h, d = jump(t); return Vector((p.x, p.y, z + h)) - WN * d
    way = path([(0, 0), (2.44, 0), (2.76, 0.34), (3.08, 0.70), (3.42, 1.0), (12, 1.0)]); yaw = path([(0, YA), (2.48, YA), (3.40, YB), (6.15, YB), (6.55, YC), (12, YC)])
    r = np.random.default_rng(3); P_ = [(spot(c, y, sg), y + sg * 9) for c, y in ((A0, YA), (B0, YB)) for sg in (1, -1)] + [(spot(mid, YA + 8, -1), YA - 1)]
    for j in range(11):                                              # he has walked about here for a while
        c = (r.uniform(-0.3, 1.9), r.uniform(-0.8, 1.2)); y = r.uniform(0, 360); q = [spot(c, y, sg) for sg in (1, -1)]; P_ += [(p, y) for p in q if min((p - a).length for a, _ in P_) > 0.36]
    m.boots = [(*(unit(p + Vector((0.045 * math.cos(math.radians(y)), 0.045 * math.sin(math.radians(y)), 0))))[:2], math.radians(y)) for p, y in P_]; m.build(); m.rocks(seed=8, clear=0.75); fl = ground(m, -2.6, 1.8, -1.4, 1.8); SUN = (-108, 27); Q.space(*SUN, 5.6, (68.5, 9.5, 1.9))
    # the camera stands in front of the stage and looks straight along y: across the picture is x and nothing else
    def eye(x, z, y, tz): return np.array([x, y, z, x, 0.0, tz, 38, 9.0, x, 0.0, 0.42])
    WIDE, NEAR, MID = eye(0.090, 0.170, -3.00, 0.600), eye(0.030, 0.300, -1.80, 0.420), eye(0.030, 0.170, -2.26, 0.460); cam = Cam([(0, (0, -1.8, 0.15), (0, 0, 0.38), 38), (1, (0, -1.8, 0.15), (0, 0, 0.38), 38)], shake=lambda t: tuple(sum(q) for q in zip(quake(t, HIT, 0.012, 0.40), quake(t, WALL, 0.016, 0.60, 2))))
    def view(t): a, b = up(t, 2.55, 4.5), up(t, 5.95, 7.1); q = WIDE * (1 - a) + NEAR * a; return q * (1 - b) + MID * b
    cam.w = view
    him = Actor("astronaut", "him"); K.mat("iron", "#79838d", 0.42, 0.25); K.mat("iron2", "#939da6", 0.40, 0.25); an = K.anchor(root=Matrix()); SIZE = 0.50
    # ---- the wall
    bm = block_mat(); ST_ = stones(); fall = Fall() if os.path.exists(FALL) else None; BK = [block(j, s, bm, None) for j, (_, s) in enumerate(ST_)]; LAST = len(BK) - 1; BK[LAST].data.materials[0] = block_mat("moonblock_last", ("#8f8c84", "#bdb9b0", "#dad6cc")); MW = ST_[LAST][0]
    def lastblock(t):
        """in his hands, down onto the wall, pushed straight"""
        z, d = jump(t); on = up(t, 1.11, 1.27); rel = float(path([(-1, 0.82), (0.08, 0.82), (0.36, 0.68), (0.52, 0.93), (0.95, 1.11), (12, 1.11)])(t)[0]); top = float(path([(-1, 0.07), (1.23, 0.07), (1.34, 0.0), (12, 0)])(t)[0]); n = float(path([(-1, FAR - 0.53), (OFF, FAR - 0.53), (1.12, 0.29), (1.30, 0.0), (12, 0)])(t)[0]); p = MW.translation
        return T(p.x + WN.x * n, p.y + WN.y * n, (z + rel) * (1 - on) + (p.z + top) * on) @ MW.to_3x3().to_4x4() @ R("Z", 26 * (1 - up(t, 0.50, 1.10))) @ R("X", 5 * math.sin(t * 7) * (1 - up(t, 0.5, 0.9)))
    def blk(j, t):
        if t >= HIT and fall: return fall.at(j, t)
        return lastblock(t) if j == LAST else ST_[j][0]
    # ---- the man
    akim = dict(L=(0.03, 0.40, 0.56), R=(0.03, -0.40, 0.56), eL=(-0.5, 1, 0.1), eR=(-0.5, -1, 0.1)); hold = dict(eL=(-0.2, 1, -0.6), eR=(-0.2, -1, -0.6)); side = dict(L=(0.10, 0.44, 0.60), R=(0.10, -0.44, 0.60), eL=(-0.6, 0.6, -0.5), eR=(-0.6, -0.6, -0.5))
    air = dict(toe=(28, 34))
    keys = Keys([(0.0, dict(hip=(0.0, 0, 0.485), lean=(0, 4, -6), head=(0, -4, 46), gaze=(1, -0.30, 0.10), lid=0.30, brow=6, **hold)), (0.08, dict()), (0.36, dict(hip=(-0.05, 0, 0.335), lean=(0, 24, -8), head=(0, -16, 48), lid=0.45, brow=-4)), (OFF, dict(hip=(0.02, 0, 0.545), lean=(0, 2, -10), head=(0, -6, 52), lid=0.10, brow=14), rush), (1.12, dict(hip=(0, 0, 0.50), lean=(0, 4, -16), head=(0, 8, 58), gaze=(1, -0.45, -0.25), lid=0.22)), (1.34, dict(lean=(0, 3, -18), head=(0, 12, 60))), (1.68, dict(lid=0.36, brow=8)), (1.96, dict(lean=(0, 0, -8), head=(0, -2, 52), gaze=(1, -0.1, -0.35), eL=(-0.2, 1, -0.4), eR=(-0.2, -1, -0.4))), (LAND, dict(hip=(0, 0, 0.50), head=(0, 4, 48))),
        (LAND + 0.11, dict(hip=(-0.05, 0, 0.345), lean=(0, 20, -4), head=(0, -10, 44), lid=0.6)), (LAND + 0.30, dict(hip=(0, 0, 0.49), lean=(0, 0, 0), head=(0, -4, 42), lid=0.30)),
        (2.72, dict(hip=(0, 0, 0.475), lean=(0, -1, 0), head=(0, -4, 34), gaze=(1, -0.30, -0.08), **side)), (3.35, dict(lean=(0, 0, 0), head=(0, -6, 16))), (3.60, dict(hip=(0, 0, 0.495), lean=(0, -5, 0), head=(0, -6, 12), lid=0.40, brow=9, browz=0.015, **akim)), (3.72, dict(head=(0, -9, 12))), (3.88, dict(head=(0, 9, 12), hip=(0, 0, 0.485))), (4.08, dict(head=(0, -8, 12), hip=(0, 0, 0.495))), (4.22, dict()),
        (4.55, dict(head=(-14, 10, 10), lean=(-3, 3, 0), gaze=(1, 0.10, 0.45), lid=0.45, brow=4, browz=0.0)), (5.36, dict(head=(-10, 8, 14), lid=0.60)),
        (5.56, dict(head=(0, 8, 20), lean=(0, 2, 0), gaze=(1, 0.40, -0.35), lid=0.16, brow=14, browz=0.02)), (5.80, dict()), (5.90, dict(head=(10, 0, 6), gaze=(1, 0.05, 0.02), brow=20, browz=0.03, hip=(0, 0, 0.503))), (6.06, dict()), (6.22, dict(head=(0, 2, 10), hip=(0, 0, 0.485), brow=6, browz=0.0, gaze=(1, 0.2, -0.2), lid=0.3))
        , (6.52, dict(hip=(0, 0, 0.495), lean=(0, -7, 0), head=(0, -4, 14), gaze=(1, -0.42, -0.04), lid=0.50, brow=8, browz=0.012, **akim)), (HIT, dict()),
        # from behind: the hips go first, head, arms and legs stay behind: bent over backwards round the anchor
        (HIT + 1 / FPS, dict(lean=(0, -26, 0), head=(0, -14, 14), gaze=(1, 0, 0.1), lid=0.0, wide=1.0, brow=30, browz=0.04, mouth=1.0, L=(-0.10, 0.62, 0.80), R=(-0.10, -0.62, 0.80)), brake), (HIT + 4 / FPS, dict(lean=(0, -44, 0), head=(0, 30, 16), L=(-0.52, 0.50, 0.92), R=(-0.50, -0.46, 1.00), eL=(0, 1, -0.4), eR=(0, -1, -0.4)))], dict(helmet=True, kL=(1, 0.35, 0), kR=(1, -0.35, 0)))
    def body(p): return T(*p["hip"]) @ R("Z", p["lean"][2]) @ R("Y", p["lean"][1]) @ R("X", p["lean"][0])
    def headof(p): return body(p) @ T(0, 0, 0.54) @ R("Z", p["head"][2]) @ R("Y", p["head"][1]) @ R("X", p["head"][0]) @ T(0, 0, 0.265)
    hipv = Vector((0, 0, 0.55))
    def man(t):
        """his own space on the stage"""
        u = float(way(t)[0]); z, d = jump(t); c = Vector((A0[0] + (B0[0] - A0[0]) * u, 0, z)) - WN * d; M = T(*c) @ R("Z", float(yaw(t)[0]) - (8 * soft((t - HIT) * FPS / 3) if t > HIT else 0))
        if t > HIT: n = (t - HIT) * FPS; M = T(-gone(t), 0, 0.05 * soft(n / 4)) @ T(*c) @ T(*hipv) @ R("Y", -20 * soft(n / 6)) @ T(*(-hipv)) @ T(*(-c)) @ M
        return M
    def wiping(t):
        """the glove on the glass: angle round the head, how high, how far off the glass"""
        az, el, off = path([(4.30, 45, 0, 0.22), (4.58, 6, 25, 0.0), (4.90, 72, 27, 0.0), (5.00, 72, 27, 0.012), (5.26, 8, 23, 0.0), (5.36, 8, 23, 0.004), (5.52, 40, 6, 0.20)])(t); a, e = math.radians(az), math.radians(el); return Vector((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e))) * (0.385 + 0.058 + off)
    def grip(t, sg):                                                   # his hands on the ends of the last block, then flat on top for the pats
        B = lastblock(t); e = -1 if sg > 0 else 1; h = B @ Vector((e * 0.250, -0.075 if sg > 0 else 0, -0.04)); h = h.lerp(B @ Vector((e * 0.13, -0.176, 0.02)), up(t, 1.06, 1.20)); p = 0.075 * (up(t, 1.44, 1.51) - up(t, 1.51, 1.57, rush)); q = B @ Vector((e * 0.10 - 0.02, -0.110, 0.205 + p * (sg > 0))); return h.lerp(q, up(t, 1.36, 1.46)) + Vector((0, 0, 0.06 * math.sin(math.pi * up(t, 1.34, 1.47)))) + WN * 0.05 * math.sin(math.pi * up(t, 1.34, 1.47))
    def whistling(t): return max(up(t, a, a + 0.12) * (1 - up(t, b - 0.10, b)) if b < HIT else up(t, a, a + 0.15) * (t < HIT) for a, b in ((-1, WHISTLE[0][1]), WHISTLE[1]))
    def pose(t):
        p = keys(t); h = whistling(t); ph = math.pi * t / BEAT; b = math.sin(ph); M = man(t).inverted(); sway = 1.0 if t > 6 else 0.35
        p["hip"] = tuple(np.array(p["hip"]) + (0, 0.010 * h * b * sway, 0.003 * math.sin(t * 2.6))); p["head"] = tuple(np.array(p["head"]) + (6.5 * h * b, 1.8 * h * abs(b), 2 * h * b))
        if t <= HIT:
            fL, fR = M @ foot(1, t), M @ foot(-1, t); p["fL"], p["fR"] = tuple(fL), tuple(fR); p["toe"] = (-100 * fL.z, -100 * fR.z) if t > LAND else (0, 0); w = up(t, 2.5, 2.7) * (1 - up(t, 3.2, 3.4)); p["hip"] = (p["hip"][0], p["hip"][1], p["hip"][2] - 0.012 * w + 0.016 * w * abs(math.sin(math.pi * (t - 2.50) / 0.30)))
            if t > 6.4: p["toe"] = (-17 * h * max(0, b), 0)                     # taps with one foot
        else:
            n = (t - HIT) * FPS; k = soft(n / 4); p["fL"] = tuple(Vector((0.03, 0.16, 0)).lerp(Vector((-0.36, 0.26, 0.10)), k)); p["fR"] = tuple(Vector((0.03, -0.16, 0)).lerp(Vector((-0.28, -0.24, 0.02)), k)); p["toe"] = (45 * k, 38 * k)
        if OFF - 0.06 < t < LAND + 0.05:                                # in the air: the legs hang loose, toes down
            k = up(t, OFF - 0.06, OFF + 0.12) * (1 - up(t, LAND - 0.12, LAND)); p["fL"] = tuple(Vector(p["fL"]) + Vector((-0.05, 0.02, 0.045)) * k); p["fR"] = tuple(Vector(p["fR"]) + Vector((-0.13, -0.02, 0.10)) * k); p["toe"] = (24 * max(k, up(t, OFF - 0.12, OFF) * (t < OFF)), 34 * max(k, up(t, OFF - 0.12, OFF) * (t < OFF)))
        if t < 1.92:
            u = 1 - up(t, 1.60, 1.84)
            for sg, q in ((1, "L"), (-1, "R")): p[q] = tuple(Vector(p[q]).lerp(M @ grip(t, sg), u) + Vector((-0.10, 0.08 * sg, 0.10)) * math.sin(math.pi * u) * (t > 1.5))
        if 4.22 < t < 6.6:
            w = up(t, 4.24, 4.56) * (1 - up(t, 5.36, 5.56)); H = headof(p) @ wiping(t); look = Vector((0.44, 0.20, 0.86)); shr = up(t, 5.82, 5.94, pop) * (1 - up(t, 6.04, 6.10)); fk = up(t, 6.08, 6.14) ; fo = up(t, 6.14, 6.22, rush); u = up(t, 5.36, 5.56) * (1 - up(t, 6.32, 6.55)); L = look.lerp(Vector((0.26, 0.56, 0.86)), shr).lerp(Vector((0.30, 0.42, 0.92)), fk).lerp(Vector((0.36, 0.62, 0.44)), fo)
            base = Vector(p["L"]); p["L"] = tuple(base.lerp(L, u).lerp(H, w)); p["eL"] = mix(p["eL"], (-0.2, 1, -0.5), max(u, w)); p["R"] = tuple(Vector(p["R"]).lerp(Vector((0.26, -0.56, 0.86)), shr)); p["eR"] = mix(p["eR"], (-0.2, -1, -0.5), shr)
        if 4.22 < t < 5.56: H_ = headof(p).translation; sh = body(p) @ Vector((0, 0.252, 0.415)); h_ = Vector(p["L"]); ELBOW[0] = (h_, H_ + ((h_ - H_).normalized() + (sh - H_).normalized() + Vector((0.10, 0.25, 0))).normalized() * 0.57, w)
        else: ELBOW[0] = None
        p["lid"] = p["lid"] + (0.22 * h * (0.5 + 0.5 * math.sin(ph * 0.5)) if t < HIT else 0); return p, h
    # ---- the anchor: one straight level line from the right into his back
    bk = man(HIT) @ body(keys(HIT)) @ Vector((-0.40, 0, 0.16)); H0 = unit((bk.x + 0.02, bk.y - 0.03, bk.z)); u_, ay = Vector((1, 0, 0)), Vector((0, 1, 0)).cross(Vector((1, 0, 0))); ax = ay.cross(u_); face = Matrix((ax, ay, u_)).transposed().to_4x4() @ R("Z", 28)
    def low(t): return H0 + u_ * (V * G * (HIT - t)) if t <= HIT else H0 - u_ * (gone(t) * G) - u_ * 0.04 * soft((t - HIT) * FPS / 2)
    def anc(t): return T(*low(t)) @ face @ S(SIZE)
    def rope(t):
        L = 3.4; s = np.linspace(0, L, 120); r0 = anc(t) @ Vector((0, 0, 0.85)); w = s / L; h = up(t, HIT, HIT + 4 / FPS); q = np.array(r0) + s[:, None] * np.array(u_); amp = (0.012 + 0.10 * h * w) * np.minimum(1, w * 8); q += (amp * np.sin(w * 17 - t * 24))[:, None] * np.array(ay) + (amp * 0.5 * np.sin(w * 12 - t * 19 + 1))[:, None] * np.array(ax); q[:, 2] = np.maximum(q[:, 2], fl(q[:, 0], q[:, 1]) + 0.004); return q
    OUT, ROPE = HIT + 13 / FPS, HIT + 32 / FPS; SEEN = HIT - 14 / FPS
    # ---- dust
    wall = WALL; mw = CROSS; lft = (-0.85, -0.05, 0.42); D = "#a8a49d"
    dirt = [Grit("set", unit((W0.x, W0.y, (ROWS - 1) * BH)), (0, 0, 1), 0.16, 0.95, 60, 1.62, 1.34, 0.03, D, (0.0008, 0.0024), 61, fl, 0.030), Grit("pat1", unit((W0.x, W0.y, ROWS * BH)), (0, 0, 1), 0.14, 0.9, 50, 1.62, 1.57, 0.03, D, (0.0008, 0.0022), 62, fl, 0.022), Grit("off_", unit((A0[0], A0[1], 0.02)), (0, 0, 1), 0.30, 0.95, 160, 1.62, OFF, 0.05, D, (0.0010, 0.0034), 63, fl, 0.040), Grit("land", unit((A0[0], A0[1], 0.02)), (0, 0, 1), 0.36, 0.96, 240, 1.62, LAND, 0.05, D, (0.0010, 0.0036), 64, fl, 0.045)]
    dirt += [Grit("step%d" % j, unit(p), (0.4, 0, 1), 0.20, 0.9, 50, 1.62, a, 0.04, D, (0.0008, 0.0028), 70 + j, fl, 0.022) for j, (a, p) in enumerate([(b, q) for sg in (1, -1) for a_, b, _, q in steps[sg]])]
    fk = man(6.18) @ Vector((0.36, 0.60, 0.55)); dirt += [Grit("flick", unit(fk), man(6.18).to_3x3() @ Vector((0.3, 1, -0.5)), 0.55, 0.35, 90, 1.62, 6.17, 0.04, "#c4bfb6", (0.0010, 0.0030), 80, fl, 0.012)]
    dirt += [Grit("off", unit(bk), (-0.7, -0.2, 0.6), 0.9, 0.8, 380, 1.62, HIT, 0.02, "#c4bfb6", (0.0010, 0.0034), 33, fl, 0.06), Grit("feet", unit((B0[0], 0, 0.02)), (-0.7, 0, 0.7), 1.1, 0.7, 420, 1.62, HIT, 0.05, D, (0.0010, 0.0042), 34, fl, 0.05)]
    dirt += [Grit("burst%d" % j, unit((mw.x, mw.y, z)), lft, v_, 0.62, n, 1.62, wall, 0.05, c, s_, 40 + j, fl, 0.06) for j, (z, v_, n, c, s_) in enumerate(((0.75, 1.9, 700, "#98948e", (0.0010, 0.0040)), (0.45, 1.4, 700, D, (0.0010, 0.0040)), (0.95, 1.5, 120, "#8b8781", (0.003, 0.009)), (0.05, 1.0, 600, D, (0.0010, 0.0040))))]
    if fall:                                                          # every block that comes down hard kicks up a little
        n = 0
        for j in range(len(BK)):
            z = fall.p[:, j, 2]; vz = np.diff(z) * SEE; hits = [i for i in range(8, len(vz) - 2) if vz[i - 3] < -0.9 and vz[i + 1] > -0.35 and abs(fall.p[i, j, 0]) < 4]; at = -99
            for i in hits:
                if i - at > 20 and n < 26: at = i; n += 1; dirt.append(Grit("down%d" % n, unit((fall.p[i, j, 0], fall.p[i, j, 1], 0.02)), (0, 0, 1), 0.30, 0.95, 70, 1.62, HIT + i / SEE, 0.04, D, (0.0010, 0.0034), 200 + n, fl, 0.035))
    for q in dirt: q.v[:, 1] = np.where(q.v[:, 1] < -0.30, -q.v[:, 1], q.v[:, 1])      # nothing right in front of the lens
    FO = unit((1.75, 1.70, 0)); FO.z = float(fl(FO.x, FO.y)); cm = K.mat("cord#f5b400", "#f5b400", 0.75, vary=0.22); cb = [n for n in cm.node_tree.nodes if n.type == "BSDF_PRINCIPLED"][0].inputs; cb["Emission Color"].default_value = (0.9, 0.45, 0.01, 1); cb["Emission Strength"].default_value = 0.45
    def fr(i):
        t = i / FPS; d = 0.25 / FPS
        if t < OUT:
            p, h = pose(t); p = blink(p, t, (0.26, 1.76, 2.60, 4.36, 5.72)) if t < 6 else p; M = lambda q: ST @ man(q); K.bend = bend_round; him.set(p, M(t)); K.bend = _bend; lips(him.k, h, 1 + 0.10 * math.sin(math.floor(t / (BEAT / 2)) * 2.4) if h > 0 else 1); visor.fit(him.k, 1.0); move(him.k.root, i, M(t - d), M(t + d), M(t))
        else: him.hide()
        for j, q in enumerate(BK): moving(q, i, lambda s, j=j: ST @ blk(j, s)); q.scale = (G,) * 3
        if SEEN < t < OUT: moving(an.root, i, anc); an.root.scale = (SIZE,) * 3
        else: an.root.animation_data_clear(); an.root.matrix_basis = T(0, 0, -50)
        if SEEN < t < ROPE and (rope(t)[0][0] > -9): cord("rope", rope(t), 0.0062, n=6)
        else: drop("rope")
        tl = max(0.0, t - wall); q = 26 * soft(tl * FPS / 6) * math.exp(-0.95 * tl); drop("flag"); flag_kit(T(*FO) @ S(G) @ R("Z", 80), (0.4 * q * math.sin(2 * math.pi * 1.9 * tl), -q * math.cos(2 * math.pi * 1.6 * tl)), min(1.0, q / 16), t)
        for q in dirt: q.set(t)
        cam.set(t)
    fr.marks = lambda i: {}; return fr


if __name__ == "__main__":
    if "bake" in sys.argv: bake()
