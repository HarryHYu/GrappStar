"""mo1b_noair (fourth version, SHOTLIST4.md): the camera comes straight out of his eye and stands still. The helmet floats beside his head from the beginning: he looks, reaches, pulls it over his head, breathes out, picks up the anchor.
First picture = first picture of mo1_noair (pictures 0 to 4 are the same: the soft change from ca1_cart), last picture = last picture of mo1_noair (mo2_throw joins on).
Built from film_moon.py: a private copy of it (F) keeps its clock; this shot runs through three pieces of that clock, one after the other (A: he holds his breath, B: helmet, C: he picks up the anchor)."""
import math, importlib.util
from anim import *
import film
from film import shot
import timeline as TL, scenes as Q, worlds as WO
from scenes import G3

_keep = dict(film.SHOTS); _s = importlib.util.spec_from_file_location("film_moon_copy6", os.path.join(HERE, "film_moon.py")); F = importlib.util.module_from_spec(_s); _s.loader.exec_module(F); film.SHOTS.clear(); film.SHOTS.update(_keep)
LAST = TL.pictures("mo1b_noair") - 1; END = LAST / FPS; OLD = (TL.pictures("mo1_noair") - 1) / FPS      # last picture here, last picture there
CLICK = 2.18                                                         # the helmet is on
B = path([(0.0, 4.10), (CLICK, F.PLOP), (CLICK + 0.9, F.PLOP + 1.05), (END, F.PLOP + 3.0)])
C = path([(0.0, 8.40), (2.72, 8.50), (2.88, 8.62), (3.42, 9.18), (3.94, 9.80), (END - 0.15, OLD - 0.15), (END, OLD), (END + 0.3, OLD + 0.3), (END + 0.6, OLD + 0.6)])
def tb(t): return F.PLOP + (t - CLICK) if t < CLICK else float(B(t)[0])
def tc(t): return float(C(t)[0])

# ------------------------------------------------------------------ the helmet floats beside him and waits
BESIDE = Vector((-0.368, -0.020, 0.480)); REACH, PULL = (4.90, 5.16), (5.16, F.GRAB)      # (his clock) his left hand goes to it; he pulls it in front of him
_g = Vector(F._g)
class Free:
    def __call__(s, T_):
        u = up(T_, *PULL); b = 0.006 * math.sin(T_ * 2.3) * (1 - u); return tuple(BESIDE.lerp(_g, u) + Vector((0, -0.03, 0.02)) * math.sin(math.pi * u) + Vector((0.5 * b, 0, b)))
F.HP = Free(); F.HR = lambda T_: (mix(-28 + 5 * math.sin(T_ * 1.1), -66 + F.TURN, up(T_, *PULL)), mix(7 + 4 * math.sin(T_ * 1.4), 0, up(T_, *PULL)), mix(-9, 0, up(T_, *PULL)))
F.LOOK[:] = [(-1.0, F.camera), (4.72, lambda T_: Vector(F.HP(min(T_, F.GRAB))))] + [q for q in F.LOOK if q[0] >= 5.8]
F.ARMS.k[:] = [q for q in F.ARMS.k if not 4.95 < q[0] < 5.50]; F.BODY.k[:] = [q for q in F.BODY.k if not 2.0 < q[0] < 5.5]
F.BODY.k.insert([q[0] > 5.0 for q in F.BODY.k].index(True), (4.75, dict(F.BODY(1.9)), soft)); F.BODY.k.insert([q[0] > 5.1 for q in F.BODY.k].index(True), (5.12, {**F.BODY(1.9), "lean": (5, 5, 14), "hip": (0.02, 0.05, 0.475)}, soft))
F.FACE.k[:] = [q for q in F.FACE.k if not 2.0 < q[0] < 4.95]; F.BLINKS = (4.62, 8.92, 10.45)
_pose = F.pose


def reach(T_, arms=True, quick=False):
    p = _pose(T_, arms, quick)
    if arms and REACH[0] < T_ < F.GRAB:                                  # first the left hand on the near side of the helmet; while he pulls, both hands come to its sides
        r = F.root(T_).inverted(); M = r @ F.helmet_at(T_, Matrix()); c = M.to_translation(); sh = Vector((0.0, 0.25, 0.92)); near = c + (sh - c).normalized() * 0.41; u = up(T_, *PULL)
        side = lambda sg: M @ Vector((F.HOLD[0], sg * F.HOLD[1], F.HOLD[2])); p["L"] = tuple(Vector(p["L"]).lerp(near.lerp(side(1), u), up(T_, *REACH))); p["R"] = tuple(Vector(p["R"]).lerp(side(-1), up(T_, 5.22, F.GRAB)))
    return p
F.pose = reach
for f_ in (F.hand, F.loose_at): f_.__globals__["pose"] = reach


def pose(t):
    a = F.pose(min(t, 1.4)); b, c = F.pose(tb(t)), F.pose(tc(t)); u, v = up(t, 0.66, 0.86), up(t, 2.74, 3.02); p = {k: mix(mix(a[k], b[k], u), c[k], v) for k in a}; p["helmet"] = t >= CLICK; p["blue"] = 1.0 if t < CLICK + 0.17 else 0.0; return p
def root(t): return F.root(tc(t)) if t > 2.9 else F.root(5.0)
def head(t, p): return root(t) @ T(*p["hip"]) @ R("Z", p["lean"][2]) @ R("Y", p["lean"][1]) @ R("X", p["lean"][0]) @ T(0, 0, 0.54) @ R("Z", p["head"][2]) @ R("Y", p["head"][1]) @ R("X", p["head"][0])
def loose(t): return F.helmet_at(tb(t), head(t, pose(t)))

# ------------------------------------------------------------------ camera: out of the eye in two thirds of a second, then still; at the end the old way to mo2
_cam = path([(k[0], *k[1], *k[2], k[3]) for k in F.CAM]); STILL = np.array([-0.265, -1.31, 0.47, -0.575, 0, 0.415, 40.0]); OUT = 21      # picture in which it has arrived
def look(t): return STILL * (1 - up(t, 3.0, 3.5)) + _cam(tc(t)) * up(t, 3.0, 3.5)


@shot("mo1b_noair", spp=16, noise=0.05, quick=[(5, 21, 10), (30, 53, 12), (72, 107, 5)])
def mo1b_noair(o):
    m, fl = WO.moon_day(); K.glass(tint=(1.0, 0.92, 0.70), film=0.03, refl=0.06); [setattr(q.inputs[0], 'default_value', 0.16) for q in K.shine().node_tree.nodes if q.type == 'MIX_SHADER']; an = F.the_anchor(); F.Ground().set(None); him = Actor("astronaut", "him"); him.set(pose(0), root(0)); ank = K.anchor(root=Matrix()); fog = F.fog_mat(); rope = F.Rope2(F.coil(), 7.6, OLD + 0.5, an, fl); a = STILL; c = E.camera(tuple(a[:3]), tuple(a[3:6]), a[6], 9.0, (-0.58, -0.02, 0.45)); c.data.clip_start = 0.0005
    def fr(i):
        t = i / FPS; h = 0.25 / FPS; q = tc(t); him.set(pose(t), root(t)); F.tint(1.6 + 3.8 * up(t, 0.55, 1.5, lin))
        if t >= CLICK: F.tuck(him.k)
        if F.TOP < tb(t) < F.PLOP: F.tuck(him.k, loose(t).inverted() @ root(t))
        if F.HOP[0] < q < F.HOP[1]: r = him.k.root; move(r, i, root(t - h), root(t + h), root(t)); r.scale = (G3,) * 3
        drop("loose"); drop("breath")
        if i < 6.5: pass                                                 # still inside the pupil: it would be mirrored there, and these pictures are to be the old ones
        elif t < CLICK: k = K.Kit("loose"); K.helmet(k, Matrix()); F.open_neck(k, tb(t)); k.root.scale = (G3,) * 3; move(k.root, i, loose(t - h), loose(min(t + h, CLICK - 1e-4)), loose(t)); k.root.scale = (G3,) * 3
        elif 0 < tb(t) - F.PLOP < 1.75:
            k = K.Kit("breath", root(t) @ him.k.H @ T(0, 0, 0.265)); o_ = k.cap(0.361, 76, fog, (0, 0, 0), (1, 0, -0.12), 64, 40); v = np.array([(o_.matrix_basis @ x.co)[:] for x in o_.data.vertices]); v /= np.linalg.norm(v, axis=1)[:, None]; o_.data.attributes.new("mist", "FLOAT", "POINT").data.foreach_set("value", F.mist(tb(t), np.degrees(np.arccos(np.clip(v @ F.MOUTH_, -1, 1)))).astype(np.float32))
        ank.root.scale = (F.A,) * 3; move(ank.root, i, an.at(tc(t - h)), an.at(tc(t + h)), an.at(q)); ank.root.scale = (F.A,) * 3
        P = lambda x: F.beside(F.dodge(rope.at(max(x, 8.6)), x), x); F.cord2("rope", P(q), i, P(tc(t - h)), P(tc(t + h)))
        w = look(t); u = lin((i - 4) / (OUT - 4)); c.animation_data_clear()
        if u < 1: eye_flight(c, him, u, w[:3], w[3:6], w[6]); c.data.dof.use_dof = u > 0.6
        else: c.rotation_mode = "QUATERNION"; c.location = w[:3]; c.rotation_quaternion = (Vector(w[3:6]) - Vector(w[:3])).to_track_quat("-Z", "Y"); c.data.lens = w[6]; c.data.dof.use_dof = True
        if u > 0.6: c.data.dof.focus_distance = max((c.location - Vector((-0.58, -0.02, 0.45))).length, 0.02); c.data.dof.aperture_fstop = 9.0 * (1 / max((u - 0.6) / 0.4, 0.02))
    return fr
