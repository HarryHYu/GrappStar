"""v36 concept figures from the exact meshes (matplotlib): python3 fig36.py OUT -> OUT/review_fig/*.png
 f1_frame_loads.png      frame side view + top view with the load path (tow -> tail plate -> rails -> lobes / journals -> pods -> drills)
                         and the print orientation of every PPA-CF part
 f2_slide_joint.png      the cover hooks on the rail lips (section x 110) and the tail lock (tail plate T-slot + screw into the insert)
 f3_launch_interface.png folded cross-sections at five stations with the launcher's cradle, stop-spring zone and the running strip
 f4_width_compare.png    folded front views v35 vs v36 at the same scale"""
import json, math, os, sys
import numpy as np, trimesh
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as MP, FancyArrowPatch, Rectangle, Wedge
from shapely.geometry import Polygon, MultiPolygon
from shapely.ops import unary_union
from trimesh.transformations import rotation_matrix as RM, translation_matrix as TM
plt.rcParams.update({"font.family": "Liberation Sans", "font.size": 9})
OUT = sys.argv[1] if len(sys.argv) > 1 else "out36"
FD = os.path.join(OUT, "review_fig"); os.makedirs(FD, exist_ok=True)
J = json.load(open(os.path.join(OUT, "parts.json"))); P = J["P"]; PP = {p["name"]: p for p in J["parts"]}

def world(out, n, dep=0.0, leg=0.0, PPx=None):
    PPx = PPx or PP
    chain = []; q = PPx[n]
    while True:
        chain.append(q)
        if not q.get("parent"): break
        q = PPx[q["parent"]]
    T = np.eye(4)
    for i, q in enumerate(chain[::-1]):
        if i == 0 and q.get("axis"):
            d = leg if q.get("joint") == "leg" else dep
            T = TM(q["pos"]) @ RM(math.radians(q.get("sgn", 1) * d), [0, 1, 0])
        else:
            T = T @ TM(q["pos"])
    z = np.load(os.path.join(out, n + ".npz")); v = (np.c_[z["v"], np.ones(len(z["v"]))] @ T.T)[:, :3]
    return trimesh.Trimesh(v, z["f"], process=False)

def section(m, axis, val, keep):
    nrm = [0, 0, 0]; nrm["xyz".index(axis)] = 1; o = [0, 0, 0]; o["xyz".index(axis)] = val
    s = m.section(plane_origin=o, plane_normal=nrm)
    if s is None: return None
    polys = []
    for e in s.discrete:
        if len(e) >= 3:
            pg = Polygon(e[:, keep])
            if pg.is_valid and pg.area > 1e-3: polys.append(pg)
    if not polys: return None
    # even-odd fill (holes)
    out = None
    for pg in sorted(polys, key=lambda p: -p.area):
        out = pg if out is None else out.symmetric_difference(pg)
    return out

def draw(ax, g, fc, ec="k", lw=0.4, alpha=1.0, z=1):
    if isinstance(g, Sil):
        from matplotlib.collections import PolyCollection
        ax.add_collection(PolyCollection(g.tri, facecolors=fc, edgecolors=fc, linewidths=0.2, alpha=alpha, zorder=z)); return
    if g is None or g.is_empty: return
    for p in getattr(g, "geoms", [g]):
        if p.geom_type != "Polygon": continue
        ax.add_patch(MP(np.array(p.exterior.coords), closed=True, fc=fc, ec=ec, lw=lw, alpha=alpha, zorder=z))
        for h in p.interiors:
            ax.add_patch(MP(np.array(h.coords), closed=True, fc="white", ec=ec, lw=lw, zorder=z + 0.1))

class Sil:
    """projected silhouette: drawn as the filled triangles themselves (exact, no polygon union)"""
    def __init__(self, m, keep): self.tri = m.vertices[m.faces][:, :, keep]
def silhouette(m, keep, res=0.4):
    return Sil(m, keep)

C = {"PPA-CF": "#4b5563", "PETG": "#a9c7e8", "TPU": "#f0a04b", "PLA": "#d9534f", "bought": "#c8ccd2"}
def color_of(n):
    p = PP[n]
    if not p["printable"]: return C["bought"]
    return C.get(p.get("material", "PLA"), "#999")

def arrow(ax, p0, p1, col, lw=2.0, txt=None, off=(0, 0), fs=8, at=None):
    ax.add_patch(FancyArrowPatch(p0, p1, arrowstyle="-|>", mutation_scale=12, color=col, lw=lw, zorder=10))
    if txt:
        xy = at if at is not None else (p1[0] + off[0], p1[1] + off[1])
        ax.text(xy[0], xy[1], txt, color=col, fontsize=fs, zorder=11, bbox=dict(fc="white", ec="none", alpha=0.85, pad=1.0))

# ---------------------------------------------------------------- f1 frame loads + print orientation
def f1():
    calc = json.load(open(os.path.join(os.path.dirname(OUT) or ".", "phys36", "calc36.json"))) if os.path.exists("phys36/calc36.json") else None
    fig, axs = plt.subplots(2, 1, figsize=(12.5, 9.2), gridspec_kw=dict(height_ratios=[1.15, 1]))
    ax = axs[0]
    fr = world(OUT, "frame"); sil = silhouette(fr, [0, 2])
    draw(ax, sil, C["PPA-CF"], lw=0.6)
    for n in ("tail_plate", "leg_carrier", "cap_L", "deck"):
        draw(ax, silhouette(world(OUT, n), [0, 2]), "#6b7280", lw=0.5, alpha=0.9, z=1.2)
    D = P["DEPLOY_DEG"]
    for n in ("drill_leg_L", "drill_leg_L_auger", "coupler_L"):
        draw(ax, silhouette(world(OUT, n, dep=D), [0, 2]), "#f1b0b7" if "auger" in n else "#e8838e", ec="#a33", lw=0.4, alpha=0.55, z=0.8)
    ax.plot([-5, 170], [-21, -21], color="#8a6d3b", lw=1.0); ax.text(-4, -23.5, "ground (dart lying flat)", color="#8a6d3b", fontsize=7)
    ax.plot([-5, 170], [P["KEEL_Z"], P["KEEL_Z"]], color="#2a7", lw=0.8, ls="--"); ax.text(100, P["KEEL_Z"] - 2.8, "print bed: the frame prints belly down on its keel flat (layers in x-y)", color="#2a7", fontsize=7)
    # loads (75 N tow)
    T = 75; ax.text(118, 30, "Load path at a 75 N tow (per pod: soil 2.9 N m about the pivot)", fontsize=9, weight="bold")
    arrow(ax, (161, -2.4), (190, -2.4), "#c00", txt="tow 75 N (line through the tail plate)", at=(150, -12))
    for x0, x1 in ((150, 120), (110, 80), (75, 58)):
        arrow(ax, (x0, 4.0), (x1, 4.0), "#c00", lw=1.4)
    ax.text(85, 22.5, "rails carry the tow forward (0.8 MPa)", color="#c00", fontsize=7.5)
    sv = calc["stop_loads"]["v36"]["75N"] if calc else dict(stop_N=201, stop_vec_N=[160, -121], pivot_reaction_on_axle_N=[142, -146])
    c = np.array([40.3, -2.3]); fv = -np.array(sv["stop_vec_N"]) / 9.0
    arrow(ax, tuple(c - fv), tuple(c), "#06c", txt="deploy stop: horn on the lobe, %d N" % sv["stop_N"], at=(2, -33))
    pv = np.array(sv["pivot_reaction_on_axle_N"]) / 9.0; pc = np.array([P["DRILL_X"], P["DRILL_PIV_Z"]])
    arrow(ax, tuple(pc), tuple(pc + pv), "#06c", txt="axle into rail journal + cap: %d N" % round(np.linalg.norm(sv["pivot_reaction_on_axle_N"])), at=(2, -41))
    tip = pc + 101.3 * np.array([math.cos(math.radians(-D)), math.sin(math.radians(-D))])
    arrow(ax, tuple(tip + np.array([13.5, 18.7]) * 1.0), tuple(tip), "#7a4", txt="soil on the drill tip", off=(2, -3))
    ax.set_aspect("equal"); ax.set_xlim(-5, 200); ax.set_ylim(-70, 36); ax.set_xlabel("x (mm)"); ax.set_ylabel("z (mm)")
    ax.set_title("PPA-CF frame (dark), its bolt-on PPA-CF parts (grey), a deployed pod (pink)")
    # top view: the force flow in plan
    ax = axs[1]
    sil = silhouette(fr, [0, 1]); draw(ax, sil, C["PPA-CF"], lw=0.6)
    for n in ("tail_plate", "cap_L", "cap_R"):
        draw(ax, silhouette(world(OUT, n), [0, 1]), "#6b7280", lw=0.5, z=1.2)
    for n in ("drill_leg_L", "drill_leg_R", "drill_leg_L_auger", "drill_leg_R_auger"):
        draw(ax, silhouette(world(OUT, n), [0, 1]), "#e8838e", ec="#a33", lw=0.3, alpha=0.35, z=0.8)
    for s in (1, -1):
        arrow(ax, (158, s * 16.4), (148, s * 12.4), "#c00", lw=1.3)
        arrow(ax, (140, s * 12.4), (66, s * 12.4), "#c00", lw=1.6)
        arrow(ax, (56, s * 12.4), (50, s * 21), "#06c", lw=1.3)
        arrow(ax, (50, s * 25.5), (41, s * 25.5), "#06c", lw=1.3)
    ax.text(70, 14.5, "rail (tow)", color="#c00", fontsize=8); ax.text(150, 21, "T-slots", color="#c00", fontsize=8)
    ax.text(18, 27.5, "lobe: deploy stop + cap seat", color="#06c", fontsize=8); ax.text(52, 29.5, "cap (outer journal)", color="#06c", fontsize=8)
    ax.set_aspect("equal"); ax.set_xlim(-5, 200); ax.set_ylim(-36, 36); ax.set_xlabel("x (mm)"); ax.set_ylabel("y (mm)")
    ax.text(166, 30, "Print orientation (100 % infill):", fontsize=8, weight="bold")
    lines = ["frame: belly down, layers x-y", "tail plate: on its belly edge, x-y", "deck, leg carrier: flat, x-y",
             "caps: outer face down, x-z", "arms: on their side, x-z (swing plane)", "couplers: on the D flat, layers along y"]
    for i, t in enumerate(lines): ax.text(166, 25 - 5.2 * i, t, fontsize=7.5)
    fig.tight_layout(); fig.savefig(os.path.join(FD, "f1_frame_loads.png"), dpi=130); plt.close(fig)

# ---------------------------------------------------------------- f2 slide joint
def f2():
    fig, axs = plt.subplots(1, 3, figsize=(13, 4.8))
    x = 110.0
    parts = [("frame", C["PPA-CF"]), ("cover_top", C["PETG"]), ("cover_belly", C["PETG"]), ("deck", "#6b7280"), ("deck2", "#6b7280")]
    for ax, (zc, ttl) in zip(axs[:2], ((14.0, "top cover hook on the rail lip (section x 110)"), (-14.0, "belly cover hook on the rail lip (section x 110)"))):
        for n, col in parts:
            draw(ax, section(world(OUT, n), "x", x, [1, 2]), col, lw=0.5)
        ax.set_xlim(6.5, 15.5); ax.set_ylim(zc - 5.5, zc + 5.5); ax.set_aspect("equal"); ax.set_title(ttl, fontsize=9)
        ax.set_xlabel("y (mm)"); ax.set_ylabel("z (mm)")
        ax.annotate("rail", (11.5, zc - 2.5 * np.sign(zc)), fontsize=8, color="w")
        ax.annotate("cover hook: stem + toe\n(slides along x, captured, free)", (6.7, zc + (3.6 if zc > 0 else -4.6)), fontsize=7.5)
        ax.annotate("pods stay outside |y| 13.15", (13.2, zc + (4.6 if zc > 0 else -5.2)), fontsize=7)
    ax = axs[2]
    z = P["TP_SCREW"][1]
    for n, col in (("frame", C["PPA-CF"]), ("tail_plate", "#6b7280"), ("inserts", "#c9a227"), ("screws", "#8a9099"), ("cover_belly", C["PETG"])):
        draw(ax, section(world(OUT, n), "z", z, [0, 1]), col, lw=0.5)
    ax.set_xlim(140, 162); ax.set_ylim(-14, 14); ax.set_aspect("equal"); ax.set_xlabel("x (mm)"); ax.set_ylabel("y (mm)")
    ax.set_title("tail lock (section z %.1f): tail plate slides up into the\nT-slots, M3 x 8 into a brass insert stops it sliding down" % z, fontsize=9)
    fig.tight_layout(); fig.savefig(os.path.join(FD, "f2_slide_joint.png"), dpi=140); plt.close(fig)

# ---------------------------------------------------------------- f3 launch interface sections
def f3():
    st = [(30.0, "front block x 30"), (52.0, "pivot x 52 (horn below)"), (95.0, "waist x 95"), (140.0, "waist x 140 (auger tips)"), (158.0, "tail plate x 158")]
    fig, axs = plt.subplots(1, len(st), figsize=(16, 4.6))
    names = [n for n in PP if n not in ("ballast",)]
    for ax, (x, ttl) in zip(axs, st):
        for n in names:
            g = section(world(OUT, n), "x", x, [1, 2])
            if g is None: continue
            draw(ax, g, color_of(n), lw=0.3)
        # cradle half pipe (r 21.4 .. 23.4 up to z -5) and the stop-spring zone
        th = np.linspace(-math.acos(-5 / 21.4) , math.acos(-5 / 21.4), 60) if False else np.linspace(math.radians(-166.5), math.radians(-13.5), 60)
        ri, ro = 21.4, 23.4
        pts = [(ro * math.cos(t), ro * math.sin(t)) for t in th] + [(ri * math.cos(t), ri * math.sin(t)) for t in th[::-1]]
        ax.add_patch(MP(np.array(pts), fc="#e9e2b8", ec="#8a7a2a", lw=0.5, alpha=0.8, zorder=0.5))
        for s in (1, -1):
            ax.add_patch(Rectangle((s * 25 if s > 0 else -40, -16), 15, 14.9, fc="#f6c9c9", ec="#c55", lw=0.4, alpha=0.6, zorder=0.4))
        a0 = math.degrees(math.asin(P["WAIST"] / 21.0))
        ax.add_patch(Wedge((0, 0), 21.0, -90 - a0, -90 + a0, width=0.6, fc="#2a7", ec="none", zorder=3))
        ax.set_xlim(-38, 38); ax.set_ylim(-26, 26); ax.set_aspect("equal"); ax.set_title(ttl, fontsize=9); ax.set_xlabel("y (mm)")
    axs[0].set_ylabel("z (mm)")
    axs[0].text(-37, 23.5, "green: running strip (belly cover, |y| <= %.2f)\nyellow: base cradle half pipe; red: stop-spring zone" % P["WAIST"], fontsize=7)
    fig.tight_layout(); fig.savefig(os.path.join(FD, "f3_launch_interface.png"), dpi=140); plt.close(fig)

# ---------------------------------------------------------------- f4 width compare
def f4():
    fig, axs = plt.subplots(1, 2, figsize=(10, 4.4))
    for ax, out in zip(axs, ("out35", OUT)):
        Jx = json.load(open(os.path.join(out, "parts.json"))); PPx = {p["name"]: p for p in Jx["parts"]}
        allp = []
        for n in PPx:
            m = world(out, n, PPx=PPx); allp.append(m.vertices)
            draw(ax, silhouette(m, [1, 2]), "#9aa5b1" if not PPx[n]["printable"] else ("#d9534f" if "drill" in n else "#6b7280"), lw=0.2, alpha=0.6)
        v = np.vstack(allp)
        ax.set_title("%s folded, front view: %.1f wide x %.1f tall, %.0f long" % (Jx.get("version", out), v[:, 1].max() - v[:, 1].min(), v[:, 2].max() - v[:, 2].min(), v[:, 0].max() - v[:, 0].min()), fontsize=9)
        ax.set_xlim(-45, 45); ax.set_ylim(-25, 25); ax.set_aspect("equal"); ax.axhline(-21, color="#8a6d3b", lw=0.8)
    fig.tight_layout(); fig.savefig(os.path.join(FD, "f4_width_compare.png"), dpi=130); plt.close(fig)

if __name__ == "__main__":
    for f in (f1, f2, f3, f4):
        try:
            f(); print("ok", f.__name__)
        except Exception as e:
            import traceback; traceback.print_exc()
