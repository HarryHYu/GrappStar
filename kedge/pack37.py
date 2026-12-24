"""KEDGE v37 print pack: oriented STLs, one 3MF per plate (by material), the fit coupon plates, print_report.json with grams, hour
estimates, supports and a PRINT ORIENTATION TABLE (bed contact, overhangs: reachable from the plate, bridged inside, unreachable) for every printed part.
  python3 pack37.py OUT PACK
Everything prints at 100 % infill (the builder 20 Dec 2026), PLA included. Orientations (also in the generator's notes): frame belly down
(8 mm brim: it stands on a 4.8 wide keel strip); tail cover on its inner face (the pusher face up); decks flat; the leg N20 holder
upright on its flat bottom (the foot and the box share it); deploy lid on its flat underside; covers on their tail end; nose tip
down; caps outer face down; arms on the head's inner (horn) face; augers on their base; couplers on their D flat;
righting leg upside down; TPU cell clamps on their inner face (base and blade share it). Bambu X2D, 256 x 256 bed.
Hours: volume / a material's average volumetric rate + 4 s a layer (PPA-CF 3.5 mm3/s, PETG 6, TPU 2, PLA 8, all 100 %): an
estimate, the slicer decides. Supports (round 3): down-facing area steeper than 45 deg more than 0.5 above the bed, split by what is
under it: the bed (a build-plate-only tree support reaches it) or the part (inside: short bridges <= 12 and ledges <= 2 print; the
rest is listed as unreachable)."""
import json, math, os, sys, glob
import numpy as np, trimesh
from trimesh.transformations import rotation_matrix as RM
from cleanmesh import whole, write_3mf
from platenames37 import path
OUT, PK = sys.argv[1], sys.argv[2]; os.makedirs(PK, exist_ok=True)
J = json.load(open(f"{OUT}/parts.json")); M = json.load(open(f"{OUT}/mass_props.json"))["parts"]
X, Y = [1, 0, 0], [0, 1, 0]
ORI = {"frame": None, "tail_plate": RM(-math.pi / 2, Y), "leg_carrier": None, "deck": None, "deck2": None, "hatch": RM(math.pi, X),
       "cover_top": RM(math.pi / 2, Y), "cover_belly": RM(math.pi / 2, Y), "nose": RM(-math.pi / 2, Y),
       "cap_L": RM(-math.pi / 2, X), "cap_R": RM(math.pi / 2, X), "drill_leg_L": RM(math.pi / 2, X), "drill_leg_R": RM(-math.pi / 2, X),
       "drill_leg_L_auger": RM(-math.pi / 2, Y), "drill_leg_R_auger": RM(-math.pi / 2, Y), "coupler_L": RM(math.pi, X), "coupler_R": RM(math.pi, X),
       "leg_coupler_L": RM(math.pi, X), "leg_coupler_R": RM(math.pi, X),
       "righting_leg": RM(math.pi, X), "cell_pad_1": RM(-math.pi / 2, X), "cell_pad_2": RM(math.pi / 2, X)}
RATE = {"PPA-CF": 3.5, "PETG": 6.0, "TPU": 2.0, "PLA": 8.0}
RHO = {"PPA-CF": 1.20, "PETG": 1.27, "TPU": 1.21, "PLA": 1.24}
PLATES = [("A_PPA-CF_real", "PPA-CF", ["frame", "righting_leg", "tail_plate",          # round 4: the leg is PPA-CF; 23 Dec: the builder wants one plate, laid out by one_plate37.json
                                         "deck", "deck2", "leg_carrier", "drill_leg_L", "drill_leg_R", "cap_L", "cap_R", "coupler_L", "coupler_R",
                                         "leg_coupler_L", "leg_coupler_R"]),
          ("C_PETG_case", "PETG", ["cover_belly", "cover_top", "hatch"]), ("D_TPU_nose_clamps", "TPU", ["nose", "cell_pad_1", "cell_pad_2"]),
          ("E_PLA_augers", "PLA", ["drill_leg_L_auger", "drill_leg_R_auger"])]
if any(p["name"] == "contact_bridge" for p in J["parts"]):      # round 11: the new soft parts on the soft plate, the key alone (PLA), the drills in black (the same file in PLA for dry tries)
    PLATES[2] = ("D_TPU_nose_clamps", "TPU", ["nose", "cell_pad_1", "cell_pad_2", "contact_bridge", "cell_ring_1", "cell_ring_2", "spring_collar", "camera_dummy"])
    PLATES[3] = ("E_PLA_augers", "PPA-CF", PLATES[3][2]); PLATES.append(("K_PLA_key", "PLA", ["on_key"]))
    ORI.update({"contact_bridge": None, "cell_ring_1": RM(math.pi / 2, Y), "cell_ring_2": RM(math.pi / 2, Y), "spring_collar": RM(math.pi / 2, Y), "camera_dummy": RM(math.pi / 2, Y), "on_key": None})
rep = dict(printer="Bambu X2D (256 x 256 bed assumed)", infill="100 % for every part and material (the builder 20 Dec 2026)", notes=__doc__.split("\n")[1:], parts={}, plates={})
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
    """round 3 (review S11: "Supports: none" disagreed with the overhang figures): the down-facing area steeper than 45 deg (faces at
    exactly 45 deg do not count), split by where a support would stand: under it, straight down, the BED (a build-plate-only tree support
    reaches it) or the PART (inside: a ceiling the printer must span); the inside ones are split by the gap they span (the shorter of the
    two horizontal spans, or the distance to the nearest wall for a ledge): short bridges (<= 12) and ledges (<= 2) print, the rest is
    UNSUPPORTED inside (listed with where it is)"""
    fn = m.face_normals; tc = m.triangles_center; A = m.area_faces
    bed = (fn[:, 2] < -0.999) & (tc[:, 2] < 0.05)
    down = (fn[:, 2] < -0.74) & (tc[:, 2] > 0.5)
    idx = np.flatnonzero(down)
    out = dict(bed_contact_mm2=round(float(A[bed].sum()), 0), overhang_mm2=round(float(A[idx].sum()), 0), plate_reachable_mm2=0.0,
               inside_bridges_mm2=0.0, inside_unsupported_mm2=0.0, inside_unsupported_at=[])
    if not len(idx): return out
    o = tc[idx] + np.array([0, 0, -0.05])
    hit_down = m.ray.intersects_any(o, np.repeat([[0, 0, -1.0]], len(o), 0))
    out["plate_reachable_mm2"] = round(float(A[idx][~hit_down].sum()), 0)
    ins = idx[hit_down]
    if len(ins):
        o2 = tc[ins] + np.array([0, 0, -0.2]); dist = {}
        for k, d in (("px", [1, 0, 0]), ("mx", [-1, 0, 0]), ("py", [0, 1, 0]), ("my", [0, -1, 0])):
            loc, ri, _ = m.ray.intersects_location(o2, np.repeat([d], len(o2), 0), multiple_hits=False)
            dd = np.full(len(o2), np.inf); ri = np.asarray(ri, dtype=np.int64)
            if len(ri): dd[ri] = np.linalg.norm(np.asarray(loc).reshape(-1, 3) - o2[ri], axis=1)
            dist[k] = dd
        span = np.minimum(dist["px"] + dist["mx"], dist["py"] + dist["my"]); ledge = np.minimum.reduce([dist[k] for k in dist])
        okk = (span <= 12.0) | (ledge <= 2.0)
        out["inside_bridges_mm2"] = round(float(A[ins][okk].sum()), 0); out["inside_unsupported_mm2"] = round(float(A[ins][~okk].sum()), 0)
        if (~okk).any():
            P_ = tc[ins][~okk]; out["inside_unsupported_at"] = [np.round(P_.min(0), 1).tolist(), np.round(P_.max(0), 1).tolist()]
    return out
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
                           est_hours=round(hrs, 2), **o, supports=(("tree supports, BUILD PLATE ONLY, under %d mm2" % o["plate_reachable_mm2"]) if o["plate_reachable_mm2"] > 25 else "none")
                           + ("; inside: %d mm2 of short bridges and ledges the printer spans" % o["inside_bridges_mm2"] if o["inside_bridges_mm2"] > 0 else "")
                           + ("; NOTHING REACHES %d mm2 inside" % o["inside_unsupported_mm2"] if o["inside_unsupported_mm2"] > 5 else ""),
                           orient=p.get("orient", ""), brim_mm=8 if n in ("cover_top", "cover_belly", "frame") else (5 if n in ("righting_leg", "drill_leg_L_auger", "drill_leg_R_auger") else 0))
    if n in ("cover_top", "cover_belly"): rep["parts"][n]["supports"] = "none (prismatic, standing on its tail end); 8 mm brim: tall and 1.2 thick"
# round 5: the two leg couplers are the same shape and the part meant to give first (0.1 g): plate B carries two spares
SPARE = {"A_PPA-CF_real": {"leg_coupler_spare_1": "leg_coupler_L", "leg_coupler_spare_2": "leg_coupler_L"}, "K_PLA_key": {"on_key_spare": "on_key"}}          # round 11: a key with a broken finger still switches on but no longer protects, so two
LAY = {n: (x, y) for n, x, y in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "round11/one_plate39.json" if "39" in OUT else "one_plate37.json")))}      # checked by pack37_one.py
GAPS = {"C": 20.0, "D": 9.0, "E": 14.0, "K": 9.0}
if "contact_bridge" in MS:      # drawn squeezed in the dart, printed at its full height
    from round11 import shapes as R11; from build123d import export_stl; import tempfile
    with tempfile.TemporaryDirectory() as d_: export_stl(R11.bridge(0.0), d_ + "/b.stl", tolerance=0.02, angular_tolerance=0.15); m = trimesh.load(d_ + "/b.stl", process=True)
    m.merge_vertices(); assert m.is_watertight; m.apply_translation(-m.bounds[0]); MS["contact_bridge"] = m; m.export(f"{PK}/contact_bridge.stl")
for pl, mat, names in PLATES:
    sp = SPARE.get(pl, {}); MS.update({k: MS[v] for k, v in sp.items()})
    if pl[0] == "A":
        placed = {}
        for n in names + list(sp): m = MS[n].copy(); m.apply_translation([LAY[n][0] - m.bounds[0][0], LAY[n][1] - m.bounds[0][1], -m.bounds[0][2]]); placed[n] = m
    else: placed = place(MS, names + list(sp), bed=236.0, gap=GAPS[pl[0]])          # 22 Dec: room for both parts' brims and tree supports (6 let them touch in the slicer)
    write_3mf({n: whole(m) for n, m in placed.items()}, path(PK, pl))      # one closed mesh a part (cleanmesh.py)
    g = sum(rep["parts"][n]["grams"] for n in names); h = sum(rep["parts"][n]["est_hours"] for n in names)
    rep["plates"][pl] = dict(material=mat, parts=names, grams=round(g, 1), est_hours=round(h, 1), infill="100 %")
    print(f"{pl:22s} {mat:7s} {g:6.1f} g  ~{h:4.1f} h  {', '.join(names)}")
# fit coupon (coupon37.py writes its STLs to PACK/coupon): PLA plate 0 (print FIRST) and the tiny TPU plate 0b
CP = os.path.join(PK, "coupon")
if os.path.isdir(CP):
    CM = {os.path.basename(f)[:-4]: trimesh.load(f, force="mesh") for f in sorted(glob.glob(os.path.join(CP, "coupon_*.stl")))}
    for pl, mat, keep in (("0_PLA_fit_coupon", "PLA", lambda n: "tpu" not in n), ("0b_TPU_fit_coupon_rings", "TPU", lambda n: "tpu" in n),
                          ("0c_PLA_socket_test", "PLA", lambda n: "bar_M" in n)):       # round 8: row M alone, for whoever printed plate 0 before it had one
        names = [n for n in CM if keep(n)]
        placed = place(CM, names, bed=236.0, gap=12.0)                        # 22 Dec: 12 apart (5 let the lock wire stubs' supports touch in the slicer)
        write_3mf({n: whole(m) for n, m in placed.items()}, path(PK, pl))      # one closed mesh a part (cleanmesh.py)
        g = sum(m.volume for m in placed.values()) / 1000 * RHO[mat]; h = sum(m.volume for m in placed.values()) / RATE[mat] / 3600 + 0.15
        rep["plates"][pl] = dict(material=mat, parts=names, grams=round(g, 1), est_hours=round(h, 2), infill="100 %", note="print this FIRST: the fit coupon" if pl[:3] != "0c_" else "row M alone: only if plate 0 was printed before 23 Dec 2026")
        print(f"{pl:22s} {mat:7s} {g:6.1f} g  ~{h:4.2f} h  {len(names)} pieces")
rep["totals"] = dict(grams=round(sum(p["grams"] for k, p in rep["plates"].items() if not k.startswith("0")), 1),
                     est_hours=round(sum(p["est_hours"] for k, p in rep["plates"].items() if not k.startswith("0")), 1),
                     coupon_grams=round(sum(p["grams"] for k, p in rep["plates"].items() if k.startswith("0")), 1))
json.dump(rep, open(f"{PK}/print_report.json", "w"), indent=1)
print("total", rep["totals"])
print("%-20s %-6s %6s %8s %9s %8s %8s %8s" % ("part", "mat", "g", "bed mm2", "overh mm2", "plate", "bridged", "UNREACH"))
for n, r in rep["parts"].items():
    print("%-20s %-6s %6.1f %8.0f %9.0f %8.0f %8.0f %8.0f" % (n, r["material"], r["grams"], r["bed_contact_mm2"], r["overhang_mm2"], r["plate_reachable_mm2"], r["inside_bridges_mm2"], r["inside_unsupported_mm2"]))
