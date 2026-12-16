"""
KEDGE dart v36 generator (build123d).  Run: KV=v36 python3 kedge_v36.py out36   (KOV='{json}' overrides any parameter; STEP=0 skips STEP)
v36 = a new BUILD for the v35 layout (pods hinged at the front, pivot x 50, drill tips raked back to the tether; Harry 15 Dec 2026):
- STRUCTURE: one PPA-CF FRAME carries every load: the tail plate (tether tie, launcher pusher face) slides UP into T-slots in the
  frame's tail blocks; two flat side RAILS (|y| 11.65..13.15) run from the front block to the tail; the FRONT BLOCK holds the leg
  N20 (its carrier screws in from below), the leg hinge and its stops, the deploy N20 cradle with the inner coupler journals, and two
  LOBES that carry the deploy stops (a keel HORN on each arm head bears on them about 15 mm from the pivot; v35: 8.5) and the fold
  stops; each pod's axle is held on BOTH sides of the arm head (rail journal inside, a bolt-on PPA-CF CAP outside), so the deploy N20
  stub only drives it. Cells in keel saddles, boards on a PPA-CF deck that clamps the cells.
- CASE: two PETG covers (top, belly) slide on from the tail along the rails' hook lips (captured, free); the tail plate closes the
  slot and is held by two M3 x 8 into brass heat-set inserts (the screws only stop it sliding down). TPU nose with the camera window.
- SLIM: the body between the pods is 26.3 wide (rails), the pods sit at |y| 23 (v35 31.15), folded width 64.7 (v35 81); 160 long.
Frame (mm): X along the hull, nose tip x=0, tail +X.  Y across (+Y = left), Z up.  Dart lying flat => ground z=-R_OUT.
Moving parts are built in their own LOCAL frame (pivot at origin, hinge axis = Y): world = T(pos) * RotY(sgn * deg) * local.
"""
import json, math, os, sys, time
import numpy as np
from build123d import *
import build123d as _bd
import trimesh
import manifold3d as m3

OUT = sys.argv[1] if len(sys.argv) > 1 else "out36"
os.makedirs(OUT, exist_ok=True)
T0 = time.time()
DO_STEP = os.environ.get("STEP", "1") != "0"

# ------------------------------------------------------------------ parameters (measured values marked M)
P = dict(
    R_OUT=21.0, R_BAY=19.5, WALL=1.5, L_HULL=160.0, END_T=4.0,
    NOSE_L=20.0, NOSE_R0=11.0,
    # camera  M: 13.99 w x 14.59 h, 18.34 lens front to connector back
    CAM_W=13.99, CAM_H=14.59, CAM_D=18.34, CAM_LENS_D=8.0, CAM_LENS=2.7, CAM_HOLE=9.8, NOSE_LIP=1.2, CAM_Z=-2.4,
    # worm N20  M: body 12 x 10, worm box 9.94 (along the output shaft) x 11.93, 33.04 long box+motor, shaft 29.97 tip to tip
    N20_L=33.04, N20_BOX=12.0, N20_BOXW=9.94, N20_BOXH=11.93, N20_CAN=(12.0, 10.0), N20_TIP=29.97 / 2, SHAFT_D=3.0,
    # righting leg (v35 mechanism; the pad moves to the tail end, x 153.6..159.4)
    LEG_X=33.0, LEG_Z=14.5, LEG_DEG=178.0, LEG_REST_DEG=1.5, LEG_STUB=10.8,
    LEG_CH=(9.0, 24.5, 2.4, 7.0),
    LEG_W=8.5, LEG_W_TIP=6.6, LEG_FLARE=14.0, LEG_U0=0.8, LEG_U1=3.4, LEG_UX=78.0,
    LEG_RB=10.2, LEG_CHEEK_R=5.6, CH_Y0=7.8, CH_Y1=11.2, PK_Y0=7.6, PK_Y1=11.4,
    LEG_CPL_D=6.0, LEG_PLUG_D=7.5, PAD_X0=153.6, PAD_X1=159.4, PAD_DEG=62.0, PAD_T=2.0,
    # drill pods (v35 layout; pods recessed: axis |y| 23)
    DRILL_X=50.0, DRILL_PIV_Z=9.5, DRILL_PIV_Y=23.0, DEPLOY_DEG=46.75, DEPLOY_TARGET=50.0, HORN_GAP=0.15, HEAD_IN=13.45,
    CPL_D=8.0, STUB_TRIM=29.97 / 2,         # deploy N20 stubs NOT trimmed: they drop in through the U-slots (journal and rail)
    # stops: keel HORN on the arm head (deploy stop) and a FOLD LUG; angles in the pod's local x-z frame measured from +x (CCW, z up)
    HORN_RAY=233.0, HORN_R=18.5, HORN_Y1=19.0, HORN_XA=8.0, FLUG_R=9.6, FLUG_A=(118.0, 150.0),
    # drill motor  M: gearbox 11.95, 24.27 face to back, shaft 2.84 x 56.03
    MOTOR_W=12.0, MOTOR_H=10.0, MOTOR_L=24.27, DSHAFT_L=56.03, DSHAFT_D=2.84,
    SLEEVE_BORE=16.3, SLEEVE_WALL=1.2, MOTOR_GB_L=9.0,
    FLIGHT_D=16.0, D_PITCH=12.0, D_CORE0=9.6, D_CORE1=6.0, D_TAPER=14.0, D_TAPER_F=22.0, D_TIP_R=2.6,   # v36: blunt dome r 2.6
    D_LOAD_DEG=45.0, D_LEAD_DEG=30.0, D_LAND=0.6, D_SPINE_BORE=2.6, D_SPINE_WALL=0.8, D_NECK=9.0,
    NUT_AF=5.5, NUT_T=2.4, DTERM=1.2,
    # body
    WAIST=13.15, RAIL_T=1.5, X_FB=44.0, X_TB=152.0, X_TP=156.0, X_TC=65.0, KEEL_Z=-19.75, KEEL_W=3.15, COVER_T=1.0,
    LIP=(10.4, 13.6, 14.6), HOOK=(9.2, 10.2, 11.45, 12.4, 13.4),   # rail lip |y| from, |z| 13.6..14.6; cover hook stem |y| 9.6..10.2, toe to 11.45, |z| 12.6..13.4
    CAP_Y=(26.3, 29.0), INS_D=4.0, INS_L=5.5, SCREW_CLR=3.4,
    # power and boards (M)
    CELL_D=18.66, CELL_L=36.87, CELL_Z=-9.2, CONTACT=3.6, MIDPLATE=0.3,
    TIE_Z=-2.4, TIE_D=2.0, TIE_WEB=3.2,
    CAP_D=8.0, CAP_L=12.0, BALLAST_G=14.6, BAL_RHO=9.0,
    RHO=dict(PPA=1.20, PETG=1.27, TPU=1.21, PLA=1.24),
)
P.update(LAYOUT="frame_v36", POD_DIR=1)
P.update(json.loads(os.environ.get("KOV", "{}")))
P["KICK_DEG"] = P["LEG_DEG"]
R, RB, W = P["R_OUT"], P["R_BAY"], P["WALL"]
HUB_D = P["SLEEVE_BORE"] + 2 * P["SLEEVE_WALL"]
GROUND = -R
CLR = 0.2
L = P["L_HULL"]
WY = P["WAIST"]; RY = WY - P["RAIL_T"]                   # rail outer / inner |y|
X_FB, X_TB, X_TP, X_TC = P["X_FB"], P["X_TB"], P["X_TP"], P["X_TC"]
KZ = P["KEEL_Z"]
X_NOSE = P["NOSE_L"]
LX, LZ = P["LEG_X"], P["LEG_Z"]
DX, DZ = P["DRILL_X"], P["DRILL_PIV_Z"]
X_LCR = (LX - 5.0 - 0.2 - 1.0, LX + 5.0 + 0.2 + 1.2)
X_DCR = (DX - 5.0 - 0.2 - 1.2, DX + 5.0 + 0.2 + 1.2)
X_D1B = (X_DCR[1] + 0.2, X_DCR[1] + 2.2)
X_C1 = (X_D1B[1] + P["CONTACT"], X_D1B[1] + P["CONTACT"] + P["CELL_L"])
X_MID = (X_C1[1], X_C1[1] + P["MIDPLATE"])
X_C2 = (X_MID[1], X_MID[1] + P["CELL_L"])
X_D2 = (X_C2[1] + 1.0, X_C2[1] + 3.0)
X_END = L - P["END_T"]
DECK1, DECK2 = 1.4, 8.9                     # board deck top surfaces
P.update(L=L, X_D1B=X_D1B, X_C1=X_C1, X_MID=X_MID, X_C2=X_C2, X_D2=X_D2, X_LCR=X_LCR, X_DCR=X_DCR)

# ------------------------------------------------------------------ helpers (v35)
def bx(x0, x1, y0, y1, z0, z1):
    x0, x1 = sorted((x0, x1)); y0, y1 = sorted((y0, y1)); z0, z1 = sorted((z0, z1))
    return Pos((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2) * Box(x1 - x0, y1 - y0, z1 - z0)

def cylx(d, l, x0, y=0, z=0):
    return Pos(x0 + l / 2, y, z) * Cylinder(d / 2, l, rotation=(0, 90, 0))

def cyly(d, l, y0, x=0, z=0):
    return Pos(x, y0 + l / 2, z) * Cylinder(d / 2, l, rotation=(90, 0, 0))

def cylz(d, l, z0, x=0, y=0):
    return Pos(x, y, z0 + l / 2) * Cylinder(d / 2, l)

def tear_y(d, l, y0, x=0, z=0):
    r = d / 2; a = r / math.sqrt(2)
    sk = Circle(r) + Polygon((-a, a), (a, a), (0, r * math.sqrt(2)), align=None)
    s = extrude(Plane.XZ * sk, amount=l)
    return Pos(x, y0 + l, z) * s

def tear_x(d, l, x0, y=0, z=0):
    r = d / 2; a = r / math.sqrt(2)
    sk = Circle(r) + Polygon((-a, a), (a, a), (0, r * math.sqrt(2)), align=None)
    s = extrude(Plane.YZ * sk, amount=l)
    return Pos(x0, y, z) * s

def rrect_x(w, h, l, x0, y=0, z=0, r=2.5):
    s = extrude(Plane.YZ * RectangleRounded(w, h, r), amount=l)
    return Pos(x0, y, z) * s

def safe_fillet(solid, edges, r, tag):
    try:
        out = fillet(edges, r)
        if out.is_valid:
            return out
    except Exception as e:
        print("  fillet skipped:", tag, str(e)[:60])
    return solid

def safe_chamfer(solid, edges, d, tag):
    try:
        out = chamfer(edges, d)
        if out.is_valid:
            return out
    except Exception as e:
        print("  chamfer skipped:", tag, str(e)[:60])
    return solid

def chord_half(z, rr=RB):
    return math.sqrt(max(rr * rr - z * z, 0.0))

def arc_hull_segs(circles):
    from shapely.geometry import Point
    from shapely.ops import unary_union
    from shapely.geometry.polygon import orient
    g = orient(unary_union([Point(x, z).buffer(max(r, 1e-3), 256) for x, z, r in circles]).convex_hull, 1.0)
    seq = []
    for v in list(g.exterior.coords)[:-1]:
        i = min(range(len(circles)), key=lambda k: abs(math.hypot(v[0] - circles[k][0], v[1] - circles[k][1]) - circles[k][2]))
        if not seq or seq[-1] != i: seq.append(i)
    while len(seq) > 1 and seq[0] == seq[-1]: seq.pop()
    n = len(seq); tang = []
    for k in range(n):
        (x1, z1, r1), (x2, z2, r2) = circles[seq[k]], circles[seq[(k + 1) % n]]
        D = math.hypot(x2 - x1, z2 - z1); ph = math.atan2(z2 - z1, x2 - x1)
        th = ph - math.acos(max(-1.0, min(1.0, (r1 - r2) / D)))
        tang.append(((x1 + r1 * math.cos(th), z1 + r1 * math.sin(th)), (x2 + r2 * math.cos(th), z2 + r2 * math.sin(th)), th))
    segs = []
    for k in range(n):
        c = circles[seq[k]]; a0 = tang[k - 1][2]; a1 = tang[k][2]
        while a1 < a0: a1 += 2 * math.pi
        if c[2] > 1e-6 and a1 - a0 > 1e-4: segs.append(("arc", c, a0, a1))
        segs.append(("line", tang[k][0], tang[k][1]))
    return segs

def arc_prism(circles, y0, y1):
    edges = []
    for sg in arc_hull_segs(circles):
        if sg[0] == "line":
            p, q = sg[1], sg[2]
            if math.hypot(q[0] - p[0], q[1] - p[1]) > 1e-4: edges.append(Edge.make_line((p[0], y0, p[1]), (q[0], y0, q[1])))
        else:
            (cx, cz, r), a0, a1 = sg[1], sg[2], sg[3]
            pt = lambda a: (cx + r * math.cos(a), y0, cz + r * math.sin(a))
            edges.append(Edge.make_three_point_arc(pt(a0), pt((a0 + a1) / 2), pt(a1)))
    return extrude(Face(Wire(edges)), amount=y1 - y0, dir=(0, 1, 0))

def yfillet(sol, ys, r, tag, zmin=-99.0):
    ed = [e for e in sol.edges() if any(abs(e.position_at(t).Y - yy) < 1e-3 for yy in ys for t in (0.0, 0.5, 1.0)) and
          all(abs(e.position_at(t).Y - e.position_at(0.0).Y) < 1e-3 for t in (0.5, 1.0)) and e.center().Z > zmin]
    for rr in (r, r * 0.75, r * 0.5):
        try:
            out = fillet(ed, rr)
            if out.is_valid:
                return out
        except Exception:
            pass
    print("  fillet skipped:", tag)
    return sol

def xfillet(sol, xs, r, tag):
    ed = [e for e in sol.edges() if all(abs(e.position_at(t).X - xx) < 1e-3 for t in (0.0, 0.5, 1.0) for xx in [e.position_at(0.0).X]) and
          any(abs(e.position_at(0.0).X - xx) < 1e-3 for xx in xs)]
    return safe_fillet(sol, ed, r, tag)

parts = []
FIX = {}

def mesh_of(solid, tol=0.02):
    """tessellate; if the mesh is not closed, retry with other tolerances and vertex merges (OCC can leave hairline gaps on complex booleans)"""
    tmp = os.path.join(OUT, "_tmp.stl")
    best = None
    for t_, dg in ((tol, 4), (tol, 3), (0.05, 4), (0.05, 3)):
        export_stl(solid, tmp, tolerance=t_, angular_tolerance=0.15)
        m = trimesh.load(tmp, process=True)
        m.update_faces(m.nondegenerate_faces(height=1e-6)); m.merge_vertices(digits_vertex=dg); m.remove_unreferenced_vertices()
        if m.is_watertight:
            try:
                M_ = m3.Manifold(m3.Mesh(vert_properties=np.asarray(m.vertices, np.float32), tri_verts=np.asarray(m.faces, np.uint32)))
                if M_.status() == m3.Error.NoError:
                    if (t_, dg) != (tol, 4): print("    mesh closed with tol %g, digits %d" % (t_, dg))
                    return m
            except Exception:
                pass
        best = best or m
    print("    WARNING mesh not closed")
    return best

def _extra(sgn, joint, mass_g, material, explode, print_dir):
    e = {}
    if sgn is not None: e["sgn"] = sgn
    if joint is not None: e["joint"] = joint
    if mass_g is not None: e["mass_g"] = mass_g
    if material is not None: e["material"] = material
    if explode is not None: e["explode"] = [float(v) for v in explode]
    if print_dir is not None: e["print_dir"] = print_dir
    return e

def add(name, solid, group, color, pos=(0, 0, 0), axis=None, deg=(0, 0), note="", printable=True, parent=None,
        orient=None, step=True, tol=0.02, sgn=None, joint=None, mass_g=None, material=None, explode=None, print_dir=None):
    ex = _extra(sgn, joint, mass_g, material, explode, print_dir)
    if isinstance(solid, trimesh.Trimesh):
        m = solid.copy()
        m.export(os.path.join(OUT, name + ".stl"))
        if step and printable and DO_STEP:
            from meshstep import mesh_to_solid
            export_step(mesh_to_solid(m), os.path.join(OUT, name + ".step"))
        np.savez_compressed(os.path.join(OUT, name + ".npz"), v=m.vertices, f=m.faces)
        e3 = m.bounding_box.extents
        parts.append(dict(name=name, file=name + ".stl", group=group, color=color, pos=[float(v) for v in pos], axis=axis,
                          deg=list(deg), note=note, parent=parent, printable=printable, orient=orient,
                          dims=[round(float(e), 1) for e in e3], volume_cm3=round(float(m.volume) / 1000, 2),
                          watertight=bool(m.is_watertight), nsolids=len(m.split(only_watertight=False)), **ex))
        FIX[name] = m
        print(f"{name:20s} {np.round(e3,1)} vol {m.volume/1000:6.2f} cm3 wt={m.is_watertight} bodies={len(m.split(only_watertight=False))} (mesh) t={time.time()-T0:.0f}s", flush=True)
        return
    if isinstance(solid, (list, tuple)):
        solid = Compound(children=list(solid))
    if hasattr(solid, "solids") and len(solid.solids()) > 1 and printable:
        print(f"  WARNING {name}: {len(solid.solids())} separate solids")
        for so in solid.solids():
            bb = so.bounding_box(); print(f"     vol {so.volume:9.2f}  x {bb.min.X:6.1f}..{bb.max.X:6.1f} y {bb.min.Y:6.1f}..{bb.max.Y:6.1f} z {bb.min.Z:6.1f}..{bb.max.Z:6.1f}")
    m = mesh_of(solid, tol)
    if not m.is_watertight:
        try:
            s2 = solid.clean().fix()
            m2 = mesh_of(s2, tol)
            if m2.is_watertight:
                solid, m = s2, m2; print("    closed after clean/fix")
        except Exception as e:
            print("    clean/fix failed", str(e)[:60])
    if not m.is_watertight:
        trimesh.repair.fill_holes(m); trimesh.repair.fix_normals(m)
    m.export(os.path.join(OUT, name + ".stl"))
    if step and printable and DO_STEP:
        export_step(solid, os.path.join(OUT, name + ".step"))
    np.savez_compressed(os.path.join(OUT, name + ".npz"), v=m.vertices, f=m.faces)
    e3 = m.bounding_box.extents
    parts.append(dict(name=name, file=name + ".stl", group=group, color=color, pos=[float(v) for v in pos], axis=axis,
                      deg=list(deg), note=note, parent=parent, printable=printable, orient=orient,
                      dims=[round(float(e), 1) for e in e3], volume_cm3=round(float(solid.volume) / 1000, 2),
                      watertight=bool(m.is_watertight), nsolids=len(solid.solids()) if hasattr(solid, "solids") else 1, **ex))
    FIX[name] = solid
    print(f"{name:20s} {np.round(e3,1)} vol {solid.volume/1000:6.2f} cm3 wt={m.is_watertight} solids={len(solid.solids())} t={time.time()-T0:.0f}s", flush=True)

def prism_xz(pts, y0, y1):
    face = Plane.XZ * Polygon(*[(x, z) for x, z in pts], align=None)
    sol = extrude(face, amount=y1 - y0)
    return Pos(0, y0 - sol.bounding_box().min.Y, 0) * sol

def poly_prism(g, y0, y1):
    gs = getattr(g, "geoms", [g]); out = None
    for p in gs:
        if p.area < 0.5: continue
        p = p.simplify(0.02)
        sol = prism_xz(list(p.exterior.coords)[:-1], y0, y1)
        for h in p.interiors:
            sol = sol - prism_xz(list(h.coords)[:-1], y0 - 1, y1 + 1)
        out = sol if out is None else out + sol
    return out

def prism_yz(pts, x0, x1):
    face = Plane.YZ * Polygon(*pts, align=None)
    sol = extrude(face, amount=x1 - x0)
    return Pos(x0 - sol.bounding_box().min.X, 0, 0) * sol

NOSE_K = (R - P["NOSE_R0"]) / P["NOSE_L"]
def nose_ri(x):
    return P["NOSE_R0"] - W * 1.12 + NOSE_K * x

def env42(x0, x1):
    return cylx(2 * R, x1 - x0, x0)

# ---- augers (trimesh + manifold), v33/v35 with a blunt end (v36)
from trimesh.creation import cylinder as tcyl
from trimesh.transformations import rotation_matrix as RM, translation_matrix as TM
def tU(ms): return trimesh.boolean.union(ms, engine="manifold")
def tD(a, bs): return trimesh.boolean.difference([a] + list(bs), engine="manifold")
def tcylx(d, l, x0, y=0, z=0, n=96):
    c = tcyl(radius=d / 2, height=l, sections=n); c.apply_transform(RM(math.pi / 2, [0, 1, 0])); c.apply_transform(TM([x0 + l / 2, y, z])); return c
import manifold3d as m3
def m3_of(tm): return m3.Manifold(m3.Mesh(vert_properties=np.asarray(tm.vertices, np.float32), tri_verts=np.asarray(tm.faces, np.uint32)))
def tm_of(man):
    me = man.to_mesh(); v = np.asarray(me.vert_properties)[:, :3]; t = np.asarray(me.tri_verts)
    mf, mt = np.asarray(me.merge_from_vert, np.int64), np.asarray(me.merge_to_vert, np.int64)
    if len(mf): rm = np.arange(len(v)); rm[mf] = mt; t = rm[t]
    m = trimesh.Trimesh(v, t, process=False); m.remove_unreferenced_vertices(); return m
def fillet_pts(p0, p1, p2, rad, n=12):
    p0, p1, p2 = (np.array(q, float) for q in (p0, p1, p2))
    u = (p0 - p1) / np.linalg.norm(p0 - p1); v = (p2 - p1) / np.linalg.norm(p2 - p1)
    a = math.acos(max(-1.0, min(1.0, float(u @ v)))) / 2
    if a > math.pi / 2 - 1e-3: return [tuple(p1)]
    t = rad / math.tan(a); t1, t2 = p1 + u * t, p1 + v * t
    b = (u + v) / np.linalg.norm(u + v); c = p1 + b * rad / math.sin(a)
    a1, a2 = math.atan2(*(t1 - c)[::-1]), math.atan2(*(t2 - c)[::-1])
    da = (a2 - a1 + math.pi) % (2 * math.pi) - math.pi
    return [tuple(c + rad * np.array([math.cos(a1 + da * k / n), math.sin(a1 + da * k / n)])) for k in range(n + 1)]
def round_poly(pts, radii):
    out = []
    for i, p in enumerate(pts):
        if i in radii and 0 < i < len(pts) - 1: out += fillet_pts(pts[i - 1], p, pts[i + 1], radii[i])
        else: out.append(tuple(p))
    return out
def revolve(pts, segs=144):
    cs = m3.CrossSection([pts])
    if cs.area() < 0: cs = m3.CrossSection([pts[::-1]])
    return m3.Manifold.revolve(cs, segs)
def buttress_flight(z0, z1, pitch, r_body, r_out, load_deg=45.0, lead_deg=30.0, land=0.6, lefthand=False, steps_per_turn=128, embed=0.4, fade=0.25, nroot=6):
    turns = (z1 - z0) / pitch; n = max(8, int(turns * steps_per_turn))
    tl, tc = math.tan(math.radians(load_deg)), math.tan(math.radians(lead_deg)); rings = []
    for i in range(n + 1):
        t = i / n; th = 2 * math.pi * turns * t * (-1 if lefthand else 1); zc = z0 + (z1 - z0) * t
        rc = r_body(zc) - embed; f = min(1.0, turns * t / fade, turns * (1 - t) / fade)
        ro = rc + 0.3 + max(0.0, r_out(zc) - rc - 0.3) * f; d = ro - rc
        za, zb = zc - land / 2 - d * tl, zc + land / 2 + d * tc
        ra, rb = min(r_body(za) - embed, ro - 0.25), min(r_body(zb) - embed, ro - 0.25)
        c, s_ = math.cos(th), math.sin(th)
        root = [(min(r_body(z_) - embed, ro - 0.25), z_) for z_ in np.linspace(zb, za, nroot + 2)[1:-1]]
        rings.append([(r * c, r * s_, z) for r, z in [(ra, za), (ro, zc - land / 2), (ro, zc + land / 2), (rb, zb)] + root])
    q = 4 + nroot; V = np.array([p for ring in rings for p in ring], float); F = []
    for i in range(n):
        a_, b_ = q * i, q * (i + 1)
        for k in range(q):
            k2 = (k + 1) % q; F += [[a_ + k, b_ + k, b_ + k2], [a_ + k, b_ + k2, a_ + k2]]
    e = q * n
    for k in range(1, q - 1): F += [[0, k + 1, k], [e, e + k, e + k + 1]]
    tm = trimesh.Trimesh(V, np.array(F), process=True); trimesh.repair.fix_winding(tm); trimesh.repair.fix_normals(tm)
    if tm.volume < 0: tm.invert()
    assert tm.is_watertight and tm.is_winding_consistent, "flight mesh not closed"
    return m3_of(tm)
Z2X = RM(math.pi / 2, [0, 1, 0])

# ================================================================== DRILL ARM + AUGER layout (local frame: pivot at origin, pod along +x)
HH = 12.8
Y_C = P["DRILL_PIV_Y"]
POD_FACE = P["HEAD_IN"]
HEAD_YL = (POD_FACE - Y_C, 3.0)
CORE_D = HUB_D
ASH_X0, ASH_X1 = 7.0, 8.5
S0 = ASH_X1 + 0.2
BW1 = ASH_X1 + 1.5
MB = BW1 + P["DTERM"]
GB0 = MB + P["MOTOR_L"] - P["MOTOR_GB_L"]
XS = MB + P["MOTOR_L"]
SHAFT_END = XS + P["DSHAFT_L"]
BUSH_X1 = GB0 - 0.3; BUSH_D = P["SLEEVE_BORE"] - 0.5
R_BORE = P["SLEEVE_BORE"] / 2
X_ROOF0 = XS + 0.3
HEX_R = (P["NUT_AF"] + 0.35) / math.sqrt(3)
X_NA = (X_ROOF0 + R_BORE - HEX_R, X_ROOF0 + R_BORE - HEX_R + P["NUT_T"] + 0.2)
XE0 = XS + 1.0
XR = XE0 + P["D_NECK"]
SPINE_END = SHAFT_END + 0.5
_rc1, _rs = P["D_CORE1"] / 2, P["D_SPINE_BORE"] / 2 + P["D_SPINE_WALL"]
XT0 = SPINE_END - (_rc1 - _rs) / (_rc1 - 0.3) * P["D_TAPER"]       # v35 taper start (kept: same length and flights)
TIP = XT0 + P["D_TAPER"]
XC0 = TIP - P["D_TAPER_F"]
P["AUGER_L"] = round(TIP - S0, 2)
P.update(POD_XS=XS, POD_S0=S0, POD_TIP=round(TIP, 2), HUB_D=HUB_D, SHAFT_END=SHAFT_END, D_HOLD=[round(XR, 2), round(XC0, 2)])
CAP_Y0, CAP_Y1 = P["CAP_Y"]
CPL_OUT = CAP_Y0 + 1.8                                     # coupler outer end (|y|), in the cap's blind bore

def horn_profile_2d(with_horn=True):
    """arm head profile in the pod's local x-z plane (shapely): head circle, neck to the shoulder, the fold lug and (inner band) the keel horn;
    concave corners rounded r 1.5, convex r 1.0"""
    from shapely.geometry import Point, Polygon as SP, box as sbox
    from shapely.ops import unary_union
    g = [Point(0, 0).buffer(HH / 2, 128), sbox(0.0, -HH / 2, ASH_X1, HH / 2)]
    a0, a1 = [math.radians(a) for a in P["FLUG_A"]]
    g.append(SP([(0, 0)] + [(P["FLUG_R"] * math.cos(a), P["FLUG_R"] * math.sin(a)) for a in np.linspace(a0, a1, 24)]))
    if with_horn:
        af = math.radians(P["HORN_RAY"] + P["DEPLOY_DEG"]); u = np.array([math.cos(af), math.sin(af)])
        rh = P["HORN_R"]; ae = -math.acos(P["HORN_XA"] / rh)
        arc = [(rh * math.cos(a), rh * math.sin(a)) for a in np.linspace(af - 2 * math.pi, ae, 16)]
        g.append(SP([tuple(2.0 * u)] + arc + [(P["HORN_XA"], -8.0), (2.5, -5.5)]))
    s = unary_union(g)
    s = s.buffer(1.5, 32).buffer(-1.5, 32)       # concave corners r 1.5
    s = s.buffer(-1.0, 32).buffer(1.0, 32)       # convex corners r 1.0
    return s

def D_bore_tear(d, y0, y1):
    r = d / 2; a = r / math.sqrt(2)
    sk = Circle(r) + Polygon((a, -a), (a, a), (r * math.sqrt(2), 0), align=None)
    sol = Pos(0, y1, 0) * extrude(Plane.XZ * sk, amount=y1 - y0)
    return sol - bx(-5, 5, y0 - 1, y1 + 1, r - 0.6, 5)

def build_arm(side):
    """Drill arm (PPA-CF, printed on its side: the swing plane is the layer plane): round head on the Ø7 D coupler between the frame's
    rail journal and the bolt-on cap, a fold lug (fold stop) and, on the inner 5.55 mm, the keel HORN (deploy stop, radial face about
    11 to 18.5 from the pivot), short neck with the motor-lead channel, thrust shoulder for the auger hub, bushing that holds the drill
    gearmotor by its can"""
    y0, y1 = HEAD_YL
    yh1 = y0 + (P["HORN_Y1"] - POD_FACE)                     # horn band local y y0..yh1
    from shapely.geometry import box as sbox
    full = horn_profile_2d(False) & sbox(-30, -30, ASH_X1, 30)
    hornp = horn_profile_2d(True) & sbox(-30, -30, ASH_X1, 30)
    hn = poly_prism(full, yh1 - 0.01, y1) + poly_prism(hornp, y0, yh1)
    hn = yfillet(hn, (y0, y1), 0.8, "arm faces")
    shoulder = cylx(CORE_D, ASH_X1 - ASH_X0, ASH_X0)
    under = Solid.make_cone(BUSH_D / 2, CORE_D / 2, (CORE_D - BUSH_D) / 2, Plane.YZ.offset(ASH_X0 - (CORE_D - BUSH_D) / 2))
    bush = cylx(BUSH_D, BUSH_X1 - ASH_X1 + 0.01, ASH_X1 - 0.01)
    keel = bx(ASH_X1 - 0.2, BUSH_X1, -0.9, 0.9, -BUSH_D / 2 - 0.5, -BUSH_D / 2 + 1.2) & cylx(BUSH_D + 0.6, 40, ASH_X1 - 1)   # print keel (45 deg underside)
    arm = hn + under + shoulder + bush
    can_hole = cylx(P["MOTOR_W"] + 2 * CLR, BUSH_X1 - BW1 + 1, BW1) & bx(BW1 - 1, BUSH_X1 + 2, -P["MOTOR_H"] / 2 - CLR, P["MOTOR_H"] / 2 + CLR, -10, 10)
    cuts = [D_bore_tear(P["CPL_D"] + 0.05, y0 - 1, y1 + 1), can_hole, cylx(4.5, BW1 - 2.0 + 0.5, 2.0, y=0, z=2.5), cylz(4.5, 10, 2.5, x=3.5, y=0)]
    for c in cuts:
        arm = arm - c
    if side < 0:
        arm = arm.mirror(Plane.XZ)
    return arm

# ================================================================== RIGHTING LEG (v35 code; the pad is now on the tail end)
HZ = LZ
def z_top(y):
    return math.sqrt(max(R * R - y * y, 0.0)) - HZ
U0, U1, UX = P["LEG_U0"], P["LEG_U1"], P["LEG_UX"]
LEG_PX0, LEG_PX1 = P["PAD_X0"] - LX, P["PAD_X1"] - LX
def leg_under(x):
    return U0 if x <= UX else (U1 if x >= UX + 13.0 else U0 + (U1 - U0) * (1 - math.cos(math.pi * (x - UX) / 13.0)) / 2)
BR_X0, BR_X1 = 8.0, 21.0
CH_X0, CH_X1, CH_U, CH_HW = P["LEG_CH"]
def ch_under(x):
    if x < CH_X0 - 0.01 or x > CH_X1 + 2.0: return None
    return CH_U if x <= CH_X1 else CH_U + (U0 - CH_U) * (x - CH_X1) / 2.0
def leg_under_g(x):
    c = ch_under(x)
    return leg_under(x) if c is None else max(leg_under(x), c)
TINE_C = (11.0, 3.0, 3.0)
def section_yz(y0, y1, zb, n=24, zt_off=0.0, grow=0.0):
    ys = np.linspace(y0 - grow, y1 + grow, n)
    return [(y0 - grow, zb - grow), (y1 + grow, zb - grow)] + [(yy, z_top(min(abs(yy), R - 0.5)) + zt_off + grow) for yy in ys[::-1]]
def prism_x(pts_yz, x0, x1):
    face = Plane.YZ * Polygon(*pts_yz, align=None)
    sol = extrude(face, amount=x1 - x0)
    bb = sol.bounding_box()
    return Pos(x0 - bb.min.X, 0, 0) * sol
def blade_hw(x):
    h0, h1, hp = P["LEG_W"] / 2, P["LEG_W_TIP"] / 2, P["LEG_FLARE"] / 2
    xa, xb, xc = 30.0, LEG_PX0 - 14.0, LEG_PX0 + 0.6
    if x <= xa: return h0
    if x <= xb: return h0 + (h1 - h0) * (1 - math.cos(math.pi * (x - xa) / (xb - xa))) / 2
    return h1 + (hp - h1) * (1 - math.cos(math.pi * min(1.0, (x - xb) / (xc - xb)))) / 2
def blade_plan(off, x0, x1, n=80):
    xs = np.linspace(x0, x1, n)
    pts = [(x, -(blade_hw(x) + off)) for x in xs] + [(x, blade_hw(x) + off) for x in xs[::-1]]
    return extrude(Plane.XY.offset(-30) * Polygon(*pts, align=None), amount=60)
def plan_pts(bw, hw):
    out = [(BR_X0 - 0.5, -bw), (13.0, -bw)]
    n = 16
    for k in range(1, n + 1):
        t = k / n; xx = 13.0 + (BR_X1 - 13.0) * t; yy = bw + (hw - bw) * (1 - math.cos(math.pi * t)) / 2
        out.append((xx, -yy))
    out += [(BR_X1 + 8.0, -hw), (BR_X1 + 8.0, hw)]
    for k in range(n, 0, -1):
        t = k / n; xx = 13.0 + (BR_X1 - 13.0) * t; yy = bw + (hw - bw) * (1 - math.cos(math.pi * t)) / 2
        out.append((xx, yy))
    out += [(13.0, bw), (BR_X0 - 0.5, bw)]
    return out
def D_bore_y(d, y0, y1, flat=None):
    c = cyly(d, y1 - y0, y0)
    return c - bx(-d, d, y0 - 1, y1 + 1, d / 2 - 0.5 if flat is None else flat, d)
def build_leg():
    hw = P["LEG_W"] / 2
    blade = prism_x(section_yz(-P["LEG_FLARE"] / 2 - 0.5, P["LEG_FLARE"] / 2 + 0.5, U0), BR_X0, LEG_PX0 + 0.6) & blade_plan(0.0, BR_X0 - 1, LEG_PX0 + 0.6)
    pts = [(UX + 13.0 * k / 12, leg_under(UX + 13.0 * k / 12)) for k in range(13)]
    rise = prism_xz([(UX - 0.01, U0 - 3)] + pts + [(LEG_PX0 + 2, U1), (LEG_PX0 + 2, U0 - 3)], -P["LEG_FLARE"] / 2 - 1, P["LEG_FLARE"] / 2 + 1)
    blade = blade - rise
    ch_pts = [(x_, leg_under(x_) - 1.0) for x_ in np.linspace(24.0, 112.0, 45)] + [(112.0, z_top(0) - 1.3), (24.0, z_top(0) - 1.3)]
    chan = prism_xz(ch_pts, -hw, hw) & blade_plan(-1.5, 20.0, 116.0)
    chan = safe_fillet(chan, [e for e in chan.edges().filter_by(Axis.Y)], 0.8, "channel ends")
    blade = blade - chan
    bw = P["CH_Y1"]
    brs = prism_x(section_yz(-bw, bw, U0), BR_X0, BR_X1 + 7.0)
    plan_sol = extrude(Plane.XY.offset(-5) * Polygon(*plan_pts(bw, hw), align=None), amount=20)
    body = blade + (brs & plan_sol)
    chn = prism_xz([(CH_X0 - 1.0, U0 - 6), (CH_X0 - 1.0, CH_U), (CH_X1, CH_U), (CH_X1 + 2.0, U0), (CH_X1 + 2.0, U0 - 6)], -CH_HW, CH_HW)
    body = body - chn
    body = body - cyly(2 * P["LEG_RB"], 2 * P["PK_Y0"] + 0.2, -P["PK_Y0"] - 0.1)
    for s in (1, -1):
        ya, yb = sorted((s * P["CH_Y0"], s * P["CH_Y1"]))
        ch = cyly(2 * P["LEG_CHEEK_R"], yb - ya, ya)
        tine = arc_prism([(0.0, 0.0, P["LEG_CHEEK_R"]), TINE_C], ya, yb)
        body = body + yfillet(ch + tine, (ya, yb), 0.6, "cheek faces")
    pa = math.radians(P["PAD_DEG"])
    arc = (cylx(2 * R - 0.04, LEG_PX1 - LEG_PX0, LEG_PX0, z=-HZ) - cylx(2 * (R - P["PAD_T"]), LEG_PX1 - LEG_PX0 + 2, LEG_PX0 - 1, z=-HZ))
    wedge = prism_x([(0, -HZ), (-30 * math.sin(pa), -HZ + 30 * math.cos(pa)), (0, -HZ + 30), (30 * math.sin(pa), -HZ + 30 * math.cos(pa))], LEG_PX0 - 1, LEG_PX1 + 1)
    pad = arc & wedge
    pad = safe_fillet(pad, pad.edges(), 0.9, "pad edges")
    body = body + pad
    for s in (1, -1):
        ya, yb = sorted((s * P["CH_Y0"], s * P["CH_Y1"]))
        body = body - D_bore_y(P["LEG_CPL_D"] + 0.05, ya - 1, yb + 1)
    return body
def leg_profile_xz(kind, grow=0.0):
    from shapely.geometry import Point, Polygon as SP
    from shapely.ops import unary_union
    if kind == "tine":
        g = unary_union([Point(0, 0).buffer(P["LEG_CHEEK_R"], 128), Point(TINE_C[0], TINE_C[1]).buffer(TINE_C[2], 64)]).convex_hull
    elif kind == "bridge_centre":
        g = SP([(BR_X0 - 0.5, U0), (BR_X1 + 8.0, U0), (BR_X1 + 8.0, z_top(0) + 0.15), (BR_X0 - 0.5, z_top(0) + 0.15)]) - Point(0, 0).buffer(P["LEG_RB"], 256)
    elif kind == "bridge_ch":
        g = SP([(BR_X0 - 0.5, U0), (CH_X0 + 0.5, U0), (CH_X0 + 0.5, CH_U), (CH_X1, CH_U), (CH_X1 + 2.0, U0), (BR_X1 + 8.0, U0), (BR_X1 + 8.0, z_top(0) + 0.05),
                (BR_X0 - 0.5, z_top(0) + 0.05)]) - Point(0, 0).buffer(P["LEG_RB"], 256)
    elif kind == "bridge_outer":
        g = SP([(BR_X0 - 0.5, U0), (BR_X1 + 8.0, U0), (BR_X1 + 8.0, z_top(P["LEG_W"] / 2 - 0.2) + 0.05), (BR_X0 - 0.5, z_top(P["LEG_W"] / 2 - 0.2) + 0.05)]) - Point(0, 0).buffer(P["LEG_RB"], 256)
    else:
        g = SP([(BR_X0 - 0.5, U0), (BR_X1 + 8.0, U0), (BR_X1 + 8.0, z_top(0) + 0.05), (BR_X0 - 0.5, z_top(0) + 0.05)]) - Point(0, 0).buffer(P["LEG_RB"], 256)
    return g.buffer(grow, 32) if grow else g
def swept_xz(g, a0, a1, step=1.0):
    from shapely.ops import unary_union
    from shapely import affinity
    angs = list(np.arange(a0, a1 - 1e-6, step)) + [a1]
    return unary_union([affinity.rotate(g, a, origin=(0, 0)) for a in angs])
def place_leg(s, deg):
    return Pos(LX, 0, LZ) * (Rot(0, -deg, 0) * s)
print("leg ...", flush=True)
LEG_BODY = build_leg()

KN_X = (LX - P["N20_BOXH"] / 2 - 0.2, LX + P["N20_BOXH"] / 2 + 0.2)
KN_Y = P["N20_BOXW"] / 2 + 0.2
KN_YC = P["N20_CAN"][0] / 2 + 0.2
KN_TOP = LZ + P["N20_BOX"] / 2 + 0.2
def leg_cuts(grow):
    """v35: solids the leg needs out of the body (pockets, bridge sweep, groove, far-rest flute, pad recess), grown by `grow`"""
    from shapely import affinity
    a0, a1 = -2.0, P["LEG_DEG"] + P["LEG_REST_DEG"]
    out = []
    tine = affinity.translate(swept_xz(leg_profile_xz("tine"), a0, a1), LX, LZ).buffer(0.25 + grow, 32)
    for s in (1, -1):
        out.append(poly_prism(tine, *sorted((s * (P["PK_Y0"] - grow), s * (P["PK_Y1"] + grow)))))
    brg = affinity.translate(swept_xz(leg_profile_xz("bridge"), 0.0, 120.0), LX, LZ).buffer(0.25 + grow, 32)
    brc = affinity.translate(swept_xz(leg_profile_xz("bridge_ch"), 0.0, 120.0), LX, LZ).buffer(0.25 + grow, 32)
    yc_ = CH_HW - 0.3 + grow
    out.append(poly_prism(brc, -yc_, yc_))
    for s_ in (1, -1):
        out.append(poly_prism(brg, *sorted((s_ * (CH_HW - 0.5), s_ * (P["PK_Y1"] + grow)))))
    bro = affinity.translate(swept_xz(leg_profile_xz("bridge_outer"), 115.0, a1), LX, LZ).buffer(0.25 + grow, 32)
    for s_ in (1, -1):
        out.append(poly_prism(bro, *sorted((s_ * max(P["LEG_W"] / 2 - 0.37 - grow, 0.3), s_ * (P["PK_Y1"] + grow)))))
    brc = affinity.translate(swept_xz(leg_profile_xz("bridge_centre"), 115.0, a1), LX, LZ).buffer(0.25 + grow, 32)
    out.append(poly_prism(brc, -P["LEG_W"] / 2 - 0.15 - grow, P["LEG_W"] / 2 + 0.15 + grow))
    xs = np.linspace(LX + BR_X1, P["PAD_X0"] + 1.0, 70)
    g_pts = [(x, LZ + leg_under_g(x - LX) - 0.15 - grow) for x in xs] + [(xs[-1], 30), (xs[0], 30)]
    out.append(prism_xz(g_pts, -P["LEG_FLARE"] / 2 - 2 - grow, P["LEG_FLARE"] / 2 + 2 + grow) & (Pos(LX, 0, LZ) * blade_plan(0.3 + grow, BR_X1 - 2, LEG_PX0 + 1.5)))
    hw = P["LEG_W"] / 2
    fl = prism_x(section_yz(-hw, hw, U0, grow=0.25 + grow), BR_X1 + 7.0, 60.0)
    out.append(place_leg(fl, a1))
    pa = math.radians(P["PAD_DEG"] + 1.0) + grow / R
    arc = cylx(2 * R + 2, LEG_PX1 - LEG_PX0 + 0.5 + 2 * grow, P["PAD_X0"] - 0.25 - grow) - cylx(2 * (R - P["PAD_T"] - 0.25 - grow), 40, P["PAD_X0"] - 5)
    wedge = prism_x([(0, 0), (-40 * math.sin(pa), 40 * math.cos(pa)), (0, 40), (40 * math.sin(pa), 40 * math.cos(pa))], P["PAD_X0"] - 3, P["PAD_X1"] + 3)
    out.append(arc & wedge)
    return out

def union_all(ss):
    out = None
    for s in ss:
        out = s if out is None else out + s
    return out

print("leg cuts ...", flush=True)
LEGCUT = leg_cuts(0.0)
_lf = leg_cuts(1.0)
LEGFILL = union_all(_lf[:-1]) & cylx(2 * R - 0.02, L - X_NOSE - 2, X_NOSE + 0.5)     # pocket walls, groove floor, knuckle roof
PADFILL = _lf[-1] & cylx(2 * R - 0.02, L - X_NOSE - 2, X_NOSE + 0.5)                   # floor of the pad recess (tail)
RIN = R - P["COVER_T"] - 0.1                                                           # the frame stays inside r 19.9 under the covers

# ================================================================== the arm sweep (carves the frame's lobes and front block: deploy and fold stops)
def arm_carve(sg):
    """the arm head (+horn, fold lug, neck) swept from folded to DEPLOY_DEG, grown HORN_GAP, as two y bands (horn band, outer band)"""
    from shapely import affinity
    from shapely.ops import unary_union
    from shapely.geometry import box as sbox
    out = []
    for horn, ya, yb in ((True, WY - 0.15, P["HORN_Y1"] + 0.2), (False, P["HORN_Y1"] + 0.19, CAP_Y0 + 0.5)):
        prof = horn_profile_2d(horn) | sbox(S0, -HUB_D / 2, S0 + 8.0, HUB_D / 2) | sbox(ASH_X0 - 1.2, -CORE_D / 2, ASH_X1, CORE_D / 2)
        sw = unary_union([affinity.rotate(prof, -a, origin=(0, 0)) for a in np.arange(0.0, P["DEPLOY_DEG"] + 0.01, 0.5)])
        sw = affinity.translate(sw.buffer(P["HORN_GAP"], 32), DX, DZ)
        out.append(poly_prism(sw, *sorted((sg * ya, sg * yb))))
    return out[0] + out[1]

# ================================================================== FRAME (PPA-CF, printed belly-down on the keel flat z -20: layers in x-y)
def stadium(x0, x1, r_in, ext=0.0):
    """the waist section between the rails (|y| <= WY) as a prism along x, clipped to r <= r_in"""
    return bx(x0, x1, -WY - ext, WY + ext, -30, 30) & cylx(2 * r_in, x1 - x0 + 2, x0 - 1)

def keel_section(x0, x1, w=P["KEEL_W"]):
    """keel: a flat strip under the cells (|y| <= w, z KZ..KZ+1.15), the print bed face; the saddles and bulkheads tie it to the rails"""
    return bx(x0, x1, -w, w, KZ, KZ + 1.15) & cylx(2 * RIN, x1 - x0 + 2, x0 - 1)

def build_frame():
    lip_y, lip_z0, lip_z1 = P["LIP"]
    # --- rails (flat side plates), from the front block to the tail plate, clipped to the covers' inner surface (r 20)
    rails = None
    for s in (1, -1):
        r_ = bx(X_NOSE + 1.0, X_TP, s * RY, s * WY, -20.0, 20.0) & cylx(2 * RIN, L, 0)
        lip = bx(X_TC + 4.0, X_TP - 0.5, s * lip_y, s * RY + s * 0.01, lip_z0, lip_z1) + bx(X_NOSE + 1.0, X_TP - 0.5, s * lip_y, s * RY + s * 0.01, -lip_z1, -lip_z0)
        rails = (r_ + lip) if rails is None else rails + r_ + lip
    keel = keel_section(X_NOSE + 1.0, X_TP)
    body = rails + keel
    for s in (1, -1):
        body = body + (bx(X_FB - 1.0, X_TC - 3.0, s * RY, s * WY, 0.0, 30) & env42(X_FB - 1.0, X_TC - 3.0))
        for xa, xb in ((X_FB - 3.2, DX - 2.0), (DX + 2.0, X_TC - 3.0)):
            body = body + bx(xa, xb, s * 10.6, s * (RY + 0.01), LID_Z - 2.6, LID_Z - 1.2)              # ledges the lid rests on
    # --- front block: the Ø42 section x 20..44 above the split (upper skin + leg structure) and the lower cheeks outside the rails
    up = (env42(X_NOSE, X_FB) - cylx(2 * RB, X_FB - X_NOSE - 1.5 + 1, X_NOSE + 1.5)) & bx(X_NOSE, X_FB, -30, 30, 0.0, 30)
    cheeks = None
    for s in (1, -1):
        c_ = (env42(X_NOSE, X_FB) - cylx(2 * RB, X_FB - X_NOSE + 2, X_NOSE - 1)) & bx(X_NOSE, X_FB, s * RY, s * 30, -30, 0.01)
        cheeks = c_ if cheeks is None else cheeks + c_
    bulk = env42(X_NOSE, X_NOSE + 1.5)                                                   # nose bulkhead (its rim is the belly cover's front stop)
    spig = Solid.make_cone(nose_ri(15.0) - 0.12, nose_ri(X_NOSE) - 0.12, X_NOSE - 15.0 + 0.01, Plane.YZ.offset(15.0)) - \
        Solid.make_cone(nose_ri(15.0) - 1.66, nose_ri(X_NOSE) - 1.66, X_NOSE - 15.0 + 0.2, Plane.YZ.offset(14.9))
    bulk = bulk + spig                                                                     # conical seat for the TPU nose
    body = body + up + cheeks + bulk
    # leg fill (pocket walls, groove floor, knuckle roof) inside the front block, the knuckle blister
    body = body + (LEGFILL & bx(X_NOSE + 1.0, X_FB, -30, 30, -30, 30))
    blister = bx(KN_X[0] - 0.6, KN_X[1] + 0.6, -KN_Y - 0.6, KN_Y + 0.6, LZ, KN_TOP + 0.6)
    blister = safe_fillet(blister, [e for e in blister.edges() if e.center().Z > KN_TOP], 1.6, "blister")
    body = body + blister
    # leg N20 well walls (the knuckle walls carry the coupler bores; the carrier closes the bottom)
    for s in (1, -1):
        body = body + bx(LX - 6.4, LX + 6.4, s * (KN_YC + 0.01), s * (P["PK_Y0"] + 0.01), LZ - 7.0, LZ + 6.5)
    # camera tube (front of the frame, inside the TPU nose) and the putty floor
    cw, ch = P["CAM_W"] + 2 * CLR, P["CAM_H"] + 2 * CLR
    tube = rrect_x(cw + 2 * 1.2, ch + 2 * 1.2, X_NOSE + 1.5 - 9.5, 9.5, z=P["CAM_Z"], r=1.5)
    body = body + tube
    # --- lobes (deploy-stop body forward of each arm head, cap seat, fold stop), both sides
    for s in (1, -1):
        up_l = arc_prism([(36.8, 9.5, 6.8), (42.0, 13.8, 2.6), (42.0, 4.0, 2.2)], *sorted((s * (WY - 0.5), s * CAP_Y0)))
        up_l = yfillet(up_l, (s * CAP_Y0,), 1.2, "lobe face")
        lo_l = arc_prism([(39.0, -2.0, 6.6), (43.0, 3.0, 0.8), (36.0, 5.0, 2.0)], *sorted((s * (WY - 0.5), s * (P["HORN_Y1"] + 0.8))))
        lo_l = yfillet(lo_l, (s * (P["HORN_Y1"] + 0.8),), 1.0, "lower lobe face")
        lob = (up_l + lo_l) & bx(X_NOSE, X_FB - 0.7, -40, 40, -30, 30) & (cylx(2 * R, 40, 20) + bx(0, 60, -40, 40, -1.0, 30))
        body = body + lob
    # --- deploy N20 cradle (box rests on the front / back walls), U-slot journals each side, webs to the rails
    dcz = DZ - P["N20_BOX"] / 2
    dc = bx(*X_DCR, -7.4, 7.4, KZ + 1.0, dcz - 0.2) - bx(DX - 5.2, DX + 5.2, -6.2, 6.2, -30, 20)
    for s in (1, -1):
        ring = cyly(2 * 5.6, RY - 6.25 + 0.01, *[6.25 if s > 0 else -RY - 0.01], x=DX, z=DZ) & bx(0, 100, -20, 20, -30, P["HOOK"][3] - 0.2)
        web = bx(DX - 5.6, DX + 5.6, s * 6.25, s * (RY + 0.01), dcz - 0.2, DZ)
        dc = dc + ring + web
    body = body + dc
    # --- contact bulkheads (springs front, plates rear) and the cell saddles
    for xa, xb in (X_D1B, X_D2):
        body = body + (bx(xa, xb, -RY, RY, KZ, DECK1 - 1.2) & cylx(2 * RIN, 10, xa - 1))
    cz = P["CELL_Z"]; sr = P["CELL_D"] / 2 + 0.27
    for i_, xs_ in enumerate(RING_XS):
        sad = (prism_yz([(-RY, KZ), (RY, KZ), (RY, cz + 1.2), (-RY, cz + 1.2)], xs_, xs_ + 2.4) & cylx(2 * RIN, 4, xs_ - 1)) - (cylx(2 * sr, 4, xs_ - 1, z=cz) & bx(0, 200, -20, 20, KZ + 1.16, 20))
        if i_ < 2:
            sad = sad - bx(xs_ - 1, xs_ + 3.4, 9.3, 12.0, cz - 0.3, 5)                    # left tab open: the BMS stands in this corridor
        body = body + sad
    # --- tail blocks (outside the rails, under the folded auger tips and behind them), T-slots for the tail plate
    for s in (1, -1):
        tb = env42(X_TB, X_TP + 1.0) & bx(X_TB, X_TP + 1.0, s * (WY - 0.01), s * 25, -30, 30)
        ed = [e for e in tb.edges() if abs(e.center().X - X_TB) < 1e-3 and abs(e.center().Y) > WY + 0.5]
        tb = safe_fillet(tb, ed, 1.5, "tail block front edge") & bx(X_TB - 1, X_TP, -30, 30, -30, 30)
        body = body + tb
    for s in (1, -1):
        body = body + (PADFILL & bx(X_TB, X_TP, s * WY, s * 30, -30, 30))
    for s in (1, -1):                                                                      # bosses for the tail plate's screws (inserts along x)
        body = body + (bx(X_TP - 7.0, X_TP, s * (TP_SCREW_Y - 3.0), s * (P["HOOK"][0] - 0.3), TP_SCREW_Z - 3.0, TP_SCREW_Z + 3.0) & cylx(2 * RIN, 20, X_TP - 10))
    body = body + (bx(SOCK_BR[0], SOCK_BR[1], -RY - 0.01, RY + 0.01, -11.0, 0.0) & cylx(2 * RIN, 20, SOCK_BR[0] - 5))   # bracket the two JST headers are glued to
    body = body + bx(SOCK_BR[1] - 0.01, SOCK_BR[1] + 1.5, -2.2, 2.2, -1.3, 0.0)                # lip that the deck's rear hook catches under
    # tail-end envelope (top edge r 2.5, lower edge r 6: the dart is reeled home tail first over the muzzle roller)
    body = (body - (bx(150.0, L + 5, -40, 40, -40, 40) - TAIL_ENV)) & bx(0, L + 5, -40, 40, KZ, 40)
    # ------------------------------------------------------------------ cuts
    body = body - arm_carve(1) - arm_carve(-1)
    for c in LEGCUT:
        body = body - c
    body = body - bx(*KN_X, -KN_Y, KN_Y, -5, KN_TOP)                                   # knuckle cavity (leg worm box)
    body = body - bx(X_LCR[0] - 0.2, X_LCR[1] + 0.2, -7.6, 7.6, KZ - 1, LZ - 6.0 - 0.2)   # the leg N20 carrier's well (from below)

    body = body - bx(DX - P["N20_BOXH"] / 2 - 0.25, DX + P["N20_BOXH"] / 2 + 0.25, -P["N20_BOXW"] / 2 - 0.25, P["N20_BOXW"] / 2 + 0.25, -5, DZ + P["N20_BOX"] / 2 + 0.25)
    for s in (1, -1):
        ya, yb = sorted((s * (KN_Y - 0.1), s * (P["PK_Y1"] + 0.5)))
        body = body - cyly(P["LEG_CPL_D"] + 0.3, yb - ya, ya, x=LX, z=LZ)
        ya, yb = sorted((s * P["PK_Y1"], s * (R + 2)))
        body = body - cyly(P["LEG_PLUG_D"] + 0.1, yb - ya, ya, x=LX, z=LZ)
        body = body - bx(LX - 1.75, LX + 1.75, s * (KN_YC - 0.05), s * (P["LEG_STUB"] + 0.4), -5, LZ)             # leg stub slots (closed by the carrier's tongues)
        # pod axle: U-slot journal (open to the top for the trimmed stub) + full bore in the rail; drill lead hole
        body = body - cyly(P["CPL_D"] + 0.2, WY + 1 - 5.0, *[5.0 if s > 0 else -WY - 1], x=DX, z=DZ)
        body = body - bx(DX - 1.75, DX + 1.75, s * 5.0, s * (WY + 1.0), DZ, DZ + 12)
        body = body - bx(DX - 1.8, DX + 1.8, s * (P["LIP"][0] - 0.2), s * (RY + 0.05), P["LIP"][1] - 0.1, P["LIP"][2] + 0.1)   # lip notch: the trimmed stub drops past
        body = body - cyly(3.0, 4.0, *[RY - 1.0 if s > 0 else -WY - 1.0], x=DX + 9.5, z=15.0)
    body = body - rrect_x(cw + 0.2, ch + 0.2, 19.8 - 7.0, 7.0, z=P["CAM_Z"], r=0.8)
    for s in (1, -1):                                                                      # pockets for the lid's front tongues, under the front block's floor
        body = body - bx(X_FB - 3.2, X_FB + 0.5, s * 6.8, s * (LID_Y + 0.2), LID_Z - 1.2 - 0.05, LID_Z - 0.4 + 0.2)                                       # camera socket (rear lip at x 19.8)
    body = body - cylx(P["CAM_HOLE"] + 1.2, 3, X_NOSE - 0.1, z=P["CAM_Z"])                                   # connector / wires out the back
    # cap seats on the lobes: two counterbores (the cap's bosses, shear) with the insert holes under them
    for s in (1, -1):
        for i_, (xc, zc) in enumerate(CAP_PINS):
            body = body - cyly(6.0 if i_ == 0 else 5.2, 2.0, *[CAP_Y0 - 2.0 if s > 0 else -CAP_Y0], x=xc, z=zc)
        for (xc, zc) in CAP_HOLES:
            body = body - cyly(P["INS_D"], P["INS_L"] + 2.0, *[CAP_Y0 - 2.0 - P["INS_L"] if s > 0 else -CAP_Y0 + 2.0], x=xc, z=zc)
    # tail: T-slots for the tail plate, insert holes for its two screws, JST socket seats
    for s in (1, -1):
        body = body - bx(TS_X[0], TS_X[1], s * TS_Y[0], s * TS_Y[1], -30, TS_ZTOP)
        body = body - bx(TS_X[1] - 0.01, X_TP + 0.1, s * (TS_Y[0] + 1.0), s * (TS_Y[1] - 1.0), -30, TS_ZTOP)
        body = body - cylx(P["INS_D"], P["INS_L"] + 0.5, X_TP - P["INS_L"] - 0.5, y=s * TP_SCREW_Y, z=TP_SCREW_Z)
    # cover front stops / bottom lips are the front block's aft face and the nose bulkhead; the belly cover channel (r > 20 below the split)
    body = body - (bx(X_NOSE + 1.0, X_TP + 1, -WY, WY, -30, 0.0) - cylx(2 * RIN, L, 0))
    body = body - (bx(X_TC - 3.0, X_TP + 1, -WY, WY, 0.0, 30) - cylx(2 * RIN, L, 0))
    hy0, hy1, hy2, hz0, hz1 = P["HOOK"]
    for s in (1, -1):                                                                      # channels the covers' hooks slide in (the lips stay)
        body = body - (bx(X_NOSE + 1.0, X_TP + 1, s * (hy0 - 0.2), s * RY, -30, -(hz0 - 0.2)) - bx(0, 200, s * lip_y, s * (RY + 0.05), -lip_z1, -lip_z0))
        body = body - (bx(X_TC - 0.5, X_TP + 1, s * (hy0 - 0.2), s * RY, hz0 - 0.2, 30) - bx(0, 200, s * lip_y, s * (RY + 0.05), lip_z0, lip_z1))
    # deck ledges are added back (the deck rests on them), wire windows in the bulkheads
    for xa, xb in (X_D1B, X_D2):
        for s in (1, -1):
            body = body - bx(xa - 1, xb + 1, s * 9.6, s * (RY - 0.2), -9.0, -2.0)
    body = body + (bx(X_D1B[0], X_D1B[1], -7.0, 7.0, DECK1 - 1.2, DECK1 + 1.0))                # lip over the deck's front tongue
    body = body - bx(X_D1B[0] + 0.1, X_D1B[1] + 0.5, -5.2, 5.2, DECK1 - 1.25, DECK1 - 0.25)
    body = body - cylx(10.0, 0.8, X_D1B[1] - 0.8 + 0.01, z=P["CELL_Z"]) - cylx(10.0, 0.8, X_D2[0] - 0.01, z=P["CELL_Z"])
    return body

# stations and small features
RING_XS = (X_C1[0] + 7, X_C1[1] - 9, X_C2[0] + 9, X_C2[1] - 7)
CAP_HOLES = ((37.0, 9.5),)                                   # one M3 x 8 per cap (it only clamps)
CAP_PINS = ((37.0, 9.5), (40.4, 7.2))                          # bosses on the cap's inner face in pockets in the lobe: they carry the load
LID_Y, LID_Z, LID_TY = 11.3, 15.0, 5.0                       # deploy lid half width, plate top (under the bridge), front tongue half width
DECK_SCREW_Y = 6.5                    # cap boss / insert stations (x, z) on the lobes
TS_X = (153.2, 154.6); TS_Y = (14.6, 18.2); TS_ZTOP = 6.0   # tail plate T-slot (head x 153.2..154.6, neck to the plate), top closed at z 11
TP_SCREW_Y, TP_SCREW_Z = 6.8, -14.0                        # tail plate screws (flush, under the pusher face) into inserts in keel bosses
SOCK_BR = (148.6, 149.9)                                     # JST header bracket (x); headers behind it face the tail plate's openings
JST = {"jst_loop": (2.2, 9.6, -9.2, -4.2), "jst_charge": (-2.2, -7.2, -9.9, 0.0)}   # (y0, y1, z0, z1) of each header's mating face
CARRIER_SCREWS = (X_LCR[0] - 1.7, X_LCR[1] + 1.7)
X_SOCK = (147.2, 147.2 + 5.75 + 0.3)
SEAT_Z = {1: (-9.4, -1.5), -1: (-10.6, -0.4)}              # left 2-pin ON loop, right 3-pin charge (below the auger tips)

def tail_env():
    """tail-end envelope: Ø42 to x 160 with the top edge rounded r 2.5 and the lower edge r 6 (revolved halves)"""
    def half(rr, top):
        n = 16; pts = [(0.0, 0.0), (L - rr, 0.0)]
        pts += [(L - rr + rr * math.sin(a), R - rr + rr * math.cos(a)) for a in np.linspace(0, math.pi / 2, n)][::-1][::-1]
        prof = [(0.0, 0.0), (0.0, R)] + [(L - rr + rr * math.sin(a), R - rr + rr * math.cos(a)) for a in np.linspace(0, math.pi / 2, n)] + [(L, 0.0)]
        sol = _bd.revolve(Plane.XZ * Polygon(*prof, align=None), axis=Axis.X, revolution_arc=360)
        return sol & bx(-1, L + 1, -30, 30, 0, 30) if top else sol & bx(-1, L + 1, -30, 30, -30, 0)
    return half(2.5, True) + half(6.0, False)
print("tail envelope ...", flush=True)
TAIL_ENV = tail_env() + bx(-5, 0.5, -40, 40, -40, 40)

print("frame ...", flush=True)
frame = build_frame()
add("frame", frame, "hull", "#555d6b", material="PPA-CF", print_dir="z", explode=(0, 0, 0),
    orient="belly down on the keel flat (z -20), 100 % infill: layers in x-y, so the tow (x), the rail and keel bending and the bridge spans (y) run in the layers; stop faces 53 deg (deploy) and 60 deg (fold) print without support; tree supports only under the lobes' lower faces",
    note="One-piece PPA-CF frame: two flat side rails (|y| %.2f..%.2f, the flanks between the pods) with hook lips for the covers, a keel with 45 deg chamfers and four cell saddles, the front block (righting-leg knuckle, side pockets, coupler bores, far-rest flute), two LOBES (deploy stop faces about 11 to 18.5 from the pivot for the arm horns, fold stops, cap seats with heat-set inserts), the deploy N20 cradle with U-slot journals (inner axle bearing), contact bulkheads, tail blocks with T-slots for the tail plate and the JST seats" % (RY, WY))

# ================================================================== TAIL PLATE (PPA-CF): pusher face, tether tie, USB-C window; slides UP into the T-slots
def build_tail_plate():
    tp = env42(X_TP, L + 0.1) & TAIL_ENV & bx(X_TP, L + 1, -30, 30, KZ - 1.5, 30)
    for s in (1, -1):
        head = bx(TS_X[0] + 0.15, TS_X[1] - 0.15, s * (TS_Y[0] + 0.15), s * (TS_Y[1] - 0.15), -20.0, TS_ZTOP - 0.3)
        neck = bx(TS_X[1] - 0.2, X_TP + 0.01, s * (TS_Y[0] + 1.15), s * (TS_Y[1] - 1.15), -20.0, TS_ZTOP - 0.3)
        tp = tp + ((head + neck) & cylx(2 * R - 0.1, 20, 150) & TAIL_ENV)
    # tether tie: two Ø2 holes one above the other (web 3.2, sheared in the layer plane), edges rounded both faces
    tz = P["TIE_Z"]; dz_ = (P["TIE_WEB"] + P["TIE_D"]) / 2
    for z_ in (tz + dz_, tz - dz_):
        tp = tp - cylx(P["TIE_D"], 8, X_TP - 2, z=z_)
        for x_, d_ in ((L + 0.01, -1), (X_TP - 0.01, 1)):
            tp = tp - Solid.make_cone(P["TIE_D"] / 2 + 0.6, P["TIE_D"] / 2, 0.6, Plane(origin=(x_, 0, z_), z_dir=(d_, 0, 0)))
    # USB-C window (XIAO on deck 2, receptacle 8.94 x 3.26 at the plate's inner face)
    tp = tp - (Pos(X_TP - 1, 0, ZU) * extrude(Plane.YZ * RectangleRounded(9.6, 3.9, 1.2), amount=10))
    # two M3 countersunk (flush in the pusher face, outside the pusher's |y| 11) into the frame's inserts
    for s in (1, -1):
        tp = tp - cylx(P["SCREW_CLR"], 10, X_TP - 2, y=s * TP_SCREW_Y, z=TP_SCREW_Z)
        tp = tp - Solid.make_cone(3.25, 1.5, 1.75, Plane(origin=(L + 0.01, s * TP_SCREW_Y, TP_SCREW_Z), z_dir=(-1, 0, 0)))
    for nm_, (y0, y1, z0, z1) in JST.items():                                             # openings for the plugs (recessed headers)
        tp = tp - (Pos(X_TP - 1, (y0 + y1) / 2, (z0 + z1) / 2) * extrude(Plane.YZ * RectangleRounded(abs(y1 - y0) + 0.4, z1 - z0 + 0.4, 0.6), amount=10))
    for c in LEGCUT[-1:]:
        tp = tp - c
    return tp

# ================================================================== COVERS (PETG): slide on from the tail along the rails' hook lips
def build_cover(top):
    s_ = 1 if top else -1
    x0 = X_TC - 3.0 if top else X_NOSE + 1.15
    sh = (env42(x0, X_TP - 0.15) - cylx(2 * (R - P["COVER_T"]), L, 0)) & bx(x0, X_TP - 0.15, -WY + 0.05, WY - 0.05, 0, s_ * 30)
    sh = sh & TAIL_ENV
    hy0, hy1, hy2, hz0, hz1 = P["HOOK"]
    hx0 = X_TC + 4.5 if top else x0 + 1.0
    for s in (1, -1):
        hx1 = X_TP - 3.5 if top else X_TP - 1.0                                              # top: the deck's rear posts stand under the lips behind the hooks
        stem = bx(hx0, hx1, s * hy0, s * hy1, s_ * hz0, s_ * 19.8) & cylx(2 * (R - P["COVER_T"]) + 0.4, L, 0)
        toe = bx(hx0, hx1, s * hy0, s * hy2, s_ * hz0, s_ * hz1)
        sh = sh + stem + toe
    if top:
        fill = (LEGFILL + PADFILL) & bx(X_TC, X_TP - 0.15, -(P["HOOK"][0] - 0.3), P["HOOK"][0] - 0.3, 0, 30)
        sh = sh + fill
        for c in LEGCUT:
            sh = sh - c
    return sh

def build_hatch():
    """deploy lid (PETG): the floor between the rails under the folded leg's bridge, with the hump over the deploy worm box; it rests on
    ledges on the rails, its front tongue slides into the front block, its two rear tabs sit under the top cover's front end (locked when
    the cover slides on). It goes on after the deploy N20 and the couplers; it carries nothing"""
    x0, x1 = X_FB + 0.15, X_TC - 3.0
    fl = LEGFILL & bx(x0, x1, -LID_Y, LID_Y, LID_Z - 1.2, 30)
    pl = bx(x0, x1, -LID_Y, LID_Y, LID_Z - 1.2, LID_Z + 0.6)                                 # the plate (meets the fill under the bridge)
    sh = fl + pl
    for s in (1, -1):                                                                        # front tongues (under the front block's floor)
        sh = sh + bx(X_FB - 3.0, x0 + 0.6, s * 7.0, s * LID_Y, LID_Z - 1.2, LID_Z - 0.4)
    for s in (1, -1):
        sh = sh + (bx(x1 - 0.01, X_TC, s * 6.0, s * LID_Y, LID_Z - 1.0, 25) & cylx(2 * RIN, 10, x1 - 1))   # rear tabs (under the top cover)
    for c in LEGCUT:
        sh = sh - c
    sh = sh - bx(DX - P["N20_BOXH"] / 2 - 0.25, DX + P["N20_BOXH"] / 2 + 0.25, -P["N20_BOXW"] / 2 - 0.25, P["N20_BOXW"] / 2 + 0.25, -5, DZ + P["N20_BOX"] / 2 + 0.25)
    return sh

# ================================================================== TPU NOSE (impact tip with the camera window; the putty pocket inside)
def build_nose():
    nl, r0 = P["NOSE_L"], P["NOSE_R0"]
    outer = Solid.make_cone(r0, R, nl, Plane.YZ)
    outer = safe_fillet(outer, outer.edges().group_by(Axis.X)[0], 1.5, "nose tip")
    xi0, xi1 = W * 1.6, nl
    inner = Solid.make_cone(nose_ri(xi0), nose_ri(xi1) + 0.3, xi1 - xi0 + 0.01, Plane.YZ.offset(xi0))
    body = outer - inner
    cz = P["CAM_Z"]; cw, ch = P["CAM_W"] + 2 * CLR, P["CAM_H"] + 2 * CLR
    tube = rrect_x(cw + 2 * 1.4, ch + 2 * 1.4, 8.9, 0.5, z=cz, r=1.5)
    body = body + (tube & outer)
    body = body - bx(P["NOSE_LIP"] + P["CAM_LENS"], nl + 5, -cw / 2, cw / 2, cz - ch / 2, cz + ch / 2)
    body = body - cylx(P["CAM_HOLE"], P["NOSE_LIP"] + P["CAM_LENS"] + 1, -1, z=cz)
    fill = (union_all(leg_cuts(1.6)[:-1]) & outer) - rrect_x(cw + 2 * 1.2 + 0.4, ch + 2 * 1.2 + 0.4, 15, 9.3, z=cz, r=1.6) - Solid.make_cone(nose_ri(15.0) + 0.05, nose_ri(nl) + 0.05, nl - 15.0 + 0.5, Plane.YZ.offset(14.9))   # solid under the flute, clear of the frame's seat
    body = body + fill
    body = body - bx(P["NOSE_LIP"] + P["CAM_LENS"], nl + 5, -cw / 2, cw / 2, cz - ch / 2, cz + ch / 2)
    for c in leg_cuts(0.3)[:-1]:
        body = body - c
    return body

# ================================================================== CAPS (PPA-CF): outer axle bearing + pod retention, two bosses in the lobe counterbores
def build_cap(s):
    c = arc_prism([(DX, DZ, 5.3), (37.5, 9.5, 6.6)], *sorted((s * CAP_Y0, s * CAP_Y1)))
    c = yfillet(c, (s * CAP_Y1,), 1.0, "cap outer")
    for i_, (xc, zc) in enumerate(CAP_PINS):
        c = c + cyly(5.8 if i_ == 0 else 5.0, 1.8, *[CAP_Y0 - 1.8 if s > 0 else -CAP_Y0], x=xc, z=zc)
    for (xc, zc) in CAP_HOLES:
        c = c - cyly(P["SCREW_CLR"], 10, -5 + s * CAP_Y0, x=xc, z=zc)
        c = c - cyly(5.8, 1.6, *[CAP_Y1 - 1.6 if s > 0 else -CAP_Y1], x=xc, z=zc)                               # screw head counterbore
    c = c - cyly(P["CPL_D"] + 0.2, CPL_OUT - CAP_Y0 + 0.3, *[CAP_Y0 - 0.01 if s > 0 else -CPL_OUT - 0.29], x=DX, z=DZ)   # blind bore
    return c

# ================================================================== LEG N20 CARRIER (PPA-CF): holds the leg N20 from below, tongues close the stub slots
def build_carrier():
    lc = bx(X_LCR[0], X_LCR[1], -7.4, 7.4, KZ + 0.0, LZ - 6.0 - 1.3) - bx(LX - 5.2, LX + 5.2, -6.2, 6.2, -13.6, 20)
    lc = lc + bx(X_LCR[0], X_LCR[1], -6.2, 6.2, LZ - 6.0 - 1.4, LZ - 6.0 - 0.2) - bx(LX - 5.2, LX + 5.2, -6.2, 6.2, -13.6, 20)
    lc = lc - bx(LX - 2.5, LX + 2.5, -9, 9, -16, -13.0)
    for s in (1, -1):
        ya, yb = sorted((s * (KN_YC + 0.1), s * 7.35))
        t = bx(LX - 1.6, LX + 1.6, ya, yb, LZ - 6.0 - 1.4, LZ - P["LEG_CPL_D"] / 2 - 0.15)
        t = t - cyly(P["LEG_CPL_D"] + 0.3, 3, min(ya, yb) - 0.5, x=LX, z=LZ)
        lc = lc + t
    return lc & cylx(2 * RIN, 30, X_LCR[0] - 5) & bx(0, 200, -40, 40, KZ, 40)

# ================================================================== DECK (PPA-CF): board deck over the cells (clamps them), deck 2 on posts
BOARD = {"xiao": (22.75, 17.74, 4.49), "drv8833_1": (20.31, 12.70, 3.5), "drv8833_2": (20.31, 12.70, 3.5),
         "ina219": (25.69, 20.32, 4.70), "bno085": (25.72, 22.77, 4.77), "mp1584": (22.26, 16.96, 3.98),
         "vtx": (42.25, 19.91, 6.01), "bms_2s": (40.8, 2.1, 8.0)}      # (x, y, z) as mounted
LAY = {"vtx": (X_D1B[1] + 1.0, 0.0, DECK1), "bno085": (X_D1B[1] + 1.0 + 42.25 + 1.2, 0.0, DECK1),
       "ina219": (X_D1B[1] + 1.0 + 42.25 + 1.2 + 25.72 + 1.2, 0.0, DECK1),
       "mp1584": (X_D1B[1] + 1.0, 0.0, DECK2), "drv8833_1": (X_D1B[1] + 1.0 + 22.26 + 1.2, 0.0, DECK2),
       "drv8833_2": (X_D1B[1] + 1.0 + 22.26 + 1.2 + 20.31 + 1.2, 0.0, DECK2), "bms_2s": (X_C1[0] + 0.8, 10.5, -8.0),
       "xiao": (X_TP - 0.5 - 22.75, 0.0, DECK2)}
XU = X_TP; ZU = DECK2 + 1.0 + 3.26 / 2
def build_deck():
    x0, x1 = X_D1B[1] + 0.4, X_TP - 0.4
    d1 = bx(x0, x1, -RY + 0.3, RY - 0.3, DECK1 - 1.2, DECK1) & cylx(2 * 25, 200, 0)
    d1 = d1 + bx(X_D1B[0] + 0.3, x0 + 0.01, -5.0, 5.0, DECK1 - 1.2, DECK1 - 0.4)              # front tongue (into the front bulkhead's slot)
    for xw in (x0 + 6.0, X_D2[0] - 6.0):
        for s in (1, -1):
            d1 = d1 - bx(xw, xw + 5.0, s * 7.0, s * 10.5, -5, 5)                        # wire slots
    x2a, x2b = X_D1B[1] + 0.6, X_TP - 0.6
    d2 = bx(x2a, x2b, -9.4, 9.4, DECK2 - 1.2, DECK2)
    for xp in (x2a + 0.6, LAY["bno085"][0] - 0.6, LAY["ina219"][0] - 0.6, x2b - 1.2):
        for s in (1, -1):
            d2 = d2 + bx(xp - 0.5, xp + 0.5, s * 10.35, s * 11.35, DECK1 - 0.01, DECK2) + bx(xp - 0.5, xp + 0.5, s * 9.3, s * 10.4, DECK2 - 1.2, DECK2)
    d2 = d2 - bx(X_D2[1] + 2.0, x2b + 1, -2.0, 2.0, -5, 20)
    hk = bx(SOCK_BR[1] + 1.7, SOCK_BR[1] + 3.2, -2.0, 2.0, -2.6, DECK1 - 1.19) + bx(SOCK_BR[1] + 0.2, SOCK_BR[1] + 3.2, -2.0, 2.0, -2.6, -1.5)
    d1 = d1 + hk                                                                               # rear hook: catches under the socket bracket's lip as the deck slides home
    return d1 + d2

print("tail plate, covers, nose, caps, carrier, deck ...", flush=True)
tplate = build_tail_plate()
add("tail_plate", tplate, "hull", "#5f6876", material="PPA-CF", print_dir="z", explode=(40, 0, 0),
    orient="standing on its flat belly edge (layers in x-y), 100 %: the tow pulls the tie web and the T-tongues in the layer plane",
    note="Tail plate (PPA-CF): the launcher pusher face, the tether tie (two Ø2 holes one above the other, web %.1f, rounded edges, sheared in the layer plane), the XIAO USB-C window, two T-tongues that slide UP into the frame's tail-block T-slots (the tow and the push bear on the slot faces), two flush M3 x 8 into heat-set inserts that only stop it sliding down; it closes the cover slide" % P["TIE_WEB"])
ctop = build_cover(True)
add("cover_top", ctop, "hull", "#a9c7e8", material="PETG", print_dir="x", explode=(0, 0, 40),
    orient="standing on its tail end (layers across x: the section is prismatic, no supports), translucent PETG",
    note="Top cover (PETG, not structural): the crown between the rails with the righting leg's groove and its floor, two hook stems with toes that run under the rails' top lips (captured, free to slide along x); slides on from the tail, stops on the front block, locked by the tail plate")
hatch = build_hatch()
add("hatch", hatch, "hull", "#a9c7e8", material="PETG", print_dir="z", explode=(0, 0, 52),
    orient="outer face up on a curved support? no: printed upside down on its front tongue edge is awkward; print it crown up on tree supports (small part)",
    note="Deploy hatch (PETG): the cover over the deploy N20 (the leg bridge's floor and the hump over the worm box); it goes on after the deploy N20 and the couplers: front tongues into the front block's slots, its rear flange under the top cover's front lap")
cbot = build_cover(False)
add("cover_belly", cbot, "hull", "#a9c7e8", material="PETG", print_dir="x", explode=(0, 0, -40),
    orient="standing on its tail end (prismatic, no supports), translucent PETG",
    note="Belly cover (PETG, not structural): the launcher running surface x %.0f..%.0f (one smooth arc |y| <= %.1f), resting on the keel flat, hooked over the rails' bottom lips; slides on from the tail, stops on the nose bulkhead lip, locked by the tail plate" % (X_NOSE + 1.15, X_TP, WY))
nose = build_nose()
add("nose", nose, "hull", "#f0a04b", material="TPU", print_dir="x", explode=(-40, 0, 0),
    orient="tip down on the bed (flat Ø22), TPU 95A",
    note="TPU nose (impact): Ø22 blunt tip with the Ø9.8 lens window and the Caddx Ant pocket (lip and lens recess hold it), sleeve over the frame's camera tube; the lower hollow is the optional putty pocket; the far-rest flute for the leg (clear, the frame's flute is the rest)")
for nm, s in (("cap_L", 1), ("cap_R", -1)):
    add(nm, build_cap(s), "legs", "#555d6b", material="PPA-CF", print_dir="y", explode=(0, s * 24, 0),
        orient="outer face down (layers in x-z: the bearing load is in the layer plane)",
        note="Pod cap (PPA-CF): the outer axle bearing (blind Ø7.2 bore on the coupler end) and the arm head's outer retainer; two bosses sit in pockets in the lobe (they carry the load in shear), one M3 x 8 into a heat-set insert only clamps it. Undo it to slide the pod off (no glue on the arm heads)")
carrier = build_carrier()
add("leg_carrier", carrier, "hull", "#5f6876", material="PPA-CF", print_dir="z", explode=(0, 0, -24),
    orient="flat bottom on the bed (layers in x-y)",
    note="Leg N20 carrier (PPA-CF): the leg N20 sits in it (worm box on the front and back walls, can in the tube); it goes up into the front block from below so the trimmed stubs rise into their slots, its two tongues close the slots under the coupler bores; held in its well by the belly cover (no screws)")
deck = build_deck()
add("deck", deck, "hull", "#5f6876", material="PPA-CF", print_dir="z", explode=(0, 0, 22),
    orient="deck 1 down on the bed (layers in x-y); deck 2 bridges between its posts",
    note="Board deck (PPA-CF): deck 1 over the cells (ribs clamp them into the keel saddles) with the VTX, BNO085 (flat, as v35: no firmware axis change) and INA219; deck 2 on posts with the MP1584, the two DRV8833 (flat) and the XIAO (USB-C to the tail plate window); two M3 x 8 down into inserts in the contact bulkheads")

# ================================================================== RIGHTING LEG part + its couplers and plugs
add("righting_leg", LEG_BODY, "legs", "#e07b39", pos=(LX, 0, LZ), axis="y", deg=(0, P["LEG_DEG"]), sgn=-1, joint="leg", material="PLA",
    print_dir="z", explode=(0, 0, 68),
    orient="upside down (the blade crown on the bed, cheeks up), brim 5 mm, tree supports under the ends of the pad arch",
    note="Righting leg (PLA, v35 mechanism, 10 mm longer: the pad now rests on the tail end, x %.1f..%.1f): blade flush in the top cover's groove, cheeks on the two Ø6 couplers in the front block's side pockets, bridge over the knuckle and the deploy worm box" % (P["PAD_X0"], P["PAD_X1"]))
for nm, s in (("leg_coupler_L", 1), ("leg_coupler_R", -1)):
    y0, y1 = sorted((s * (KN_Y + 0.15), s * (P["PK_Y1"] + 0.95)))
    c = cyly(P["LEG_CPL_D"], y1 - y0, y0) - bx(-4, 4, y0 - 1, y1 + 1, P["LEG_CPL_D"] / 2 - 0.5, 4)
    sock = D_bore_y(3.05, *sorted((s * (KN_Y + 0.1), s * (P["LEG_STUB"] + 0.3))), flat=1.03)
    c = c - sock
    c = safe_fillet(c, c.edges().group_by(Axis.Y)[-1 if s > 0 else 0], 0.4, "leg cpl")
    add(nm, c, "legs", "#444", parent="righting_leg", material="PPA-CF", print_dir="y", orient="lying on its D flat, PPA-CF",
        note="Ø6 D coupler (PPA-CF) on the leg N20's trimmed stub (press fit, CA), through the cheek (press fit, CA) and the knuckle wall bore; its outer end runs in the skin plug")
for nm, s in (("leg_plug_L", 1), ("leg_plug_R", -1)):
    ya, yb = sorted((s * (P["PK_Y1"] + 0.02), s * (R + 1)))
    pl = cyly(P["LEG_PLUG_D"], yb - ya, ya, x=LX, z=LZ) & cylx(2 * R - 0.1, 30, LX - 15)
    ya, yb = sorted((s * (P["PK_Y1"] - 0.1), s * (P["PK_Y1"] + 1.15)))
    pl = pl - cyly(P["LEG_CPL_D"] + 0.3, yb - ya, ya, x=LX, z=LZ)
    add(nm, pl, "hull", "#555d6b", material="PPA-CF", print_dir="y", explode=(0, s * 30, 25), orient="outer face up, no supports",
        note="Skin plug Ø7.5 (PPA-CF) pressed into the front block over the leg coupler: the coupler's outer bearing")

# ================================================================== DRILL ARMS + AUGERS
def taper_auger(lefthand):
    hr, rc0, rc1 = HUB_D / 2, P["D_CORE0"] / 2, P["D_CORE1"] / 2
    rd = P["D_TIP_R"]
    neck = lambda z: rc0 + (hr - rc0) * (1 + math.cos(math.pi * (z - XE0) / (XR - XE0))) / 2
    zd = TIP - rd                                            # dome centre: the core tapers Ø6 -> Ø5.2 and ends in a hemisphere r 2.6
    prof = [(0.0, S0), (hr - 0.4, S0), (hr, S0 + 0.4)] + [(neck(z_), z_) for z_ in np.linspace(XE0, XR, 25)] + [(rc1, XT0), (rd, zd)]
    prof = round_poly(prof, {len(prof) - 2: 25.0})
    prof += [(rd * math.cos(a), zd + rd * math.sin(a)) for a in np.linspace(0, math.pi / 2, 12)[1:]] + [(0.0, TIP)]
    body = revolve(prof)
    def r_body(z):
        if z <= XE0: return hr
        if z <= XR: return neck(z)
        if z <= XT0: return rc0 + (rc1 - rc0) * (z - XR) / (XT0 - XR)
        if z <= zd: return rc1 + (rd - rc1) * (z - XT0) / (zd - XT0)
        return math.sqrt(max(rd * rd - (z - zd) ** 2, 0.04))
    rf = P["FLIGHT_D"] / 2
    zf1 = TIP - 6.0
    r_out = lambda z: rf if z <= XC0 else rf + (rd + 0.9 - rf) * min(1.0, (z - XC0) / (zf1 - XC0))
    z0 = XE0 + (XR - XE0) * math.acos(2 * (rf - 0.5 - rc0) / (hr - rc0) - 1) / math.pi + P["D_LAND"]
    fl = buttress_flight(z0, zf1, P["D_PITCH"], r_body, r_out, P["D_LOAD_DEG"], P["D_LEAD_DEG"], P["D_LAND"], lefthand=lefthand)
    cav = revolve([(0.0, S0 - 1.0), (R_BORE, S0 - 1.0), (R_BORE, X_ROOF0), (P["D_SPINE_BORE"] / 2, X_ROOF0 + R_BORE - P["D_SPINE_BORE"] / 2),
                   (P["D_SPINE_BORE"] / 2, SPINE_END), (0.0, SPINE_END + P["D_SPINE_BORE"] / 2)], 72)
    hexp = m3.CrossSection.circle(HEX_R, 6).extrude(X_NA[1] - X_NA[0] + 0.5).translate([0, 0, X_NA[0] - 0.5])
    au = (body + fl) - cav - hexp
    assert str(au.status()).endswith("NoError"), au.status()
    m = tm_of(au); m.apply_transform(Z2X); return m

def drill(prefix, side, color):
    arm = build_arm(side)
    pos = (DX, side * Y_C, DZ)
    add(prefix, arm, "legs", color, pos=pos, axis="y", deg=(0, P["DEPLOY_DEG"]), sgn=1, joint="deploy", material="PPA-CF", print_dir="y",
        explode=(0, side * 44, 0),
        orient="on its side (layers in the swing plane: the horn, head and neck loads are in the layers), 45 deg keel under the bushing, no supports",
        note="Drill arm (PPA-CF): round head on the Ø7 D coupler between the rail journal and the cap (no glue: the cap retains it, the D flat keys it), keel HORN on the inner %.1f mm (its leading face is the deploy stop face, radial, %.0f mm long; bears on the lobe about 11 to 18.5 from the pivot), fold lug (fold stop), neck with the motor-lead channel, thrust shoulder, bushing that holds the drill gearmotor by its can" % (P["HORN_Y1"] - POD_FACE, P["HORN_R"]))
    want_right = side < 0
    au = taper_auger(lefthand=not want_right)
    add(prefix + "_auger", au, "legs", "#b23a48", parent=prefix, material="PLA", print_dir="x", explode=(0, 0, 0),
        orient="standing on its base (dome up), brim 5 mm",
        note="Tapered drill auger, %s-hand (v35 flights and spine), BLUNT end: the core tapers to Ø5.2 and ends in a dome r %.1f (no point to snag when reeled home tail first)" % ("right" if want_right else "left", P["D_TIP_R"]))
    can = cylx(P["MOTOR_W"], GB0 - MB, MB) & bx(MB - 1, GB0 + 1, -P["MOTOR_H"] / 2, P["MOTOR_H"] / 2, -10, 10)
    gbx = bx(GB0, XS, -P["MOTOR_H"] / 2, P["MOTOR_H"] / 2, -P["MOTOR_W"] / 2, P["MOTOR_W"] / 2)
    add(prefix + "_motor", can + gbx, "electronics", "#6c757d", parent=prefix, printable=False, note="Drill gearmotor 12 x 10, gearbox 11.95, 24.27 face to back (measured)")
    add(prefix + "_shaft", cylx(P["DSHAFT_D"], P["DSHAFT_L"], XS), "electronics", "#d0d4d8", parent=prefix, printable=False, note="M3 threaded motor shaft Ø2.84 x 56.03: the auger's steel spine")
    nut = trimesh.creation.cylinder(radius=P["NUT_AF"] / math.sqrt(3), height=P["NUT_T"], sections=6); nut.apply_transform(RM(math.pi / 2, [0, 1, 0])); nut.apply_transform(TM([X_NA[1] - 0.1 - P["NUT_T"] / 2, 0, 0])); nut = tD(nut, [tcylx(3.0, 6, X_NA[0] - 1)])
    add(prefix + "_nut", nut, "electronics", "#777", parent=prefix, printable=False, note="M3 nut A pressed into the hex pocket at the end of the hub bore")

print("drills ...", flush=True)
drill("drill_leg_L", +1, "#d9534f")
drill("drill_leg_R", -1, "#c0392b")

def D_bore(d, depth, y0, flat=None):
    c = cyly(d, depth, y0)
    return c - bx(-3, 3, y0 - 1, y0 + depth + 1, d / 2 - 0.5 if flat is None else flat, 4)
def coupler(s):
    lo, hi = sorted((s * (P["N20_BOXW"] / 2 + 0.3), s * CPL_OUT))
    c = cyly(P["CPL_D"], hi - lo, lo)
    c = c - bx(-5, 5, lo - 1, hi + 1, P["CPL_D"] / 2 - 0.6, 5)
    yi = s * (P["N20_BOXW"] / 2 + 0.3); dep = P["STUB_TRIM"] - abs(yi) + 0.5
    c = c - D_bore(3.05, dep, yi if s > 0 else yi - dep, flat=1.03)
    c = safe_fillet(c, c.edges().group_by(Axis.Y)[-1 if s > 0 else 0], 0.5, "cpl outer")
    return c
for nm, s in (("coupler_L", 1), ("coupler_R", -1)):
    add(nm, coupler(s), "legs", "#444", pos=(DX, 0, DZ), axis="y", deg=(0, P["DEPLOY_DEG"]), sgn=1, joint="deploy", material="PPA-CF", print_dir="y",
        explode=(0, s * 33, 0), orient="lying on its D flat (layers along the axle), PPA-CF",
        note="Ø7 D coupler (PPA-CF): press-fit D socket (CA) on the deploy N20's trimmed stub; runs in the frame's U-slot journal and rail bore, through the arm head's D bore (slip fit, no glue), its outer end in the cap's blind bore: the pod sits on an axle held on both sides, the N20 stub only drives it")

# ================================================================== ENVELOPES (not printed)
def env(name, solid, color, note, parent=None):
    add(name, solid, "electronics", color, note=note, printable=False, parent=parent, step=False)
cz = P["CELL_Z"]
for i, (xa, xb) in enumerate((X_C1, X_C2)):
    env("cell_%d" % (i + 1), cylx(P["CELL_D"], P["CELL_L"] - 0.72, xa, z=cz) + cylx(6, 0.72, xb - 0.72, z=cz),
        "#f4d35e", "18350 Ø18.66 x 36.87 incl. button (measured); in line in the keel saddles, clamped by the deck's ribs")
def n20_vertical(xc, zc, stub=None):
    bxh, byw = P["N20_BOXH"] / 2, P["N20_BOXW"] / 2
    box = bx(xc - bxh, xc + bxh, -byw, byw, zc - P["N20_BOX"] / 2, zc + P["N20_BOX"] / 2)
    can = bx(xc - P["N20_CAN"][1] / 2, xc + P["N20_CAN"][1] / 2, -P["N20_CAN"][0] / 2, P["N20_CAN"][0] / 2, zc - P["N20_L"] + P["N20_BOX"] / 2, zc - P["N20_BOX"] / 2)
    return box + can
env("n20_leg", n20_vertical(LX, LZ), "#8e9aaf", "LEG worm N20, motor pointing down in the carrier, worm box in the knuckle; stubs trimmed to |y| %.1f" % P["LEG_STUB"])
add("leg_shaft", D_bore_y(P["SHAFT_D"], -P["LEG_STUB"], P["LEG_STUB"]), "electronics", "#d0d4d8", parent="righting_leg", printable=False, step=False, note="leg N20 output shaft")
env("n20_deploy", n20_vertical(DX, DZ), "#8e9aaf", "DEPLOY worm N20 on the pod axle, motor pointing down in the frame's cradle; stubs trimmed to |y| %.1f" % P["STUB_TRIM"])
add("deploy_shaft", D_bore_y(P["SHAFT_D"], -P["STUB_TRIM"], P["STUB_TRIM"]), "electronics", "#d0d4d8", pos=(DX, 0, DZ), axis="y", deg=(0, P["DEPLOY_DEG"]), sgn=1, joint="deploy",
    printable=False, step=False, note="deploy N20 output shaft, stubs trimmed to |y| %.1f, both in the couplers" % P["STUB_TRIM"])
for name in ("drv8833_1", "drv8833_2", "ina219", "bno085", "mp1584", "vtx", "bms_2s"):
    lx_, ly_, lz_ = BOARD[name]; x, y, z = LAY[name]
    env(name, bx(x, x + lx_, y - ly_ / 2, y + ly_ / 2, z, z + lz_), {"ina219": "#f3722c", "bno085": "#f8961e", "mp1584": "#577590", "vtx": "#9b5de5", "bms_2s": "#90be6d"}.get(name, "#43aa8b"),
        "%s %.2f x %.2f x %.2f (measured)" % (name, *BOARD[name]))
xx0, xy0, xz0 = LAY["xiao"]
env("xiao", bx(xx0, xx0 + 21.45, -17.74 / 2, 17.74 / 2, xz0, xz0 + 1.0) + bx(xx0 + 21.45 - 7.3 + 1.3, xx0 + 22.75, -4.47, 4.47, xz0 + 1.0, xz0 + 1.0 + 3.26)
    + bx(xx0 + 1.0, xx0 + 14.0, -7.87, 7.87, xz0 + 1.0, xz0 + 4.49), "#2a9d8f", "XIAO ESP32S3 on deck 2, USB-C to the tail plate window (reachable on the bench with the pods on)")
cx0 = P["NOSE_LIP"] + P["CAM_LENS"]; czc = P["CAM_Z"]
env("camera", bx(cx0, cx0 + P["CAM_D"] - P["CAM_LENS"], -P["CAM_W"] / 2, P["CAM_W"] / 2, czc - P["CAM_H"] / 2, czc + P["CAM_H"] / 2) + cylx(P["CAM_LENS_D"], P["CAM_LENS"], cx0 - P["CAM_LENS"], z=czc),
    "#1d3557", "Caddx Ant (optional for the MVP: fit, do not wire yet)")
def hw(name, solid, color, note, parent=None, pos=(0, 0, 0), axis=None, deg=(0, 0), **kw):
    add(name, solid, "electronics", color, note=note, printable=False, parent=parent, step=False, pos=pos, axis=axis, deg=deg, **kw)
spr = cylx(9.0, 3.0, X_C1[0] - 3.6 + 0.3, z=cz)
hw("contacts_front_spring", spr, "#c0c0c0", "battery spring (B-) on the front contact bulkhead")
hw("contacts_mid_strip", cylx(9.0, 0.3, X_MID[0], z=cz) + bx(X_MID[0], X_MID[1], -1.5, 1.5, cz + 4.3, cz + 9.4), "#c0c0c0", "BM tap strip between the cells")
hw("contacts_rear_plate", cylx(9.0, 0.8, X_C2[1] + 0.1, z=cz), "#c0c0c0", "rigid contact plate (B+) on the rear bulkhead")
for nm, txt in (("jst_loop", "JST-XH 2-pin power loop socket (shorting plug = ON), recessed behind the tail plate's opening (the plug sits 0.5 below the pusher face)"),
                ("jst_charge", "JST-XH 3-pin charge socket, recessed behind the tail plate's opening (bench only)")):
    y0, y1, z0, z1 = JST[nm]
    hw(nm, bx(SOCK_BR[1] + 0.05, X_TP - 0.2, y0, y1, z0, z1), "#f5f5f5", txt)
hw("antenna", cylx(3.0, 22, 102.0, y=-7.95, z=10.6), "#222222", "VTX u.FL 5.8 GHz antenna under the PETG top cover (keep it out of the carbon frame's shadow; optional for the MVP)")
hw("xiao_antenna", bx(126.0, 146.0, -9.0, -6.2, 17.0, 17.3), "#c8a000", "XIAO 2.4 GHz FPC antenna stuck inside the PETG top cover")
hw("capacitor", cylz(P["CAP_D"], P["CAP_L"], -13.5, x=144.5, y=0.0), "#334488",
   "470 to 1000 uF electrolytic in the tail bay, on the XIAO side of the Schottky (diode cathode to GND): rides the XIAO through a cell-contact bounce at landing")
INS = []
def insert_at(x, y, z, axis):
    c = cylx(4.2, 5.0, x, y=y, z=z) if axis == "x" else (cyly(4.2, 5.0, y, x=x, z=z) if axis == "y" else cylz(4.2, 5.0, z, x=x, y=y))
    INS.append(c)
for s in (1, -1):
    for (xc, zc) in CAP_HOLES:
        insert_at(xc, s * (CAP_Y0 - 2.0) - (5.0 if s > 0 else 0.0), zc, "y")
    insert_at(X_TP - 5.4, s * TP_SCREW_Y, TP_SCREW_Z, "x")
SCR = []
def screw_along(p0, d, L_, head="csk"):
    """M3 screw: head at p0 (on the surface), shank L_ along unit vector d"""
    d = np.array(d, float); p0 = np.array(p0, float)
    pl = Plane(origin=tuple(p0), z_dir=tuple(d))
    sh = pl * Pos(0, 0, L_ / 2) * Cylinder(1.45, L_)
    hd = (pl * Solid.make_cone(2.75, 1.45, 1.6)) if head == "csk" else (pl * Pos(0, 0, -0.9) * Cylinder(2.75, 1.8))
    return sh + hd
for s in (1, -1):
    for (xc, zc) in CAP_HOLES:
        SCR.append(screw_along((xc, s * (CAP_Y1 - 1.6), zc), (0, -s, 0), 8.0, head="cap"))
    SCR.append(screw_along((L - 0.05, s * TP_SCREW_Y, TP_SCREW_Z), (-1, 0, 0), 8.0))
hw("screws", union_all(SCR), "#8a9099", "M3 screws: 2 x M3 x 8 cap screws (one per pod cap, head in a counterbore), 2 x M3 x 8 countersunk (tail plate, flush in the pusher face); every one into a brass heat-set insert, none carries the tow, the stops or the launch push")
hw("inserts", union_all(INS), "#c9a227", "M3 x 4 x 5 brass heat-set inserts (Ø4.0 holes): 2 for the caps, 2 for the tail plate = 4 of Harry's 40")
bp_v = P["BALLAST_G"] / P["BAL_RHO"] * 1000
ball = (Solid.make_cone(nose_ri(6.0), nose_ri(14.8), 8.8, Plane.YZ.offset(6.0)) & bx(6, 14.8, -30, 30, -30, -9.8)) - rrect_x(P["CAM_W"] + 2 * CLR + 2.8, P["CAM_H"] + 2 * CLR + 2.8, 12, 4, z=P["CAM_Z"], r=1.5)
hw("ballast", ball, "#7a6a55", "OPTIONAL nose putty (%.1f g at %g g/cm3 fills %.2f cm3): the lower TPU nose hollow under the camera, pressed in before the nose goes on" % (P["BALLAST_G"], P["BAL_RHO"], bp_v / 1000), mass_g=0.0)

P.update(LAY={k: [round(float(c), 2) for c in v] for k, v in LAY.items()}, DECK1=DECK1, DECK2=DECK2, ZU=round(ZU, 2),
         CAP_HOLES=CAP_HOLES, CAP_PINS=CAP_PINS, TS=dict(x=TS_X, y=TS_Y, ztop=TS_ZTOP), TP_SCREW=[TP_SCREW_Y, TP_SCREW_Z], RING_XS=RING_XS, X_SOCK=X_SOCK,
         CPL_OUT=CPL_OUT)
_tz = P["TIE_Z"]; _dz = (P["TIE_WEB"] + P["TIE_D"]) / 2
P["TIE"] = dict(holes=[[L, 0.0, _tz + _dz], [L, 0.0, _tz - _dz]], knot=[round(L + 2.2, 2), 0.0, _tz], hole_d=P["TIE_D"], line_d=1.2, knot_r=2.0)
json.dump(dict(version=os.environ.get("KV", "v36"), P=P, ground=GROUND, parts=parts), open(os.path.join(OUT, "parts.json"), "w"), indent=1)
print("parts:", len(parts), "L =", L, "t =", round(time.time() - T0), "s")
