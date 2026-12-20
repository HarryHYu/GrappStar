"""KEDGE v37 print pack: oriented STLs, one 3MF per plate (by material), the fit coupon plates, print_report.json with grams, hour
estimates, supports and a PRINT ORIENTATION TABLE (bed contact, overhangs, trapped supports) for every printed part.
  python3 pack37.py OUT PACK
Everything prints at 100 % infill (Harry 20 Dec 2026), PLA included. Orientations (also in the generator's notes): frame belly down;
tail cover on its inner face (the pusher face up); decks flat; the leg N20 holder upright on its flat bottom (the foot and the box
share it); deploy lid on its flat underside; covers on their tail end; nose tip down; caps outer face down; arms on the head's outer
face; augers on their base; couplers on their D flat; leg plugs inner face down; righting leg upside down; TPU cell clamps on their
inner face (base and blade share it). Bambu X2D, 256 x 256 bed assumed.
Hours: volume / a material's average volumetric rate + 4 s a layer (PPA-CF 3.5 mm3/s, PETG 6, TPU 2, PLA 8, all 100 %): an
estimate, the slicer decides. Supports: down-facing area steeper than 45 deg more than 0.5 above the bed. Trapped: a down-facing
face whose rays down, sideways and diagonally all hit the part again (support there could not be pulled out)."""
import json, math, os, sys, glob
import numpy as np, trimesh
from trimesh.transformations import rotation_matrix as RM
OUT, PK = sys.argv[1], sys.argv[2]; os.makedirs(PK, exist_ok=True)
J = json.load(open(f"{OUT}/parts.json")); M = json.load(open(f"{OUT}/mass_props.json"))["parts"]
X, Y = [1, 0, 0], [0, 1, 0]
ORI = {"frame": None, "tail_plate": RM(-math.pi / 2, Y), "leg_carrier": None, "deck": None, "deck2": None, "hatch": None,
       "cover_top": RM(math.pi / 2, Y), "cover_belly": RM(math.pi / 2, Y), "nose": RM(-math.pi / 2, Y),
       "cap_L": RM(-math.pi / 2, X), "cap_R": RM(math.pi / 2, X), "drill_leg_L": RM(math.pi / 2, X), "drill_leg_R": RM(-math.pi / 2, X),
       "drill_leg_L_auger": RM(-math.pi / 2, Y), "drill_leg_R_auger": RM(-math.pi / 2, Y), "coupler_L": RM(math.pi, X), "coupler_R": RM(math.pi, X),
       "leg_coupler_L": RM(math.pi, X), "leg_coupler_R": RM(math.pi, X), "leg_plug_L": RM(math.pi / 2, X), "leg_plug_R": RM(-math.pi / 2, X),
       "righting_leg": RM(math.pi, X), "cell_pad_1": RM(-math.pi / 2, X), "cell_pad_2": RM(math.pi / 2, X)}
RATE = {"PPA-CF": 3.5, "PETG": 6.0, "TPU": 2.0, "PLA": 8.0}
RHO = {"PPA-CF": 1.20, "PETG": 1.27, "TPU": 1.21, "PLA": 1.24}
PLATES = [("A_PPA-CF_frame", "PPA-CF", ["frame"]),
          ("B_PPA-CF_parts", "PPA-CF", ["tail_plate", "deck", "deck2", "leg_carrier", "drill_leg_L", "drill_leg_R", "cap_L", "cap_R", "coupler_L", "coupler_R",
                                         "leg_coupler_L", "leg_coupler_R", "leg_plug_L", "leg_plug_R"]),
          ("C_PETG_case", "PETG", ["cover_belly", "cover_top", "hatch"]), ("D_TPU_nose_clamps", "TPU", ["nose", "cell_pad_1", "cell_pad_2"]),
          ("E_PLA_augers_leg", "PLA", ["drill_leg_L_auger", "drill_leg_R_auger", "righting_leg"])]
rep = dict(printer="Bambu X2D (256 x 256 bed assumed)", infill="100 % for every part and material (Harry 20 Dec 2026)", notes=__doc__.split("\n")[1:], parts={}, plates={})
def place(MS, names, bed=250.0, gap=6.0):
    out, x, y, row = {}, 0.0, 0.0, 0.0
    for n in sorted(names, key=lambda n: -MS[n].extents[1]):
        e = MS[n].extents
        if x + e[0] > bed: x, y, row = 0.0, y + row + gap, 0.0
        m = MS[n].copy(); m.apply_translation([x - m.bounds[0][0], y - m.bounds[0][1], -m.bounds[0][2]]); out[n] = m
        x += e[0] + gap; row = max(row, e[1])
    assert y + row <= bed + 1, ("plate overflow", names)
    return out
def orient_report(m):
    fn = m.face_normals; tc = m.triangles_center; A = m.area_faces
    bed = (fn[:, 2] < -0.999) & (tc[:, 2] < 0.05)
    down = (fn[:, 2] < -0.7071) & (tc[:, 2] > 0.5)
    sup = float(A[down].sum())
    trapped = 0.0; idx = np.flatnonzero(down)
    if len(idx):
        if len(idx) > 4000: idx = idx[np.argsort(-A[idx])[:4000]]
        dirs = np.array([[0, 0, -1], [1, 0, 0], [-1, 0, 0], [0, 1, 0], [0, -1, 0], [0.7, 0.7, -0.2], [-0.7, 0.7, -0.2], [0.7, -0.7, -0.2], [-0.7, -0.7, -0.2]], float)
        dirs /= np.linalg.norm(dirs, axis=1)[:, None]
        o = tc[idx] - fn[idx] * 0.05
        hit_all = np.ones(len(idx), bool)
        for d in dirs:
            h = m.ray.intersects_any(o, np.repeat(d[None], len(o), 0))
            hit_all &= h
        trapped = float(A[idx][hit_all].sum())
    return dict(bed_contact_mm2=round(float(A[bed].sum()), 0), overhang_mm2=round(sup, 0), trapped_overhang_mm2=round(trapped, 0))
MS = {}
for p in J["parts"]:
    n = p["name"]
    if not p["printable"]: continue
    z = np.load(f"{OUT}/{n}.npz"); m = trimesh.Trimesh(z["v"], z["f"], process=True)
    if ORI.get(n) is not None: m.apply_transform(ORI[n])
    m.apply_translation(-m.bounds[0]); MS[n] = m
    m.export(f"{PK}/{n}.stl")
    mat = p.get("material"); g = M[n].get("printed_g", 0.0); v = float(m.volume)
    hrs = g / RHO[mat] * 1000 / RATE[mat] / 3600 + (m.extents[2] / 0.2) * 4 / 3600
    o = orient_report(m)
    rep["parts"][n] = dict(material=mat, grams=round(g, 1), volume_cm3=round(v / 1000, 2), size_mm=[round(float(t), 1) for t in m.extents],
                           est_hours=round(hrs, 2), **o, supports=("tree supports under the down-facing areas" if o["overhang_mm2"] > 25 else "none"),
                           orient=p.get("orient", ""), brim_mm=8 if n in ("cover_top", "cover_belly") else (5 if n in ("righting_leg", "drill_leg_L_auger", "drill_leg_R_auger") else 0))
    if n in ("cover_top", "cover_belly"): rep["parts"][n]["supports"] = "none (prismatic, standing on its tail end); 8 mm brim: tall and 1.2 thick"
for pl, mat, names in PLATES:
    placed = place(MS, names)
    sc = trimesh.Scene(); [sc.add_geometry(m, node_name=n, geom_name=n) for n, m in placed.items()]
    sc.export(f"{PK}/plate_{pl}.3mf")
    g = sum(rep["parts"][n]["grams"] for n in names); h = sum(rep["parts"][n]["est_hours"] for n in names)
    rep["plates"][pl] = dict(material=mat, parts=names, grams=round(g, 1), est_hours=round(h, 1), infill="100 %")
    print(f"{pl:22s} {mat:7s} {g:6.1f} g  ~{h:4.1f} h  {', '.join(names)}")
# fit coupon (coupon37.py writes its STLs to PACK/coupon): PLA plate 0 (print FIRST) and the tiny TPU plate 0b
CP = os.path.join(PK, "coupon")
if os.path.isdir(CP):
    CM = {os.path.basename(f)[:-4]: trimesh.load(f, force="mesh") for f in sorted(glob.glob(os.path.join(CP, "coupon_*.stl")))}
    for pl, mat, keep in (("0_PLA_fit_coupon", "PLA", lambda n: "tpu" not in n), ("0b_TPU_fit_coupon_rings", "TPU", lambda n: "tpu" in n)):
        names = [n for n in CM if keep(n)]
        placed = place(CM, names, bed=200.0, gap=5.0)
        sc = trimesh.Scene(); [sc.add_geometry(m, node_name=n, geom_name=n) for n, m in placed.items()]
        sc.export(f"{PK}/plate_{pl}.3mf")
        g = sum(m.volume for m in placed.values()) / 1000 * RHO[mat]; h = sum(m.volume for m in placed.values()) / RATE[mat] / 3600 + 0.15
        rep["plates"][pl] = dict(material=mat, parts=names, grams=round(g, 1), est_hours=round(h, 2), infill="100 %", note="print this FIRST: the fit coupon")
        print(f"{pl:22s} {mat:7s} {g:6.1f} g  ~{h:4.2f} h  {len(names)} pieces")
rep["totals"] = dict(grams=round(sum(p["grams"] for k, p in rep["plates"].items() if not k.startswith("0")), 1),
                     est_hours=round(sum(p["est_hours"] for k, p in rep["plates"].items() if not k.startswith("0")), 1),
                     coupon_grams=round(sum(p["grams"] for k, p in rep["plates"].items() if k.startswith("0")), 1))
json.dump(rep, open(f"{PK}/print_report.json", "w"), indent=1)
print("total", rep["totals"])
print("%-20s %-6s %6s %8s %9s %8s" % ("part", "mat", "g", "bed mm2", "overh mm2", "trapped"))
for n, r in rep["parts"].items():
    print("%-20s %-6s %6.1f %8.0f %9.0f %8.0f" % (n, r["material"], r["grams"], r["bed_contact_mm2"], r["overhang_mm2"], r["trapped_overhang_mm2"]))
