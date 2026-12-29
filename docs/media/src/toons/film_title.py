"""bu4_title, the title of the film: the launcher hits the deck and nine huge steel letters slam into the ground behind the rover. They stand for four beats, then they come down one after the other into a column at the left; each opens into its word (over_title.py writes the words).
The machine, the rover and the ground come from film_base.lifted (names, no numbers: its clock may move). The letters are my own drawing, no font."""
import math, os
import numpy as np
from anim import *
from film import shot
import film_base as FB, film_build as BU, party as PT, dance as DN, beat, worlds as W, outside2 as O2

WORDS = ("Ground", "Retaining", "Anchor", "Projectile", "Placed", "Self", "Tensioning", "Auger", "Rig")
B = beat.BEAT                                                          # one beat; the picture i of this shot is at i / FPS seconds after the blow (beat 0)

# ------------------------------------------------------------------ the letters: height 1, thick strokes, cut corners like armour plate. (outline, holes), against the clock
S_, C_, I_ = 0.185, 0.115, 0.045                                       # stroke, cut of the outer corners, of the inner ones
def _hole(x0, y0, x1, y1, c=I_): return [(x0, y0 + c), (x0, y1 - c), (x0 + c, y1), (x1 - c, y1), (x1, y1 - c), (x1, y0 + c), (x1 - c, y0), (x0 + c, y0)]
def _letters():
    w, s, c, i = 0.55, S_, C_, I_; b = 0.17                             # b: thickness of the lying strokes
    G = [(c, 0), (w - c, 0), (w, c), (w, 0.60), (0.235, 0.60), (0.235, 0.435), (w - s, 0.435), (w - s, b + i), (w - s - i, b), (s + i, b), (s, b + i), (s, 1 - b - i), (s + i, 1 - b), (w - s - i, 1 - b), (w - s, 1 - b - i), (w - s, 0.745), (w, 0.745), (w, 1 - c), (w - c, 1), (c, 1), (0, 1 - c), (0, c)]                      # the bar of the G is high and long: in the dust it must never look like a C
    P = [(0, 0), (s, 0), (s, 0.36), (w - c, 0.36), (w, 0.36 + c), (w, 1 - c), (w - c, 1), (0, 1)]; p = _hole(s, 0.36 + b, w - s, 1 - b)
    R = [(0, 0), (s, 0), (s, 0.36), (w - s - 0.035, 0.36), (w - s, 0.32), (w - s, 0), (w, 0), (w, 0.375), (w - 0.07, 0.445), (w, 0.515), (w, 1 - c), (w - c, 1), (0, 1)]
    a = 0.60; A = [(0, 0), (s, 0), (s + 0.027, 0.20), (a - s - 0.027, 0.20), (a - s, 0), (a, 0), (a - 0.115, 0.93), (a - 0.175, 1), (0.175, 1), (0.115, 0.93)]; q = [(s + 0.047, 0.36), (0.268, 0.80), (0.282, 0.83), (a - 0.282, 0.83), (a - 0.268, 0.80), (a - s - 0.047, 0.36)]
    m, u = 0.5 - b / 2, 0.5 + b / 2; k = 0.07
    S = [(c, 0), (w - c, 0), (w, c), (w, u - k), (w - k, u), (s + i, u), (s, u + i), (s, 1 - b - i), (s + i, 1 - b), (w - s - i, 1 - b), (w - s, 1 - b - i), (w - s, 0.70), (w, 0.70), (w, 1 - c), (w - c, 1), (c, 1), (0, 1 - c), (0, m + k), (k, m), (w - s - i, m), (w - s, m - i), (w - s, b + i), (w - s - i, b), (s + i, b), (s, b + i), (s, 0.30), (0, 0.30), (0, c)]
    t = 0.54; T_ = [(t / 2 - s / 2, 0), (t / 2 + s / 2, 0), (t / 2 + s / 2, 1 - b), (t, 1 - b), (t, 1 - 0.05), (t - 0.05, 1), (0.05, 1), (0, 1 - 0.05), (0, 1 - b), (t / 2 - s / 2, 1 - b)]
    return dict(G=(G, [], w), R=(R, [p], w), A=(A, [q], a), P=(P, [p], w), S=(S, [], w), T=(T_, [], t))
LET = _letters(); NAME = "GRAPPSTAR"; GAP = 0.050; DEEP = 0.30; CHAM = 0.022; THIN = 0.84      # THIN: drawn narrower than above, taller looks tougher
WIDE = sum(LET[c][2] * THIN for c in NAME) + GAP * 8                          # of the whole word, height 1


def steel(name, col, rough, wear=0.0, bump=0.6):
    """worn metal: big patches, fine scratches; Object coordinates, so it moves with the letter"""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; N = nt.nodes.new; L = nt.links.new; b = [q for q in nt.nodes if q.type == "BSDF_PRINCIPLED"][0]; tc = N("ShaderNodeTexCoord")
    def noise(scale, detail, sc=(1, 1, 1)): mp = N("ShaderNodeMapping"); mp.inputs["Scale"].default_value = sc; L(tc.outputs["Object"], mp.inputs[0]); n = N("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = scale; n.inputs["Detail"].default_value = detail; L(mp.outputs[0], n.inputs["Vector"]); return n.outputs[0]
    def rng(x, a, b_, c, d): r = N("ShaderNodeMapRange"); [setattr(r.inputs[k], "default_value", v) for k, v in ((1, a), (2, b_), (3, c), (4, d))]; L(x, r.inputs[0]); return r.outputs[0]
    def mix(f, a, b_): r = N("ShaderNodeMix"); r.data_type = "RGBA"; L(f, r.inputs[0]); r.inputs[6].default_value = (*a, 1); r.inputs[7].default_value = (*b_, 1); return r.outputs[2]
    patch = noise(3.2, 5); fine = noise(26, 6); scr = noise(5, 3, (1.0, 1.0, 26.0))
    oi = N("ShaderNodeObjectInfo"); mu = N("ShaderNodeVectorMath"); mu.operation = "MULTIPLY"; L(mix(rng(patch, 0.35, 0.68, 0, 1), tuple(c * 0.62 for c in col), tuple(min(c * 1.35, 1) for c in col)), mu.inputs[0]); L(oi.outputs["Color"], mu.inputs[1]); L(mu.outputs[0], b.inputs["Base Color"]); b.inputs["Metallic"].default_value = 1.0
    add = N("ShaderNodeMath"); add.operation = "ADD"; L(rng(patch, 0.3, 0.7, rough - 0.10, rough + 0.12), add.inputs[0]); L(rng(fine, 0.35, 0.7, -0.06, 0.08), add.inputs[1]); L(add.outputs[0], b.inputs["Roughness"])
    h = N("ShaderNodeMath"); h.operation = "ADD"; L(fine, h.inputs[0]); L(scr, h.inputs[1]); bp = N("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump; bp.inputs["Distance"].default_value = 0.004; L(h.outputs[0], bp.inputs["Height"]); L(bp.outputs[0], b.inputs["Normal"]); return m


def letter(ch, mats, bolts=True):
    """one letter, height 1, front towards -y, foot at z = 0, middle at x = 0, y = 0"""
    out, holes, w = LET[ch]; cu = bpy.data.curves.new("let", "CURVE"); cu.dimensions = "2D"; cu.fill_mode = "BOTH"; cu.extrude = DEEP / 2 - CHAM; cu.bevel_depth = CHAM; cu.bevel_resolution = 0; cu.offset = -CHAM
    for ring in [out] + holes: sp = cu.splines.new("POLY"); sp.points.add(len(ring) - 1); [setattr(sp.points[k], "co", ((x - w / 2) * THIN, y, 0, 1)) for k, (x, y) in enumerate(ring)]; sp.use_cyclic_u = True
    o = bpy.data.objects.new("let", cu); bpy.context.scene.collection.objects.link(o); me = bpy.data.meshes.new_from_object(o); bpy.data.objects.remove(o); me.transform(Matrix.Rotation(math.radians(90), 4, "X"))
    me.materials.clear(); [me.materials.append(m) for m in mats]; ny = np.empty(len(me.polygons) * 3, np.float32); me.polygons.foreach_get("normal", ny); ny = np.abs(ny.reshape(-1, 3)[:, 1]); me.polygons.foreach_set("material_index", np.where((ny > 0.2) & (ny < 0.97), 1, np.where(ny < 0.2, 2, 0)).astype(np.int32)); me.shade_flat(); ob = bpy.data.objects.new("title_" + ch, me); bpy.context.scene.collection.objects.link(ob); return ob


# ------------------------------------------------------------------ where everything stands
MID = Vector((W.ROVER[0], 0.0, 0.0)); TALL = 1.24; LOOK = -36.0         # middle of the rover; height of the letters (m; the rover with the launcher on it is 0.3 high); from which side the eye looks at the rover (degrees round, 0 = from the front)
AWAY = 4.02                                                            # from the first eye to the letters
def _dir(az): a = math.radians(az); return Vector((math.cos(a), math.sin(a), 0))
EYE0 = MID + _dir(LOOK) * 1.45 + Vector((0, 0, 0.125)); FWD = -_dir(LOOK - 5.0)      # first eye and where it looks (flat); the rover stands a little to the right of the middle
RIGHT = FWD.cross(Vector((0, 0, 1))).normalized()
EYES = path([(0.0, *EYE0, 9.8, 0.0, 21.0), (7.5 * B, *(EYE0 + FWD * 0.15), 9.2, 0.6, 21.0), (10.2 * B, *(EYE0 + FWD * 0.69 + RIGHT * 0.05 + Vector((0, 0, 0.077))), 4.4, 20.2, 24.0), (11.3 * B, *(EYE0 + FWD * 0.72 + RIGHT * 0.05 + Vector((0, 0, 0.078))), 4.3, 20.4, 24.0), (12.2 * B, *(EYE0 + FWD * 0.72 + RIGHT * 0.05 + Vector((0, 0, 0.078))), 4.3, 20.4, 24.0)])      # place, degrees up, degrees turned to the left, lens; it turns to the rover only when the last letter is on its way
def eye(t):
    """-> 4x4 of the camera, lens"""
    v = EYES(t); up_, le = math.radians(v[3]), math.radians(v[4]); f = Matrix.Rotation(le, 3, "Z") @ FWD; f = (f * math.cos(up_) + Vector((0, 0, math.sin(up_)))).normalized(); r = f.cross(Vector((0, 0, 1))).normalized(); u = r.cross(f)
    return Matrix.Translation(Vector(v[:3])) @ Matrix((r, u, -f)).transposed().to_4x4(), float(v[5])


# the column, in parts of the picture: left edge of the letters, top of the first row, from row to row, height of the letters (16:9)
COL_X, COL_Y, ROW, CAP = 0.050, 0.046, 0.0965, 0.080; NEAR = 0.40      # NEAR: so far before the eye (m)
def lands(k): return beat.lock(k) - 0.26 / FPS                         # on every half beat from the fourth on, already sharp in the picture of the hit; punch.py gives the picture a thump there
SHOT = 0.19                                                           # so long a letter is on its way (s): it leaves late, shoots and locks
def leaves(k): return lands(k) - SHOT


def standing(floor):
    """places of the nine letters behind the rover, on a slight bow round the eye"""
    out = []; x = -WIDE / 2; mid = EYE0.copy(); mid.z = 0
    for c in NAME:
        w = LET[c][2] * THIN; s = (x + w / 2) * TALL; x += w + GAP; a = s / 14; p = mid + FWD * (AWAY - 14 * (1 - math.cos(a))) + RIGHT * (14 * math.sin(a)); p.z = float(floor(p.x, p.y)) - 0.035
        n = (Matrix.Rotation(-a, 3, "Z") @ FWD).normalized()            # away from the eye
        out.append((p, Matrix((n.cross(Vector((0, 0, 1))), n, Vector((0, 0, 1)))).transposed().to_quaternion()))
    return out


def in_column(k, t):
    """4x4 (without size) and size of letter k when it stands in the column, fixed before the eye"""
    C, lens = eye(t); hw = NEAR * 18.0 / lens; hh = hw * 9 / 16; h = CAP * 2 * hh; x = -hw + COL_X * 2 * hw + 0.30 * THIN * h; y = hh - (COL_Y + ROW * k + CAP) * 2 * hh
    return C @ Matrix.Translation((x, y, -NEAR)) @ Matrix.Rotation(math.radians(-90), 4, "X") @ R("Z", 13), h


LOOKS = dict(graze=dict(face=(0.21, 0.217, 0.23), rough=0.40, edge=(0.82, 0.84, 0.88), sun=(LOOK - 66, 13, 8.0), rim=1900, front=330, side=950),
             back=dict(face=(0.30, 0.31, 0.33), rough=0.40, edge=(0.85, 0.87, 0.92), sun=(LOOK + 74, 14, 8.0), rim=1400, front=500, side=500),
             titan=dict(face=(0.52, 0.50, 0.47), rough=0.40, edge=(0.92, 0.90, 0.86), sun=(LOOK - 70, 12, 8.0), rim=1200, front=260, side=500),
             night=dict(face=(0.12, 0.123, 0.13), rough=0.30, edge=(0.90, 0.92, 0.96), sun=(LOOK - 64, 14, 8.0), rim=2200, front=500, side=1500))


def _up(o):
    while o: yield o; o = o.parent


def rattle(k, t):
    """after the blow: a letter tilts and settles (degrees sideways, degrees forward)"""
    g = np.random.default_rng(50 + k); a, b = g.uniform(1.6, 3.2) * g.choice((-1, 1)), g.uniform(-2.2, 2.2); e = math.exp(-max(t, 0) / 0.16) if t >= 0 else 1.0
    return a * e * math.cos(max(t, 0) * 6.283 / 0.21), b * e * math.cos(max(t, 0) * 6.283 / 0.17 + 0.5)


def hop(k, s):
    """between the beats a letter flies up and slams down exactly on the next one (its weight on the Moon and the length of a beat say how high: 10 cm); on every other beat it makes two small hops instead -> height (m), tilt sideways, forward (degrees)"""
    n = int(math.floor((s + DN.EARLY) / B)); g = FB.G0
    if n < 1: return 0.0, 0.0, 0.0
    T_ = B if n % 4 == 3 or (n + k) % 2 == 0 else B / 2; a = (s + DN.EARLY - n * B) % T_; w = 1 if (n * 5 + k * 3) % 4 < 2 else -1; j = 3.2 * math.exp(-a / 0.10) * math.sin(6.2832 * a / 0.17)      # thrown up; still ringing from the blow
    return (g * T_ / 2) * a - g * a * a / 2, w * 2.6 * (T_ / B) * math.sin(math.pi * a / T_) + j, w * -2.2 * (T_ / B) * math.sin(math.pi * a / T_)


def pulse(t, first=1, last=99):
    """1 on every beat, gone after a third of it"""
    n = int(math.floor(t / B + 1e-6)); return math.exp(-(t - n * B) / 0.080) if first <= n <= last else 0.0


def flight(k, s, ST, base):
    """where letter k is at the second s: behind the rover, on its way, in the column -> 4x4, size, how dark (1 = as it is).
    The way is planned in the picture (parts of its width and height): first down or up to the height of its own row, then to the left, so that it never crosses a word that stands and never touches the edge"""
    a, b = leaves(k), lands(k)
    if s <= a: return (*base(k, s), 1.0)
    M1, h1 = in_column(k, s)
    if s >= b:                                                         # locked: a dead stop; then it dances with the others: every hit makes it bigger for a moment and twists it on its foot
        T = FB.HIT + s; on = min((s - b) / 0.08, 1.0); return M1 @ R("Z", 17 * on * DN.jerk(T, k)) @ R("Y", 3.0 * on * DN.tremble(T, k)[0]), h1 * (1 + (0.030 if k % 2 == 0 else 0.018) * math.exp(-(s - b) / 0.022) + 0.085 * DN.swing(round(T, 5), FB.HIT + b - 0.1, k)), 1.0
    u = ((s - a) / (b - a)) ** 1.3; M0, h0 = base(k, a); C, lens = eye(s); tx = 18.0 / lens; ty = tx * 9 / 16; q = C.inverted() @ M0.to_translation(); d0 = -q.z
    X0 = (q.x / (d0 * tx) + 1) / 2; H0 = h0 / (2 * d0 * ty); Y0 = (1 - q.y / (d0 * ty)) / 2 - H0; X1, Y1, H1 = COL_X + 0.30 * THIN * CAP * 9 / 16, COL_Y + ROW * k, CAP      # middle, top edge, height
    Xp = min(X0, 0.37); X = X0 + (Xp - X0) * soft(u / 0.74) + (X1 - Xp) * rush((u - 0.70) / 0.30); Y = Y0 - 0.05 * math.sin(math.pi * min(u / 0.6, 1)) + (Y1 - Y0) * soft((u - 0.30) / 0.44 if Y1 > Y0 else u / 0.8); eh = u ** 1.8; H = H0 ** (1 - eh) * H1 ** eh * (1 + 0.15 * math.sin(math.pi * min(u / 0.8, 1))); d = d0 * (NEAR / d0) ** (min(u / 0.76, 1) ** 0.72)      # beside the column at the height of its row, then to the left with force
    low = 0.5 + (0.10 / d + math.tan(math.radians(float(EYES(s)[3])))) / (2 * ty); w = soft(u / 0.12); H = min(H, H * (1 - w) + max(low - Y, CAP) * w)      # never into the ground
    p = C @ Vector(((2 * X - 1) * d * tx, (1 - 2 * (Y + H)) * d * ty, -d)); e = soft(min(u / 0.70, 1));                    # no spin: it stays readable
    r_ = M0.to_quaternion().slerp(M1.to_quaternion(), e)
    return Matrix.Translation(p) @ r_.to_matrix().to_4x4() @ R("Y", -13 * math.sin(math.pi * min(u / 0.7, 1))), H * 2 * d * ty, 1 - DIM * soft(u / 0.22) * (1 - soft((u - 0.38) / 0.24))
DIM = 0.72                                                             # so much darker is the steel in flight: turning a flat side to the sun it would flash white


def rocking(t):
    """the rover under the blow, seen big: wheels up, body against the wheels, nose up (as film_build.bounce)"""
    a = t - FB.HIT
    if a < 0: return 0.0, 0.0, 0.0
    v = 0.17; hop = max(v * a - FB.G0 * a * a / 2, 0.0); a2 = max(a - 2 * v / FB.G0, 0.0); b, n = -0.006 * math.exp(-a2 / 0.22) * math.cos(a2 * 6.283 / 0.30), 1.5 * math.exp(-a / 0.30) * math.sin(a * 6.283 / 0.42)
    k = int(math.floor((a + DN.EARLY) / B))
    if k >= 1 and t < DN.QUIET + 0.3 and k < 16:                       # and on every beat it jumps again, nose up on one, nose down on the next
        a = a + DN.EARLY - k * B; v = 0.30 if k % 4 == 3 else 0.21; T_ = 2 * v / FB.G0; hop += max(v * a - FB.G0 * a * a / 2, 0.0); a2 = max(a - T_, 0.0); e = math.exp(-a2 / 0.12); b -= 0.008 * (v / 0.3) * e * math.sin(6.283 * a2 / 0.24) if a2 > 0 else 0.0; n += (1 if k % 2 else -1) * (2.0 if k % 4 == 3 else 1.3) * (math.sin(math.pi * a / T_) if a < T_ else -0.4 * e * math.sin(6.283 * a2 / 0.24))
    return hop, b, n


def fine_dust(real):
    """the crumbs on the deck, half as big: here one stands close before them"""
    def f(*a):
        out = real(*a)
        for g in out: g.z = g.z * 0.45
        return out
    return f


def clouds(ST):
    """the thick part of the dust: soft sheets that shoot up at the feet and sink again. -> set(t)"""
    m = bpy.data.materials.new("tit_cloud"); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N = nt.nodes.new; L = nt.links.new; o = N("ShaderNodeOutputMaterial"); t = N("ShaderNodeBsdfTransparent"); d = N("ShaderNodeBsdfDiffuse"); d.inputs[0].default_value = (0.42, 0.41, 0.40, 1); e = N("ShaderNodeEmission"); e.inputs[0].default_value = (0.5, 0.5, 0.52, 1); e.inputs[1].default_value = 0.10; ad = N("ShaderNodeAddShader"); L(d.outputs[0], ad.inputs[0]); L(e.outputs[0], ad.inputs[1]); x = N("ShaderNodeMixShader"); L(t.outputs[0], x.inputs[1]); L(ad.outputs[0], x.inputs[2]); L(x.outputs[0], o.inputs[0])
    tc = N("ShaderNodeTexCoord"); oi = N("ShaderNodeObjectInfo"); g = N("ShaderNodeTexGradient"); g.gradient_type = "SPHERICAL"; L(tc.outputs["Object"], g.inputs[0]); mp = N("ShaderNodeVectorMath"); mp.operation = "ADD"; L(tc.outputs["Object"], mp.inputs[0]); L(oi.outputs["Location"], mp.inputs[1]); n = N("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 2.4; n.inputs["Detail"].default_value = 7; L(mp.outputs[0], n.inputs["Vector"]); r = N("ShaderNodeMapRange"); r.inputs[1].default_value = 0.36; r.inputs[2].default_value = 0.70; L(n.outputs[0], r.inputs[0])
    a = N("ShaderNodeMath"); a.operation = "MULTIPLY"; L(g.outputs[1], a.inputs[0]); L(r.outputs[0], a.inputs[1]); c = N("ShaderNodeMath"); c.operation = "MULTIPLY"; c.use_clamp = True; L(a.outputs[0], c.inputs[0]); L(oi.outputs["Alpha"], c.inputs[1]); L(c.outputs[0], x.inputs[0])
    g_ = np.random.default_rng(3); out = []; me = bpy.data.meshes.new("tit_cloud"); me.from_pydata([(-1, 0, -1), (1, 0, -1), (1, 0, 1), (-1, 0, 1)], [], [(0, 1, 2, 3)]); me.materials.append(m)
    for j in range(22):
        k = j % 9; p, q = ST[k]; ob = bpy.data.objects.new("tit_cloud", me); bpy.context.scene.collection.objects.link(ob); ob.rotation_mode = "QUATERNION"; ob.rotation_quaternion = q; ob.visible_shadow = False; side = 1 if j < 18 else -1; out.append((ob, p + (q @ Vector((g_.uniform(-0.35, 0.35), -side * (0.24 + 0.02 * j / 26 + 0.012 * k), 0))), q @ Vector((g_.uniform(-0.25, 0.25), -side * g_.uniform(0.25, 0.75), 0)), g_.uniform(0.22, 0.40) if side > 0 else g_.uniform(0.9, 1.4), g_.uniform(0.8, 1.2)))
    def set_(t):
        for ob, p, v, z, w in out:
            on = -0.02 <= t < 2.0; ob.hide_render = not on
            if not on: continue
            r_ = 1 - math.exp(-max(t + 0.03, 0) / 0.16); h = z * r_ * (1 - 0.78 * soft((t - 0.30) / 1.5)); ob.location = p + v * (0.75 * r_ + 0.12 * t) + Vector((0, 0, h * 0.22)); ob.scale = (0.30 + 0.62 * r_ + 0.10 * t, 1, max(h, 0.02)); ob.color = (1, 1, 1, 2.2 * w * min(1, max(t + 0.03, 0) / 0.05) * (1 - soft((t - 0.12) / 1.9)) ** 1.3)
    return set_


def stones(floor):
    """loose stones near the rover and before the letters hop on the blow and on the beats. -> set(t, i)"""
    g = np.random.default_rng(21); rock = W.Q.dust(False, True); src = [E.mesh("tit_rk", *E.ico(3, 80 + j, 0.16, 0.7), rock, smooth=0) for j in range(5)]; out = []
    for j in range(64):
        f, r_ = g.uniform(1.0, 3.7), g.uniform(-1, 1); r_ *= 0.35 + 0.62 * f; p = EYE0 + FWD * f + RIGHT * r_; z = 0.008 * (g.random() ** -0.5) * (0.6 + 0.35 * f); z = min(z, 0.012 + 0.010 * f)
        if (Vector((p.x, p.y, 0)) - MID).length < 0.42: continue
        p.z = float(floor(p.x, p.y)) + z * 0.35; ob = bpy.data.objects.new("tit_stone", src[j % len(src)]); bpy.context.scene.collection.objects.link(ob); out.append((ob, p, z, g.uniform(0.35, 1.15), Vector((g.normal(0, 0.10), g.normal(0, 0.10), 0)), Vector(g.normal(size=3)).normalized(), g.uniform(120, 420)))
    G_ = FB.G0
    def at(e, t):
        ob, p, z, v, w, ax, sp = e; d = Vector((0, 0, 0)); tt = max(t, 0.0); T1 = 2 * v / G_; T2 = 2 * v * 0.28 / G_
        if tt < T1: hgt, go = v * tt - G_ * tt * tt / 2, tt
        elif tt < T1 + T2: q = tt - T1; hgt, go = v * 0.28 * q - G_ * q * q / 2, T1 + 0.4 * q
        else: hgt, go = 0.0, T1 + 0.4 * T2
        x = p + w * go; x.z += hgt; return Matrix.Translation(x) @ Matrix.Rotation(math.radians(sp * go), 4, ax)
    def set_(t, i):
        h = 0.25 / FPS
        for e in out: move(e[0], i, at(e, t - h), at(e, t + h), at(e, t)); e[0].scale = (e[2],) * 3
    return set_


def title(o, look=None):
    q = LOOKS[look or os.environ.get("GS_LOOK", "graze")]; t0 = FB.HIT; had = FB.bounce, BU.bounce, FB.dust; FB.bounce = BU.bounce = rocking; FB.dust = fine_dust(FB.dust)
    try: both = FB.lifted(t0)
    finally: FB.bounce, BU.bounce, FB.dust = had
    sc = bpy.context.scene; cam = sc.camera; floor = _floor(); sc.cycles.transparent_max_bounces = 48
    mats = [steel("tit_face", q["face"], q["rough"]), steel("tit_edge", q["edge"], 0.24, bump=0.4), steel("tit_side", tuple(c * 0.8 for c in q["face"]), q["rough"] + 0.06)]
    L_ = [letter(c, mats) for c in NAME]; ST = standing(floor)
    sun = bpy.data.objects["sun"]; az, el, en = q["sun"]; d = _dir(az) * math.cos(math.radians(el)) + Vector((0, 0, math.sin(math.radians(el)))); sun.rotation_mode = "QUATERNION"; sun.rotation_quaternion = (-d).to_track_quat("-Z", "Y"); sun.data.energy = en; e_ = bpy.data.objects.get("earth")
    if e_: e_.hide_render = True
    c = EYE0 + FWD * AWAY + Vector((0, 0, TALL * 0.5)); P = lambda f, r, z: c + FWD * f + RIGHT * r + Vector((0, 0, z))
    lamp = [E.area("tit_rim", P(2.2, 0, 2.6), c + Vector((0, 0, 0.3)), (7.5, 0.8), q["rim"], (0.80, 0.90, 1.0)), E.area("tit_side", P(0.4, 4.9, 0.3), c, (0.7, 2.4), q["side"], (1.0, 0.80, 0.58)), E.area("tit_front", P(-2.6, -2.2, 2.2), c, (3.6, 0.7), q["front"], (0.80, 0.88, 1.0))]
    near = [E.area("tit_key", (0, 0, 0), (0, 0, -1), (0.09, 1.10), 1.0, (0.92, 0.96, 1.0)), E.area("tit_low", (0, 0, 0), (0, 0, -1), (0.05, 1.10), 1.0, (1.0, 0.84, 0.64))]; place_ = [((-0.387, 0.013, -0.142), 5.6), ((-0.110, 0.0, -0.258), 0.42)]
    for a in lamp + near: BU.FI.only(a, L_ if a in lamp else []); a.data.use_shadow = False
    lit = set()
    def under(o_): return any(x.name in ("rover", "size") or x.name.startswith("rover") for x in _up(o_))
    fill = E.area("tit_fill", (0, 0, 0), (0, 0, -1), 0.7, 1.0, (0.86, 0.92, 1.0)); BU.FI.only(fill, [o_ for o_ in bpy.data.objects if o_.type == "MESH" and under(o_)]); fill.data.use_shadow = False      # so that wheels and body do not drown in black
    stars(cam); cloud = clouds(ST); jump = stones(floor); mach = [o_ for o_ in bpy.data.objects if o_.type in ("MESH", "CURVE") and under(o_)]; lamps = PT.Lamps(mach, [o_ for o_ in bpy.data.objects if o_.type == "MESH" and (o_.name in ("moon", "rocks") or o_.name.startswith("rk"))], None)
    motes = PT.Motes("mote_t", EYE0 + FWD * 2.3 + Vector((0, 0, 0.55)), np.array((2.2, 2.2, 0.62)), 2.4, 520, t0 - 1.2, DN.QUIET - 0.6, None, 7); wave = PT.Wave("wave_t", (0.62, 0.80, 1.0), None); mid = np.array(MID) + np.array((0, 0, float(floor(MID.x, MID.y)) + 0.035)); tint = [a.data.color[:] for a in lamp + near]
    def hue(a, was, to, u): a.data.color = tuple(w * (1 - u) + c_ * u for w, c_ in zip(was, to))
    grit = []
    for k, (p, r_) in enumerate(ST):
        for s_ in (1, -1): grit.append(Grit("tit_wall%d%d" % (k, s_), p + r_ @ Vector((0, -s_ * 0.22, 0.05)), r_ @ Vector((0, -s_ * 0.9, 0.9)), 2.1, 0.50, 1900 if s_ > 0 else 900, FB.G0, 0.0, 0.05, "#85827c", (0.0022, 0.0085), 200 + k * 2 + s_, floor, 0.13))
        for n in range(1, int((leaves(k) + 0.05) / B) + 1): grit.append(Grit("tit_puff%d%d" % (k, n), p + r_ @ Vector((0, -0.2, 0.04)), r_ @ Vector((0, -0.6, 1.0)), 0.75 if n % 4 == 3 else 0.6, 0.6, 330, FB.G0, n * B - DN.EARLY, 0.03, "#85827c", (0.002, 0.006), 300 + k * 10 + n, floor, 0.13))
        grit.append(Grit("tit_off%d" % k, p + r_ @ Vector((0, 0, 0.05)), (0, 0, 1), 0.9, 0.55, 500, FB.G0, leaves(k), 0.05, "#85827c", (0.002, 0.007), 400 + k, floor, 0.13))
    def base(k, s):
        p, r_ = ST[k]; a, b = rattle(k, s); z, y, x = hop(k, s); a, b = a + y, b + x; z += max(0.0, -s) * 9.0 - 0.02 * math.exp(-max(s, 0) / 0.05) * (s >= 0); return Matrix.Translation(p + Vector((0, 0, z)) - FWD * (0.24 if k % 2 == (int(s / B + 0.05)) % 2 or s < 0.5 else 0.15) * (DN.leap(FB.HIT + s) if s >= -DN.EARLY else 0.0)) @ r_.to_matrix().to_4x4() @ R("Y", a) @ R("X", b), TALL
    def fr(i):
        t = i / FPS; h = 0.25 / FPS; both(i); cloud(t); jump(t, i); [g_.set(t) for g_ in grit]
        for k, ob in enumerate(L_): (m0, *_), (m1, *_), (m_, z, dk) = flight(k, t - h, ST, base), flight(k, t + h, ST, base), flight(k, t, ST, base); move(ob, i, m0, m1, m_); ob.scale = (z,) * 3; ob.color = (dk, dk, dk, 1)
        cam.animation_data_clear(); M, lens = eye(t); cam.rotation_mode = "QUATERNION"; cam.matrix_basis = M; cam.data.lens = lens; cam.data.dof.use_dof = False
        T = t0 + t; s0, s1 = DN.side(T, 0), DN.side(T, 1); lamp[0].data.energy = q["rim"] * (0.9 + 3.0 * s0); lamp[1].data.energy = q["side"] * (0.9 + 3.0 * s1); hue(lamp[0], tint[0], PT.BLUE, min(0.75 * s0, 0.75)); hue(lamp[1], tint[1], PT.WARM, min(0.75 * s1, 0.75)); hue(near[0], tint[3], PT.BLUE, min(0.6 * s0, 0.6)); hue(near[1], tint[4], PT.WARM, min(0.6 * s1, 0.6)); at_ = cam.matrix_basis; p_ = np.array(at_.to_translation()); motes.set(T, p_); f_ = -np.array(at_.to_3x3().col[2]); lamps.set(T, np.r_[p_, p_ + f_ * max(float((np.array(MID) - p_) @ f_), 0.5), lens], lambda x: np.array(x, float), 0.8)
        if t < 0.9: u = 1 - (1 - t / 0.9) ** 2.0; wave.set(mid, 0.35 + 5.0 * u, 0.22 + 0.5 * u, 3.0 * (1 - t / 0.9) ** 1.6)
        else: wave.set(mid, 1, 1, 0)
        g_ = soft((t - 3.3 * B) / (0.6 * B)); lamp[2].data.energy = q["front"] * (1 - 0.55 * g_)
        for a, (p, w) in zip(near, place_): a.matrix_basis = M @ Matrix.Translation(p) @ (Vector((-0.265, 0, -NEAR)) - Vector(p)).to_track_quat("-Z", "Y").to_matrix().to_4x4(); a.data.energy = w * g_ * (0.95 + 1.3 * (s0 if a is near[0] else s1)) + 1e-4; a.hide_render = g_ <= 0 or t < lands(0) - 0.36 * SHOT      # a lamp without anything to shine on would light everything
        for k, ob in enumerate(L_):                                    # the two lamps of the column shine only on what stands there or has come close to it: before, in flight, a letter keeps its steel
            if t >= lands(k) - 0.36 * SHOT and k not in lit: lit.add(k); [a.light_linking.receiver_collection.objects.link(ob) for a in near]
            elif t < lands(k) - 0.36 * SHOT and k in lit: lit.discard(k); [a.light_linking.receiver_collection.objects.unlink(ob) for a in near]
        fill.matrix_basis = M @ Matrix.Translation((0.75, 0.55, -0.1)) @ (Vector((0.15, -0.05, -0.9)) - Vector((0.75, 0.55, -0.1))).to_track_quat("-Z", "Y").to_matrix().to_4x4(); fill.data.energy = 5.0 * (1 + 0.8 * DN.loud(T))
    fr.marks = lambda i: {}; return fr


def _floor(a=8.0, step=0.05):
    """height of the ground of worlds.moon_day, also far behind the rover: a table of the ground that is there. floor(x, y): single numbers or rows"""
    ob = bpy.data.objects["moon"]; v = np.empty(len(ob.data.vertices) * 3, np.float32); ob.data.vertices.foreach_get("co", v); v = v.reshape(-1, 3); v = v[(np.abs(v[:, 0]) < a + 1) & (np.abs(v[:, 1]) < a + 1)]
    X, Y = np.unique(v[:, 0].round(4)), np.unique(v[:, 1].round(4)); Z = v[np.lexsort((v[:, 0], v[:, 1]))][:, 2].reshape(len(Y), len(X))
    def f(x, y):
        x, y = np.asarray(x, float), np.asarray(y, float); i = np.clip(np.searchsorted(X, x) - 1, 0, len(X) - 2); j = np.clip(np.searchsorted(Y, y) - 1, 0, len(Y) - 2); u, w = np.clip((x - X[i]) / (X[i + 1] - X[i]), 0, 1), np.clip((y - Y[j]) / (Y[j + 1] - Y[j]), 0, 1); z = (Z[j, i] * (1 - u) + Z[j, i + 1] * u) * (1 - w) + (Z[j + 1, i] * (1 - u) + Z[j + 1, i + 1] * u) * w; return float(z) if z.ndim == 0 else z
    return f


def stars(cam, n=520):
    """little lights far away in the black sky before the eye"""
    g = np.random.default_rng(12); az = math.atan2(FWD.y, FWD.x) + g.uniform(-1.15, 1.35, n); el = np.radians(g.uniform(1, 62, n)); s = 0.55 * (g.random(n) ** -0.45).clip(1, 3.2); v, f = [], []
    for a, e, z in zip(az, el, s):
        d = np.array((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e))); r = np.cross(d, (0, 0, 1)); r /= np.linalg.norm(r); u = np.cross(r, d); k = len(v); v += [d * 900 + (r * x + u * y) * z for x, y in ((1, 0), (0, 1), (-1, 0), (0, -1))]; f.append((k, k + 1, k + 2, k + 3))
    m = bpy.data.materials.new("starlight"); m.use_nodes = True; b = [x for x in m.node_tree.nodes if x.type == "BSDF_PRINCIPLED"][0]; b.inputs["Base Color"].default_value = (0, 0, 0, 1); b.inputs["Emission Color"].default_value = (0.9, 0.95, 1, 1); b.inputs["Emission Strength"].default_value = 2.2
    me = bpy.data.meshes.new("tit_stars"); me.from_pydata([tuple(p) for p in v], [], f); me.materials.append(m); ob = bpy.data.objects.new("tit_stars", me); bpy.context.scene.collection.objects.link(ob); ob.visible_diffuse = ob.visible_glossy = ob.visible_shadow = False; return ob


@shot("bu4_title", spp=10, noise=0.1)
def bu4_title(o): return title(o)


def check():
    """over_title.py keeps the places of the column as numbers: they have to be the same as here"""
    import over_title as O
    assert (O.COL_X, O.COL_Y, O.ROW, O.CAP) == (COL_X, COL_Y, ROW, CAP) and all(abs(O.lands(k) - lands(k)) < 1e-9 for k in range(9)) and all(abs(O.AFTER[c] - LET[c][2]) < 1e-9 for c in NAME) and O.WORDS == WORDS and "".join(w[0] for w in WORDS) == NAME
check()
