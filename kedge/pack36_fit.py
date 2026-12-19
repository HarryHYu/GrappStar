"""KEDGE v36 PLA fit-test plate: the PPA-CF frame and its bolt-on parts, the PETG case and the TPU nose, all on one plate in PLA,
to check sizes and fits (motors, cells, boards, covers sliding on, tail plate, nose) before the real materials.
Same orientations as the real pack (pack_v36/*.stl). Not for flying: PLA is weaker and fits may differ slightly from PPA-CF.
  python3 pack36_fit.py PACK"""
import sys, json, trimesh
PK = sys.argv[1] if len(sys.argv) > 1 else "pack_v36"
NAMES = ["frame", "tail_plate", "deck", "deck2", "leg_carrier", "cap_L", "cap_R", "cover_top", "cover_belly", "hatch", "nose"]
MS = {n: trimesh.load(f"{PK}/{n}.stl", force="mesh") for n in NAMES}
def place(names, bed=250.0, gap=8.0):
    out, x, y, row = {}, 0.0, 0.0, 0.0
    for n in sorted(names, key=lambda n: -MS[n].extents[1]):
        e = MS[n].extents
        if x + e[0] > bed: x, y, row = 0.0, y + row + gap, 0.0
        m = MS[n].copy(); m.apply_translation([x - m.bounds[0][0], y - m.bounds[0][1], -m.bounds[0][2]]); out[n] = m
        x += e[0] + gap; row = max(row, e[1])
    assert y + row <= bed + 1, ("plate overflow", y + row)
    return out
pl = place(NAMES)
sc = trimesh.Scene(); [sc.add_geometry(m, node_name=n, geom_name=n) for n, m in pl.items()]
sc.export(f"{PK}/plate_T_PLA_fit_test.3mf")
ext = trimesh.util.concatenate(list(pl.values())).bounds
vol = sum(m.volume for m in pl.values()) / 1000
print("parts", len(pl), "plate footprint %.0f x %.0f, height %.0f mm" % tuple(ext[1] - ext[0]), "solid volume %.1f cm3 = %.0f g PLA if solid" % (vol, vol * 1.24))
for n, m in pl.items(): print(f"  {n:12s} {m.extents.round(1)}")
