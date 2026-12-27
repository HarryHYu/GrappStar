"""en5_uses: what else the dart could do. Three tall strips side by side that run at the same time: down into a crater (Moon), up a hill (Mars), helping a friend (our field).
One scene with three stages: the same rover, launcher and dart are used one after the other, every strip is a render of its own (a third of the picture wide), and fr gives back the finished picture with all three.
The machine stands in its own frame (nose towards +x, the ground is z = 0, as in film_far); `car` puts this frame on a slope. Metres, seconds."""
import math, os, tempfile
from anim import *
from film import shot
from film_far import Machine, Stage, Land, Sky, Wave, stones, thin, look, quick, EARTH, MARS, MOON, MID_Y, HALF
import scenes as Q, outside2 as O2, gs_models as D, gs_mats as G, drill_pose as P
from gs_mats import N, srgb
from toon import Kit, mat

SEC = 7.0; PULL0, SPEED = 77.05, 2.5639 / (94.63 - 77.05)                # the winch of the mission data pulls the rover from second PULL0 on, this fast (m/s)
AF, AR, WR = 0.066 + O2.AXLES[2] / 1000, 0.066 + O2.AXLES[0] / 1000, O2.R_ / 1000      # front and rear axle, radius of a wheel
GOLD, ORANGE = "#f5b400", "#ff7a2a"
LINE = 6                                                          # width of the dark line between the strips (pixels of a full HD picture)


def bend(u, r): return r * np.logaddexp(0.0, np.asarray(u, float) / r)       # 0 before 0, u after it, round in between


class Slope(Land):
    """ground of a world that climbs towards +x with `deg` degrees and gets flat at x = 0 (round within r), flat again far below"""
    def __init__(s, kind, deg, r=0.22, foot=-7.0, turn=False, **kw): s.k, s.r, s.foot, s.turn = math.tan(math.radians(deg)), r, foot, turn; Land.__init__(s, kind, tracks=(), craters=(), **kw)
    def lie(s, x, y=0.0): x = np.asarray(x, float) - 0.10 * np.sin(np.asarray(y, float) * 1.1 + 0.6) * np.clip(np.abs(y) - 0.8, 0, 1); return -s.k * (bend(-x, s.r) - bend(s.foot - x, 0.8))
    def z(s, x, y, micro=True): return Land.z(s, x, -np.asarray(y, float) if s.turn else y, micro) + s.lie(x, y)


class Mud(Land):
    """the field, with two trenches in which the friend's wheels are stuck, and soil heaped up beside them"""
    def __init__(s, xs, deep, **kw): s.xs, s.deep = xs, deep; Land.__init__(s, EARTH, tracks=(), craters=(), **kw)
    def part(s, x):
        """0: level ground, 1: the full depth of the trench. It goes from c (far end) to b and runs out at a"""
        a, b, c = s.xs; m = np.clip((np.asarray(x, float) - a) / max(b - a, 1e-6), 0, 1); return m * m * (3 - 2 * m) * np.clip((c - x) / 0.10, 0, 1)
    def z(s, x, y, micro=True):
        x, y = np.asarray(x, float), np.asarray(y, float); h = Land.z(s, x, y, micro); m = s.part(x)
        for y0 in (MID_Y - HALF, MID_Y + HALF):
            d = np.abs(y - y0); h = h - s.deep * m * np.clip((0.125 - d) / 0.035, 0, 1) + s.deep * 0.45 * m * np.exp(-((d - 0.185) / 0.055) ** 2) * (0.75 + 0.25 * np.sin(x * 23 + 5 * np.sin(x * 9)))
        return h


def terrain(name, f, m, far=150.0, cx=0.0):
    X, Y = E.graded(cx, f.dx, f.near[0], far, 1.055), E.graded(0, f.dx, f.near[1], far, 1.055); gx, gy = np.meshgrid(X, Y); n, k = len(X), len(Y); i = np.arange(k - 1)[:, None] * n + np.arange(n - 1)[None]; q = np.stack([i, i + 1, i + n + 1, i + n], -1).reshape(-1, 4); me = E.mesh(name, np.c_[gx.ravel(), gy.ravel(), f.z(gx, gy).ravel()], q, m, smooth=0); me.shade_smooth(); return E.obj(name, me, "ENV")


def soil(name, kind):
    n = N(name); p = n.geo().outputs["Position"]; col, c, d = look(n, p, kind); return n.finish(n.bsdf(base=col, rough=0.97, spec=0.08, normal=n.bump(n.add(c, n.mul(d, 1.4)), 0.0016, 0.9)))


def stand(f, x):
    """the rover on the slope f with its front axle over x: 4x4 of the machine's frame, tilt in degrees"""
    z = float(f.lie(x)); a, b = x - (AF - AR) * 1.2, x
    for _ in range(40):
        m = (a + b) / 2; a, b = (m, b) if math.hypot(x - m, z - float(f.lie(m))) > AF - AR else (a, m)
    g = math.atan2(z - float(f.lie(a)), x - a); mid = float(f.lie((x + a) / 2)) - (z + float(f.lie(a))) / 2                  # over the edge the middle wheels carry it
    return T(x, 0, z + max(mid, 0) * 0.8) @ R("Y", -math.degrees(g)) @ T(-AF, 0, 0), math.degrees(g)


def anchored(x, z, deg, depth=62.0):
    """our dart with its drills in the ground, nose uphill (+x), its tail towards the rover: 4x4 (metres) of its frame; the pull comes from the tail"""
    tilt = P.solve(P.FULL, depth); return T(x, 0, z) @ R("Y", -deg) @ R("Z", 180) @ T(0, 0, (P.stand(tilt, P.FULL)[0]) / 1000) @ R("Y", -tilt)


class Blind:
    """a plate far away in the sun's direction, not seen by the camera: everything below the line through p along y lies in black shadow, with an edge like the rim of a crater"""
    def __init__(s, p, sun, away=14.0):
        d = Vector(sun).normalized(); u = (Vector((0, 1, 0)) - d * d.y).normalized(); v = d.cross(u).normalized(); v = v if v.dot(Vector((-0.8, 0, -0.6))) > 0 else -v; g = np.linspace(-14, 14, 160); r = np.random.default_rng(4); c = Vector(p) + d * away
        e = 0.05 * np.sin(g * 2.1) + 0.035 * np.sin(g * 5.3 + 1) + 0.02 * np.sin(g * 11.0 + 2) + r.normal(0, 0.006, len(g)); V = [c + u * float(a) + v * float(b) for a, b in zip(g, e)] + [c + u * 14 + v * 30, c - u * 14 + v * 30]
        k = Kit("blind"); k.add([tuple(q) for q in V], [tuple(range(len(V)))], mat("blind", "#101010", 1.0, vary=0, bevel=0))
        for q in k.root.children_recursive: q.visible_camera = q.visible_diffuse = q.visible_glossy = False


def sun_to(q, az, el, power, col):
    a, e = math.radians(az), math.radians(el); d = Vector((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e))); q.rotation_mode = "QUATERNION"; q.rotation_quaternion = (-d).to_track_quat("-Z", "Y"); q.data.energy = power; q.data.color = col; return d


class Friend:
    """the other rover: the same kind, light paint, no launcher; a hoop on its nose, our dart hangs in it with its drills spread like a grapnel"""
    def __init__(s):
        s.rv = O2.Rover(); s.car = bpy.data.objects.new("friend", None); bpy.context.scene.collection.objects.link(s.car); s.rv.root.parent = s.car; s.rv.set(np.array([66.0, -144.5, 4.0]), 0.0); body = G.plain("friend_paint", (0.78, 0.75, 0.68, 1), 0.45, 0.0, coat=0.2, bev=0.0012)
        for q in s.rv.body.children_recursive + [s.rv.body]:
            if q.type == "MESH":
                for i, m in enumerate(q.data.materials):
                    if m and m.name.startswith("rover_paint"): q.data.materials[i] = body
        k = Kit("hoop"); a = np.linspace(0, math.pi, 13); k.tube([(0.300, MID_Y + 0.17, 0.27)] + [(0.375, MID_Y + 0.17 * math.cos(q), 0.27 + 0.16 * math.sin(q)) for q in a] + [(0.300, MID_Y - 0.17, 0.27)], 0.013, mat("hoop", "#c8372a", 0.4, vary=0, bevel=0), 10); k.root.parent = s.car
    def roll(s, way): s.rv.set(np.array([66.0, -144.5, 4.0]), way * 1000)


# ------------------------------------------------------------------ what happens when (seconds)
DOWN = path([(-0.5, -0.49), (0.0, -0.58), (5.2, -1.52), (6.2, -1.64), (9, -1.64)])                        # front axle on the slope: lets itself down, stops in the shade
CLIMB = path([(-0.5, -1.25), (0.0, -1.16), (4.6, -0.34), (5.6, -0.12), (6.3, -0.04), (9, -0.04)])               # up the hill, over the edge at about 5
OUT = path([(-1.0, 0.0), (0.0, 0.0), (0.7, 0.02), (1.5, 0.07), (2.6, 0.24), (3.8, 0.60), (5.0, 1.02), (5.9, 1.25), (6.4, 1.29), (9, 1.29)])      # how far the friend has come
SUN1 = (118.0, 33.0, 5.4, (1.0, 0.97, 0.92))
GAP, DEEP = 2.80, 0.150                                                # from the machine's zero to the friend's; how deep it is stuck


@shot("en5_uses", ev=0.4, noise=0.05, spp=14)
def en5_uses(o):
    quick(); sc = bpy.context.scene; cam = E.camera((0, -4, 1), (0, 0, 0), 40); cam.data.sensor_fit = "HORIZONTAL"; cam.data.clip_start = 0.02; W0, H0 = sc.render.resolution_x, sc.render.resolution_y; tmp = tempfile.mkdtemp(prefix="uses_")
    skyA = Sky(EARTH, MARS); wA = sc.world; sunA = skyA.sun; skyB = Sky(MARS, MOON); wB = sc.world; sunB = skyB.sun; skyB.at = Vector((0.22, -0.95, 0.30)).normalized() * skyB.at.length
    # ---- the machine: everything hangs on `car`
    mc = Machine(); car = bpy.data.objects.new("car", None); sc.collection.objects.link(car); mc.L.root.parent = car; mc.rv.root.parent = car; d = mc.d; holder = bpy.data.objects.new("holder", None); sc.collection.objects.link(holder); d.root.parent = holder
    d.pose(podL=P.FULL, podR=P.FULL, augL=40, augR=-40); d.root.matrix_basis = Matrix.Identity(4); tail = Vector((0.160, 0, 0.012))
    def machine(M, way, wind):
        """M: where the frame is; way: metres the wheels have rolled; wind: metres of rope the winch has taken in"""
        car.matrix_basis = M; m = PULL0 + wind / SPEED; J = mc.w.m.joints(m); shift = J.pop("rover") / 1000; mc.L.set(J, off=mc.w.p((0, 0, 0))); mc.rv.set(np.array([66.0, -144.5, 4.0]), way * 1000); r = mc.rope(m)[:33].copy(); r[:, 0] -= shift; return [M @ Vector(q) for q in r]
    # ---- 1 the crater
    with Stage() as s1:
        moon = Slope(MOON, 37.0, 0.16, foot=-6.0, turn=True, near=(2.2, 1.5), step=0.0065); terrain("crater", moon, Q.dust(False), cx=-1.3); stones("stones1", moon, Q.dust(False, True), 1500, (-3.4, 2.2, -2.6, 2.4), 0.004, 0.10, 41, free=[(q, MID_Y + w, 0.17) for q in np.arange(-3.4, 0.2, 0.12) for w in (-0.5, 0, 0.5)] + [(0.62, 0, 0.2)])
        sB = sun_to(sunB, *SUN1); xs = -1.86; Blind((xs, 0, float(moon.lie(xs))), sB)
        lamp = bpy.data.lights.new("lamp", "SPOT"); lamp.energy = 34.0; lamp.spot_size = math.radians(84); lamp.spot_blend = 1.0; lamp.color = (1.0, 0.95, 0.84); lamp.shadow_soft_size = 0.02; lo = bpy.data.objects.new("lamp", lamp); sc.collection.objects.link(lo); lo.parent = car; lo.location = (-1.02, MID_Y, 0.33); lo.rotation_mode = "QUATERNION"; lo.rotation_quaternion = Vector((-1.0, 0.50, -0.72)).to_track_quat("-Z", "Y")
        k = Kit("lampglass"); [k.ball((0.012, 0.036, 0.026), mat("lampglass", "#fff3d2", 0.3, emit=6.0, vary=0, bevel=0), T(-1.006, MID_Y + q, 0.285), 2, 0) for q in (-0.18, 0.18)]; k.root.parent = car
        fill = bpy.data.lights.new("fill", "SUN"); fill.angle = 0.6; fill.color = (0.80, 0.88, 1.0); fo = bpy.data.objects.new("fill", fill); sc.collection.objects.link(fo); sun_to(fo, 95.0, 40.0, 0.95, (0.80, 0.88, 1.0)); only_ = bpy.data.collections.new("machine"); [only_.objects.link(q) for q in car.children_recursive if q.type == "MESH"]; fo.light_linking.receiver_collection = only_         # a little light on the machine only, so that it can be seen in the black shade
    # ---- 2 the hill
    with Stage() as s2:
        red = Slope(MARS, 33.0, 0.20, foot=-6.0, near=(2.2, 1.5), step=0.0065); terrain("hill", red, soil("hill", MARS), cx=-1.3); stones("stones2", red, Q.dust(True, True), 1100, (-3.4, 3.0, -2.4, 3.0), 0.004, 0.09, 43, free=[(q, MID_Y + w, 0.17) for q in np.arange(-3.4, 1.6, 0.12) for w in (-0.5, 0, 0.5)])
    # ---- 3 the friend, stuck in our field
    with Stage() as s3:
        fx = GAP; mud = Mud((fx - AF - 0.46, fx - AF - 0.06, fx - AR + WR + 0.10), DEEP, near=(2.0, 1.2), step=0.007); terrain("paddock", mud, soil("paddock", EARTH), cx=2.0); stones("stones3", mud, Q.dust(True, True), 500, (-2, 5, -2.5, 2.5), 0.004, 0.022, 45, free=False)
        far_ = lambda x, y: np.clip((np.maximum(np.abs(x - 1.3) - 2.3, np.abs(y - MID_Y) - 0.95)) / 0.5 + 0.2 * np.sin(x * 5) * np.sin(y * 4), 0, 1) * 0.9; mud.grass(9000, (-3.5, 6, -3.6, 3.6), far_, 0.055, 26, 22, "grass3", 0.7, 1.4, 0.03, 0.0024); mud.grass(5000, (-14, 6, -7, 7), lambda x, y: (np.maximum(np.abs(x - 1.2) - 4.6, np.abs(y) - 3.5) > 0) * 0.9, 0.08, 16, 23, "grass3b", 0.9, 1.6, 0.07, 0.006); O2.woods(h=11.0, haze=430.0, arc=(180, 60)); fr2 = Friend()
    # ---- sand and mud that fly
    fl1, fl2, fl3 = (lambda x, y: moon.lie(x, y) + 0.0), (lambda x, y: red.lie(x, y) + 0.0), (lambda x, y: 0.006 - DEEP * mud.part(x) * np.clip((0.125 - np.abs(np.abs(np.asarray(y, float) - MID_Y) - HALF)) / 0.035, 0, 1))
    def runs(name, f, xy, n, g, col, size, v, t0, long, seed, dr=(-1, 0, 0.55), spread=0.4, fl=None): x, y = xy; return Grit(name, (x, y, float(f.lie(x)) + 0.02), dr, v, spread, n, g, t0, long, col, size, seed, fl, 0.05, 0.3)
    sand = [runs("sand%d_%d" % (j, c), red, (float(CLIMB(t0 + 0.25)[0]) - (AF - AR) * 0.84 * w - 0.10, MID_Y + sd * HALF), 170, 3.71, "#b5653a", (0.003, 0.012), 1.15, t0, 0.5, 100 + j * 7 + c, fl=fl2) for j, t0 in enumerate(np.arange(-1.0, 5.4, 0.5)) for c, (sd, w) in enumerate(((-1, 0), (-1, 1), (1, 1)))]
    dust1 = [runs("dust%d" % j, moon, (float(DOWN(t0 + 0.3)[0]) - (AF - AR) * 0.8 - 0.12, MID_Y + sd * HALF), 45, 1.62, "#8b8781", (0.003, 0.009), 0.35, t0, 0.6, 300 + j, fl=fl1) for j, (t0, sd) in enumerate((t0, sd) for t0 in np.arange(-0.9, 5.6, 0.6) for sd in (1, -1))]
    mudfly = [Grit("mud%d" % j, (GAP - float(OUT(t0)[0]) - AF + 0.80 * w + 0.12, MID_Y + sd * HALF, 0.02 - DEEP * 0.6 * float(mud.part(GAP - float(OUT(t0)[0]) - AF + 0.80 * w))), (0.8, 0, 1.0), 2.3, 0.35, 90, 9.81, t0, 0.45, "#5b3d27", (0.004, 0.014), 400 + j, fl3, 0.05, 0.4) for j, (t0, sd, w) in enumerate((t0, sd, w) for t0 in np.arange(-0.6, 4.2, 0.4) for sd in (-1, 1) for w in (0.0, 1.0))]
    def grit(L, t):
        for q in L:
            if t >= q.t.min(): q.set(t)                                     # what has landed stays
    def clean(L):
        for q in L: drop(q.name)
    def strip(k, w, h):
        sc.render.resolution_x, sc.render.resolution_y = w, h; p = os.path.join(tmp, "s%d" % k); sc.render.filepath = p; sc.render.use_file_extension = True; bpy.context.view_layer.update(); bpy.ops.render.render(write_still=True); from PIL import Image; return Image.open(p + ".png").convert("RGB")
    def eye(tgt, az, el, dist, wide):
        """camera that sees `tgt` from the direction az (degrees from +x), el above the horizon; wide: metres across the strip there"""
        a, b = math.radians(az), math.radians(el); q = Vector(tgt); return (*(q + Vector((math.cos(a) * math.cos(b), math.sin(a) * math.cos(b), math.sin(b))) * dist), *q, 36.0 * dist / wide)
    view1 = path([(0, *eye((-1.10, -0.05, -0.62), 113, 8, 5.2, 2.55)), (SEC, *eye((-1.62, -0.05, -1.00), 110, 7, 5.2, 2.55))]); view2 = path([(0, *eye((-0.98, -0.05, -0.50), 246, 8, 5.2, 2.50)), (SEC, *eye((-0.46, -0.05, -0.14), 250, 9, 5.2, 2.50))]); view3 = path([(0, *eye((1.90, 0.17, 0.50), -28, 17, 6.2, 2.75)), (SEC, *eye((1.36, 0.02, 0.50), -31, 16, 6.2, 2.75))])
    one = o.get("only")
    def fr(i):
        from PIL import Image
        t = i / FPS; k = W0 / 1920; e = [0, round(640 * k), round(1280 * k), W0]; pic = Image.new("RGB", (W0, H0), (12, 12, 14)); f0, r0 = sc.frame_current, sc.render.filepath; vs = sc.view_settings; cam.data.dof.use_dof = False
        for q in (s1, s2, s3): q.show(False)
        sunA.hide_render = sunB.hide_render = True
        if skyB.earth: skyB.earth.hide_render = True
        for j in ((0, 1, 2) if one is None else (int(one),)):
            w = e[j + 1] - e[j]; a = (view1, view2, view3)[j](t); put(cam, a[:3], a[3:6], a[6])
            if j == 0:
                sc.world = wB; skyB.set(1.0); sunB.hide_render = False; sun_to(sunB, *SUN1); vs.exposure = 0.45; s1.show(True); x = float(DOWN(t)[0]); M, _ = stand(moon, x); dx = 0.10; H = anchored(dx, float(moon.lie(dx - 0.08)), 15.0); holder.matrix_basis = H; way = x / math.cos(math.radians(37)); r = machine(M, way, 1.6 + way); grit(dust1, t); thin("rope", r + [H @ tail], cam, 9.0, GOLD); pic.paste(strip(0, w, H0), (e[0], 0)); clean(dust1); s1.show(False); sunB.hide_render = True
                if skyB.earth: skyB.earth.hide_render = True
            elif j == 1:
                sc.world = wA; skyA.set(1.0); sunA.hide_render = False; sun_to(sunA, 285.0, 36.0, 4.2, (1.0, 0.86, 0.70)); vs.exposure = 0.45; s2.show(True); x = float(CLIMB(t)[0]); M, _ = stand(red, x); dx = 0.56; H = anchored(dx, float(red.lie(dx)), 1.0); holder.matrix_basis = H; way = x / math.cos(math.radians(33)); r = machine(M, way * 1.7, 1.6 + way); grit(sand, t); thin("rope", r + [H @ tail], cam, 9.0, ORANGE); pic.paste(strip(1, w, H0), (e[1], 0)); clean(sand); s2.show(False)
            else:
                sc.world = wA; skyA.set(0.0); sunA.hide_render = False; sun_to(sunA, 322.0, 27.0, 4.4, (1.0, 0.85, 0.68)); vs.exposure = 0.35; s3.show(True); g = float(OUT(t)[0]); xf, xr = GAP - g - AF, GAP - g - AR; zf, zr = (-DEEP * float(mud.part(q)) for q in (xf, xr)); u = 1 + (zf + zr) / 2 / DEEP; wob = (1 - u) * min(1, t * 2 + 0.5); F_ = T(xf, 0, zf + 0.007 * abs(math.sin(t * 13)) * wob) @ R("Z", 180) @ T(0, -2 * MID_Y, 0) @ R("Y", -math.degrees(math.atan2(zf - zr, AF - AR))) @ R("X", 0.8 * math.sin(t * 17) * wob) @ T(-AF, 0, 0); fr2.car.matrix_basis = F_; spin = g + 1.5 * (min(t, 3.6) + 0.3 * lin((t - 3.6) / 0.6) * 0.6); fr2.roll(spin)
                r = machine(T(-0.012 * math.sin(t * 5), 0, 0), 0.0, 1.2 + g); hook = F_ @ Vector((0.40, MID_Y, 0.415)); H = F_ @ T(0.375 + 0.045, MID_Y, 0.395) @ R("Y", 8) @ T(-0.055, 0, -0.030); holder.matrix_basis = H; grit(mudfly, t); thin("rope", r + [H @ tail], cam, 9.0, ORANGE); pic.paste(strip(2, w, H0), (e[2], 0)); clean(mudfly); s3.show(False)
        for x in e[1:3]: pic.paste((12, 12, 14), (x - round(LINE * k / 2), 0, x + max(1, round(LINE * k / 2)), H0))
        sc.render.resolution_x, sc.render.resolution_y = W0, H0; sc.render.filepath = r0; return pic
    return fr
