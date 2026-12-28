"""Act 1, the real rover Spirit, seen through its own eye, and en2_back. Most of it is real photos (get_photos.sh, PHOTOS.md) moved with numpy and PIL; what is recreated is rendered with Blender.
fr(i) gives a finished picture here (film.py saves it), because lid, dark edge and grain lie over photos and rendered bits alike."""
import glob, tempfile
from anim import *
from film import shot
from PIL import Image, ImageFilter
import scenes as Q, over_spirit as O, timeline as TL
Image.MAX_IMAGE_PIXELS = None
PHOTOS = os.environ.get("GS_PHOTOS") or os.path.join(os.environ.get("GS_WORK") or os.path.join(os.path.expanduser("~"), "gs_render"), "nasa")


# ------------------------------------------------------------------ photos
def noise(h, w, beta, seed):
    """soft clouds, 0 to 1, always the same for the same seed; made 960 wide and scaled, so that small and large pictures look alike"""
    g = np.random.default_rng(seed); a = np.fft.rfft2(g.normal(size=(540, 960))); fy, fx = np.fft.fftfreq(540)[:, None], np.fft.rfftfreq(960)[None]; f = np.hypot(fx, fy); f[0, 0] = 1; q = np.fft.irfft2(a / f ** beta, (540, 960)); q = (q - q.min()) / np.ptp(q); return np.asarray(Image.fromarray(q.astype(np.float32)).resize((w, h), Image.BICUBIC))


class Photo:
    """a photo that the eye looks at. at(cx, cy, width, roll) in pixels of the photo -> h x w x 3, 0 to 1. feather = width of its soft edge, crop = (x0, y0, x1, y1), hide = list of (x, y, rx, ry, how): spots made unreadable"""
    def __init__(s, name, o, crop=None, feather=0, hide=(), work=None):
        p = os.path.join(PHOTOS, name + ".jpg")
        if not os.path.exists(p): raise SystemExit(f"{p} is missing: run get_photos.sh")
        im = Image.open(p); im = im.crop(crop) if crop else im; im = im.convert("RGB")
        if work: im = work(im)
        for x, y, rx, ry, how in hide:
            b = (int(x - 1.5 * rx), int(y - 1.5 * ry), int(x + 1.5 * rx), int(y + 1.5 * ry)); q = im.crop(b); k = q.filter(ImageFilter.GaussianBlur(how)); u, v = np.meshgrid(np.linspace(-1.5, 1.5, q.size[0]), np.linspace(-1.5, 1.5, q.size[1])); m = Image.fromarray((np.clip((1.45 - np.maximum(np.abs(u), np.abs(v))) / 0.4, 0, 1) * 255).astype(np.uint8)); q.paste(k, (0, 0), m); im.paste(q, b[:2])
        s.o, s.size = o, im.size; s.lv = [im]
        while min(s.lv[-1].size) > 500: s.lv.append(s.lv[-1].reduce(2))
        s.a = None
        if feather: X, Y = np.meshgrid(np.arange(256) + 0.5, np.arange(256) + 0.5); e = np.minimum(np.minimum(X, 256 - X) * im.size[0] / 256, np.minimum(Y, 256 - Y) * im.size[1] / 256) / feather; e = np.clip(e, 0, 1); s.a = Image.fromarray((e * e * (3 - 2 * e) * 255).astype(np.uint8))
    def at(s, cx, cy, width, roll=0.0):
        w, h = s.o["w"], s.o["h"]; k = width / w; l = min(max(int(math.floor(math.log2(max(k, 1e-6)) + 0.35)), 0), len(s.lv) - 1); f = 2.0 ** l; c, q = math.cos(math.radians(roll)) * k, math.sin(math.radians(roll)) * k; M = (c, -q, cx - c * w / 2 + q * h / 2, q, c, cy - q * w / 2 - c * h / 2)
        fit = lambda im, fx, fy, r: im.transform((w, h), Image.AFFINE, (M[0] / fx, M[1] / fx, M[2] / fx, M[3] / fy, M[4] / fy, M[5] / fy), r)
        a = np.asarray(fit(s.lv[l], f, f, Image.BICUBIC), np.float32) / 255
        if s.a is not None: a = a * (np.asarray(fit(s.a, s.size[0] / 256, s.size[1] / 256, Image.BILINEAR), np.float32) / 255)[..., None]
        return a


# ------------------------------------------------------------------ the eye
class Eye:
    """a robot's eye: dark round edge, a lid from above and below, dust on the glass, grain"""
    def __init__(s, o):
        s.w, s.h = w, h = o["w"], o["h"]; y, x = np.mgrid[0:h, 0:w].astype(np.float32); s.u, s.v = (x + 0.5 - w / 2) / (w / 2), (y + 0.5 - h / 2) / (h / 2); r = np.sqrt((s.u * 0.93) ** 2 + (s.v * 0.80) ** 2); q = np.clip((1.06 - r) / 0.62, 0, 1); s.edge = q * q * (3 - 2 * q)
        g = np.random.default_rng(77); n = 70; s.specks = np.zeros((h, w, 3), np.float32)                      # crumbs that stay on the glass: out of focus, so soft; three layers that come one after the other
        for k in range(n): a, b, z = g.uniform(-0.95, 0.95), g.uniform(-0.9, 0.95), g.uniform(0.006, 0.030) * (1 if k % 5 else 1.8); d = np.sqrt((s.u - a) ** 2 + ((s.v - b) * h / w) ** 2); s.specks[..., k % 3] = np.maximum(s.specks[..., k % 3], g.uniform(0.25, 0.7) * np.clip((z - d) / (z * 0.95), 0, 1))
        s.film = 0.55 * noise(h, w, 1.1, 5) + 0.45 * noise(h, w, 1.9, 6); s.film = np.clip((s.film - 0.30) / 0.45, 0, 1)
    def see(s, a, i, lid=1.0, blur=0.0, dark=0.0, grain=0.013, specks=0.0, film=0.0, tint=(0.52, 0.42, 0.33), flash=0.0):
        """a = picture 0 to 1; lid 1 = open, 0 = shut; blur in parts of the width; specks 0 to 3; film = dust 0 to 1; flash = white like a slide projector"""
        a = np.asarray(a, np.float32)
        if blur > 0.0004: a = np.asarray(Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(blur * s.w)), np.float32) / 255
        t = np.array(tint, np.float32); lum = float(a.mean()) * 1.7
        if film > 0: m = (film * (0.35 + 0.65 * s.film))[..., None]; a = a * (1 - m) + t * lum * m
        if specks > 0: m = sum(s.specks[..., k] * min(max(specks - k, 0), 1) for k in range(3))[..., None]; a = a * (1 - 0.62 * m) + t * lum * 0.50 * 0.62 * m
        a = a * (1 - dark); m = s.edge
        if flash > 0: a = a + (1.0 - a) * flash * np.array((1, 0.97, 0.90), np.float32)
        if lid < 0.999:                                       # the upper lid does most of the way; its edge is a bow, and soft, because it is very near
            p = 1 - lid; c = 1 - s.u ** 2; top = -1.75 + 1.98 * p + 0.52 * (1 - c) * p * (1.25 - p) + 0.10 * c * p ** 6; bot = 1.75 - 1.40 * p - 0.34 * (1 - c) * p * (1.25 - p) + 0.10 * c * p ** 6; sf = 0.055 + 0.10 * (1 - p); k = np.clip((s.v - top) / sf * 0.5 + 0.5 * (1 - p), 0, 1) * np.clip((bot - s.v) / sf * 0.5 + 0.5 * (1 - p), 0, 1); k = k * k * (3 - 2 * k); m = m * k * (0.70 + 0.30 * lid) * min(1.0, lid / 0.05)
        a = a * m[..., None]; g = np.random.default_rng(1000 + i).normal(0, grain, (s.h, s.w)).astype(np.float32)
        if s.w > 1200: g = (np.roll(g, 1, 0) + 2 * g + np.roll(g, -1, 0)) / 4; g = (np.roll(g, 1, 1) + 2 * g + np.roll(g, -1, 1)) * 0.65                    # grain that a film for the web does not eat up
        return Image.fromarray((np.clip(a + (g * (0.18 + 0.82 * m) * (0.45 + 0.55 * np.sqrt(np.clip(a.mean(-1), 0, 1))))[..., None], 0, 1) * 255 + 0.5).astype(np.uint8))


def grey(a, tint=(1.0, 1.0, 1.0)): return (a @ np.array((0.30, 0.59, 0.11), np.float32))[..., None] * np.array(tint, np.float32)
def look(t, keys, back=0.05):
    """an eye does not glide: it jumps, goes a hair too far and settles. keys (second, x, y)"""
    x, y = keys[0][1:]
    for a, p, q in keys[1:]: u = lin((t - a) / 0.42); f = pop(u) if u > 0 else 0.0; x, y = x + (p - x) * f, y + (q - y) * f
    return x, y
def drive(t, k=1.0, f=2.1):
    """small shake while it drives: slow roll and little hops -> x, y, roll"""
    h = abs(math.sin(math.pi * f * t + 0.4)) ** 0.7 * (0.65 + 0.35 * math.sin(t * 3.1)); return k * 0.004 * math.sin(t * 5.3 + 1), -k * 0.011 * h, k * (0.55 * math.sin(t * 4.1) + 0.22 * math.sin(t * 9.7))
def jolt(t, t0, k=1.0): a = t - t0; return 0.0 if a < 0 else k * math.exp(-7 * a) * math.sin(38 * a)


def frame(alpha=False, at=0):
    """renders the scene as it stands now -> h x w x 3 or 4"""
    sc = bpy.context.scene; sc.render.film_transparent = alpha; sc.render.image_settings.color_mode = "RGBA" if alpha else "RGB"; sc.frame_set(at + 10); bpy.context.view_layer.update(); d = tempfile.mkdtemp(); sc.render.filepath = os.path.join(d, "x"); bpy.ops.render.render(write_still=True); f = glob.glob(d + "/*")[0]; a = np.asarray(Image.open(f), np.float32) / 255; os.remove(f); os.rmdir(d); return a


class Plain(Q.Moon):
    """a flatter ground than the Moon's: the photos show a plain full of small stones, no lumps"""
    def _s(s, g, x, y, dx): return Q.Moon._s(s, g, x, y, dx) * (0.38 if g is s.a else 0.45)
    def rocks(s, n, R_, smin, smax, seed):
        """rounder, flatter stones than on the Moon, half in the ground, none in the way of the rover"""
        g = np.random.default_rng(seed); src = []; m = Q.dust(True, True)
        for i in range(8): v, f = E.ico(4, 90 + i, 0.075, 0.62); q = E.obj("rk", E.mesh("rk", v, f, m, smooth=0), "ENV"); q.data.shade_smooth(); src.append(q)
        a, d = g.uniform(0, 6.283, n), R_ * np.sqrt(g.random(n)); x, y = d * np.cos(a), d * np.sin(a); q = -1.9; sz = (smin ** q + g.random(n) * (smax ** q - smin ** q)) ** (1 / q); k = (np.abs(y) > 0.13 + 1.3 * sz) | (sz < 0.007); x, y, sz = x[k], y[k], sz[k]; E.scatter("rocks", src, np.c_[x, y, s.z(x, y, False) + sz * 0.08], g.uniform(0, 6.283, (len(x), 3)) * [0.03, 0.03, 1], sz, g.integers(0, 8, len(x)))


def calm(a, k=0.42, up=1.22): return (grey(a) * np.array((1.12, 0.98, 0.84), np.float32) * k + a * (1 - k)) * up           # colours of the recreated ground as pale as in the photos


def mars(tracks=0.0):
    """a plain with stones, one fifth of the real size. Its tracks lie where x is below `tracks`, and end there"""
    m = Plain(23, red=True, hills=0.55, near=(4.0, 0.9), step=0.005, tracks=((0.104, 0.017, 0.0070, tracks), (-0.104, 0.017, 0.0070, tracks))); m.cr = [c for c in m.cr if math.hypot(c[0], c[1]) > 5]; m.build(); m.rocks(22000, 8.0, 0.0055, 0.085, 12)
    return m


# ------------------------------------------------------------------ the shots
@shot("sp1_wake", blur=False)
def sp1_wake(o):
    """black, a crack, shut again, open; blurred, sharp; looks left and right"""
    p, e = Photo("PIA04995", o), Eye(o)
    def fr(i):
        t = i / FPS; lid = 0.16 * soft((t - 0.12) / 0.25) * (1 - soft((t - 0.52) / 0.2)) + soft((t - 0.80) / 0.75); lid -= 0.95 * max(0, 1 - abs(t - 3.35) / 0.13); lid = lin(lid)
        x, y = look(t, [(0, 0, 0), (3.75, -170, 10), (4.75, 240, -25), (5.95, 60, 0)]); b = 0.018 * (1 - soft((t - 1.05) / 1.0)) + 0.004 * (1 - soft((t - 3.35) / 0.35)) * (t > 3.3); z = 1960 - 14 * t
        return e.see(p.at(1610 + x, 760 + y + 2.5 * math.sin(t * 1.3), z, 0.25 * math.sin(t * 0.7)), i, lid=lid, blur=b, dark=0.25 * (1 - soft((t - 1.0) / 1.1)))
    return fr


def stars(o, u, seed=8):
    """black space: stars that come slowly nearer, the Earth stays behind (small blue dot), Mars grows. u from 0 to 1"""
    w, h = o["w"], o["h"]; a = np.zeros((h, w, 3), np.float32); g = np.random.default_rng(seed); n = 1500; x, y, z, b, c = g.uniform(-1.6, 1.6, n), g.uniform(-1, 1, n), g.uniform(0.35, 2.4, n), g.pareto(2.2, n) * 0.20 + 0.10, g.uniform(-1, 1, n); yy, xx = np.mgrid[-3:4, -3:4]
    for k in range(n):
        q = 1 / (z[k] - 0.22 * u); X, Y = (0.5 + x[k] * q * 0.5) * w, (0.5 + y[k] * q * 0.5) * h; X0, Y0 = int(X), int(Y)
        if not (4 <= X0 < w - 4 and 4 <= Y0 < h - 4): continue
        s = (0.55 + 0.35 * min(b[k], 1.5)) * w / 1920 + 0.25; f = np.exp(-((xx - X + X0) ** 2 + (yy - Y + Y0) ** 2) / (2 * s * s)) * min(b[k], 1.4); a[Y0 - 3:Y0 + 4, X0 - 3:X0 + 4] += f[..., None] * np.array((1 + 0.12 * c[k], 1, 1 - 0.14 * c[k]), np.float32)
    r = 0.012 + 0.105 * u ** 2.2; cx, cy = 0.61 - 0.05 * u, 0.44; Y, X = np.mgrid[0:h, 0:w].astype(np.float32); X, Y = (X / w - cx) / r, (Y / h - cy) / r * h / w; d = np.hypot(X, Y); m = np.clip((1 - d) * r * w / 1.4, 0, 1); Z = np.sqrt(np.clip(1 - d * d, 0, 1)); li = np.clip(-0.72 * X - 0.28 * Y + 0.62 * Z, 0, 1) ** 0.8; T_ = stars.t; k = T_[np.clip(((Y * 0.5 + 0.5) * 539).astype(int), 0, 539), np.clip(((X * (1.25 - 0.25 * Z) * 0.30 + 0.45 + 0.03 * u) * 959).astype(int), 0, 959)]
    col = np.stack([0.74 - 0.34 * k, 0.43 - 0.24 * k, 0.27 - 0.17 * k], -1) * li[..., None]; return a * (1 - m[..., None]) + col * m[..., None]


def plain(y):
    """the round emblem of the space agency on the rocket (middle in row y of the photo) is painted over with the green that lies below it"""
    def f(im):
        a = np.asarray(im).astype(np.float32); g = np.random.default_rng(2); x0, x1, xw = 1462, 1532, 1507; c = a[y + 50:y + 95, x0:1504].mean(0); c = np.r_[c, np.repeat(c[-6:].mean(0)[None], x1 - 1504, 0)]
        for p, q, u, v, col in ((y - 56, y + 10, x0, x1, c), (y + 10, y + 46, x0, xw, c[:xw - x0]), (y + 11, y + 46, xw + 1, 1528, a[y + 55:y + 90, xw + 1:1528].mean(0))): a[p:q, u:v] = col[None] + g.normal(0, 5, (q - p, v - u, 1))
        return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    return f


class Lander:
    """Spirit as it came down: packed in airbags, a ball of about four metres (scene at a fifth of the size) that drops in, bounces and rolls out of the picture. Seen from outside; recreated"""
    HITS = (0.42, 1.02, 1.34)                                                                     # seconds after the cut; the sound has its blows there
    UP = [(0.0, 2.60), (0.42, 0.33), (0.72, 1.40), (1.02, 0.33), (1.18, 0.78), (1.34, 0.33), (1.43, 0.44), (1.53, 0.34), (1.70, 0.34)]     # height of the middle
    WAY = [(0.0, 4.9, 1.75), (0.42, 4.1, 1.30), (1.02, 2.9, 0.42), (1.34, 2.25, -0.30), (1.70, 1.25, -1.75)]
    def __init__(s):
        m = mars(-9.0); Q.mars_air(-125, 24, 3.6); s.cam = E.camera((0, 0, 0.42), (3.0, 0, 0.55), 26); s.cam.data.dof.use_dof = False; s.cam.data.clip_start = 0.002
        bag = K.mat("bag", "#e4e0d4", 0.8, vary=0.07, bevel=0, spec=0.25); seam = K.mat("bagseam", "#8f887a", 0.9, vary=0, bevel=0); k = s.kit = K.Kit("bags", None, 9)
        f = (1 + 5 ** 0.5) / 2; v = [Vector(q).normalized() for a, b in ((1, f),) for q in ((-a, b, 0), (a, b, 0), (-a, -b, 0), (a, -b, 0), (0, -a, b), (0, a, b), (0, -a, -b), (0, a, -b), (b, 0, -a), (b, 0, a), (-b, 0, -a), (-b, 0, a))]
        near = [[w for w in v if 0.1 < (w - q).length < 1.2] for q in v]; mids = []
        for q, n in zip(v, near):
            for w in n:
                for x in n:
                    c = (q + w + x).normalized()
                    if (w - x).length < 1.2 and w != x and all((c - d).length > 0.1 for d in mids): mids.append(c)
        k.ball(0.27, seam, T(0, 0, 0), 3, 0.0).data.shade_smooth()
        for q in v: k.ball(0.150, bag, T(*(q * 0.235)), 4, 0.008).data.shade_smooth()
        for q in mids: k.ball(0.118, bag, T(*(q * 0.245)), 4, 0.008).data.shade_smooth()
        g = np.random.default_rng(31); s.dust = []
        for n, (hit, power) in enumerate(zip(s.HITS, (1.0, 0.75, 0.5))):
            x, y = s.way(hit); z = float(m.z(x, y)); puffs = []
            mat = bpy.data.materials.new(f"puff{n}"); mat.use_nodes = True; nt = mat.node_tree; nt.nodes.clear(); N = nt.nodes.new; out = N("ShaderNodeOutputMaterial"); clear = N("ShaderNodeBsdfTransparent"); red = N("ShaderNodeBsdfDiffuse"); red.inputs[0].default_value = (0.55, 0.20, 0.075, 1); mix_ = N("ShaderNodeMixShader"); face = N("ShaderNodeLayerWeight"); face.inputs[0].default_value = 0.5
            soft_ = N("ShaderNodeMath"); soft_.operation = "SUBTRACT"; soft_.inputs[0].default_value = 1.0; nt.links.new(face.outputs["Facing"], soft_.inputs[1]); sq = N("ShaderNodeMath"); sq.operation = "POWER"; sq.inputs[1].default_value = 2.2; nt.links.new(soft_.outputs[0], sq.inputs[0]); much = N("ShaderNodeMath"); much.operation = "MULTIPLY"; nt.links.new(sq.outputs[0], much.inputs[0]); nt.links.new(much.outputs[0], mix_.inputs[0]); nt.links.new(clear.outputs[0], mix_.inputs[1]); nt.links.new(red.outputs[0], mix_.inputs[2]); glow = N("ShaderNodeEmission"); glow.inputs[0].default_value = (0.55, 0.22, 0.09, 1); glow.inputs[1].default_value = 0.35; both = N("ShaderNodeAddShader"); nt.links.new(red.outputs[0], both.inputs[0]); nt.links.new(glow.outputs[0], both.inputs[1]); nt.links.new(both.outputs[0], mix_.inputs[2]); nt.links.new(mix_.outputs[0], out.inputs[0])
            kit = K.Kit(f"cloud{n}", None, 40 + n)
            for j in range(16):
                a = 6.283 * j / 16 + g.uniform(-0.2, 0.2); o = kit.ball(1.0, mat, sub=3, jit=0.10, seed=100 * n + j); o.data.shade_smooth(); o.visible_shadow = False; puffs.append((o, a, g.uniform(0.6, 1.2), g.uniform(0.7, 1.3)))
            s.dust.append((hit, power, (x, y, z), much, puffs, Grit(f"crumbs{n}", (x, y, z + 0.02), (0, 0, 1), 2.1 * power, 0.82, int(900 * power), 3.71, hit, 0.04, "#a9532c", (0.006, 0.022), 60 + n, None, 0.16, 0.9)))
    def way(s, q):
        return tuple(float(np.interp(q, [a for a, *_ in s.WAY], [w[j] for w in s.WAY])) for j in (1, 2))
    def height(s, q):
        H = s.UP
        for (a, p), (b, r) in zip(H, H[1:]):
            if q <= b: u = lin((q - a) / (b - a)); return p + (r - p) * (u * u if r < p else 1 - (1 - u) ** 2)
        return H[-1][1]
    def put(s, q):
        x, y = s.way(q); x0, y0 = s.way(0.0); gone = math.hypot(x - x0, y - y0); roll = gone / 0.36 * 0.6 + 0.6 * q; sq = sum(k * math.exp(-((q - h) / 0.045) ** 2) for h, k in zip(s.HITS, (0.30, 0.22, 0.14)))
        s.kit.root.matrix_basis = T(x, y, s.height(q) - 0.36 * sq * 0.8) @ Matrix.Diagonal((1 + 0.6 * sq, 1 + 0.6 * sq, 1 - sq, 1)) @ R("Z", -38) @ R("Y", -math.degrees(roll)) @ R("X", 8 * q)
        k = 0.012 * sum(math.exp(-9 * (q - h)) * math.sin(55 * (q - h)) for h in s.HITS if q > h); s.cam.location = (0, 0, 0.42 + k); E.look_at(s.cam, (3.0, 0, 0.55 + k))
        for hit, power, (x, y, z), much, puffs, grit in s.dust:
            a = q - hit; grit.set(q); much.inputs[1].default_value = 0.0 if a <= 0 else 0.85 * power * lin(a / 0.05) * math.exp(-1.7 * a)
            for o, b, far, big in puffs:
                o.hide_render = a <= 0; d = (0.16 + 0.95 * far * (1 - math.exp(-3.2 * max(a, 0)))) * (0.6 + 0.4 * power); r = (0.09 + 0.20 * (1 - math.exp(-3.0 * max(a, 0)))) * big * (0.55 + 0.45 * power)
                o.matrix_basis = T(x + d * math.cos(b), y + d * math.sin(b), z + r * 0.45 + 0.20 * far * max(a, 0)) @ Matrix.Diagonal((r, r, r * 0.75, 1))
    def at(s, q, i, moments=9):
        """one picture, blended as light from several moments within half a picture's time: real blur for what is quick"""
        sc = bpy.context.scene; had, own = sc.cycles.samples, sc.render.use_motion_blur; sc.render.use_motion_blur = False; sc.cycles.transparent_max_bounces = 96; sc.cycles.samples = max(3, int(had * 1.6 / moments + 0.99)); sum_ = 0
        for j in range(moments):
            s.put(q + ((j + 0.5) / moments - 0.5) * 0.45 / FPS); sc.cycles.seed = j; sum_ = sum_ + frame(at=i) ** 2.2
        sc.cycles.samples, sc.cycles.seed, sc.render.use_motion_blur = had, 0, own
        return (sum_ / moments) ** (1 / 2.2)


@shot("sp2_made", spp=8, ev=0.1, blur=True, noise=0.1)
def sp2_made(o):
    """memories like slides: hands, many people, rocket, space, landing (recreated), the finished rover among the people who built it"""
    e = Eye(o); stars.t = np.clip((noise(540, 960, 1.5, 3) - 0.35) / 0.35, 0, 1); C = O.CUT2 + [99]

    P = {0: Photo("KSC-03pd0916", o), 1: Photo("KSC-03pd0885", o), 2: (Photo("KSC-03pd1901", o, work=plain(967)), Photo("KSC-03pd1902", o, work=plain(797))), 5: Photo("KSC-03pd0787", o, hide=[(1910, 1840, 80, 55, 16), (2290, 1925, 90, 50, 16), (2657, 205, 60, 50, 14), (2887, 226, 60, 50, 14)])}
    lander = Lander()
    def fr(i):
        t = i / FPS; c = [k for k, a in enumerate(C[:-1]) if t >= a][-1]; s = t - C[c]; n = C[c + 1] - C[c]; fl = 0.92 * math.exp(-s / 0.075) if s < 0.5 else 0.0; hop = -26 * math.exp(-s / 0.05)          # the slide drops into its place
        if c == 0: a = P[0].at(1660 + 18 * s, 930 + hop, 2250 - 150 * s)
        elif c == 1: a = P[1].at(1090 + 10 * s, 1010 + hop, 2060 - 110 * s)
        elif c == 2:
            q = 3.2 * math.exp(-s * 1.2) + 2; u = lin((s - 0.55) * FPS / 5 + 0.5); shot_ = lambda k: P[2][k].at(1500 + q * math.sin(61 * s), (790 if k else 930) + q * math.sin(47 * s) - 40 * s, 2480 - 130 * s)
            a = shot_(0) if u <= 0 else shot_(1) if u >= 1 else shot_(0) * (1 - u) + shot_(1) * u                              # the second photo of the launch comes over five pictures, not in one
        elif c == 3: a = stars(o, s / n)
        elif c == 4: a = calm(lander.at(s, i), 0.22, 1.12)
        else: a = P[5].at(1600, 1050 + hop, 2760 - 110 * brake(s / 2.4))
        return e.see(a, i, flash=fl if c else 0.0, dark=(0.12 if c == 5 else 0) + (1 - soft(s / 0.15) if c == 0 else 0), grain=0.018)
    return fr


@shot("sp2b_made", spp=8, ev=0.1, blur=True, noise=0.1)
def sp2b_made(o):
    """fourth version: the film begins with this, full screen, nothing in front of it (the round view is only for what Spirit sees on Mars), in the order in which it happened: hands, many people, the finished rover and what it cost, rocket, landing (recreated)"""
    C = O.CUT2B + [99]
    P = {0: Photo("KSC-03pd0916", o), 1: Photo("KSC-03pd0885", o), 2: Photo("KSC-03pd0787", o, hide=[(1910, 1840, 80, 55, 16), (2290, 1925, 90, 50, 16), (2657, 205, 60, 50, 14), (2887, 226, 60, 50, 14)]), 3: (Photo("KSC-03pd1901", o, work=plain(967)), Photo("KSC-03pd1902", o, work=plain(797)))}
    lander = Lander()
    def fr(i):
        t = i / FPS; c = [k for k, a in enumerate(C[:-1]) if t >= a - 1e-6][-1]; s = t - C[c]
        if c == 0: a = P[0].at(1660 + 18 * s, 930, 2250 - 150 * s)
        elif c == 1: a = P[1].at(1090 + 10 * s, 1010, 2060 - 110 * s)
        elif c == 2: a = P[2].at(1600, 1050, 2760 - 70 * s)
        elif c == 3:
            q = 3.2 * math.exp(-s * 1.2) + 2; u = lin((s - 0.55) * FPS / 5 + 0.5); shot_ = lambda k: P[3][k].at(1500 + q * math.sin(61 * s), (790 if k else 930) + q * math.sin(47 * s) - 40 * s, 2480 - 130 * s)
            a = shot_(0) if u <= 0 else shot_(1) if u >= 1 else shot_(0) * (1 - u) + shot_(1) * u
        else: a = calm(lander.at(s, i), 0.22, 1.12)
        return Image.fromarray((np.clip(np.asarray(a) * soft((t + 0.04) / 0.25), 0, 1) * 255 + 0.5).astype(np.uint8))
    return fr


class Sunset:
    """the photo of the sunset, with one thing changed: the sun goes down, behind the same flat line that already cuts it in the photo (the writing says "edited")"""
    X, Y, R_, LINE = 1421, 1586, 17, 1595                                                        # the sun in PIA07997, in its pixels
    def __init__(s, o):
        s.p = Photo("PIA07997", o); im = s.p.lv[0]; x0, y0, x1, y1 = s.box = (s.X - s.R_, s.Y - s.R_, s.X + s.R_, s.Y + 2 * s.R_)
        q = np.asarray(im.crop(s.box), np.float32); l = np.asarray(im.crop((x0 - 6, y0, x0, y1)), np.float32).mean(1); r = np.asarray(im.crop((x1, y0, x1 + 6, y1)), np.float32).mean(1); u = (np.arange(x1 - x0) / (x1 - x0 - 1))[None, :, None]; sky = l[:, None] * (1 - u) + r[:, None] * u
        yy, xx = np.mgrid[y0:y1, x0:x1]; m = np.clip((s.R_ - np.hypot(xx - s.X, yy - s.Y)) / 3.0, 0, 1)[..., None]; s.sky = q * (1 - m) + sky * m; s.sun = q - s.sky; s.full = im
    def at(s, down, *a):
        """down = how far the sun has sunk, pixels of the photo"""
        h = s.sun.shape[0]; k = int(math.floor(down)); f = down - k; move = lambda n: np.concatenate([np.zeros_like(s.sun[:n]), s.sun[:h - n]]) if n else s.sun
        sun = move(k) * (1 - f) + move(k + 1) * f; yy = np.arange(s.box[1], s.box[3]); sun = sun * np.clip(s.LINE + 0.5 - yy, 0, 1)[:, None, None]
        im = s.full.copy(); im.paste(Image.fromarray(np.clip(s.sky + sun + 0.5, 0, 255).astype(np.uint8)), s.box[:2]); n = len(s.p.lv); s.p.lv = [im]
        while len(s.p.lv) < n: s.p.lv.append(s.p.lv[-1].reduce(2))                                 # the small copies too, so that previews show the same
        return s.p.at(*a)


@shot("sp3_happy", spp=8, ev=0.1, blur=True, noise=0.1)
def sp3_happy(o):
    """it drives: ahead, back over its own tracks (both recreated), the hills, real tracks, the blue sunset"""
    e = Eye(o); hill, trk, sun = Photo("PIA17760", o), Photo("PIA11990", o, crop=(12, 6, 1012, 1010), feather=60), Sunset(o)
    m = mars(0.0); Q.mars_air(-62, 38, 3.8); cam = E.camera((0, 0, 1), (1, 0, 0.5), 24); cam.data.dof.use_dof = False; cam.data.clip_start = 0.003
    def place(t):
        x, y, r = drive(t, 1.0, 2.0)
        if t < 2.1: q = 0.55 * t + 0.10 * t * t; h = 0.30 - 1.2 * y; return T(0.02 + q, 0.012 * math.sin(2 * t), h) @ R("Z", 4 * math.sin(1.5 * t)) @ R("Y", 13 + 60 * y) @ R("X", 1.6 * r)
        s = t - 2.1; return T(-1.7 + 0.95 * s, 0.0, 0.30 - 1.2 * y) @ R("Z", 180 + 2.5 * math.sin(2 * s)) @ R("Y", 24 + 60 * y) @ R("X", 1.6 * r)
    look_ = Matrix(((0, 0, -1, 0), (-1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
    def fr(i):
        t = i / FPS; x, y, r = drive(t, 1.0, 2.0); fl = 0.0
        if t < 3.3: moving(cam, i, lambda q: place(max(q, 2.1) if t >= 2.1 else min(q, 2.0999)) @ look_); a = calm(frame(at=i))
        elif t < 4.6: s = t - 3.3; a = hill.at(1100 + 150 * s + x * 1500, 575 + y * 1700, 1900 - 20 * s, r)
        elif t < 5.7: s = t - 4.6; a = grey(trk.at(500 + x * 800, 385 + y * 1100 + 20 * s, 985 + 45 * s, r), (1.03, 1.0, 0.96))
        else:
            s = t - 5.7; u = lin(s / 3.3); u = 0.5 * u + 0.5 * soft(u); a = sun.at(21 * lin((s - 0.5) / 2.5), 1300 + 100 * u, 1345 + 135 * u, 2000 - 640 * u) * np.float32(0.88)        # a slow push forward, and the sun goes down
        d = min(abs(t - q) for q in (2.1, 3.3, 4.6)); lid = 1 - max(0, 1 - abs(t - 5.70) / 0.17); return e.see(a, i, lid=lin(lid), dark=0.55 * max(0, 1 - d / 0.06))
    return fr


def strew(a, s, o, tint=(1, 1, 1)):
    """lays the sand s (with its transparency) over the picture a, a little out of focus"""
    s = np.stack([np.asarray(Image.fromarray((c * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.0011 * o["w"])), np.float32) / 255 for c in np.moveaxis(s, -1, 0)], -1); return a * (1 - s[..., 3:]) + grey(s[..., :3], tint)


class Spray:
    """sand that the left front wheel throws past the eye and against the glass (the right one was dead since 2006). Metres, the eye in (0, 0, 0) looks along +x"""
    def __init__(s, times, g=3.71, v=1.85, n=1900, long=0.42, size=(0.0011, 0.0054)):
        E.world((0.8, 0.8, 0.8), 0.35); l = bpy.data.lights.new("sun", "SUN"); l.energy = 9.0; l.angle = 0.02; q = bpy.data.objects.new("sun", l); bpy.context.scene.collection.objects.link(q); q.rotation_euler = (0.5, 0.75, 0); s.cam = E.camera((0, 0, 0), (1, 0, 0), 20, 11.0, (0.40, 0, 0)); s.cam.data.clip_start = 0.004; s.g = []
        for k, a in enumerate(times):
            for side in (1,): s.g.append(Grit(f"spray{k}{side}", (0.38, side * 0.18, -0.165), (-0.42, -side * 0.16, 0.80), v, 0.34, n, g, a, long, "#f0e9de", size, 31 + 2 * k + (side > 0), None, 0.03, 0.6))
    def at(s, t, i, sub=5):
        a = 0; sc = bpy.context.scene; W, H = sc.render.resolution_x, sc.render.resolution_y; half = W > 1000; sc.cycles.use_denoising = False
        if half: sc.render.resolution_percentage = 50                                    # the crumbs are blurred by their speed: half the size is enough
        for k in range(sub): [g.set(t + (k / sub - 0.5) * 0.5 / FPS) for g in s.g]; q = frame(True, i); a = a + np.concatenate([q[..., :3] * q[..., 3:], q[..., 3:]], -1) / sub
        if half: a = np.stack([np.asarray(Image.fromarray(a[..., k].astype(np.float32)).resize((W, H), Image.BICUBIC)) for k in range(4)], -1).clip(0, 1)
        return a


@shot("sp4_stuck", spp=8, blur=False, noise=0.1)
def sp4_stuck(o):
    """slower, a jolt, it tilts and sinks, wheels spin; then its own belly"""
    e = Eye(o); A, B = Photo("PIA12002", o, crop=(8, 4, 1016, 1016), feather=60), Photo("PIA12007", o, crop=(8, 4, 1016, 1016), feather=60)
    def flat(im): b = im.convert("L").rotate(13.6, resample=Image.BICUBIC, expand=True); q = np.asarray(b) > 6; r = np.where(q.mean(1) > 0.80)[0]; return b.crop((int(b.size[0] * 0.06), r.min() + 14, int(b.size[0] * 0.95), r.max() - 14)).convert("RGB")
    belly = Photo("PIA12102", o, work=flat, feather=150); spin = [(1.75, 2.15), (2.60, 3.10)]; sp = Spray((1.75, 2.62)); W, H_ = belly.size
    def fr(i):
        t = i / FPS
        if t < 4.4:
            go = 1 - soft((t - 0.95) / 0.35); x, y, r = drive(t, go, 2.0); sink = soft((t - 1.15) / 0.30) * 0.45 + 0.35 * soft((t - 1.8) / 0.4) + 0.20 * soft((t - 2.65) / 0.4); buzz = sum(soft((t - a) / 0.08) * (1 - soft((t - b) / 0.2)) for a, b in spin); j = jolt(t, 1.12, 1.0) + jolt(t, 2.18, 0.4) + jolt(t, 3.12, 0.4)
            P = A if t < 2.52 else B; a = P.at(504 + x * 800 + 1.6 * buzz * math.sin(t * 131), 372 + y * 1100 - 16 * sink + 14 * j + 1.8 * buzz * math.sin(t * 97), 985 - 12 * t, r - 3.4 * sink + 1.2 * j); a = grey(a, (1.03, 1.0, 0.96))
            if 1.74 < t < 4.0: a = strew(a, sp.at(t, i), o, (1.03, 1.0, 0.96))
            return e.see(a, i, specks=1.2 * soft((t - 2.05) / 0.3) + 0.8 * soft((t - 2.9) / 0.3), film=0.08 * soft((t - 1.9) / 0.6) + sum(0.42 * soft((t - q - 0.10) / 0.35) * math.exp(-1.6 * max(0, t - q - 0.45)) for q in (1.75, 2.62)), tint=(0.60, 0.57, 0.53), lid=lin(1 - 1.02 * max(0, 1 - abs(t - 2.52) / 0.16)))
        s = t - 4.4; a = grey(belly.at(W * (0.40 + 0.10 * soft(s / 2.8)), H_ * 0.50, H_ * 1.78, 1.2 * math.sin(s * 0.9) - 1), (0.98, 1.0, 1.02)); b = 0.006 * math.exp(-s / 0.25) + 0.0025 * max(0, math.sin(s * 2.2)) ** 6
        return e.see(a, i, specks=1.5, film=0.05, blur=b, lid=lin(s / 0.22), dark=0.05)
    return fr


@shot("sp5_alone", spp=8, blur=False, noise=0.1)
def sp5_alone(o):
    """the same view for months, a tiny move, winter"""
    e = Eye(o); B = Photo("PIA12007", o, crop=(8, 4, 1016, 1016), feather=60); w, h = o["w"], o["h"]; sp = Spray(O.NUDGE, v=0.95, n=260, long=0.12, size=(0.0008, 0.0034))
    def light(t):
        """the sun goes over the sky once in 0.8 s: the shadow of its own neck and head runs round over the ground -> brightness h x w"""
        n = 1 - 0.55 * soft((t - 3.6) / 0.6); f = t / 0.8 if t < 4.0 else 5.0 + (t - 4.0) / 1.7; p = f % 1.0; az = math.radians(-74 + 148 * p); el = math.sin(math.pi * p); bx, by = 0.02, 1.15; L = 0.75 + 0.75 * (1 - el); hx, hy = bx + L * math.sin(az) * 1.15, by - L * math.cos(az) * 1.05
        X, Y = e.u, e.v; dx, dy = hx - bx, hy - by; k = np.clip(((X - bx) * dx + (Y - by) * dy) / (dx * dx + dy * dy), 0, 1); d = np.hypot((X - bx - k * dx) * 1.78, Y - by - k * dy); sf = 0.018 + 0.05 * k; q = np.clip((0.055 - d) / sf + 0.5, 0, 1); hd = np.maximum(np.abs((X - hx) * 1.78), np.abs(Y - hy) * 2.2); q = np.maximum(q, np.clip((0.17 - hd) / 0.09 + 0.5, 0, 1)); g = np.clip((Y + 0.42) / 0.2, 0, 1)
        day = soft(el / 0.30); low = 0.68 + 0.12 * soft((t - 3.6) / 0.6); return (1 - 0.46 * n * q * g * day) * (low + (1 - low) * day * (0.86 + 0.14 * el if t < 4.0 else 1.0))      # nights not too dark, or it flickers
    def fr(i):
        t = i / FPS; mv = O.moved(t); st = sum(jolt(t, a, 1) for a in O.NUDGE); wi = soft((t - 7.2) / 2.4); a = B.at(504 + 5 * st, 356 - 6 * mv + 13 * st, 950 + 78 * mv, -3.4 + 1.9 * mv + 0.7 * st); L = sum(light(t + (k / 8 - 0.5) / FPS) for k in range(9)) / 9; old = soft(t / 4.0); c = np.array((1.03 - 0.16 * wi, 1.0 - 0.04 * wi, 0.96 + 0.13 * wi), np.float32)
        if O.NUDGE[0] - 0.05 < t < O.NUDGE[-1] + 0.9: a = strew(a, sp.at(t, i, 3), o)                         # crumbs at the wheel with every push
        a = grey(a, (1, 1, 1)) * L[..., None]; a = (a * (1 - 0.10 * old) + 0.03 * old) * c * (1 + 0.10 * mv * (1 - wi)); wind = 0.0015 * math.sin(t * 9) * wi
        return e.see(a, i, specks=2.0 + old, film=0.06 + 0.20 * old + 0.30 * wi, tint=tuple(np.array((0.46, 0.42, 0.37)) * (1 - 0.35 * wi) + np.array((0.0, 0.02, 0.06)) * wi), dark=0.12 * old - 0.08 * mv + 0.42 * wi, blur=0.0016 * wi, grain=0.013 + 0.007 * wi)
    return fr


@shot("sp6_dark", blur=False)
def sp6_dark(o):
    """it looks up from the hills to a weak sun; the lid falls, opens halfway, closes"""
    e = Eye(o); w, h = o["w"], o["h"]; pan = Photo("PIA12203", o, crop=(8900, 0, 12900, 1700)); W, H_ = pan.size; top = np.asarray(pan.lv[0].crop((0, 130, W, 260)), np.float32).mean((0, 1)) / 255; haze = noise(h, w, 1.7, 21)
    def fr(i):
        t = i / FPS
        if t > 3.2: return e.see(np.zeros((h, w, 3), np.float32), i, dark=1.0, grain=0.006)
        u = soft((t + 0.40) / 1.25); cy = 820 - 1500 * u; wd = 2900.0; k = wd / w; Y = cy + (np.arange(h) - h / 2)[:, None] * k; X = (np.arange(w) - w / 2)[None] * k; a = pan.at(W * 0.5, cy, wd, -1.5 + 1.0 * u); s = np.clip((Y - 160) / 170, 0, 1); s = (s * s * (3 - 2 * s))[..., None]
        sky = top * (1 - 0.32 * np.clip(-Y / 1700, 0, 1))[..., None]; a = a * s + sky * (1 - s)
        d = np.hypot(X - 130, Y + 830); glow = 0.34 * np.exp(-d / 260) + 0.20 * np.exp(-d / 900); disc = np.clip((30 - d) / 7 + 0.5, 0, 1); a = a + glow[..., None] * np.array((0.95, 0.90, 0.82), np.float32) + disc[..., None] * 0.62 * np.array((1, 0.98, 0.93), np.float32); g = grey(a); a = (g * 0.62 + a * 0.38) * np.array((0.80, 0.87, 0.95), np.float32) * (0.72 + 0.10 * (haze[..., None] - 0.5))
        lid = 0.96 - 0.03 * t if t < 1.0 else 0.93 - 0.80 * soft((t - 1.0) / 0.62) + 0.45 * soft((t - 1.72) / 0.42) - 0.58 * soft((t - 2.30) / 0.75); return e.see(a, i, lid=lin(lid), specks=3.0, film=0.34, tint=(0.33, 0.34, 0.36), blur=0.0016 + 0.010 * soft((0.62 - lid) / 0.6), dark=0.12 + 0.25 * soft((t - 1.4) / 1.4), grain=0.018)
    return fr


@shot("en2_back", spp=8, ev=0.25, blur=True, noise=0.1)
def en2_back(o):
    """black. Somebody wipes the glass from outside: the little green Martian with a cloth; he looks in, tilts his head, waves"""
    e = Eye(o); w, h = o["w"], o["h"]; m = Q.Moon(23, red=True, hills=0.8, near=(1.6, 1.6)); m.cr = []; m.build(); m.rocks(1500, 7.0, seed=12, clear=0.9); Q.mars_air(-150, 30, 3.6); E.area("face", (0.2, 0.5, 1.2), (0.95, 0, 0.6), 0.8, 7, (1, 0.90, 0.78))
    cam = E.camera((0, 0, 0.66), (1, 0, 0.66), 26, 9.0, (0.75, 0, 0.66)); al = Actor("alien", "alien"); cl = K.mat("cloth", "#d9d2c3", 0.95, vary=0.05, bevel=0, spec=0.05); D_ = 0.36; tx = 0.5 * 36 / 26                            # half width of the picture at distance 1
    S0, S1 = 0.75, 2.85                                                                                     # he wipes from S0 to S1
    def hand(t):
        """where the cloth is on the glass, parts of half the width: circles that get bigger"""
        u = lin((t - S0) / (S1 - S0)); an = 2 * math.pi * 3.1 * u + 2.2; r = 0.10 + 0.50 * u; return 0.03 + r * math.cos(an), -0.02 + 0.50 * r * math.sin(an)
    N = 150; way = [(t, *hand(t)) for t in np.linspace(S0, S1, N)]; rag = noise(h, w, 1.3, 14)
    def clean(t):
        c = np.zeros((h, w), np.float32)
        for k, x, y in way:
            if k > t: break
            d = np.hypot(e.u - x, (e.v * h / w - y)); c = np.maximum(c, np.clip((0.235 + 0.10 * (rag - 0.5) - d) / 0.085, 0, 1))
        c = c * c * (3 - 2 * c); q = soft((t - 2.7) / 0.7); return np.maximum(c * (0.90 + 0.10 * q), q * 0.985)
    def cloth(p, t):
        """a small rag in his hand, pressed flat on the glass (x towards him)"""
        drop("rag"); k = K.Kit("rag"); n = 13; g = np.linspace(-1, 1, n); v = []
        for a in g:
            for b in g: r_ = 0.074 * (1 - 0.10 * abs(a * b)); f = max(abs(a), abs(b)); v.append((p[0] - 0.040 + 0.030 * f ** 2 + 0.008 * math.sin(5 * a + 3 * b + 9 * t), p[1] + r_ * (a + 0.08 * math.sin(3 * b + 7 * t)), p[2] + 0.92 * r_ * (b + 0.10 * math.sin(4 * a + 6 * t)) - 0.012 * f))
        k.add(v, [(i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j) for i in range(n - 1) for j in range(n - 1)], cl, smooth=True)
    P = Keys([(0.0, dict(lean=(0, 10, 0), head=(0, 4, 0), gaze=(1, 0, 0), wide=0.0, mouth=0.0, near=0.0)), (2.75, dict()), (3.15, dict(lean=(0, -2, 0), wide=0.5), brake), (3.55, dict(lean=(0, 16, 0), head=(0, 2, 0), wide=1.0, near=1.0)), (3.95, dict()), (4.30, dict(head=(-20, 2, 0), mouth=0.15, near=0.65, lean=(0, 9, 0)), pop), (4.70, dict(lean=(0, 3, 0), near=0.25, mouth=0.55, wide=0.55)), (6.0, dict(head=(-14, 0, 0), near=0.2, mouth=0.7))], dict(mouth=0.0))
    def fr(i):
        t = i / FPS
        if t < S0 - 0.05: return e.see(np.zeros((h, w, 3), np.float32), i, dark=1.0, grain=0.006)
        p = P(t); bob = 0.006 * math.sin(4.2 * t); root = T(0.80 - 0.10 * p.pop("near"), -0.055 * up(t, 4.0, 4.8), 0.055 + bob) @ R("Z", 180); I = root.inverted(); x, y = hand(t); g = Vector((D_, -x * tx * D_, 0.66 - y * tx * D_)); off = soft((t - S1) / 0.45); g = g.lerp(Vector((0.60, 0.33, 0.42)), off); wv = up(t, 4.45, 4.85); q = 0.055 * math.sin(2 * math.pi * 1.9 * (t - 4.85)) * up(t, 4.8, 5.0); f = Vector((0.52, 0.30, 0.40)).lerp(Vector((0.52, 0.205 + q, 0.70 + 0.02 * math.cos(2 * math.pi * 1.9 * (t - 4.85)))), wv)
        gz = (I @ Vector((0.0, -x * 0.10, 0.66 - y * 0.10)) - (I @ Vector((0.80, 0, 0.62)))) if t < S1 else Vector((1, 0, 0.02)); p.update(L=tuple(I @ (g + Vector((0.055, 0, 0)))), R=tuple(I @ f), gaze=tuple(gz)); al.set(p, root); cloth(g, t); a = frame(at=i); c = clean(t)[..., None]
        dirt = np.array((0.030, 0.021, 0.015), np.float32) * (0.4 + 0.9 * rag[..., None]) * soft((t - S0) / 0.4); a = a * c + dirt * (1 - c)
        lid = 1.0 - 0.93 * max(0, 1 - abs(t - 3.02) / 0.11) - 0.75 * max(0, 1 - abs(t - 3.30) / 0.09); return e.see(a, i, lid=lin(lid), blur=0.007 * (1 - soft((t - 3.05) / 0.5)), specks=0.6, dark=0.25 * (1 - soft((t - S0) / 1.6)))
    return fr


@shot("in1_wipe", spp=14, ev=0.25, blur=False, noise=0.06)
def in1_wipe(o):
    """the start of the film: black. The little green Martian wipes the whole picture clean, four strokes on the beat, puts the cloth away on its own side, leans in, tilts his head, waves with the other hand. A plain picture, not the rover's eye: no round edge, no lids"""
    w, h = o["w"], o["h"]; m = Q.Moon(23, red=True, hills=0.8, near=(1.6, 1.6)); m.cr = []; m.build(); m.rocks(1500, 7.0, seed=12, clear=0.9); Q.mars_air(-150, 30, 3.6); E.area("face", (0.2, 0.5, 1.2), (0.95, 0, 0.6), 0.8, 7, (1, 0.90, 0.78))
    E.camera((0, 0, 0.66), (1, 0, 0.66), 26, 9.0, (0.75, 0, 0.66)); al = Actor("alien", "alien"); cl = K.mat("cloth", "#d9d2c3", 0.95, vary=0.05, bevel=0, spec=0.05); D_ = 0.36; tx = 0.5 * 36 / 26; BEAT = 17 / 32
    S0, S1 = BEAT, 5 * BEAT; hw, hh = 960, 540; yy, xx = np.mgrid[0:hh, 0:hw].astype(np.float32); U, V = (xx + 0.5 - hw / 2) / (hw / 2), (yy + 0.5 - hh / 2) / (hw / 2); rag = noise(hh, hw, 1.3, 14); ROW = [(0.0, 0.0), (0.72, 0.0), (1.22, -0.40), (1.75, -0.41), (2.25, 0.41), (2.78, 0.42), (3.25, 0.30), (4.0, 0.02)]
    def hand(t):
        """where the cloth is on the glass, parts of half the width, right and down: from the right to the left and back, twice; middle, top, bottom, middle"""
        u = 4 * lin((t - S0) / (S1 - S0)); k = max(j for j, q in enumerate(ROW[:-1]) if q[0] <= u); (a, p), (b, q) = ROW[k], ROW[k + 1]; return 0.93 * math.cos(math.pi * u), p + (q - p) * soft((u - a) / (b - a))
    way = [(t, *hand(t)) for t in np.linspace(S0 - 0.10, S1, 230)]
    def clean(t):
        c = np.zeros((hh, hw), np.float32)
        for k, x, y in way:
            if k > t: break
            r = 0.262 * lin((t - S0 + 0.10) / 0.12); y0, y1, x0, x1 = (int(np.clip(q, 0, n)) for q, n in (((y - 0.33) * hw / 2 + hh / 2, hh), ((y + 0.33) * hw / 2 + hh / 2, hh), ((x - 0.33) * hw / 2 + hw / 2, hw), ((x + 0.33) * hw / 2 + hw / 2, hw))); b = np.s_[y0:y1, x0:x1]
            c[b] = np.maximum(c[b], np.clip((r + 0.09 * (rag[b] - 0.5) - np.hypot(U[b] - x, V[b] - y)) / 0.050, 0, 1))
        c = c * c * (3 - 2 * c); c = np.maximum(c, soft((t - S1 + 0.10) / 0.40)); return np.asarray(Image.fromarray((c * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC), np.float32)[..., None] / 255
    def cloth(p, t):
        """a rag in his hand, pressed flat on the glass (x towards him)"""
        drop("rag"); k = K.Kit("rag"); n = 13; g = np.linspace(-1, 1, n); v = []
        for a in g:
            for b in g: r_ = 0.080 * (1 - 0.10 * abs(a * b)); f = max(abs(a), abs(b)); v.append((p[0] - 0.040 + 0.018 * f ** 2 + 0.008 * math.sin(5 * a + 3 * b + 9 * t), p[1] + r_ * (a + 0.08 * math.sin(3 * b + 7 * t)), p[2] + 0.92 * r_ * (b + 0.10 * math.sin(4 * a + 6 * t)) - 0.012 * f))
        k.add(v, [(i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j) for i in range(n - 1) for j in range(n - 1)], cl, smooth=True)
    P = Keys([(0.0, dict(lean=(0, 10, 0), head=(0, 4, 0), gaze=(1, 0, 0), wide=0.0, mouth=0.0, near=0.0)), (S1, dict()), (2.92, dict(lean=(0, -2, 0), wide=0.5), brake), (3.28, dict(lean=(0, 16, 0), head=(0, 2, 0), wide=1.0, near=1.0)), (3.60, dict()), (3.95, dict(head=(-20, 2, 0), mouth=0.15, near=0.65, lean=(0, 9, 0)), pop), (4.35, dict(lean=(0, 3, 0), near=0.25, mouth=0.55, wide=0.55)), (5.5, dict(head=(-14, 0, 0), near=0.2, mouth=0.7))], dict(mouth=0.0))
    def one(t):
        p = P(t); x, y = hand(t); work = 1 - soft((t - S1) / 0.35); root = T(0.80 - 0.10 * p.pop("near"), -0.11 * x * work * up(t, S0 - 0.3, S0) - 0.055 * up(t, 3.6, 4.4), 0.055 + 0.006 * math.sin(4.2 * t)) @ R("Z", 180); I = root.inverted(); g = Vector((D_, -x * tx * D_, 0.66 - y * tx * D_)).lerp(Vector((0.62, -0.36, 0.38)), soft((t - S1) / 0.42))
        q = 0.055 * math.sin(2 * math.pi * 1.9 * (t - 4.45)) * up(t, 4.4, 4.6); f = Vector((0.60, 0.33, 0.38)).lerp(Vector((0.52, 0.205 + q, 0.70 + 0.02 * math.cos(2 * math.pi * 1.9 * (t - 4.45)))), up(t, 4.05, 4.45))
        to = I @ Vector((0.0, -x * 0.10, 0.66 - y * 0.10)) - I @ Vector((0.80, 0, 0.62)); p.update(L=tuple(I @ (g + Vector((0.085, 0, 0)))), R=tuple(I @ f), gaze=tuple(to.normalized().lerp(Vector((1, 0, 0.02)), 1 - work))); al.set(p, root); cloth(g, t); c = clean(t)
        if c.max() <= 0: return np.zeros((h, w, 3), np.float32)
        a = np.nonzero(c.max((1, 2)) > 0)[0]; l = np.nonzero(c.max((0, 2)) > 0)[0]; r = bpy.context.scene.render; r.use_border = True; r.use_crop_to_border = False; r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = l[0] / w, (l[-1] + 1) / w, 1 - (a[-1] + 1) / h, 1 - a[0] / h                   # what is still black is not worked out
        return (frame(at=int(t * FPS)) * c) ** 2.2
    def fr(i):
        t = i / FPS
        if t < S0 - 0.13: return Image.new("RGB", (w, h))
        n = (5 if w > 1900 else 4) if t < S1 + 0.45 and w > 1200 else 1; sc = bpy.context.scene; had = sc.cycles.samples; sc.cycles.samples = max(4, math.ceil(had * 1.6 / n)) if n > 1 else had; a = sum(one(t + ((j + 0.5) / n - 0.5) * 0.5 / FPS) for j in range(n)) / n; sc.cycles.samples = had
        return Image.fromarray((np.clip(a, 0, 1) ** (1 / 2.2) * 255 + 0.5).astype(np.uint8))
    return fr


# ------------------------------------------------------------------ sp7: from outside
STILL0, STILL1 = (0.57, 0.71, 0.36, 0.40), O.BOAT                   # place in the picture: middle of the rover, where it touches the ground, its width, the horizon. First and last picture
KM = 0.2                                                            # one metre in this scene


class Grave(Plain):
    """the plain where it is stuck: only its own two tracks lead there; under the wheels they turn into deep ruts"""
    def _s(s, g, x, y, dx): return Q.Moon._s(s, g, x, y, dx) * (0.15 if g is s.a else 0.30)
    def bend(s, x): q = np.maximum(-np.asarray(x, float) - 0.5, 0); return 0.030 * q ** 2 / (1 + 0.10 * q)
    def z(s, x, y, micro=True):
        x, y = np.asarray(x, float), np.asarray(y, float); h = Plain.z(s, x, y, micro) - 0.80 * np.clip((np.hypot(x, y) - 1.0) / 6.0, 0, 1) * 0.045 * np.sin(x * 0.9 + 1.3 * np.sin(y * 0.5)) * np.sin(y * 0.7 + 0.8); v = y - s.bend(x); deep = np.clip((x + 0.42) / 0.25, 0, 1); end = np.clip((0.150 - x) / 0.02, 0, 1)
        for y0, w, D_, cleat in ((0.102, 0.0175, 0.0060, 0.18), (-0.102, 0.0175, 0.0085, 0.0)):                                # the right front wheel was dead since 2006 and was dragged: smooth and deeper
            d = np.abs(v - y0); e = np.clip((1.10 - d / w) * 4, 0, 1); D2 = D_ + 0.006 * deep; h = h - end * D2 * e * (1 - cleat * (1 - deep) * (0.5 + 0.5 * np.sin(x * 2 * math.pi / 0.021))) + end * (0.30 * D_ + 0.0085 * deep) * np.exp(-((d - w * 1.55) / (w * 0.50)) ** 2)
        return h


def hazy(names, col, far):
    """things far away sink into the dust of the air"""
    for m in bpy.data.materials:
        if m.name.split(".")[0] in names:
            nt = m.node_tree; N, L = nt.nodes.new, nt.links.new; out = [n for n in nt.nodes if n.type == "OUTPUT_MATERIAL"][0]; a = out.inputs[0].links[0].from_socket; c, e, x, d, p, s = N("ShaderNodeCameraData"), N("ShaderNodeEmission"), N("ShaderNodeMixShader"), N("ShaderNodeMath"), N("ShaderNodeMath"), N("ShaderNodeMath")
            d.operation, p.operation, s.operation = "DIVIDE", "POWER", "SUBTRACT"; d.inputs[1].default_value = -far; p.inputs[0].default_value = math.e; s.inputs[0].default_value = 1.0; e.inputs[0].default_value = (*col, 1); L(c.outputs["View Distance"], d.inputs[0]); L(d.outputs[0], p.inputs[1]); L(p.outputs[0], s.inputs[1]); L(s.outputs[0], x.inputs[0]); L(a, x.inputs[1]); L(e.outputs[0], x.inputs[2]); L(x.outputs[0], out.inputs[0])


def depth(at=0):
    """how far away everything in the picture is, h x w, in units of the scene; sky = 1e4"""
    sc = bpy.context.scene; vl = bpy.context.view_layer; m = bpy.data.materials.get("depth")
    if m is None:
        m = bpy.data.materials.new("depth"); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); c, e, o = (nt.nodes.new(k) for k in ("ShaderNodeCameraData", "ShaderNodeEmission", "ShaderNodeOutputMaterial")); nt.links.new(c.outputs["View Distance"], e.inputs[1]); nt.links.new(e.outputs[0], o.inputs[0])
    st = sc.render.image_settings; old = (sc.cycles.samples, sc.cycles.use_denoising, st.file_format, st.color_mode, st.color_depth); d = tempfile.mkdtemp(); p = os.path.join(d, "z.exr")
    vl.material_override = m; sc.cycles.samples = 2; sc.cycles.use_denoising = False; sc.render.film_transparent = True; st.file_format = "OPEN_EXR"; st.color_mode = "RGBA"; st.color_depth = "32"; sc.render.filepath = p; sc.frame_set(at + 10)
    try: bpy.ops.render.render(write_still=True)
    finally: vl.material_override = None; sc.cycles.samples, sc.cycles.use_denoising, st.file_format, st.color_mode, st.color_depth = old
    im = bpy.data.images.load(p); im.colorspace_settings.name = "Non-Color"; w, h = im.size; a = np.empty(w * h * 4, np.float32); im.pixels.foreach_get(a); bpy.data.images.remove(im); os.remove(p); os.rmdir(d); a = a.reshape(h, w, 4)[::-1]; return np.where(a[..., 3] > 0.5, a[..., 0] / np.maximum(a[..., 3], 1e-3), 1e4)


@shot("sp7_still", spp=12, blur=False, noise=0.08)
def sp7_still(o): return still(o)
@shot("sp7b_still", spp=12, blur=False, noise=0.08)
def sp7b_still(o): return still(o, 9.0 / TL.SEC["sp7b_still"])                                    # the same way of the camera in less time


def still(o, fast=1.0):
    """dusk, from outside, all recreated: it stands sunk in the sand, small in a huge plain; the camera goes up and away. The last picture has the place and size of the boat in pi1b_stuck"""
    from film_end import big_rover, rover_head
    w, h = o["w"], o["h"]; asp = w / h; LENS = 40.0; F_ = LENS / 36; AZ = -65.6; SUN = (AZ + 180 - 15.5, 6.5)
    m = Grave(23, red=True, hills=0.0, near=(2.2, 1.9), step=0.006); m.cr = [c for c in m.cr if math.hypot(c[0], c[1]) > 5]; m.build(); m.rocks(15000, 14.0, 0.0055, 0.050, 12)
    for n, c, r in (("rv_white", "#a98d76", 0.9), ("rv_grey", "#80695a", 0.9), ("rv_dark", "#4a3930", 0.95), ("rv_foil", "#9a6c3e", 0.7), ("rv_cell", "#4c3a38", 0.75), ("rv_panel", "#a3836a", 0.95), ("rv_bar", "#8d7565", 0.9), ("rv_eye", "#b9a48f", 0.9)): K.mat(n, c, r, 0.0, vary=0.18, spec=0.12)      # years of dust on everything
    z0 = float(m.z(0.0, 0.0)); RV = T(0, 0, z0 - 0.150 * KM) @ R("X", 5.5) @ R("Y", 4.0) @ S(KM); big_rover(RV); hd = rover_head(); hd.root.matrix_basis = RV @ T(0.36, 0, 1.33) @ R("Z", -16) @ R("Y", 21)
    E.world((0.62, 0.52, 0.52), 0.26); l = bpy.data.lights.new("sun", "SUN"); l.energy = 6.0; l.angle = math.radians(0.8); l.color = (1.0, 0.80, 0.62); q = bpy.data.objects.new("sun", l); bpy.context.scene.collection.objects.link(q); d = lambda a, b: Vector((math.cos(math.radians(a)) * math.cos(math.radians(b)), math.sin(math.radians(a)) * math.cos(math.radians(b)), math.sin(math.radians(b)))); sun = d(*SUN); q.rotation_mode = "QUATERNION"; q.rotation_quaternion = (-sun).to_track_quat("-Z", "Y")
    hazy(("marsrock", "mars"), (0.30, 0.185, 0.135), 26.0); cam = E.camera((0, 0, 1), (1, 0, 1), LENS); cam.data.dof.use_dof = False; cam.data.clip_start = 0.01; W_ = 1.75 * KM                      # how wide the rover looks from there
    def place(t):
        """place in the picture -> place of the camera"""
        u = lin(t / 8.6); u = (soft(u) * 0.55 + u * 0.45) if u < 1 else 1.0; u = u - 0.10 * math.sin(math.pi * u) * (1 - u); a, b = STILL0, STILL1; U, V, H = (a[k] + (b[k] - a[k]) * u for k in (0, 1, 3)); s = a[2] * (b[2] / a[2]) ** u; rise = 0.015 * math.sin(math.pi * u ** 0.8); V, H = V + rise * 0.4, H - rise; tl = lambda v: math.atan((v - 0.5) / (F_ * asp)); D_ = W_ * F_ / s; de = tl(V) - tl(H); az = AZ - 9 * (1 - u); g = Vector((0, 0, z0)); C = g + Vector((math.cos(math.radians(az)) * D_ * math.cos(de), math.sin(math.radians(az)) * D_ * math.cos(de), D_ * math.sin(de)))
        return C, az + 180 + math.degrees(math.atan((U - 0.5) / F_)), math.degrees(tl(H))
    g = np.random.default_rng(4); n_ = 1024; tile = np.fft.rfft2(g.normal(size=(n_, n_))); fy, fx = np.fft.fftfreq(n_)[:, None], np.fft.rfftfreq(n_)[None]; f = np.hypot(fx * 5.0, fy); f[0, 0] = 1; tile = np.fft.irfft2(tile / (f + 0.003) ** 1.45, (n_, n_)); tile = np.clip((tile - np.quantile(tile, 0.50)) / (np.quantile(tile, 0.985) - np.quantile(tile, 0.50)), 0, 1.3).astype(np.float32)
    lev = [tile]
    for _ in range(5): r3 = 2 ** len(lev) // 2; c_ = np.cumsum(np.cumsum(np.tile(tile, (3, 3))[n_ - r3 - 1:2 * n_ + r3, n_ - r3 - 1:2 * n_ + r3].astype(np.float64), 0), 1); m2 = 2 * r3 + 1; lev.append(((c_[m2:, m2:] - c_[:-m2, m2:] - c_[m2:, :-m2] + c_[:-m2, :-m2]) / m2 ** 2).astype(np.float32)[:n_, :n_])       # the same dust, softer and softer, for far away
    def wisp(X, Y, k, foot):
        """dust that runs over the ground, drawn out along the wind; foot = how much of it one picture point covers"""
        l_ = np.clip(np.log2(np.maximum(foot * k, 1.0)), 0, len(lev) - 1.001); i = l_.astype(int); f = l_ - i; o_ = np.zeros_like(l_)
        for j in range(len(lev)):
            m_ = np.where(i == j, 1 - f, 0) + np.where(i == j - 1, f, 0)
            if m_.any(): o_ = o_ + m_ * tap(lev[j], X, Y, k)
        return o_
    def tap(tile, X, Y, k):
        a, b = (X * k) % n_, (Y * k) % n_; i, j = a.astype(int), b.astype(int); p, q = a - i, b - j; i1, j1 = (i + 1) % n_, (j + 1) % n_; i, j = i % n_, j % n_; return (tile[j, i] * (1 - p) + tile[j, i1] * p) * (1 - q) + (tile[j1, i] * (1 - p) + tile[j1, i1] * p) * q
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); xx, yy = (xx + 0.5) / w - 0.5, (0.5 - (yy + 0.5) / h) / asp; WIND = math.radians(AZ + 78)
    def fr(i):
        t = i / FPS; tp = t * fast; C, yaw, pit = place(tp); f_ = d(yaw, pit); cam.location = C; E.look_at(cam, C + f_); a = frame(True, i); far = depth(i); r_ = f_.cross(Vector((0, 0, 1))).normalized(); u_ = r_.cross(f_); D = np.stack([f_[k] * F_ + r_[k] * xx + u_[k] * yy for k in range(3)], -1).astype(np.float32); D /= np.linalg.norm(D, axis=-1, keepdims=True)
        el = np.degrees(np.arcsin(D[..., 2])); c = np.clip(D @ np.array(sun, np.float32), -1, 1); an = np.degrees(np.arccos(c)); e = np.clip(el / 24, 0, 1)[..., None]
        sky = np.array((0.60, 0.455, 0.385), np.float32) * (1 - e) ** 1.3 + np.array((0.255, 0.215, 0.235), np.float32) * (1 - (1 - e) ** 1.3); b = (0.72 * np.exp(-(an / 13.0) ** 1.35))[..., None]; sky = sky * (1 - b) + np.array((0.60, 0.70, 0.80), np.float32) * b; sky = sky + (0.30 * np.exp(-an / 2.2) + 0.9 * np.clip((0.34 - an) / 0.12 + 0.5, 0, 1))[..., None] * np.array((1.0, 0.98, 0.94), np.float32)
        az_ = np.arctan2(D[..., 1], D[..., 0])
        for k, (e0, e1, f1, f2, ph) in enumerate(((1.10, 0.55, 5.0, 13.0, 0.4), (0.62, 0.34, 9.0, 23.0, 2.0))):                  # two rows of low hills, very far away
            hl = e0 + e1 * (0.6 * np.sin(az_ * f1 + ph) + 0.3 * np.sin(az_ * f2 + 1.7 * ph) + 0.1 * np.sin(az_ * 61 + ph)); q = np.clip((hl - el) / 0.07 + 0.5, 0, 1)[..., None]; sky = sky * (1 - q) + ((np.array((0.50, 0.375, 0.315), np.float32) - 0.045 * k) * (1 - 0.6 * b) + np.array((0.50, 0.52, 0.56), np.float32) * 0.6 * b) * q
        al = a[..., 3:]; p = a[..., :3] * al + np.clip(sky, 0, 1) * (1 - al)
        # dust on the wind: two layers over the ground, brighter towards the sun
        for z_, k, v, s_ in ((0.012, 95.0, 0.62, 0.60), (0.050, 40.0, 0.95, 0.42)):
            dn = np.minimum(D[..., 2], -1e-4); L_ = (z0 + z_ - C.z) / dn; ok = (D[..., 2] < -0.002) & (L_ > 0); X, Y = C.x + D[..., 0] * L_, C.y + D[..., 1] * L_; A_, B_ = X * math.cos(WIND) + Y * math.sin(WIND), -X * math.sin(WIND) + Y * math.cos(WIND); q = wisp(A_ - v * t, B_ + 0.05 * np.sin(A_ * 1.7 + t), k, L_ * L_ / (F_ * w * max(C.z - z0 - z_, 0.02)) * 0.7) * np.clip((L_ - 0.25) / 0.6, 0, 1) * np.exp(-L_ / 14.0); m_ = (np.where(ok, q, 0) * np.clip((far - L_ + 0.10) / 0.20, 0, 1) * s_ * (0.55 + 0.9 * np.exp(-an / 22)))[..., None]; m_ = np.clip(m_, 0, 0.8); p = p * (1 - m_) + np.array((0.70, 0.555, 0.47), np.float32) * m_
        hz = (0.34 * np.exp(-np.abs(el) / 1.5) * np.clip(far / 9 - 0.3, 0.12, 1))[..., None]; p = p * (1 - hz) + (np.array((0.62, 0.50, 0.44), np.float32) * (1 - b) + np.array((0.66, 0.70, 0.74), np.float32) * b) * hz
        vg = 1 - 0.30 * np.clip((xx / 0.5) ** 2 + (yy * asp / 0.5) ** 2 - 0.45, 0, 1.6)[..., None] * (1 - 0.6 * up(tp, 7.0, 8.6)); p = np.clip(p, 0, 1) ** 0.92 * 1.08; p = p * vg * up(tp, 0.15, 1.5); gr = np.random.default_rng(1000 + i).normal(0, 0.008, (h, w, 1)).astype(np.float32); return Image.fromarray((np.clip(p + gr, 0, 1) * 255 + 0.5).astype(np.uint8))
    return fr
