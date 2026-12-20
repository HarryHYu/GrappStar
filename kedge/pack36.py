"""KEDGE v36 print pack: oriented STLs, one 3MF per plate (by material), print_report.json with grams, hour estimates and supports.
  python3 pack36.py OUT PACK
Orientations (the layer planes chosen in the generator's notes): frame, tail plate, deck 2 flat; leg carrier on its flat side (19 Dec: on its curved bottom it toppled in a PLA test), deck 1 ribs up (layers x-y); covers on
their tail end; nose tip down; caps outer face down; arms on the head's outer face (layers in the swing plane); augers on their base;
couplers and leg couplers on their D flat; leg plugs outer face up; righting leg upside down. Bambu X2D, 256 x 256 bed assumed.
Hours: volume / a material's average volumetric rate + 4 s a layer (PPA-CF 100 % 3.5 mm3/s, PETG 6, TPU 2, PLA 8 at 4 walls / 40 %):
an estimate, the slicer decides. Supports: down-facing area steeper than 45 deg more than 0.5 above the bed (bridges counted too)."""
import json, math, os, sys
import numpy as np, trimesh
from trimesh.transformations import rotation_matrix as RM
OUT, PK = sys.argv[1], sys.argv[2]; os.makedirs(PK, exist_ok=True)
J = json.load(open(f"{OUT}/parts.json")); M = json.load(open(f"{OUT}/mass_props.json"))["parts"]
X, Y = [1, 0, 0], [0, 1, 0]
ORI = {"frame": None, "tail_plate": None, "leg_carrier": RM(math.pi / 2, X), "deck": RM(math.pi, X), "deck2": None, "hatch": None,
       "cover_top": RM(math.pi / 2, Y), "cover_belly": RM(math.pi / 2, Y), "nose": RM(-math.pi / 2, Y),
       "cap_L": RM(-math.pi / 2, X), "cap_R": RM(math.pi / 2, X), "drill_leg_L": RM(-math.pi / 2, X), "drill_leg_R": RM(math.pi / 2, X),
       "drill_leg_L_auger": RM(-math.pi / 2, Y), "drill_leg_R_auger": RM(-math.pi / 2, Y), "coupler_L": RM(math.pi, X), "coupler_R": RM(math.pi, X),
       "leg_coupler_L": RM(math.pi, X), "leg_coupler_R": RM(math.pi, X), "leg_plug_L": RM(math.pi / 2, X), "leg_plug_R": RM(-math.pi / 2, X),
       "righting_leg": RM(math.pi, X)}
RATE = {"PPA-CF": 3.5, "PETG": 6.0, "TPU": 2.0, "PLA": 8.0}
PLATES = [("A_PPA-CF_frame", "PPA-CF", ["frame"]),
          ("B_PPA-CF_parts", "PPA-CF", ["tail_plate", "deck", "deck2", "leg_carrier", "drill_leg_L", "drill_leg_R", "cap_L", "cap_R", "coupler_L", "coupler_R",
                                         "leg_coupler_L", "leg_coupler_R", "leg_plug_L", "leg_plug_R"]),
          ("C_PETG_case", "PETG", ["cover_belly", "cover_top", "hatch"]), ("D_TPU_nose", "TPU", ["nose"]),
          ("E_PLA_augers_leg", "PLA", ["drill_leg_L_auger", "drill_leg_R_auger", "righting_leg"])]
rep = dict(printer="Bambu X2D (256 x 256 bed assumed)", notes=__doc__.split("\n")[1:], parts={}, plates={})
def place(names, bed=250.0, gap=6.0):
    """shelf packing by bounding box; returns {name: oriented mesh moved onto the plate}"""
    out, x, y, row = {}, 0.0, 0.0, 0.0
    for n in sorted(names, key=lambda n: -MS[n].extents[1]):
        e = MS[n].extents
        if x + e[0] > bed: x, y, row = 0.0, y + row + gap, 0.0
        m = MS[n].copy(); m.apply_translation([x - m.bounds[0][0], y - m.bounds[0][1], -m.bounds[0][2]]); out[n] = m
        x += e[0] + gap; row = max(row, e[1])
    assert y + row <= bed + 1, ("plate overflow", names)
    return out
MS = {}
for p in J["parts"]:
    n = p["name"]
    if not p["printable"]: continue
    z = np.load(f"{OUT}/{n}.npz"); m = trimesh.Trimesh(z["v"], z["f"], process=True)
    if ORI.get(n) is not None: m.apply_transform(ORI[n])
    m.apply_translation(-m.bounds[0]); MS[n] = m
    m.export(f"{PK}/{n}.stl")
    fn = m.face_normals; fz = m.triangles_center[:, 2]; down = (fn[:, 2] < -0.7071) & (fz > 0.5)
    sup = float(m.area_faces[down].sum())
    mat = p.get("material"); g = M[n].get("printed_g", 0.0); v = float(m.volume)
    vol_eff = g / {"PPA-CF": 1.20, "PETG": 1.27, "TPU": 1.21, "PLA": 1.24}[mat] * 1000
    hrs = vol_eff / RATE[mat] / 3600 + (m.extents[2] / 0.2) * 4 / 3600
    rep["parts"][n] = dict(material=mat, grams=round(g, 1), volume_cm3=round(v / 1000, 2), size_mm=[round(float(t), 1) for t in m.extents],
                           est_hours=round(hrs, 2), overhang_mm2=round(sup, 0), supports=("tree supports under the down-facing areas" if sup > 25 else "none"),
                           orient=p.get("orient", ""), brim_mm=8 if n in ("cover_top", "cover_belly") else (5 if n in ("righting_leg", "drill_leg_L_auger", "drill_leg_R_auger") else 0))
    if n in ("cover_top", "cover_belly"): rep["parts"][n]["supports"] = "none (prismatic, standing on its tail end); 8 mm brim: tall and 1.2 thick"
for pl, mat, names in PLATES:
    placed = place(names)
    sc = trimesh.Scene(); [sc.add_geometry(m, node_name=n, geom_name=n) for n, m in placed.items()]
    try:
        sc.export(f"{PK}/plate_{pl}.3mf")
    except Exception as e:
        trimesh.util.concatenate(list(placed.values())).export(f"{PK}/plate_{pl}.stl"); print("3mf failed, STL plate", pl, str(e)[:60])
    g = sum(rep["parts"][n]["grams"] for n in names); h = sum(rep["parts"][n]["est_hours"] for n in names)
    rep["plates"][pl] = dict(material=mat, parts=names, grams=round(g, 1), est_hours=round(h, 1),
                             infill="100 %" if mat in ("PPA-CF", "PETG", "TPU") else "4 walls, 40 % gyroid")
    print(f"{pl:20s} {mat:7s} {g:6.1f} g  ~{h:4.1f} h  {', '.join(names)}")
rep["totals"] = dict(grams=round(sum(p["grams"] for p in rep["plates"].values()), 1), est_hours=round(sum(p["est_hours"] for p in rep["plates"].values()), 1))
json.dump(rep, open(f"{PK}/print_report.json", "w"), indent=1)
print("total", rep["totals"]); print("supports:", {n: r["supports"] + " (%d mm2)" % r["overhang_mm2"] for n, r in rep["parts"].items() if r["supports"] != "none"})
