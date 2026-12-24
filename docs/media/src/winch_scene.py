"""The winch evening: the printed hand winch at the left end of a board along the table's edge, the line over the board's right end down to the scale
and a full 2 litre bottle that hangs a hand above a folded towel, a warm lamp.
   python winch_scene.py OUT.png W H SAMPLES [threads=4] [upright=1] [report=1]
Winch and crank: the real shapes (data/winch, exported from base/cad of branch helper/launcher-fix, as docs/build/winch_evening/pictures.py places them).
Board, books, table: as that file draws them. Coordinates as there, mm: x along the board, y from the table's front edge inwards, z up; table top z = 19."""
import sys, os, math, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.dont_write_bytecode = True
import numpy as np, bpy, bmesh
from mathutils import Matrix, Vector
import gs_render as R, gs_mats as G, gs_models as D, gs_env as E
from gs_mats import N, srgb
import dart_table as DT

MM = D.MM; OPT = {}; DATA = os.path.join(HERE, "data", "winch"); I = json.load(open(os.path.join(DATA, "info.json")))
T0 = I["FR_W0"]                       # table top
FLOOR = T0 - 750.0
Y0 = I["y0"]                          # front face of the winch = front edge of the table
U0, LEN, WIDE = -178.0, 400.0, 200.0  # board: from the winch's right wall; 40 cm long; as wide as in the sheet's picture (both screws are in it)
UE = U0 + LEN                         # right end of the board; the table ends 4 mm before it
TOP = T0 + 18.0                       # board top
YL, UD, WD = I["yline"], I["U_D"], I["w_d"]; RT = 0.5 * (I["R0"] + I["R_MID"]) + 4.0
XL = UE + 2.0                         # where the line hangs
TOWEL_TOP = FLOOR + 34.0; HAND = 100.0
BH = 318.0                            # 2 litre bottle
B0 = TOWEL_TOP + HAND                 # its underside


def lin(name, col, rough=0.5, spec=0.4, **k): return G.plain(name, col, rough, spec, **k)


def slab(name, lo, hi, m, bev=1.0, seg=3, coll="ENV"):
    b = D.Build(); b.box(lo, hi, m, bev, seg); return b.make(name, coll)


def poly_obj(name, v, f, m, smooth=30.0): return D.obj(name, D.mesh(name, np.asarray(v, float) * MM, f, [m], smooth=smooth), "ENV")


def tube(name, pts, r, m, seg=10, smooth_n=8):
    p = D.smooth_path(np.array(pts, float), smooth_n) if smooth_n else np.array(pts, float); v, f = D.tube(p, r, seg)
    return poly_obj(name, v, [list(map(int, q)) for q in f], m, 60.0)


def lathe(name, profile, m, at=(0, 0, 0), seg=96, wob=None):
    a = np.arange(seg) * 2 * math.pi / seg
    v = np.array([((r + (wob(t, z) if wob else 0)) * math.cos(t) + at[0], (r + (wob(t, z) if wob else 0)) * math.sin(t) + at[1], z + at[2]) for r, z in profile for t in a])
    f = [[j * seg + i, j * seg + (i + 1) % seg, (j + 1) * seg + (i + 1) % seg, (j + 1) * seg + i] for j in range(len(profile) - 1) for i in range(seg)]
    return poly_obj(name, v, f, m, 40.0)


# ------------------------------------------------------------------------------------------------ the winch and its line
def winch():
    mats = {}
    for n, col in I["col"].items():
        d = np.load(os.path.join(DATA, n + ".npz"))
        if col not in mats:
            mats[col] = G.tpu("fingers", col) if "finger" in n else G.pla("w" + col[1:], col, 0.36)
        o = D.obj(n, D.mesh(n, d["v"] * MM, [list(map(int, q)) for q in d["f"]], [mats[col]], smooth=35.0), "DART"); o["print_up"] = [0.0, 0.0, 1.0]; o["dirt"] = 0.0; o["dirt_z"] = -1e4
    steel = G.metal("screwsteel", "#b8bbc0", 0.3, dirt=False); dark = lin("slot", "#141414", 0.5)
    for k, y in enumerate((-44.7, 44.7)):                                                  # the two wood screws into the board's end
        b = D.Build(); b.cyl((-183.2, y, 28.5), (-181.4, y, 28.5), 3.0, steel, seg=28); b.cyl((-181.4, y, 28.5), (-178.0, y, 28.5), 1.5, steel); b.box((-183.5, y - 2.0, 28.0), (-183.1, y + 2.0, 29.0), dark, 0.0); b.box((-183.5, y - 0.5, 26.5), (-183.1, y + 0.5, 30.5), dark, 0.0); b.make(f"woodscrew{k}", "ENV")


def line():
    orange = lin("orangeline", "#ff5a0a", 0.55, 0.35)
    turns = []
    for layer, rad in enumerate((I["R0"] + 0.6, I["R0"] + 1.7, I["R0"] + 2.8, I["R0"] + 3.9)):      # wound turn beside turn on the drum
        half = (I["WG"] - 1.6) / 2; k = int(2 * half / 1.1) + 1
        for j in range(k):
            y = YL - half + j * (2 * half / max(1, k - 1)); a = np.linspace(0, 2 * math.pi, 72)
            tube(f"wound{layer}_{j}", np.c_[UD + rad * np.cos(a), np.full(72, y), WD + rad * np.sin(a)], 0.62, orange, 6, 0)
    R_ = I["R0"] + 3.9; top = np.array([UD, YL, WD + R_]); edge = np.array([UE - 0.5, YL, TOP + 2.0])
    # the straight run leaves the drum where it touches it and runs to the tape at the board's end
    d = edge - np.array([UD, YL, WD]); L = math.hypot(d[0], d[2]); a0 = math.atan2(d[2], d[0]) + math.acos(R_ / L); top = np.array([UD + R_ * math.cos(a0), YL, WD + R_ * math.sin(a0)])
    pts = [top, top + (edge - top) * 0.5, edge]; tube("line_run", pts, 0.8, orange, 8, 0)
    bend = [edge, (UE + 1.0, YL, TOP + 1.6), (XL - 0.2, YL, TOP + 0.3), (XL, YL, TOP - 3.0)]; tube("line_bend", bend, 0.8, orange, 8, 6)
    return orange


# ------------------------------------------------------------------------------------------------ board, tape, books, table
def furniture():
    wood = DT.wood()
    n = N("pine"); p = n.obj(); q = n.sep(p); v = n.comb(n.mul(q[0], 3.0), n.mul(q[1], 60.0), n.mul(q[2], 60.0)); a = n.noise(v, 1.0, 5.0, 0.6, dist=1.4)
    pine = n.finish(n.bsdf(base=n.ramp(a, [(0.32, srgb("#a87c4c")), (0.52, srgb("#cfa672")), (0.72, srgb("#e2c293"))]), rough=0.55, spec=0.3, normal=n.bump(a, 0.0002, 0.5)))
    slab("board", (U0, Y0, T0 + 0.05), (UE, Y0 + WIDE, TOP), pine, 1.2)
    slab("table_top", (U0 - 190, Y0, T0 - 26), (UE - 4, Y0 + 520, T0), wood, 3.0)
    for k, (x, y) in enumerate(((U0 - 160, Y0 + 40), (UE - 290, Y0 + 40), (U0 - 160, Y0 + 460), (UE - 290, Y0 + 460))): slab(f"table_leg{k}", (x - 24, y - 24, FLOOR), (x + 24, y + 24, T0 - 26), wood, 3.0)
    slab("apron", (U0 - 160, Y0 + 40, T0 - 92), (UE - 290, Y0 + 58, T0 - 26), wood, 2.0)
    tape = DT.glass("brown_tape", (0.96, 0.72, 0.14, 1), 0.2, 0.3)                        # two layers of sticky tape where the line runs
    for k, (dz, w) in enumerate(((0.25, 34.0), (0.5, 29.0))):
        slab(f"tape_top{k}", (UE - 46 + 3 * k, YL - w, TOP + dz - 0.1), (UE + 0.2 + dz, YL + w, TOP + dz), tape, 0.0)
        slab(f"tape_end{k}", (UE + dz - 0.1, YL - w, TOP - 17), (UE + dz, YL + w, TOP + dz), tape, 0.0)
    pages = lin("pages", "#e8e0cc", 0.85, 0.1, tex=1.5); z = TOP
    for k, (col, x0, x1, y0, y1, h) in enumerate((("#7d2f2f", -58, 122, 16, 104, 26), ("#2f4f74", -52, 112, 20, 100, 24))):
        c = lin(f"cover{k}", col, 0.55, 0.3)
        slab(f"book{k}_low", (x0, y0, z + 0.02), (x1, y1, z + 3), c, 0.8); slab(f"book{k}_pages", (x0 + 2, y0 + 2.5, z + 3), (x1 - 3, y1 - 2.5, z + h - 3), pages, 0.6); slab(f"book{k}_top", (x0, y0, z + h - 3), (x1, y1, z + h), c, 0.8); slab(f"book{k}_spine", (x0 - 1.5, y0, z + 0.02), (x0 + 2.0, y1, z + h), c, 1.4)
        z += h


# ------------------------------------------------------------------------------------------------ scale, loop, bottle
def hanging(orange):
    body = lin("scale_black", "#24272c", 0.34, 0.5); steel = G.metal("hooksteel", "#aab0b6", 0.28, dirt=False); glass = lin("scale_screen", "#1d2a24", 0.08, 0.8, tex=0.0); string = lin("string", "#d9d2bd", 0.8, 0.2, tex=2.0)
    neck = B0 + BH - 30.0                                           # under the bottle's ring
    hook_low = neck + 62.0; s0 = hook_low + 34.0; s1 = s0 + 86.0   # the scale: its underside and top
    handle = s1 + 16.0
    tube("line_down", [(XL, YL, TOP - 3.0), (XL, YL, handle + 2.0)], 0.8, orange, 8, 0)
    a = np.linspace(0, 2 * math.pi, 24); tube("knot", np.c_[XL + 1.6 * np.cos(a), np.full(24, YL) + 1.6 * np.sin(a) * 0.6, handle + 1.5 + 1.6 * np.sin(2 * a) * 0.4], 0.7, orange, 8, 0)
    tube("handle", [(XL, YL - 13, s1 - 1), (XL, YL - 11, s1 + 12), (XL, YL, handle), (XL, YL + 11, s1 + 12), (XL, YL + 13, s1 - 1)], 2.6, body, 12, 10)
    slab("scale_body", (XL - 14, YL - 28, s0), (XL + 14, YL + 28, s1), body, 7.0, 4)
    slab("scale_display", (XL - 9, YL - 28.6, s0 + 34), (XL + 9, YL - 27.9, s0 + 66), glass, 0.5, 2)          # towards the front, shows nothing
    b = D.Build(); b.cyl((XL, YL - 28.8, s0 + 18), (XL, YL - 27.5, s0 + 18), 5.0, steel); b.make("scale_button", "ENV")
    tube("hook_shank", [(XL, YL, s0 + 1), (XL, YL, s0 - 14)], 2.6, steel, 12, 0)
    tube("hook", [(XL, YL, s0 - 12), (XL, YL, s0 - 24), (XL + 7, YL, s0 - 33), (XL + 1, YL, hook_low - 3), (XL - 7, YL, s0 - 32), (XL - 7.5, YL, s0 - 26)], 2.2, steel, 12, 10)
    # the loop of string: round the neck under the ring, up onto the hook
    a = np.linspace(0, 2 * math.pi, 48); rn = 15.6
    tube("loop_neck", np.c_[XL + rn * np.cos(a), YL + rn * np.sin(a), np.full(48, neck)], 1.1, string, 8, 0)
    for k, sx in enumerate((-1, 1)): tube(f"loop{k}", [(XL + sx * rn, YL, neck), (XL + sx * 10, YL, neck + 26), (XL + sx * 2.5, YL, hook_low - 4), (XL, YL, hook_low + 0.5)], 1.1, string, 8, 8)
    bottle(neck)


def bottle(neck):
    """a full 2 litre bottle of clear plastic with water in it"""
    def clear(name, col, rough, ior, trans):
        n = N(name); return n.finish(n.bsdf(base=col, rough=rough, trans=trans, ior=ior, spec=0.6))
    n = N("pet_shell"); w = n.node("ShaderNodeLayerWeight"); w.inputs["Blend"].default_value = 0.3
    gl = n.bsdf(base=(0.9, 0.95, 1.0, 1), metal=1.0, rough=0.06); tr = n.node("ShaderNodeBsdfTransparent"); tr.inputs[0].default_value = (0.96, 0.98, 1.0, 1); mix = n.node("ShaderNodeMixShader")
    n.put(mix.inputs[0], n.add(0.03, n.mul(w.outputs["Fresnel"], 0.55))); n.put(mix.inputs[1], tr.outputs[0]); n.put(mix.inputs[2], gl.outputs[0]); shell = n.finish(mix.outputs[0])
    water = clear("water", (0.90, 0.97, 1.0, 1), 0.0, 1.333, 1.0); cap = lin("cap", "#1656b0", 0.35, 0.5)
    at = (XL, YL, B0); zn = neck - B0
    foot = lambda t, z: 3.5 * math.cos(5 * t) * max(0.0, 1 - z / 26.0)                     # five feet
    prof = [(0.1, 9), (20, 7), (33, 0.5), (43, 2), (49, 14), (50, 30), (50, 84), (47.5, 92), (47.5, 100), (50, 108), (50, 196), (48, 208), (50, 216), (50, 222), (46, 240), (33, 262), (19, 276), (14.2, 284), (13.8, zn - 3), (16.8, zn + 2), (16.8, zn + 4.5), (14.0, zn + 6), (13.8, BH - 16)]
    lathe("bottle", prof, shell, at, wob=foot)
    inner = [(0.1, 10.2), (19.6, 8.4), (32.4, 2.0), (42, 3.4), (47.8, 14.6), (48.8, 30), (48.8, 84), (46.4, 92), (46.4, 100), (48.8, 108), (48.8, 196), (46.9, 208), (48.8, 216), (48.8, 222), (44.8, 239), (32, 261), (18, 275), (13, 283), (12.6, 291), (0.1, 291)]
    lathe("water", inner, water, at, wob=foot)
    lathe("cap", [(0.1, BH), (14.6, BH), (16.0, BH - 1.5), (16.0, BH - 15), (15.0, BH - 17), (13.8, BH - 17)], cap, at, wob=lambda t, z: 0.35 * math.cos(48 * t) if BH - 15.5 < z < BH - 2 else 0.0)


# ------------------------------------------------------------------------------------------------ towel, floor, wall, lamp
def towel():
    n = N("terry"); p = n.obj(); g = n.voro(n.vm("SCALE", p, scale=1000.0), 0.42, "SMOOTH_F1"); f = n.noise(p, 700.0, 3.0, 0.7)
    cloth = n.finish(n.bsdf(base=n.mix(n.mul(f, 0.5), srgb("#7f98a0"), srgb("#6a828b")), rough=0.96, spec=0.1, sheen=0.4, normal=n.bump(n.add(n.mul(g, -1.0), n.mul(f, 0.6)), 0.0028, 0.9)))
    rng = np.random.default_rng(3)
    for k in range(3):                                           # folded in three: three soft layers
        x0, x1, y0, y1 = XL - 118 + 3 * k, XL + 112 - 4 * k, YL - 120 + 2 * k, YL + 110 - 3 * k; z0 = FLOOR + 0.1 + k * 11.2
        bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
        for q in bm.verts: q.co = Vector((q.co.x * (x1 - x0) + (x0 + x1) / 2, q.co.y * (y1 - y0) + (y0 + y1) / 2, q.co.z * 11.0 + z0 + 5.5))
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=5.2, segments=5, affect="EDGES", profile=0.5)
        bmesh.ops.subdivide_edges(bm, edges=list(bm.edges), cuts=6, use_grid_fill=True)
        for q in bm.verts: q.co.z += 1.3 * math.sin(q.co.x * 0.035 + k * 2) * math.sin(q.co.y * 0.045 + k) * (1 if q.co.z > z0 + 6 else 0.2)
        b = D.Build(); b._bm(bm, cloth); b.make(f"towel{k}", "ENV")


def room():
    n = N("floorboards"); p = n.obj(); q = n.sep(p); plank = n.math("FLOOR", n.mul(q[0], 1 / 0.11)); sh = n.noise(n.comb(plank, 0.0, 0.0), 7.1, 0.0, 0.0)
    a = n.noise(n.comb(n.mul(q[0], 40.0), n.add(n.mul(q[1], 2.0), n.mul(sh, 9.0)), 0.0), 1.0, 5.0, 0.6, dist=1.0)
    c = n.ramp(a, [(0.3, srgb("#4a3626")), (0.55, srgb("#6b503a")), (0.75, srgb("#80634a"))]); c = n.mix(n.math("LESS_THAN", n.math("FRACT", n.mul(q[0], 1 / 0.11)), 0.014), c, srgb("#21170f"))
    floor = n.finish(n.bsdf(base=c, rough=0.45, spec=0.35, normal=n.bump(a, 0.0002, 0.5)))
    slab("floor", (-2500, -2200, FLOOR - 30), (2500, 1500, FLOOR), floor, 0.0)
    wall = DT.paint("wall", "#8d7560"); slab("wall", (-2500, 960, FLOOR), (2500, 990, 1600), wall, 0.0); slab("skirting", (-2500, 944, FLOOR), (2500, 960, FLOOR + 90), lin("skirt", "#d8d0c2", 0.45), 2.0)


def lamp(x, y):
    """a small table lamp with a cloth shade"""
    brass = G.metal("lampbrass", "#9c7b45", 0.35, dirt=False); k = 0.62
    lathe("lamp_foot", [(r * k, z * k) for r, z in [(0.1, 0), (58, 0), (60, 4), (56, 9), (14, 14), (7, 30), (6, 170), (0.1, 170)]], brass, (x, y, T0))
    n = N("shade"); p = n.obj(); g = n.noise(p, 900.0, 2.0, 0.6); em = n.node("ShaderNodeEmission"); n.put(em.inputs[0], n.mix(g, srgb("#ffc98a"), srgb("#ffdcae"))); em.inputs[1].default_value = 1.5; shade = n.finish(em.outputs[0])
    lathe("lamp_shade", [(95 * k, 150 * k), (62 * k, 262 * k)], shade, (x, y, T0))
    l = bpy.data.lights.new("bulb", "POINT"); l.energy = 4.5; l.color = (1.0, 0.66, 0.36); l.shadow_soft_size = 0.035; o = bpy.data.objects.new("bulb", l); o.location = (x * MM, y * MM, (T0 + 195 * k) * MM); bpy.context.scene.collection.objects.link(o)


def lights():
    E.world((0.020, 0.022, 0.034), 1.0)
    A = E.area
    A("warm", (-0.95, -0.55, 0.75), (0.0, 0.0, -0.15), (0.35, 0.35), 17.0, (1.0, 0.70, 0.43))
    A("soft", (0.35, -1.30, 0.55), (0.05, 0.0, -0.30), (1.1, 1.1), 7.0, (1.0, 0.86, 0.72))
    A("dusk", (1.10, 0.35, 0.10), (0.20, 0.0, -0.35), (0.5, 0.9), 6.0, (0.50, 0.66, 1.0))
    A("behind_bottle", (0.52, 0.38, -0.38), (0.224, 0.0, -0.45), (0.22, 0.55), 3.5, (0.86, 0.92, 1.0))      # light through the water
    A("floor_fill", (0.05, -0.55, -0.20), (0.22, 0.0, -0.70), (0.45, 0.45), 2.2, (1.0, 0.82, 0.62))


def scene(upright):
    winch(); orange = line(); furniture(); hanging(orange); towel(); room(); lights()
    lamp(*((-205, 175) if not upright else (-120, 310)))
    if not upright:
        E.camera((-0.720, -0.800, 0.400), (0.030, -0.010, -0.238), lens=33.5, fstop=11.0, focus=(-0.19, -0.08, 0.06))
    else:
        E.camera((-0.420, -1.330, 0.520), (-0.012, 0.000, -0.250), lens=52.0, fstop=16.0, focus=(-0.12, -0.06, 0.04))


def main():
    out, w, h, spp = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
    for q in sys.argv[5:]:
        k, v = q.split("=", 1); OPT[k] = v
    G.OPT["bevel_samples"] = 4; R.clean(); R.setup(w, h, spp, threads=int(OPT.get("threads", os.cpu_count())), exposure=float(OPT.get("ev", 0.2)), noise=0.012)
    scene(int(OPT.get("upright", 0)))
    if "report" in OPT:
        from bpy_extras.object_utils import world_to_camera_view as W2C
        bpy.context.view_layer.update(); sc = bpy.context.scene
        for o in sc.objects:
            if o.type != "MESH" or o.name.startswith(("floor", "wall", "skirting", "table", "apron", "wound")): continue
            q = np.array([W2C(sc, sc.camera, o.matrix_world @ v.co)[:2] for v in o.data.vertices]); lo, hi = q.min(0), q.max(0)
            if lo.min() < 0.01 or hi.max() > 0.99: print("at the edge:", o.name, lo.round(3), hi.round(3))
    R.render(out)


if __name__ == "__main__": main()
